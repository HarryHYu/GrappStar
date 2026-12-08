"""Simulated D51 base station that speaks contract C1 like the real firmware (firmware/base/grappstar_base/base_logic.h,
fw "base-2.0.0", base/spec/D51.md): one wiper, FORWARD cocks and fires, BACKWARD winds the spincast reel. Fixed rail,
no drum, no aim, no load cell.

Run it in-process (connected to BaseClient through a pipe) or on a pseudo terminal so the real client (or a terminal
program) can open it like the USB port:

  python3 -m grappstar mockbase --pty        # prints /dev/pts/N; then: python3 -m grappstar base --port /dev/pts/N status

Commands, refusals, events, telemetry keys, states and phases follow base_logic.h. jetson/tools/basesim runs the real
firmware logic for comparison. The mechanics are simplified:

- Launch (FORWARD): "cock" draws the carriage to the cock stop (395 wiper deg from rest; SW_HOME opens at 9), then
  the take-up winds the cock slack in (BACKWARD at 30 percent until takeup_m, 0.26 m, of line is wound since the cock
  ended, or earlier when the tension reaches takeup_n, 3 N): COCKED {seated}, then READY {taut, by, wound_m}. "fire" runs on to the release (432.7: FIRED, the World's dart flies) and resets to rest (RESET).
- Reel (BACKWARD, the rotor at 1.25 x the wiper winds at the spool pack radius): "reel" until stop (LIMIT, not
  holding, at max_n), "tow" / reel until tension (LIMIT holding, state HOLD), "retrieve" / reel until seated (full duty
  down to 1.5 m of line, then 30 percent until the dart seats in the carriage: SEATED; FAULT DART_STUCK over max_n,
  default 20 N, or after max_s). The tension comes from the attached World (dart seated, flying, free, anchored).
- Faults: inject_fault(code) or arm one with fail_next[cmd] = code (raised part way through that command's motion).

Times run on a scaled clock (time_scale) so tests can go faster than real life.
"""
from __future__ import annotations

import json
import math
import os
import random
import threading
import time
from typing import Any, Callable, Dict, Optional

from .base import MAX_LINE, PipeEnd, pipe_pair, tow_cap_n

FW = "base-2.0.0"


_PARAMS_GEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "firmware", "base",
                           "grappstar_base", "params_gen.h")


def _params_gen() -> Dict[str, Any]:
    """Every scalar #define of firmware/base/grappstar_base/params_gen.h (numbers as float, strings as str): the mock
    reads the spec numbers the firmware is built with, so a params regenerate moves both together."""
    out: Dict[str, Any] = {}
    try:
        with open(_PARAMS_GEN, encoding="utf-8") as f:
            for line in f:
                parts = line.split(None, 2)
                if len(parts) < 3 or parts[0] != "#define":
                    continue
                v = parts[2].strip()
                if v.startswith('"'):
                    out[parts[1]] = v.split('"')[1]
                else:
                    try:
                        out[parts[1]] = float(v.rstrip("f"))
                    except ValueError:
                        pass
    except OSError:
        pass
    return out


_P = _params_gen()


def _p(name: str, default: float) -> float:
    v = _P.get(name)
    return float(v) if isinstance(v, (int, float)) else default


PARAMS_VERSION = str(_P.get("P_VERSION", "1.6.0-D51"))

STATES = ("IDLE", "READY", "COCK", "TAKE_UP", "FIRE", "REEL", "TOW", "RETRIEVE", "HOLD", "JOG", "FAULT")
PHASES = ("REST", "COCKING", "COCKED", "FIRING", "RESETTING")
FAULTS = ("STALL", "OVERCURRENT", "ANGLE_SENSOR", "SWITCH_DISAGREE", "BROWNOUT", "BAD_STATE", "DART_STUCK")
SW_KEYS = {"H": "SW_HOME", "S": "SW_SEATED", "I": "SW_INDEX"}
# ---- wiper (45 rpm free = 270 deg/s at full duty)
N0_DPS = 270.0
# ---- shot cycle (wiper deg forward from rest, one big gear turn per shot; params D51 via params_gen.h)
CYCLE_DEG = _p("P_D51_SHOT_CYCLE_DEG", 553.8)
HOME_OPEN_DEG = _p("P_D51_SHOT_HOME_OPEN_DEG", 9.0)
COCK_STOP_DEG = _p("P_D51_SHOT_COCK_STOP_DEG", 395.0)
RELEASE_DEG = _p("P_D51_SHOT_RELEASE_DEG", 432.7)
REST_EARLY_DEG = 25.0           # the reset stops this far before the rest
COCK_SLOW_DEG = 60.0
STROKE_M = 0.2409               # carriage travel from the first tooth to the release
TOKEN_S = 3.0
JOG_MAX_MS = 1500
# ---- reel: rotor turns per wiper turn, line wound at the spool pack radius (params D51: 1.25, 18 mm empty, 25.5 mm
# full, 20 m)
ROTOR_RATIO = _p("P_D51_REEL_ROTOR_RATIO", 1.25)
R_EMPTY = _p("P_D51_REEL_SPOOL_R_EMPTY", 18.0) / 1000.0
R_FULL = _p("P_D51_REEL_SPOOL_R_FULL", 25.5) / 1000.0
LINE_TOTAL_M = _p("P_D51_REEL_LINE_M", 20.0)
TAKEUP_DUTY, TAKEUP_M = 77 / 255.0, 0.26
APPROACH_DUTY, SEAT_SLOW_M = 77 / 255.0, 1.5
LINE_K = 400.0                  # N per metre once an anchored line is taut
SEAT_K = 3000.0                 # N per metre once the dart presses the pusher
LIMIT_N = _p("P_D51_TENSION_TOW_LIMIT_N", 40.0)
LIMIT_MAX_N = _p("P_D51_TENSION_TOW_LIMIT_MAX_N", 50.0)
APPROACH_N = _p("P_D51_TENSION_APPROACH_N", 20.0)
TAKEUP_N = _p("P_D51_TENSION_TAKEUP_N", 3.0)
JOG_MAX_N = 10.0
K_N_PER_A = _p("P_D51_TENSION_K_N_PER_A", 13.2)
TOW_CAP_M40 = _p("P_D51_TENSION_TOW_CAP_M_N40", 1.6)   # D51g close-tow cap: 40 N only with the dart beyond this
TOW_CAP_M50 = _p("P_D51_TENSION_TOW_CAP_M_N50", 2.4)   # ... 50 N beyond this
RAIL_DEG = _p("P_D51_RAIL_DEG", 34.0)
TENSION_OFFSET_N = _p("P_D51_TENSION_OFFSET_N", -1.5)
TENSION_IGNORE_S = 0.08
REEL_MIN_DUTY = 70 / 255.0
REEL_MAX_S = 240.0
MPS_PER_DUTY, MPS_OFF = 0.13, 0.01   # config.h: slowest line speed = 0.13 x duty - 0.01 m/s
APPROACH_MIN_S, APPROACH_UNKNOWN_S = 20.0, 600.0
# ---- power, protocol
VBAT_PRESENT, VBAT_LOW = 6.0, 9.9
TEL_SLOW_S, TEL_FAST_S = 0.10, 0.05
FACTORY = dict(limit_n=LIMIT_N, k_n_per_a=K_N_PER_A, tension_offset_n=TENSION_OFFSET_N,
               free_a=_p("P_WIPER_FREE_A", 1.5), amps_per_volt=12.5, offset_a=0.0,
               trip_a=_p("P_D51_TRIPS_A_REEL_IN", 5.0), cock_trip_a=_p("P_D51_TRIPS_A_COCK", 6.5),
               tow_trip_a=_p("P_D51_TRIPS_A_TOW", 6.5), vbat_low=VBAT_LOW, cock_stop_deg=COCK_STOP_DEG,
               takeup_n=TAKEUP_N, takeup_m=TAKEUP_M)
