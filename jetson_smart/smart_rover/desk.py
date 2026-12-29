"""The desk test: only the USB camera, no rover, no launcher.   python3 -m smart_rover --help

Shows what the program sees and writes one picture a second into a folder. "Wheels" are pretended (--speed): the rover thinks its wheels turn."""
from __future__ import annotations

import argparse
import collections
import glob
import os
import time

import cv2
import numpy as np

import smart_rover  # noqa: F401
from grappstar.vision.target import CameraModel

from .anchor_spot import SpotFinder
from .camera_motion import MotionEye
from .draw import spot_picture
from .ground_shape import Shape, measure
from .stuck import StuckJudge

HERE = os.path.dirname(os.path.abspath(__file__))
LENS = os.path.normpath(os.path.join(HERE, "..", "..", "jetson", "calib", "intrinsics.json"))


LENS_NOTE = ""                      # filled when the lens file cannot be used: windows show it, the terminal gets it once


def camera(height, pitch, size):
    global LENS_NOTE
    import json
    try:
        with open(LENS) as f:
            d = json.load(f)
        c = CameraModel(d["fx"], d["fy"], d["cx"], d["cy"], height, pitch, dist=d.get("dist"), calib_size=tuple(d["calib_size"]))
        LENS_NOTE = ""
    except (OSError, KeyError, ValueError, TypeError):
        if not LENS_NOTE:
            LENS_NOTE = "no lens calibration: standard lens numbers, distances are rough"
            print("I find " + LENS_NOTE + " (file jetson/calib/intrinsics.json).", flush=True)
        c = CameraModel(861.1, 859.1, 641.3, 362.2, height, pitch, calib_size=(1280, 720))
    return c.for_size(*size)


def panel(img, lines, h=150):
    """text on a plain strip under the picture, so nothing in the picture is covered"""
    w = img.shape[1]
    strip = np.full((h, w, 3), 30, np.uint8)
    y = 34
    for text, col in lines:
        words, cur = text.split(), ""
        for word in words + [None]:
            if word is None or cv2.getTextSize(cur + " " + word, cv2.FONT_HERSHEY_SIMPLEX, .75, 2)[0][0] > w - 30:
                cv2.putText(strip, cur, (14, y), cv2.FONT_HERSHEY_SIMPLEX, .75, col, 2, cv2.LINE_AA)
                y, cur = y + 32, ""
            cur = (cur + " " + word).strip() if word else cur
    return np.vstack([img, strip])


WHITE, RED, GREEN, YELLOW = (240, 240, 240), (90, 90, 255), (120, 230, 120), (80, 220, 250)


KEEP = 600                                               # pictures of one run on the disk: the last ten minutes, about 400 MB. Without a limit two hours were 4.5 GB


class Folder:
    """Writes one picture after the other and takes away its own oldest ones. Pictures that were there before are never touched."""

    def __init__(self, path, keep=KEEP):
        self.path, self.keep, self.mine, self.told = path, keep, collections.deque(), False

    def add(self, name, img):
        f = os.path.join(self.path, name)
        cv2.imwrite(os.path.join(self.path, "newest.jpg"), img)
        if not cv2.imwrite(f, img):
            return
        self.mine.append(f)
        if len(self.mine) > self.keep:
            if not self.told:
                print(f"I keep only the last {self.keep // 60} minutes of pictures in {self.path}.", flush=True)
                self.told = True
            try:
                os.remove(self.mine.popleft())
            except OSError:
                pass


