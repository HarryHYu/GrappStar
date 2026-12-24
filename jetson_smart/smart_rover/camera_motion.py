"""How did the camera move between two pictures? Small points are followed (optical flow); the ground is taken as a flat plane at the
calibrated height, so the answer is in metres. One linear sum gives forward speed and the three turning speeds together:
a nodding camera is not mistaken for driving."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


@dataclass
class Motion:
    v: float = 0.0                 # forward, m/s
    yaw: float = 0.0               # turning left, rad/s
    pitch_rate: float = 0.0        # nose going UP, rad/s
    roll_rate: float = 0.0         # right side going down, rad/s
    sigma_v: float = 9.0           # how unsure v is, m/s
    sigma_pitch: float = 9.0       # rad/s
    ok: bool = False
    why: str = ""                  # when not ok
    n: int = 0                     # ground points that agree


def rays(cam, uv: np.ndarray) -> np.ndarray:
    """pixels (n, 2) to straight camera rays (x, y, 1)"""
    uv = np.asarray(uv, np.float64).reshape(-1, 1, 2)
    d = np.array(cam.dist, np.float64) if cam.dist else None
    p = cv2.undistortPoints(uv, cam.K(), d).reshape(-1, 2)
    return np.c_[p, np.ones(len(p))]


def follow(g0, g1, pts, win=21, levels=4, back_px=0.7):
    """Follow points from picture 0 to picture 1 and back again; keep those that come back."""
    lk = dict(winSize=(win, win), maxLevel=levels, criteria=(3, 30, 0.01))
    p0 = np.asarray(pts, np.float32).reshape(-1, 1, 2)
    p1, a, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None, **lk)
    q0, b, _ = cv2.calcOpticalFlowPyrLK(g1, g0, p1, None, **lk)
    h, w = g0.shape[:2]
    q = p1.reshape(-1, 2)
    good = ((a.ravel() == 1) & (b.ravel() == 1) & (np.linalg.norm((p0 - q0).reshape(-1, 2), axis=1) < back_px)
            & (q[:, 0] > 2) & (q[:, 1] > 2) & (q[:, 0] < w - 3) & (q[:, 1] < h - 3))
    return p0.reshape(-1, 2), q, good


def pick_points(g, n=320, rows=6, cols=8, q=0.01):
    """Good points spread over the whole picture: the best few of every box."""
    h, w = g.shape[:2]
    out = []
    for r in range(rows):
        for c in range(cols):
            y0, x0 = r * h // rows, c * w // cols
            p = cv2.goodFeaturesToTrack(g[y0:(r + 1) * h // rows, x0:(c + 1) * w // cols], n // (rows * cols), q, 6)
            if p is not None:
                out.append(p.reshape(-1, 2) + (x0, y0))
    return np.concatenate(out) if out else np.zeros((0, 2), np.float32)


def solve(cam, a, b, seed=0, lateral_sigma=0.01, low=0.0):
    """a, b: the same points in two pictures (pixels). Returns (x, cov, inliers on the ground, rms px) with x = forward m, sideways m,
    three small turns about the rover's axes (right, forward, up) in rad. Camera points are taken half way: good to second order.
    low: only points under this picture line (pixels), or more than 30 degrees down, count as ground. On a slope far trees slip under the
    calculated horizon and would pass for ground that does not move (found on real pictures, REAL_SLIP.md)."""
    ra, rb = rays(cam, a), rays(cam, b)
    m, d = (ra + rb) / 2, rb - ra
    R = cam.rotation()
    dz = m @ R[2]
    rho = np.where(dz < -0.02, -dz / cam.height_m, 0.0)          # 1 / distance on the flat ground; far away above the horizon
    ground = (dz < -0.02) & (((np.asarray(a)[:, 1] > low) | (dz < -0.5)) if low else True)
    use = ground | (dz >= -0.02)                                  # what lies between is neither surely near nor surely far
    whole, ra, rb, m, d, dz, rho, ground = use, ra[use], rb[use], m[use], d[use], dz[use], rho[use], ground[use]
    x, y = m[:, 0], m[:, 1]
    o = np.zeros_like(x)
    T = np.stack([np.stack([-rho, o, x * rho], 1), np.stack([o, -rho, y * rho], 1)], 1)           # picture speed for a moving camera
    W = np.stack([np.stack([x * y, -(1 + x * x), y], 1), np.stack([1 + y * y, -x * y, -x], 1)], 1)     # and for a turning one
    A = np.concatenate([T @ R.T[:, [1, 0]], W @ R.T], 2)          # n x 2 x 5: forward, right, turns about right / forward / up
    f = np.array([cam.fx, cam.fy])
    A, B = A * f[None, :, None], d[:, :2] * f
    prior = np.diag([0, 1 / lateral_sigma ** 2, 0, 0, 0]) * 0.25      # wheels hardly go sideways
    n = len(m)
    gi = np.flatnonzero(ground)
    if len(gi) < 12:
        return None
    rng = np.random.default_rng(seed)
    base = np.where(ground, 1.0, 0.35)
    best, bx = -1, None
    pick = rng.choice(gi, (80, 4))
    for s in pick:                                               # random fours: one wrong point cannot spoil the start
        As, Bs = A[s].reshape(-1, 5), B[s].reshape(-1)
        try:
            c = np.linalg.solve(As.T @ As + prior + 1e-6 * np.eye(5), As.T @ Bs)
        except np.linalg.LinAlgError:
            continue
        e = np.linalg.norm(A @ c - B, axis=1)
        sc = np.sum(base * np.exp(-(e / 1.2) ** 2))
        if sc > best:
            best, bx = sc, c
    if bx is None:
        return None
    for _ in range(8):
        e = np.linalg.norm(A @ bx - B, axis=1)
        w = base / (1 + (e / 0.6) ** 2) ** 2
        N = np.einsum("n,nij,nik->jk", w, A, A) + prior
        bx = np.linalg.solve(N, np.einsum("n,nij,ni->j", w, A, B))
    e = np.linalg.norm(A @ bx - B, axis=1)
    inl = (e < 1.5) & ground
    rms = float(np.sqrt(np.mean(e[inl] ** 2))) if inl.any() else 9.0
    cov = np.linalg.inv(N) * max(rms, 0.15) ** 2
    back = np.zeros(len(whole), bool)                             # the answer for all points that came in
    back[np.flatnonzero(whole)[inl]] = True
    return bx, cov, back, rms


class MotionEye:
    """Feed it pictures, it gives the motion since the last one it used."""

    def __init__(self, cam, width: int = 640, min_ground: int = 20, max_gap_s: float = 0.7, lowest: float = 0.667):
        """lowest: the ground is looked for only under this part of the picture, with more contrast and more points. 0 = everywhere, as before"""
        self.width, self.min_ground, self.max_gap = width, min_ground, max_gap_s
        self.cam0, self.cam, self.lowest = cam, None, lowest
        self.contrast = cv2.createCLAHE(3.0, (8, 8)) if lowest else None
        self.plain = None
        self.g = self.t = None
        self.track = None                # (points before, points now, on the ground and agreeing) of the last good look, for drawing

    def _small(self, img):
        h, w = img.shape[:2]
        if w > self.width:
            img = cv2.resize(img, (self.width, int(round(h * self.width / w))), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
        if self.cam is None:
            self.cam = self.cam0.for_size(g.shape[1], g.shape[0])
        return g

    def update(self, img: Optional[np.ndarray], t: float) -> Motion:
        if img is None:
            return Motion(why="no picture")
        g = self._small(img)
        plain0, self.plain, plain = self.plain, g, g              # the picture as it is: to judge light and life
        g = self.contrast.apply(g) if self.contrast is not None else g
        g0, t0, self.g, self.t = self.g, self.t, g, t
        if g0 is None or g0.shape != g.shape:
            return Motion(why="first picture")
        dt = t - t0
        if not 0 < dt <= self.max_gap:
            return Motion(why="gap in the video")
        if plain.std() < 6 or plain.mean() < 12:
            return Motion(why="too bright" if plain.mean() > 200 else "too dark or nothing to see")
        if float(np.mean(cv2.absdiff(plain0, plain))) < 0.02:
            return Motion(why="the picture is frozen")          # a living camera always has a little noise
        pts, line = pick_points(g0), self.lowest * g.shape[0]
        if self.lowest:
            more = pick_points(g0[int(line):], 240, 3, 8)
            pts = np.concatenate([pts[pts[:, 1] < line], more + np.float32([0, int(line)]) if len(more) else more])
        p, q, good = follow(g0, g, pts) if len(pts) else (pts, pts, np.zeros(0, bool))
        if good.sum() < 25:
            return Motion(why="too few points to follow")
        s = solve(self.cam, p[good], q[good], low=line)
        if s is None or s[2].sum() < self.min_ground:
            return Motion(why="too few points on the ground")
        x, cov, inl, _ = s
        dz = rays(self.cam, p[good]) @ self.cam.rotation()[2]
        ground_seen = ((dz < -0.02) & ((p[good][:, 1] > line) | (dz < -0.5) | (not self.lowest))).sum()
        if inl.sum() < 0.35 * ground_seen:
            return Motion(why="the points on the ground do not agree")
        self.track = (p[good], q[good], inl)
        sd = np.sqrt(np.diag(cov))
        return Motion(x[0] / dt, x[4] / dt, x[2] / dt, x[3] / dt, max(0.01, 1.5 * sd[0] / dt), max(0.002, 1.5 * sd[2] / dt), True, "",
                      int(inl.sum()))
