"""Base station client: USB serial, JSON lines (contract C1).

The base (ESP32-S3 DevKitC) sends one JSON object per line:
  replies     {"id": 17, "ok": true, ...} or {"id": 17, "ok": false, "err": "NOT_READY"}
  telemetry   {"tel": {...}}             10 Hz, 20 Hz while the motor runs
  events      {"evt": "FIRED", ...}
The Jetson sends {"id": 17, "cmd": "cock"}. Every command gets exactly one reply.

BaseClient runs one reader thread. It reconnects by itself when the USB cable is pulled or the board resets,
matches replies to commands by id, keeps the latest telemetry, and calls your callbacks for telemetry and events.
All public methods are thread safe.

  from grappstar.comms.base import BaseClient
  b = BaseClient("/dev/grappstar-base"); b.start()
  b.cock(); b.wait_event("READY", timeout=130)

The contract is firmware/base/PROTOCOL.md (fw "base-3.0.8", base/spec/D51.md v3: one wiper motor, FORWARD cocks and
fires, BACKWARD winds the line on the winch drum; fixed rail). A shot is: cock (about a minute of small steps, each
followed by a take-up of the loose line; then COCKED and READY), arm (token), fire (a few more small steps, FIRED at
the release, then RESET). While the dart drills: creep (a gentle wind-in). After that: tow (LIMIT, holding), stop, the
dart releases, retrieve (SEATED). In wait_event a FAULT, an ABORTED, an awaited event with "ok": false, and a HELLO
(the base restarted) raise BaseError. A HELLO also fails every command still waiting for its reply.

keepalive_s: with it, the client sets the base's host_timeout_s at every (re)connect and sends a line at least every
0.4 s, so a stalled program, a pulled cable or a stopped Jetson stops the motor by itself within that time.

A stop the base did not confirm (link down, no answer, BAD_JSON) stays owed (stop_owed): it is sent again until the base
says ok, first thing when the link is back. Until then no motion command goes out and the base's watchdog is not fed.
"""
from __future__ import annotations

import collections
import json
import logging
import os
import re
import threading
import time
from typing import Any, Callable, Deque, Dict, List, Optional

log = logging.getLogger("grappstar.base")

MAX_LINE = 256          # C1: at most 256 bytes per line
DEFAULT_TIMEOUT = 1.0   # seconds to wait for a reply
TEL_OLD_S = 3.0         # nothing at all from the base for this long: the link counts as down on the page

# telemetry "state": IDLE shows READY when the launcher is cocked and the loose line is wound in
STATES = ("IDLE", "READY", "COCK", "FIRE", "REEL", "TOW", "RETRIEVE", "CREEP", "HOLD", "JOG", "FAULT")
REST_STATES = ("IDLE", "READY", "HOLD", "FAULT")
PHASES = ("REST", "COCKING", "COCKED", "FIRING", "RESETTING")
EVENTS = ("HELLO", "BOOT", "COCKED", "READY", "FIRED", "RESET", "SEATED", "STALL", "LIMIT", "CREEP", "ABORTED",
          "FAULT", "OVERFLOW")
FAULTS = ("STALL", "OVERCURRENT", "ANGLE_SENSOR", "SWITCH_DISAGREE", "BROWNOUT", "BAD_STATE", "DART_STUCK",
          "CURRENT_SENSOR")
# reply error codes (base_logic.h)
ERRORS = ("TOO_LONG", "BAD_JSON", "NO_CMD", "UNKNOWN_CMD", "BAD_ARG", "BAD_KEY", "BAD_ID", "REPLY_OVERFLOW", "FAULTED",
          "BUSY", "BOOTING", "NO_POWER", "CURRENT_SENSOR", "HOLDING", "SWITCH_DISAGREE", "NO_SENSOR", "NOT_SEATED",
          "SPRINGS_NEED_DART", "NOT_COCKED", "NOT_READY", "NOT_TAUT", "NOT_ARMED", "TOKEN_EXPIRED", "BAD_TOKEN", "NOT_AT_REST",
          "WOULD_FIRE", "DART_SEATED", "OUT_OF_RANGE", "NOT_RUNNING", "STILL_PRESENT")
