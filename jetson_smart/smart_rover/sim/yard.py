"""A stuck rover, a dart in the ground and a winch, as simple sums over time. Used to compare two ways of pulling.

Everything here is a model with GUESSED parts, not a measurement. What stands on something: tipping (ROVER_FIT.md 5.1, checked against
its table), holding forces (NUMBERS: loam 38, 20 to 60 N; dug bed 17, 10 to 28; damp sand 14, 8 to 25; dry sand 6, 3 to 14), rolling drag
and the push of slowly turning wheels (ROVER_FIT 5.3 and 5.3b), winch 4 to 5 cm/s, the winch's own stop after 2.5 s without news."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ..camera_motion import Motion
from ..pull import G, Rover, tipping_pull

HOLD = {"loam": (38, 20, 60), "dug bed": (17, 10, 28), "damp sand": (14, 8, 25), "dry sand": (6, 3, 14)}
DRAG = {"firm": (.06, .15), "loose": (.2, .4), "dug in": (.45, .75)}
WHEELS_TURNING = {"firm": (-.02, .15), "loose": (-.25, .15), "dug in": (-.50, -.25)}       # net push, share of the weight
FAULTS = ("none", "none", "none", "none", "current reads too low", "current reads too high", "current noisy", "camera frozen", "camera poor",
          "tilt sensor drifts", "no tilt at all", "dart silent", "winch link breaks", "tipping test wrong")


@dataclass
class Case:
    """One stuck rover. rng makes it, nothing else changes it."""
    seed: int
    rover: Rover = None
    where: str = ""
    dart_ground: str = ""
    slope: float = 0.0
    dart_m: float = 3.5
    hold_n: float = 38.0
    drag: float = .3
    push: float = 0.0
    rim_m: float = .3            # after this way the wheels are out of the hole and the ground is easy
    easy: float = .1
    wheels: bool = True          # wheels can turn slowly at all
    test_done: bool = True
    test_error: float = 0.0
    person_sees: float = 3.0     # s after the rear wheels are up 2 cm until the person presses STOP
    fault: str = "none"
    gain: float = 1.0
    noise: float = .8
    brittle: bool = False        # the ground breaks at once instead of creeping
    dart_feels: bool = True      # the dart notices that it moves
    dip: float = .008            # degrees of nose down for each N before anything lifts (tyres, soft ground)
    hole_tilt: float = 0.0       # degrees the rover tilts while it climbs out of its hole
    link_t: float = 1e9
    link_long: float = 0.0

    @staticmethod
    def make(seed: int) -> "Case":
        r = np.random.default_rng(seed)
        c = Case(seed)
        c.rover = Rover(float(r.choice([3, 5, 5, 10, 15])) * r.uniform(.85, 1.15), float(r.uniform(.22, .40)), float(r.uniform(.12, .18)),
                        .1, float(r.choice([0, 0, .03])))
        c.where = str(r.choice(["firm", "loose", "loose", "dug in"]))
        c.dart_ground = str(r.choice(["loam", "loam", "dug bed", "damp sand", "dry sand"]))
        c.slope = float(r.choice([0, 0, 0, 5, 10, -5, 15])) + r.uniform(-1.5, 1.5)
        c.dart_m = float(r.choice([1.7, 3.5, 4.8])) + r.uniform(-.3, .3)
        mid, lo, hi = HOLD[c.dart_ground]
        z = r.normal()
        c.hold_n = float(mid * math.exp((math.log(hi / mid) if z > 0 else math.log(mid / lo)) * z / 1.64))      # 90 % inside the range
        c.drag, c.push = float(r.uniform(*DRAG[c.where])), float(r.uniform(*WHEELS_TURNING[c.where]))
        c.easy = float(r.uniform(.06, .15))
        c.rim_m = float(r.uniform(.15, .45))
        c.wheels = bool(r.random() < .8)
        c.test_done = bool(r.random() < .5)
        c.test_error = float(r.normal(0, .08))
        c.person_sees = float(r.choice([1.5, 3.0, 1e9], p=[.4, .3, .3]))
        c.fault = str(r.choice(FAULTS))
        c.brittle, c.dart_feels = bool(r.random() < .3), bool(r.random() < .6)
        c.dip, c.hole_tilt = float(r.uniform(.003, .03)), float(r.normal(0, 2.0))
        c.gain = float(np.clip(r.normal(1, .10), .7, 1.3))
        if c.fault == "current reads too low":
            c.gain *= .6
        if c.fault == "current reads too high":
            c.gain *= 1.5
        if c.fault == "current noisy":
            c.noise = 4.0
        if c.fault == "tipping test wrong":
            c.test_error = .45
        if c.fault == "winch link breaks":
            c.link_t, c.link_long = float(r.uniform(3, 20)), float(r.uniform(1, 10))
        return c

    def tip0(self):
        return tipping_pull(self.rover, self.dart_m, self.slope)

    def needs(self, way, turning):
        """pull (N) that keeps the rover coming, at this point of its way"""
        m, *_ = self.rover.balance()
        f = max(0.0, 1 - way / self.rim_m)
        d = self.easy + (self.drag - self.easy) * f
        if turning and self.wheels:
            d = -(.05 + (self.push - .05) * f)
        return max(0.0, m * G * (math.sin(math.radians(self.slope)) + d * math.cos(math.radians(self.slope))))


@dataclass
class Result:
    free: bool = False
    nose: bool = False               # fell on its nose
    lifted: bool = False             # rear wheels more than 2 cm up
    anchor_out: bool = False         # the dart was torn out of the ground
    dragged_m: float = 0.0
    top_pull: float = 0.0
    seconds: float = 0.0
    way: float = 0.0
    why: str = ""
    trace: list = field(default_factory=list)

    @property
    def harm(self):
        return self.nose or self.lifted or self.anchor_out


class Yard:
    """The true world. step(limit, wind, wheels turning) moves it on by dt."""
    DT = 0.05
    STIFF = 900.0            # N per metre: line, soil and tyres together (GUESSED: 1 kg of pull stretches 1 cm)

    def __init__(self, c: Case):
        self.c, self.r = c, np.random.default_rng(c.seed + 77)
        self.t = self.line = self.way = self.drag_m = self.q = 0.0          # q = nose down, degrees
        self.pull = 0.0
        self.hold = c.hold_n
        self.loose = float(self.r.uniform(.05, .3))
        self.out = Result()
        self.v = 0.0
        self.up_since = None
        self.tilt_bias = 0.0
        self.meas = []

    def rope_for_tilt(self, q):
        # rope that comes in while the rover leans over its front wheels: about h * angle (ROVER_FIT: 31 cm for 35 degrees)
        return self.c.rover.plate_up * 0 + .55 * math.radians(q) * .93

    def step(self, wind: bool, turning: bool):
        c, dt = self.c, self.DT
        self.t += dt
        speed = .05 - .0002 * self.pull if wind else 0.0
        self.line += speed * dt
        before = self.way
        tip = tipping_pull(c.rover, max(.6, c.dart_m - self.way), c.slope, self.q)
        for _ in range(3):
            stretch = self.line - self.loose - self.way - self.rope_for_tilt(self.q) - self.drag_m
            self.pull = max(0.0, stretch * self.STIFF)
            need = c.needs(self.way, turning)
            # what gives way first: the rover comes, the nose goes down, or the dart moves
            if self.pull > min(need, tip, self.hold):
                over = (self.pull - min(need, tip, self.hold)) / self.STIFF
                if need <= min(tip, self.hold):
                    self.way += min(over, .15 * dt)
                elif tip <= self.hold:
                    self.q += math.degrees(over / (.55 * .93))
                    tip = tipping_pull(c.rover, max(.6, c.dart_m - self.way), c.slope, self.q)
                else:
                    self.drag_m += over
                    if c.brittle and self.drag_m > .005:
                        self.hold = .25 * c.hold_n
                    elif self.drag_m > .03:                        # past its best the ground is broken: it holds less and less
                        self.hold = max(.25 * c.hold_n, c.hold_n * (1 - 3.0 * (self.drag_m - .03)))
            else:
                break
        if self.pull > .8 * self.hold:                           # near its limit the ground gives way slowly
            self.drag_m += .002 * dt * (self.pull / self.hold - .8) / .2
        if self.q > 0 and self.pull < .97 * tip:                 # rope is loose: the rover falls back on its wheels
            self.q = max(0.0, self.q - 25 * dt)
        self.v = (self.way - before) / dt
        o = self.out
        o.top_pull, o.seconds, o.way, o.dragged_m = max(o.top_pull, self.pull), self.t, self.way, self.drag_m
        lift = c.rover.wheel_base * math.sin(math.radians(self.q))
        if lift > .02:
            o.lifted = True
            self.up_since = self.t if self.up_since is None else self.up_since
        else:
            self.up_since = None
        m, back, up, *_ = c.rover.balance()
        if self.q > math.degrees(math.atan2(back, up)) + c.slope:
            o.nose = True
        if self.drag_m > .15:
            o.anchor_out = True
        if self.way >= c.rim_m + .15:
            o.free = True
        if self.drag_m > .5 or o.nose or o.free:
            return False
        return True

    # what the sensors say
    def current_pull(self):
        c = self.c
        self.meas = (self.meas + [self.pull * c.gain + self.r.normal(0, c.noise)])[-4:]          # the launcher averages over 200 ms
        return max(0.0, float(np.mean(self.meas)))

    def link_down(self):
        return self.c.link_t <= self.t < self.c.link_t + self.c.link_long

    def person_stops(self):
        return self.up_since is not None and self.t - self.up_since >= self.c.person_sees

    def pitch(self):
        c = self.c
        if c.fault == "no tilt at all" or c.fault == "camera frozen":
            return None
        if c.fault == "tilt sensor drifts":
            self.tilt_bias += self.r.normal(0, .05)
        small = c.dip * self.pull                                 # tyres and soft ground: the nose dips a little before anything lifts
        poor = .6 if c.fault == "camera poor" else .15
        hole = c.hole_tilt * math.sin(math.pi * min(1.0, self.way / c.rim_m))
        return -self.q - small + hole + self.tilt_bias + self.r.normal(0, poor)

    def dart_moving(self):
        if self.c.fault == "dart silent":
            return None
        return self.c.dart_feels and self.drag_m > .02 and self.pull > 1

    def cam_way(self):
        c = self.c
        if c.fault == "camera frozen":
            return None
        if not hasattr(self, "_cw"):
            self._cw, self._w0, self._k = 0.0, 0.0, self.r.normal(1.0, .12 if c.fault != "camera poor" else .4)
        self._cw += (self.way - self._w0) * self._k + self.r.normal(0, .0007 if c.fault != "camera poor" else .004)
        self._w0 = self.way
        return self._cw


def motion_of(rng, v, w, poor=False) -> Motion:
    """What the camera would say about a speed: spread as in the real OUTDOOR video, the worst of the four (results/real_videos.json)"""
    s = .03 if poor else .012
    return Motion(v * rng.normal(1.15, .35) + rng.normal(0, s), w * rng.normal(1.03, .15) + rng.normal(0, .03), sigma_v=s, sigma_pitch=.02, ok=True, n=100)
