"""GrappStar mission: the whole shot from preflight back to a seated dart, with operator confirmations and fault
handling.

D51 fire-and-reel MVP (base/spec/D51.md, firmware/base/PROTOCOL.md, fw base-2.0.0): one wiper, the direction picks the
job; the rail is fixed at 34 deg, there is no drum, no aim, no wrap and no de-cock.
  PREFLIGHT       base link, no fault, dart seated (or the launcher already READY), battery, dart reachable, videos,
                  a target
  AIM             no base motion: the fixed rail lands the dart about 4.2 m out (physics D51); the operator turns and
                  places the rover so the target is at that distance
  COCK            base cock: COCKED, then READY once the take-up has wound the cock slack in (0.26 m, or 3 N)
  ARM             arm the dart landing detector (log only: the mission anchors after the verdict), start recording
  FIRE            double confirmation, then base arm (token) and fire (FIRED; RESET follows)
  FLIGHT          wait for the landing: dart phase LANDED, or the dart video goes still
  LANDING_ZONE    flight analysis, terrain verdict, aerial map; tell the base the line out (set line_m);
                  operator chooses: anchor, or retrieve and reshoot
  ANCHOR          dart /auto, wait ANCHORED
  CHECK           test pull at a low tension (tow to check_n): it must reach the tension and hold it
  TOW             tow to the tension limit, hold, rover drives (hook or operator), repeat until free
  RELEASE         base stop (the worm holds the line), dart /release, wait for seq "released"
  RETRIEVE        base retrieve: full duty down to 1.5 m of line, then slowly until the dart seats in the carriage
  DONE            the dart is home; the next mission cocks again

Reshoot path (NO GO or a failed anchor): RELEASE if needed, RETRIEVE, then back to AIM. Any error: the base is
stopped and the operator chooses Retry, Skip (only where safe) or Abort. STOP on the page aborts at once. A launcher
left cocked can only be emptied by a shot with the tether on (Recover dart offers it, under double confirmation).
"""
from __future__ import annotations

import os
import re
import threading
import time
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from .comms.base import BaseDisconnected, BaseError, BaseTimeout, tow_cap_n
from .comms.dart import DartError, DartRefused, remap_flightlog
from .rover import OperatorRover, RoverDrive

STEPS = ["PREFLIGHT", "AIM", "COCK", "ARM", "FIRE", "FLIGHT", "LANDING_ZONE", "ANCHOR", "CHECK", "TOW", "RELEASE",
         "RETRIEVE", "DONE"]
RESHOOT_STEPS = ["RELEASE", "RETRIEVE"]
SKIPPABLE = {"CHECK", "LANDING_ZONE"}
DRAWN_STEPS = ("COCK", "FIRE")      # a failure here can leave the launcher drawn (D51: no de-cock, only a shot)
DEFAULT_DRAG_N = 0.25            # ballistics table column for the vision priors (the D51 range comes from the physics)
RAIL_DEG = 34.0                  # D51: fixed rail angle
D51_RANGE_M = 4.31               # physics D51g at 34 deg (base/out/d51/physics); only when the JSON is missing
LOG_FREEZE_WAIT_S = 6.0          # API v4: the flight log freezes 3 s after the landing; wait at most this long
# dart fault codes (firmware/dart/API.md, firmware v4.3 for the v34 dart) in plain words for the operator. v34 has no foot
# and no kick leg: the kick channel drives the righting leg, so KICK_* are about that leg; FOOT_JAM and NO_GROUND are
# never raised by v4.3 (kept for older firmware).
DART_FAULT_HELP = {
    "PODS_JAM": "the drill pods jammed part way up during the release: free them by hand or with the ! key",
    "KICK_JAM": "the righting leg stalled before it was folded back (jammed, or its motor wired backwards): check it, "
                "then the @ key to fold it",
    "DRILL_JAM": "a drill stalled while unscrewing: it may be stuck on a stone, try the # key in short taps",
    "FOOT_JAM": "the foot auger stalled while unscrewing (older dart firmware; v34 has no foot)",
    "NO_CURRENT": "a motor drew no current: open wire or shorted output, check the motor plugs",
    "KICK_TIMEOUT": "the righting leg did not reach its fold stop in 15 s: check the leg and its wires, then the @ key",
    "SEQ_TIMEOUT": "the anchor (240 s) or release (180 s) sequence took too long",
    "OVERCURRENT": "a motor drew over 2 A: something is jammed",
    "LOW_RAIL": "the dart battery sagged under 5.6 V: charge it",
    "CURRENT_SENSOR": "the dart current sensor stopped answering: check the INA219 wiring",
    "NO_GROUND": "the kick swung through air (older dart firmware): the dart lies on its back or side",
    "BROWNOUT": "the dart rebooted from a power dip (loose battery plug?)",
    "WATCHDOG": "the dart rebooted from a crash",
    "NOT_UPRIGHT": "the dart could not right itself in 6 moves (still on its side or back): release it and reshoot, "
                   "or force the anchor if the camera shows it belly down",
}


def dart_fault_text(err) -> str:
    """The error text with the plain explanation of any dart fault code in it."""
    msg = str(err)
    for code, help_ in DART_FAULT_HELP.items():
        if code in msg:
            return f"{msg} ({help_})"
    return msg


def approach_max_s(line_m: Optional[float], duty: float) -> float:
    """retrieve time limit as the firmware computes it (base-2.0.0 cmdReel): the longer of 20 s and 10 s + 1.5 x (the
    line above 1.5 m at full duty plus the last 1.5 m at the approach duty) at the slowest line speed (config.h
    v = 0.13 x duty - 0.01 m/s, at least 0.02); at most 600 s; 600 s with line_m unknown (None)."""
    if line_m is None:
        return 600.0
    d = max(float(duty), 70 / 255.0)
    v_fast = max(0.02, 0.13 - 0.01)
    v = max(0.02, 0.13 * d - 0.01)
    lm = max(0.0, float(line_m))
    return round(min(600.0, max(20.0, 10.0 + 1.5 * max(0.0, lm - 1.5) / v_fast + 1.5 * min(lm, 1.5) / v)), 1)


def d51_range(path: Optional[str] = None) -> float:
    """Range at the fixed rail from base/out/d51/physics/d51_physics.json (at_34 range_m), else D51_RANGE_M."""
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "base", "out", "d51",
                                "physics", "d51_physics.json")
    try:
        import json
        with open(path, encoding="utf-8") as f:
            return float(json.load(f)["at_34"]["range_m"])
    except (OSError, ValueError, KeyError, TypeError):
        return D51_RANGE_M


# Earlier firmware defaults of k_n_per_a (base-1.0 8, physics v1.2 capstan law 17, D43 dart-side law 14.8, D50 14.4,
# the first D51 value 14.0): a unit flashed with an older build keeps them. The current default is read from
# base/spec/params.py (D51 tension k_n_per_a), never written here (systest F28: the literal match silently stopped
# warning).
LEGACY_K_N_PER_A = (8.0, 17.0, 14.8, 13.1, 14.4, 14.0, 13.2)   # 13.2: params 1.6.0 D51, also without params.py
_PARAMS_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "base", "spec", "params.py")


def params_default_k(path: str = _PARAMS_PY) -> Optional[float]:
    """D51 tension k_n_per_a from base/spec/params.py (the repo copy on the Jetson), None if not found."""
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r"tension\s*=\s*dict\(\s*k_n_per_a\s*=\s*([0-9.]+)", f.read())
        return float(m.group(1)) if m else None
    except (OSError, ValueError):
        return None


def params_tow_cap_m(path: str = _PARAMS_PY) -> Tuple[float, float]:
    """D51g tension.tow_cap_m (n40, n50) from base/spec/params.py: the dart distances beyond which a 40 N and a 50 N tow
    keep the carriage on its stop. Defaults 1.6 / 2.4 when params.py is not there."""
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r"tow_cap_m\s*=\s*dict\(\s*n40\s*=\s*([0-9.]+)\s*,\s*n50\s*=\s*([0-9.]+)", f.read())
        if m:
            return float(m.group(1)), float(m.group(2))
    except (OSError, ValueError):
        pass
    return 1.6, 2.4


def k_is_factory(k, tension_cal: Optional[bool] = None, params_k: Optional[float] = None) -> bool:
    """True when the tow tension looks uncalibrated. The base's own tension_cal flag (base-1.3.0, get / status) wins
    when present; without it, k_n_per_a equal (to 0.05 N/A) to the params.py default or an earlier firmware
    default counts as uncalibrated."""
    if isinstance(tension_cal, bool):
        return not tension_cal
    defaults = LEGACY_K_N_PER_A + ((params_k,) if params_k else ())
    try:
        return k is not None and any(abs(float(k) - f) < 0.05 for f in defaults)
    except (TypeError, ValueError):
        return False


BASE_FAULTS = ("STALL", "OVERCURRENT", "ANGLE_SENSOR", "SWITCH_DISAGREE", "BROWNOUT", "BAD_STATE", "FAULT", "FAULTED",
               "DART_STUCK")


