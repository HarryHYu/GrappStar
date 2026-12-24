"""Notice slip, stop at once, creep back in the own track, give up in time. For the program of a small rover. Straight driving only.

    from slip_back import SlipBack
    s = SlipBack()
    a = s.update(t, wheel_speed, moved_m, current_a, way_behind_free)       # about 10 times each second
    a.word    "go", "stop", "creep back" or "give up"
    a.speed   what the wheels should do now, m/s at the rim (0 = off)       a.why   one plain sentence

t                seconds, any clock that only goes up
wheel_speed      what you ask the wheels to do, m/s at the rim, forward +
moved_m          how far the rover REALLY came since the last call, metres, back = minus. Not from the driven wheels: a camera on the ground, or a small wheel that only rolls along. None = not known
current_a        motor current, or None. It is only a second witness: alone it is useless, every hill raises it
way_behind_free  a person looked and says yes. Without this yes it stays at "stop"

It thinks with the parts that are already in jetson_smart/smart_rover (early.py, stuck.py, backout.py); here are only the plain inputs and the current. It moves no motor.
It does NOT free a rover that sits deep. Tried only on made up rovers, never in sand. Needs the whole project folder, numpy and opencv-python."""
from __future__ import annotations
import math, os, statistics, sys
from collections import deque
from dataclasses import dataclass
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "jetson_smart"))
from smart_rover import backout as B                                        # noqa: E402
from smart_rover.camera_motion import Motion                                # noqa: E402
from smart_rover.early import DigInWatch, Early                             # noqa: E402
from smart_rover.stuck import StuckJudge                                    # noqa: E402

GO, STOP, CREEP, GIVE_UP = "go", "stop", "creep back", "give up"
WORD = {B.DRIVE: GO, B.STOPPED: STOP, B.ASK: STOP, B.REST: STOP, B.FREE: STOP, B.BACK: CREEP, B.GAVE_UP: GIVE_UP}
CURRENT = 1.3           # times the usual current. Counted on real drives of a big robot in snow: with this second witness 1.0 false alarms in 10 minutes, not 4.1, but 12 of 18 dig ins seen, not 15 (jetson_smart/REAL_SLIP.md)
USUAL_S = 20.0          # "usual" is the middle of so many seconds of driving


@dataclass
class Answer:
    word: str
    speed: float
    why: str
    came_back_m: float = 0.0


class _Watch(DigInWatch):
    """early warning, with the current as second witness if there is one; the slow judge beside it also finds a rover that is stuck from the start"""
    def __init__(self, *a):
        super().__init__(*a); self.judge, self.amps, self.now, self.blind = StuckJudge(), deque(), None, False

    def update(self, t, order_v, order_w, motion, *a):
        e = super().update(t, order_v, order_w, motion, *a); j = self.judge.update(t, order_v, order_w, motion=motion); self.blind = j.state == "cannot tell"
        while self.amps and self.amps[0][0] < t - USUAL_S: self.amps.popleft()
        usual = statistics.median(x for _, x in self.amps) if len(self.amps) >= 10 else None
        if self.now is not None and abs(order_v) >= self.c.min_speed: self.amps.append((t, self.now))
        witness = self.now is None or usual is None or self.now >= CURRENT * usual
        return Early(e.warn and witness or j.state == "stuck", e.lost, e.why)


class _Order(B.Motors):
    real = True                                                             # so BackOut asks for a person's yes before it backs off
    v = w = 0.0
    def order(self, v, w): self.v, self.w = v, w


class SlipBack:
    def __init__(self, rule=None):
        """rule: backout.Rule, how fast, how far and how often to creep back"""
        self.b = B.BackOut(_Order(), rule, watch=_Watch()); self.t = None

    def update(self, t, wheel_speed, moved_m=None, current_a=None, way_behind_free=False) -> Answer:
        good = lambda x: x is not None and math.isfinite(x)
        if not good(wheel_speed): wheel_speed = 0.0
        dt = None if self.t is None else t - self.t
        if dt is not None and dt <= 0: raise ValueError("t must go up")
        self.t = t; ok = good(moved_m) and dt is not None and dt < 1.0
        if isinstance(self.b.watch, _Watch): self.b.watch.now = current_a if good(current_a) else None
        s = self.b.update(t, wheel_speed, 0.0, Motion(moved_m / dt, sigma_v=.02, ok=True) if ok else Motion(why="no way measured"), yes=bool(way_behind_free) and ok)        # never a push that nobody can judge
        why = "I can not see whether I move. I can not warn you." if s.state == B.DRIVE and self.b.watch.blind else s.say
        return Answer(WORD[s.state], s.v, why, s.came_m)

    def stop(self):
        """a person says stop: works always"""
        self.b.stop()

    def again(self):
        """a person says: go on driving"""
        self.b.again(); self.b.watch = _Watch()