MOTIONS = ("cock", "arm", "fire", "reel", "tow", "retrieve", "creep", "jog")      # refused while a stop is owed
TOW_LIMIT_MAX_N = 50.0  # most a tow may pull at the dart (the firmware caps it lower with the dart close)
# telemetry "sw": closed contacts only (absent = open), one-letter keys (PROTOCOL.md section 3)
SW_KEYS = {"H": "SW_HOME", "S": "SW_SEATED", "I": "SW_INDEX"}
SW_BY_NAME = {v: k for k, v in SW_KEYS.items()}


def tel_contact(tel: Optional[dict], name: str) -> bool:
    """True if the contact (SW_SEATED, SW_HOME, ... or its letter) is closed in this telemetry."""
    sw = (tel or {}).get("sw") or {}
    return bool(sw.get(SW_BY_NAME.get(name, name)))


def tel_seated(tel: Optional[dict]) -> bool:
    """SW_SEATED closed. As built it reads the dart only with the carriage home (mission.dart_seated)."""
    return tel_contact(tel, "SW_SEATED")


def tel_carriage_home(tel: Optional[dict]) -> bool:
    """Launch carriage fully forward (SW_HOME closed): at rest, or released."""
    return tel_contact(tel, "SW_HOME")

# the programs of the two boards that this code was tested with, the oldest one that fits first
BASE_FW = ("base-3.0.7", "base-3.0.8")
DART_FW = ("kedge-dart-v4.7", "kedge-dart-v4.8", "kedge-dart-v4.9", "kedge-dart-v5.0", "kedge-dart-v5.1", "kedge-dart-v5.2")   # without "ground" (4.9) every pull is gentle


def fw_age(fw: Any, tested: tuple = BASE_FW) -> str:
    """"" for a tested program (or none known), "old" for one before them or of another kind, "new" for one after them."""
    def num(x: Any) -> Optional[tuple]:
        m = re.match(tested[0].rstrip("0123456789.").replace(".", r"\.") + r"(\d+(?:\.\d+)*)", str(x))
        return tuple(int(n) for n in m.group(1).split(".")) if m else None
    if not fw:
        return ""
    v = num(fw)
    if v is None or v < num(tested[0]):
        return "old"
    return "new" if v > num(tested[-1]) else ""


def base_fw_text(fw: Any) -> str:
    """What to tell the operator about the program on the launcher's board, "" when it fits."""
    return {"old": f"The launcher's board has an old program ({fw}): its pull limits and stops do not fit. Load {BASE_FW[-1]} "
                   f"({BASE_FW[0]} fits too), see firmware/base/README.md.",
            "new": f"The launcher's board has a newer program ({fw}) than this code was tested with ({BASE_FW[-1]}).",
            "": ""}[fw_age(fw)]


class BaseError(Exception):
    """The base answered ok: false. .err holds the code (for example NOT_SEATED)."""

    def __init__(self, cmd: str, err: str, reply: Optional[dict] = None):
        super().__init__(f"base refused {cmd}: {err}")
        self.cmd, self.err, self.reply = cmd, err, reply or {}


class BaseTimeout(Exception):
    """No reply (or no awaited event) in time."""


class BaseDisconnected(Exception):
    """The serial link is down."""


# ---------------------------------------------------------------- transports
class PortBusy(OSError):
    """The serial port is held (exclusively) by another process."""


