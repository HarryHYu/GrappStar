"""Draws gardens for the rover camera: a height map of the ground (slope, bumps, stones, roots) seen by the real camera model.
Everything is computer made, so the truth is known everywhere: what lies where, how high, how steep."""
from __future__ import annotations

import math

import cv2
import numpy as np

import smart_rover  # noqa: F401  (finds jetson/grappstar)
from grappstar.sim.terrain_textures import texture
from grappstar.vision.target import CameraModel

RES = 0.01                      # m per cell of the ground map
X0, X1, Y0, Y1 = -5.0, 5.0, -1.0, 11.0
KINDS = {"grass": "vegetation", "soil": "loose_soil", "sand": "sand_dust", "paving": "hard_ground", "hard": "hard_ground", "rock": "bedrock"}


def ground_picture(kind, H, W, seed):
    """the texture of the flight simulator, made finer (it was drawn for a camera close to the ground); paving is turned grey"""
    k = {"grass": 4, "soil": 4, "paving": 2, "hard": 2}.get(kind, 1)
    t = texture(KINDS[kind], H // 2, W // 2 if k > 1 else W, seed=seed, lighting=False) if k > 1 else texture(KINDS[kind], H, W, seed=seed, lighting=False)
    if k > 1:
        t = cv2.resize(t, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
        for ax in (0, 1):                                            # fade the edges into each other, so that tiles show no seam
            t = np.moveaxis(t, ax, 0).astype(np.float32)
            m = len(t) // 5
            f = np.linspace(0, 1, m)[:, None, None]
            t = np.moveaxis(np.concatenate([t[:m] * f + t[-m:] * (1 - f), t[m:-m]]), 0, ax)
        t = np.clip(t, 0, 255).astype(np.uint8)
        t = np.tile(t, (H // t.shape[0] + 1, W // t.shape[1] + 1, 1))[:H, :W]
    if kind == "paving":
        g = t.mean(2, keepdims=True)
        t = np.clip(g + .12 * (t - g) + 25, 0, 255).astype(np.uint8)
    return t.copy()


def rover_camera(height=0.415, pitch=10.0, w=1280, h=720):
    """the real camera's lens (jetson/calib/intrinsics.json, without its small bend) where the launcher's drawing puts it"""
    return CameraModel(861.1, 859.1, 641.3, 362.2, height, pitch, calib_size=(1280, 720)).for_size(w, h)


class Scene:
    def __init__(self, seed=0, kind="grass", slope_deg=0.0, slope_dir_deg=0.0, slope_from=1.0, bumps_m=0.005, stones=6, roots=0, other=None):
        """slope: the ground tilts from slope_from metres on; slope_dir 0 = going up ahead, 90 = up to the right.
        other = (kind, x, y, half_x, half_y): a patch of something else."""
        r = self.rng = np.random.default_rng(seed)
        self.kind, self.seed, self.other = kind, seed, other
        self.H, self.W = int((Y1 - Y0) / RES), int((X1 - X0) / RES)
        y, x = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        x, y = X0 + (x + .5) * RES, Y0 + (y + .5) * RES
        s, a = math.tan(math.radians(slope_deg)), math.radians(slope_dir_deg)
        f = np.maximum(0, y - slope_from)
        f = np.where(f < .3, f * f / .6, f - .15)                     # soft bend
        z = s * math.cos(a) * f + s * math.sin(a) * x * np.clip((y - slope_from) / .3, 0, 1)
        self.plane = z.copy()
        self.slope_deg, self.slope_from = slope_deg, slope_from
        for cells, k in ((24, .7), (80, .3)):
            n = r.normal(0, 1, (self.H // cells + 3, self.W // cells + 3)).astype(np.float32)
            z += k * bumps_m * cv2.resize(n, (self.W, self.H), interpolation=cv2.INTER_CUBIC)
        self.tex = ground_picture(kind, self.H, self.W, seed)
        self.ground = np.full((self.H, self.W), kind, "U6")
        if other:
            k, ox, oy, hx, hy = other
            wob = .08 * cv2.resize(r.normal(0, 1, (self.H // 40, self.W // 40)).astype(np.float32), (self.W, self.H), interpolation=cv2.INTER_CUBIC)
            m = np.maximum(np.abs(x - ox) / hx, np.abs(y - oy) / hy) + wob < 1
            self.tex[m] = ground_picture(k, self.H, self.W, seed + 7)[m]
            self.ground[m] = k
        self.obstacle = np.zeros((self.H, self.W), bool)
        self.items = []
        for _ in range(stones):
            self.add_stone(r.uniform(-1.6, 1.6), r.uniform(1.3, 5.6), r.uniform(.03, .10), z)
        for _ in range(roots):
            self.add_root(z)
        self.z = z
        gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / (8 * RES), cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / (8 * RES)
        L = np.array([r.uniform(-.6, .6), r.uniform(-.4, .5), 1.0])
        L /= np.linalg.norm(L)
        shade = (-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(1 + gx * gx + gy * gy)
        self.img = np.clip(self.tex * np.clip(.35 + .75 * shade, .15, 1.3)[..., None], 0, 255).astype(np.uint8)
        # a soft shadow on the side away from the sun
        d = (int(-L[0] * 9), int(-L[1] * 9))
        sh = cv2.GaussianBlur(cv2.warpAffine(self.obstacle.astype(np.float32), np.float32([[1, 0, d[0]], [0, 1, d[1]]]), (self.W, self.H)), (0, 0), 2)
        self.img = (self.img * (1 - .45 * np.where(self.obstacle, 0, sh))[..., None]).astype(np.uint8)
        # a far background with bushes: nothing in it is near
        n = cv2.resize(r.normal(0, 1, (30, 240)).astype(np.float32), (3600, 600), interpolation=cv2.INTER_CUBIC)
        n2 = cv2.resize(r.normal(0, 1, (120, 900)).astype(np.float32), (3600, 600), interpolation=cv2.INTER_CUBIC)
        edge = 330 + 60 * cv2.resize(r.normal(0, 1, (1, 60)).astype(np.float32), (3600, 1), interpolation=cv2.INTER_CUBIC)
        v = np.arange(600, dtype=np.float32)[:, None]
        sky = np.stack([235 - .05 * v + 4 * n, 215 - .02 * v + 4 * n, 200 + .02 * v + 4 * n], 2)
        bush = np.stack([45 + 12 * n + 14 * n2, 85 + 18 * n + 20 * n2, 60 + 14 * n + 16 * n2], 2)
        self.far = np.clip(np.where((v > edge)[..., None], bush, sky), 0, 255).astype(np.uint8)
        self.xy = (x, y)

    def _box(self, x, y, R):
        i0, i1 = (int(max(0, (y - R - Y0) / RES)), int(min(self.H, (y + R - Y0) / RES)))
        j0, j1 = (int(max(0, (x - R - X0) / RES)), int(min(self.W, (x + R - X0) / RES)))
        yy, xx = np.mgrid[i0:i1, j0:j1]
        return (slice(i0, i1), slice(j0, j1)), X0 + (xx + .5) * RES - x, Y0 + (yy + .5) * RES - y

    def add_stone(self, x, y, R, z):
        r = self.rng
        s, dx, dy = self._box(x, y, R * 1.5)
        a = r.uniform(0, np.pi)
        u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        q = 1 - (u / R) ** 2 - (v / (R * r.uniform(.6, 1))) ** 2
        m = q > 0
        z[s] = np.where(m, z[s] + r.uniform(.45, .8) * R * np.sqrt(np.maximum(q, 0)), z[s])
        g = r.uniform(95, 190)
        tex = g + 10 * r.normal(0, 1, m.shape)
        self.tex[s][m] = np.clip(np.stack([tex * .95, tex * .98, tex], 2), 0, 255)[m].astype(np.uint8)
        self.obstacle[s] |= m
        self.items.append(("stone", x, y, R))

    def add_root(self, z):
        r = self.rng
        x, y, a, w = r.uniform(-1, 1), r.uniform(1.5, 4.5), r.uniform(-.7, .7) + (np.pi if r.random() < .5 else 0), r.uniform(.012, .025)
        self.items.append(("root", x, y, w))
        c = r.uniform(.7, 1.2)
        for _ in range(60):
            s, dx, dy = self._box(x, y, w * 1.5)
            q = 1 - (dx * dx + dy * dy) / w ** 2
            m = q > 0
            if m.size and m.any():
                base = cv2.GaussianBlur(self.plane[s], (0, 0), 1)
                z[s] = np.where(m, np.maximum(z[s], base + w * np.sqrt(np.maximum(q, 0))), z[s])
                self.tex[s][m] = np.clip(np.array([45, 70, 100]) * c + r.normal(0, 6, (int(m.sum()), 1)), 0, 255).astype(np.uint8)
                self.obstacle[s] |= m
            x, y, a = x + .02 * np.cos(a), y + .02 * np.sin(a), a + r.normal(0, .12)

    def view(self, cam, x=0.0, y=0.0, yaw_deg=0.0, pitch_add=0.0, roll_add=0.0, noise=2.0, blur=0.0, light=1.0, seed=0):
        """Picture from the rover standing at x, y, turned yaw (left +), nose raised by pitch_add. The rover stands on the flat part."""
        w, h = cam.calib_size
        k = 2 if w > 700 else 1
        c = cam.for_size(w // k, h // k)
        d = dict(c.__dict__)
        d.update(pitch_deg=c.pitch_deg - pitch_add, roll_deg=c.roll_deg + roll_add, yaw_deg=c.yaw_deg - yaw_deg)
        c = CameraModel(**d)
        vv, uu = np.mgrid[0:h // k, 0:w // k]
        rr = np.stack([(uu - c.cx) / c.fx, (vv - c.cy) / c.fy, np.ones_like(uu, float)], -1) @ c.rotation().T
        rr = rr.astype(np.float32).reshape(-1, 3)
        nxy = np.linalg.norm(rr[:, :2], axis=1)
        sl = rr / nxy[:, None]
        t = np.full(len(rr), np.nan, np.float32)
        z0 = np.float32(cam.height_m)
        if not hasattr(self, "zlim"):
            self.zlim = float(self.z.min()) - .005, float(self.z.max()) + .005
        lo, hi = self.zlim                                       # between these two heights the ray can meet the ground
        live = np.flatnonzero((sl[:, 2] < -.02) | ((sl[:, 2] < .35) & (hi > z0 - .3)))
        dz = sl[live, 2]
        far_ = np.full(len(live), 11.5, np.float32)
        with np.errstate(divide="ignore", invalid="ignore"):
            s0 = np.where(dz < 0, np.maximum(.25, (z0 - hi) / -dz), .25).astype(np.float32)
            s1 = np.where(dz < 0, np.minimum(far_, (z0 - lo) / -dz + .02), far_).astype(np.float32)
        k_ = s1 > s0
        live, s0, s1 = live[k_], s0[k_], s1[k_]
        n = int(np.clip(40 + 260 * (hi - lo), 48, 130))
        prev = s0.copy()
        for i in range(1, n + 1):
            u = i / n
            s = s0 + (s1 - s0) * (u if hi < .25 else u * u)
            under = z0 + s * sl[live, 2] < self._z(x + s * sl[live, 0], y + s * sl[live, 1])
            if under.any():
                j = live[under]
                a, b = prev[under], s[under]
                for _ in range(6):
                    m = (a + b) / 2
                    q = z0 + m * sl[j, 2] < self._z(x + m * sl[j, 0], y + m * sl[j, 1])
                    a, b = np.where(q, a, m), np.where(q, m, b)
                t[j] = (a + b) / 2
                o = ~under
                live, s0, s1, s = live[o], s0[o], s1[o], s[o]
            prev = s
        hit = ~np.isnan(t)
        out = np.zeros((len(rr), 3), np.uint8)
        px, py = x + t * sl[:, 0], y + t * sl[:, 1]
        mu, mv = (px - X0) / RES - .5, (py - Y0) / RES - .5
        mu, mv, hh = np.nan_to_num(mu).astype(np.float32), np.nan_to_num(mv).astype(np.float32), hit.reshape(h // k, w // k)
        mu, mv = mu.reshape(hh.shape), mv.reshape(hh.shape)
        # a pixel far away covers a long thin strip of ground: average over it, as a real camera does
        if not hasattr(self, "levels"):
            self.levels = [(sy, cv2.GaussianBlur(self.img.astype(np.float32), (0, 0), sigmaX=max(.3, sy / 7), sigmaY=max(.3, sy))) for sy in (.3, 1, 2, 4, 8, 16)]
        dist = np.nan_to_num(t, nan=9.).reshape(hh.shape)
        want = .4 * dist ** 2 / (cam.height_m * c.fy) / RES                              # half a pixel's strip, in cells
        g = np.zeros(hh.shape + (3,), np.float32)
        lv = np.interp(np.log(np.maximum(want, .3)), [math.log(q[0]) for q in self.levels], np.arange(len(self.levels)))
        for i, (_, im_) in enumerate(self.levels):
            wt = np.clip(1 - np.abs(lv - i), 0, 1).astype(np.float32)
            if wt.any():
                g += wt[..., None] * cv2.remap(im_, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        az = np.arctan2(sl[:, 0], sl[:, 1]).reshape(hh.shape)
        el = np.arcsin(rr[:, 2] / np.linalg.norm(rr, axis=1)).reshape(hh.shape)
        fu, fv = (1800 + az * 1100).astype(np.float32), np.clip(400 - el * 1100, 0, 599).astype(np.float32)
        far = cv2.remap(self.far, fu, fv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        im = np.where(hh[..., None], g, far) * light
        if k > 1:
            im = cv2.resize(im.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
        if blur > 0:
            im = cv2.GaussianBlur(im, (0, 0), blur)
        n = np.random.default_rng(seed).normal(0, noise, im.shape) if noise else 0
        self.last_hit = (px.reshape(hh.shape), py.reshape(hh.shape), hh)
        return np.clip(im + n, 0, 255).astype(np.uint8)

    def _z(self, x, y):
        j = np.clip(((x - X0) / RES), 0, self.W - 1).astype(np.int32)
        i = np.clip(((y - Y0) / RES), 0, self.H - 1).astype(np.int32)
        return self.z[i, j]

    def truth(self, x, y, half_w, half_l):
        """What really lies under a spot: share of soil or grass, obstacle cells, steepest slope"""
        X, Y = self.xy
        m = (np.abs(X - x) < half_w) & (np.abs(Y - y) < half_l)
        good = np.isin(self.ground[m], ("grass", "soil"))
        return {"good_ground": float(good.mean()), "obstacles": int(self.obstacle[m].sum()),
                "slope_deg": self._tilt(m)}

    def _tilt(self, m):
        """steepness of the board that fits the ground there best, stones and small bumps left out"""
        X, Y = self.xy
        c = np.linalg.lstsq(np.c_[X[m], Y[m], np.ones(int(m.sum()))].astype(np.float64), self.plane[m].astype(np.float64), rcond=None)[0]
        return round(math.degrees(math.atan(math.hypot(c[0], c[1]))), 1)
