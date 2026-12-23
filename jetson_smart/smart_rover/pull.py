"""How hard may the winch pull? Sums for tipping and a guide that raises the pull in small steps and says stop.

The guide gives ADVICE to the program that owns the winch and to the person: a pull limit in N, "wind" or "stop", "turn the wheels
slowly" and a reason. It holds no connection to the winch. "Stop" is always safe to obey at once; "more" needs the person's start."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

G = 9.81
# the launcher as calculated in docs/rover/ROVER_FIT.md, section 3 and 5.1 (m, kg)
LAUNCHER_KG, LAUNCHER_BEHIND_FRONT, LAUNCHER_UP = 6.00, 0.106, 0.134
ROPE_UP, ROPE_AHEAD, DECK_LONG, KNOT_UP = 0.400, 0.180, 0.239, 0.020


@dataclass
class Rover:
    kg: float = 5.0                  # without launcher
    wheel_base: float = 0.30
    plate_up: float = 0.15
    centre_up: float = 0.10
    deck_back: float = 0.0           # launcher moved back from the middle, m

    def balance(self):
        """(whole mass, centre behind the front wheels, centre above ground, rope above ground, rope ahead of the front wheels)"""
        front = self.wheel_base / 2 - DECK_LONG / 2 + self.deck_back       # deck's front edge behind the front wheels
        m = self.kg + LAUNCHER_KG
        back = (self.kg * self.wheel_base / 2 + LAUNCHER_KG * (front + LAUNCHER_BEHIND_FRONT)) / m
        up = (self.kg * self.centre_up + LAUNCHER_KG * (self.plate_up + LAUNCHER_UP)) / m
        return m, back, up, self.plate_up + ROPE_UP, ROPE_AHEAD - front


def tipping_pull(r: Rover, dart_m: float = 4.0, slope_deg: float = 0.0, nose_down_deg: float = 0.0) -> float:
    """Pull (N) that lifts the rear wheels, or that keeps the rover standing nose_down_deg on its front wheels. slope: nose uphill +.
    The dart lies dart_m ahead of the place under the rope's exit, on the same plane."""
    m, back, up, h, over = r.balance()
    q, s = math.radians(nose_down_deg), math.radians(slope_deg)
    c, k = math.cos(q), math.sin(q)
    cx, cz = -back * c + up * k, back * k + up * c                     # centre and rope exit after turning over the front wheels
    nx, nz = over * c + h * k, h * c - over * k
    dx, dz = dart_m + over - nx, KNOT_UP - nz
    L = math.hypot(dx, dz)
    dx, dz = dx / L, dz / L
    gx, gz = -math.sin(s), -math.cos(s)                               # weight, in the plane's axes
    mg = m * G * (cz * gx - cx * gz)                                  # turning forward +
    mt = nz * dx - nx * dz
    return max(0.0, -mg / mt)


@dataclass
class PullConfig:
    tow_limit_n: float = 40.0        # the program's limits (jetson/grappstar/mission.py, NUMBERS)
    hard_limit_n: float = 50.0
    untested_n: float = 15.0         # no tipping test done: never more than this, as in the present program, also when the tilt looks fine
    tip_share: float = 2 / 3         # of the tipping pull measured by hand
    first_n: float = 8.0
    step_n: float = 4.0
    hold_s: float = 2.0              # every new pull is a new test pull: hold it and look
    decay: float = 0.80              # held pull must stay over this share
    creep_m: float = 0.03            # line that comes in without the rover following: the anchor moves
    slip_stop_m: float = 0.08
    after_slip: float = 0.70         # after a small slip never again more than this share of that pull
    tip_warn_deg: float = 1.2        # nose down while pulling: rear wheels are leaving the ground
    tip_rate_deg: float = 0.5        # or this much in 1 s while line comes in
    free_m: float = 0.90             # rover followed this far by itself: probably free
    max_s: float = 120.0
    link_s: float = 1.0              # older news than this: stop


@dataclass
class PullLook:
    """What is known at one moment. None = not known."""
    t: float
    pull_n: Optional[float]                       # estimate from the motor current
    line_in_m: Optional[float]                    # line wound in since the pull began
    rover_m: Optional[float] = None               # way of the rover by the camera (or None)
    pitch_deg: Optional[float] = None             # nose up +, from a tilt sensor or added up from the camera
    dart_moving: Optional[bool] = None            # the dart's own word
    slip: Optional[float] = None                  # 0 = wheels grip, 1 = they only spin
    rope_m: Optional[float] = None                # line out
    age_s: float = 0.0                            # how old the news from the winch is


@dataclass
class Advice:
    do: str                          # "wind", "hold", "stop"
    limit_n: float
    wheels: str                      # "slow" or "off"
    why: str
    end: bool = False                # the pull is over, a person decides what comes next


