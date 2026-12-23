"""Does "am I stuck?" work with the webcam alone?   python3 -m smart_rover.sim.slip_clips [--grounds FOLDER] [--json F]

Short made-up videos: a camera drives over a flat ground, the wheels are told a speed, and a part of it is lost: 0, 30, 60, 80 or 100 % slip.
Calm, with shake, with dust, or both. "Very bad": strong shake, thick dust, dim light, camera height and tilt typed in wrong, and a stuck rover that
rocks in its hole. No wheel sensor. The ground: drawn, or real photos of ground (tools/ground_photos.py)."""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse
import glob
import json
import multiprocessing as mp
import sys

import cv2
import numpy as np

from ..camera_motion import MotionEye
from ..stuck import StuckJudge
from .scene import ground_picture, rover_camera

CELL = .004                                      # m of ground for one texture point
SLIPS, AIR = (0, 30, 60, 80, 100), ("calm", "shake", "dust", "shake and dust", "very bad")


def endless(t):
    """fade the edges into each other, so that tiles show no seam"""
    for ax in (0, 1):
        t = np.moveaxis(t, ax, 0).astype(np.float32)
        m = len(t) // 5
        f = np.linspace(0, 1, m)[:, None, None]
        t = np.moveaxis(np.concatenate([t[:m] * f + t[-m:] * (1 - f), t[m:-m]]), 0, ax)
    return np.clip(t, 0, 255).astype(np.uint8)