KEY_RANGES = dict(limit_n=(1, LIMIT_MAX_N), k_n_per_a=(0.1, 200), tension_offset_n=(-50, 50), free_a=(0, 10),
                  amps_per_volt=(1, 200), offset_a=(0, 5), line_m=(0, 100), trip_a=(3, 19), cock_trip_a=(3, 19),
                  tow_trip_a=(3, 19), vbat_low=(6, 12), cock_stop_deg=(300, RELEASE_DEG - 30), takeup_n=(0.5, 15),
                  takeup_m=(0.05, 1.0), host_timeout_s=(0, 600))
LIVE_KEYS = ("k_n_per_a", "tension_offset_n", "free_a", "amps_per_volt", "offset_a", "trip_a", "cock_trip_a",
             "tow_trip_a", "cock_stop_deg", "takeup_n", "takeup_m")


def r_pack(line_out_m: Optional[float]) -> float:
    """Spool pack radius (m) with line_out_m off the spool (None: the empty spool, as the firmware assumes)."""
    on = 0.0 if line_out_m is None else min(max(LINE_TOTAL_M - line_out_m, 0.0), LINE_TOTAL_M)
    return math.sqrt(R_EMPTY ** 2 + (R_FULL ** 2 - R_EMPTY ** 2) * on / LINE_TOTAL_M)


def line_mps(duty: float, line_out_m: Optional[float] = 3.0) -> float:
    """Line speed winding a light load at a duty."""
    return duty * N0_DPS * ROTOR_RATIO / 360.0 * 2 * math.pi * r_pack(line_out_m)


def approach_s(line_m: Optional[float], duty: float = APPROACH_DUTY) -> float:
    """retrieve time limit (base_logic.h cmdReel): the longer of 20 s and 10 + 1.5 x (the fast part at full duty plus
    the last 1.5 m at the approach duty) at the slowest line speed; 600 s with line_m unknown."""
    if line_m is None:
        return APPROACH_UNKNOWN_S
    v_fast = max(0.02, MPS_PER_DUTY * 1.0 - MPS_OFF)
    v = max(0.02, MPS_PER_DUTY * max(duty, REEL_MIN_DUTY) - MPS_OFF)
    fast = max(0.0, line_m - SEAT_SLOW_M)
    return min(600.0, max(APPROACH_MIN_S, 10.0 + 1.5 * fast / v_fast + 1.5 * min(line_m, SEAT_SLOW_M) / v))


def _n(v: Optional[float], dec: int):
    if v is None or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    r = round(float(v), dec)
    return int(r) if r == int(r) else r


def _dump(obj: dict) -> str:
    return json.dumps(obj, separators=(",", ":"))


class World:
    """What the line is attached to. The default is a dart sitting in the carriage.

    dart: "seated" (in the carriage), "flying", "free" (on the ground, not anchored), "anchored".
    slack_m: line that must come in before the line goes taut (anchored dart).
    """

    def __init__(self):
        self.dart = "seated"
        self.slack_m = 0.3
        self.flight: Optional[Callable[[float], float]] = None   # t since fire -> line out (m); None = default
        self.on_fire: Optional[Callable[[], None]] = None
        self.drag_free_n = 2.0      # pull needed to drag a free dart home

    def default_flight(self, t: float) -> float:
        """Line out after fire: the dart lands at about 4.2 m (34 deg rail) after about 1 s."""
        return min(4.2, 7.0 * t * (1.0 - 0.25 * t)) if t < 1.0 else 4.2