class SerialTransport:
    """pyserial on a device path (/dev/grappstar-base, /dev/ttyACM0, or a pty from the mock base)."""

    def __init__(self, port: str, baud: int = 115200):
        self.port, self.baud = port, baud
        self.ser = None
        self._buf = b""

    def open(self) -> None:
        """Open without resetting the board (review r2_J #11, round 4 #6). Linux raises DTR and RTS when the port
        opens, and pyserial then applies DTR before RTS. The ESP32-S3 USB-Serial-JTAG resets on DTR low with RTS
        high, so drop only RTS and keep DTR high: the lines go (1,1) -> (1,0), never (0,1).
        BENCH CHECK: no HELLO/BOOT event may appear when the Jetson connects (python3 -m grappstar base monitor)."""
        import serial  # pyserial, imported here so the rest works without it
        ser = serial.Serial()
        ser.port = self.port
        ser.baudrate = self.baud
        ser.timeout = 0.05
        ser.write_timeout = 1.0
        try:
            ser.dtr = True
            ser.rts = False
        except Exception:
            pass
        try:
            ser.exclusive = True        # flock: a second serve / base monitor / base cmd would split the lines
        except Exception:
            pass
        try:
            ser.open()
        except Exception as e:
            if "lock" in str(e).lower():
                raise PortBusy(f"port {self.port} busy: another grappstar process (serve, base monitor or base cmd) "
                               "has it open. Run only one at a time: stop the other one first") from e
            raise
        self.ser = ser
        self._buf = b""

    def readline(self, timeout: float = 0.2) -> Optional[bytes]:
        """One line without the newline, or None when nothing complete arrived in time."""
        t_end = time.monotonic() + timeout
        while True:
            i = self._buf.find(b"\n")
            if i >= 0:
                line, self._buf = self._buf[:i], self._buf[i + 1:]
                return line.rstrip(b"\r")
            if self.ser is None:
                raise BaseDisconnected("port closed")
            chunk = self.ser.read(self.ser.in_waiting or 1)   # raises SerialException when unplugged
            if chunk:
                self._buf += chunk
                if len(self._buf) > 64 * 1024:   # garbage with no newline: drop it
                    self._buf = b""
            elif time.monotonic() >= t_end:
                return None

    def write(self, data: bytes) -> None:
        if self.ser is None:
            raise BaseDisconnected("port closed")
        self.ser.write(data)
        self.ser.flush()

    def close(self) -> None:
        if self.ser is not None:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None


class PipeEnd:
    """One end of an in-process line pipe (used to connect BaseClient to MockBase without a pty)."""

    def __init__(self):
        self.rx: Deque[bytes] = collections.deque()
        self.cv = threading.Condition()
        self.peer: Optional["PipeEnd"] = None
        self.closed = False
        self.broken = False      # tests set this to simulate a pulled cable

    def open(self) -> None:
        if self.broken:
            raise BaseDisconnected("pipe broken")
        self.closed = False

    def readline(self, timeout: float = 0.2) -> Optional[bytes]:
        with self.cv:
            if self.broken:
                raise BaseDisconnected("pipe broken")
            if not self.rx:
                self.cv.wait(timeout)
            if self.broken:
                raise BaseDisconnected("pipe broken")
            return self.rx.popleft() if self.rx else None

    def write(self, data: bytes) -> None:
        if self.broken or self.peer is None:
            raise BaseDisconnected("pipe broken")
        p = self.peer
        with p.cv:
            for line in data.split(b"\n"):
                if line:
                    p.rx.append(line)
            p.cv.notify_all()

    def close(self) -> None:
        self.closed = True


def pipe_pair():
    a, b = PipeEnd(), PipeEnd()
    a.peer, b.peer = b, a
    return a, b


