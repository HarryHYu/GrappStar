"""GrappStar mission: the whole shot from preflight back to a seated dart, with operator confirmations and fault
handling.

The base (base/spec/D51.md v3, firmware/base/PROTOCOL.md, fw base-3.0.8): one wiper motor, the direction picks the job;
the rail is fixed at 34 deg. There is no aim, and a drawn spring can only be emptied by a shot.
  PREFLIGHT       base link, no fault, dart seated (or the launcher already READY), battery, dart reachable, videos,
                  a target
  AIM             no base motion: the fixed rail lands the dart about 4.8 m out (3.5 m with two springs); the operator turns and places the rover
                  so the target is at that distance
  COCK            base cock: about a minute of small steps, each followed by a take-up of the loose line, then COCKED
                  and READY
  ARM             arm the dart landing detector (log only: the mission anchors after the verdict), start recording
  FIRE            double confirmation, then base arm (token) and fire (a few more small steps, FIRED at the release, up
                  to about half a minute; RESET follows)
  FLIGHT          wait for the landing: dart phase LANDED, or the dart video goes still
  LANDING_ZONE    flight analysis, terrain verdict, aerial map; tell the base the line out (set line_m);
                  operator chooses: anchor, or retrieve and reshoot
  ANCHOR          dart /auto, wait ANCHORED. While the dart reports "deploy + drills" or "drills finishing" the base winds the line
                  in gently (base creep), so the drills are pushed into the ground (switch: cfg.drag_in)
  CHECK           test pull (check_n; capped when the dart is not surely in): it counts only if the pull was really felt and the
                  line stands still (dart status "ground" first: not_in is never pulled)
  TOW             tow to the tension limit, hold, rover drives (hook or operator), repeat until free
  RELEASE         base stop (the worm holds the line), dart /release, wait for seq "released"
  RETRIEVE        base retrieve: full duty down to 1.5 m of line, then slowly until the dart seats in the carriage
  DONE            the dart is home; the next mission cocks again

Reshoot path (NO GO or a failed anchor): RELEASE if needed, RETRIEVE, then back to AIM. Any error: the base is
stopped and the operator chooses Retry, Skip (only where safe) or Abort. STOP on the page aborts at once. A launcher
left cocked can only be emptied by a shot with the tether on (Recover dart offers it, under double confirmation).
"""
from __future__ import annotations

import datetime

import math
import os
import shutil
import threading
import time
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from .ballistics import RAIL_DEG, Ballistics
from .comms.base import DART_FW, BaseDisconnected, BaseError, BaseTimeout, base_fw_text, fw_age
from .comms.dart import DartError, DartRefused, remap_flightlog
from .rover import OperatorRover, RoverDrive

STEPS = ["PREFLIGHT", "AIM", "COCK", "ARM", "FIRE", "FLIGHT", "LANDING_ZONE", "ANCHOR", "CHECK", "TOW", "RELEASE",
         "RETRIEVE", "DONE"]
SKIPPABLE = {"CHECK", "LANDING_ZONE"}
MOTOR_STEPS = ("COCK", "FIRE", "ANCHOR", "CHECK", "TOW", "RELEASE", "RETRIEVE")     # the steps that turn a motor by themselves
PHONE_GONE = {"stop": ("stop at once", "If this phone goes away (locked, no WiFi, battery): everything stops within 3 seconds, the gearbox holds the line, and it "
                       "asks before it goes on."),
              "go_on": ("finish the step, then wait", "If this phone goes away (locked, no WiFi, battery): THE STEP GOES ON TO ITS END and nobody can press STOP here. "
                        "A second phone or the window on the rover's monitor must be open.")}