class MockBase:
    def __init__(self, transport: Any = None, time_scale: float = 1.0, load_cell: bool = False,
                 world: Optional[World] = None, seed: int = 0, tel_hz: float = 10.0, fresh: bool = False,
                 seat_ends_any_reel: bool = False, drum_at: str = ""):
        """fresh=True: a new build with no flash record (the rest position in the gap unknown). load_cell, drum_at
        and seat_ends_any_reel are accepted for older callers and ignored (D51 has no load cell and no drum)."""
        if transport is None:
            transport, self.client_end = pipe_pair()
        else:
            self.client_end = None
        self.tr = transport
        self.scale = float(time_scale)
        self.load_cell = False
        self.world = world or World()
        self.rng = random.Random(seed)
        self.tel_hz = tel_hz
        self.lock = threading.RLock()
        self._txlock = threading.Lock()
        # ---- live state (firmware names in comments)
        self.state = "IDLE"
        self.fault: Optional[str] = None
        self.fault_why = ""
        self.fault_present = False          # test hook: clear answers STILL_PRESENT while True
        self.booted = False
        self.phase = "REST"
        self.cock_deg = 0.0                 # truth: launch train angle inside the shot cycle
        self.cock_known = not fresh
        self.phase_hint = -1.0              # (kept for older tests)
        self.taken_up = False
        self.taut = False
        self.near_release = False
        self.seated_at_cock = False         # seatedAtCock: SW_SEATED read as the cock started (counts while drawn)
        self.slack_cock = 0.0               # line slack made by the cock (m)
        self.tu_wound_m = 0.0               # line wound since the cock ended (the take-up counts from there)
        self.token: Optional[int] = None
        self.token_t = 0.0
        self.token_expired = False
        self.line_m = 0.0                   # truth: line out (m)
        self.line_est = 0.0                 # firmware estimate (lineM)
        self.line_known = True
        self.tension = 0.0                  # truth: line tension at the dart (N)
        self.wiper_deg = 0.0
        self.rpm = 0.0
        self.amps = 0.0
        self.peak_a = 0.0
        self.edges = 0
        self.vbat0 = 12.4
        self.vbat = 12.4
        self.require_seated = True
        self.require_taut = False           # bench option (the take-up stops by wound length)
        self.vbat_wired = True
        self.settings: Dict[str, float] = dict(FACTORY, host_timeout_s=0.0)
        self.ev_drops = 0
        self.tension_cal = False
        self.hold_tow = False
        self.last_rx_t = 0.0                # sim time of the last line from the host (host watchdog)
        self.commands = self._commands()
        self._defer: Optional[list] = None  # events raised while a command is handled, sent after its reply
        self.op: Dict[str, Any] = {}
        self._seat_prev = self.seat_contact()
        self.t_fire: Optional[float] = None
        # ---- test hooks
        self.fail_next: Dict[str, str] = {}   # command name -> fault code raised part way through its motion
        self.ignore: set = set()              # command names that get no reply (timeout tests)
        self.silent = False                   # stop sending telemetry
        self.received: list = []              # every command object received
        self.tx_max = 0                       # longest line sent (bytes, without the newline)
        self.sim_t = 0.0
        self._stop = threading.Event()
        self._threads: list = []

    # ------------------------------------------------ views
    def home_closed(self) -> bool:
        """SW_HOME: the carriage on its front stop (at rest, or released and resetting)."""
        return self.phase in ("REST", "RESETTING") or self.cock_deg < HOME_OPEN_DEG

    def seat_contact(self) -> bool:
        """SW_SEATED: the dart on the pusher, readable only with the carriage home."""
        return self.world.dart == "seated" and self.home_closed()

    def seated_ok(self) -> bool:
        return self.seat_contact() or (self.phase in ("COCKING", "COCKED") and self.seated_at_cock)

    def ready(self) -> bool:
        return self.phase == "COCKED" and self.taken_up

    def drawn(self) -> bool:
        return self.phase in ("COCKING", "COCKED", "FIRING")

    def sw(self) -> dict:
        d = {}
        if self.home_closed():
            d["H"] = 1
        if self.seat_contact():
            d["S"] = 1
        if (self.wiper_deg % 60.0) < 24.0:
            d["I"] = 1
        return d

    def moving(self) -> bool:
        return self.state not in ("IDLE", "HOLD", "FAULT")

    def state_name(self) -> str:
        return "READY" if self.state == "IDLE" and self.ready() else self.state

    def cock_stop(self) -> float:
        return min(self.settings["cock_stop_deg"], RELEASE_DEG - 30.0)

    def k_now(self) -> float:
        if self.line_known:
            return self.settings["k_n_per_a"] * R_FULL / r_pack(self.line_est)
        return self.settings["k_n_per_a"] * R_FULL / r_pack(0.0 if self.seat_contact() else None)

    # ------------------------------------------------ threads
    def start(self) -> "MockBase":
        self._send({"evt": "HELLO", "fw": FW, "reset": "POWERON", "pwm": True})
        for fn, name in ((self._rx_loop, "mock-base-rx"), (self._sim_loop, "mock-base-sim")):
            th = threading.Thread(target=fn, name=name, daemon=True)
            th.start()
            self._threads.append(th)
        return self

    def stop(self) -> None:
        self._stop.set()
        for th in self._threads:
            th.join(timeout=1)
        try:
            self.tr.close()
        except Exception:
            pass

    def _send_line(self, line: str) -> None:
        self.tx_max = max(self.tx_max, len(line))
        try:
            with self._txlock:
                self.tr.write(line.encode() + b"\n")
        except Exception:
            pass

    def _send(self, obj: dict) -> None:
        self._send_line(_dump(obj))

    def _rx_loop(self) -> None:
        while not self._stop.is_set():
            try:
                line = self.tr.readline(0.1)
            except Exception:
                time.sleep(0.05)
                continue
            if not line:
                continue
            with self.lock:
                self._defer = []           # the reply to a command is written before any event that command caused
                try:
                    reply = self.handle_line(line)
                except Exception as e:  # never crash the mock
                    reply = _dump({"id": None, "ok": False, "err": "BAD_ARG", "msg": str(e)[:60]})
                deferred, self._defer = self._defer, None
                if reply is not None:
                    self._send_line(reply)
                for ev in deferred:
                    self._send_line(ev)

    def _sim_loop(self) -> None:
        dt_real = 0.02
        last_tel = 0.0
        while not self._stop.is_set():
            time.sleep(dt_real)
            with self.lock:
                self.step(dt_real * self.scale)
                period = (TEL_FAST_S if self.moving() else TEL_SLOW_S) * 10.0 / self.tel_hz
                now = time.monotonic()
                line = None
                if not self.silent and now - last_tel >= period * 0.999:
                    last_tel = now
                    line = self.telemetry_line()
            if line:
                self._send_line(line)

    def now_ms(self) -> int:
        return int(self.sim_t * 1000)

    # ------------------------------------------------ telemetry and events
    def telemetry(self, lean: bool = False) -> dict:
        d1, d2 = (0, 1) if lean else (1, 2)
        winding = self.state in ("TOW", "HOLD", "REEL", "RETRIEVE", "TAKE_UP") or (
            self.state == "JOG" and self.op.get("dir") == -1)
        tel: Dict[str, Any] = {
            "state": self.state_name(), "phase": self.phase,
            "cock_deg": _n(self.cock_deg, d1) if self.cock_known else None,
            "wiper_deg": _n(self.wiper_deg, d1), "rpm": _n(self.rpm, d1), "amps": _n(self.amps, d1),
            "line_m": _n(self.line_est, d2) if self.line_known else None,
            "tension_n": _n(self.tension, d1) if winding else None,
            "sw": self.sw(), "fault": self.fault, "vbat": _n(self.vbat, 1) if self.vbat_wired else None}
        if lean:
            tel = {k: v for k, v in tel.items() if v is not None}
            tel["lean"] = True
        return tel

    def telemetry_line(self) -> str:
        for lean in (False, True):
            s = _dump({"tel": self.telemetry(lean)})
            if len(s) <= MAX_LINE:
                return s
        return _dump({"tel": {"state": self.state_name(), "phase": self.phase, "fault": self.fault, "trunc": True}})

    def evt(self, name: str, **kw) -> None:
        d = {"evt": name, "t": self.now_ms()}
        d.update(kw)
        s = _dump(d)
        s = s if len(s) <= MAX_LINE else '{"evt":"OVERFLOW"}'
        if self._defer is not None:
            self._defer.append(s)
        else:
            self._send_line(s)

    # ------------------------------------------------ faults
    def _settle_phase(self) -> None:
        if self.phase == "FIRING":
            self.phase, self.near_release = "COCKED", True
        elif self.phase == "RESETTING":
            self.phase = "REST"
        if self.phase == "COCKING" and self.cock_deg >= self.cock_stop() - 1:
            self.phase = "COCKED"
        if self.phase == "REST":
            self.near_release = False

    def raise_fault(self, code: str, drum_to_neutral: bool = True, why: Optional[str] = None) -> None:
        if self.state == "FAULT":
            return
        self.fault, self.fault_why = code, why or f"injected {code}"
        self._settle_phase()
        self.token = None
        self.evt("FAULT", code=code, why=self.fault_why)
        if code == "STALL":
            self.evt("STALL")
        self.state, self.op = "FAULT", {}
        self.rpm = self.amps = 0.0

    def inject_fault(self, code: str, present: bool = False, why: Optional[str] = None) -> None:
        with self.lock:
            self.fault_present = present
            self.raise_fault(code, why=why)

    # ------------------------------------------------ the plant step
    def step(self, dt: float) -> None:
        while dt > 0:
            h = min(dt, 0.01)
            self._substep(h)
            dt -= h

    def _substep(self, dt: float) -> None:
        self.sim_t += dt
        if not self.booted and self.sim_t >= 0.06:
            self.booted = True
            self.evt("BOOT", fw=FW, record=True, was_moving=False, phase=self.phase, cock_known=self.cock_known,
                     ready=self.ready(), home=self.home_closed(), seated=self.seat_contact())
        self._world_step(dt)
        if self.token is not None and self.sim_t - self.token_t > TOKEN_S:
            self.token, self.token_expired = None, True
        hto = self.settings.get("host_timeout_s", 0.0)
        if hto > 0 and self.moving() and self.sim_t - self.last_rx_t > hto:
            self._cmd_stop(False)
            self.evt("ABORTED", what="HOST", why="host silent")
            self.last_rx_t = self.sim_t
        st = self.state
        if st == "COCK":
            self._cock_step(dt)
        elif st == "TAKE_UP":
            self._takeup_step(dt)
        elif st == "FIRE":
            self._fire_step(dt)
        elif st in ("REEL", "TOW", "RETRIEVE"):
            self._reel_step(dt)
        elif st == "JOG":
            self._jog_step(dt)
        if self.state in ("IDLE", "HOLD", "FAULT"):
            self.rpm = self.amps = 0.0
        self.vbat = self.vbat0 - 0.05 * self.amps

    def _world_step(self, dt: float) -> None:
        w = self.world
        if w.dart == "flying" and self.t_fire is not None:
            f = w.flight or w.default_flight
            self.line_m = max(self.line_m, f(self.sim_t - self.t_fire))
        seat = self.seat_contact()
        if seat and not self._seat_prev and self.state == "RETRIEVE":
            self._end_motion()
            self.line_est, self.line_known, self.line_m = 0.0, True, 0.0
            self.evt("SEATED")
        self._seat_prev = seat

    def _maybe_fail(self, name: str) -> bool:
        code = self.fail_next.get(name)
        if code and self.op.get("t", 0) > 0.2:
            del self.fail_next[name]
            self.raise_fault(code, why=f"injected {code} during {name}")
            return True
        return False

    def _wiper(self, direction: int, duty: float, dt: float, load_a: float = 0.0) -> float:
        dps = N0_DPS * duty * (0.7 if load_a > 2.0 else 1.0)
        self.wiper_deg += direction * dps * dt
        self.rpm = direction * dps / 6.0
        self.amps = self.settings["free_a"] + load_a
        self.peak_a = max(self.peak_a, self.amps)
        self.op["t"] = self.op.get("t", 0.0) + dt
        return dps * dt

    def _end_motion(self) -> None:
        self.state, self.op = "IDLE", {}
        self.rpm = self.amps = 0.0

    # ---- launch
    def _cock_step(self, dt: float) -> None:
        if self._maybe_fail("cock"):
            return
        duty = 140 / 255.0 if self.cock_deg >= self.cock_stop() - COCK_SLOW_DEG else 1.0
        before = self.cock_deg
        self.cock_deg += self._wiper(1, duty, dt, load_a=2.0 + 1.2 * max(0.0, self.cock_deg) / RELEASE_DEG)
        if before < HOME_OPEN_DEG <= self.cock_deg:
            self.phase, self.cock_known = "COCKING", True
        if self.world.dart == "seated":
            self.slack_cock = STROKE_M * max(0.0, self.cock_deg - HOME_OPEN_DEG) / (RELEASE_DEG - HOME_OPEN_DEG)
        if self.cock_deg >= self.cock_stop() - 1.0:
            self.phase = "COCKED"
            self.evt("COCKED", ok=True, cock_deg=_n(self.cock_deg, 1), seated=self.seated_at_cock)
            self.tu_wound_m = 0.0
            self._start_takeup()

    def _start_takeup(self) -> None:
        self.state, self.op = "TAKE_UP", {"wound": 0.0, "t": 0.0}
        self.taut = False

    def _takeup_step(self, dt: float) -> None:
        if self._maybe_fail("cock"):
            return
        d = self._wiper(-1, TAKEUP_DUTY, dt)
        self.op["wound"] += d
        line = d * ROTOR_RATIO / 360.0 * 2 * math.pi * r_pack(self.line_m)
        self.tu_wound_m += line
        if self.world.dart == "seated":
            self.slack_cock -= line
            self.tension = max(0.0, -self.slack_cock * SEAT_K)
        else:
            self.tension = self.world.drag_free_n if self.world.dart == "free" else 0.0
        if self.op["t"] > TENSION_IGNORE_S and self.tension >= self.settings["takeup_n"]:
            self.taut = True
        if self.taut or self.tu_wound_m >= self.settings["takeup_m"]:
            self.taken_up = True
            self._end_motion()
            self.evt("READY", ok=True, taut=self.taut, tension_n=_n(self.tension, 1),
                     by="tension" if self.taut else "length", wound_m=_n(self.tu_wound_m, 3))

    def _fire_step(self, dt: float) -> None:
        if self.phase == "FIRING":
            if self._maybe_fail("fire"):
                return
            before = self.cock_deg
            self.cock_deg += self._wiper(1, 1.0, dt, load_a=3.0)
            if before < RELEASE_DEG <= self.cock_deg:
                self.phase = "RESETTING"
                self.evt("FIRED", cock_deg=_n(self.cock_deg, 1) if self.cock_known else None)
                self.cock_known = True
                self.taken_up = self.taut = self.seated_at_cock = self.near_release = False
                self.tu_wound_m = 0.0
                self.line_known = False
                self.t_fire = self.sim_t
                if self.world.dart == "seated":
                    self.world.dart = "flying"
                    if self.world.on_fire:
                        self.world.on_fire()
        elif self.phase == "RESETTING":
            self.cock_deg += self._wiper(1, 200 / 255.0, dt, load_a=0.5)
            if self.cock_deg >= CYCLE_DEG - REST_EARLY_DEG:
                self.cock_deg -= CYCLE_DEG
                self.phase = "REST"
                self._end_motion()
                self.evt("RESET", ok=True)

    # ---- reel
    def _tension_after(self, wound_m: float) -> float:
        w = self.world
        if w.dart == "seated":
            self.slack_cock -= wound_m
            return max(0.0, -self.slack_cock * SEAT_K) if self.drawn() else max(0.0, -self.slack_cock * SEAT_K)
        if w.dart == "anchored":
            w.slack_m -= wound_m
            return max(0.0, -w.slack_m * LINE_K)
        if w.dart == "free":
            self.line_m = max(0.0, self.line_m - wound_m)
            if self.line_m <= 0.0:
                if self.home_closed():
                    w.dart, self.slack_cock = "seated", 0.0
                    return 0.0
                return 60.0                      # jammed at a drawn carriage
            return w.drag_free_n
        return 0.0

    def _reel_step(self, dt: float) -> None:
        name = {"REEL": "reel", "TOW": "reel", "RETRIEVE": "retrieve"}[self.state]
        if self._maybe_fail(name) or (self.state == "TOW" and self._maybe_fail("tow")):
            return
        o = self.op
        if self.state == "RETRIEVE":
            fast = self.line_known and self.line_est > SEAT_SLOW_M
            duty = 1.0 if fast else o["approach_duty"]
            if o["t"] > o["max_s"]:
                self.raise_fault("DART_STUCK", why=f"final approach: no SW_SEATED in {int(o['max_s'])} s")
                return
        elif self.state == "TOW":
            duty = REEL_MIN_DUTY if self.tension > 0.25 * o["max_n"] else o["duty"]
        else:
            duty = o["duty"]
        if self.state != "RETRIEVE" and o["max_n"] > self.tow_cap():
            o["max_n"], o["capped"] = self.tow_cap(), True       # the dart came closer: the cap follows line_m
        d = self._wiper(-1, duty, dt, load_a=self.tension / max(self.k_now(), 0.1))
        wound = d * ROTOR_RATIO / 360.0 * 2 * math.pi * r_pack(self.line_m)
        if self.line_known and self.world.dart != "seated":
            self.line_est = max(0.0, self.line_est - wound)
        self.tension = self._tension_after(wound)
        if o["t"] > TENSION_IGNORE_S and self.tension >= o["max_n"]:
            if self.state == "RETRIEVE":
                self.raise_fault("DART_STUCK", why=f"final approach: tension over {o['max_n']:.0f} N")
                return
            self._enter_limit("tension limit", self.state == "TOW")
            return
        if self.state != "RETRIEVE" and o["t"] > REEL_MAX_S:
            what = self.state
            self._end_motion()
            self.evt("ABORTED", what=what, why="timeout")

    def tow_cap(self) -> float:
        """The close-tow cap at the dart for the present line_m estimate (base_logic.h towCapN)."""
        return tow_cap_n(self.line_est if self.line_known else None, TOW_CAP_M40, TOW_CAP_M50, RAIL_DEG, LIMIT_MAX_N)

    def _enter_limit(self, why: str, tow: bool) -> None:
        extra = {"capped": True} if self.op.get("capped") else {}
        self.evt("LIMIT", tension_n=_n(self.tension, 1), max_n=_n(self.op.get("max_n", LIMIT_N), 1), why=why,
                 **extra, holding=tow)
        self.hold_tow = tow
        self.state, self.op = ("HOLD", {"max_n": self.op.get("max_n", LIMIT_N)}) if tow else ("IDLE", {})
        self.rpm = self.amps = 0.0

    def _jog_step(self, dt: float) -> None:
        o = self.op
        if o["dir"] == 1:
            self.cock_deg += self._wiper(1, 150 / 255.0, dt, load_a=2.0)
            if self.phase == "REST" and self.cock_deg >= HOME_OPEN_DEG:
                self.phase, self.cock_known = "COCKING", True
            if self.phase == "COCKING" and self.cock_deg >= self.cock_stop() - 15.0:
                self._end_motion()
                self.evt("ABORTED", what="JOG", why="would pass the cock stop")
                return
        else:
            d = self._wiper(-1, 150 / 255.0, dt)
            self.tension = self._tension_after(d * ROTOR_RATIO / 360.0 * 2 * math.pi * r_pack(self.line_m))
            if o["t"] > TENSION_IGNORE_S and self.tension >= JOG_MAX_N:
                self._end_motion()
                self.evt("ABORTED", what="JOG", why="tension limit")
                return
        if self.sim_t >= o["until"]:
            self._end_motion()

    # ------------------------------------------------ protocol
    def handle_line(self, raw: bytes) -> Optional[str]:
        """One line in, exactly one reply line out (None only for a command in self.ignore)."""
        if len(raw) > MAX_LINE:
            return '{"id":null,"ok":false,"err":"TOO_LONG"}'
        try:
            m = json.loads(raw.decode("utf-8"))
            if not isinstance(m, dict):
                raise ValueError
        except Exception:
            return '{"id":null,"ok":false,"err":"BAD_JSON"}'
        self.last_rx_t = self.sim_t
        self.received.append(m)
        i = m.get("id")
        if isinstance(i, bool) or not isinstance(i, (int, float, str)):
            i = None
        elif isinstance(i, float):
            if not (math.isfinite(i) and i == int(i) and abs(i) < 2 ** 53):
                if m.get("cmd") in ("stop", "estop"):
                    self._cmd_stop(m["cmd"] == "estop")    # a stop is always obeyed, whatever the id
                return '{"id":null,"ok":false,"err":"BAD_ID"}'
            i = int(i)
        c = m.get("cmd")
        if not isinstance(c, str):
            return _dump({"id": i, "ok": False, "err": "NO_CMD"})
        if c in self.ignore:
            return None
        extra: Dict[str, Any] = {}
        err = self.handle(m, extra)
        r: Dict[str, Any] = {"id": i}
        if c == "get" and not err:
            r.update(extra)                  # get: val before ok
            extra = {}
        r["ok"] = err is None
        if err:
            r["err"] = err
        r.update(extra)
        s = _dump(r)
        if len(s) > MAX_LINE:
            short: Dict[str, Any] = {"id": i if not isinstance(i, str) else i[:23], "ok": err is None}
            if err:
                short["err"] = err
            elif "token" in extra:
                short["token"] = extra["token"]
            s = _dump(short)
            if len(s) > MAX_LINE:
                s = '{"id":null,"ok":false,"err":"REPLY_OVERFLOW"}'
        return s

    def _idle_check(self) -> Optional[str]:
        if self.state == "FAULT":
            return "FAULTED"
        if self.state not in ("IDLE", "HOLD"):
            return "BUSY"
        if not self.booted:
            return "BOOTING"
        if self.vbat_wired and self.vbat < VBAT_PRESENT:
            return "NO_POWER"
        return None

    @staticmethod
    def _num(m: dict, k: str) -> Optional[float]:
        v = m.get(k)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            return None
        return float(v)

    def _commands(self) -> Dict[str, Callable[[dict, dict], Optional[str]]]:
        """Command name -> handler(msg, reply_extra) returning an error code or None."""
        return {"ping": self._c_ping, "status": self._c_status,
                "stop": lambda m, x: self._cmd_stop(False), "estop": lambda m, x: self._cmd_stop(True),
                "clear": lambda m, x: self._cmd_clear(), "cock": lambda m, x: self._cmd_cock(),
                "arm": self._c_arm, "fire": self._c_fire, "reel": self._c_reel,
                "tow": lambda m, x: self._c_reel(dict(m, until="tension"), x),
                "retrieve": lambda m, x: self._c_reel(dict(m, until="seated"), x),
                "jog": self._c_jog, "cal": self._c_cal, "set": self._c_set, "get": self._c_get}

    def handle(self, m: dict, extra: Optional[dict] = None) -> Optional[str]:
        """Run one command. Returns an error code or None; reply fields go into extra."""
        extra = {} if extra is None else extra
        fn = self.commands.get(m.get("cmd"))
        return fn(m, extra) if fn else "UNKNOWN_CMD"

    def _c_ping(self, m: dict, x: dict) -> Optional[str]:
        x.update(fw=FW, t=self.now_ms())
        return None

    def _c_status(self, m: dict, x: dict) -> Optional[str]:
        x.update(phase=self.phase, ready=self.ready(), cock_known=self.cock_known, taut=self.taut,
                 near_release=self.near_release, seated=self.seated_ok(), edges=self.edges,
                 peak_a=_n(self.peak_a, 1), tension_cal=self.tension_cal, fw=FW, ev_drops=self.ev_drops)
        if self.fault:
            x["why"] = self.fault_why[:32]
        return None

    def _cmd_stop(self, estop: bool) -> Optional[str]:
        self.token = None
        if self.state != "FAULT":
            if self.state != "IDLE":
                self.evt("ABORTED", what=self.state, why="estop" if estop else "stop")
            self._settle_phase()
            self.state, self.op = "IDLE", {}
        self.rpm = self.amps = 0.0
        return None

    def _cmd_clear(self) -> Optional[str]:
        if self.state != "FAULT":
            return None
        if self.fault_present:
            return "STILL_PRESENT"
        self.fault, self.fault_why, self.state = None, "", "IDLE"
        return None

    def _cmd_cock(self) -> Optional[str]:
        e = self._idle_check()
        if e:
            return e
        self.token, self.token_expired = None, False
        if self.state == "HOLD":
            return "HOLDING"
        if self.phase == "REST":
            if not self.home_closed():
                return "SWITCH_DISAGREE"
            if self.require_seated and not self.seat_contact():
                return "NOT_SEATED"
            self.seated_at_cock = self.seat_contact()
            self.taken_up = self.taut = self.near_release = False
            self.slack_cock = self.tu_wound_m = 0.0
            self.state, self.op = "COCK", {"t": 0.0}
            return None
        if self.phase == "COCKING" and self.cock_known and self.cock_deg < self.cock_stop() - 1:
            self.taken_up = self.taut = False
            self.tu_wound_m = 0.0
            self.state, self.op = "COCK", {"t": 0.0}
            return None
        self.phase = "COCKED"
        cocked = dict(ok=True, cock_deg=_n(self.cock_deg, 1) if self.cock_known else None, seated=self.seated_at_cock)
        if self.taken_up:
            self.evt("COCKED", **cocked)
            self.evt("READY", ok=True, taut=self.taut, tension_n=_n(self.tension, 1))
            return None
        self.evt("COCKED", **cocked)
        if self.near_release:
            self.taken_up, self.taut = True, False
            self.evt("READY", ok=True, taut=False, tension_n=_n(self.tension, 1))
            return None
        self._start_takeup()
        return None

    def _fire_check(self) -> Optional[str]:
        e = self._idle_check()
        if e:
            return e
        if self.state == "HOLD":
            return "HOLDING"
        if self.phase != "COCKED":
            return "NOT_COCKED"
        if self.home_closed():
            return "SWITCH_DISAGREE"
        if not self.taken_up:
            return "NOT_READY"
        if self.require_taut and not self.taut:
            return "NOT_TAUT"
        if self.require_seated and not self.seated_at_cock:
            return "NOT_SEATED"
        return None

    def _c_arm(self, m: dict, x: dict) -> Optional[str]:
        e = self._fire_check()
        if e:
            return e
        self.token = self.rng.randint(100000, 999999)
        self.token_t, self.token_expired = self.sim_t, False
        x.update(token=self.token, valid_ms=int(TOKEN_S * 1000))
        return None

    def _c_fire(self, m: dict, x: dict) -> Optional[str]:
        tok = m.get("token")
        if isinstance(tok, str):
            try:
                tok = float(tok)
            except ValueError:
                return "BAD_ARG"
        if isinstance(tok, bool) or not isinstance(tok, (int, float)):
            return "BAD_ARG"
        if self.token is None:
            return "TOKEN_EXPIRED" if self.token_expired else "NOT_ARMED"
        if self.sim_t - self.token_t > TOKEN_S:
            self.token, self.token_expired = None, False
            return "TOKEN_EXPIRED"
        self.token_expired = False
        if tok != self.token:
            self.token = None
            return "BAD_TOKEN"
        self.token = None
        e = self._fire_check()
        if e:
            return e
        self.phase, self.state, self.op = "FIRING", "FIRE", {"t": 0.0}
        return None

    def _c_reel(self, m: dict, x: dict) -> Optional[str]:
        e = self._idle_check()
        if e:
            return e
        until = m.get("until", "stop")
        if until is None:
            until = "stop"
        if until not in ("stop", "tension", "seated"):
            return "BAD_ARG"
        if self.drawn() and self.near_release:
            return "NEAR_RELEASE"
        duty = self._num(m, "duty")
        if duty is None:
            duty = APPROACH_DUTY if until == "seated" else 1.0
        if not (0 < duty <= 1):
            return "BAD_ARG"
        max_n = self._num(m, "max_n")
        if max_n is None:
            max_n = APPROACH_N if until == "seated" else self.settings["limit_n"]
        if not (max_n > 0) or max_n > LIMIT_MAX_N:
            return "BAD_ARG"
        max_s = self._num(m, "max_s")
        if "max_s" in m and (max_s is None or not (5 <= max_s <= 600)):
            return "BAD_ARG"
        duty = max(duty, REEL_MIN_DUTY)
        if until == "seated":
            if self.phase != "REST" or not self.home_closed():
                return "NOT_AT_REST"
            if self.seat_contact():
                if self.state == "HOLD":
                    self.state = "IDLE"
                self.line_est, self.line_known, self.line_m = 0.0, True, 0.0
                self.evt("SEATED")
                return None
            ms = max_s if max_s is not None else approach_s(self.line_est if self.line_known else None, duty)
            self.state, self.op = "RETRIEVE", {"t": 0.0, "max_n": max_n, "approach_duty": duty, "max_s": ms}
            return None
        capped = max_n > self.tow_cap()            # a close tow never lifts the carriage (D51g)
        if capped:
            max_n = self.tow_cap()
        if self.state == "HOLD" and until == "tension" and self.hold_tow and self.tension >= 0.95 * max_n:
            self.op = {"max_n": max_n, "capped": capped}
            self._enter_limit("already at the limit", True)
            return None
        self.state = "TOW" if until == "tension" else "REEL"
        self.op = {"t": 0.0, "max_n": max_n, "duty": duty, "capped": capped}
        return None

    def _c_jog(self, m: dict, x: dict) -> Optional[str]:
        d = m.get("dir")
        if m.get("motor") not in (None, "wiper") or d not in (1, -1) or isinstance(d, bool):
            return "BAD_ARG"
        ms = self._num(m, "ms")
        ms = 300.0 if ms is None else ms
        if not ms > 0:
            return "BAD_ARG"
        ms = min(ms, JOG_MAX_MS)
        if self.state == "JOG" and self.op.get("dir") == d:
            self.op["until"] = self.sim_t + ms / 1000.0
            return None
        e = self._idle_check()
        if e:
            return e
        if self.state == "HOLD":
            return "HOLDING"
        self.token = None
        if d == 1:
            if self.phase in ("COCKED", "FIRING") or (self.phase == "COCKING" and self.cock_deg >= self.cock_stop() - 15):
                return "WOULD_FIRE"
            if self.phase == "REST" and self.require_seated and not self.seat_contact():
                return "NOT_SEATED"
            if self.phase == "REST":
                self.seated_at_cock = self.seat_contact()
            self.taken_up = self.taut = False
        elif self.drawn() and self.near_release:
            return "NEAR_RELEASE"
        self.state, self.op = "JOG", {"dir": d, "until": self.sim_t + ms / 1000.0, "t": 0.0}
        return None

    def _c_cal(self, m: dict, x: dict) -> Optional[str]:
        w = m.get("what")
        if not isinstance(w, str):
            return "BAD_ARG"
        if not self.booted:
            return "BOOTING"
        if w == "current":
            return "BUSY" if self.moving() else None
        if w == "free":
            if not self.moving() or self.state not in ("REEL", "RETRIEVE", "JOG"):
                return "NOT_RUNNING" if not self.moving() else "BUSY"
            self.settings["free_a"] = self.amps
            return None
        if w == "factory":
            if self.moving() or self.state == "HOLD":
                return "BUSY"
            self.settings.update(FACTORY)
            self.tension_cal = False
            return None
        if w == "rest":
            if self.moving() or self.state == "HOLD":
                return "BUSY"
            if not self.home_closed() and m.get("force") is not True:
                return "SWITCH_DISAGREE"
            self.phase, self.cock_deg, self.cock_known = "REST", 0.0, False
            self.taken_up = self.taut = self.seated_at_cock = self.near_release = False
            return None
        if w == "seated":
            if self.moving() or self.state == "HOLD":
                return "BUSY"
            if not self.drawn():
                return "NOT_COCKED"
            self.seated_at_cock = True
            return None
        return "BAD_ARG"

    def _c_set(self, m: dict, x: dict) -> Optional[str]:
        if not self.booted:
            return "BOOTING"
        k, v = m.get("key"), m.get("val")
        if not isinstance(k, str):
            return "BAD_ARG"
        if isinstance(v, bool):
            v = 1.0 if v else 0.0
        if not isinstance(v, (int, float)) or not math.isfinite(v):
            return "BAD_ARG"
        if k in ("require_seated", "require_taut", "vbat_wired"):
            setattr(self, k, bool(v))
            return None
        if k not in KEY_RANGES:
            return "BAD_KEY"
        lo, hi = KEY_RANGES[k]
        if not (lo <= v <= hi):
            return "OUT_OF_RANGE"
        if k in LIVE_KEYS and (self.moving() or self.state == "HOLD"):
            return "BUSY"
        if k == "line_m":
            self.line_est, self.line_known = float(v), True
            return None
        self.settings[k] = float(v)
        if k in ("k_n_per_a", "tension_offset_n"):
            self.tension_cal = True
        return None

    def _c_get(self, m: dict, x: dict) -> Optional[str]:
        k = m.get("key")
        if not isinstance(k, str):
            return "BAD_ARG"
        if k == "fw":
            x["val"] = FW
        elif k == "params":
            x["val"] = PARAMS_VERSION
        elif k in ("require_seated", "require_taut", "vbat_wired"):
            x["val"] = bool(getattr(self, k))
        elif k == "tension_cal":
            x["val"] = self.tension_cal
        elif k == "rail_deg":
            x["val"] = _n(_p("P_D51_RAIL_DEG", 34.0), 1)
        elif k == "tow_cap_n":
            x["val"] = _n(self.tow_cap(), 1)
        elif k == "k_now":
            x["val"] = _n(self.k_now(), 2)
        elif k == "line_m":
            x["val"] = _n(self.line_est, 6)
        elif k in KEY_RANGES:
            x["val"] = _n(self.settings.get(k, 0.0), 6)
        else:
            return "BAD_KEY"
        return None