# ---------------------------------------------------------------- client
class BaseClient:
    """Thread-safe C1 client with reconnect.

    port: a device path (str) or a transport object with open/readline/write/close.
    on_tel(tel_dict) and on_evt(evt_dict) are called from the reader thread: keep them quick.
    """

    def __init__(self, port: Any = "/dev/grappstar-base", baud: int = 115200, timeout: float = DEFAULT_TIMEOUT,
                 on_tel: Optional[Callable[[dict], None]] = None, on_evt: Optional[Callable[[dict], None]] = None,
                 on_line: Optional[Callable[[str, dict], None]] = None, reconnect_s: float = 1.0,
                 keepalive_s: float = 0.0):
        self.transport = SerialTransport(port, baud) if isinstance(port, str) else port
        self.port_name = port if isinstance(port, str) else type(port).__name__
        self.timeout = timeout
        self.reconnect_s = reconnect_s
        self._tel_cbs: List[Callable[[dict], None]] = [on_tel] if on_tel else []
        self._evt_cbs: List[Callable[[dict], None]] = [on_evt] if on_evt else []
        self.on_line = on_line          # on_line(direction "rx"|"tx", obj) for the JSONL mission log
        self._lock = threading.RLock()
        self._wlock = threading.Lock()
        self._cv = threading.Condition(self._lock)
        self._next_id = 1
        self._pending: Dict[int, Optional[dict]] = {}
        self._events: Deque[dict] = collections.deque(maxlen=200)
        self._evt_seq = 0
        self.tel: Optional[dict] = None
        self.tel_t = 0.0                # time.time() of the latest telemetry
        self.rx_t = 0.0                 # time.time() of the latest line of any kind
        self.connected = False
        self.port_open = False
        self.session = 0                # increments at every link drop (and HELLO)
        self.errors = 0                 # bad lines seen
        self.reconnects = 0
        self.last_error = ""
        self.springs: Optional[int] = None   # launch springs fitted, as the base has it set (from its status)
        self.keepalive_s = float(keepalive_s)
        self._hellos = 0                # restarts of the base seen on this link
        self._ka_for = -1               # session + _hellos the watchdog was last set for
        self._ka_thread: Optional[threading.Thread] = None
        self.stop_owed = ""             # "stop" or "estop": sent, but the base has not said ok to it yet
        self._owed_thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    # ------------------------------------------------ lifecycle
    def start(self) -> "BaseClient":
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name="base-reader", daemon=True)
            self._thread.start()
            if self.keepalive_s > 0:
                self._ka_thread = threading.Thread(target=self._keepalive, name="base-keepalive", daemon=True)
                self._ka_thread.start()
        return self

    def _keepalive(self) -> None:
        """The host watchdog on the base: set it after every (re)connect and every restart of the base, then send a
        line every 0.4 s on a fixed schedule (a slow reply must not stretch the gap). The setting is left on when
        this program ends: a motor still running then stops by itself."""
        nxt = time.monotonic()
        while True:
            nxt = max(nxt + 0.4, time.monotonic())
            if self._stop.wait(max(0.0, nxt - time.monotonic())):
                return
            if not self.connected or self.stop_owed:       # an owed stop is sent by _pay_stop; no ping in between
                continue
            try:
                n = self.session + self._hellos
                if self._ka_for == n:
                    self.cmd("ping", timeout=0.35)
                else:
                    self.cmd("set", timeout=0.35, key="host_timeout_s", val=self.keepalive_s)
                    self._ka_for = n
                    self.status(timeout=0.35)
            except (BaseError, BaseTimeout, BaseDisconnected):
                pass
            except Exception:           # this thread must never end: without it every motion stops after 2.5 s
                log.exception("keep-alive")

    def close(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
        self.transport.close()
        self._set_connected(False)

    def add_tel_callback(self, cb: Callable[[dict], None]) -> None:
        self._tel_cbs.append(cb)

    def add_evt_callback(self, cb: Callable[[dict], None]) -> None:
        self._evt_cbs.append(cb)

    def wait_connected(self, timeout: float = 5.0) -> bool:
        with self._cv:
            return self._cv.wait_for(lambda: self.connected, timeout)

    def _set_connected(self, up: bool) -> None:
        with self._cv:
            if self.connected and not up:
                self.session += 1          # systest F8: a link drop is a session break for every pending wait
                # fail every waiting command now instead of letting each one time out
                for k in list(self._pending):
                    if self._pending[k] is None:
                        self._pending[k] = {"id": k, "ok": False, "err": "DISCONNECTED", "_disconnected": True}
            self.connected = up
            self._cv.notify_all()

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.transport.open()
                self.port_open = True
                # the link counts as up only after a valid C1 JSON line arrives (r3_N #7): a wrong board on the port
                # (the dart's XIAO has the same USB id) never gets a command
                log.info("port %s open, waiting for the base to speak C1", self.port_name)
                while not self._stop.is_set():
                    line = self.transport.readline(0.2)
                    if line is not None:
                        self._handle_line(line)
            except Exception as e:  # unplugged, reset, permission, missing device
                self.last_error = f"{type(e).__name__}: {e}"
                if self.connected:
                    log.warning("base link down: %s", self.last_error)
            finally:
                was = self.connected
                self.port_open = False
                self._set_connected(False)
                try:
                    self.transport.close()
                except Exception:
                    pass
            if self._stop.is_set():
                break
            if was:
                self.reconnects += 1
            self._stop.wait(self.reconnect_s)

    def _handle_line(self, raw: bytes) -> None:
        now = time.time()
        self.rx_t = now
        try:
            text = raw.decode("utf-8", errors="replace").strip()
            if not text:
                return
            if not text.startswith("{"):   # boot messages from the ESP32 ROM or debug prints: ignore
                return
            obj = json.loads(text)
            if not isinstance(obj, dict):
                raise ValueError("not an object")
            if not ("tel" in obj or "evt" in obj or "id" in obj):
                raise ValueError("not a C1 line")
        except Exception:
            self.errors += 1
            return
        if not self.connected:
            self._set_connected(True)
            log.info("base link up on %s", self.port_name)
            if self.stop_owed:
                self._pay_stop()        # STOP was pressed while the link was down: before anything else
        if len(raw) > MAX_LINE:
            log.debug("base line over %d bytes (%d)", MAX_LINE, len(raw))
        if self.on_line:
            try:
                self.on_line("rx", obj)
            except Exception:
                pass
        if obj.get("evt") == "HELLO":
            # the base restarted: every command still waiting for a reply failed (PROTOCOL.md section 4)
            with self._cv:
                self._hellos += 1
                for k in list(self._pending):
                    if self._pending[k] is None:
                        self._pending[k] = {"id": k, "ok": False, "err": "BASE_RESET", "_reset": True}
                self._cv.notify_all()
        if "id" in obj and ("ok" in obj or "err" in obj):
            # a reply (a status reply may also carry a tel object: it is a reply, not the telemetry stream)
            with self._cv:
                i = obj.get("id")
                if i is None:
                    # TOO_LONG / BAD_JSON / REPLY_OVERFLOW come back with id null: the firmware answers in order,
                    # so it belongs to the oldest command still waiting
                    waiting = [k for k, v in self._pending.items() if v is None]
                    if waiting:
                        i = min(waiting)
                if i in self._pending and self._pending[i] is None:
                    self._pending[i] = obj
                    self._cv.notify_all()
            return
        if "tel" in obj and isinstance(obj["tel"], dict):
            with self._cv:
                self.tel = obj["tel"]
                self.tel_t = now
                self._cv.notify_all()
            for cb in list(self._tel_cbs):
                try:
                    cb(obj["tel"])
                except Exception:
                    log.exception("telemetry callback failed")
        elif "evt" in obj:
            obj.setdefault("_t", now)
            with self._cv:
                self._evt_seq += 1
                obj["_seq"] = self._evt_seq
                self._events.append(obj)
                self._cv.notify_all()
            for cb in list(self._evt_cbs):
                try:
                    cb(obj)
                except Exception:
                    log.exception("event callback failed")
        elif "id" in obj:
            with self._cv:
                i = obj.get("id")
                if i in self._pending and self._pending[i] is None:
                    self._pending[i] = obj
                    self._cv.notify_all()

    # ------------------------------------------------ commands
    def cmd(self, name: str, timeout: Optional[float] = None, check: bool = True, **args: Any) -> dict:
        """Send one command and wait for its reply.

        Raises BaseDisconnected (link down), BaseTimeout (no reply), BaseError (ok false, when check is True).
        """
        timeout = self.timeout if timeout is None else timeout
        with self._cv:
            if self.stop_owed and name in MOTIONS:
                raise BaseDisconnected(f"{name} not sent: the last STOP is not confirmed by the base yet")
            if not self.connected:
                raise BaseDisconnected(f"base not connected ({self.last_error or 'no link yet'})")
            i = self._next_id
            self._next_id = 1 if self._next_id >= 1_000_000 else self._next_id + 1
            self._pending[i] = None
        msg = {"id": i, "cmd": name}
        msg.update({k: v for k, v in args.items() if v is not None})
        data = json.dumps(msg, separators=(",", ":")).encode()
        if len(data) > MAX_LINE:              # 256 bytes is legal (newline not counted)
            with self._cv:
                self._pending.pop(i, None)
            raise ValueError(f"command too long for C1 ({len(data)} bytes)")
        try:
            with self._wlock:
                self.transport.write(data + b"\n")
        except Exception as e:
            with self._cv:
                self._pending.pop(i, None)
            raise BaseDisconnected(f"write failed: {e}") from e
        if self.on_line:
            try:
                self.on_line("tx", msg)
            except Exception:
                pass
        with self._cv:
            got = self._cv.wait_for(lambda: self._pending.get(i) is not None, timeout)
            reply = self._pending.pop(i, None)
        if not got or reply is None:
            raise BaseTimeout(f"no reply to {name} in {timeout:.1f} s")
        if reply.get("_disconnected"):
            raise BaseDisconnected(f"link lost while waiting for {name}")
        if reply.get("_reset"):
            raise BaseError(name, "BASE_RESET", reply)
        if check and not reply.get("ok", False):
            raise BaseError(name, str(reply.get("err", "UNKNOWN")), reply)
        return reply

    # thin helpers, one per C1 command
    def ping(self, **kw) -> dict: return self.cmd("ping", **kw)
    def status(self, **kw) -> dict:
        r = self.cmd("status", **kw)
        self.springs = r.get("springs", self.springs)
        return r

    def stop(self, **kw) -> dict: return self._halt("stop", **kw)
    def estop(self, **kw) -> dict: return self._halt("estop", **kw)

    def _halt(self, name: str, owe: str = "", **kw) -> dict:
        """stop or estop. Owed (as owe, default name) from the first try until the base answers ok: true. An owed estop
        never becomes a mere stop."""
        with self._cv:
            self.stop_owed = "estop" if "estop" in (self.stop_owed, owe or name) else "stop"
        try:
            r = self.cmd(name, **kw)
            if r.get("ok"):
                self._halted(name)
            return r
        finally:
            if self.stop_owed:
                self._pay_stop()

    def _halted(self, name: str) -> None:
        """The base confirmed name: nothing is owed any more, unless ESTOP was pressed and this was only a stop."""
        with self._cv:
            if name == "estop" or self.stop_owed != "estop":
                self.stop_owed = ""

    def _pay_stop(self) -> None:
        """Send the owed stop again and again, in its own thread, while the link is up. When the link is down the
        next connect calls this again (and the base's own watchdog stops the motor meanwhile)."""
        with self._cv:
            if self._owed_thread is not None and self._owed_thread.is_alive():
                return
            self._owed_thread = threading.Thread(target=self._pay_loop, name="base-stop-owed", daemon=True)
            self._owed_thread.start()

    def _pay_loop(self) -> None:
        while self.stop_owed and not self._stop.is_set():
            if not self.connected and not self._cv_wait_connected(0.5):
                continue
            try:
                name = self.stop_owed or "stop"
                if self.cmd(name, timeout=0.4, check=False).get("ok"):
                    log.warning("owed %s confirmed by the base", name)
                    self._halted(name)
                    continue
            except (BaseTimeout, BaseError, BaseDisconnected):
                pass
            except Exception:
                log.exception("owed stop")
            self._stop.wait(0.1)

    def _cv_wait_connected(self, timeout: float) -> bool:
        with self._cv:
            return self._cv.wait_for(lambda: self.connected or self._stop.is_set(), timeout) and self.connected

    def clear(self, **kw) -> dict: return self.cmd("clear", **kw)
    def cock(self, **kw) -> dict:
        """Draw the launch spring to the cock stop in about 24 small steps, each followed by a take-up of the line the
        step made loose (about a minute in all; telemetry "step" counts). Events COCKED {seated}, then READY {taut,
        steps}. Needs the dart seated (SW_SEATED) at rest. Already drawn: only what is missing; already READY: COCKED
        and READY at once. There is no de-cock: a cocked launcher is emptied only by a shot. Treat the launcher as
        loaded from the moment this is sent."""
        return self.cmd("cock", **kw)

    def arm(self, **kw) -> Any:
        """Returns the fire token (a six digit int, valid_ms 3000, from base-3.0.8 on 10000). Needs READY (cocked and taken up) and the dart
        seated when the cock started (NOT_SEATED); with the bench option require_taut also a take-up that felt
        the line (NOT_TAUT)."""
        r = self.cmd("arm", **kw)
        if "token" not in r:
            raise BaseError("arm", "NO_TOKEN", r)
        return r["token"]

    def fire(self, token: Any, **kw) -> dict:
        """Fire with the token from arm (single use; a wrong token burns it). The base first draws the last bit in
        small steps: the release (FIRED {cock_deg, steps}) comes about 10 s later, up to half a minute, more than a
        minute after a restart with the launcher drawn. stop works until then. RESET at rest."""
        return self.cmd("fire", token=token, **kw)

    def cal_rest(self, force: bool = False, **kw) -> dict:
        """cal rest: declare the launcher empty and at rest (the operator looked; SW_HOME must read home unless
        force). Only after checking by eye: a wrong one on a drawn spring can FIRE on the next cock."""
        return self.cmd("cal", what="rest", force=bool(force), **kw)

    def cal_seated(self, **kw) -> dict:
        """cal seated: the operator confirms the dart is in the carriage and tied on while the launcher is drawn
        (after a restart the seated reading taken at the cock is lost)."""
        return self.cmd("cal", what="seated", **kw)

    def reel(self, duty: float = 1.0, max_n: Optional[float] = None, until: str = "stop",
             max_s: Optional[float] = None, **kw) -> dict:
        """Wind line in (wiper BACKWARD; the launcher must be at rest: NOT_AT_REST). duty 0 < d <= 1 (floor 0.27). max_n: the tension at the DART, at most
        50 N (BAD_ARG above). until: stop (reel in, LIMIT not holding at max_n), tension (the tow: HOLD at max_n),
        seated (retrieve: full duty to 1.5 m, then the approach until SEATED; DART_STUCK over max_n, default 20 N, or
        after max_s 5..600). Ends: SEATED, LIMIT, ABORTED (stop, timeout, host watchdog), FAULT."""
        if until not in ("seated", "tension", "stop"):
            raise ValueError("until must be stop, tension or seated")
        duty = round(max(0.0, min(1.0, float(duty))), 3)
        if duty <= 0:
            raise ValueError("reel duty must be above 0")
        args: Dict[str, Any] = dict(duty=duty, until=until)
        if max_n is not None:
            args["max_n"] = max_n
        if max_s is not None:
            args["max_s"] = max_s
        return self.cmd("reel", **args, **kw)

    def tow(self, max_n: Optional[float] = None, duty: float = 1.0, **kw) -> dict:
        """The tow: reel until tension. LIMIT {holding: true} and state HOLD at max_n (the worm holds the line)."""
        return self.reel(duty, max_n=max_n, until="tension", **kw)

    def retrieve(self, duty: float = 0.3, max_n: Optional[float] = None, max_s: Optional[float] = None, **kw) -> dict:
        """Reel the dart home and into the carriage (needs the launcher at rest): SEATED, or FAULT DART_STUCK."""
        return self.reel(duty, max_n=max_n, until="seated", max_s=max_s, **kw)

    def creep(self, slack_m: Optional[float] = None, max_n: Optional[float] = None, **kw) -> dict:
        """The gentle wind-in while the dart drills. creep(slack_m=0.6) starts it: up to slack_m of loose line at about
        3 cm/s, then short pulses of about 10 mm, 12.5 mm/s on average, at most 0.15 m. creep() without slack_m
        keeps it alive: the base stops by itself 1.5 s after the last one, and NOT_RUNNING says it has ended. Event
        CREEP {why: length | tension | host silent | carriage off its stop, wound_m, tension_n}. stop() ends it."""
        args = {k: v for k, v in (("slack_m", slack_m), ("max_n", max_n)) if v is not None}
        return self.cmd("creep", **args, **kw)

    def jog(self, direction: int, ms: int = 300, **kw) -> dict:
        """Deadman jog of the wiper: send it again before it ends to keep it running. 1 = FORWARD (only at rest, and only
        until the carriage leaves its stop: cock does the rest), -1 = BACKWARD (line in, stops at 10 N)."""
        if direction not in (1, -1):
            raise ValueError("jog: dir 1|-1")
        return self.cmd("jog", dir=direction, ms=int(ms), **kw)

    def cal(self, what: str, **kw) -> dict: return self.cmd("cal", what=what, **kw)
    def set(self, key: str, val: Any, **kw) -> dict:
        r = self.cmd("set", key=key, val=val, **kw)
        if key == "springs" and r.get("ok"):
            self.springs = int(val)
        return r

    def get(self, key: str, **kw) -> dict: return self.cmd("get", key=key, **kw)

    def safe_stop(self) -> bool:
        """Best-effort stop that never raises (for abort paths). True only when the base said ok: true. Otherwise the
        stop stays owed and is sent again until the base confirms it (stop_owed)."""
        for c in ("stop", "estop"):
            try:
                if self._halt(c, owe="stop", timeout=0.5, check=False).get("ok"):      # (estop latches: only a second try)
                    return True
            except Exception:
                continue
        return False

    # ------------------------------------------------ waiting
    def event_mark(self) -> int:
        """Sequence number of the latest event; pass it to wait_event(since=...) to ignore older events."""
        with self._cv:
            return self._evt_seq

    def events(self, since: int = 0) -> List[dict]:
        with self._cv:
            return [e for e in self._events if e["_seq"] > since]

    def wait_event(self, names, timeout: float, since: Optional[int] = None,
                   fail_on_fault: bool = True, pred: Optional[Callable[[dict], bool]] = None,
                   fail_on_not_ok: bool = True, fail_on_abort: bool = True,
                   session: Optional[int] = None) -> dict:
        """Wait for an event named in names (str or tuple) newer than since.

        Raises BaseError for: a FAULT event (err = fault code), an awaited event with "ok": false (err = its err;
        the event is in .reply), an ABORTED event (err "ABORTED", the
        motion was stopped, timed out or the host watchdog fired) and a HELLO (err "BASE_RESET": the base
        restarted). FAULT, ok false and ABORTED can be switched off; an event named in names is returned.
        """
        if isinstance(names, str):
            names = (names,)
        since = self.event_mark() if since is None else since
        session = self.session if session is None else session
        t_end = time.monotonic() + timeout
        with self._cv:
            while True:
                if not self.connected or self.session != session:
                    raise BaseError("wait", "BASE_RESET", {"why": "link dropped while waiting"})
                for e in self._events:
                    if e["_seq"] <= since:
                        continue
                    name = e.get("evt")
                    if name in names and (pred is None or pred(e)):
                        if fail_on_not_ok and e.get("ok") is False:
                            raise BaseError(str(name), str(e.get("err") or "NOT_OK"), e)
                        return e
                    if fail_on_fault and name == "FAULT" and "FAULT" not in names:
                        raise BaseError("wait", str(e.get("code") or e.get("fault") or "FAULT"), e)
                    if fail_on_abort and name == "ABORTED" and "ABORTED" not in names:
                        raise BaseError("wait", "ABORTED", e)
                    if name == "HELLO" and "HELLO" not in names:
                        raise BaseError("wait", "BASE_RESET", e)
                left = t_end - time.monotonic()
                if left <= 0:
                    raise BaseTimeout(f"no {'/'.join(names)} event in {timeout:.1f} s")
                self._cv.wait(min(left, 0.5))

    def wait_tel(self, pred: Callable[[dict], bool], timeout: float, what: str = "condition",
                 fail_on_fault: bool = True, session: Optional[int] = None) -> dict:
        """Wait until pred(telemetry) is true. A telemetry fault raises BaseError; a link drop raises BASE_RESET."""
        session = self.session if session is None else session
        t_end = time.monotonic() + timeout
        with self._cv:
            while True:
                if not self.connected or self.session != session:
                    raise BaseError("wait", "BASE_RESET", {"why": "link dropped while waiting"})
                t = self.tel
                if t is not None:
                    if pred(t):
                        return t
                    if fail_on_fault and t.get("fault"):
                        raise BaseError("wait", str(t["fault"]), {"tel": t})
                left = t_end - time.monotonic()
                if left <= 0:
                    raise BaseTimeout(f"base: timed out waiting for {what}")
                self._cv.wait(min(left, 0.5))

    def link(self) -> dict:
        """Link summary for the operator page."""
        now = time.time()
        age = round(now - self.tel_t, 2) if self.tel_t else None
        silent = self.connected and max(self.rx_t, self.tel_t) > 0 and now - max(self.rx_t, self.tel_t) > TEL_OLD_S
        return {"connected": self.connected and not silent, "port": self.port_name, "tel_age_s": age,
                "stop_owed": self.stop_owed, "silent": silent,
                "errors": self.errors, "reconnects": self.reconnects, "last_error": self.last_error}


def open_base(port: str, **kw) -> BaseClient:
    """Convenience: BaseClient(port).start() and wait briefly for the link."""
    c = BaseClient(port, **kw).start()
    c.wait_connected(3.0)
    return c


if os.environ.get("GRAPPSTAR_DEBUG"):
    logging.basicConfig(level=logging.DEBUG)