DRAWN_STEPS = ("COCK", "FIRE")      # a failure here can leave the launcher drawn (only a shot empties it)
RETRIEVE_MAX_S = 600.0           # the longest retrieve the firmware allows (it computes its own limit from line_m)
DRILL_SEQS = ("deploy + drills", "drills finishing")     # the dart's anchor steps in which the drills go into the ground
LOG_FREEZE_WAIT_S = 6.0          # API v4: the flight log freezes 3 s after the landing; wait at most this long
# dart fault codes (firmware/dart/API.md, for the v37 dart) in plain words for the operator. It has no foot
# and no kick leg: the kick channel drives the righting leg, so KICK_* are about that leg; FOOT_JAM and NO_GROUND are
# never raised since v4.3 (kept for older firmware).
DART_FAULT_HELP = {
    "PODS_JAM": "the drill pods jammed part way up during the release: free them by hand or with the ! key",
    "KICK_JAM": "the righting leg stalled before it was folded back (jammed, or its motor wired backwards): check it, "
                "then the @ key to fold it",
    "DRILL_JAM": "a drill stalled while unscrewing: it may be stuck on a stone, try the # key in short taps",
    "FOOT_JAM": "the foot auger stalled while unscrewing (older dart firmware; this dart has no foot)",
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


# the warnings of an anchor that did end (API.md "warnings")
# Arms that are not on their printed stops at 50 deg (after depth_limited or pods_time_limit about 26 to 39 deg): then nothing
# but the worm gear of the one small arm motor holds them against the line, and every newton of pull puts 60 to 70 N mm on it.
# It is assumed to carry about 600 N mm (never measured), so about 9 N of pull could break it, and then the dart can neither
# fold its arms nor let go. Only the dart can say it (status arms_on_stops, dart firmware v4.7): true, false or null (not known,
# always so after a restart). The rule: more than gentle_pull_n ONLY with true. Hence pull_cap_n and arms_out below.
HALFWAY_WARNINGS = ("depth_limited", "pods_time_limit")

# Dart firmware 4.9 says whether it is in the ground: status "ground" = "in", "not_sure" or "not_in", with "ground_why".
# phase ANCHORED alone proves nothing (the arms are out, that is all).
GROUND_HINT = ("Two tries have failed: the ground here is probably too hard. Aim at a softer spot, loosen the soil, or use a "
               "hand anchor.")
HAND_ANCHOR = "Use a hand anchor"
# Up to this the base's "tow" cannot be trusted: the motor's own start reads like 6 to 7 N, more with friction in the winch (see
# check_n), so a low limit answers "holding" on a loose line. Such pulls go through the base's gentle wind-in ("creep", 12 N at
# most), which says "tension" only when it felt the line
RELIABLE_PULL_N = 12.0


def ground_of(s: Optional[dict]) -> Tuple[str, str]:
    """("in" | "not_sure" | "not_in", why). Never "in" unless the dart itself says so (a version check: older programs lack it)."""
    s = s or {}
    if s.get("ground") in ("in", "not_sure", "not_in"):
        return s["ground"], str(s.get("ground_why") or "")
    if "ground" in s:
        return "not_sure", "it restarted and does not remember"
    if "tail_up" in (s.get("warnings") or []):
        return "not_in", "its tail is still in the air"
    return "not_sure", "its program is too old to check"


def arms_down(s: Optional[dict]) -> bool:
    """The dart says that its arms are on their printed stops. False, null and a missing field (firmware before v4.7) are no."""
    return (s or {}).get("arms_on_stops") is True


def fold_unsure(s: Optional[dict]) -> bool:
    """A status after a release that does not promise folded arms (pods_time_limit)."""
    return any(w in HALFWAY_WARNINGS for w in ((s or {}).get("warnings") or []))


def folded(s: Optional[dict]) -> bool:
    """The dart itself says that a release folded its arms, and nothing has moved them since."""
    s = s or {}
    return s.get("phase") == "IDLE" and s.get("seq") == "released" and s.get("arms_on_stops") is False and not fold_unsure(s)


# The line leaves the launcher about 55 cm above the ground, so a light rover tips onto its nose (calculated: at 22 N with
# 3 kg, 27 N with 5 kg, 53 N with 15 kg, wheel base 30 cm). Neither the base nor this program feels it: the pull FALLS while it
# tips, so the limit is never reached and the winch goes on. Only a cap from a test by hand helps (and eyes on the wheels).
TIP_SHARE = 2.0 / 3.0


def tip_cap_n(cfg) -> float:
    """The most the line may ever pull so that the rover stays on its wheels: two thirds of the tipping pull measured by
    hand (tip_pull_n), or untested_tow_n while nobody has measured it. Rounded down to 0.1 N."""
    return math.floor(cfg.tip_pull_n * TIP_SHARE * 10.0) / 10.0 if cfg.tip_pull_n > 0 else cfg.untested_tow_n


# base-3.0.6, PROTOCOL.md part 3: a stop less than about 0.2 s before the release can come too late. The base then finds the
# carriage at the front although it counted the spring as drawn, and says SWITCH_DISAGREE with one of these reasons (the
# second one after a restart). It cannot know whether the dart flew or the contact lies: somebody has to look.
FLEW_TEXT = "The dart probably flew: the launcher was stopped in the last moment before the shot."
UNSEEN_TEXT = "The launcher did not see its own shot. The dart may have flown, or the spring is still drawn."
STUCK_TEXT = "The motor has turned forward, but the small contact at the front of the launcher never opened. It may be stuck, and the spring may be drawn."
WIRES_TEXT = "The carriage moved back while the motor should only wind the line in. The two motor wires are probably swapped, and the spring may be drawn."
# base-3.0.8: other reasons after which nobody knows whether the spring is drawn. (start of the reason, kind, plain words)
LOOK = (("SW_HOME closed while cocked", "flew", FLEW_TEXT), ("SW_HOME closed but the saved", "flew", FLEW_TEXT),
        ("no release seen", "unseen", UNSEEN_TEXT), ("fire cycle took too long", "unseen", UNSEEN_TEXT),
        ("SW_HOME never opened", "front", STUCK_TEXT), ("spring felt, SW_HOME still", "front", STUCK_TEXT),
        ("SW_HOME closed but the spring", "front", "The launcher still pulls after the shot. Perhaps there was no shot, and the spring is still drawn."),
        ("SW_HOME closed while cocking", "front", "The small contact at the front closed while the spring was being drawn."),
        ("SW_HOME opened while winding", "wires", WIRES_TEXT))
AT_REST = ("REST", "RESETTING")
AT_FRONT = "I looked: the sled is at the front"          # the only answer that lets anything move again, and it is asked twice
AT_FRONT_Q = ("Say it a second time. You saw with your own eyes, from 2 m away: the sled touches the two soft rings at the front, and the springs "
              "hang loose? If that is wrong, the next move can shoot.")
EMERGENCY = ("The spring is drawn, and the sled may hang on the line: it can shoot at any moment. Press no button, also when the screen says "
             "READY. Do not touch it, treat it as loaded. Everybody back, nobody in front, yellow plug out. Take the EMERGENCY CARD, box 4 (docs/safety/EMERGENCY_CARD.pdf): the adult, one finger on the line. "
             "Red safety bar in only if the line gives way. This page does not shoot again")
# before every pull of the winch after a shot: somebody who looked at the drills may still stand at the rope
ROPE_Q = "The winch pulls the rope now. Is everybody 3 m away from the rope, to the side, and behind the launcher?"
DRILLS_PULL = "The drills go in, and the winch winds the rope in at the same time, up to 4 minutes. It can jerk. Nobody goes to the dart meanwhile."
SHORT_LINE_M = 0.6          # about 0.3 m of the line lies inside the launcher: the dart is right in front of the rail then
SEATED_Q = ("The launcher does not know whether the dart is still in it (it restarted while drawn, or a shot was stopped in the last moment). "
            "Is the dart in the carriage and tied on? Look from 2 m away, or with the red safety bar in.")


def look_first(st: Optional[dict], tel: Optional[dict] = None) -> Tuple[str, str]:
    """(kind, plain words) when somebody has to look at the launcher before anything else, else ("", ""). st: a base status
    reply (why, no code) or a FAULT event (code, why). tel: with it also every other case where the launcher counts as drawn
    with its carriage contact closed (a jam on the way back to rest): the base then refuses to cock and to shoot."""
    st, tel = st or {}, tel or {}
    if (st.get("code") or st.get("fault") or "SWITCH_DISAGREE") in ("SWITCH_DISAGREE", "BAD_STATE") and st.get("phase") not in AT_REST:
        for start, kind, text in LOOK:
            if str(st.get("why") or "").startswith(start):
                return kind, text
    if str(st.get("why") or "").startswith("wiper over") and st.get("phase") in ("COCKED", "FIRING"):
        return "unseen", UNSEEN_TEXT            # two springs on a jammed drum: the motor pulls on the line until its limit
    if tel.get("phase") == "COCKED" and tel.get("state") != "FIRE" and sw_closed(tel, "H"):
        return "front", "The launcher counts as loaded, but its small contact says that the carriage is at the front."
    return "", ""


def probably_flew(st: Optional[dict]) -> bool:
    """The launcher was drawn, now the carriage is at the front."""
    return look_first(st)[0] == "flew"


def _dot(msg: str) -> str:
    """One full stop at the end, before the next sentence."""
    return msg.rstrip(". ") + "."


def base_err_text(e: BaseError) -> str:
    """Plain words for the refusals of the base that a person has to repair, "" for the others."""
    if e.err == "NO_SHOT_SEEN":
        return ("Not sent. The launcher was told to shoot, and nobody saw the shot end. Do not touch it, treat it as loaded (docs/safety/EMERGENCY_CARD.pdf). Look from 2 m away. "
                "Then press Recover dart: it asks what you saw")
    if e.err == "CURRENT_SENSOR":
        return ("The motor stands still, but the launcher reads that it draws current. A wire of the small current board is loose, or its "
                "zero was never set: launcher bench test, part 1, step 4")
    if e.err == "NOT_SEATED" and e.cmd in ("cock", "jog"):
        return ("The launcher does not see the dart. Push the dart all the way in. Is it in: the small lever behind it is stuck. "
                "Move the lever by hand once")
    if e.err == "SWITCH_DISAGREE" and e.cmd in ("retrieve", "reel"):
        return ("The small lever says that the dart is home, but the line counts as out. Look: is the dart home, all is well. "
                "Is it outside, the lever is stuck: free it by hand")
    if e.err == "SWITCH_DISAGREE" and e.cmd in ("cock", "arm", "fire"):
        return "The launcher and its small contact at the front do not agree. Treat it as loaded. Look from 2 m away first"
    return ""


def dart_fault_text(err) -> str:
    """The error text with the plain explanation of any dart fault code in it."""
    msg = str(err)
    for code, help_ in DART_FAULT_HELP.items():
        if code in msg:
            return f"{msg} ({help_})"
    return msg


def placement(target: Optional[dict], expected_m: float, tol_m: float) -> str:
    """How to move the rover so that the fixed rail lands the dart on the target ("" = it stands right)."""
    t = target or {}
    out, rng, b = [], float(t.get("range_m") or 0), t.get("bearing_deg")
    if not rng > 0:                     # tapped on the sky, or no target at all
        return "This target has no distance (tapped on the sky?)."
    if b is not None and abs(b) >= 1.0:
        out.append(f"Turn the rover {abs(b):.0f} degrees {'right' if b > 0 else 'left'}.")
    if rng and abs(rng - expected_m) > tol_m:
        out.append(f"Drive the rover {abs(rng - expected_m):.1f} m {'closer to' if rng > expected_m else 'away from'} "
                   f"the target (it is {rng:.1f} m away, the shot lands about {expected_m:.1f} m out).")
    return " ".join(out)


BASE_FAULTS = ("STALL", "OVERCURRENT", "ANGLE_SENSOR", "SWITCH_DISAGREE", "BROWNOUT", "BAD_STATE", "FAULT", "FAULTED",
               "DART_STUCK", "CURRENT_SENSOR")


def sw_closed(tel: dict, key: str) -> Optional[bool]:
    """Contact state from telemetry sw. PROTOCOL.md: closed contacts only, one-letter keys (S seated, H carriage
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


def seat_stuck(tel: dict) -> bool:
    """The lever says "dart in the carriage", but the line is out: a stuck lever, or a wrong count (base-3.0.8 refuses the retrieve
    then)."""
    return dart_seated(tel) is True and (tel.get("line_m") or 0) > 1.5


class Aborted(Exception):
    """The operator pressed STOP or chose Abort."""


DART_MAX_N = 40.0          # "4 kg (40 N)": the hand pull of the papers. The one limit while the dart's drills are in the ground
PROVEN_MAX_N = 50.0        # the most the launcher takes; only with the drills proven by a measurement that was written down


def proven(text: str) -> Optional[float]:
    """The kilos of a "drills proven" note "YYYY-MM-DD KG", or None when there is none or it cannot be read."""
    try:
        day, kg = str(text).split()
        datetime.date.fromisoformat(day)
        kg = float(kg)
    except ValueError:
        return None
    return kg if 4.0 <= kg <= 100.0 else None


def pull_ceiling_n(cfg) -> float:
    """The most any pull on an anchored dart may be. 40 N; with the drills proven, the measured pull, 50 N at most."""
    kg = proven(getattr(cfg, "drills_proven", ""))
    return DART_MAX_N if kg is None else min(PROVEN_MAX_N, max(DART_MAX_N, round(kg * 9.81, 1)))


@dataclass
class MissionConfig:
    rail_deg: float = RAIL_DEG      # the fixed rail angle
    range_m: float = 0.0            # how far out the dart lands, measured with a tape; 0 = from the base physics
    range_tol_m: float = 0.6        # AIM: target farther than this from the expected range: move the rover
    tow_limit_n: float = 40.0       # tension at the dart, at most pull_ceiling_n: 40 N = 4 kg
    drills_proven: str = ""         # "" (off), or "DATE KG": on that day the drills held KG on the luggage scale (pull_ceiling_n)
    tip_pull_n: float = 0.0         # tipping test by hand: the pull that just lifts the rover's rear wheels; 0 = not tested
    untested_tow_n: float = 15.0    # the most any pull may be while tip_pull_n is unknown (tip_cap_n)
    check_n: float = 15.0           # anchored check pull. Not 8: with the friction of the winch 0.3 A (about 5 N) above free_a the real
    # base program ends an 8 N pull at once and says "holds" on a dart that lies loose (basesim); at 15 N not even with 0.4 A
    check_hold_s: float = 2.0       # hold at the check tension this long
    check_keep_frac: float = 0.7    # tension must stay above this fraction of the limit (load cell only)
    retrieve_limit_n: float = 20.0  # retrieve: DART_STUCK over this
    reel_duty: float = 1.0
    approach_duty: float = 0.3      # retrieve: the last 1.5 m into the carriage
    vbat_min: float = 10.8          # 3S: 3.6 V per cell under light load
    cock_timeout_s: float = 130.0   # READY after about a minute; the firmware gives up after 120 s
    fire_now_timeout_s: float = 60.0   # FIRE NOW not pressed for this long: ask "area clear?" again
    phone_gone: str = "stop"        # the page that pressed the last button falls silent while a motor turns (PHONE_GONE)
    disk_min_gb: float = 0.5        # preflight refuses under this much free space for the videos and logs,
    disk_low_gb: float = 3.0        # and warns under this (both cameras together: up to about 0.25 GB a minute)
    fire_timeout_s: float = 130.0   # FIRED after about 10 s, up to 30 s (one spring: a minute); the firmware gives up after 120 s
    reset_timeout_s: float = 30.0   # RESET after FIRED
    check_timeout_s: float = 120.0  # the check pull first winds in whatever line is loose, about 2.1 cm/s
    tow_timeout_s: float = 150.0    # one tow round: the slack the rover made, about 4 cm/s
    # the gentle wind-in while the drills go in (every number here is a guess for the yard test)
    drag_in: bool = True            # the switch on the operator page; the dart also anchors without it
    drag_in_slack_m: float = 0.0    # loose line after a landing; 0 = from the base physics (about 0.8 m). Too much drags the dart along
    # the wind-in runs while the arms are on their way down. The base ends it after two pulses over this, or at once at twice
    # this. In the firmware's simulator 6 N gave peaks of 10 to 14 N on a stiff line, 2.5 N gives 5 to 7 N (stiff
    # line: 13). The first 8 cm run with RUN_UP_N (see _DragIn). 0 = the firmware's own (6 N): do not use it before the gear is measured
    drag_in_max_n: float = 2.5
    gentle_pull_n: float = 5.0      # the most any pull may be unless the dart says arms_on_stops: true
    land_timeout_s: float = 10.0
    still_s: float = 1.0            # line out unchanged this long = landed
    settle_s: float = 2.0           # wait after landing before analysing (dart video settles)
    anchor_timeout_s: float = 260.0  # dart: righting (up to 20 s for the leg, up to 6 moves) then the milling deploy (loam
                                     # about 90 s, up to 150 s): the dart's own anchor limit is 240 s (dart-fw)
    release_timeout_s: float = 190.0  # dart: rocking and milling the pods up; its own limit is 180 s, its fault says more than ours
    tow_max_rounds: int = 30
    auto_anchor_on_landing: bool = False   # True: press A so the dart anchors by itself (skips the verdict)
    require_dart_video: bool = False       # True: preflight refuses without a dart video signal
    max_reshoots: int = 3
    pre_s: float = 2.0              # dart video kept from before the shot
    host_timeout_s: float = 2.5     # base host watchdog: BaseClient(keepalive_s=...) sets and feeds it (App, CLI)
    allow_uncalibrated_tow: bool = False   # True only for bench tests with no load on the line
    imu_axes: str = "x,y,z"         # BNO085 chip axes to dart body axes (BENCH_TEST.md step 7 finds this)
    dart_lens: Any = None           # vision.lens.DartLens of the dart camera (settings: dart_cam_calib, dart_hfov_deg)
    video_latency_s: float = 0.06   # dart video capture delay (settings dart_video_latency_s; learn latency measures it)
    dart_rail_min_v: float = 7.0    # dart rail below this at rest: the dart refuses auto arming (dart 5.0; older: 6.6)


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
        self.base, self.dart, self.cams, self.bal0, self.log = base, dart, cams, ballistics or Ballistics.load(), log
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
        self.cancel = threading.Event()
        self.fire_lock = threading.RLock()
        self.away = ""                   # why the mission was paused: the phone is gone (pause)
        self.dart_crossed = False        # a dart command was on its way when STOP came (dart_go)
        self.go = _Motion(self)          # every motion command goes through self.go
        self.thread: Optional[threading.Thread] = None
        self.results: Dict[str, Any] = {}
        self.shot: Dict[str, Any] = {}
        self.reshoots = 0
        # what the dart itself forgets when it restarts (its phase is IDLE then): only this program can remember it. The App
        # hands both on to the next mission (Recover dart), see remember()
        self.dart_anchored = False
        self.knows_dart = False         # False: a fresh program that has not seen what happened to this dart

    def remember(self, before: Optional["Mission"]) -> None:
        """Take over what the mission before knew about the dart out there."""
        if before is not None:
            self.dart_anchored = before.dart_anchored
            self.shot["arms_out"] = bool(before.shot.get("arms_out"))
            self.knows_dart = before.knows_dart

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
        self.cancel_now(base_stop)      # before the log line: a slow or full disk must not hold up a STOP
        if not self.running():
            return
        with self.fire_lock:      # wait out an arm+fire already in progress (a few ms), so STOP comes after it
            pass
        with self._pcv:
            self._pcv.notify_all()
        self.log.warn(f"abort requested: {why}")

    def cancel_now(self, base_stop: bool = True) -> bool:
        """The first thing of every STOP: from now on no new command. True: one is on its way at this moment, so the stop that is
        sent now may overtake it and has to be sent once more after abort() has waited for it."""
        if not base_stop:
            self._skip_base_stop = True
        if not self.running():
            return False
        self.cancel.set()
        free = self.fire_lock.acquire(blocking=False)
        if free:
            self.fire_lock.release()
        return not free

    def pause(self, why: str) -> None:
        """Nobody is there who could press STOP: no new command, the step ends and asks (Retry, Abort). The caller stops the motors."""
        self.away = why
        with self._pcv:
            self._pcv.notify_all()

    def answer(self, prompt_id: str, choice: str, text: Optional[str] = None) -> bool:
        """text (optional, sent by the page): the prompt text the operator saw; it must match (review r2_H #9)."""
        with self._pcv:
            p = self.prompt
            if p is None or p.id != prompt_id or choice not in p.choices or p.answer is not None:
                return False                # the first answer counts: a second page can never turn Abort into FIRE NOW
            if text is not None and text != p.text:
                return False
            p.answer = choice
            self.away = ""              # somebody is there again
            self._pcv.notify_all()
        return True

    def status(self) -> dict:
        p = self.prompt
        return {"state": self.state, "step": self.step, "steps": STEPS, "history": self.history[-40:],
                "prompt": p.to_dict() if p and p.answer is None else None, "error": self.error,
                "shot": self.shot, "reshoots": self.reshoots, "run_dir": self.run_dir, "rover": self.rover.name}

    # ------------------------------------------------ helpers used by steps and the rover hook
    def ask(self, text: str, choices: List[str], danger: bool = False, timeout: Optional[float] = None,
            changed: Optional[Callable[[], bool]] = None) -> str:
        """Show a prompt and block until the operator answers. STOP raises Aborted. changed() turning true ends the
        question without an answer (returns ""): the caller asks again with new numbers."""
        with _PROMPT_LOCK:
            _PROMPT_SEQ[0] += 1
            pid = f"p{_PROMPT_SEQ[0]}-{int(time.time()) % 100000}"
        with self._pcv:
            p = Prompt(pid, text, list(choices), danger, self.step)
            self.prompt = p
        self.log.write("prompt", id=p.id, text=text, choices=choices, danger=danger, step=self.step)
        t_end = None if timeout is None else time.monotonic() + timeout
        with self._pcv:
            while p.answer is None:
                if self.cancel.is_set():
                    self.prompt = None
                    raise Aborted("operator STOP")
                if t_end is not None and time.monotonic() > t_end:
                    self.prompt = None
                    raise TimeoutError("no answer")
                if changed is not None and changed():
                    self.prompt = None
                    return ""
                self._pcv.wait(0.2)
            self.prompt = None
        self.log.write("answer", id=p.id, choice=p.answer, msg=f"{p.answer} ({text[:60]})")
        if p.answer == "Abort":
            raise Aborted("operator chose Abort")
        return p.answer

    def check_cancel(self) -> None:
        if self.cancel.is_set():
            raise Aborted("operator STOP")
        if self.away:
            raise StepFailed(self.away)

    def sleep(self, s: float) -> None:
        if self.cancel.wait(s):
            raise Aborted("operator STOP")
        self.check_cancel()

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
            self.prompt = None
            phase, look = None, ""
            if self.state in ("ABORTED", "FAILED"):
                if self.shot.get("fire_sent") and self.step == "FIRE":
                    time.sleep(0.6)         # the base needs a moment to see that the shot came although it was stopped
                try:
                    st = self.base.status(timeout=1.0)
                    phase, look = st.get("phase"), look_first(st, self.tel())[1]
                except Exception:
                    pass
                look = look or (UNSEEN_TEXT if self.locked() else "")
            drawn = phase in ("COCKING", "COCKED", "FIRING") or (
                phase is None and self.shot.get("cocked") and not self.shot.get("fire_sent"))
            if look and not self.shot.get("still_in"):
                msg = (f"{look} Go and look, from 2 m away first. Treat the launcher as loaded until you see it empty. Then "
                       "press Recover dart")
                self.error = (self.error + ". " if self.error else "") + msg
                self.log.warn(msg)
            elif self.state in ("ABORTED", "FAILED") and drawn and not self.shot.get("still_in"):
                msg = (f"Launcher spring is DRAWN (phase {phase or 'cocked'}): keep clear of the rail. It can only be "
                       "emptied by a shot into a clear area with the tether on (Recover dart offers it).")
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

    def dart_go(self, fn: Callable, *a, **k) -> Any:
        """A dart command that starts something (arm, auto, release). STOP does not wait for the slow WiFi, so it can reach the dart
        just before this command. Then the dart would anchor on after a STOP: dart_crossed makes the end of the mission stop it."""
        self.check_cancel()
        self.dart_crossed = True
        try:
            r = fn(*a, **k)
        except DartRefused:
            self.dart_crossed = False           # nothing has started
            raise
        self.check_cancel()
        self.dart_crossed = False               # a STOP from here on is sent after the command
        return r

    def dart_motion_possible(self) -> bool:
        s = self.dart.last or {}
        return self.dart_crossed or s.get("phase") in ("ANCHORING", "RELEASING") or bool((s.get("current_mA") or 0) > 200)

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
                is_fault = isinstance(e, BaseError) and e.err in BASE_FAULTS
                if self.away and not is_fault:          # the stop made the step end: say why, not how
                    e = StepFailed(self.away)
                msg = f"{name} {'stopped' if self.away and not is_fault else 'failed'}: {e}"
                self.error = msg
                self.log.error(msg)
                st = self.tel().get("state")
                if not is_fault and st != "FAULT":
                    self.base.safe_stop()      # a fault already stopped the wiper. Link down: the stop stays owed
                    #                            and goes out first when the link is back (comms/base.py)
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
                    msg = _dot(msg) + " The base is in FAULT: check it, then Retry clears the fault."
                look = look_first(e.reply if isinstance(e.reply, dict) else None)[1] if is_fault else ""
                locked = self.locked() and st != "FIRE"
                look = look or (UNSEEN_TEXT if locked else "")
                if look:
                    msg = f"{_dot(msg)} {look} Go and look, from 2 m away first."
                elif isinstance(e, BaseError) and base_err_text(e):
                    msg = f"{_dot(msg)} {base_err_text(e)}."
                if locked:
                    msg = _dot(msg) + " Nobody touches it, nobody in front. Retry only asks what you saw."
                elif name in DRAWN_STEPS:
                    msg = _dot(msg) + (" The launcher may be drawn: keep clear of the rail, nobody goes near unless the red safety "
                            "bar is in. Retry finishes the cock (or fires); a drawn spring can only be emptied by a shot.")
                if isinstance(e, BaseError) and e.err == "NOT_TAUT":
                    msg = _dot(msg) + (" The base never felt the line go tight: check the tether is tied to the dart and wound on "
                            "the drum, then Retry.")
                if isinstance(e, BaseError) and e.err == "BASE_RESET":
                    msg = _dot(msg) + " The base restarted (power or USB): check it before Retry."
                c = self.ask(msg, choices, danger=True)
                if c == "Skip":
                    self.log.warn(f"{name} skipped by the operator")
                    return None
                if c == "Retry":
                    self._clear_fault()
                    continue
                return c   # a custom choice from StepFailed.choices

    def locked(self) -> bool:
        """A shot was sent and nobody saw its end (comms/shot_lock.py): nothing may move before a person has looked."""
        return bool(getattr(getattr(self.base, "shot_lock", None), "why", ""))

    def _ask_look(self) -> None:
        """The base does not know whether the launcher is drawn (LOOK). A person has to look: cal rest says that the launcher is
        empty (wrong on a drawn spring, the next cock can fire it: hence the question)."""
        try:
            st = self.base.status(timeout=1.0)
        except (BaseError, BaseTimeout, BaseDisconnected):
            if not self.locked():
                return
            st = {}
        kind, text = look_first(st, self.tel())
        if not kind and self.locked():
            kind, text = "unseen", UNSEEN_TEXT          # also after a STOP: it may have been let go and hang on the line
        if not kind:
            return
        if kind == "wires":
            raise Aborted(f"{text} Nobody in front of the rail. Yellow plug out, then the red safety bar in. Then swap the two motor "
                          "wires. Then press Recover dart")
        gone = kind != "front"
        drawn = "Dart is still in it" if gone else "It is drawn"
        c = self.ask(f"{text} Go and look, from 2 m away first, and stay out of the line of the rail. "
                     + ("Is the dart gone, and does the carriage rest at the front with loose springs?" if gone else
                        "Does the carriage rest at the front with loose springs?"), [AT_FRONT, drawn, "Abort"], danger=True)
        if c == AT_FRONT and self.ask(AT_FRONT_Q, ["Yes, I saw it myself", "No, I am not sure", "Abort"], danger=True) != "Yes, I saw it myself":
            c = drawn                       # not sure: it is loaded
        if c == drawn:
            self.shot["still_in"] = True
            raise Aborted(EMERGENCY + ("" if kind == "unseen" else ". The switch at the front reports wrongly: repair it when the launcher is empty"))
        k = getattr(self.base, "shot_lock", None)
        if k is not None:
            k.saw_front()
        try:
            self.go.cal_rest()
        except (BaseError, BaseTimeout, BaseDisconnected) as e:
            if k is not None:
                k.shut("the sled was seen at the front, but the launcher did not take it")
            if not isinstance(e, BaseError) or e.err != "SWITCH_DISAGREE":
                raise
            raise Aborted("the carriage is at the front, but its small contact does not say so. Repair the contact, then press Recover dart")
        if gone:
            self.shot["flew"] = True
        self.log.warn("the operator saw the launcher empty: cal rest")

    def _clear_fault(self) -> None:
        self._ask_look()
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
        """The one sequence (module docstring). DONE only when the dart is home after a tow on a line that was tight."""
        self._do("PREFLIGHT", self.preflight)
        self.ground_fails = 0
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
            if r not in ("Release and reshoot", HAND_ANCHOR):
                r = self._do("CHECK", self.anchored_check)
            if r not in ("Release and reshoot", "Release the dart", HAND_ANCHOR):
                r = self._do("TOW", self.tow)
                if r not in ("Release and reshoot", "Release and bring home"):
                    break
            self.dart_anchored = True       # it may be partly dug in: always run the release
            self._do("RELEASE", self.release_dart)
            if r == "Release and reshoot":
                self.reshoot()
                continue
            self.bring_home()
            if r == HAND_ANCHOR:
                raise Aborted("The dart is home. It did not get into this ground: aim somewhere else, or tie the line to a hand "
                              "anchor (a peg or a stake) yourself." + self._hint())
            raise Aborted(("The dart is home. The anchor pulled out: the rover was not held." if r == "Release and bring home" else
                           "The dart is home. It never held, so nothing was towed.") + self._hint())
        self._do("RELEASE", self.release_dart)
        self.bring_home()
        if self.shot.get("anchor_moved") and self.shot.get("tow_end") == "Dart slid to the rover":
            self._ground_failed()
            raise Aborted("The dart is home. It was pulled out of the ground: the rover was not held." + self._hint())

    def _ground_failed(self) -> None:
        self.ground_fails = getattr(self, "ground_fails", 0) + 1

    def _hint(self) -> str:
        return " " + GROUND_HINT if getattr(self, "ground_fails", 0) >= 2 else ""

    def _recover_sequence(self) -> None:
        """After an abort with the dart out or anchored, or the launcher left drawn (review r2_H #4)."""
        self._set_step("PREFLIGHT")
        self.ask("Recover the dart: the base will release and retrieve it. Area clear and hands off the base?",
                 ["Base may move", "Abort"], danger=True)
        self._clear_fault()
        try:
            s = self.dart.status()
        except DartError:
            s = {}
        # out: the contact says so. In a drawn launcher it cannot be read: the dart is in it, its motors must not run there
        ph, out = s.get("phase"), self.dart_is_out()
        if folded(s):                           # let go meanwhile with the dart's own keys
            self.dart_anchored = self.shot["arms_out"] = False
        elif (ph in ("ANCHORING", "ANCHORED", "RELEASING")
                # IDLE proves nothing: the dart restarted (it remembers nothing), or a STOP ended its anchor half way. This
                # program remembers; if it restarted too, nobody knows, and a release of folded arms does no harm
                or (ph and out and (ph == "FAULT" or self.dart_anchored or self.shot.get("arms_out") or not self.knows_dart))):
            self.dart_anchored = True
            self._do("RELEASE", self.release_dart)
        elif ph is None and out and not self.knows_dart:
            self.shot["arms_out"] = True        # a silent dart, and nobody knows: its arms may still be in the ground
        try:
            phase = self.base.status(timeout=1.0).get("phase")
        except (BaseError, BaseTimeout, BaseDisconnected):
            phase = None
        if phase in ("COCKING", "COCKED", "FIRING"):
            self._do("FIRE", self.fire_clear)       # a drawn launcher is emptied only by a shot
        if not dart_seated(self.tel()) or seat_stuck(self.tel()):
            self.bring_home()

    def fire_clear(self) -> None:
        """Empty a drawn launcher: finish the cock and fire into a clear area, tether on."""
        self.ask(f"The launcher is DRAWN and can only be emptied by a shot. Point the rover at a clear area at least "
                 f"{self.clear_m()} m long. Look from 2 m away that the tether is tied to the dart. Red bar out, everyone "
                 "behind the launcher. Fire it now?", ["Fire into a clear area", "Abort"], danger=True)
        self.cock()
        try:
            st = self.base.status(timeout=1.0)
        except (BaseError, BaseTimeout, BaseDisconnected):
            st = {}
        if st.get("seated") is False:
            self.ask(SEATED_Q, ["Dart is in and tied on", "Abort"], danger=True)
            self.go.cal_seated()
        self.shot.setdefault("range_m", self.expected_range())
        self.fire()
        self.wait_launcher_rest()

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

    def rope_clear(self, what: str) -> None:
        """Ask ROPE_Q until somebody presses Pull. Wait keeps everything still and asks again, no answer is no yes, STOP ends it."""
        waited = ""
        while self.ask(f"{waited}{ROPE_Q}\n{what}", ["Pull", "Wait"], danger=True) != "Pull":
            waited = "Waiting, nothing moves. "

    def bring_home(self) -> None:
        """Reel the dart home and into the carriage (retrieve)."""
        self._do("RETRIEVE", self.retrieve)

    # ------------------------------------------------ steps
    def preflight(self) -> None:
        problems, warnings = [], []
        try:
            r = self.base.ping(timeout=1.5)
            self.log.info(f"base {r.get('fw', 'firmware ?')}")
            if base_fw_text(r.get("fw")):
                (problems if fw_age(r.get("fw")) == "old" else warnings).append(base_fw_text(r.get("fw")).rstrip("."))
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
                problems.append(f"launcher {ph} but it does not know whether the dart is in it (a restart while drawn, or a shot "
                                "stopped in the last moment): press Recover dart, it asks what you see and fires into a clear area")
            else:
                warnings.append(f"launcher already {ph}: the mission takes it from here")
        elif dart_seated(t) is False:
            problems.append("dart not seated in the carriage (seated contact open): Recover dart first")
        vb = t.get("vbat")
        if vb is not None and vb < self.cfg.vbat_min:
            problems.append(f"battery low {vb:.1f} V")
        gb = self.disk_free_gb()
        if gb is not None and gb < self.cfg.disk_min_gb:
            problems.append(f"the disk is full ({gb:.1f} GB free): copy old folders out of jetson/runs and delete them")
        elif gb is not None and gb < self.cfg.disk_low_gb:
            warnings.append(f"the disk is nearly full ({gb:.1f} GB free): the videos may be cut short")
        try:
            ds = self.dart.status()
            if fw_age(ds.get("fw"), DART_FW) == "old":
                warnings.append(f"the dart has an old program ({ds.get('fw')}): it does not say whether its arms are down, so the "
                                f"line pulls with {self.cfg.gentle_pull_n:g} N at most. Load {DART_FW[-1]}, see firmware/dart/README.md")
            elif "ground" not in ds:
                warnings.append(f"the dart's program ({ds.get('fw')}) cannot check whether it is in the ground, so the line pulls with "
                                f"{self.cfg.gentle_pull_n:g} N at most. Load {DART_FW[-1]}, see firmware/dart/README.md")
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
                    warnings.append(f"the pull measurement is not calibrated (k_n_per_a {k}): the tow limit is a rough "
                                    "estimate (calibrate, see firmware/base/CALIBRATION.md)")
            except (BaseError, BaseTimeout, BaseDisconnected, ValueError, TypeError):
                pass
        tgt = self.get_target()
        if not tgt or not tgt.get("range_m"):
            problems.append("no target: tap the target on the rover view or enter a range")
        if problems:
            raise StepFailed("; ".join(problems))
        if warnings:
            self.ask("Preflight warnings: " + "; ".join(warnings) + ". Continue?", ["Continue", "Abort"])
        self.ask("Preflight OK. From now on the base moves by itself between prompts (cock, wind in, reel). "
                 + PHONE_GONE[self.cfg.phone_gone][1] + " Area clear and hands off the base?", ["Base may move", "Abort"], danger=True)
        self.log.info("preflight ok")

    def disk_free_gb(self) -> Optional[float]:
        try:
            return shutil.disk_usage(self.run_dir or os.path.dirname(os.path.abspath(self.log.path))).free / 1e9
        except (OSError, TypeError, AttributeError):
            return None

    @property
    def bal(self) -> Ballistics:
        """The shot table for the springs the base is set to."""
        return self.bal0.with_springs(getattr(self.base, "springs", None))

    def expected_range(self) -> float:
        return float(self.cfg.range_m or self.bal.at_pitch(self.cfg.rail_deg)["range_m"])

    def table(self) -> Ballistics:
        """The launcher table, scaled to the measured landing distance when there is one."""
        return self.bal.with_range(self.cfg.range_m, self.cfg.rail_deg) if self.cfg.range_m else self.bal

    def line_out(self, dist_m: float) -> float:
        """Line off the drum after a landing this far out: the distance, a little sag, the rail, and the loose line that
        the drum still gives off after the landing."""
        return dist_m * 1.05 + 0.3 + (self.table().at_pitch(self.cfg.rail_deg).get("overrun_m") or 0.0)

    def clear_m(self) -> int:
        """The clear length to ask for in front of the launcher: the expected landing and half as much again."""
        return int(round(self.expected_range() * 1.5))

    def aim(self) -> None:
        """The rail is fixed at rail_deg, so the base does not move here. The operator turns the rover to the
        target bearing and places it so the target is at the expected landing distance."""
        c = ""
        self.knows_dart, self.dart_anchored = True, False      # (preflight saw it seated in the launcher: arms folded)
        while not c:                    # a new target (the rover was turned, the target tapped again): new numbers
            tgt = self.get_target() or {}
            rng = float(tgt.get("range_m") or 0)
            exp = self.expected_range()
            line = round(self.line_out(exp), 2)
            self.shot = {"range_m": rng, "bearing_deg": tgt.get("bearing_deg"), "pitch_deg": self.cfg.rail_deg,
                         "expected_range_m": exp,
                         "solution": {"pitch_deg": self.cfg.rail_deg, "range_m": exp, "line_out_m": line,
                                      "range_max_m": exp, "reachable": True, "note": "fixed rail"}}
            move = placement(tgt, exp, self.cfg.range_tol_m)
            text = (f"{move} Then tap the target again on the rover picture: this text changes to the new numbers."
                    if move else "The rover stands right for this target.")
            c = self.ask(f"{text} The dart always lands about {exp:.1f} m out. Rover in place?",
                         ["Rover in place", "Abort"], changed=lambda old=tgt: (self.get_target() or {}) is not old
                         and (self.get_target() or {}) != old)
        self.log.info(f"aim: fixed rail {self.cfg.rail_deg} deg, expected {exp:.2f} m, target {rng:.2f} m")

    def cock(self) -> None:
        """cock draws the carriage in about 24 small steps and winds the loose line in after each one; COCKED and READY
        come together at the end. Fire only from READY."""
        try:
            if self.base.status(timeout=1.0).get("ready"):
                self.shot["cocked"] = True
                return
        except (BaseError, BaseTimeout, BaseDisconnected):
            pass
        self.ask("Cock the launcher now? It takes about a minute of small moves; STOP works at any time. From the "
                 "first move on, treat it as loaded: the spring stays drawn until the shot. Keep hands and the line "
                 "clear of the rail.", ["Cock", "Abort"], danger=True)
        self.base_idle()
        m = self.base.event_mark()
        self.go.cock()                       # already READY: COCKED and READY at once
        self.shot["cocked"] = True
        e = self.wait_evt("READY", self.cfg.cock_timeout_s, m)
        c = next((x for x in self.base.events(m) if x.get("evt") == "COCKED"), {})
        if c.get("seated") is False:
            self.log.warn("COCKED with seated false: the dart was not seen in the carriage at the cock (arm refuses "
                          "NOT_SEATED until the operator confirms it with cal seated)")
        if e.get("taut") is False:
            self.log.warn("cocked, but the take-ups never felt the line: check the tether is tied to the dart and runs "
                          "over the pulleys before the shot")
        self.log.info(f"cocked and taken up ({e.get('steps', '?')} steps)")

    def wait_launcher_rest(self) -> None:
        """After the shot: wait for the launcher RESET (the reel refuses BUSY until then)."""
        m0 = self.shot.pop("fire_mark", None)      # only the first attempt may look back to the shot
        t = self.tel()
        if t.get("phase") == "REST" and t.get("state") in ("IDLE", "READY", "HOLD"):
            return
        if m0 is not None:
            try:
                if self.wait_evt("RESET", self.cfg.reset_timeout_s, m0).get("ok") is not True:
                    raise StepFailed("the launcher did not come back to rest after the shot. Treat it as loaded, look from 2 m away first")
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
                s = self.dart_go(self.dart.arm, True, auto=self.cfg.auto_anchor_on_landing)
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
                    s = self.dart_go(self.dart.arm, True, auto=self.cfg.auto_anchor_on_landing)
                except DartRefused as e2:
                    # never reach the generic "Continue without" below with the legs out (review 6 #4)
                    raise StepFailed(f"dart still anchored or refused after the release ({e2.reason}): use the "
                                     "manual dart keys, then Retry")
            self.shot["dart_phase_at_arm"] = s["phase"]
            self.shot["dart_t_ms_at_arm"] = s.get("t_ms")
            self.shot["dart_restarts"] = getattr(self.dart, "restarts", 0)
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
            c = self.ask("The dart does not answer on its WiFi. Fired like this it cannot anchor and cannot be released: "
                         "only the line can bring it back. Is it switched on, and is the rover on the dart's WiFi (KEDGE)?",
                         ["Retry", "Fire without its radio", "Abort"], danger=True)
            if c == "Retry":
                raise StepFailed(f"dart not answering: {e}")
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
        return bool(self.shot.get("flew")) or (t.get("line_m") or 0) > 0.3 or dart_seated(t) is False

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
            # a restart while drawn, a fire stopped at full draw (base-3.0.8) or a stuck lever loses the seated reading: arm would
            # refuse NOT_SEATED. Only the operator can see the dart in the drawn carriage.
            self.ask(SEATED_Q, ["Dart is in and tied on", "Abort"], danger=True)
            self.go.cal_seated()
        while True:
            self.ask(f"FIRE? The dart lands about {self.expected_range():.1f} m out. Go near only with the yellow plug out and the red safety bar in. "
                     "Look from 2 m away and check:\n1. RED BAR OUT\n2. area clear\n3. tether on, line free\n"
                     "4. everyone behind the launcher", ["Fire", "Abort"], danger=True)
            try:
                self.ask("Second confirmation: FIRE NOW? The launcher draws the last few millimetres first: the shot comes "
                         "after about 10 seconds, sometimes up to half a minute. STOP works until then.",
                         ["FIRE NOW", "Abort"], danger=True, timeout=self.cfg.fire_now_timeout_s)
                break
            except TimeoutError:        # somebody may have walked into the area since "area clear"
                self.log.warn(f"FIRE NOW not pressed for {self.cfg.fire_now_timeout_s:.0f} s: asking for the clear area again")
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
        if self.cfg.auto_anchor_on_landing:     # it anchors by itself: true until a release, also when it goes silent or restarts
            self.dart_anchored = self.shot["arms_out"] = True
        t_fire = self.shot.get("t_fire", time.time())
        mono0 = time.monotonic() - max(0.0, min(5.0, time.time() - t_fire))     # the shot on the clock nobody can set
        t_end = time.monotonic() + self.cfg.land_timeout_s
        last_line, line_t = None, time.monotonic()
        sources = set()
        # a dart still showing LANDED from an earlier shot only counts after it has been seen in FLIGHT again
        stale = self.shot.get("dart_phase_at_arm") != "ARMED"     # any arm not confirmed needs a seen FLIGHT
        seen_flight = False
        while time.monotonic() < t_end:
            self.check_cancel()
            t = self.tel()
            if t.get("fault") and t.get("phase") in ("COCKING", "COCKED", "FIRING"):    # FIRED proves nothing (base-3.0.8)
                raise Aborted("the launcher stopped with a fault right after the shot and counts as loaded. Nobody goes near")
            line = t.get("line_m")
            if line is not None:
                if last_line is None or abs(line - last_line) > 0.02:
                    last_line, line_t = line, time.monotonic()
                elif line > 1.0 and time.monotonic() - line_t >= self.cfg.still_s:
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
            if "dart" in sources or len(sources) >= 2 or ("line" in sources and time.monotonic() - mono0 > 3.0):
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
                try:
                    fl = remap_flightlog(fl, self.cfg.imu_axes)
                except (ValueError, TypeError, KeyError, IndexError) as e:      # wrong imu_axes, a broken log
                    self.log.warn(f"flight log not used ({e})")
                    fl = None
            if self.run_dir and fl is not None:
                import json
                try:
                    with open(os.path.join(self.run_dir, f"flightlog_shot{self.reshoots}.json"), "w") as f:
                        json.dump(dict(fl, clock_offset_s=self.dart.clock_offset()), f)
                except OSError as e:
                    self.log.warn(f"flight log not saved ({e})")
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
        extra = dict(aim_pitch_deg=self.cfg.rail_deg, ballistics=self.table(), video_latency_s=self.cfg.video_latency_s)
        if self.cfg.dart_lens is not None:
            extra["dart_lens"] = self.cfg.dart_lens
        try:      # the rail angle and the launcher's own speed are strong starting guesses for the range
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
        if not frames:                  # no receiver, no signal: do not send the operator to a camera that shows nothing
            head = ("Landing zone: not known, the dart camera sent no pictures. Look at the place from where you stand. Firm "
                    "soil without big stones or loose sand? Then anchor: a gentle test pull comes before the tow. Not sure? "
                    "Retrieve and reshoot.")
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
        R2-C2: a video-only range can be far too long (9 m against 5 m), and with a long estimate the retrieve would
        arrive at the carriage at full speed. So the flight range is used only when the IMU flight log backs it, and
        never far beyond the expected range; otherwise the expected line out."""
        fl = res.get("flight") or {}
        sol = (self.shot.get("solution") or {})
        est, src = None, ""
        rng = fl.get("range_m")
        imu = "imu" in str(fl.get("source") or "").lower()
        if imu and isinstance(rng, (int, float)) and 0.5 < rng < 30:
            est, src = self.line_out(rng), "IMU flight log"
        elif sol.get("line_out_m"):
            est, src = sol["line_out_m"], "the fixed-rail range"
        if est is None:
            return
        rmax = sol.get("range_max_m")
        if isinstance(rmax, (int, float)) and rmax > 0:
            est = min(est, self.line_out(rmax * 1.1))
        est = round(min(est, 100.0), 2)
        self.shot["line_est_m"] = est
        try:
            self.base.set("line_m", est)
            self.log.info(f"told the base line_m = {est} m ({src})")
        except (BaseError, BaseTimeout, BaseDisconnected) as e:
            self.log.warn(f"could not set line_m on the base: {e}")

    def anchor(self) -> Optional[str]:
        # the winch winds the line in while the drills go in (_DragIn). It is set to a few N, but a line that comes tight gives peaks of
        # 5 to 14 N, so the question comes before the drills. Switched on later, without the question: it does not run in this try
        self.shot["rope_asked"] = bool(self.cfg.drag_in)
        if self.cfg.drag_in:
            self.rope_clear(DRILLS_PULL)
        s = self.dart.status()
        # a restart takes the dart's WiFi with it, so wait_landing may have missed it: the count tells it too
        n = getattr(self.dart, "restarts", 0)
        rebooted = self.shot.pop("dart_rebooted", False) or n != self.shot.get("dart_restarts", n)
        self.shot["dart_restarts"] = n
        if rebooted:
            self.dart.safe_stop()              # clears a reboot FAULT before /auto
            s = self.dart.status()
        if s["phase"] == "FLIGHT":
            # /auto is refused in FLIGHT: the dart's own landing decision ends it (15 s timeout at worst)
            self.log.info("dart still in FLIGHT: waiting for its landing decision")
            s = self.dart.wait_phase(("LANDED", "ANCHORING", "ANCHORED", "IDLE", "ARMED"), 17.0, cancel=self.cancel)
        if s["phase"] == "ANCHORED":            # a Retry that finds the dart anchored after all
            self.dart_anchored = self.shot["arms_out"] = True
            return self._judge(s)
        if (s["phase"] in ("IDLE", "LANDED", "FAULT") and "arms_on_stops" in s and s["arms_on_stops"] is None
                and (self.shot.get("arms_out") or (rebooted and s.get("reset") != "poweron"))):
            # it restarted and does not know where its arms are (after a power-on it takes them as folded: right only if they never
            # moved). An /auto from here would end without arms_on_stops true, so with 5 N at most: fold them first, 5 to 12 s
            self.log.info("the dart restarted and does not know where its arms are: folding them before the anchor")
            self.dart_anchored = True
            self.release_dart()
            s = self.dart.status()
        if s["phase"] == "ARMED":
            # the dart never saw the launch: /auto is refused while armed ("disarm first")
            self.log.warn("dart still ARMED (launch not seen): disarming before /auto")
            self.dart.arm(False)
        if s["phase"] not in ("ANCHORING",):
            # dart: /auto rights a dart on its side or back by itself (seq "righting: ...", phase ANCHORING);
            # it no longer refuses "not upright". A dart it cannot right ends in fault NOT_UPRIGHT (below).
            before = self.shot.get("arms_out")
            self.shot["arms_out"] = True        # until a release says that they are folded
            try:
                self.dart_go(self.dart.auto)
            except DartRefused as e:
                if "already anchored" not in e.reason:
                    self.shot["arms_out"] = before          # nothing has moved
                if e.reason.startswith("motors hot"):
                    raise StepFailed(f"dart refused auto: {e.reason}. Its motors are hot: wait that long (a minute if it names no "
                                     "time), then Retry", choices=["Retry", "Release and reshoot"])
                elif e.reason.startswith("battery low"):
                    raise StepFailed(f"dart refused auto: {e.reason} (it keeps enough charge to let go)",
                                     choices=["Release and reshoot"])
                elif "already anchored" not in e.reason:
                    raise StepFailed(f"dart refused auto: {e.reason}", choices=["Retry", "Release and reshoot"])
        try:
            s = self._wait_anchored()
        except DartError as e:
            if "cancelled" in str(e):
                raise Aborted("operator STOP")
            if "NOT_UPRIGHT" in str(e):
                # dart: 6 righting moves (leg flip from its back, pods roll from a flank) did not get it belly
                # down; leg and pods are folded. Another /auto would try the same moves again. The camera decides:
                # reel it in and reshoot, or (IMU axes wrong, or it lies well enough) anchor it as it lies.
                c = self.ask(f"The dart could not right itself (NOT_UPRIGHT: {e}). Look at the dart camera. Reel it in "
                             "and shoot again, or force the anchor if the picture shows it lying belly down?",
                             ["Release and reshoot", "Force anchor", "Abort"], danger=True)
                if c == "Release and reshoot":
                    return c
                if self.shot["rope_asked"]:
                    self.rope_clear(DRILLS_PULL)        # somebody may have gone there to look
                self.dart_go(self.dart.auto, force=True)
                try:
                    s = self._wait_anchored()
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
        self.shot["arms_out"] = True
        return self._judge(s)

    def _judge(self, s: dict) -> Optional[str]:
        """What the anchor is worth. None: go on (full pull, or capped by shot["pull_cap_n"]). Else the operator's choice."""
        ground, why = ground_of(s)
        self.shot["ground"], self.shot["ground_why"] = ground, why
        self.shot["anchor_warnings"] = [w for w in (s.get("warnings") or []) if w]
        if ground == "not_in":
            self.log.warn(f"the dart is NOT in the ground: {why}")
            self._ground_failed()
            c = self.ask(f"The dart is NOT in the ground ({why}): shoot somewhere else, or use a hand anchor.{self._hint()}",
                         ["Release and reshoot", HAND_ANCHOR, "Abort"], danger=True)
            return c
        if ground == "in" and arms_down(s):
            self.log.info("dart anchored: arms down, not pulled yet (the check pull has the last word)")
            return None
        n = self.cfg.gentle_pull_n
        self.shot["pull_cap_n"] = n             # before the question, so that nothing can pull harder meanwhile
        gently = f"Pull gently ({n:g} N at most)"
        arms = ""
        if not arms_down(s):
            half = [w for w in self.shot["anchor_warnings"] if w in HALFWAY_WARNINGS]
            arms = ("its arms may have stopped half way" if half or s.get("arms_on_stops") is False else
                    "it cannot say whether its arms are all the way down") + ", so a strong pull could break their gear"
        if ground == "in":
            text = f"The dart is in the ground, but {arms}"
        else:
            text = f"The dart is NOT SURE it is in the ground ({why}{'; ' + arms if arms else ''})"
        c = self.ask(f"{text}: shoot again (best), or pull gently, {n:g} N at most?{self._hint()}",
                     ["Release and reshoot", gently, "Abort"], danger=True)
        if c == "Release and reshoot":
            if ground != "in":
                self._ground_failed()
            return c
        self.log.warn(f"not sure: every pull is capped at {n:g} N until the next shot")
        return None

    def _wait_anchored(self) -> dict:
        """Wait for ANCHORED, with the gentle wind-in running while the dart reports its drill step."""
        d = _DragIn(self)
        try:
            return self.dart.wait_phase("ANCHORED", self.cfg.anchor_timeout_s, cancel=self.cancel, log=self.log.info,
                                        on_poll=d.step, restart_fails=True)
        finally:
            d.end("the wait for the anchor ended")

    def anchored_check(self) -> Optional[str]:
        """Pull to check_n. It counts only when the pull was really felt and the line stands still. After a failed check, Retry
        starts from zero: the dart lets go, anchors again and is judged again."""
        if self.shot.pop("check_failed", False):
            self.release_dart()
            r = self.anchor()
            if r:
                return r
        if not self.shot.get("pull_cap_n"):
            s = self._arms_status()             # it may have restarted since it anchored
            if not arms_down(s) or ground_of(s)[0] != "in":
                r = self._judge(s)
                if r:
                    return r
        if self.shot.get("pull_cap_n") and self.tension_uncalibrated() and not self.cfg.allow_uncalibrated_tow:
            raise StepFailed(f"the dart is not surely in, and the pull measurement is not calibrated: the base cannot keep "
                             f"to {self.shot['pull_cap_n']:g} N. Release the dart, calibrate, then start again",
                             choices=["Release the dart"])
        self.wait_launcher_rest()
        self.base_idle()
        self.rope_clear(f"It tests the anchor with {self.tow_max_n(self.cfg.check_n):g} N at most. The rope gets tight.")
        line0 = self.tel().get("line_m") or 0.0
        n = self.tow_max_n(self.cfg.check_n)
        if n <= RELIABLE_PULL_N:
            e = self.take_up(n)
        else:
            m = self.base.event_mark()
            self.go.tow(max_n=n, duty=self.cfg.reel_duty * 0.6)
            try:
                e = self.wait_evt(("LIMIT", "SEATED"), self.cfg.check_timeout_s, m)
            except BaseTimeout:
                self.base.safe_stop()
                self._check_failed("check pull never reached the test tension: the dart may be dragging")
        t1 = self.fresh_after(time.time())        # the telemetry right after LIMIT is often stale (the seated contact)
        if e.get("evt") == "SEATED" or sw_closed(t1, "S"):
            self.stop_settle()
            self._check_failed("the dart came all the way home during the check (it did not hold)", retry=False)
        line1 = t1.get("line_m") or 0.0
        n1 = e.get("tension_n", t1.get("tension_n"))
        self.sleep(self.cfg.check_hold_s)
        age = time.time() - self.base.tel_t
        if age > 1.0:                       # the same old line read twice would say "the line stands still"
            raise StepFailed(f"no telemetry from the launcher for {age:.1f} s during the hold, so nobody knows whether the dart held. Check the "
                             "USB cable, then Retry")
        t = self.tel()
        n2, line2 = t.get("tension_n"), t.get("line_m")
        # a hold counts only if the pull was really there and the line is not running
        running = line2 is not None and t1.get("line_m") is not None and abs(line1 - line2) > 0.03
        want = min(n, float(e.get("max_n") or n))     # the base lowers max_n itself when the dart comes close
        low = want > RELIABLE_PULL_N and (n1 is None or float(n1) < 0.9 * want)
        decayed = (n1 is not None and n2 is not None and n2 < self.cfg.check_keep_frac * float(n1))
        held = not (running or low or decayed)
        self.shot["check"] = {"line_in_m": round(line0 - line1, 3), "tension_n": n2, "tension_at_limit_n": n1,
                              "max_n": n, "held": held, "tension_source": "current estimate"}
        if not held:
            self._check_failed("the line was still running: nothing held it" if running else
                               f"the pull was only {n1} N of {n:g} N: the line was not tight" if low else
                               f"tension fell from {n1} to {n2} N during the hold: the anchor is slipping")
        self.log.info(f"the first pull held: the line is tight at {n2 if n2 is not None else n1} N")
        return None

    def _check_failed(self, why: str, retry: bool = True) -> None:
        self._ground_failed()
        self.shot["check_failed"] = True
        raise StepFailed(why + ("." + self._hint() if self._hint() else ""),
                         choices=["Release and reshoot"] + (["Retry"] if retry else []))

    def take_up(self, max_n: float, moving: bool = False, rover_moved: bool = False) -> dict:
        """A pull of RELIABLE_PULL_N or less: the base's gentle wind-in, again and again, until it says that it felt max_n. Returns a
        LIMIT-like event. A line that never gets tight is a dart that does not hold."""
        loose = self.cfg.drag_in_slack_m or self.table().at_pitch(self.cfg.rail_deg).get("overrun_m") or 1.0
        slack = 0.0 if self.shot.get("drag_in_end") == "tension" else max(0.0, loose - float(self.shot.get("drag_in_m") or 0.0))
        most = loose + 0.6                  # more line than this coming in without the pull: the dart is coming with it
        if rover_moved:                     # nobody knows how much line lies loose now: short pulses until it is felt
            slack, most = 0.0, 2.5
        if self.tel().get("state") in ("HOLD", "TOW", "REEL"):
            self.stop_settle()
        total, why = 0.0, "?"
        for _ in range(16):
            self.check_cancel()
            m = self.base.event_mark()
            self.go.creep(min(2.0, slack), max_n)
            e, t_end = None, time.monotonic() + 60.0
            while e is None and time.monotonic() < t_end:
                self.sleep(0.05)
                e = next((x for x in self.base.events(m) if x.get("evt") == "CREEP" or
                          (x.get("evt") == "ABORTED" and x.get("what") == "CREEP")), None)
                if e is None:
                    if moving and self._anchor_moving():
                        self._moved()
                    try:
                        self.go.creep()
                    except BaseError as be:
                        if be.err != "NOT_RUNNING":     # it has just ended: its event comes
                            raise
            if e is None:
                self.base.safe_stop()
                why = "no end of the wind-in"
                break
            total += float(e.get("wound_m") or 0.0)
            why = e.get("why")
            if why == "tension":
                return {"evt": "LIMIT", "tension_n": e.get("tension_n"), "max_n": max_n, "wound_m": round(total, 3)}
            line = self.tel().get("line_m")
            if why != "length" or total > most or sw_closed(self.tel(), "S") or (line is not None and line < SHORT_LINE_M):
                break
            slack = 0.0
        self._check_failed(f"the line never got tight at {max_n:g} N ({total:.2f} m came in, ended: {why}): the dart is not holding")

    def tension_uncalibrated(self) -> bool:
        """The base's own flag (get tension_cal). Cannot tell = not calibrated (review 6 #3)."""
        try:
            return self.base.get("tension_cal").get("val") is not True
        except (BaseError, BaseTimeout, BaseDisconnected):
            return True

    def _arms_status(self) -> dict:
        """The freshest status for the question "are the arms on their stops". A silent dart: they do not move by themselves,
        so its last word counts."""
        try:
            return self.dart.status()
        except DartError:
            return dict(self.dart.last or {})

    def tow_max_n(self, want: float) -> float:
        """max_n for a pull: the wanted tension, at most pull_ceiling_n (40 N = 4 kg), at most what the rover stands without tipping (tip_cap_n),
        at most gentle_pull_n unless the dart says that its arms are down, and at most what the base allows for the line out (get
        tow_cap_n: with the dart close, the line's turn over the lip roller would push the carriage off its stop). The
        firmware applies the same cap by itself; asking first keeps the mission's numbers and log honest."""
        st = self._arms_status()
        if not self.shot.get("pull_cap_n") and not (arms_down(st) and ground_of(st)[0] == "in"):
            self.shot["pull_cap_n"] = self.cfg.gentle_pull_n
            self.log.warn(f"the dart does not say (any more) that it is in with its arms down (did it restart?): {self.cfg.gentle_pull_n:g} N at "
                          "most until the next shot")
        want = min(float(want), float(self.shot.get("pull_cap_n") or PROVEN_MAX_N), tip_cap_n(self.cfg))
        n = min(want, pull_ceiling_n(self.cfg))
        try:
            n = min(n, float(self.base.get("tow_cap_n").get("val")))
        except (BaseError, BaseTimeout, BaseDisconnected, TypeError, ValueError):
            pass
        n = round(n, 1)
        if n < float(want):
            self.log.info(f"tow capped at {n} N for {self.tel().get('line_m')} m of line out (dart close)")
            self.shot["tow_capped_n"] = n
        return n

    def tow(self, start: bool = True) -> None:
        # tension_n is an estimate from the motor current (also while it is shown in HOLD): no trust without a calibration
        try:
            k, cal = (self.base.get(key).get("val") for key in ("k_n_per_a", "tension_cal"))
        except BaseError as e:          # it answers, but does not say it: cannot tell = not calibrated
            k, cal = e, None
        except (BaseTimeout, BaseDisconnected) as e:
            raise StepFailed(f"TOW: the launcher does not answer ({e}). Check its power and the USB cable, then Retry; or release the dart.",
                             choices=["Retry", "Release the dart"])
        if cal is not True and not self.cfg.allow_uncalibrated_tow:
            raise StepFailed(f"TOW refused: the pull measurement is not calibrated (k_n_per_a {k}), so the tension limit "
                             "cannot be trusted. Calibrate it (firmware/base/CALIBRATION.md), then Retry; or release "
                             "the dart.",
                             choices=["Retry", "Release the dart"])
        if start:
            hook = getattr(self.rover, "tow_start", None)        # a drive of its own may have only tow_assist
            r = hook(self, self.tow_max_n(self.cfg.tow_limit_n)) if hook else "go"
            if r == "done":
                self.log.info("no tow: the operator lets the dart go")
                return
            if r == "abort":
                raise Aborted("operator chose Abort")
        rounds = 0
        while rounds < self.cfg.tow_max_rounds + getattr(self, "_extra_tow_rounds", 0):
            rounds += 1
            self.check_cancel()
            self.wait_launcher_rest()
            n_tow = self.tow_max_n(self.cfg.tow_limit_n)
            m = self.base.event_mark()
            fresh = self.fresh_after(getattr(self, "_last_limit_t", 0.0))   # F18: the state right after LIMIT is stale
            if fresh.get("state") in ("HOLD", "TOW", "REEL"):
                # F22 (by design): HOLD keeps its held estimate at the limit, so a tow re-sent from HOLD answers LIMIT
                # "already at the limit" and never takes up the rover's slack. Stop first (wait for ABORTED), then a
                # new pull: the firmware starts slowly and ends at once if the line really is still at the limit.
                self.stop_settle()
                m = self.base.event_mark()
            self.shot["towed"] = True        # the tow shortens the line by an amount the landing estimate does not know
            if n_tow <= RELIABLE_PULL_N:
                e = self.take_up(n_tow, moving=True, rover_moved=rounds > 1)
            else:
                try:
                    self.go.tow(max_n=n_tow, duty=self.cfg.reel_duty)
                except BaseError as be:
                    if be.err != "BUSY":
                        raise
                    self.log.info("base busy winding by itself: waiting for its LIMIT")
                e = self._wait_limit_watching_anchor(m, self.cfg.tow_timeout_s)
            if e.get("evt") == "SEATED" or sw_closed(self.fresh_after(time.time()), "S"):
                self.stop_settle()
                raise StepFailed("the dart came home during the tow: the anchor pulled out",
                                 choices=["Release and bring home"])
            self._last_limit_t = time.time()
            tn = e.get("tension_n", self.tel().get("tension_n"))
            line = self.tel().get("line_m")
            self.log.info(f"tow round {rounds}: line tight at {tn} N, line {line} m")
            if line is not None and line < SHORT_LINE_M:
                # it "holds" at the low limit of a short line: nothing here can tell a rover that came to the dart from a dart that slid
                c = self.ask(f"Only {line:.1f} m of line is left, so the pull cannot get stronger. Look: did the rover drive to the dart, or was "
                             "the dart pulled out of the ground and slid to the rover? The dart lets go next.",
                             ["Rover came to the dart", "Dart slid to the rover", "Abort"], danger=True)
                self.shot["tow_end"] = c
                self.shot["anchor_moved"] = c == "Dart slid to the rover"
                self.log.info(f"tow over, {line} m of line left: {c}")
                return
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
            return self.tow(start=False)

    def _anchor_moving(self) -> bool:
        """Dart API v4.1 `moving`: while ANCHORED the dart tilted over 2 deg from where it anchored, or felt more
        than 0.15 g, for 200 ms: the anchor is moving under the tow. Read from the poller's status. One short try: the
        gentle wind-in (take_up) ends when the base hears nothing for 1.5 s, and a lost WiFi is no reason for that."""
        try:
            s = self.dart.status_cached(0.3, timeout=0.5, retries=0) if hasattr(self.dart, "status_cached") else self.dart.status()
        except DartError:
            return False
        # `moving` lasts only as long as the jerk and can fall between two answers. A dart that was surely in when the pull began
        # (else pull_cap_n is set) and is not any more has moved too
        lost = not self.shot.get("pull_cap_n") and ground_of(s)[0] != "in"
        return s.get("phase") == "ANCHORED" and (bool(s.get("moving")) or lost)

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
                self._moved()

    def _moved(self) -> None:
        self.stop_settle()
        self.shot["anchor_moved"] = True
        self._ground_failed()
        raise StepFailed("the dart says its anchor is MOVING under the tow (it tilted or slid): reel stopped. Release it "
                         "and shoot again." + self._hint(), choices=["Release and reshoot"])

    def release_dart(self) -> None:
        try:
            s = self.dart.status()
        except DartError as e:
            raise StepFailed(f"dart unreachable for release: {e}")
        if s["phase"] in ("IDLE", "LANDED", "ARMED") and not self.dart_anchored:
            return
        if self.tel().get("state") in ("HOLD", "TOW", "REEL", "RETRIEVE", "CREEP", "JOG"):
            self.stop_settle()   # 10.1 step 14: stop FIRST (ABORTED); the worm holds the line while the dart lets go
        try:
            self.dart_go(self.dart.release)
        except DartRefused as e:
            if e.reason.startswith("busy") or e.reason.startswith("in flight") or e.reason.startswith("fault latched"):
                # an anchor sequence still running, the dart still in FLIGHT or a latched fault: /stop ends or
                # clears them (the log is kept)
                self.dart.stop()
                self.dart_go(self.dart.release)
            else:
                raise StepFailed(f"dart refused release: {e.reason}")
        try:
            s = self.dart.wait_phase(("IDLE",), self.cfg.release_timeout_s, cancel=self.cancel, log=self.log.info,
                                     want_seq="released", restart_fails=True)
        except DartError as e:
            if "cancelled" in str(e):
                raise Aborted("operator STOP")
            raise StepFailed(f"dart release did not finish: {dart_fault_text(e)}. Use the manual dart keys, then Retry.")
        self.dart_anchored = False
        self.shot["arms_out"] = fold_unsure(s)  # pods_time_limit on the way up: somebody has to look (retrieve asks)
        self.log.info("dart released")

    def retrieve(self) -> None:
        """base retrieve: full duty down to 1.5 m of line, then the approach duty until the dart seats in the carriage
        (SEATED). DART_STUCK over retrieve_limit_n, or after the time limit the firmware computes from line_m."""
        t = self.tel()
        if seat_stuck(t):                   # or the dart slid home during a pull and the count of the line is wrong
            if self.ask(f"The small lever at the launcher says that the dart is home, but {t['line_m']:.1f} m of line count as out. Look from "
                        "2 m away: is the dart in the launcher?", ["Dart is in it", "Dart is outside", "Abort"], danger=True) == "Dart is in it":
                self.base.set("line_m", 0.0)
                return
            raise StepFailed("the small lever that feels the dart is stuck. Free it by hand, then Retry")
        if dart_seated(t):
            return
        self.wait_launcher_rest()
        max_n = min(self.cfg.retrieve_limit_n, tip_cap_n(self.cfg))     # a dart that is caught can tip the rover too
        if self.shot.get("arms_out"):
            max_n = min(max_n, self.cfg.gentle_pull_n)
            self.ask("The dart's arms may still be out, and a drill that catches could break the small motor that folds them. "
                     "The launcher is empty now: walk to the dart and look. Lift it out of the ground and lay it down on its belly. "
                     f"Then the line pulls it home with {max_n:g} N at most.", ["Dart lies free", "Abort"], danger=True)
        self.base_idle()
        self.rope_clear(f"It pulls the dart home with {max_n:g} N at most, several metres.")
        line = self.tel().get("line_m")
        if line is None and not self.shot.get("towed"):
            line = self.shot.get("line_est_m")
            if line is not None:
                try:
                    self.base.set("line_m", line)     # lets the base reel the first part at full duty
                except (BaseError, BaseTimeout, BaseDisconnected):
                    pass
        m = self.base.event_mark()
        self.go.retrieve(duty=self.cfg.approach_duty, max_n=max_n)
        try:
            self.wait_evt(("SEATED",), RETRIEVE_MAX_S + 10.0, m)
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
            raise Aborted(f"dart retrieved; reshoot limit ({self.cfg.max_reshoots}) reached." + self._hint())
        self._set_step("AIM")
        self.ask("Dart is home. Check the dart and the line, set the new target if needed, then shoot again.",
                 ["Shoot again", "Abort"])


class _DragIn:
    """The gentle wind-in while the dart's drills go in: base creep, kept alive only while the dart itself reports the
    steps "deploy + drills" (pods swinging down, the tail comes up) and "drills finishing" (the screws pull the tail down
    again; most of the way in happens here). Any other dart answer, no answer, the switch on the page or STOP ends it, and the base ends
    it by itself after 1.5 s without a keep-alive, at its length cap, or when the line holds. One run per anchor try.
    Nothing here can fail the anchor: the dart must also hold without it."""

    # The base ends a wind-in at twice max_n on its raw reading. After a shot the motor's own run-up (it speeds up after 4 cm) reads
    # like 6 to 7 N: with 2.5 N from the start it stopped there every time, with the line still loose (real base program in the
    # simulator). So the start gets more. No drill is in the ground yet then, and the dart would only slide.
    RUN_UP_N, RUN_UP_M, RUN_UP_S = 4.0, 0.08, 4.0

    def __init__(self, mission):
        self.m, self.state, self.mark, self.line0 = mission, "waiting", 0, None
        self.t0, self.run_up = 0.0, False

    def step(self, s: Optional[dict]) -> None:
        """Called with every dart status of the wait, and with None for each poll without an answer."""
        m = self.m
        if self.state == "done":
            return
        drilling = bool(s) and s.get("phase") == "ANCHORING" and s.get("seq") in DRILL_SEQS
        # v5.0: with the leg out in front first the rope stays loose (a taut rope can slip the leg's six-sided piece)
        if not (drilling and m.cfg.drag_in and m.shot.get("rope_asked") and not s.get("leg_front")):
            if self.state == "running":
                self.end("no answer from the dart" if s is None else "switched off" if drilling else
                         f"dart {s.get('phase')}: {s.get('seq')}")
            return
        try:
            if self.state == "waiting":
                wound = float(m.shot.get("drag_in_m") or 0.0)       # an earlier anchor try has wound part of it already
                loose = m.cfg.drag_in_slack_m or m.table().at_pitch(m.cfg.rail_deg).get("overrun_m") or 1.0
                slack = max(0.0, min(2.0, loose - wound))
                self.mark = m.base.event_mark()
                self.line0 = m.tel().get("line_m")
                n = m.cfg.drag_in_max_n or None
                self.t0, self.run_up = time.monotonic(), bool(n and n < self.RUN_UP_N and slack > 0.06)
                m.go.creep(slack, self.RUN_UP_N if self.run_up else n)
                self.state = "running"
                m.log.info(f"drills going in: winding the line in gently ({slack:.2f} m of loose line first)")
            elif self.run_up and (time.monotonic() - self.t0 > self.RUN_UP_S or (self.line0 or 0) - (m.tel().get("line_m") or 99) > self.RUN_UP_M):
                self.run_up = False
                m.go.creep(max_n=m.cfg.drag_in_max_n)
            else:
                m.go.creep()
        except BaseError as e:
            if self.state == "waiting" and e.err == "BUSY":
                return                                              # the launcher is still resetting: next poll
            if self.state == "running" and e.err == "NOT_RUNNING":
                self._ended()
            else:
                self.state = "done"
                m.log.warn(f"no gentle wind-in: the base says {e.err} (the dart anchors without it)")
        except (BaseTimeout, BaseDisconnected) as e:
            if self.state == "running":
                self.end(f"base link: {e}")
            else:
                self.state = "done"
                m.log.warn(f"no gentle wind-in: {e} (the dart anchors without it)")

    def end(self, why: str) -> None:
        """Stop the winding if it runs. After STOP or ESTOP the mission's own safe stop does it (never a stop here)."""
        if self.state != "running" or self.m.cancel.is_set():
            self.state = "done"
            return
        try:
            self.m.stop_settle()
        except (BaseError, BaseTimeout, BaseDisconnected) as e:
            self.m.log.warn(f"gentle wind-in: stop not acknowledged ({e}); the base stops it by itself after 1.5 s")
        self._ended(why)

    def _ended(self, why: str = "") -> None:
        self.state = "done"
        e = next((x for x in self.m.base.events(self.mark) if x.get("evt") == "CREEP" or
                  (x.get("evt") == "ABORTED" and x.get("what") == "CREEP")), {})
        wound, line = e.get("wound_m"), self.m.tel().get("line_m")
        if wound is None and self.line0 is not None and line is not None:
            wound = round(self.line0 - line, 3)            # ABORTED does not carry the length
        if isinstance(wound, (int, float)):
            self.m.shot["drag_in_m"] = round(float(self.m.shot.get("drag_in_m") or 0.0) + wound, 3)
        self.m.shot["drag_in_end"] = e.get("why") if e.get("evt") == "CREEP" else (why or e.get("why") or "?")
        self.m.log.info(f"gentle wind-in over ({self.m.shot['drag_in_end']}): "
                        f"{'?' if wound is None else wound} m wound in, {e.get('tension_n', '?')} N")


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