def _middle(v):
    v = sorted(v)
    return v[len(v) // 2]


class PullGuide:
    def __init__(self, cfg: PullConfig = PullConfig(), tip_test_n: Optional[float] = None, program_cap_n: Optional[float] = None):
        """tip_test_n: pull that just lifted the rear wheels (luggage scale, docs/rover/MOUNTING_SHEET). program_cap_n: any smaller limit
        the present program gives (arms not down, dart close)."""
        self.c = cfg
        self.top = min(cfg.tow_limit_n, cfg.hard_limit_n, program_cap_n if program_cap_n is not None else 1e9)
        if tip_test_n is not None and tip_test_n > 0:
            self.top = min(self.top, cfg.tip_share * tip_test_n)
        else:
            self.top = min(self.top, cfg.untested_n)
        self.limit = min(cfg.first_n, self.top)
        self.t0 = self.t_hold = None
        self.held = self.best = 0.0              # pull at the start of this hold; best pull that held
        self.line_hold = self.rover_hold = 0.0
        self.pitch0 = None
        self.hist = []
        self.slipped = 0.0
        self.last_line = self.last_rover = None
        self.done: Optional[Advice] = None

    def _end(self, why):
        self.done = Advice("stop", 0.0, "off", why, True)
        return self.done

    def update(self, k: PullLook) -> Advice:
        c = self.c
        if self.done:
            return self.done
        if self.t0 is None:
            self.t0 = k.t
            self.last_line, self.last_rover, self.rover0 = k.line_in_m, k.rover_m, k.rover_m or 0.0
        if k.age_s > c.link_s:
            return Advice("stop", self.limit, "off", "no news from the winch: stop until it answers")
        if k.t - self.t0 > c.max_s:
            return self._end("it takes too long: look what is wrong")
        if k.pull_n is None or k.line_in_m is None:
            return self._end("the winch does not say how hard it pulls")
        # 1. the nose
        if k.pitch_deg is not None:
            self.hist = [h for h in self.hist if k.t - h[0] <= 1.5] + [(k.t, k.pitch_deg)]
            now = _middle([h[1] for h in self.hist if k.t - h[0] <= .4])
            if self.pitch0 is None or k.pull_n < 4 and k.t - self.t0 < 3:
                self.pitch0 = _middle([h[1] for h in self.hist])      # how it stands before the pull
            old = [h[1] for h in self.hist if k.t - h[0] >= .9]
            fall = self.pitch0 - now
            fast = len(old) >= 3 and _middle(old) - now > c.tip_rate_deg and fall > .7 * c.tip_warn_deg
            moved = (k.rover_m or 0.0) - self.rover0 > .06       # a rover that climbs out of its hole tilts too
            if k.pull_n > 5 and (fall > c.tip_warn_deg * (3 if moved else 1) or (fast and not moved)):
                return self._end(f"STOP, the nose goes down ({fall:.1f} degrees at {k.pull_n:.0f} N): the rear wheels may be in the air")
        # 2. the anchor
        if k.dart_moving:
            return self._end("the dart says that it moves: the anchor slips")
        rover_step = 0.0
        if self.t_hold is not None:
            line = k.line_in_m - self.line_hold
            rover_step = (k.rover_m - self.rover_hold) if k.rover_m is not None and self.rover_hold is not None else 0.0
            lost = line - max(0.0, rover_step)
            if k.pull_n < c.decay * self.held and lost > -0.01 and rover_step < .02:
                return self._slip(k, f"the pull fell from {self.held:.0f} to {k.pull_n:.0f} N and the rover did not move")
            if k.t - self.t_hold >= c.hold_s:
                self.best = max(self.best, self.held)
                if self.limit >= self.top - .1:
                    return Advice("hold", self.limit, "slow", "this is the most I may ask for. It holds, and the rover does not come: dig the wheels free",
                                  k.t - self.t_hold > 8 and self._finish("the rover does not come at the highest allowed pull: dig the wheels free by hand"))
                self.limit = min(self.top, self.limit + c.step_n)
                self.t_hold = None
                self.last_line, self.last_rover = k.line_in_m, k.rover_m
                return Advice("wind", self.limit, "slow", f"{self.held:.0f} N held for {c.hold_s:.0f} s, a little more")
            return Advice("hold", self.limit, "slow", f"test pull: does it stay at {self.held:.0f} N?")
        # winding: line that comes in must show up as a rover that comes along, or as a rising pull
        if k.pull_n >= .92 * self.limit:
            self.t_hold, self.held, self.line_hold, self.rover_hold = k.t, k.pull_n, k.line_in_m, k.rover_m
            return Advice("hold", self.limit, "slow", f"{k.pull_n:.0f} N reached, hold and look")
        if k.rover_m is not None and self.last_rover is not None:
            come = k.rover_m - self.last_rover
            line = k.line_in_m - self.last_line
            if k.rover_m - self.rover0 > c.free_m:
                return self._end(f"the rover came {k.rover_m:.1f} m by itself: it is probably free. Look")
            if k.pull_n > 5:
                lost = line - come
                if lost > .10 + .5 * max(come, 0):
                    return self._slip(k, f"{100 * line:.0f} cm of line came in but the rover came only {100 * max(come, 0):.0f} cm")
            else:
                self.last_line, self.last_rover = k.line_in_m, k.rover_m      # loose line
        elif k.pull_n > 5 and k.line_in_m - self.last_line > .25:
            return self._end("line comes in and I cannot see whether the rover moves: a person must look")
        elif k.pull_n <= 5:
            self.last_line = k.line_in_m
        return Advice("wind", self.limit, "slow", "winding, wheels turn slowly, not faster than the line")

    def _finish(self, why):
        self.done = Advice("stop", 0.0, "off", why, True)
        return True

    def _slip(self, k, why):
        self.slipped += 1
        if self.slipped >= 2 or self.held < 10 and self.best < 8:
            return self._end("the anchor slips: " + why)
        self.top = min(self.top, c_ := self.c.after_slip * max(self.held, k.pull_n, self.best))
        self.limit = min(self.limit, self.top)
        self.t_hold = None
        self.last_line, self.last_rover = k.line_in_m, k.rover_m
        return Advice("hold", self.limit, "slow", f"the anchor gave way a little: {why}. Not over {c_:.0f} N any more")
