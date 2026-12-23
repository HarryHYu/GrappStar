"""Am I stuck? Compares what the wheels want with what the camera sees, and keeps a chance between 0 and 1.

The chance follows Bayes: each look multiplies the odds by how much better "stuck" explains it than "moving". Wheels turn on grass
and in curves with a lot of slip, so "moving" is a wide hill round 0.8 and only a ratio near zero speaks for stuck."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from .camera_motion import Motion


@dataclass
class Answer:
    p: float                 # chance that the rover is stuck
    state: str               # "moving", "unsure", "stuck", "standing", "cannot tell"
    kind: str = ""           # stuck: "wheels spin" or "wheels do not turn"
    why: str = ""
    ratio: Optional[float] = None        # seen speed / wanted speed


@dataclass
class StuckConfig:
    half_track_m: float = 0.15           # turns a turning speed into a speed at the wheels
    move_mean: float = 0.80
    move_sd: float = 0.25                # straight ahead, wheel speed known (grass, wet ground)
    turn_mean: float = 0.60              # skid steering loses a lot
    turn_sd: float = 0.30
    cmd_only_sd: float = 0.35            # wheel speed unknown: the command is a poor ruler
    stuck_sd: float = 0.10
    outlier: float = 0.05                # chance that a look is nonsense
    smooth_s: float = 0.8                # motion is averaged this long when there is no wheel speed
    look_s: float = 0.5                  # looks closer together than this are not independent
    grace_s: float = 0.8                 # after the command changes the rover needs time
    start_s: float = 3.0                 # wheels that do not turn yet: real robots take up to 2 s to start (seen in real videos)
    min_speed: float = 0.03              # m/s, below this nothing can be said
    per_s_get_stuck: float = 0.01
    per_s_get_free: float = 0.03
    say_stuck: float = 0.95
    hold_s: float = 1.5                  # the chance must stay high this long
    blind_s: float = 2.0                 # no camera motion for this long: "cannot tell"


def _hill(x, m, s):
    return math.exp(-0.5 * ((x - m) / s) ** 2) / (s * 2.5066)


class StuckJudge:
    def __init__(self, cfg: StuckConfig = StuckConfig(), prior: float = 0.03):
        self.c, self.p = cfg, prior
        self.t = self.t_cmd = self.t_high = self.t_seen = None
        self.last_cmd = (0.0, 0.0)
        self.stuck = False
        self.pitch0 = None
        self.mean = [0.0, 0.0]

    def update(self, t: float, cmd_v: float, cmd_w: float = 0.0, wheel_v: Optional[float] = None, wheel_w: Optional[float] = None,
               motion: Optional[Motion] = None, pitch_deg: Optional[float] = None) -> Answer:
        """cmd: what the driver asks for (m/s, rad/s); wheel: what the wheels do, None = no sensor; pitch: tilt, nose up +, None = unknown"""
        c, b = self.c, self.c.half_track_m
        dt = 0.0 if self.t is None else min(max(t - self.t, 0.0), 0.5)
        self.t = t
        if self.t_seen is None:
            self.t_seen = t
        if self.t_cmd is None or abs(cmd_v - self.last_cmd[0]) + b * abs(cmd_w - self.last_cmd[1]) > 0.25 * (
                abs(self.last_cmd[0]) + b * abs(self.last_cmd[1])) + 0.02:
            self.t_cmd, self.last_cmd, self.pitch0 = t, (cmd_v, cmd_w), pitch_deg
        want = math.hypot(cmd_v, b * cmd_w)
        ok = motion is not None and motion.ok
        if ok:
            self.t_seen = t
        if want < c.min_speed:
            self.t_high = None
            return Answer(self.p, "stuck" if self.stuck else "standing", why="the wheels are not asked to turn")
        if t - self.t_cmd < c.grace_s:
            return self._say(t, "the command has just changed")
        self.p += dt * ((1 - self.p) * c.per_s_get_stuck - self.p * c.per_s_get_free)
        turn = b * abs(cmd_w) > 0.5 * abs(cmd_v)
        ref, sd_m, kind = (cmd_v, cmd_w), max(c.move_sd, c.cmd_only_sd), "wheels spin"
        note = "wheel speed unknown"
        if wheel_v is not None:
            ww = wheel_w if wheel_w is not None else cmd_w
            if math.hypot(wheel_v, b * ww) > c.min_speed:           # the wheels are the better ruler, also when they do something
                ref, sd_m, note = (wheel_v, ww), c.move_sd, ""       # else than the last command
                turn = b * abs(ww) > 0.5 * abs(wheel_v)
            elif t - self.t_cmd < c.start_s:
                return self._say(t, "the wheels have not started yet")
            else:
                kind, note = "wheels do not turn", "the wheels report no speed"
        if not ok:
            blind = t - self.t_seen
            if blind > c.blind_s:
                self.t_high = None
                return Answer(self.p, "cannot tell", why=f"the camera shows no motion I can use ({motion.why if motion else 'no camera'})")
            return self._say(t, "waiting for the camera")
        n2 = ref[0] ** 2 + (b * ref[1]) ** 2
        r = (ref[0] * motion.v + b * b * ref[1] * motion.yaw) / n2
        if kind == "wheels do not turn" or wheel_v is None:           # any motion, whichever way, speaks against stuck
            k = min(1.0, dt / c.smooth_s)                         # averaged, or a rover that shakes and rocks in its hole would "move"
            self.mean = [m + k * (x - m) for m, x in zip(self.mean, (motion.v, motion.yaw))]
            r = max(min(r, 0.35), math.hypot(self.mean[0], b * self.mean[1]) / math.sqrt(n2) - 0.05)
        s_r = motion.sigma_v / math.sqrt(n2)
        if turn:
            mm, sd_m = c.turn_mean, max(sd_m, c.turn_sd)
        else:
            mm = c.move_mean
        flat = c.outlier / 3.0
        l_move = _hill(r, mm, math.hypot(sd_m, s_r)) + (0.4 * (r > mm)) + flat         # faster than thought is moving too
        l_stuck = _hill(r, 0.0, math.hypot(c.stuck_sd, s_r)) + flat
        llr = max(-4.0, min(4.0, math.log(l_stuck / l_move)))
        if pitch_deg is not None and self.pitch0 is not None and r < 0.25 and abs(pitch_deg - self.pitch0) > 2.0:
            llr += 0.3                                           # it digs itself in: a small hint, never enough alone
        o = math.log(self.p / (1 - self.p)) + llr * dt / c.look_s
        self.p = 1 / (1 + math.exp(-max(-7.0, min(7.0, o))))
        return self._say(t, note, r, kind)

    def _say(self, t, note, r=None, kind=""):
        c = self.c
        if self.p >= c.say_stuck:
            self.t_high = self.t_high if self.t_high is not None else t
            if t - self.t_high >= c.hold_s:
                self.stuck = True
        else:
            self.t_high = None
            if self.p < 0.5:
                self.stuck = False
        st = "stuck" if self.stuck else "moving" if self.p < 0.2 else "unsure"
        return Answer(self.p, st, kind if st == "stuck" else "", note, r)
