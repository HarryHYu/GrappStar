"""Can the webcam see that the rover came 1, 2 or 4 cm?   python3 -m smart_rover.sim.small_way [--grounds FOLDER] [--json F]

Two ways to look: add up the speed while it moves, or compare still pictures before and after. The rover stands a little crooked afterwards
(1 degree) and the pictures shake while it moves. Question at each try: did it come at least 2 of 4 cm?"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse
import glob
import json
import multiprocessing as mp

import cv2
import numpy as np

from ..camera_motion import MotionEye
from ..still import StillEye
from .scene import rover_camera
from .slip_clips import Clip


def one(a):
    seed, ground, cm = a
    cv2.setNumThreads(1)
    c, r, cam = Clip(seed, ground), np.random.default_rng(seed + 9), rover_camera(w=640, h=360)
    eye, still, way, y = MotionEye(cam), StillEye(cam), 0.0, 1.0
    p0, p1 = r.normal(0, .3, 3), r.normal(0, 1.0, 3)
    rest = lambda p, y: c.picture(y, *(p + r.normal(0, .03, 3)), t=0)          # noqa: E731
    still.remember([rest(p0, y) for _ in range(3)])
    eye.update(rest(p0, y), 0.0)
    for i in range(1, 11):                                                     # 1 s, 10 pictures
        f = i / 10
        m = eye.update(c.picture(y - cm / 100 * f, *(p0 + (p1 - p0) * f + r.normal(0, .4 if i < 10 else .03, 3)), t=f), f)
        way -= m.v * .1 if m.ok else 0
    s = still.way([rest(p1, y - cm / 100) for _ in range(3)])
    return cm, round(100 * way, 2), None if s is None else round(-100 * s, 2)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--grounds")
    p.add_argument("--n", type=int, default=40)
    p.add_argument("--json")
    a = p.parse_args()
    g = sorted(glob.glob(os.path.join(a.grounds, "*.jpg"))) if a.grounds else []
    with mp.Pool(4) as q:
        R = q.map(one, [(600000 + 10 * i + int(cm), g[i % len(g)] if g else None, cm) for i in range(a.n) for cm in (0, 1, 2, 4)], chunksize=4)
    T = {}
    for cm in (0, 1, 2, 4):
        for k, name in ((1, "added up"), (2, "still pictures")):
            v = np.array([x[k] for x in R if x[0] == cm and x[k] is not None])
            T[f"{cm} cm, {name}"] = {"tries": a.n, "blind": a.n - len(v), "says cm (middle)": round(float(np.median(v)), 2),
                                     "from": round(float(np.percentile(v, 5)), 2), "to": round(float(np.percentile(v, 95)), 2), "says 2 cm or more": int((v >= 2).sum())}
    for k, v in T.items():
        print(k, v)
    if a.json:
        json.dump(T, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