def frames(a):
    if a.pictures:
        for i, f in enumerate(sorted(glob.glob(os.path.join(a.pictures, "*.jpg")))):
            yield cv2.imread(f), i / a.fps
        return
    from .demo import number, open_one, why_none
    n = number(a.camera)
    cap, _ = open_one(a.camera if n is None else n)
    if cap is None:
        if n is None:
            raise SystemExit(f"I can't open {a.camera}. Look at its name.")
        word, lines = why_none(a.camera)
        raise SystemExit(f"{word}: camera {n} gives no picture. " + lines[0] + " " + lines[1])
    t0, bad = time.time(), 0
    while bad < 50:
        ok, img = cap.read()
        if ok:
            bad = 0
            yield img, time.time() - t0
        else:
            bad += 1
            time.sleep(.05)
    raise SystemExit("The camera went away. Is the USB plug still in? Then start me again.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m smart_rover", description=__doc__)
    p.add_argument("--camera", default="0", help="number or /dev/... of the camera")
    p.add_argument("--pictures", help="a folder of jpg pictures in place of the camera")
    p.add_argument("--fps", type=float, default=10, help="only with --pictures")
    p.add_argument("--height", type=float, default=.415, help="camera above the ground or table, m")
    p.add_argument("--pitch", type=float, default=10, help="camera looks down by this many degrees")
    p.add_argument("--speed", type=float, default=0.0, help="pretended wheel speed, m/s")
    p.add_argument("--slope", type=float, help="slope at the spot, measured with a phone, degrees")
    p.add_argument("--level", action="store_true", help="the rover itself stands level (else the slope from driving is not used)")
    p.add_argument("--stick", action="store_true", help="you have pushed a stick into the ground: it is soil")
    p.add_argument("--out", default="desk_pictures", help="folder for the pictures")
    p.add_argument("--show", action="store_true", help="also open a window")
    p.add_argument("--seconds", type=float, default=1e9)
    a = p.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    folder = Folder(a.out)
    eye = judge = finder = None
    last, look_t, S, m, used, way, drive = 0.0, -9.0, None, None, 0.0, 0.0, collections.deque(maxlen=40)
    took = []
    ans = None
    for img, t in frames(a):
        if t > a.seconds:
            break
        if eye is None:
            cam = camera(a.height, a.pitch, (img.shape[1], img.shape[0]))
            eye, judge, finder = MotionEye(cam), StuckJudge(), SpotFinder(cam)
        if t - used < .09 and used:
            continue
        c0 = time.time()
        dt, used = t - used, t
        m = eye.update(img, t)
        ans = judge.update(t, a.speed, 0.0, a.speed if a.speed else None, 0.0 if a.speed else None, m)
        took.append(time.time() - c0)
        way += m.v * dt if m.ok else 0.0
        if not drive or way - drive[-1][0] > .02 or way < drive[-1][0] - .1:
            drive.append((way, img))
        if t - look_t >= 1.0:
            look_t = t
            c0 = time.time()
            pics = [q for w, q in drive if way - .65 < w]
            shape = measure(cam, pics + [img], moved=None) if a.level and len(pics) > 4 else Shape(False, "drive half a metre first")
            S = finder.suggest(img, shape, 0.0 if a.level else None, 0.0 if a.level else None, a.slope, a.stick)
            spot_s = time.time() - c0
            out = panel(spot_picture(img, cam, S), [
                (f"camera moves {m.v:+.2f} m/s, turns {np.degrees(m.yaw):+.0f} deg/s" if m.ok else f"camera motion: {m.why}", WHITE),
                *([(LENS_NOTE, WHITE)] if LENS_NOTE else []),
                (f"stuck? {100 * ans.p:.0f} %  {ans.state} {ans.kind}  {ans.why}", RED if ans.state == "stuck" else WHITE),
                (S.text, GREEN if S.spot else YELLOW)], 190)
            folder.add(f"{t:08.1f}.jpg", out)
            print(f"{t:6.1f} s  motion {1000 * np.median(took):.0f} ms, spot {1000 * spot_s:.0f} ms | stuck {ans.p:.2f} {ans.state} | {S.text}", flush=True)
            if a.show:
                cv2.imshow("smart rover, desk test (q ends)", out)
        if a.show and cv2.waitKey(1) & 0xFF == ord("q"):
            break
    return ans, S


if __name__ == "__main__":
    main()