def sw_closed(tel: dict, key: str) -> Optional[bool]:
    """Contact state from telemetry sw. PROTOCOL.md: closed contacts only, one-letter keys (D51: S seated, H carriage
    home, I index cam). Older long names are accepted too."""
    sw = tel.get("sw")
    if not isinstance(sw, dict):
        return None
    long = {"S": "seated", "H": "home", "I": "index"}
    if key in sw:
        return bool(sw[key])
    if long.get(key) in sw:
        return bool(sw[long[key]])
    return False if sw is not None else None


def dart_seated(tel: dict) -> Optional[bool]:
    """The dart in the cradle, from SW_SEATED (S). As built (cad-launch) the carriage plunger presses that lever on the
    rail lip only with the carriage on its front stop, so S reads the dart only while SW_HOME (H) is closed: None while
    the carriage is drawn (cocked), or without telemetry. The base latches the reading taken when the cock started."""
    if sw_closed(tel, "H") is False:
        return None
    return sw_closed(tel, "S")


class Aborted(Exception):
    """The operator pressed STOP or chose Abort."""


@dataclass
class MissionConfig:
    drag_n: float = DEFAULT_DRAG_N  # ballistics column for the vision range prior
    rail_deg: float = RAIL_DEG      # D51: the fixed rail angle
    range_m: float = 0.0            # D51: the expected landing distance; 0 = from the physics (d51_range())
    range_tol_m: float = 0.6        # AIM: target farther than this from the expected range: move the rover
    tow_limit_n: float = 40.0       # tension at the dart, at most 50 N (D51; the firmware caps it too)
    check_n: float = 15.0           # anchored check pull
    check_hold_s: float = 2.0       # hold at the check tension this long
    check_keep_frac: float = 0.7    # tension must stay above this fraction of the limit (load cell only)
    retrieve_limit_n: float = 20.0  # retrieve: DART_STUCK over this (D41, D51)
    reel_duty: float = 1.0
    approach_duty: float = 0.3      # retrieve: the last 1.5 m into the carriage
    vbat_min: float = 10.8          # 3S: 3.6 V per cell under light load
    cock_timeout_s: float = 40.0    # COCKED in about 3 s, READY after the take-up (up to about 12 s)
    fire_timeout_s: float = 30.0
    reset_timeout_s: float = 30.0   # RESET after FIRED
    retrieve_timeout_s: float = 0.0  # 0 = approach_max_s() from line_m (the firmware's own limit) plus 10 s
    land_timeout_s: float = 10.0
    still_s: float = 1.0            # line out unchanged this long = landed
    settle_s: float = 2.0           # wait after landing before analysing (dart video settles)
    anchor_timeout_s: float = 260.0  # dart v4.3: righting (about 10 s a move, up to 6) then the milling deploy (loam
                                     # about 90 s, up to 150 s): the dart's own anchor limit is 240 s (dart-fw)
    release_timeout_s: float = 180.0  # dart v4.1: rocking and milling the pods up, up to 180 s (dart-fw)
    tow_max_rounds: int = 30
    auto_anchor_on_landing: bool = False   # True: press A so the dart anchors by itself (skips the verdict)
    require_dart_video: bool = False       # True: preflight refuses without a dart video signal
    max_reshoots: int = 3
    pre_s: float = 2.0              # dart video kept from before the shot
    host_timeout_s: float = 2.5     # base host watchdog during the mission (keep-alive ping every 0.4 s; F24)
    allow_uncalibrated_tow: bool = False   # True only for bench tests with no load on the line
    imu_axes: str = "x,y,z"         # BNO085 chip axes to dart body axes (BENCH_TEST.md step 7 finds this)
    dart_lens: Any = None           # vision.lens.DartLens of the dart camera (settings: dart_cam_calib, dart_hfov_deg)
    video_latency_s: float = 0.06   # dart video capture delay (settings dart_video_latency_s; learn latency measures it)
    dart_rail_min_v: float = 6.6    # dart rail below this at rest: the dart refuses auto arming (API v4 battery low)


@dataclass
class Prompt:
    id: str
    text: str
    choices: List[str]
    danger: bool = False
    step: str = ""
    t: float = field(default_factory=time.time)
    answer: Optional[str] = None

    def to_dict(self) -> dict:
        return {"id": self.id, "text": self.text, "choices": self.choices, "danger": self.danger, "step": self.step}


_PROMPT_SEQ = [0]                # prompt ids are unique across missions (a stale card can never match)
_PROMPT_LOCK = threading.Lock()