class Clip:
    """Pictures of a flat ground, quickly: one flat map laid under the real camera model."""

    def __init__(self, seed, ground=None, w=640, h=360):
        self.r = r = np.random.default_rng(seed)
        if ground is None:
            kind = ("grass", "soil", "sand", "paving", "hard")[seed % 5]
            t = ground_picture(kind, 1200, 1000, seed)[:600, :600]
        else:
            t = cv2.imread(ground)
            t = cv2.resize(t, None, fx=250 / t.shape[0], fy=250 / t.shape[0], interpolation=cv2.INTER_AREA if t.shape[0] > 250 else cv2.INTER_CUBIC)
        t = endless(t)
        self.map = np.tile(t, (2500 // t.shape[0] + 1, 1500 // t.shape[1] + 1, 1))[:2500, :1500]
        big = cv2.resize(r.normal(0, 1, (25, 15)).astype(np.float32), (1500, 2500), interpolation=cv2.INTER_CUBIC)       # light and dark places
        self.map = np.clip(self.map * (1 + .10 * big[..., None]), 0, 255).astype(np.uint8)
        self.w, self.h, self.cam = w, h, rover_camera(w=2 * w, h=2 * h)
        n = cv2.resize(r.normal(0, 1, (30, 60)).astype(np.float32), (4 * w, 2 * h), interpolation=cv2.INTER_CUBIC)
        self.sky = np.clip(np.stack([130 + 35 * n, 140 + 35 * n, 125 + 35 * n], 2), 0, 255).astype(np.uint8)
        self.grain = r.normal(0, 1, (h + 64, w + 64, 3)).astype(np.float32)
        self.blobs = [[r.uniform(0, w), r.uniform(0, h), r.uniform(20, 90), r.uniform(-120, 120), r.uniform(-60, 30)] for _ in range(7)]

    def picture(self, y, pitch=0., roll=0., yaw=0., dust=0., noise=3., t=0.):
        d = dict(self.cam.__dict__)
        d.update(pitch_deg=self.cam.pitch_deg - pitch, roll_deg=roll, yaw_deg=-yaw)
        c = type(self.cam)(**d)
        R, K, hh = c.rotation(), c.K(), c.height_m
        # map point (j, i) -> ground x, ahead -> picture
        M = np.array([[CELL, 0, -750 * CELL], [0, -CELL, 2500 * CELL - (y % 1e9)], [0, 0, 1.]])
        P = K @ R.T @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, -hh]])
        size = (2 * self.w, 2 * self.h)
        g = cv2.warpPerspective(self.map, P @ M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        hz = int(np.clip(c.horizon_v() + 14, 0, size[1]))
        s0 = int(np.clip(self.w - yaw * 15, 0, 2 * self.w))
        g[:hz] = self.sky[2 * self.h - hz - 10:2 * self.h - 10, s0:s0 + size[0]] if hz + 10 < 2 * self.h else 128
        f = cv2.resize(g, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32)
        if dust:
            a = np.zeros((self.h // 8, self.w // 8), np.float32)
            for x, yy, rad, vx, vy in self.blobs:
                cv2.circle(a, (int(((x + vx * t) % (self.w + 200) - 100) / 8), int(((yy + vy * t) % (self.h + 200) - 100) / 8)), int(rad / 8) + 1, 1.0, -1)
            a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 4), (self.w, self.h))[..., None] * .75 * dust
            f = f * (1 - .25 * dust - a * .75) + np.float32([150, 175, 190]) * (.25 * dust + a * .75)
            for _ in range(int(25 * dust)):                                             # crumbs that fly past the lens
                p = (int(self.r.integers(self.w)), int(self.r.integers(self.h)))
                cv2.line(f, p, (p[0] + int(self.r.integers(-12, 13)), p[1] + int(self.r.integers(-12, 13))), (60, 80, 100), int(self.r.integers(1, 4)))
        i, j = self.r.integers(0, 64, 2)                                                # camera noise: one big sheet, each time laid on differently
        return np.clip(f + noise * self.grain[i:i + self.h, j:j + self.w], 0, 255).astype(np.uint8)


def one(a):
    seed, ground, slip, air, long_s, hz = a
    cv2.setNumThreads(1)
    k, r = Clip(seed, ground), np.random.default_rng(seed + 5000)
    v = float(r.uniform(.10, .35))
    true_v = v * float(r.uniform(.85, 1.15)) * (1 - slip / 100)                         # a motor never does exactly what it is told
    sh = (float(r.uniform(.3, .8)) if "shake" in air else .04)
    du = (float(r.uniform(.5, 1.)) if "dust" in air else 0.)
    noise, rock, cam = 3., 0., rover_camera(w=640, h=360)
    if air == "very bad":
        sh, du, noise, rock = float(r.uniform(1., 2.)), float(r.uniform(1., 1.25)), float(r.uniform(8, 14)), float(r.uniform(.003, .012))
        cam.height_m *= float(r.uniform(.8, 1.25))
        cam.pitch_deg += float(r.uniform(-4, 4))
    eye, j, y, seen, ever, blind, st = MotionEye(cam), StuckJudge(), 0.0, [], None, 0, None
    for i in range(int(long_s * hz)):
        t = i / hz
        y += true_v / hz * min(1, t / .5)
        yy = y + (rock * np.sin(6 * t) if slip == 100 else 0)
        m = eye.update(k.picture(yy, *(r.normal(0, sh, 3) * (1, .7, 1)), dust=du, t=t, noise=noise), t)
        st = j.update(t, v, 0.0, None, None, m)
        if m.ok and t > 1:
            seen.append(m.v / v)
        blind += not m.ok and i > 0
        if st.state == "stuck" and ever is None:
            ever = t
    return {"seed": seed, "ground": os.path.basename(ground) if ground else "drawn", "slip": slip, "air": air, "speed": round(v, 3), "end": st.state, "p": round(st.p, 3),
            "stuck_at_s": ever, "seen": round(float(np.median(seen)), 3) if seen else None, "blind": blind}


def dig(a):
    """one clip in which the rover digs itself in: the slip grows from a little to everything. Webcam alone."""
    from ..early import DigInWatch
    seed, ground, grow, air = a
    cv2.setNumThreads(1)
    k, r = Clip(seed, ground), np.random.default_rng(seed + 5000)
    v, base, T0, hz = float(r.uniform(.15, .30)), float(r.uniform(0, .35)), float(r.uniform(4.5, 6)), 10
    sh, du, scale = (float(r.uniform(.3, .8)) if "shake" in air else .04), (float(r.uniform(.5, 1.)) if "dust" in air else 0.), float(r.uniform(.85, 1.15))
    eye, w, j, y, warn, stuck, stop = MotionEye(rover_camera(w=640, h=360)), DigInWatch(), StuckJudge(), 0.0, None, None, None
    for i in range(int((T0 + grow + 4.5) * hz)):
        t = i / hz
        d = min(1.0, max(0.0, (t - T0) / grow))
        y += v * scale * (1 - base) * (1 - d) / hz * min(1, t / .5)
        m = eye.update(k.picture(y, *(r.normal(0, sh, 3) * (1, .7, 1)), dust=du, t=t), t)
        if w.update(t, v, 0.0, m).warn and warn is None:
            warn = t
        if j.update(t, v, 0.0, None, None, m).state == "stuck" and stuck is None:
            stuck = t
        if d > .95 and stop is None:
            stop = t
    return {"grow": round(grow, 1), "air": air, "warn before stop": None if warn is None else round(stop - warn, 1), "too early": warn is not None and warn < T0,
            "stuck after stop": None if stuck is None else round(stuck - stop, 1)}


def table(R):
    out = []
    for air in AIR + ("all",):
        for s in SLIPS:
            q = [x for x in R if x["slip"] == s and air in (x["air"], "all")]
            if q:
                n = {w: sum(x["end"] == w for x in q) for w in ("moving", "unsure", "stuck", "cannot tell")}
                e = [x["seen"] for x in q if x["seen"] is not None]
                out.append({"air": air, "slip": s, "clips": len(q), **n, "ever said stuck": sum(x["stuck_at_s"] is not None for x in q),
                            "seen speed / told speed": round(float(np.median(e)), 2) if e else None})
    return out


def show(T):
    print(f"{'':16s}{'slip':>5s}{'clips':>7s}{'moving':>8s}{'unsure':>8s}{'stuck':>7s}{'cannot tell':>13s}{'ever stuck':>12s}{'seen/told':>11s}")
    for q in T:
        print(f"{q['air']:16s}{q['slip']:4d}%{q['clips']:7d}{q['moving']:8d}{q['unsure']:8d}{q['stuck']:7d}{q['cannot tell']:13d}{q['ever said stuck']:12d}{q['seen speed / told speed'] or 0:11.2f}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--grounds", help="folder with square photos of ground (else drawn ones)")
    p.add_argument("--n", type=int, default=20, help="grounds")
    p.add_argument("--first", type=int, default=0)
    p.add_argument("--seconds", type=float, default=7)
    p.add_argument("--json")
    p.add_argument("--dig", action="store_true", help="clips in which the rover slowly digs itself in, for the early warning")
    a = p.parse_args()
    g = sorted(glob.glob(os.path.join(a.grounds, "*.jpg"))) if a.grounds else []
    if a.dig:
        J = [(a.first + i, g[i % len(g)] if g else None, (1.5, 3, 5, 7)[i % 4], AIR[i // 4 % 4]) for i in range(a.n)]
        with mp.Pool(4) as q:
            R = q.map(dig, J, chunksize=1)
        T = {}
        for w in (1.5, 3, 5, 7):
            q = [x for x in R if x["grow"] == w]
            v = [x["warn before stop"] if x["warn before stop"] is not None else -9 for x in q]
            T[f"slip grows in {w} s"] = {"clips": len(q), "warned before the stop": sum(x > 0 for x in v), "at least 2 s before": sum(x >= 2 for x in v),
                                         "median s before": float(np.median(v)), "warned before the digging began": sum(x["too early"] for x in q),
                                         "STUCK said": sum(x["stuck after stop"] is not None for x in q)}
        print(json.dumps(T, indent=1))
        if a.json:
            json.dump({"table": T, "rows": R}, open(a.json, "w"), indent=1)
        return
    J = [(a.first + 100 * i + 10 * k + m, g[i % len(g)] if g else None, s, air, a.seconds, 10) for i in range(a.n) for k, s in enumerate(SLIPS) for m, air in enumerate(AIR)]
    with mp.Pool(4) as q:
        R = []
        for i, x in enumerate(q.imap_unordered(one, J, chunksize=2)):
            R.append(x)
            if i % 50 == 49:
                print(f"{i + 1} of {len(J)} clips", file=sys.stderr, flush=True)
    T = table(R)
    show(T)
    if a.json:
        json.dump({"table": T, "rows": R}, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
