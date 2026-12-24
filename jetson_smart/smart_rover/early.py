"""The early warning: "you are beginning to dig in: stop, and drive back the way you came".

It compares the last moment with the seconds before it. How far does the rover come for each turn of the wheels NOW, and how far did it come
just before? So it needs no exact wheel speed (the order alone is enough), and grass that always slips a little is no alarm.
It only warns the person who drives. It never touches the wheels."""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import Optional

from .camera_motion import Motion

WORDS = "You are beginning to dig in. Stop. Drive back slowly, the way you came. If it does not move, stop again."


@dataclass
class EarlyConfig:
    half_track_m: float = .15
    now_s: float = .8                # "now" is the middle of this long
    past_s: float = 10.0             # "just before" reaches back this far
    gap_s: float = .6                # and ends this long before "now"
    need_s: float = 1.5              # so much must be known of the past
    lost: float = .42                # warn when this part of the usual way is gone
    sure: float = 2.0                # and the loss is this many times its own uncertainty
    lost_growing: float = .28        # less is enough when the loss has been growing all the time
    sudden: float = .70              # nearly everything gone in the last few looks: warn at once
    sudden_looks: int = 3
    again_s: float = .25             # it must stay so for this long
    settle_s: float = 1.0            # after a new order (start, stop, turn) nothing is said
    min_speed: float = .05
    clear: float = .25               # the warning goes off when less than this is lost,
    memory_s: float = 30.0           # remember what is usual for so long (seconds of driving), also after a new order. 0 = begin anew each time
    longest_s: float = 4.0           # or after this long: by then the rover is stuck (the other judge says so) or drives in a new way


@dataclass
class Early:
    warn: bool
    lost: Optional[float] = None     # part of the usual way that is missing now, 0 to 1
    why: str = ""


def _mid(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else .5 * (v[n // 2 - 1] + v[n // 2])


class DigInWatch:
    def __init__(self, cfg: EarlyConfig = EarlyConfig()):
        self.c = cfg
        self.q = {False: deque(), True: deque()}                 # looks while going straight / while turning
        self.ref, self.t_new, self.since, self.warn = (0.0, 0.0), None, None, False
        self.usual, self.t_warn = None, 0.0                      # the usual way as it was before the warning
        self.moved = 0                                           # looks since the last new order in which it really came along
        self.old = {False: deque(), True: deque()}               # (time, way for each turn of the wheel) of normal driving: the memory

    def update(self, t: float, order_v: float, order_w: float, motion: Optional[Motion], wheel_v: Optional[float] = None,
               wheel_w: Optional[float] = None) -> Early:
        """order: what the driver asks for; wheel: what the wheels do, when somebody measures it"""
        c, b = self.c, self.c.half_track_m
        v, w = (order_v, order_w) if wheel_v is None else (wheel_v, wheel_w or 0.0)
        size = math.hypot(v, b * w)
        dv = math.hypot(v - self.ref[0], b * (w - self.ref[1]))
        if self.t_new is None or dv > .3 * max(size, math.hypot(self.ref[0], b * self.ref[1]), c.min_speed):
            self.ref, self.t_new, self.since, self.moved = (v, w), t, None, 0
        if size < c.min_speed:
            self.warn = False
            return Early(False, why="the wheels are not asked to turn")
        if t - self.t_new < c.settle_s:
            return Early(self.warn, why="the order has just changed")
        if motion is None or not motion.ok:
            return Early(self.warn, why="the camera sees no motion")
        turn = b * abs(w) > .5 * abs(v)
        r = (v * motion.v + b * b * w * motion.yaw) / size ** 2
        q = self.q[turn]
        q.append((t, r))
        while q and q[0][0] < t - c.past_s:
            q.popleft()
        now = [x for s, x in q if s > t - c.now_s]
        past = [x for s, x in q if s <= t - c.now_s - c.gap_s]
        if len(now) < 3:
            return Early(self.warn, why="too few looks")
        fast = sum(sorted(now)[1:-1]) / (len(now) - 2) if len(now) > 4 else sum(now) / len(now)
        span = past and past[-1] and max(s for s, _ in q if s <= t - c.now_s - c.gap_s) - q[0][0]
        if self.warn:
            lost = 1 - fast / self.usual
            if lost < c.clear or t - self.t_warn > c.longest_s:
                self.warn, self.since = False, None
                q.clear()                                        # the bad seconds must not count as usual
                if lost >= c.clear:                              # it did not come back to the old way: forget that one
                    self.old[turn].clear()
            return Early(self.warn, lost)
        old = self.old[turn]
        self.moved += bool(old) and r > .6 * _mid([x for _, x in old])
        if self.moved >= 3 and c.memory_s and (not past or span < c.need_s or len(past) < 6) and len(old) >= 30:
            past = [x for _, x in old]
        elif not past or span < c.need_s or len(past) < 6:
            self._keep(turn, t, r)
            return Early(False, why="I must see it drive for some seconds first")          # stuck from the start: that is for the other judge
        usual = _mid(past)
        noise = 1.48 * _mid([abs(x - usual) for x in past]) + .03
        if usual < .1:                                           # it hardly moved before either: that is for the other judge
            return Early(self.warn, why="it did not move before")
        lost = 1 - fast / usual
        if lost < c.clear:
            self._keep(turn, t, r)
        unsure = noise / usual / math.sqrt(len(now))
        grow = False
        m = [x for s, x in q if t - 2 * c.now_s < s <= t - c.now_s]
        if len(m) >= 3:
            before = 1 - sum(m) / len(m) / usual
            grow = lost - before > .12 and before > .06
        last = [x for _, x in list(q)[-c.sudden_looks:]]
        gone = 1 - sum(last) / len(last) / usual
        if max(last) < .5 * usual and gone > c.sudden and gone > c.sure * noise / usual / math.sqrt(len(last)):
            self.warn, self.usual, self.t_warn = True, usual, t
            return Early(True, gone)
        if (lost > c.lost or grow and lost > c.lost_growing) and lost > c.sure * unsure:
            self.since = t if self.since is None else self.since
            if t - self.since >= c.again_s:
                self.warn, self.usual, self.t_warn = True, usual, t
        else:
            self.since = None
        return Early(self.warn, lost)

    def _keep(self, turn, t, r):
        """into the memory: only driving that was not already slipping"""
        if self.c.memory_s:
            old = self.old[turn]
            old.append((t, r))
            while len(old) > 10 * self.c.memory_s:                  # about 10 looks each second
                old.popleft()
