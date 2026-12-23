"""How steep and how bumpy is the ground ahead? One camera cannot see it from one spot, but it can from two: while the rover drives its
last half metre, near things move more in the picture than far ones. Heights are measured above the plane the rover stands on."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional

import cv2
import numpy as np

from .camera_motion import follow, pick_points, rays


@dataclass
class Shape:
    ok: bool
    why: str = ""
    pts: Optional[np.ndarray] = None         # n x 3: right, ahead, up (m), seen from the LAST picture's place
    sig: Optional[np.ndarray] = None         # how unsure each height is (m)
    drive_m: float = 0.0

    _done: dict = field(default_factory=dict, repr=False)
    looks: Optional[list] = None             # (camera, first picture, last picture, T, Q) of every pair used

    def slope(self, x, y, half=0.5):
        """(angle ahead, angle to the right, unsure, height in m) of the ground round a spot, degrees against the rover's own plane,
        + = going up. A flat board is tilted in thought until the first picture, laid over it, looks like the last one.
        None when no tilt fits well. "unsure" is how far the board can be tilted before the pictures fit clearly worse, never under
        0.7 degrees: a dull or far spot gets a big number by itself."""
        if not self.ok:
            return None
        w = self.walk(x, y, half)
        return w[-1][2:] if w and abs(w[-1][1] - y) < 1e-6 else None

    def walk(self, x, y, half=0.5):
        """From the wheels out to (x, y), a patch every 0.35 m or less. Every patch starts from the one before: the ground does not jump.
        Ends where the ground is lost (hidden behind an edge, too plain). List of (right, ahead, tilt ahead, tilt right, unsure, height)."""
        if not self.ok:
            return []
        key = (round(float(x), 3), round(float(y), 3), half)
        if key not in self._done:
            self._done[key] = self._walk(x, y, half)
        return self._done[key]

    def _walk(self, x, y, half):
        n = max(1, int(np.ceil((y - 1.3) / .35)))
        out, last = [], None
        for yy in np.linspace(1.3, y, n + 1) if y > 1.35 else [y]:
            xx = x * yy / y
            q = _board(self.looks, xx, yy, half, last)
            if q is None:
                break
            if last is not None:                                 # the two patches must meet half way
                d = yy - last[1]
                jump = (last[5] + math.tan(math.radians(last[2])) * d / 2) - (q[3] - math.tan(math.radians(q[0])) * d / 2)
                if abs(jump) > .02 + .012 * yy:
                    break
            last = (xx, yy) + q
            out.append(last)
        return out


def _sample(cam, R, img, X):
    p = X @ R                                       # in the camera's axes
    z = np.maximum(p[:, 2], .05)
    u, v = cam.fx * p[:, 0] / z + cam.cx, cam.fy * p[:, 1] / z + cam.cy
    if cam.dist:
        q = cv2.projectPoints(np.c_[p[:, 0] / z, p[:, 1] / z, np.ones(len(p))], np.zeros(3), np.zeros(3), cam.K(), np.array(cam.dist))[0].reshape(-1, 2)
        u, v = q[:, 0], q[:, 1]
    h, w = img.shape
    inside = (p[:, 2] > .05) & (u > 1) & (v > 1) & (u < w - 2) & (v < h - 2)
    return cv2.remap(img, np.float32(u)[None], np.float32(v)[None], cv2.INTER_LINEAR)[0], inside


def _board(looks, x, y, half, last=None):
    cam = looks[0][0]
    H, R = cam.height_m, cam.rotation()
    ny = int(np.clip(2 * half * cam.fx * H / y ** 2 * 1.5, 14, 40))
    nx = int(np.clip(2 * half * cam.fx / y * .5, 30, 70))
    yy, xx = np.meshgrid(np.linspace(-half, half, ny), np.linspace(-half, half, nx), indexing="ij")
    xx, yy = xx.ravel(), yy.ravel()

    def like(z0, sy, sx):
        P = np.c_[x + xx, y + yy, z0 + sy * yy + sx * xx - H]
        a = _sample(cam, R, looks[0][2], P)
        return sum(one(a, _sample(cam, R, g0, P @ Q.T + T)) for _, g0, _, T, Q in looks) / len(looks)

    def one(aa, bb):
        (a, ia), (b, ib) = aa, bb
        k = ia & ib
        if k.mean() < .8:
            return -1.0
        a, b = np.where(k, a, a[k].mean()).reshape(ny, nx), np.where(k, b, b[k].mean()).reshape(ny, nx)
        a, b = a - cv2.blur(a, (nx // 4 * 2 + 1, ny // 3 * 2 + 1)), b - cv2.blur(b, (nx // 4 * 2 + 1, ny // 3 * 2 + 1))
        return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-6))
    # first the height alone, then height and tilt together, finer and finer
    ang = math.radians
    if last is None:                                             # the first patch lies at the rover's feet: about flat
        starts = [(z, math.tan(ang(d)), 0.0) for z in np.arange(-.10, .101, .02) for d in (-8, -4, 0, 4, 8)]
        step = np.array([.02, .05, .05])
    else:
        t0, side0, dy = last[2], math.tan(ang(last[3])), y - last[1]
        starts = [(last[5] + math.tan(ang(t0 + d / 2)) * dy + e, math.tan(ang(t0 + d)), side0) for d in (-10, -5, 0, 5, 10) for e in (-.015, 0, .015)]
        step = np.array([.01, .05, .05])
    best = max(((like(*q), *q) for q in starts), key=lambda q: q[0])
    while step[0] > .0009:
        c, moved = np.array(best[1:]), True
        for _ in range(4):
            for i in (0, 1, 2):
                for sgn in (-1, 1):
                    q = c.copy()
                    q[i] += sgn * step[i]
                    s = like(*q)
                    if s > best[0]:
                        best = (s, *q)
            for sgn in (-1, 1):                                  # height and tilt ahead pull at the same pixels: try them together
                for sg2 in (-1, 1):
                    q = c + (sgn * step[0], sg2 * step[1], 0)
                    s = like(*q)
                    if s > best[0]:
                        best = (s, *q)
            if np.allclose(best[1:], c):
                break
            c = np.array(best[1:])
        step = step / 2
    if best[0] < .45 or abs(best[2]) > .42 or abs(best[3]) > .42:
        return None
    tilt, side = math.degrees(math.atan(best[2])), math.degrees(math.atan(best[3]))
    worse = best[0] - (.01 + .15 * (1 - best[0]))
    un = .7
    for which in (0, 1):
        for d in (-12, -8, -5, -3, -2, -1, 1, 2, 3, 5, 8, 12):
            if abs(d) <= un:
                continue
            sy, sx = math.tan(ang(tilt + d * (1 - which))), math.tan(ang(side + d * which))
            if max(like(best[1] + z, sy, sx) for z in (np.arange(-.03, .031, .01) if which == 0 else (0.,))) > worse:
                un = abs(d)
    return tilt, side, float(un), float(best[1])


def _rot(w):
    return cv2.Rodrigues(np.asarray(w, np.float64))[0]


def measure(cam, pictures: List[np.ndarray], moved: Optional[float] = None) -> Shape:
    """Two pairs: the last picture with the first and with the third one."""
    a = _pair(cam, pictures, moved=moved)
    if not a.ok:
        return a
    if len(pictures) > 4:
        b = _pair(cam, pictures[2:])
        if b.ok:
            a.looks += b.looks
    return a


def _pair(cam, pictures: List[np.ndarray], near_m=(0.6, 1.6), min_drive=0.2, moved: Optional[float] = None) -> Shape:
    """pictures: taken while driving about 0.3 to 0.8 m straight ahead, 4 cm or less apart. moved: what the wheels say, only for a check."""
    if len(pictures) < 3:
        return Shape(False, "no pictures from driving")
    h, w = pictures[0].shape[:2]
    cam = cam.for_size(w, h)
    G = [cv2.cvtColor(p, cv2.COLOR_BGR2GRAY) if p.ndim == 3 else p for p in pictures]
    a = pick_points(G[0], 700, 6, 10, 0.004)
    lines = [int(np.clip(cam.world_to_pixel(0, y)[1], 0, h - 1)) for y in (7.0, 5.0, 4.1, 3.4, 2.8, 2.2, 1.6)]      # more of them where the
    k = 10                                                                                                           # dart may land
    for top, bot in zip(lines, lines[1:]):
        top, bot = max(0, top - 5), bot + 5
        for c in range(k):
            x0 = c * w // k
            q = cv2.goodFeaturesToTrack(G[0][top:bot, x0:(c + 1) * w // k], 30, .01, 4) if bot - top > 12 else None
            if q is not None:
                a = np.concatenate([a, q.reshape(-1, 2) + np.float32((x0, top))])
    b, keep = a, np.ones(len(a), bool)
    for g0, g1 in zip(G, G[1:]):
        _, b, ok = follow(g0, g1, b, win=25, levels=4, back_px=.8)
        keep &= ok
    a, b = a[keep], b[keep]
    if len(a) < 60:
        return Shape(False, "too few points to follow")
    # last look: straight from the first to the last picture, so that small errors do not add up
    lk = dict(winSize=(21, 21), maxLevel=0, criteria=(3, 40, .005), flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
    q, st, _ = cv2.calcOpticalFlowPyrLK(G[0], G[-1], np.float32(a).reshape(-1, 1, 2), np.float32(b).reshape(-1, 1, 2).copy(), None, **lk)
    q = q.reshape(-1, 2)
    fine = (st.ravel() == 1) & (np.linalg.norm(q - b, axis=1) < 1.5)
    b = np.where(fine[:, None], q, b)
    R = cam.rotation()
    ra, rb = rays(cam, a) @ R.T, rays(cam, b)
    down = ra[:, 2] < -0.02
    H = cam.height_m
    Xa = ra * (H / np.maximum(-ra[:, 2:3], .02))                   # on the plane, seen from the foot of the camera; z = -H
    near = down & (Xa[:, 1] > near_m[0]) & (Xa[:, 1] < near_m[1])
    if near.sum() < 15:
        return Shape(False, "too few points on the ground in front of the rover")
    f = cam.fx
    nb = rb @ R.T
    fa, fb = ra / np.linalg.norm(ra, axis=1, keepdims=True), nb / np.linalg.norm(nb, axis=1, keepdims=True)

    def res(p):
        T, Q = p[:3], _rot(p[3:])                                  # B's axes in A's: X_b = Q' (X_a - T)
        c = (Xa[near] - T) @ Q @ R
        r1 = (c[:, :2] / np.maximum(c[:, 2:3], .05) - rb[near, :2]) * f
        d = np.cross(np.broadcast_to(T / (np.linalg.norm(T) + 1e-9), fa.shape), fb @ Q.T)
        r2 = np.sum(d * fa, 1) / np.maximum(np.linalg.norm(d, axis=1), .02) * f * .7
        return np.concatenate([r1.ravel() / 4, r2, 100 * T[[0, 2]]])          # the near ground may be bumpy: weigh it softly
    best = None
    med = np.median(Xa[near, 1])
    for t0 in (.2, .4, .6, .8):
        p = np.array([0, t0, 0, 0, 0, 0.])
        lam = 1e-2
        r = res(p)
        cost = lambda r: np.sum(np.log1p((r / .8) ** 2))           # noqa: E731
        c0 = cost(r)
        for _ in range(25):
            J = np.stack([(res(p + 1e-5 * e) - r) / 1e-5 for e in np.eye(6)], 1)
            ww = 1 / (1 + (r / .8) ** 2)
            N = J.T @ (J * ww[:, None])
            step = np.linalg.solve(N + lam * np.diag(np.diag(N)) + 1e-9 * np.eye(6), -J.T @ (ww * r))
            r1 = res(p + step)
            c1 = cost(r1)
            if c1 < c0:
                done = c0 - c1 < 1e-5 * c0
                p, r, c0, lam = p + step, r1, c1, lam * .3
                if done:
                    break
            else:
                lam *= 5
        if best is None or c0 < best[0]:
            best = (c0, p, r)
    _, p, r = best
    T, Q = p[:3], _rot(p[3:])
    drive = float(T[1])
    err = 4 * 1.48 * float(np.median(np.abs(r[:2 * near.sum()])))
    if drive < min_drive or med <= 0:
        return Shape(False, f"the rover moved only {max(drive, 0):.2f} m between the pictures", drive_m=drive)
    if err > 12:
        return Shape(False, "the ground in front does not fit a flat plane", drive_m=drive)
    if moved is not None and abs(drive - moved) > .35 * max(moved, .1):
        return Shape(False, f"the camera says {drive:.2f} m, the wheels say {moved:.2f} m", drive_m=drive)
    # where do the two looks meet?
    d2 = fb @ Q.T
    aa, bb, cc = np.sum(fa * fa, 1), np.sum(fa * d2, 1), np.sum(d2 * d2, 1)
    d_, e_ = fa @ -T, d2 @ -T
    den = aa * cc - bb * bb
    s1, s2 = (bb * e_ - cc * d_) / np.maximum(den, 1e-12), (aa * e_ - bb * d_) / np.maximum(den, 1e-12)
    P1, P2 = fa * s1[:, None], T + d2 * s2[:, None]
    X = (P1 + P2) / 2
    gap = np.linalg.norm(P1 - P2, axis=1) / np.maximum(s1, .1) * f
    ang = np.sqrt(np.maximum(den, 1e-12))
    dist = np.maximum(s1, .1)
    sig = .25 / f * dist / ang * np.abs(fa[:, 2])                  # a quarter pixel along the line of sight, its upright part
    good = (s1 > .4) & (s2 > .2) & (gap < 1.6) & (X[:, 1] < 9) & (ang > .004)
    Xb = (X[good] - T) @ Q
    Xb[:, 2] += H
    Xb[:, 1] += 0
    return Shape(True, "", Xb, sig[good] + .002, drive, looks=[(cam, np.float32(G[0]), np.float32(G[-1]), T.copy(), Q.copy())])
