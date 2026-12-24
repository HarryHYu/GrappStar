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
from .still import StillEye

DRIVE, STOPPED, ASK, BACK, REST, FREE, GAVE_UP = "driving", "wheels off", "asking", "backing off", "looking", "free", "gave up"


@dataclass
class Rule:
    """The way out, from docs/next_version/who_gets_stuck/own_wheels/OWN_WHEELS.md (calculated, never tested; push, half and tries are choices):
    wheels off; all wheels straight back, slowly, a very short push; off and look; came at least half of it: again, until one rover length;
    came less: one more try, then off for good and call a person."""
    wait_s: float = 1.0                  # wheels off, let the rover come to rest
    back_speed: float = .04              # m/s at the rim, 0.03 to 0.05: slowly, or the ribs dig
    push_m: float = .04                  # so much rim for each push
    half: float = .5                     # a push counts when the rover came this part of it
    bad_pushes: int = 2                  # so many pushes for nothing, then never again
    rover_m: float = .30                 # one rover length back: free
    rest_s: float = .6                   # wheels off and look, after each push

    def speed(self, seconds: float) -> float:
        """rim speed backwards at this moment of a push (m/s, never negative)"""
        return self.back_speed


class Probe:
    """Try the ground before going on: roll slowly forward, compare the way made with the way asked, roll back. It stops at once when 3 cm of
    way are missing, because with ribbed wheels the probe itself could dig the rover in."""

    def __init__(self, motors, length_m=.15, missing_m=.03, speed=.04, scale=1.0):
        """scale: way made / way asked on firm ground, from a probe there; it takes out a wrong camera height and a wrong motor speed"""
        self.motors, self.long, self.miss, self.v, self.scale = motors, length_m, missing_m, speed, scale
        self.state, self.t, self.asked, self.came, self.blind, self.result = "ready", None, 0.0, 0.0, 0.0, None

    def start(self):
        self.state, self.t, self.asked, self.came, self.blind, self.result = "forward", None, 0.0, 0.0, 0.0, None

    def stop(self):
        self.motors.order(0.0, 0.0)
        self.state = "ready"

    def _end(self, result):
        self.motors.order(0.0, 0.0)
        self.state, self.result, self.back = "looking", result, 0.0
        self.t_end = self.t

    @property
    def missing(self):
        return self.asked - self.came / self.scale

    def update(self, t, motion):
        """returns "firm", "soft" or "blind" once, when it knows"""
        dt = 0.0 if self.t is None else min(max(t - self.t, 0.0), .5)
        self.t, ok = t, motion is not None and motion.ok
        if self.state == "forward":
            self.asked += getattr(self.motors, "v", 0.0) * dt
            self.came += motion.v * dt if ok else 0.0
            self.blind = 0.0 if ok else self.blind + dt
            self.motors.order(self.v, 0.0)
            if self.blind > .5:
                self._end("blind")
            elif self.missing >= self.miss:
                self._end("soft")
            elif self.asked >= self.long:
                self._end("firm")
            return self.result
        if self.state == "looking" and t - self.t_end > .6:
            self.state = "back" if self.result != "blind" else "done"
        if self.state == "back":
            self.back += abs(getattr(self.motors, "v", 0.0)) * dt
            if self.back >= max(.02, self.came / self.scale):
                self.motors.order(0.0, 0.0)
                self.state = "done"
            else:
                self.motors.order(-self.v, 0.0)
        return None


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
    pushes: int = 0
    bad: int = 0                         # pushes that brought (nearly) nothing