class Mission:
    """Runs in its own thread. The App feeds it operator answers (answer()) and STOP (abort())."""

    def __init__(self, base, dart, cams: Dict[str, Any], ballistics, log, cfg: Optional[MissionConfig] = None,
                 rover: Optional[RoverDrive] = None, get_target: Optional[Callable[[], Optional[dict]]] = None,
                 run_dir: Optional[str] = None, analyse: Optional[Callable[..., dict]] = None,
                 on_results: Optional[Callable[[dict], None]] = None):
        self.base, self.dart, self.cams, self.bal, self.log = base, dart, cams, ballistics, log
        self.cfg = cfg or MissionConfig()
        self.rover = rover or OperatorRover()
        self.get_target = get_target or (lambda: None)
        self.run_dir = run_dir
        if analyse is None:
            from .analysis import run_post_flight
            analyse = run_post_flight
        self.analyse = analyse
        self.on_results = on_results or (lambda r: None)
        self.state = "IDLE"            # IDLE, RUNNING, DONE, ABORTED, FAILED
        self.step = ""
        self.history: List[dict] = []
        self.error = ""
        self.prompt: Optional[Prompt] = None
        self._pcv = threading.Condition()
        self._pid = 0
        self.cancel = threading.Event()
        self.fire_lock = threading.RLock()
        self.go = _Motion(self)          # every motion command goes through self.go
        self.thread: Optional[threading.Thread] = None
        self.results: Dict[str, Any] = {}
        self.shot: Dict[str, Any] = {}
        self.reshoots = 0
        self.dart_anchored = False

    # ------------------------------------------------ public
    def start(self, recover: bool = False) -> None:
        """recover=True: bring the dart home after an aborted mission instead of shooting."""
        if self.thread and self.thread.is_alive():
            raise RuntimeError("mission already running")
        self.cancel.clear()
        self.state = "RUNNING"
        self.recover_only = recover
        self.thread = threading.Thread(target=self._run, name="mission", daemon=True)
        self.thread.start()

    def running(self) -> bool:
        return bool(self.thread and self.thread.is_alive())

    def abort(self, why: str = "operator STOP", base_stop: bool = True) -> None:
        """base_stop=False (ESTOP): the page already sent the estop; the mission sends no stop of its own."""
        if not base_stop:
            self._skip_base_stop = True
        if not self.running():
            return
        self.log.warn(f"abort requested: {why}")
        self.cancel.set()
        with self.fire_lock:      # wait out an arm+fire already in progress (a few ms), so STOP comes after it
            pass
        with self._pcv:
            self._pcv.notify_all()

    def answer(self, prompt_id: str, choice: str, text: Optional[str] = None) -> bool:
        """text (optional, sent by the page): the prompt text the operator saw; it must match (review r2_H #9)."""
        with self._pcv:
            p = self.prompt
            if p is None or p.id != prompt_id or choice not in p.choices:
                return False
            if text is not None and text != p.text:
                return False
            p.answer = choice
            self._pcv.notify_all()
        return True

    def status(self) -> dict:
        p = self.prompt
        return {"state": self.state, "step": self.step, "steps": STEPS, "history": self.history[-40:],
                "prompt": p.to_dict() if p and p.answer is None else None, "error": self.error,
                "shot": self.shot, "reshoots": self.reshoots, "run_dir": self.run_dir, "rover": self.rover.name}

    # ------------------------------------------------ helpers used by steps and the rover hook
    def ask(self, text: str, choices: List[str], danger: bool = False, timeout: Optional[float] = None) -> str:
        """Show a prompt and block until the operator answers. STOP raises Aborted."""
        with _PROMPT_LOCK:
            _PROMPT_SEQ[0] += 1
            pid = f"p{_PROMPT_SEQ[0]}-{int(time.time()) % 100000}"
        with self._pcv:
            p = Prompt(pid, text, list(choices), danger, self.step)
            self.prompt = p
        self.log.write("prompt", id=p.id, text=text, choices=choices, danger=danger, step=self.step)
        t_end = None if timeout is None else time.time() + timeout
        with self._pcv:
            while p.answer is None:
                if self.cancel.is_set():
                    self.prompt = None
                    raise Aborted("operator STOP")
                if t_end is not None and time.time() > t_end:
                    self.prompt = None
                    raise TimeoutError("no answer")
                self._pcv.wait(0.2)
            self.prompt = None
        self.log.write("answer", id=p.id, choice=p.answer, msg=f"{p.answer} ({text[:60]})")
        if p.answer == "Abort":
            raise Aborted("operator chose Abort")
        return p.answer

    def check_cancel(self) -> None:
        if self.cancel.is_set():
            raise Aborted("operator STOP")

    def sleep(self, s: float) -> None:
        if self.cancel.wait(s):
            raise Aborted("operator STOP")

    def tel(self) -> dict:
        return self.base.tel or {}

    def stop_settle(self) -> None:
        """stop, then wait for the ABORTED event it causes (events follow the reply), so a later wait never sees it."""
        m = self.base.event_mark()
        self.base.stop()
        try:
            self.base.wait_event("ABORTED", 1.0, since=m, fail_on_fault=False)
        except (BaseTimeout, BaseError):
            pass

    def wait_evt(self, names, timeout: float, since: int, pred=None) -> dict:
        """Base event wait that STOP can interrupt. A link drop at any moment raises BASE_RESET (session break)."""
        sess = self.base.session if hasattr(self.base, "session") else None
        t_end = time.monotonic() + timeout
        while True:
            self.check_cancel()
            left = t_end - time.monotonic()
            if left <= 0:
                raise BaseTimeout(f"no {names} event from the base in {timeout:.0f} s")
            try:
                if sess is None:
                    e = self.base.wait_event(names, min(0.25, left), since=since, pred=pred)
                else:
                    e = self.base.wait_event(names, min(0.25, left), since=since, pred=pred, session=sess)
                self.check_cancel()
                return e
            except BaseTimeout:
                continue

    def wait_tel(self, pred, timeout: float, what: str, fail_on_fault: bool = True) -> dict:
        t_end = time.monotonic() + timeout
        while True:
            self.check_cancel()
            left = t_end - time.monotonic()
            if left <= 0:
                raise BaseTimeout(f"base: timed out waiting for {what}")
            try:
                t = self.base.wait_tel(pred, min(0.25, left), what, fail_on_fault=fail_on_fault)
                self.check_cancel()
                return t
            except BaseTimeout:
                continue

    def base_idle(self, timeout: float = 30.0) -> None:
        """Wait until the base rests (a RESET after a shot can still be running), stopping a held tow first."""
        if self.tel().get("state") == "HOLD":
            self.stop_settle()
        self.wait_tel(lambda t: t.get("state") in ("IDLE", "READY", "HOLD", "FAULT"), timeout, "base idle",
                      fail_on_fault=False)

    # ------------------------------------------------ run
    def _set_step(self, name: str) -> None:
        self.step = name
        self.history.append({"state": name, "t": round(time.time(), 2)})
        self.log.write("step", name=name, msg=name)

    def _run(self) -> None:
        self._keepalive_start()
        try:
            if getattr(self, "recover_only", False):
                self._recover_sequence()
            else:
                self._sequence()
            self.state = "DONE"
            self._set_step("DONE")
        except Aborted as e:
            self.state = "ABORTED"
            self.error = str(e)
            self.log.warn(f"mission aborted at {self.step}: {e}")
            self._safe_stop()
        except Exception as e:  # a bug: never leave motors running
            self.state = "FAILED"
            self.error = f"{type(e).__name__}: {e}"
            self.log.error(f"mission failed at {self.step}: {self.error}", trace=traceback.format_exc(limit=5))
            self._safe_stop()
        finally:
            self._keepalive_stop()
            self.prompt = None
            phase = None
            if self.state in ("ABORTED", "FAILED"):
                try:
                    phase = self.base.status(timeout=1.0).get("phase")
                except Exception:
                    pass
            drawn = phase in ("COCKING", "COCKED", "FIRING") or (
                phase is None and self.shot.get("cocked") and not self.shot.get("fire_sent"))
            if self.state in ("ABORTED", "FAILED") and drawn:
                msg = (f"Launcher spring is DRAWN (phase {phase or 'cocked'}). D51 has no de-cock: keep clear of the "
                       "rail; empty it only by a shot into a clear area with the tether on (Recover dart offers it).")
                self.error = (self.error + ". " if self.error else "") + msg
                self.log.warn(msg)
            dc = self.cams.get("dart")
            if dc is not None and hasattr(dc, "release_hold"):
                try:
                    dc.release_hold()
                except Exception:
                    pass
            for c in self.cams.values():
                try:
                    if c is not None and c.status().get("recording"):
                        c.stop_recording()
                except Exception:
                    pass

    def _safe_stop(self) -> None:
        if getattr(self, "_skip_base_stop", False):
            ok_d = True if not self.dart_motion_possible() else self.dart.safe_stop()
            self.log.write("info", msg="ESTOP owns the base (no mission stop sent)")
            return
        ok_b = self.base.safe_stop()
        ok_d = True if not self.dart_motion_possible() else self.dart.safe_stop()
        self.log.write("info", msg=f"safe stop: base {'ok' if ok_b else 'NO REPLY'}, dart {'ok' if ok_d else 'NO REPLY'}")

    def dart_motion_possible(self) -> bool:
        s = self.dart.last or {}
        return s.get("phase") in ("ANCHORING", "RELEASING") or bool((s.get("current_mA") or 0) > 200)

    def _do(self, name: str, fn: Callable[[], Any]) -> Any:
        """Run one step with fault handling: Retry, Skip (where safe) or Abort."""
        while True:
            self._set_step(name)
            try:
                return fn()
            except Aborted:
                raise
            except (BaseError, BaseTimeout, BaseDisconnected, DartError, TimeoutError, StepFailed) as e:
                if self.cancel.is_set():
                    raise Aborted("operator STOP")      # STOP/ESTOP caused this error: never answer it with a stop
                msg = f"{name} failed: {e}"
                self.error = msg
                self.log.error(msg)
                is_fault = isinstance(e, BaseError) and e.err in BASE_FAULTS
                st = self.tel().get("state")
                if not isinstance(e, BaseDisconnected) and not is_fault and st != "FAULT":
                    self.base.safe_stop()      # a fault already stopped the wiper
                if self.dart_motion_possible():      # whatever failed, never leave dart motors running
                    self.dart.safe_stop()
                choices = ["Retry", "Abort"]
                if name in SKIPPABLE:
                    choices.insert(1, "Skip")
                extra = getattr(e, "choices", None)
                if extra:
                    choices = list(extra) + ["Abort"]
                if is_fault and name in ("TOW", "CHECK"):
                    choices = ["Release the dart", "Retry", "Abort"]
                if is_fault:
                    msg += ". The base is in FAULT: check it, then Retry clears the fault."
                if name in DRAWN_STEPS:
                    msg += (" The launcher may be drawn: Retry finishes the cock (or fires). There is no de-cock in "
                            "D51; keep clear of the rail.")
                if isinstance(e, BaseError) and e.err == "NOT_TAUT":
                    msg += (" The take-up never felt the line: check the tether is tied to the dart and runs over the "
                            "pulleys, then Retry (the take-up runs again).")
                if isinstance(e, BaseError) and e.err == "BASE_RESET":
                    msg += ". The base restarted (power or USB): check it before Retry."
                c = self.ask(msg, choices, danger=True)
                if c == "Skip":
                    self.log.warn(f"{name} skipped by the operator")
                    return None
                if c == "Retry":
                    self._clear_fault()
                    continue
                return c   # a custom choice from StepFailed.choices

    def _clear_fault(self) -> None:
        try:
            # always send clear (harmless without a fault; telemetry may not show a fresh fault yet)
            t0 = time.time()
            self.base.clear()
            # wait for telemetry sent after the clear (older lines may predate the fault)
            self.wait_tel(lambda t: self.base.tel_t > t0 + 0.02 and not t.get("fault"), 3.0, "fault cleared",
                          fail_on_fault=False)
        except (BaseError, BaseTimeout, BaseDisconnected) as e:
            self.log.warn(f"clear failed: {e}")

    def _sequence(self) -> None:
        """D51.md section 6, the one sequence."""
        self._do("PREFLIGHT", self.preflight)
        while True:
            self._do("AIM", self.aim)
            self._do("COCK", self.cock)
            self._do("ARM", self.arm)
            self._do("FIRE", self.fire)
            self._do("FLIGHT", self.wait_landing)
            choice = self._do("LANDING_ZONE", self.landing_zone)
            if choice == "reshoot":
                self.reshoot()
                continue
            r = self._do("ANCHOR", self.anchor)
            if r == "Release and reshoot":
                self.dart_anchored = True       # it may be partly dug in: always run the release
                self._do("RELEASE", self.release_dart)
                self.reshoot()
                continue
            break
        r = self._do("CHECK", self.anchored_check)
        if r in ("Release and reshoot", "Release the dart"):
            self._do("RELEASE", self.release_dart)
            self.bring_home()
            self.reshoots += 1
            self.log.info("dart retrieved after a failed anchor check; start a new mission to shoot again")
            return
        self._do("TOW", self.tow)
        self._do("RELEASE", self.release_dart)
        self.bring_home()

    def _recover_sequence(self) -> None:
        """After an abort with the dart out or anchored, or the launcher left drawn (review r2_H #4)."""
        self._set_step("PREFLIGHT")
        self.ask("Recover the dart: the base will release and retrieve it. Area clear and hands off the base?",
                 ["Base may move", "Abort"], danger=True)
        self._clear_fault()
        try:
            ph = self.dart.status()["phase"]
        except DartError:
            ph = None
        if ph in ("ANCHORING", "ANCHORED", "FAULT", "RELEASING"):
            self.dart_anchored = True
            self._do("RELEASE", self.release_dart)
        try:
            phase = self.base.status(timeout=1.0).get("phase")
        except (BaseError, BaseTimeout, BaseDisconnected):
            phase = None
        if phase in ("COCKING", "COCKED", "FIRING"):
            self._do("FIRE", self.fire_clear)       # D51: a drawn launcher is emptied only by a shot
        if not dart_seated(self.tel()):
            self.bring_home()

    def fire_clear(self) -> None:
        """Empty a drawn launcher (D51 has no de-cock): cock (the take-up) and fire into a clear area, tether on."""
        self.ask("The launcher is DRAWN. D51 cannot de-cock: the only safe way to empty it is a shot. Point the rover "
                 "at a clear area at least 6 m long, check the tether is tied to the dart, everyone behind the "
                 "launcher. Fire it now?", ["Fire into a clear area", "Abort"], danger=True)
        self.cock()
        try:
            st = self.base.status(timeout=1.0)
        except (BaseError, BaseTimeout, BaseDisconnected):
            st = {}
        if st.get("seated") is False:
            self.ask("The base lost the seated reading (a restart while drawn). Is the dart in the carriage and tied "
                     "on? Look at it.", ["Dart is in and tied on", "Abort"], danger=True)
            self.go.cal_seated()
        self.shot.setdefault("range_m", self.expected_range())
        self.fire()
        self.wait_launcher_rest()

    # ---- host watchdog (review r2_H #7, coordinator 1): if the Jetson stalls, the base stops by itself
    def _keepalive_start(self) -> None:
        self._ka_stop = threading.Event()
        self._ka_prev = None
        if self.cfg.host_timeout_s <= 0:
            return
        try:
            self._ka_prev = self.base.get("host_timeout_s").get("val")
            self.base.set("host_timeout_s", self.cfg.host_timeout_s)
        except Exception:
            self._ka_prev = None
            return

        def run():
            # F24: a fixed 0.4 s schedule (a slow reply must not stretch the gap between pings past the watchdog)
            nxt = time.monotonic()
            while True:
                nxt += 0.4
                if self._ka_stop.wait(max(0.0, nxt - time.monotonic())):
                    break
                try:
                    self.base.ping(timeout=0.35)
                except Exception:
                    pass
                if time.monotonic() > nxt + 0.4:
                    nxt = time.monotonic()      # fell behind (link stall): restart the schedule, no burst
        self._ka_thread = threading.Thread(target=run, name="base-keepalive", daemon=True)
        self._ka_thread.start()

    def _keepalive_stop(self) -> None:
        ev = getattr(self, "_ka_stop", None)
        if ev is not None:
            ev.set()
        if getattr(self, "_ka_prev", None) is not None:
            try:
                self.base.set("host_timeout_s", 0)   # r3_M #4: off outside a mission, on every exit path
            except Exception:
                pass

    def tel_fresh(self, max_age: float = 0.5) -> dict:
        """Telemetry no older than max_age, else StepFailed (stop first): never act on a stalled link."""
        age = time.time() - getattr(self.base, "tel_t", time.time())
        if age > max_age:
            self.stop_settle()
            raise StepFailed(f"base telemetry stalled ({age:.1f} s old): stopped. Check the USB link, then Retry.")
        return self.tel()

    def fresh_after(self, t0: float, timeout: float = 1.0) -> dict:
        """Wait for a telemetry line sent after t0 (state right after an event is often stale)."""
        try:
            return self.wait_tel(lambda t: self.base.tel_t > t0, timeout, "fresh telemetry", fail_on_fault=False)
        except BaseTimeout:
            return self.tel()

    def bring_home(self) -> None:
        """Reel the dart home and into the carriage (retrieve)."""
        self._do("RETRIEVE", self.retrieve)

    # ------------------------------------------------ steps
    def preflight(self) -> None:
        problems, warnings = [], []
        self.base_live_confirmed = False
        try:
            r = self.base.ping(timeout=1.5)
            self.log.info(f"base {r.get('fw', 'firmware ?')}")
            st = self.base.status()
            t = dict(self.tel())
            t.update({k: v for k, v in st.items() if k not in ("id", "ok")})   # PROTOCOL: flat status fields
        except (BaseError, BaseTimeout, BaseDisconnected) as e:
            raise StepFailed(f"base not answering: {e}")
        if t.get("fault"):
            raise StepFailed(f"base in FAULT {t['fault']}: clear it first")
        ph = t.get("phase")
        if ph in ("FIRING", "RESETTING"):
            problems.append(f"launcher still moving (phase {ph}): wait for RESET, then Retry")
        elif ph in ("COCKING", "COCKED"):
            if t.get("seated") is False:
                problems.append(f"launcher {ph} but the base does not know the dart is seated (a restart while "
                                "drawn): check the dart is in the carriage and tied on, then Recover dart (it fires "
                                "into a clear area) or Abort")
            else:
                warnings.append(f"launcher already {ph}: the mission takes it from here (D51 has no de-cock)")
        elif dart_seated(t) is False:
            problems.append("dart not seated in the carriage (seated contact open): Recover dart first")
        vb = t.get("vbat")
        if vb is not None and vb < self.cfg.vbat_min:
            problems.append(f"battery low {vb:.1f} V")
        try:
            ds = self.dart.status()
            if ds["phase"] not in ("IDLE", "ARMED"):
                problems.append(f"dart busy ({ds['phase']}: {ds.get('event')})")
            rv = ds.get("batt_V") if isinstance(ds.get("batt_V"), (int, float)) and ds.get("batt_V") >= 0 else ds.get("rail_V")
            if ds.get("batt") == "critical":
                problems.append(f"dart battery critical ({rv} V): it refuses to anchor. Charge it")
            elif ds.get("batt") == "low":
                warnings.append(f"dart battery low ({rv} V, about 10 percent left): charge it soon")
            if ds.get("ina_ok") is False:
                problems.append("dart current sensor (INA219) not reading: the dart refuses /auto and /release "
                                "without it (check its wiring, BENCH_TEST.md)")
            elif isinstance(rv, (int, float)) and 0 <= rv < 6.0:
                problems.append(f"dart battery flat ({rv:.2f} V): the anchor motors would stop on LOW_RAIL. Charge it")
            elif isinstance(rv, (int, float)) and 0 <= rv < self.cfg.dart_rail_min_v:
                warnings.append(f"dart battery low ({rv:.2f} V, under {self.cfg.dart_rail_min_v:.1f} V): it refuses "
                                "to anchor by itself on landing and the anchor may be weak. Charge it soon")
            if ds.get("imu_ok") is False:
                warnings.append("dart IMU (BNO085) silent: no flight log, landing from the line and video only")
        except DartError as e:
            problems.append(f"dart unreachable: {e}")
        for name in ("dart", "rover"):
            c = self.cams.get(name)
            st = c.status() if c is not None else {"connected": False}
            if not st.get("connected"):
                (problems if (name == "dart" and self.cfg.require_dart_video) else warnings).append(
                    f"{name} video not connected")
            elif name == "dart" and (st.get("bad_frac") or 0) > 0.5:
                warnings.append("dart video mostly bad (check RC832 channel and antennas)")
        if t.get("tension_n") is None:
            try:
                if self.tension_uncalibrated():
                    k = self.base.get("k_n_per_a").get("val")
                    warnings.append(f"no load cell and the tension constants are not calibrated (k_n_per_a {k}): "
                                    "the tow limit is a rough current estimate (calibrate, see firmware/base/"
                                    "CALIBRATION.md)")
            except (BaseError, BaseTimeout, BaseDisconnected, ValueError, TypeError):
                pass
        tgt = self.get_target()
        if not tgt or not tgt.get("range_m"):
            problems.append("no target: tap the target on the rover view or enter a range")
        if problems:
            raise StepFailed("; ".join(problems))
        if warnings:
            self.ask("Preflight warnings: " + "; ".join(warnings) + ". Continue?", ["Continue", "Abort"])
        self.ask("Preflight OK. From now on the base moves by itself between prompts (cock, take-up, reel). Area "
                 "clear and hands off the base?", ["Base may move", "Abort"], danger=True)
        self.log.info("preflight ok")

    def expected_range(self) -> float:
        return float(self.cfg.range_m) if self.cfg.range_m else d51_range()

    def aim(self) -> None:
        """D51: the rail is fixed at rail_deg, so the base does not move here. The operator turns the rover to the
        target bearing and places it so the target is at the expected landing distance."""
        tgt = self.get_target() or {}
        rng = float(tgt.get("range_m") or 0)
        exp = self.expected_range()
        line = round(exp * 1.05 + 0.3, 2)            # straight distance plus a little sag and the rail
        self.shot = {"range_m": rng, "bearing_deg": tgt.get("bearing_deg"), "pitch_deg": self.cfg.rail_deg,
                     "expected_range_m": exp,
                     "solution": {"pitch_deg": self.cfg.rail_deg, "range_m": exp, "line_out_m": line,
                                  "range_max_m": exp, "reachable": True, "note": "fixed rail (D51)"}}
        b = tgt.get("bearing_deg")
        turn = ""
        if b is not None and abs(b) >= 1.0:
            turn = f"Turn the rover {abs(b):.0f} degrees {'right' if b > 0 else 'left'}. "
        move = ""
        if rng and abs(rng - exp) > self.cfg.range_tol_m:
            move = (f"Drive the rover {abs(rng - exp):.1f} m {'closer to' if rng > exp else 'away from'} the target "
                    f"(target {rng:.1f} m, the fixed {self.cfg.rail_deg:.0f} deg rail lands about {exp:.1f} m out). ")
        self.ask(f"{turn}{move}Shot at {self.cfg.rail_deg:.0f} deg lands about {exp:.1f} m out (line out about "
                 f"{line:.1f} m). Rover in place?", ["Rover in place", "Abort"])
        self.log.info(f"aim: fixed rail {self.cfg.rail_deg} deg, expected {exp:.2f} m, target {rng:.2f} m")

    def cock(self) -> None:
        """D51: cock draws the carriage (COCKED), then the take-up winds the cock slack in (READY: by wound length,
        0.26 m, or earlier by tension, 3 N; D51.md state 3). Fire only from READY."""
        try:
            if self.base.status(timeout=1.0).get("ready"):
                self.shot["cocked"] = True
                return
        except (BaseError, BaseTimeout, BaseDisconnected):
            pass
        self.ask("Cock the launcher now? The spring is drawn and stays drawn until the shot (D51 has no de-cock). "
                 "Keep hands and the line clear of the rail.", ["Cock", "Abort"], danger=True)
        self.base_idle()
        m = self.base.event_mark()
        self.go.cock()                       # already READY: COCKED and READY at once
        self.shot["cocked"] = True
        e = self.wait_evt("READY", self.cfg.cock_timeout_s, m)
        c = next((x for x in self.base.events(m) if x.get("evt") == "COCKED"), {})
        if c.get("seated") is False:
            self.log.warn("COCKED with seated false: the dart was not seen in the carriage at the cock (arm refuses "
                          "NOT_SEATED until the operator confirms it with cal seated)")
        how = f"by {e['by']}, {e.get('wound_m')} m wound" if e.get("by") else "already taken up"
        self.log.info(f"cocked and taken up ({how}, {e.get('tension_n')} N)")

    def wait_launcher_rest(self) -> None:
        """After the shot: wait for the launcher RESET (the reel refuses BUSY until then)."""
        m0 = self.shot.pop("fire_mark", None)      # only the first attempt may look back to the shot
        t = self.tel()
        if t.get("phase") == "REST" and t.get("state") in ("IDLE", "READY", "HOLD"):
            return
        if m0 is not None:
            try:
                self.wait_evt("RESET", self.cfg.reset_timeout_s, m0)
                return
            except BaseTimeout:
                pass
        # HOLD counts as at rest too (a held tow): telemetry right after a LIMIT can still say TOW
        self.wait_tel(lambda t: t.get("state") in ("IDLE", "READY", "HOLD") and t.get("phase") == "REST",
                      self.cfg.reset_timeout_s if m0 is None else 5.0, "launcher at rest")

    def arm(self) -> None:
        """Arm the dart landing detector right before the shot (/stop disarms it). By default auto=0: the dart only
        records the flight and the mission anchors after the landing zone verdict."""
        try:
            st = self.dart.status()
            if st.get("imu_ok") is False:
                self.ask("The dart IMU is not reporting (imu_ok false): the launch and landing cannot be seen and there "
                         "will be no flight log. Fire anyway (landing from the video and your call)?",
                         ["Fire without IMU", "Abort"], danger=True)
        except DartError:
            pass
        try:
            try:
                s = self.dart.arm(True, auto=self.cfg.auto_anchor_on_landing)
            except DartRefused as e:
                if not (e.reason.startswith("anchored") or e.reason.startswith("legs out")):
                    raise
                # API v4: /arm is refused while ANCHORED (legs out). Never fire a dart with its legs out:
                # release it (pods and leg folded), then arm again.
                self.ask(f"The dart is ANCHORED ({e.reason}): its legs are out and it must not be fired like that. "
                         "Release it (stows the legs), then arm?", ["Release the dart", "Abort"], danger=True)
                self.dart_anchored = True
                try:
                    self.release_dart()
                    s = self.dart.arm(True, auto=self.cfg.auto_anchor_on_landing)
                except DartRefused as e2:
                    # never reach the generic "Continue without" below with the legs out (review 6 #4)
                    raise StepFailed(f"dart still anchored or refused after the release ({e2.reason}): use the "
                                     "manual dart keys, then Retry")
            self.shot["dart_phase_at_arm"] = s["phase"]
            self.shot["dart_t_ms_at_arm"] = s.get("t_ms")
            if not s.get("armed"):
                raise StepFailed("dart did not arm")
        except DartRefused as e:
            if e.reason.startswith("anchored") or e.reason.startswith("legs out"):
                raise StepFailed(f"dart still anchored after the release ({e.reason}): use the manual dart keys")
            c = self.ask(f"Dart refused to arm ({e.reason}). Without it there is no flight log and landing comes "
                         "from the line and video only. Continue?", ["Continue without", "Retry", "Abort"])
            if c == "Retry":
                raise StepFailed(f"dart refused arm: {e.reason}")
        except DartError as e:
            self.log.warn(f"dart not answering at arm: {e} (landing will be detected from the line and video)")
        if self.run_dir:
            for name, c in self.cams.items():
                if c is None:
                    continue
                try:
                    c.start_recording(os.path.join(self.run_dir, f"{name}_shot{self.reshoots}.avi"))
                except Exception as e:
                    self.log.warn(f"{name} recording failed: {e}")

    def dart_is_out(self) -> bool:
        """True when telemetry says the dart has left the launcher (line out, or not seated with the carriage home:
        SW_SEATED is open whenever the carriage is drawn, seated or not)."""
        t = self.tel()
        return (t.get("line_m") or 0) > 0.3 or dart_seated(t) is False

    def fire(self) -> None:
        if self.shot.get("fire_sent") and self.dart_is_out():
            # the shot happened but its FIRED event was lost (USB glitch, reset): carry on with the flight
            self.log.warn("dart already out after the fire command: continuing to FLIGHT")
            self.shot.setdefault("t_fire", self.shot["fire_sent"])
            return
        try:
            st = self.base.status()                      # fresh, unlike telemetry right after READY
        except (BaseError, BaseTimeout):
            st = {}
        if st.get("ready") is False:
            self.log.info("launcher not READY: cocking again")
            self.cock()
            try:
                st = self.base.status()
            except (BaseError, BaseTimeout):
                st = {}
        if st.get("seated") is False and st.get("phase") == "COCKED":
            # a restart while drawn (or the dart taken out at the cock) loses the seated reading: arm would refuse
            # NOT_SEATED. Only the operator can see the dart in the drawn carriage.
            self.ask("The base lost the seated reading (a restart while drawn). Is the dart in the carriage and tied "
                     "on? Look at it.", ["Dart is in and tied on", "Abort"], danger=True)
            self.go.cal_seated()
        self.ask(f"FIRE (fixed {self.cfg.rail_deg:.0f} deg rail, about {self.expected_range():.1f} m)? Area clear, "
                 "tether on, line free, everyone behind the launcher?", ["Fire", "Abort"], danger=True)
        self.ask("Second confirmation: FIRE NOW?", ["FIRE NOW", "Abort"], danger=True)
        with self.fire_lock:               # STOP takes this lock too, so it can never slip between arm and fire
            self.check_cancel()
            token = self.base.arm()
            self.check_cancel()
            m = self.base.event_mark()
            self.shot["fire_mark"] = m
            c = self.cams.get("dart")
            if c is not None and hasattr(c, "hold"):
                c.hold(time.time() - self.cfg.pre_s)     # keep the launch frames until the analysis has them
            self.base.fire(token)
            self.shot["fire_sent"] = time.time()
        try:
            e = self.wait_evt("FIRED", self.cfg.fire_timeout_s, m)
        except (BaseTimeout, BaseDisconnected):
            if self.dart_is_out():
                self.log.warn("no FIRED event but the dart is out: continuing to FLIGHT")
                self.shot["t_fire"] = self.shot["fire_sent"]
                return
            raise
        self.shot["t_fire"] = e.get("_t", time.time())
        self.log.info("FIRED")

    def wait_landing(self) -> None:
        """Landed when the dart says so, or the line has stopped paying out (and the dart video is still)."""
        t_fire = self.shot.get("t_fire", time.time())
        t_end = time.time() + self.cfg.land_timeout_s
        last_line, line_t = None, time.time()
        sources = set()
        # a dart still showing LANDED from an earlier shot only counts after it has been seen in FLIGHT again
        stale = self.shot.get("dart_phase_at_arm") != "ARMED"     # any arm not confirmed needs a seen FLIGHT
        seen_flight = False
        while time.time() < t_end:
            self.check_cancel()
            t = self.tel()
            line = t.get("line_m")
            if line is not None:
                if last_line is None or abs(line - last_line) > 0.02:
                    last_line, line_t = line, time.time()
                elif line > 1.0 and time.time() - line_t >= self.cfg.still_s:
                    sources.add("line")
            try:
                # C2: never poll faster than 5 Hz overall: the App's DartPoller keeps a fresh status, read it
                ds = self.dart.status_cached(0.3) if hasattr(self.dart, "status_cached") else self.dart.status()
                if ds["phase"] == "FLIGHT":
                    seen_flight = True
                t_arm = self.shot.get("dart_t_ms_at_arm")
                if isinstance(t_arm, (int, float)) and isinstance(ds.get("t_ms"), (int, float)) and ds["t_ms"] < t_arm:
                    # the dart rebooted (power plug dropout at impact): armed state and flight log are lost.
                    # fw-dart: treat it as landed, then /stop and /auto.
                    self.shot["dart_rebooted"] = True
                    sources.add("dart")
                    self.log.warn(f"dart rebooted during the flight (reset {ds.get('reset')}): treating as landed")
                if ds["phase"] in ("LANDED", "ANCHORING", "ANCHORED") and (seen_flight or not stale):
                    sources.add("dart")
            except DartError:
                pass
            if self._video_still(t_fire):
                sources.add("video")
            if "dart" in sources or len(sources) >= 2 or ("line" in sources and time.time() - t_fire > 3.0):
                break
            self.sleep(0.1)
        self.shot["landing_sources"] = sorted(sources)
        self.shot["line_out_m"] = self.tel().get("line_m")
        if not sources:
            self.ask("Landing not detected (no dart signal, line still moving or no data). Is the dart down?",
                         ["Dart is down", "Abort"], danger=True)
            self.shot["landing_sources"] = ["operator"]
        self.log.info(f"landed ({', '.join(self.shot['landing_sources'])}), line out {self.shot['line_out_m']} m")
        self.sleep(self.cfg.settle_s)

    def _video_still(self, t_fire: float) -> bool:
        c = self.cams.get("dart")
        if c is None:
            return False
        try:
            fr = [f for f in c.buffer(1.0) if f.t > t_fire + 0.8 and not f.bad]
        except Exception:
            return False
        if len(fr) < 8:
            return False
        import numpy as np
        a = [np.asarray(f.img[::8, ::8], dtype=np.float32).mean(axis=2) for f in fr[-8:]]
        diffs = [float(np.abs(a[i + 1] - a[i]).mean()) for i in range(len(a) - 1)]
        return max(diffs) < 4.0

    def landing_zone(self) -> str:
        t_fire = self.shot.get("t_fire", time.time())
        frames = []
        c = self.cams.get("dart")
        if c is not None:
            try:
                try:
                    frames = c.buffer(since=t_fire - self.cfg.pre_s)   # filters before decoding held frames
                except TypeError:          # cameras without since=
                    frames = [f for f in c.buffer() if f.t >= t_fire - self.cfg.pre_s]
            except Exception as e:
                self.log.warn(f"no dart frames: {e}")
        fl = None
        try:
            # /flightlog is refused (409) while armed, in FLIGHT or with motors running: let the dart decide first
            ph = None
            done = ("LANDED", "ANCHORED", "IDLE", "FAULT", "ARMED", "ANCHORING", "RELEASING")
            still = None
            try:
                ph = self.dart.wait_phase(done, 3.0, poll=0.3, fail=(), cancel=self.cancel)["phase"]
            except DartError as e:
                if "cancelled" in str(e):
                    raise Aborted("operator STOP")
                try:
                    still = self.dart.status().get("phase")
                except DartError:
                    still = None                       # link gap: never stop blind, wait for the dart instead
                if still != "FLIGHT":               # a link gap or a running sequence: wait as before, never stop
                    try:
                        ph = self.dart.wait_phase(done, 37.0, poll=0.3, fail=(), cancel=self.cancel)["phase"]
                    except DartError as e3:
                        if "cancelled" in str(e3):
                            raise Aborted("operator STOP")
            # the mission already decided the dart is down (line, video or the operator) and the dart CONFIRMS it
            # is still in FLIGHT: a full /stop ends flight tracking (landing "stop", the log freezes 3 s later;
            # API v4; /stop?disarm=0 would keep tracking) instead of waiting up to 40 s for the dart's own timeout.
            # Never while ANCHORING or RELEASING (review 6 #1: that would abort the sequence half way).
            if ph is None and still == "FLIGHT":
                self.log.warn("dart still in FLIGHT after the landing decision: ending its flight tracking")
                try:
                    self.dart.stop()
                    ph = self.dart.wait_phase(done, 6.0, poll=0.3, fail=(), cancel=self.cancel)["phase"]
                except DartError as e2:
                    if "cancelled" in str(e2):
                        raise Aborted("operator STOP")
            if ph == "ARMED":
                self.log.warn("dart still ARMED (launch not seen): disarming to read the live log")
                self.dart.arm(False)
            self._wait_log_frozen()
            fl = self._flightlog_through_gaps()
            t_arm = self.shot.get("dart_t_ms_at_arm")
            if not fl.get("samples"):
                self.log.warn("flight log is empty (dart was not armed or saw no launch)")
                fl = None
            elif self.shot.get("dart_phase_at_arm") != "ARMED" or fl.get("t_launch_ms") is None or (
                    isinstance(t_arm, (int, float)) and fl["t_launch_ms"] < t_arm):
                self.log.warn("flight log is not from this shot (arm not confirmed or launch before the arm): ignored")
                fl = None
            else:
                fl = remap_flightlog(fl, self.cfg.imu_axes)
            if self.run_dir:
                import json
                if fl is not None:
                    with open(os.path.join(self.run_dir, f"flightlog_shot{self.reshoots}.json"), "w") as f:
                        json.dump(dict(fl, clock_offset_s=self.dart.clock_offset()), f)
        except DartError as e:
            self.log.warn(f"no flightlog: {e}")
        for name, cam in self.cams.items():
            if cam is not None and name == "dart":
                try:
                    p = cam.stop_recording()
                    if p:
                        self.log.write("file", name=f"{name} video", path=p)
                except Exception:
                    pass
        self.log.info(f"analysing {len(frames)} dart frames")
        off = self.dart.clock_offset() if hasattr(self.dart, "clock_offset") else None
        kw = dict(t_fire=t_fire, log=self.log.warn, clock_offset_s=off)
        extra = dict(aim_pitch_deg=self.shot.get("pitch_actual") or self.shot.get("pitch_deg"), drag_n=self.cfg.drag_n,
                     video_latency_s=self.cfg.video_latency_s)
        if self.cfg.dart_lens is not None:
            extra["dart_lens"] = self.cfg.dart_lens
        try:      # jetson-vision: the commanded pitch and the clutch drag are strong priors for the range
            res = self.analyse(frames, fl, self.run_dir, **extra, **kw)
        except TypeError as e:
            if not any(k in str(e) for k in extra):
                raise
            res = self.analyse(frames, fl, self.run_dir, **kw)
        if c is not None and hasattr(c, "release_hold"):
            c.release_hold()
        self.results = res
        self.on_results(res)
        self.tell_line_out(res)
        self.log.write("result", msg="landing zone", terrain=res.get("terrain"), flight=res.get("flight"),
                       mosaic=res.get("mosaic"), errors=res.get("errors"))
        tr = res.get("terrain") or {}
        verdict = tr.get("verdict", "UNSURE")
        cls = tr.get("cls", "unknown")
        score = tr.get("score", 0)
        reasons = " ".join(tr.get("reasons", [])[:4])
        head = f"Landing zone: {cls.replace('_', ' ')}, score {score}/100, verdict {verdict.replace('_', ' ')}. {reasons}"
        if verdict == "GO":
            choices = ["Anchor", "Retrieve and reshoot", "Abort"]
        else:
            choices = ["Retrieve and reshoot", "Anchor anyway", "Abort"]
        c = self.ask(head, choices, danger=(verdict != "GO"))
        if c == "Retrieve and reshoot":
            return "reshoot"
        return "anchor"

    def _flightlog_through_gaps(self, gap_s: float = 10.0) -> dict:
        """GET /flightlog, riding out a WiFi gap of up to gap_s (the log stays on the dart until the next arm, so it
        is worth waiting for: without it the range and the landing tilt are video only). Refusals (409) are answers
        and are not retried here (the client already retries busy)."""
        t_end = time.time() + gap_s
        while True:
            try:
                return self.dart.flightlog()
            except DartRefused:
                raise
            except DartError as e:
                if time.time() >= t_end:
                    raise
                self.log.warn(f"flight log not reached ({e}): trying again")
                self.sleep(1.0)

    def _wait_log_frozen(self, timeout: float = LOG_FREEZE_WAIT_S) -> None:
        """API v4: the flight log freezes 3 s after the landing (10 s after launch for a long flight) with the rest
        samples the landing tilt needs. Wait for log_frozen (or a dart without the field, or the time limit: the
        live ring still holds the flight then), reading the poller's status, never faster than 5 Hz."""
        t_end = time.time() + timeout
        while time.time() < t_end:
            self.check_cancel()
            try:
                s = self.dart.status_cached(0.3) if hasattr(self.dart, "status_cached") else self.dart.status()
            except DartError:
                return
            if "log_frozen" not in s or s.get("log_frozen") or s.get("phase") in ("IDLE", "ARMED"):
                return
            self.sleep(0.25)
        self.log.warn("dart flight log not frozen yet: reading the live log")

    def tell_line_out(self, res: dict) -> None:
        """The base has no payout sensor (line_m is null after a shot): give it our estimate (PROTOCOL set line_m).
        R2-C2: a video-only range can be far too long (9 m against 5 m), and a long estimate would let the capstan
        reel-in seat the dart on the capstan. So the flight range is used only when the IMU flight log backs it, and
        never beyond what the C3 table allows; otherwise the ballistic solution's line out."""
        fl = res.get("flight") or {}
        sol = (self.shot.get("solution") or {})
        est, src = None, ""
        rng = fl.get("range_m")
        imu = "imu" in str(fl.get("source") or "").lower()
        if imu and isinstance(rng, (int, float)) and 0.5 < rng < 30:
            est, src = rng * 1.05 + 0.3, "IMU flight log"     # straight distance plus a little sag and the rail
        elif sol.get("line_out_m"):
            est, src = sol["line_out_m"], "the fixed-rail range"
        if est is None:
            return
        rmax = sol.get("range_max_m")
        if isinstance(rmax, (int, float)) and rmax > 0:
            est = min(est, rmax * 1.1 + 0.5)
        est = round(min(est, 100.0), 2)
        self.shot["line_est_m"] = est
        try:
            self.base.set("line_m", est)
            self.log.info(f"told the base line_m = {est} m ({src})")
        except (BaseError, BaseTimeout, BaseDisconnected) as e:
            self.log.warn(f"could not set line_m on the base: {e}")

    def anchor(self) -> Optional[str]:
        if self.shot.pop("dart_rebooted", False):
            self.dart.safe_stop()              # clears a reboot FAULT before /auto
        s = self.dart.status()
        if s["phase"] == "FLIGHT":
            # /auto is refused in FLIGHT: the dart's own landing decision ends it (15 s timeout at worst)
            self.log.info("dart still in FLIGHT: waiting for its landing decision")
            s = self.dart.wait_phase(("LANDED", "ANCHORING", "ANCHORED", "IDLE", "ARMED"), 17.0, cancel=self.cancel)
        if s["phase"] == "ANCHORED":
            self.dart_anchored = True
            return None
        if s["phase"] == "ARMED":
            # the dart never saw the launch: /auto is refused while armed ("disarm first")
            self.log.warn("dart still ARMED (launch not seen): disarming before /auto")
            self.dart.arm(False)
        if s["phase"] not in ("ANCHORING",):
            # dart v4.3 (v34): /auto rights a dart on its side or back by itself (seq "righting: ...", phase ANCHORING);
            # it no longer refuses "not upright". A dart it cannot right ends in fault NOT_UPRIGHT (below).
            try:
                self.dart.auto()
            except DartRefused as e:
                if e.reason.startswith("motors hot"):
                    raise StepFailed(f"dart refused auto: {e.reason} (after a long milling deploy). Wait a minute, "
                                     "then Retry", choices=["Retry", "Release and reshoot"])
                elif e.reason.startswith("battery low"):
                    raise StepFailed(f"dart refused auto: {e.reason} (it keeps enough charge to let go)",
                                     choices=["Release and reshoot"])
                elif "already anchored" not in e.reason:
                    raise StepFailed(f"dart refused auto: {e.reason}", choices=["Retry", "Release and reshoot"])
        try:
            s = self.dart.wait_phase("ANCHORED", self.cfg.anchor_timeout_s, cancel=self.cancel,
                                     log=self.log.info)
        except DartError as e:
            if "cancelled" in str(e):
                raise Aborted("operator STOP")
            if "NOT_UPRIGHT" in str(e):
                # dart v4.3: 6 righting moves (leg flip from its back, pods roll from a flank) did not get it belly
                # down; leg and pods are folded. Another /auto would try the same moves again. The camera decides:
                # reel it in and reshoot, or (IMU axes wrong, or it lies well enough) anchor it as it lies.
                c = self.ask(f"The dart could not right itself (NOT_UPRIGHT: {e}). Look at the dart camera. Reel it in "
                             "and shoot again, or force the anchor if the picture shows it lying belly down?",
                             ["Release and reshoot", "Force anchor", "Abort"], danger=True)
                if c == "Release and reshoot":
                    return c
                self.dart.auto(force=True)
                try:
                    s = self.dart.wait_phase("ANCHORED", self.cfg.anchor_timeout_s, cancel=self.cancel,
                                             log=self.log.info)
                except DartError as e2:
                    if "cancelled" in str(e2):
                        raise Aborted("operator STOP")
                    raise StepFailed(f"dart did not anchor (forced): {dart_fault_text(e2)}",
                                     choices=["Retry", "Release and reshoot"])
            elif "NO_GROUND" in str(e):
                # older dart firmware (v4.2 kick leg): the kick swung through air. A new /auto faults again
                raise StepFailed(f"dart on its back or side (NO_GROUND: {e}). Retrying the anchor faults again: "
                                 "release it and reshoot", choices=["Release and reshoot"])
            else:
                raise StepFailed(f"dart did not anchor: {dart_fault_text(e)}", choices=["Retry", "Release and reshoot"])
        self.dart_anchored = True
        warn = [w for w in (s.get("warnings") or []) if w]
        self.shot["anchor_warnings"] = warn
        if warn:
            c = self.ask(f"Dart anchored WITH WARNINGS ({', '.join(warn)}): the anchor may be weak. "
                         "Tow anyway (the check pull comes first), or release and reshoot?",
                         ["Tow anyway", "Release and reshoot", "Abort"], danger=True)
            if c == "Release and reshoot":
                return c
        self.log.info("dart anchored")
        return None

    def anchored_check(self) -> Optional[str]:
        """Pull to check_n. If the line stops coming in, the dart holds. If it keeps coming in at the check tension,
        the dart is dragging."""
        self.wait_launcher_rest()
        self.base_idle()
        line0 = self.tel().get("line_m") or 0.0
        m = self.base.event_mark()
        self.go.tow(max_n=self.tow_max_n(self.cfg.check_n), duty=self.cfg.reel_duty * 0.6)
        try:
            e = self.wait_evt(("LIMIT", "SEATED"), 30.0, m)
        except BaseTimeout:
            self.base.safe_stop()
            raise StepFailed("check pull never reached the test tension: the dart may be dragging",
                             choices=["Retry", "Release and reshoot"])
        t1 = self.fresh_after(time.time())        # the telemetry right after LIMIT is often stale (the seated contact)
        if e.get("evt") == "SEATED" or sw_closed(t1, "S"):
            self.stop_settle()
            raise StepFailed("the dart came all the way home during the check (it did not hold)",
                             choices=["Release and reshoot"])
        # Reaching the check tension is itself the main evidence: a dart dragging over the ground pulls only a few N.
        # The worm self-locks after LIMIT, so line cannot come in during the hold; instead watch the tension
        # estimate for a decay that means the anchor is creeping out.
        line1 = t1.get("line_m") or 0.0
        n1 = e.get("tension_n", t1.get("tension_n"))
        self.sleep(self.cfg.check_hold_s)
        t = self.tel()
        n2 = t.get("tension_n")
        decayed = (n1 is not None and n2 is not None and n2 < self.cfg.check_keep_frac * float(n1))
        held = not decayed
        self.shot["check"] = {"line_in_m": round(line0 - line1, 3), "tension_n": n2, "tension_at_limit_n": n1,
                              "held": held, "tension_source": "current estimate"}   # D51: no load cell
        if not held:
            raise StepFailed(f"tension fell from {n1} to {n2} N during the hold: the anchor is slipping",
                             choices=["Retry", "Release and reshoot"])
        self.log.info(f"anchor holds at {t.get('tension_n')} N")
        return None

    def tension_uncalibrated(self, k=None) -> bool:
        """F28: the base's tension_cal flag (get tension_cal) when the firmware has it, else k_n_per_a against the
        params.py default and the earlier firmware defaults."""
        try:
            flag = self.base.get("tension_cal").get("val")
            if isinstance(flag, bool):
                return not flag
        except (BaseError, BaseTimeout, BaseDisconnected):
            pass                                   # older firmware: BAD_KEY
        if k is None:
            try:
                k = self.base.get("k_n_per_a").get("val")
            except (BaseError, BaseTimeout, BaseDisconnected):
                return True                        # cannot tell: fail closed (review 6 #3)
        return k_is_factory(k, params_k=params_default_k())

    def tow_max_n(self, want: float) -> float:
        """max_n for a pull: the wanted tension, at most 50 N, and at most the close-tow cap for the line out (D51g:
        with the dart close the line's turn over the lip roller would push the carriage off its stop; the firmware
        applies the same cap, this keeps the mission's numbers and log honest)."""
        line = self.tel().get("line_m")
        m40, m50 = params_tow_cap_m()
        cap = tow_cap_n(line, m40, m50, self.cfg.rail_deg)
        n = round(min(float(want), 50.0, cap), 1)
        if n < float(want):
            self.log.info(f"tow capped at {n} N (dart close: line out {line} m; 40 N needs the dart beyond {m40} m, "
                          f"50 N beyond {m50} m)")
            self.shot["tow_capped_n"] = n
        return n

    def tow(self) -> None:
        # D51 has no load cell: tension_n is always the current estimate (also while it is shown in HOLD), so the
        # calibration is checked every time
        try:
            k = self.base.get("k_n_per_a").get("val")
        except (BaseError, BaseTimeout):
            k = None
        if self.tension_uncalibrated(k) and not self.cfg.allow_uncalibrated_tow:
            raise StepFailed(f"TOW refused: no load cell and the tension constants are not calibrated (k_n_per_a {k}), so the tension limit "
                             "cannot be trusted (a test reached 61 N against 40 N). Calibrate free_a and k_n_per_a "
                             "(firmware/base/CALIBRATION.md (d) and (f)), then Retry; or release the dart.",
                             choices=["Retry", "Release the dart"])
        lc = False                 # D51: no load cell; tension_n is the current estimate (held during HOLD)
        rounds = 0
        while rounds < self.cfg.tow_max_rounds + getattr(self, "_extra_tow_rounds", 0):
            rounds += 1
            self.check_cancel()
            self.wait_launcher_rest()
            m = self.base.event_mark()
            fresh = self.fresh_after(getattr(self, "_last_limit_t", 0.0))   # F18: the state right after LIMIT is stale
            tn_now = fresh.get("tension_n")
            if lc and tn_now is not None and tn_now >= 0.95 * self.cfg.tow_limit_n:
                # a load cell reading is real: the line is still at the limit, do not pull again
                self.log.info(f"line already at {tn_now} N: not pulling again")
                r = self.rover.tow_assist(self, tn_now)
                if r == "done":
                    return
                if r == "abort":
                    raise Aborted("operator chose Abort")
                continue
            if lc and fresh.get("state") == "TOW":
                # load cell: the firmware already winds again by itself when the held line slackens; just wait
                self.log.info("base is already winding (slack taken up by itself)")
            else:
                if fresh.get("state") in ("HOLD", "TOW", "REEL"):
                    # F22 (by design): without a load cell the HOLD keeps its held estimate at the limit, so a tow
                    # re-sent from HOLD answers LIMIT "already at the limit" and never takes up the rover's slack.
                    # stop first (wait for ABORTED), then a new reel: the firmware restarts at minimum duty and
                    # cuts in about 110 ms if the line really is still at the limit.
                    self.stop_settle()
                    m = self.base.event_mark()
                try:
                    self.shot["towed"] = True        # the tow shortens the line by an amount the landing estimate does not know
                    self.go.tow(max_n=self.tow_max_n(self.cfg.tow_limit_n), duty=self.cfg.reel_duty)
                except BaseError as be:
                    if be.err != "BUSY":
                        raise
                    self.log.info("base busy winding by itself: waiting for its LIMIT")
            e = self._wait_limit_watching_anchor(m, 60.0)
            if e.get("evt") == "SEATED" or sw_closed(self.fresh_after(time.time()), "S"):
                self.stop_settle()
                raise StepFailed("the dart came home during the tow: the anchor pulled out",
                                 choices=["Release and bring home"])
            self._last_limit_t = time.time()
            tn = e.get("tension_n", self.tel().get("tension_n"))
            self.log.info(f"tow round {rounds}: holding at {tn} N, line {self.tel().get('line_m')} m")
            r = self.rover.tow_assist(self, tn)
            if r == "done":
                self.log.info("rover free")
                return
            if r == "abort":
                raise Aborted("operator chose Abort")
        c = self.ask(f"Tow round limit ({self.cfg.tow_max_rounds + getattr(self, '_extra_tow_rounds', 0)}) reached. Release the dart now?",
                     ["Release the dart", "Keep towing", "Abort"])
        if c == "Keep towing":
            self._extra_tow_rounds = getattr(self, "_extra_tow_rounds", 0) + 10   # this mission only
            return self.tow()

    def _anchor_moving(self) -> bool:
        """Dart API v4.1 `moving`: while ANCHORED the dart tilted over 2 deg from where it anchored, or felt more
        than 0.15 g, for 200 ms: the anchor is moving under the tow. Read from the poller's status."""
        try:
            s = self.dart.status_cached(0.3) if hasattr(self.dart, "status_cached") else self.dart.status()
        except DartError:
            return False
        return bool(s.get("moving")) and s.get("phase") == "ANCHORED"

    def _wait_limit_watching_anchor(self, mark: int, timeout: float) -> dict:
        """Wait for the tow's LIMIT (or SEATED) event, and stop the reel at once if the dart says its anchor is
        moving (API v4.1): a dragging anchor ploughs out under more pull."""
        t_end = time.monotonic() + timeout
        while True:
            left = t_end - time.monotonic()
            if left <= 0:
                raise BaseTimeout(f"no LIMIT or SEATED event from the base in {timeout:.0f} s")
            try:
                return self.wait_evt(("LIMIT", "SEATED"), min(0.5, left), mark)
            except BaseTimeout:
                pass
            if self._anchor_moving():
                self.stop_settle()
                self.shot["anchor_moved"] = True
                raise StepFailed("the dart says its anchor is MOVING under the tow (it tilted or slid): reel stopped. "
                                 "Release it and reshoot, or Retry with a lower tow limit",
                                 choices=["Release and reshoot", "Retry"])

    def release_dart(self) -> None:
        try:
            s = self.dart.status()
        except DartError as e:
            raise StepFailed(f"dart unreachable for release: {e}")
        if s["phase"] in ("IDLE", "LANDED", "ARMED") and not self.dart_anchored:
            return
        if self.tel().get("state") in ("HOLD", "TOW", "REEL", "RETRIEVE", "JOG"):
            self.stop_settle()   # 10.1 step 14: stop FIRST (ABORTED); the worm holds the line while the dart lets go
        try:
            self.dart.release()
        except DartRefused as e:
            if e.reason.startswith("busy") or e.reason.startswith("in flight") or e.reason.startswith("fault latched"):
                # an anchor sequence still running, the dart still in FLIGHT or a latched fault: /stop ends or
                # clears them (the log is kept)
                self.dart.stop()
                self.dart.release()
            else:
                raise StepFailed(f"dart refused release: {e.reason}")
        try:
            self.dart.wait_phase(("IDLE",), self.cfg.release_timeout_s, cancel=self.cancel, log=self.log.info,
                                 want_seq="released")
        except DartError as e:
            if "cancelled" in str(e):
                raise Aborted("operator STOP")
            raise StepFailed(f"dart release did not finish: {dart_fault_text(e)}. Use the manual dart keys, then Retry.")
        self.dart_anchored = False
        self.log.info("dart released")

    def retrieve(self) -> None:
        """D51: base retrieve: full duty down to 1.5 m of line, then the approach duty until the dart seats in the
        carriage (SEATED). DART_STUCK over retrieve_limit_n or after the firmware's time limit."""
        t = self.tel()
        if dart_seated(t):
            return
        self.wait_launcher_rest()
        self.base_idle()
        line = self.tel().get("line_m")
        if line is None and not self.shot.get("towed"):
            line = self.shot.get("line_est_m")
            if line is not None:
                try:
                    self.base.set("line_m", line)     # lets the base reel the first part at full duty
                except (BaseError, BaseTimeout, BaseDisconnected):
                    pass
        max_s = approach_max_s(line, self.cfg.approach_duty)
        m = self.base.event_mark()
        self.go.retrieve(duty=self.cfg.approach_duty, max_n=self.cfg.retrieve_limit_n, max_s=max_s)
        self._wait_seated(m, (self.cfg.retrieve_timeout_s or max_s) + 10.0)

    def _wait_seated(self, m: int, timeout: Optional[float] = None) -> None:
        try:
            self.wait_evt(("SEATED",), timeout or 600.0, m)
        except BaseError as be:
            if be.err == "DART_STUCK":
                why = (be.reply or {}).get("why", "") if isinstance(be.reply, dict) else ""
                raise StepFailed(f"the dart did not come home (DART_STUCK {why}): the line may be snagged or the dart "
                                 "still anchored; check the line and the carriage, then Retry")
            raise
        self.log.info("dart seated")

    def reshoot(self) -> None:
        self.reshoots += 1
        self.log.info(f"retrieving for reshoot {self.reshoots}")
        try:
            ph = self.dart.status()["phase"]
        except DartError:
            ph = None
        if ph in ("ANCHORING", "ANCHORED") or self.dart_anchored:
            self.dart_anchored = True
            self._do("RELEASE", self.release_dart)
        self.bring_home()
        if self.reshoots > self.cfg.max_reshoots:
            raise Aborted(f"dart retrieved; reshoot limit ({self.cfg.max_reshoots}) reached")
        self._set_step("AIM")
        self.ask("Dart is home. Check the dart and the line, set the new target if needed, then shoot again.",
                 ["Shoot again", "Abort"])


class _Motion:
    """base.<motion>(...) through the mission's lock: STOP (abort) takes the same lock, so no motion command can be
    sent after STOP was pressed (review round 4 #2)."""

    def __init__(self, mission):
        self.m = mission

    def __getattr__(self, name):
        fn = getattr(self.m.base, name)

        def call(*a, **k):
            with self.m.fire_lock:
                self.m.check_cancel()
                return fn(*a, **k)
        return call


class StepFailed(Exception):
    """A step could not complete; choices (optional) replace Retry in the operator prompt."""

    def __init__(self, msg: str, choices: Optional[List[str]] = None):
        super().__init__(msg)
        self.choices = choices
