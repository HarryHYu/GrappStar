"""THE EYE OF THE ALARM: speed over the ground from one webcam that looks down beside or in front of the wheels.

It is the project's own eye (smart_rover/camera_motion.py: optical flow, the ground as a flat plane), set for a camera that looks down,
with its answer averaged over one second.

    alarm = Alarm(height_m=0.20, tilt_deg=60)              # how high the lens is, how far down it looks (90 = straight down)
    state = alarm.update(picture, t, wheel)                # wheel: m/s at the rim, counted. -> "ok", "warning", "stop" or "blind"

It says "blind" rather than guess. Tried on made and on recorded pictures (eye_test.py, fomo_eye.py); never on our rover or webcam."""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "jetson")]
import stuck_alarm as A  # noqa: E402
from smart_rover.camera_motion import Motion, MotionEye  # noqa: E402
from grappstar.vision.target import CameraModel  # noqa: E402


def webcam(width: int, height: int, height_m: float, tilt_deg: float, hfov_deg: float = 60.0) -> CameraModel:
    """an uncalibrated webcam, from its field of view. A calibrated one: give eye() that CameraModel instead"""
    f = width / 2 / math.tan(math.radians(hfov_deg) / 2)
    return CameraModel(f, f, width / 2, height / 2, height_m, tilt_deg, calib_size=(width, height))


class Steady:
    """The answer over the last second. A camera that looks down cannot tell a small nod from a step forward in one pair of pictures;
    over a second the nods cancel (they go back), the way does not. Blind when too few pictures of that second could be used."""

    def __init__(self, eye, window_s: float = 1.0, share: float = .4):
        self.eye, self.window, self.share, self.q, self.raw = eye, window_s, share, [], Motion()

    def update(self, img, t: float) -> Motion:
        m = self.raw = self.eye.update(img, t)              # raw: this pair of pictures alone (the ruler test adds these up)
        self.q = [x for x in self.q if x[0] > t - self.window] + [(t, m.ok, float(m.v) if m.ok else 0.0)]
        good = [v for _, ok, v in self.q if ok]
        if len(good) < max(3, self.share * len(self.q)):
            return Motion(why=m.why or "too few good pictures in the last second")
        v = sum(good) / len(good)
        return Motion(v, 0.0, sigma_v=max(.005, float(np.std(good)) / math.sqrt(len(good))), ok=True, n=len(good))


def eye(height_m: float = .20, tilt_deg: float = 60.0, hfov_deg: float = 60.0, width: int = 640, cam: CameraModel | None = None) -> Steady:
    cam = cam or webcam(width, width * 3 // 4, height_m, tilt_deg, hfov_deg)
    return Steady(MotionEye(cam, width=width, lowest=0))        # lowest=0: it looks down, the whole picture is ground


class Alarm:
    """the eye and the simple rule together. Feed it every picture; it looks at its numbers ten times a second"""

    def __init__(self, height_m: float = .20, tilt_deg: float = 60.0, hfov_deg: float = 60.0, cam: CameraModel | None = None):
        self.eye = eye(height_m, tilt_deg, hfov_deg, cam=cam)
        self.f, self.held, self.next, self.state = A.Features(1), 0, None, "ok"

    def update(self, img, t: float, wheel: float, current: float = 1.0) -> str:
        m = self.eye.update(img, t)
        self.next = t if self.next is None else self.next
        while t >= self.next - 1e-9:
            one = lambda x: np.array([x], float)
            F = self.f.step(one(current), one(max(0.0, wheel)), one(m.v if m.ok else np.nan), one(np.nan), one(max(0.0, wheel)))
            s = int(A.simple_rule(F)[0])
            self.held = self.held + 1 if s else 0
            self.state = "blind" if not m.ok and wheel > .02 else ("ok", "warning", "stop")[s if self.held >= 3 else 0]
            self.next += .1
        return self.state