# ---------------------------------------------------------------- pty
class PtyEnd:
    """The master side of a pseudo terminal. The slave path (self.path) behaves like a serial port."""

    def __init__(self):
        import tty
        self.master, self.slave = os.openpty()
        tty.setraw(self.slave)
        self.path = os.ttyname(self.slave)
        self._buf = b""

    def readline(self, timeout: float = 0.1) -> Optional[bytes]:
        import select
        t_end = time.monotonic() + timeout
        while True:
            i = self._buf.find(b"\n")
            if i >= 0:
                line, self._buf = self._buf[:i], self._buf[i + 1:]
                return line.rstrip(b"\r")
            left = t_end - time.monotonic()
            if left <= 0:
                return None
            r, _, _ = select.select([self.master], [], [], left)
            if r:
                try:
                    self._buf += os.read(self.master, 4096)
                except OSError:
                    return None

    def write(self, data: bytes) -> None:
        os.write(self.master, data)

    def close(self) -> None:
        for fd in (self.master, self.slave):
            try:
                os.close(fd)
            except OSError:
                pass


def connected_pair(time_scale: float = 1.0, **kw):
    """(MockBase started, BaseClient started) joined by an in-process pipe."""
    from .base import BaseClient
    a, b = pipe_pair()
    mb = MockBase(a, time_scale=time_scale, **kw).start()
    c = BaseClient(b, reconnect_s=0.1).start()
    c.wait_connected(2.0)
    t_end = time.monotonic() + 2.0
    while not mb.booted and time.monotonic() < t_end:   # BOOT comes 60 ms (simulated) after HELLO
        time.sleep(0.005)
    return mb, c


def serve_pty(time_scale: float = 1.0, **kw) -> MockBase:
    end = PtyEnd()
    mb = MockBase(end, time_scale=time_scale, **kw).start()
    mb.pty_path = end.path
    return mb


__all__ = ["MockBase", "World", "PtyEnd", "PipeEnd", "connected_pair", "serve_pty", "STATES", "PHASES", "FAULTS",
           "SW_KEYS", "FW", "PARAMS_VERSION", "approach_s"]
