"""What happens after "DIGGING IN": wheels off at once, wait, back off slowly along the own track, look whether it really moves, and give up in time.

The order of things is fixed here. HOW to back off (how fast, how long, how often) is a Rule and can be exchanged.
Nothing in this file knows a real motor: orders go to an object of the kind Motors, and the only one here is a pretended one. Stopping is always
allowed. Backing off with real motors needs a person's yes each time, because the webcam looks forward and nobody else sees what is behind."""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .camera_motion import Motion
from .early import DigInWatch

DRIVE, STOPPED, ASK, BACK, FREE, GAVE_UP = "driving", "wheels off", "asking", "backing off", "free", "gave up"


@dataclass
class Rule:
    """PLACEHOLDER until the sums about the best way out are there: straight back, slowly, one try."""
    wait_s: float = 1.0                  # wheels off, let the rover come to rest
    back_speed: float = .05              # m/s of the wheel's rim: a quarter of the speed gives four times the time
    tries: int = 1
    pause_s: float = 1.0                 # between two tries
    turns: float = .5                    # so many wheel turns WITHOUT coming away, all tries together, then it gives up
    free_m: float = .15                  # came back this far by the camera: free
    longest_s: float = 20.0
    source: str = "guess"

    def speed(self, trial: int, seconds: float) -> float:
        """rim speed backwards at this moment of this try (m/s, never negative)"""
        return self.back_speed


class Motors:
    """The only way out of this file. A real rover needs its own class with order(); real = True makes the program ask before it backs off."""
    real = False

    def order(self, v: float, w: float) -> None:
        raise NotImplementedError


class PretendMotors(Motors):
    """Moves nothing. Remembers the orders, so that they can be shown."""

    def __init__(self):
        self.v = self.w = 0.0
        self.log: List[Tuple[float, float]] = []

    def order(self, v, w):
        if (v, w) != (self.v, self.w):
            self.log.append((v, w))
        self.v, self.w = v, w

    @property
    def words(self):
        if self.v == 0 and self.w == 0:
            return "MOTORS OFF"
        return "MOTORS FORWARD" if self.v > 0 else "MOTORS BACKWARD, SLOWLY" if self.v < 0 else "MOTORS TURN"


@dataclass
class Step:
    state: str
    v: float                             # what the motors are told now
    w: float
    say: str                             # one plain sentence
    came_m: float = 0.0                  # way back so far, by the camera
    turns: float = 0.0                   # wheel turns that brought nothing


class BackOut:
    def __init__(self, motors: Motors, rule: Optional[Rule] = None, wheel_m: float = .095, watch: Optional[DigInWatch] = None):
        self.motors, self.rule, self.rim = motors, rule or Rule(), math.pi * wheel_m
        self.watch = watch or DigInWatch()
        self.track = deque(maxlen=600)   # (time, v, w): the way it came
        self.state, self.t = DRIVE, None
        self._begin()

    def _begin(self):
        self.t0, self.trial, self.came, self.wasted, self.mean, self.blind = None, 0, 0.0, 0.0, 0.0, 0.0

    def again(self):
        """a person says: go on driving"""
        self.state, self.watch = DRIVE, DigInWatch(self.watch.c)
        self.track.clear()
        self._begin()

    def stop(self):
        """a person says stop: works in every state"""
        self._go(GAVE_UP, "Stopped by a person. The wheels are off.")

    def _go(self, state, say):
        self.state, self.t0, self.say = state, self.t, say
        self.motors.order(0.0, 0.0)

    def _curve(self):
        """turn rate for each m/s of the last piece of way: going back along the same arc"""
        q = [(v, w) for t, v, w in self.track if self.track[-1][0] - t < 1.5 and abs(v) > .02] if self.track else []
        return sum(w for _, w in q) / sum(v for v, _ in q) if q and abs(sum(v for v, _ in q)) > .02 else 0.0

    def update(self, t: float, order_v: float, order_w: float, motion: Optional[Motion], yes: bool = False) -> Step:
        """order: what the driver asks for. It counts only while driving: after the warning the wheels stay off whatever the driver's stick says,
        until the rover is free or somebody calls again(). yes: a person says that the way behind is free."""
        dt = 0.0 if self.t is None else min(max(t - self.t, 0.0), .5)
        self.t, r = t, self.rule
        ok = motion is not None and motion.ok
        if self.state == DRIVE:
            if self.watch.update(t, order_v, order_w, motion).warn and order_v > 0:
                self._go(STOPPED, "You are beginning to dig in. I have switched the wheels off.")
            else:
                self.track.append((t, order_v, order_w))
                self.motors.order(order_v, order_w)
                return Step(DRIVE, order_v, order_w, "driving")
        elif self.state == STOPPED:
            self.motors.order(0.0, 0.0)
            if t - self.t0 >= (r.wait_s if self.trial == 0 else r.pause_s):
                if self.motors.real and not yes:
                    self._go(ASK, "Is the way behind the rover free? Look, then say yes.")
                else:
                    self._back()
        elif self.state == ASK:
            self.motors.order(0.0, 0.0)
            if yes:
                self._back()
        elif self.state == BACK:
            self._backing(t, dt, motion if ok else None)
        else:
            self.motors.order(0.0, 0.0)
        return Step(self.state, self.motors.v if hasattr(self.motors, "v") else 0.0, self.motors.w if hasattr(self.motors, "w") else 0.0, self.say,
                    max(0.0, self.came), self.wasted)

    def _back(self):
        self.state, self.t0, self.trial = BACK, self.t, self.trial + 1
        self.mean, self.blind = 0.0, 0.0
        self.say = "I back off slowly, the way I came."

    def _backing(self, t, dt, motion):
        r, s = self.rule, t - self.t0
        v = max(0.0, r.speed(self.trial, s))
        self.motors.order(-v, -v * self._curve())
        if motion is None:
            self.blind += dt
            if self.blind > 1.0:
                self._go(GAVE_UP, "I can't see whether I move. The wheels are off. Clean the camera or help by hand.")
            return
        self.blind = 0.0
        self.mean += min(1.0, dt / .6) * (-motion.v - self.mean)            # averaged: shaking on the spot is not moving
        if self.mean > max(.3 * v, .012):
            self.came += self.mean * dt
        else:
            self.wasted += v * dt / self.rim
        if self.came >= r.free_m:
            self._go(FREE, "I am out. Take another way.")
        elif self.wasted >= r.turns:
            self._go(GAVE_UP, f"{r.turns:g} wheel turns for nothing: I did not come out. The wheels are off. Pull me out or dig them free.")
        elif s > r.longest_s:
            if self.trial < r.tries:
                self._go(STOPPED, "Not out yet. A short rest, then I try again.")
            else:
                self._go(GAVE_UP, "It takes too long. The wheels are off. Pull me out or dig the wheels free.")