class BackOut:
    def __init__(self, motors: Motors, rule: Optional[Rule] = None, eye: Optional[StillEye] = None, watch: Optional[DigInWatch] = None):
        """eye: compares still pictures before and after a push (give update() the pictures then). Without it the camera's speed is added up."""
        self.motors, self.rule, self.eye = motors, rule or Rule(), eye
        self.watch = watch or DigInWatch()
        self.track = deque(maxlen=600)   # (time, v, w): the way it came
        self.state, self.t, self.say = DRIVE, None, "driving"
        self._begin()

    def _begin(self):
        self.t0, self.pushes, self.bad, self.came, self.looks = None, 0, 0, 0.0, 0
        self.pics = deque(maxlen=3)
        self._push_begins()

    def _push_begins(self):
        self.rim = self.way = self.blind = self.unseen = 0.0

    def again(self):
        """a person says: go on driving"""
        self.state, self.watch = DRIVE, DigInWatch(self.watch.c)
        self.track.clear()
        self._begin()

    def stop(self):
        """a person says stop: works in every state"""
        self._go(GAVE_UP, "Stopped by a person. The wheels are off.")

    def _go(self, state, say):
        if state != ASK:                                         # asking goes on where the waiting ended: what was seen counts
            self.looks = 0
            self.pics.clear()
        self.state, self.t0, self.say = state, self.t, say
        self.motors.order(0.0, 0.0)

    def _curve(self):
        """turn rate for each m/s of the last piece of way: going back along the same arc"""
        q = [(v, w) for t, v, w in self.track if self.track[-1][0] - t < 1.5 and abs(v) > .02] if self.track else []
        return sum(w for _, w in q) / sum(v for v, _ in q) if q and abs(sum(v for v, _ in q)) > .02 else 0.0

    def update(self, t: float, order_v: float, order_w: float, motion: Optional[Motion], yes: bool = False, picture=None) -> Step:
        """order: what the driver asks for. It counts only while driving: after the warning the wheels stay off whatever the driver's stick says,
        until the rover is free or somebody calls again(). yes: a person says that the way behind is free."""
        dt = 0.0 if self.t is None else min(max(t - self.t, 0.0), .5)
        self.t, r = t, self.rule
        ok = motion is not None and motion.ok
        if self.state == DRIVE:
            if self.watch.update(t, order_v, order_w, motion).warn and order_v > 0:
                self._go(STOPPED, "You are beginning to dig in. I have switched the wheels off.")
                self._push_begins()
            else:
                self.track.append((t, order_v, order_w))
                self.motors.order(order_v, order_w)
        elif self.state in (STOPPED, ASK, REST):
            self.motors.order(0.0, 0.0)
            if picture is not None:
                self.pics.append(picture)
            ok_now = ok and (self.eye is None or len(self.pics) > 0)
            self.blind = 0.0 if ok_now else self.blind + dt
            self.looks += ok_now
            if self.state == REST and ok:
                self.way -= motion.v * dt                        # it may still roll a little
            if self.blind > 1.0:
                self._go(GAVE_UP, "I can't see whether I move. The wheels stay off. Clean the camera or help by hand.")
            elif not ok_now or self.looks < 3:
                pass                                             # no push, not even a short one, while nothing measures the way since the stop
            elif self.state == REST and t - self.t0 >= r.rest_s:
                self._judge()
            elif self.state != REST and t - self.t0 >= (r.wait_s if self.state == STOPPED else 0.0):
                if yes or not self.motors.real:
                    self._push()
                elif self.state == STOPPED:
                    self._go(ASK, "Way behind free, belly off the sand, wheels less than half under? Look, then say yes.")
        elif self.state == BACK:
            self.rim += abs(getattr(self.motors, "v", r.back_speed)) * dt       # what the wheels did since the last look
            self._back_order()
            self.unseen += 0.0 if ok else dt
            if ok:
                self.way -= motion.v * dt
            if self.rim >= r.push_m - 1e-9 or t - self.t_push > 10:
                self._go(REST, "Wheels off. Did I come?")
        else:
            self.motors.order(0.0, 0.0)
        return Step(self.state, getattr(self.motors, "v", 0.0), getattr(self.motors, "w", 0.0), self.say if self.state != DRIVE else "driving",
                    max(0.0, self.came), self.pushes, self.bad)

    def _push(self):
        if self.eye is not None:
            self.eye.remember(list(self.pics))
        self.state, self.t_push, self.pushes = BACK, self.t, self.pushes + 1
        self._push_begins()
        self.say = "I push slowly back, the way I came."
        self._back_order()

    def _back_order(self):
        v = max(0.0, self.rule.speed(self.t - self.t_push))
        self.motors.order(-v, -v * self._curve())
        return v

    def _judge(self):
        r, way = self.rule, self.way
        if self.eye is not None:
            q = self.eye.way(list(self.pics))
            if q is None:
                return self._go(GAVE_UP, "I can't see whether I move. The wheels stay off. Clean the camera or help by hand.")
            way = -q
        elif self.unseen > .4 * r.push_m / max(r.back_speed, .001):
            return self._go(GAVE_UP, "I can't see whether I move. The wheels stay off. Clean the camera or help by hand.")
        self.came += way
        if way < r.half * r.push_m:
            self.bad += 1
        if self.came >= r.rover_m:
            self._go(FREE, "I came back one rover length. Choose another way.")
        elif self.bad >= r.bad_pushes:
            self._go(GAVE_UP, f"{self.bad} pushes for nothing. The wheels stay off. Call a person: rope, hand or spade.")
        else:
            self._push()
