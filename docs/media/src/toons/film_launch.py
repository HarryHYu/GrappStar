"""Act 6, everything beside the rover: it digs itself in, aims, shoots, is pulled out, takes the dart home (ea1, ea2, ea3, ea7, ea9).
The springs, the shot, the winch and the way home move as in the recipes of ../films.py (a_draw2, b_shot2, f_pull2, g_home3). New here: the hole. One history of the wheels (ea1) digs it, and ea2, ea3 and ea7
stand in the very same hole. Metres in the scene, x = 0 under the launcher's main shaft where the rover got stuck, y = 0 its middle, z = 0 the ground before it came. Times of everything: over_launch.py"""
import os, math, json
import numpy as np, bpy
from mathutils import Matrix, Vector
from anim import *
from film import shot
import films as F, shots as SH, outside2 as O2, gs_models as D, gs_mats as G, gs_env as E
from mission import Mission, T as MT, Rot
import over_launch as OV, timeline as TL
SPRINGS = os.path.join(os.path.dirname(os.path.abspath(F.__file__)), "data", "springs")                       # the movement with today's springs
MY, RW, TY = O2.MIDY / 1000, O2.R_ / 1000, O2.TRACK / 1000; AX = np.array([a / 1000 for a in O2.AXLES[::-1]])     # half track TY, wheel radius RW, places of the axles from the front
OFF = np.array([0, -O2.MIDY, -SH.GZ + O2.DECK]); FLAT = -O2.SINK / 1000                                         # the launcher in the rover's frame (mm; there the lowest point of the wheels is 0); how deep a wheel stands in good soil
SUN = (292, 17, 4.4, 1.0); SIDE = (1.0, 0.90)                                                                  # right side (we see it) a bit deeper than the left one


# ------------------------------------------------------------------ how the wheels go
class Drive:
    """at(t) -> x, low (2 sides x 3 wheels: height of the lowest point of each wheel), turned (degrees)"""
    def pose(s, t):
        """body as 4x4, how far each wheel hangs lower or higher than the body wants (m), turned"""
        x, low, turned = s.at(t); X = np.tile(AX, 2); Y = np.repeat([-TY, TY], 3); z = low.ravel(); A = np.c_[np.ones(6), X, Y]; a, b, c = np.linalg.lstsq(A, z, rcond=None)[0]; hang = z - A @ (a, b, c); M = T(x, 0, a) @ R("Y", -math.degrees(math.atan(b))) @ R("X", math.degrees(math.atan(c))); return M, hang.reshape(2, 3), turned


def sides(z): return np.array([FLAT + (np.asarray(z) - FLAT) * k for k in SIDE])


class DigIn(Drive):
    """ea1: comes in, the front wheels break in, three times full throttle, deeper every time, sags"""
    B = OV.BURSTS
    def __init__(s):
        B = s.B; s.x = path([(-1, -2.10, 0), (0, -1.46, 0), (1.75, -0.19, 0), (2.30, -0.018, 0), (B[0][0], -0.018, 0), (B[0][1], -0.010, 0), (B[1][0], -0.010, 0), (B[1][1], -0.004, 0), (B[2][0], -0.004, 0), (B[2][1], 0, 0), (9, 0, 0)])
        s.d = path([(-1, FLAT, FLAT), (1.78, FLAT, FLAT), (2.12, -0.029, -0.005), (2.26, -0.024, -0.008), (2.40, -0.026, -0.007), (B[0][0], -0.026, -0.007), (B[0][1], -0.040, -0.015), (B[1][0], -0.040, -0.015), (B[1][1], -0.054, -0.028), (B[2][0], -0.054, -0.028), (B[2][1], -0.064, -0.040), (OV.SIGH, -0.064, -0.040), (OV.SIGH + 0.22, -0.0705, -0.0465), (OV.SIGH + 0.42, -0.069, -0.045), (9, -0.069, -0.045)])
        w = [(-1, 0.0, 0)]; q = 0.0
        for a, b, rev in B: w += [(a, q, 0), (b, q + rev * 360, 0)]; q += rev * 360
        s.w = path(w + [(9, q, 0)])
    def gas(s, t): return max(up(t, a, a + 0.15) * (1 - up(t, b - 0.12, b + 0.03)) for a, b, _ in s.B)
    def at(s, t):
        g = s.gas(t); f, r = s.d(t)[:2]; q = 0.0011 * g; shake = np.array([[math.sin(88 * t + 2 * i + 3 * k) + math.sin(61 * t + 5 * i + k) for i in range(3)] for k in range(2)]) * q / 2 + np.array([[1], [-1]]) * 0.0016 * g * math.sin(23 * t); x = float(s.x(t)[0]); go = 0.0014 * math.sin(9 * x / RW) * up(1.8 - t, 0, 0.3); return x + 0.0012 * g * math.sin(37 * t), sides([f, (f + r) / 2, r]) + shake + go, math.degrees((x + 1.46) / RW) + float(s.w(t)[0])


class Stand(Drive):
    """the end of ea1"""
    def __init__(s): s.v = DigIn().at(8.9)
    def at(s, t): return s.v


class Climb(Drive):
    """ea7: the line pulls, the wheels turn along; every wheel goes through the pits of the wheels before it and over the edge"""
    PR = [(-9.0, FLAT), (-0.268, -0.045), (-0.180, -0.043), (-0.088, -0.057), (0.002, -0.054), (0.092, -0.069), (0.140, -0.058), (0.245, 0.002), (0.300, 0.002), (0.380, -0.005), (0.460, FLAT), (9.0, FLAT)]
    def __init__(s):
        a = Stand().at(0); s.t0 = a[2]; q = path([(x, z, 0) for x, z in s.PR]); S_ = np.arange(-0.03, 0.90, 0.002); L = []
        for g in S_:
            want = np.array([[FLAT + (float(q(max(x + g, -0.268) + d)[0]) - FLAT) * k for x in AX] for k, d in zip(SIDE, (0.0, -0.014))]); X = np.tile(AX, 2); Y = np.repeat([-TY, TY], 3); A = np.c_[np.ones(6), X, Y]; p = np.linalg.lstsq(A, want.ravel(), rcond=None)[0]; e = want.ravel() - A @ p; o = np.clip(e, -0.009, 0.009); L.append((A @ p + o - max((o - e).max(), 0)).reshape(2, 3))
        L = np.array(L); k = np.exp(-(np.arange(-14, 15) * 0.002 / 0.010) ** 2 / 2); k /= k.sum(); L = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 14, mode="edge"), k, "valid"), 0, L); i0 = 15; s.S, s.L = S_, L + (a[1] - L[i0])[None] * np.exp(-np.maximum(S_, 0) / 0.05)[:, None, None]
        s.s = path([(0, 0, 0), (OV.TAUT, 0, 0), (OV.LOOSE, 0.007, 0)] + [(t, x, 0) for t, x in OV.ROLL]); s.slip = path([(0, 0, 0), (OV.HELP, 0, 0), (OV.LOOSE, 70, 0), (OV.LOOSE + 1.6, 190, 0), (10, 190, 0)])
    def way(s, t): return float(s.s(t)[0])
    def at(s, t):
        g = s.way(t); low = np.array([[np.interp(g, s.S, s.L[:, k, i]) for i in range(3)] for k in range(2)]); n = up(t, OV.TAUT, OV.LOOSE) * (1 - up(t, OV.LOOSE, OV.LOOSE + 1.0)); low = low + np.array([-0.0022, 0, 0.0022]) * n; return g, low, s.t0 + math.degrees(g / RW) + float(s.slip(t)[0])


# ------------------------------------------------------------------ the soil
class Soil:
    """fine ground round the rover. Every wheel presses and digs its own way: the floor of a track is the lowest place where a wheel has ever been there. The soil that is missing lies as a rim at both sides and as a heap behind the last wheel"""
    X0, X1, HALF, ST = -1.95, 1.45, 0.52, 0.0045
    def __init__(s, f, drives, sec, fine=1.0):
        """drives: [DigIn(), 8.0] first; the last one is the one that runs in this shot"""
        s.f, s.fine = f, fine; s.x = np.arange(s.X0, s.X1, s.ST); y = np.arange(-s.HALF, s.HALF, s.ST); s.nx = len(s.x); gx, gy = np.meshgrid(s.x, y); s.sub = 3; past = None; s.live = len(drives) == 1
        for k, (d, sc) in enumerate(drives): n = int(math.ceil(sc * FPS)) * s.sub + 1; s.floor = s._sweep([d.at(i / FPS / s.sub) for i in range(-24 if k == 0 else 0, n)], past); s.floor = s.floor[24:] if k == 0 else s.floor; past = s.floor[-1]; s.first = s.floor[-1] if k == 0 else s.first
        me0 = bpy.data.objects["ground"].data; v = np.empty(len(me0.vertices) * 3, np.float32); me0.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); X = np.unique(v[:, 0]); n = len(X); Yv = v[::n, 1]; Z = v[:, 2].reshape(-1, n); X = v[:n, 0]; i = np.clip(np.searchsorted(X, gx) - 1, 0, n - 2); j = np.clip(np.searchsorted(Yv, gy) - 1, 0, len(Yv) - 2); a, b = (gx - X[i]) / (X[i + 1] - X[i]), (gy - Yv[j]) / (Yv[j + 1] - Yv[j]); co = (Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b
        e = np.minimum(np.minimum(gx - s.X0, s.X1 - gx), np.minimum(gy + s.HALF, s.HALF - gy)); w = np.clip(e / 0.10, 0, 1); s.w = (w * w * (3 - 2 * w)).ravel(); s.base = (co + (-0.009 + 0.0105 * np.clip(e / 0.05, 0, 1)) + (f.z(gx, gy) - co) * w).ravel(); s.gx, s.gy = gx.ravel(), gy.ravel(); s.q = s._around(s.gx, s.gy); m = 0.05
        ix = np.array([0 < k < n - 1 and X[k - 1] >= s.X0 + m and X[k + 1] <= s.X1 - m for k in range(n)]); iy = np.array([0 < k < len(Yv) - 1 and Yv[k - 1] >= -s.HALF + m and Yv[k + 1] <= s.HALF - m for k in range(len(Yv))]); Z = Z.copy(); Z[np.ix_(iy, ix)] -= 0.13; v[:, 2] = Z.ravel(); me0.vertices.foreach_set("co", v.astype(np.float32).ravel()); me0.update()
        k = len(y); q = np.arange(k - 1)[:, None] * s.nx + np.arange(s.nx - 1)[None]; s.me = D.mesh("ground2", np.c_[s.gx, s.gy, s.base], np.stack([q, q + 1, q + s.nx + 1, q + s.nx], -1).reshape(-1, 4), me0.materials[0], smooth=0); s.me.shade_smooth(); s.moist = s.me.attributes.new("moist", "FLOAT", "POINT"); D.obj("ground2", s.me, "ENV")
        s.loose()
    def _sweep(s, P, past):
        """lowest place of all wheels up to each moment: [moment, side, x]"""
        out = np.empty((len(P), 2, s.nx)); last = np.full((2, s.nx), 1.0) if past is None else past.copy(); c = math.sin(math.radians(42)) * RW; h = RW - math.sqrt(RW * RW - c * c)
        for k, (x, low, _) in enumerate(P):
            for sd in range(2):
                for i in range(3): u = np.abs(s.x - AX[i] - x); last[sd] = np.minimum(last[sd], low[sd, i] + np.where(u < c, RW - np.sqrt(np.maximum(RW * RW - u * u, 0)), h + (u - c) * 0.9))
            out[k] = last
        return out
    def _around(s, x, y):
        """what does not change for the places x, y: side, distance from the middle of the track (a bit crooked), noise"""
        f = s.f; n1, n2 = f._s(f.b, x, y, f.dx), f._s(f.a, x, y, f.dx); sd = (y > 0).astype(int); q0 = np.abs(np.abs(y) - TY); q = q0 + 0.0022 * n2 * np.clip((q0 - 0.024) / 0.01, 0, 1); inner = np.abs(y) < TY; return dict(sd=sd, q=q, q0=q0, n1=n1, n2=n2, inner=inner)
    def _z(s, x, y, base, a, k, w, dig):
        """height of the ground and how freshly dug it is. k = moment, dig = how much soil has been thrown (0..1)"""
        fl = s.floor[k]; g = np.where(a["sd"] == 0, np.interp(x, s.x, fl[0]), np.interp(x, s.x, fl[1])); ker = np.exp(-(np.arange(-12, 13) * s.ST / 0.020) ** 2 / 2); ker /= ker.sum(); old = np.minimum(np.maximum(s.first, -0.5), 0.0) if not s.live else np.minimum(np.maximum(fl, -0.5), 0.0)
        dp = [np.convolve(np.pad(np.maximum(FLAT - o_, 0) + 0.10 * np.maximum(-o_, 0), 12, mode="edge"), ker, "valid") for o_ in old]; dp = np.where(a["sd"] == 0, np.interp(x, s.x, dp[0]), np.interp(x, s.x, dp[1])); q, n1, n2 = a["q"], a["n1"], a["n2"]
        c = 1.0 if s.fine == 1 else 0.0                                      # 0: finer soil of the second version, a round lip and no spikes
        rim = dp * (0.50 + 0.12 * c) * np.exp(-((q - 0.047 + 0.006 * c - 0.28 * dp) / (0.021 - 0.007 * c + 0.20 * dp)) ** 2) * np.clip(0.95 + (0.07 + 0.23 * c) * n1 + (0.18 + 0.04 * c) * n2, 0.35, 1.7)  * np.where(a["inner"], 0.6, 1.0)
        back = AX[2] - 0.150; hp = dig * 0.036 * np.exp(-((x - back) / np.where(x < back, 0.105, 0.050)) ** 2 - (q / 0.055) ** 2) * np.clip(1 + 0.25 * n2 + 0.22 * n1, 0.3, 1.7); fan = dig * 0.006 * np.clip(0.4 + 0.8 * n2, 0, 1.6) * np.exp(-((x + 0.42) / 0.26) ** 2 - (np.abs(y) / 0.36) ** 4); top = base + (rim + hp + fan) * w; belly = 0.0232 - 0.067 * x + 0.05 * np.clip((np.abs(y) - 0.160) / 0.02, 0, 1) + np.where((x < 0.21) & (x > -0.37), 0.0, 0.05); top = np.minimum(top, np.maximum(belly, base - 0.004))
        lug = 0.0013 * np.sin(x * 2 * math.pi / 0.0226) * np.clip((0.027 - q) / 0.004, 0, 1); wall = np.minimum(g, 0.5) + lug + 0.0008 * n1 + np.maximum(q - 0.0275, 0) * (1.5 + 1.1 * c + (0.08 + 0.42 * c) * n1) + 0.5 * np.maximum(q - 0.040, 0); u = np.clip(0.5 + (top - wall) / (0.020 - 0.008 * c), 0, 1); z = top * (1 - u) + wall * u - 0.0030 * 4 * u * (1 - u) * 0.5; z = np.where(w > 0, top + (z - top) * np.minimum(1, w * 2), top); wet = np.clip((top - z) / 0.03, 0, 1) * 0.65 + 0.55 * np.clip((rim + hp) / 0.016, 0, 1) * np.clip(0.75 + 0.4 * n1, 0, 1); return z, np.clip(wet, 0, 0.85), np.minimum(g - base, 0), dp
    def loose(s, seed=43):
        """clods on the fine ground: some lie there from the beginning, more come with the digging"""
        r = np.random.default_rng(seed); n = 13000; p = -1.8; lo, hi = 0.0022, 0.013; sz = (lo ** p + r.random(n) * (hi ** p - lo ** p)) ** (1 / p); x = r.uniform(s.X0 + 0.05, s.X1 - 0.05, n); y = r.uniform(-s.HALF + 0.05, s.HALF - 0.05, n); m = 6500 if s.fine == 1 else 15000; sg = r.choice([-1, 1], m); hx = r.random(m) < 0.38; b = np.where(hx, AX[2] - 0.150 + r.normal(0, 0.085, m), r.uniform(-0.36, 0.19, m)); q = np.where(hx, r.normal(0, 0.055, m), np.abs(r.normal(0.054, 0.018, m)) * r.choice([-1, 1], m, p=[0.35, 0.65])); lo, hi = 0.0020, 0.0115; z2 = (lo ** p + r.random(m) * (hi ** p - lo ** p)) ** (1 / p); sm = E.soil_mat("crumb2", True); src = []
        for i in range(8): v, g = E.ico(2, 170 + i, 0.24, 0.72); src.append(D.obj("e", D.mesh("e", v, g, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
        X, Y, Z = np.r_[x, b], np.r_[y, sg * (TY + q)], np.r_[sz, z2] * s.fine; k = n + m; o = E.scatter("clods2", src, np.c_[X, Y, np.zeros(k)], r.uniform(0, 6.283, (k, 3)) * [0.2, 0.2, 1], Z, r.integers(0, 8, k)); s.sets = [dict(o=o, x=X, y=Y, up=Z * r.uniform(-0.25, 0.4, k), z=Z, new=np.arange(k) >= n, i=None)]
        for nm in ("crumbs", "clods", "stones", "straw"):
            o = bpy.data.objects.get(nm)
            if o is None: continue
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); w = np.empty(len(v), np.float32); o.data.attributes["scl"].data.foreach_get("value", w); i = np.flatnonzero((v[:, 0] > s.X0 + 0.04) & (v[:, 0] < s.X1 - 0.04) & (np.abs(v[:, 1]) < s.HALF - 0.04)); s.sets.append(dict(o=o, x=v[i, 0], y=v[i, 1], up=v[i, 2] - s.f.z(v[i, 0], v[i, 1]), z=w[i].astype(float), new=np.zeros(len(i), bool), i=i, v=v, all=w))
        for q in s.sets: q["a"] = s._around(q["x"], q["y"]); q["base"] = s.f.z(q["x"], q["y"]) + 0.0; q["w"] = np.ones(len(q["x"]))
    def set(s, t, dig=None):
        k = int(np.clip(round(t * FPS * s.sub), 0, len(s.floor) - 1)) if s.live or t >= 0 else 0; dig = 1.0 if dig is None else dig; z, wet, _, _ = s._z(s.gx, s.gy, s.base, s.q, k, s.w, dig); s.me.vertices.foreach_set("co", np.c_[s.gx, s.gy, z].astype(np.float32).ravel()); s.moist.data.foreach_set("value", wet.astype(np.float32)); s.me.update(); s.last = z
        for q in s.sets:
            z, _, deep, dp = s._z(q["x"], q["y"], q["base"], q["a"], k, q["w"], dig); a = q["z"] * np.where((q["a"]["q0"] < 0.031) & (deep < -0.003), np.where(q["z"] > 0.0045 * s.fine, 0.0, 0.5), 1.0); a = np.where(q["new"], a * np.clip(np.maximum(dp / 0.03, dig * (q["x"] < -0.30)), 0, 1), a); p = np.c_[q["x"], q["y"], z + q["up"]]; o = q["o"].data
            if q["i"] is None: o.vertices.foreach_set("co", p.astype(np.float32).ravel()); o.attributes["scl"].data.foreach_set("value", a.astype(np.float32))
            else: v = q["v"].copy(); v[q["i"]] = p; w = q["all"].copy(); w[q["i"]] = a; o.vertices.foreach_set("co", v.astype(np.float32).ravel()); o.attributes["scl"].data.foreach_set("value", w)
            o.update()


# ------------------------------------------------------------------ the place
STONES = ((1.75, 0.02, 0.034, 1), (2.55, 0.165, 0.046, 4), (3.35, -0.02, 0.040, 6), (2.9, -0.42, 0.070, 2), (3.9, 0.62, 0.080, 3), (1.6, 0.52, 0.055, 5), (4.1, -0.72, 0.060, 7), (5.6, 0.10, 0.075, 8), (2.1, -0.75, 0.050, 0))      # x, y, radius, shape
LANE = 0.140 - MY                                 # the middle of the rail: the dart flies along this line
GOAL = (4.80, LANE)


def paddock(f, ahead=False, trees=11.0, half=1.0):
    """the meadow with a bare way that the rover drives along; ahead: more crumbs and stones where the camera of the base looks"""
    def way(x, y): return np.clip((np.abs(y + 0.02) - 0.52 + 0.13 * f._s(f.a2, x * 5, y * 5, 0.02)) / 0.30, 0, 1)
    def near(x, y): n = f._s(f.a2, x * 6, y * 6, 0.02); return np.clip(way(x, y) + 0.30 * n * way(x, y), 0, 1) * 0.55 + 0.02 * (x > 0.7) * (np.abs(y - LANE) > 0.18)
    h = half; f.grass(int(5200 / h ** 1.4), (-2.6, 2.6, -1.7, 1.7), near, 0.046, 30, 21, "grass_near", 0.55 * h, 1.25 * h); f.grass(int(13000 / h), (-6.5, 7.5, -6.5, 6.5), lambda x, y: ((np.abs(x) > 2.6) | (np.abs(y) > 1.7)) * 0.85 * way(x, y), 0.055, 26, 22, "grass_mid", 0.7 * h, 1.4 * h, 0.03, 0.0024); f.grass(5000, (-14, 14, -14, 14), lambda x, y: (np.maximum(np.abs(x), np.abs(y)) > 6.4) * 0.9 * way(x, y), 0.07, 16, 23, "grass_far", 0.9 * h ** 0.6, 1.6 * h ** 0.6, 0.07, 0.006)
    E.far_grass(13.0, 330.0); fa = bpy.data.objects["farfield"].data
    for k in range(len(fa.vertices) // 3): fa.vertices[k].co.z = -0.08
    O2.field_haze(430.0); O2.woods(h=trees, haze=430.0); r = np.random.default_rng(61); st = bpy.data.materials.get("stone") or E.stone_mat()
    for i, (x, y, a, k) in enumerate(STONES): a = a * (1 if h == 1 else 0.6); v, g = E.ico(4, 300 + k, 0.13, 0.62, 2.6); o = D.obj(f"big_stone{i}", D.mesh("big_stone", v * a, g, st, smooth=0), "ENV"); o.data.shade_smooth(); o.location = (x, y, float(f.z(x, y)) + 0.10 * a); o.rotation_euler = (0, 0, r.uniform(0, 6.28))
    if ahead:
        n = 26000; x = r.uniform(0.9, 7.0, n); y = r.uniform(-0.75, 0.75, n); p = -1.9; lo, hi = 0.0030, 0.017; z = (lo ** p + r.random(n) * (hi ** p - lo ** p)) ** (1 / p); sm = E.soil_mat("crumb7", True); src = []
        for i in range(8): v, g = E.ico(2, 190 + i, 0.24, 0.72); src.append(D.obj("a", D.mesh("a", v, g, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
        E.scatter("clods_a", src, np.c_[x, y, f.z(x, y) + z * r.uniform(-0.2, 0.3, n)], r.uniform(0, 6.283, (n, 3)) * [0.15, 0.15, 1], z, r.integers(0, 8, n))


EYE_AT = np.array([128.0, 12.0, 0.0])                               # foot of the camera post on the rover's deck, launcher's frame (mm)
class Watch:
    """the camera on the base: a webcam on a thin post at the front of the deck, under the rail (stand-in, as in our older drawing with the camera on a column)"""
    H = 226.0
    def __init__(s, parent):
        b = D.Build(); x, y, _ = EYE_AT; g, k = G.pla("grey", "#a3a7ab", 0.38), G.plain("cam_black", (0.012, 0.012, 0.014, 1), 0.42, 0.5, bev=0.0008); b.box((x - 24, y - 18, SH.GZ), (x + 14, y + 18, SH.GZ + 7), g, 1.2); b.cyl((x - 6, y, SH.GZ + 5), (x - 6, y, SH.GZ + s.H - 22), 6.5, g); b.box((x - 15, y - 9, SH.GZ + s.H - 30), (x + 3, y + 9, SH.GZ + s.H - 18), g, 1.5); b.make("base_watch_post", "BASE", parent)
        b = D.Build(); b.box((-20, -35, -20), (16, 35, 20), k, 7.0, 4); b.cyl((14, 0, 0), (19, 0, 0), 14.5, k); b.cyl((19, 0, 0), (19.6, 0, 0), 12.0, G.plain("cam_ring", (0.35, 0.36, 0.38, 1), 0.3, 0.5, metal_=0.8), r2=11.4); b.cyl((18, 0, 0), (20.0, 0, 0), 9.6, M_glass()); b.ball((17.5, 0, 0), 7.6, M_glass(), (0.55, 1, 1)); b.cyl((16, 26, 12), (16.7, 26, 12), 1.6, K.mat("led_on", "#38ff6a", vary=0, bevel=0, emit=4.0)); b.cyl((-6, 0, -26), (-6, 0, -16), 5.0, k); s.o = b.make("base_watch", "BASE", parent); s.set(0)
    def set(s, nod): s.o.matrix_basis = s.at(nod)
    def at(s, nod): return D.mat(MT(EYE_AT + [-6 + 6, 0, SH.GZ + s.H]) @ Rot((0, 1, 0), 7.0 + nod))
def M_glass(): return G.plain("cam_glass", (0.010, 0.012, 0.030, 1), 0.06, 0.8, coat=1.0, tex=0.0)


EDGE = np.array([O2.FRONT / 1000, 0.0, O2.DECK / 1000])                # middle of the front edge of the deck, rover's frame (m)
def finer(f, k):
    """crumbs, clods, stones and straw of the field k times as large, lying on the ground as before"""
    for nm in ("crumbs", "clods", "stones", "straw"):
        o = bpy.data.objects.get(nm)
        if o is None: continue
        a = o.data.attributes["scl"].data; w = np.empty(len(a), np.float32); a.foreach_get("value", w); a.foreach_set("value", w * k); v = np.empty(3 * len(a), np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); z = f.z(v[:, 0], v[:, 1], False); v[:, 2] = z + (v[:, 2] - z) * k; o.data.vertices.foreach_set("co", v.ravel()); o.data.update()


class Cord2(O2.Line2):
    """outside2.Line2 for the small launcher: the line is truly 1 / BIG mm thick, but never thinner than px pixels at 1280 wide"""
    def set(s, p, lip=None, name="rope", cam=None):
        for o in [o for o in bpy.data.objects if o.name.startswith(name)]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if p is None or len(p) < 3: return
        q = D.resample(p, 1.0); d0 = 1 / TL.BIG; dia = s.px * np.linalg.norm(q - np.array(cam if cam is not None else s.cam.location) * 1000, axis=1) / (s.cam.data.lens / s.cam.data.sensor_width * 1280.0)
        if lip is not None: L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = L[np.linalg.norm(q - lip, axis=1).argmin()]; dia = dia * (s.thin + (1 - s.thin) * np.clip((L - k) / 100.0, 0, 1))
        v, f = D.tube(q, 0.5 * np.maximum(dia, d0), 8); s.o = D.obj(name, D.mesh(name, v * 0.001, f, G.rope(), smooth=80), "LINE")


class Place:
    """field, hole, rover with launcher, camera post and dart"""
    def __init__(s, drives, ahead=False, mission=None, dart=True, dirt=0.0, small=False):
        """small: second version of the film. The rover is TL.BIG times as big as launcher and dart: they, the camera post and the line are drawn 1 / BIG as large round the front edge of the deck; grass and clods get finer"""
        G.rope(col=F.CORD); s.m = mission or Mission(SPRINGS); s.f = f = E.Field(5, near=(0.60, 0.60), step=0.003, rough=0.7 if small else 1.0); f.build(); f.crumbs(42000, R=1.15, smax=0.011, stones=900, straws=600, track=(0.0, 0.42, 16000)); s.drive = drives[-1][0]; s.small = small; finer(f, 0.5) if small else None; s.soil = Soil(f, drives, drives[-1][1], 0.55 if small else 1.0); paddock(f, ahead, half=0.5 if small else 1.0); E.sun_sky(*SUN)
        s.car = bpy.data.objects.new("car", None); D.coll("BASE").objects.link(s.car); s.L = D.Launcher(SH.DATA); s.rv = O2.Rover(); s.eye = Watch(s.L.root); s.rv.set(np.array([0, -O2.MIDY, O2.SINK]), 0.0); s.d = D.Dart(inside=True, wires=True, dirt=dirt) if dart else None
        s.mini = bpy.data.objects.new("mini", None); D.coll("BASE").objects.link(s.mini); s.mini.parent = s.car; s.MINI = np.eye(4)
        if small: s.MINI = np.array(T(*EDGE)) @ np.diag([1 / TL.BIG] * 3 + [1.0]) @ np.array(T(*(-EDGE)))
        s.mini.matrix_basis = Matrix(s.MINI); s.L.root.parent = s.mini; s.rv.root.parent = s.car
        if small and dart: s.d.root.parent = s.mini
    def A(s, t): return s.drive.pose(t)[0]
    def rover(s, i, t=None):
        """rover body and wheels at picture i with blur"""
        h = 0.25 / FPS; t = i / FPS if t is None else t; P = [s.drive.pose(q) for q in (t - h, t + h, t)]; q = [p[0] for p in P]; move(s.car, i, *q)
        for k, (o, c) in enumerate(s.rv.wheels):
            sd, ax = k // 3, 2 - k % 3; W = [T(c[0] / 1000, c[1] / 1000, c[2] / 1000 + p[1][sd, ax]) @ R("Y", p[2] + 23 * k) for p in P]; move(o, i, *W)
    def launcher(s, i, tm, t=None):
        """tm: second of the shot -> second of the mission"""
        t = i / FPS if t is None else t
        def set_(q): J = s.m.joints(tm(q)); J.pop("rover"); s.L.set(J, off=OFF)
        F.blurred(list(s.L.O.values()), i, set_, t)
    def base(s, t): return np.array(s.A(t)) @ s.MINI @ np.diag([0.001, 0.001, 0.001, 1]) @ MT(OFF)                    # launcher's frame (mm) -> scene (m)
    def dart(s, i, tm, t=None):
        t = i / FPS if t is None else t; B = [s.d.root] + [s.d.g[k] for k in ("augL", "augR")]
        def set_(q): j = s.m.joints(tm(q)); A = np.array(s.A(q)); A[:3, 3] *= 1000; s.d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=(np.eye(4) if s.small else A) @ MT(OFF) @ s.m.dart(tm(q)))
        F.blurred(B, i, set_, t)
    def line(s, t, tm): q = s.m.rope(tm).copy(); q[:, 0] -= s.m.joints(tm)["rover"]; B = s.base(t); return (np.c_[q, np.ones(len(q))] @ B.T)[:, :3] * 1000


class Clods:
    """flying soil: the free paths of anim.Grit (with air), but real little lumps of our soil, few big ones and many small ones, all in one cloud"""
    def __init__(s, name, gusts, seed=5):
        """gusts: Grit objects; only their paths are used"""
        r = np.random.default_rng(seed); s.g = gusts; n = sum(len(q.t) for q in gusts); sm = E.soil_mat("crumb8", True); src = []
        for i in range(8): v, g = E.ico(2, 520 + i, 0.24, 0.80); src.append(D.obj("f", D.mesh("f", v, g, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
        s.w = np.concatenate([q.rot * 1.6 - 5 for q in gusts]); s.z = np.concatenate([q.z for q in gusts]); s.rot = r.uniform(0, 6.283, (n, 3)); s.o = E.scatter(name, src, np.zeros((n, 3)), s.rot, np.zeros(n), r.integers(0, 8, n))
    def set(s, t):
        P, A, B = [], [], []
        for q in s.g: a = t - q.t; P.append(q._free(np.minimum(np.maximum(a, 0), q.end))); A.append(a >= 0); B.append(np.minimum(np.maximum(a, 0), q.end))
        d = s.o.data; d.vertices.foreach_set("co", np.vstack(P).astype(np.float32).ravel()); d.attributes["scl"].data.foreach_set("value", (s.z * np.concatenate(A)).astype(np.float32)); d.attributes["rot"].data.foreach_set("vector", (s.rot + s.w * np.concatenate(B)[:, None] * 3).astype(np.float32).ravel()); d.update()


class Streaks:
    """the same for ea1, with motion blur (short streaks, 0.3 of the true length, else the lumps are smeared away): what is in the air is one mesh with its speed in it, what has landed are lumps that lie still"""
    def __init__(s, gusts, seed=6):
        s.still = Clods("landed", gusts, seed); r = np.random.default_rng(seed); s.g = gusts; s.z = s.still.z; s.S = [E.ico(1, 560 + i, 0.24, 0.80) for i in range(8)]; s.V = np.array([q[0] for q in s.S]); s.F = np.array([q[1] for q in s.S]); s.k = r.integers(0, 8, len(s.z)); s.r0, s.w = s.still.rot, s.still.w; s.m = E.soil_mat("crumb9", True); s.o = None
    def set(s, t):
        a = np.concatenate([t - q.t for q in s.g]); end = np.concatenate([q.end for q in s.g]); b = np.clip(a, 0, end); X = np.vstack([q._free(np.clip(t - q.t, 0, q.end)) for q in s.g]); v0 = np.vstack([q.v for q in s.g]); K_ = s.g[0].air; air = (a >= 0) & (a < end); d = s.still.o.data
        d.vertices.foreach_set("co", X.astype(np.float32).ravel()); d.attributes["scl"].data.foreach_set("value", (s.z * (a >= end)).astype(np.float32)); d.update()
        if s.o is not None: me = s.o.data; bpy.data.objects.remove(s.o); bpy.data.meshes.remove(me); s.o = None
        i = np.flatnonzero(air)
        if not len(i): return
        e = np.exp(-K_ * b[i])[:, None]; v = v0[i] * e + np.array([0, 0, -s.g[0].g]) / K_ * (1 - e); an = s.r0[i] + s.w[i] * b[i][:, None] * 3; P = s.V[s.k[i]] * s.z[i][:, None, None]; c, q = np.cos(an), np.sin(an)
        for ax, (m, n) in enumerate(((1, 2), (2, 0), (0, 1))): A, B = P[..., m].copy(), P[..., n].copy(); P[..., m] = A * c[:, ax, None] - B * q[:, ax, None]; P[..., n] = A * q[:, ax, None] + B * c[:, ax, None]
        nv = P.shape[1]; F_ = (s.F[s.k[i]] + nv * np.arange(len(i))[:, None, None]).reshape(-1, 3); me = D.mesh("streaks", (P + X[i][:, None]).reshape(-1, 3), F_, s.m, smooth=0); me.shade_smooth(); me.attributes.new("velocity", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.repeat(v * 0.30, nv, 0).astype(np.float32).ravel()); s.o = D.obj("streaks", me, "ENV")


def gust(at, dir, v, spread, n, t0, long, big, seed, r=0.012, g_=9.81, lo=0.0009, floor=None):
    """one stream of soil; big: the largest lump (radius, m)"""
    g = Grit(f"path{seed}", at, dir, v, spread, n, g_, t0, long, "#6a4e38", (0.001, 0.002), seed, floor or (lambda x, y: np.zeros(np.shape(x)) + 0.004), r, air=1.3); u = np.random.default_rng(seed + 900).random(n); p = -1.3; g.z = (lo ** p + u * (big ** p - lo ** p)) ** (1 / p); return g


def quick(bounces=(3, 2, 2, 3, 4)):
    """less light that goes round many corners: nobody sees it in this light, half the time"""
    c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = bounces
    for m in bpy.data.materials:                                       # the soil without its very finest grain, which is smaller than a pixel here
        if m.name.startswith(("soil", "crumb")) and m.node_tree:
            for q in m.node_tree.nodes:
                if q.type == "TEX_NOISE": q.inputs["Detail"].default_value = min(q.inputs["Detail"].default_value, 2.5)
                elif q.type == "TEX_VORONOI" and q.feature == "SMOOTH_F1": q.feature = "F1"        # looks the same from here and is much quicker


# ------------------------------------------------------------------ ea1
@shot("ea1_stuck", spp=8, noise=0.05, ev=0.45)
def ea1_stuck(o):
    p = Place([(DigIn(), 8.0)]); d = p.drive; tm = lambda t: p.m.ev["cock0"]; cam = Cam([(0, (0.62, -1.42, 0.26), (-0.16, 0.02, 0.18), 30, 9.0, (-0.05, -0.2, 0.1)), (2.4, (0.60, -1.36, 0.22), (-0.13, 0.02, 0.17), 30, 9.0, (0.05, -0.2, 0.1)), (5.6, (0.50, -1.10, 0.150), (-0.13, 0.0, 0.135), 30, 9.0, (0.05, -0.2, 0.06)), (8, (0.46, -1.04, 0.140), (-0.08, 0.0, 0.158), 30, 9.0, (0.05, -0.2, 0.06))], shake=lambda t: tuple(np.array(quake(t, 1.98, 0.004, 0.45)) + 0.0010 * d.gas(t) * np.array([math.sin(71 * t), 0, math.sin(93 * t)])))
    G_ = []
    for b, (a, e, rev) in enumerate(d.B):
        for sd in (-1, 1):
            for k, x in enumerate(AX):
                n = (800, 2600, 4000)[b] if sd < 0 else (450, 1400, 2200)[b]; v = (2.0, 2.5, 3.0)[b] * (1.0 if k == 2 else 0.75); q = 100 + 10 * b + k + (sd > 0) * 5
                G_.append(gust((x - 0.070, sd * TY, 0.022), (-0.80, 0.02 * sd, 0.95), v, 0.17, int(n * (1.6 if k == 2 else 0.7)), a + 0.06, e - a - 0.08, (0.0065, 0.0095, 0.0120)[b], q)); G_.append(gust((x - 0.045, sd * (TY + 0.034), 0.014), (-0.62, 0.42 * sd, 0.85), v * 0.62, 0.22, int(n * 0.6), a + 0.06, e - a - 0.08, (0.005, 0.007, 0.0085)[b], q + 100, 0.010))
    G_.append(gust((0.10, -TY, 0.004), (0.5, -0.2, 0.7), 0.55, 0.6, 300, 1.97, 0.06, 0.004, 7, 0.03)); cl = Streaks(G_); quick(); rp = O2.Line2(cam.c, 1.9)
    def fr(i):
        t = i / FPS; p.rover(i); p.soil.set(t, sum(up(t, a, b, lin) * w for (a, b, _), w in zip(d.B, (0.25, 0.35, 0.40)))); cam.set(t)
        J = p.m.joints(tm(t)); J.pop("rover"); p.L.set(J, off=OFF); p.dart(i, tm); q = p.line(t, tm(t)); rp.set(F.clean_rope(q), q[33])
        cl.set(t)
    fr.marks = lambda i: dict(rover=tuple(p.A(i / FPS) @ Vector((-0.05, 0, 0.3)))); return fr


# ------------------------------------------------------------------ ea2
def strip():
    """the checked way: rows of cells from the rover to the goal, x and y of the corners"""
    x = np.geomspace(1.05, 5.05, OV.ROWS + 1); y = np.linspace(LANE - 0.15, LANE + 0.15, OV.COLS + 1); return x, y


@shot("ea2_aim", spp=8, noise=0.05, ev=0.45)
def ea2_aim(o):
    p = Place([(DigIn(), 8.0), (Stand(), 0.2)], ahead=True); quick(); f = p.f; tm = lambda t: p.m.ev["cock0"]; J = p.m.joints(tm(0)); J.pop("rover"); p.L.set(J, off=OFF); p.soil.set(0); C = OV.CUT2; x, y = strip(); Z = lambda a, b: float(f.z(a, b)) + 0.012
    P0 = {f"c{i}_{j}": (x[i], y[j], Z(x[i], y[j])) for i in range(OV.ROWS + 1) for j in range(OV.COLS + 1)}; P0.update({f"l{k}": (a, LANE, 0.022 * (1 - k / (OV.LINE - 1)) + Z(*GOAL) * k / (OV.LINE - 1)) for k, a in enumerate(np.geomspace(0.72, GOAL[0], OV.LINE))}); P0["goal"] = (*GOAL, Z(*GOAL))
    for k, (a, b, r, _) in enumerate(STONES): P0[f"s{k}"] = (a, b, Z(a, b)); P0[f"t{k}"] = (a, b + r * 1.25, Z(a, b))
    OV.check(STONES, x, y); cam = E.camera((0, 0, 0), (1, 0, 0), 24, 9.0); cam.data.clip_start = 0.002; rp = O2.Line2(cam, 1.9)
    out = Cam([(C, (0.94, -0.74, 0.30), (0.09, -0.02, 0.27), 44, 5.0, (0.14, -0.06, 0.33)), (9, (0.88, -0.68, 0.30), (0.10, -0.02, 0.28), 47, 5.0, (0.14, -0.06, 0.33))]); nod = path([(0, 0, 0), (OV.NOD, 0, 0), (OV.NOD + 0.22, 11, 0), (OV.NOD + 0.42, 8, 0), (OV.NOD + 0.75, 8, 0), (OV.NOD + 1.0, -1.5, 0), (OV.NOD + 1.2, 0, 0), (9, 0, 0)]); lens = lambda n: np.array(p.A(0)) @ np.diag([1, 1, 1, 1.0]) @ np.array(T(*(OFF / 1000))) @ np.array(p.eye.at(n))
    def fr(i):
        t = i / FPS; p.rover(i); p.dart(i, tm)
        if t < C:
            M = Matrix(lens(0)); a, b = M @ Vector((0.022, 0, 0)), M @ Vector((1.022, 0, -0.012)); s = 0.0006 * math.sin(2 * t); put(cam, a, b + Vector((0, s, s)), 24, 14.0, (3.0, 0, 0)); bpy.context.scene.camera = cam; O2.Line2(cam).set(None)
        else: moving(p.eye.o, i, lambda q: p.eye.at(float(nod(q)[0]))); c = out.set(t); bpy.context.scene.camera = c; q = p.line(t, tm(t)); rp.set(F.clean_rope(q), q[33], cam=c.location)
    fr.marks = lambda i: P0 if i / FPS < C else dict(eye=tuple(Matrix(lens(0)) @ Vector((0, 0, 0.03)))); return fr


# ------------------------------------------------------------------ ea3
class Steady:
    """drawing the springs, played about twelve times as fast as it is. In truth it goes in 24 steps, a bit forward and a bit back, and the line hangs slack for a moment in each; so fast that only flickers. Here
    everything is the mean over one step: the same way from the same beginning to the same end, all parts still fit together, and the line stays tight between drum and dart"""
    def __init__(s, m, steps=24): s.m, s.ev, s.a, s.b = m, m.ev, m.ev["cock0"], m.ev["cocked"]; s.h = (s.b - s.a) / steps / 2
    def _t(s, t): h = max(min(s.h, t - s.a, s.b - t), 0.0); return t + h * (np.arange(16) + 0.5 - 8) / 8 if h > 1e-3 else np.array([t])
    def joints(s, t): J = [s.m.joints(q) for q in s._t(t)]; return {k: float(np.mean([j[k] for j in J])) for k in J[0]}
    def dart(s, t): return np.mean([s.m.dart(q) for q in s._t(t)], 0)
    def rope(s, t): q = s.m.rope(s.a).copy(); tail = (s.dart(t) @ [163.5, 1.5, -3.0, 1])[:3]; u = np.linspace(0, 1, len(q) - 10)[:, None]; q[10:] = q[10] * (1 - u) + tail * u; return q


@shot("ea3_shot", spp=8, noise=0.05, ev=0.45)
def ea3_shot(o):
    p = Place([(DigIn(), 8.0), (Stand(), 0.2)]); quick(); e = p.m.ev; p.soil.set(0); C = OV.CUT3; r = e["release"]; sep = e["sep"]
    a = F.tmap([(0, e["cock0"]), (0.25, e["cock0"]), (OV.DRAWN, e["cocked"]), (C - 0.001, e["cocked"] + 0.2)]); b = F.tmap([(C, r - 0.10), (OV.GO, r), (OV.LEFT, sep), (9.0, sep + 0.040)]); tm = lambda t: a(min(t, C - 0.001)) if tm.k == 0 else b(max(t, C)); tm.k = 0; ms = (Steady(p.m), p.m)
    c1 = Cam([(0, (-0.42, -1.12, 0.47), (0.00, 0.03, 0.300), 42, 9.0, (0.0, -0.03, 0.34)), (OV.DRAWN, (-0.36, -0.98, 0.50), (0.03, 0.04, 0.330), 44, 9.0, (0.0, 0, 0.34)), (C, (-0.355, -0.97, 0.50), (0.03, 0.04, 0.330), 44, 9.0, (0.0, 0, 0.34))]); c2 = Cam([(C, (0.02, -1.42, 0.24), (0.10, 0.05, 0.300), 40, 9.0, (0.1, 0, 0.35)), (OV.LEFT - 0.2, (0.05, -1.40, 0.23), (0.17, 0.05, 0.345), 38, 9.0, (0.2, 0, 0.4)), (9, (0.12, -1.44, 0.21), (0.30, 0.05, 0.395), 34, 9.0, (0.3, 0, 0.42))], shake=lambda t: quake(t, OV.LEFT - 0.35, 0.004, 0.7)); rp = O2.Line2(c1.c, 3.2, 0.9)
    def fr(i):
        t = i / FPS; tm.k = int(t >= C); p.m = ms[tm.k]; c = (c1, c2)[tm.k].set(t); bpy.context.scene.camera = c; p.rover(i); p.launcher(i, tm); p.dart(i, tm); q = p.line(t, tm(t)); lip = q[33].copy(); q = F.clean_rope(q); k = int(np.linalg.norm(q - lip, axis=1).argmin()); u = up(t, OV.LEFT - 0.3, 9.0, lin)
        if tm.k and u > 0 and len(q) > k + 2:                       # the line comes off the drum in loops: they run along behind the dart and get flatter to both ends
            a, b = lip, q[-1]; L_ = np.linalg.norm(b - a); n = np.linspace(0, 1, 160)[:, None]; d = (b - a) / max(L_, 1); y = np.array([0, 1.0, 0]); z = np.cross(d, y); w = (np.sin(np.pi * n) ** 0.9) * min(15.0, 0.075 * L_); ph = 2 * np.pi * n * max(L_ / 58.0, 1.2) - 9.0 * u; q = np.vstack([q[:k], a + (b - a) * n - np.array([0, 0, 1.0]) * 0.05 * L_ * 4 * n * (1 - n) + w * np.sin(ph) * z + w * 0.9 * np.cos(ph) * y + w * 0.55 * np.sin(ph) * d])
        rp.set(q, lip, cam=c.location)
    def marks(i): t = i / FPS; tm.k = int(t >= C); p.m = ms[tm.k]; B = p.base(t); X = p.m.dart(tm(t)); return dict(dart=tuple((B @ X @ [80, 0, 0, 1])[:3]), spring=tuple((B @ [90, 80, 170, 1])[:3]))
    fr.marks = marks; return fr


# ------------------------------------------------------------------ ea7
@shot("ea7_pull", spp=8, noise=0.05, ev=0.45)
def ea7_pull(o):
    d = Climb(); p = Place([(DigIn(), 8.0), (d, 10.0)], dart=False); m = p.m; e = m.ev; g = np.linspace(e["rover0"], e["rover1"], 4000); gx = np.array([m.joints(q)["rover"] for q in g]) / 1000; early = F.tmap([(0, e["tow0"] + 0.5), (OV.TAUT, e["taut"]), (OV.LOOSE, e["tension40"])])
    def tm(t): return early(t) if t < OV.LOOSE else float(np.interp(max(d.way(t) - d.way(OV.LOOSE), 0), gx, g))
    tie = np.array([4.794, 0.174, 0.035]); fl = ground(p.f, 0.2, 5.0, -0.5, 0.6, 0.012); cam = Cam([(0, (0.42, -1.62, 0.52), (0.36, 0.0, 0.245), 31, 9.0, (0.12, -0.1, 0.25)), (OV.TAUT, (0.38, -1.52, 0.47), (0.30, 0.0, 0.250), 31, 9.0, (0.10, -0.2, 0.15)), (OV.LOOSE, (0.30, -1.30, 0.38), (0.20, 0.0, 0.245), 31, 9.0, (0.10, -0.2, 0.1)), (5.6, (0.34, -1.28, 0.36), (0.24, 0.0, 0.250), 31, 9.0, (0.2, -0.2, 0.1)), (8.8, (0.80, -1.42, 0.38), (0.68, 0.0, 0.265), 31, 9.0, (0.7, -0.2, 0.1)), (10, (0.86, -1.44, 0.38), (0.74, 0.0, 0.265), 31, 9.0, (0.75, -0.2, 0.1))]); rp = O2.Line2(cam.c, 2.6, 0.8)
    G_ = []; quick()
    for sd in (-1, 1): G_ += [gust((AX[2] - 0.075, sd * TY, 0.0), (-0.8, 0, 0.7), 0.60, 0.3, 500, OV.HELP + 0.1, 2.4, 0.0042, 31 + sd), gust((AX[0] + 0.16, sd * TY, 0.012), (0.5, 0.1 * sd, 0.5), 0.35, 0.5, 260, OV.LOOSE + 0.5, 1.6, 0.0048, 41 + sd, 0.025)]
    cl = Clods("flying", G_)
    def line(t):
        q = p.line(t, tm(t)); lip = q[33].copy(); a = lip / 1000; L0 = np.linalg.norm(tie - a); sl = 0.085 * (1 - up(t, 0, OV.TAUT, lambda u: lin(u) ** 0.8)) ** 1.5; n = 90; h = hang(a, tie, L0 * (1 + sl), n, lambda x, y: fl(np.clip(x, 0.2, 5.0), np.clip(y, -0.5, 0.6)) + 0.002); k = OV.pull(t); u = np.linspace(0, 1, n); shiver = 0.004 * up(t, OV.TAUT - 0.1, OV.TAUT + 0.2) * (1 - 0.75 * up(t, OV.LOOSE, OV.LOOSE + 1)); h[:, 2] += shiver * np.sin(np.pi * u * 5) * math.sin(97 * t) + (0.018 * math.exp(-3.2 * max(t - OV.TAUT, 0)) * math.sin(41 * (t - OV.TAUT)) * np.sin(np.pi * u) if t > OV.TAUT else 0); return np.vstack([q[:33], h * 1000]), lip
    def fr(i): t = i / FPS; p.rover(i); p.soil.set(t); p.launcher(i, tm); cam.set(t); q, lip = line(t); rp.set(F.clean_rope(q), lip); cl.set(t)
    fr.marks = lambda i: dict(lip=tuple(line(i / FPS)[1] / 1000), wheel=tuple(p.A(i / FPS) @ Vector((AX[0], -TY - 0.03, RW)))); return fr


# ------------------------------------------------------------------ ea9
@shot("ea9_home", spp=8, noise=0.05, ev=0.9)
def ea9_home(o):
    """second half of films.g_home3 with its own time and camera: drags home over the soil, goes up by its tail, over the roller, down the rail, click"""
    m = Mission(near=SH.NEAR); e = m.ev; H = O2.Higher(m); end = m.joints(e["rover1"])["rover"]; G.rope(col=F.CORD); w, d, X, j, t0 = SH.anchored(e["release0"]); sc = lambda q: w.p(q) / 1000.0; x0, py = float(sc([end, 0, 0])[0]), float(sc([0, O2.MIDY, 0])[1])
    tm = F.tmap([(0, 111.9), (1.75, e["reel1"]), (1.80, e["approach0"]), (2.15, 118.1), (3.15, H.t1 - 0.55), (3.32, H.t1), (4.25, H.t2), (4.85, 131.1), (OV.CLICK, e["seated"]), (6.5, e["seated"] + 0.3)]); ta = lambda s: tm(min(max(s, 0.0), 6.5))
    q = np.linspace(e["reel0"], H.t1, 500); root = np.array([sc(H.dart(t)[:3, 3])[:2] for t in q]); tail = np.array([sc((H.dart(t) @ [160.0, 0, 0, 1])[:3])[:2] for t in q]); xl = float(np.interp(H.lift0, q, tail[:, 0])); xe = float(root[-1, 0]); fx = np.minimum.accumulate([float(np.interp(t, q, np.minimum(np.where(q < H.lift0, tail[:, 0], 9.0), root[:, 0]))) for t in q]); front = lambda t: float(np.interp(t, q, fx))
    way = np.vstack([[[root[0, 0] + 0.05, root[0, 1]]], root, [[root[-1, 0] - 0.2, root[-1, 1]]]]); en = SH.entry(d, X, j["dart_pod_L"]); hp = 0.0095; heaps_ = [(q_[0] - 0.002, q_[1], 0.024, hp) for q_ in en] + [(q_[0] + 0.014, q_[1] + k * 0.010, 0.017, hp * 0.7) for q_, k in zip(en, (1, -1))] + list(O2.NOSE)
    f = O2.Way(3, near=(0.5, 0.42), heaps=heaps_, flat=[(-0.085, 0.045, -0.013, 0.013, -0.0012, 0.03), (-0.092, -0.06, -0.02, 0.02, -0.002, 0.02)], way=way, high=0.0074); f.build(); f.crumbs(46000, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000)); O2.nose_clods(f); O2.soft_ground(f, x0, py, x0 + 0.092, x0 - 0.95, -0.33, step=0.0032, clods=11000, tuck=True); F._meadow2(f, 0.36, 1.6, track=(0.03, 0.42)); far = bpy.data.objects["farfield"].data
    for k in range(len(far.vertices) // 3): far.vertices[k].co.z = -0.08
    quick(); E.sun_sky(*SUN); R_ = float(d.P["R_OUT"]) / 1000.0; wide = lambda x: np.where(np.asarray(x) > xl, 0.0168, 0.0060 + 0.0060 * np.clip((np.asarray(x) - xe) / (xl - xe), 0, 1)); tr = O2.Trail(f, wide, 0.0002, R_, float(tail[0, 0]) + 0.05, holes=[tuple(q_) for q_ in en])
    L, rv = F._on_rover(w, e["release0"]); Watch(L.root); rv.set(np.array([end, 0, SH.GZ]) - w.o, 420.0); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); A = [d.root] + [d.g[k] for k in ("podL", "podR", "augL", "augR")]
    def dart(s): t = ta(s); J = m.joints(t); d.pose(leg=J["dart_leg"], podL=J["dart_pod_L"], podR=J["dart_pod_R"], augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=w.M(H.dart(t)))
    def base(s): J = H.joints(ta(s)); x = J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT)))
    c = lambda x, y, z: (x0 + x, py + y, z); mid = lambda t: sc((H.dart(ta(t)) @ [80, 0, 0, 1])[:3])
    cam = Cam([(0, c(1.00, -1.22, 0.22), tuple(mid(0.35) * [0.55, 0.55, 0] + np.array(c(0.10, 0, 0.12)) * [0.45, 0.45, 1]), 30, 11.0, tuple(mid(0.3))), (1.9, c(1.00, -1.28, 0.28), c(0.34, 0.03, 0.17), 31, 11.0, tuple(mid(1.8))), (3.4, c(0.66, -1.24, 0.40), c(0.20, 0.04, 0.25), 33, 11.0, tuple(mid(3.4))), (4.8, c(0.10, -1.26, 0.52), c(0.10, 0.05, 0.34), 36, 11.0, tuple(mid(4.8))), (6.5, c(-0.22, -1.10, 0.52), c(0.06, 0.05, 0.345), 40, 11.0, tuple(mid(6.4)))], shake=lambda t: quake(t, OV.CLICK, 0.0022, 0.25)); rp = O2.Line2(cam.c, 2.5, 0.8)
    def fr(i): s = i / FPS; t = ta(s); cam.set(s); F.blurred(A, i, dart, s); F.blurred(list(L.O.values()), i, base, s); r = w.p(H.rope(t)); rp.set(F.clean_rope(r), r[33]); tr.set(front(t), 1.0)
    fr.marks = lambda i: dict(dart=tuple(mid(i / FPS))); return fr


# ================================================================== second version: the rover is big, the launcher small (SHOTLIST2.md)
GB = 9.81 / TL.BIG                                                    # the scene stands for one that is BIG times as large: things fall that much slower in it, that is what makes it look heavy


class DigInB(DigIn):
    """ea1b: the same hole, but a heavy rover: comes in slower, breaks in with its weight, swings out, digs in long slow bursts"""
    B = OV.BURSTS_B
    def __init__(s):
        super().__init__(); B = s.B; s.x = path([(-1, -1.62, 0), (0, -1.12, 0), (1.70, -0.235, 0), (2.20, -0.060, 0), (2.62, -0.018, 0), (B[0][0], -0.018, 0), (B[0][1], -0.010, 0), (B[1][0], -0.010, 0), (B[1][1], -0.004, 0), (B[2][0], -0.004, 0), (B[2][1], 0, 0), (9, 0, 0)]); S_ = OV.SIGH_B
        s.d = path([(-1, FLAT, FLAT), (1.86, FLAT, FLAT), (2.30, -0.0275, -0.005), (2.56, -0.0235, -0.0085), (2.80, -0.026, -0.007), (B[0][0], -0.026, -0.007), (B[0][1], -0.040, -0.015), (B[1][0], -0.040, -0.015), (B[1][1], -0.054, -0.028), (B[2][0], -0.054, -0.028), (B[2][1], -0.064, -0.040), (S_, -0.064, -0.040), (S_ + 0.34, -0.0702, -0.0462), (S_ + 0.62, -0.069, -0.045), (9, -0.069, -0.045)])
    def at(s, t):
        g = s.gas(t); f, r = s.d(t)[:2]; q = 0.0007 * g; shake = np.array([[math.sin(47 * t + 2 * i + 3 * k) + math.sin(33 * t + 5 * i + k) for i in range(3)] for k in range(2)]) * q / 2 + np.array([[1], [-1]]) * 0.0013 * g * math.sin(13 * t); x = float(s.x(t)[0]); go = 0.0009 * math.sin(6 * x / RW) * up(1.8 - t, 0, 0.3); return x + 0.0008 * g * math.sin(19 * t), sides([f, (f + r) / 2, r]) + shake + go, math.degrees((x + 1.12) / RW) + float(s.w(t)[0])


class ClimbB(Climb):
    """ea7b: the same way out, slower at the beginning, wheels turn clearly"""
    def __init__(s):
        super().__init__(); s.s = path([(0, 0, 0), (OV.TAUT_B, 0, 0), (OV.LOOSE_B, 0.006, 0), (OV.LOOSE_B + 0.13, 0.026, 0), (OV.LOOSE_B + 0.45, 0.030, 0)] + [(t, x, 0) for t, x in OV.ROLL_B]); s.t0 = DigInB().at(8.9)[2]; s.slip = path([(0, 0, 0), (OV.HELP_B, 0, 0), (OV.LOOSE_B, 150, 0), (OV.LOOSE_B + 1.8, 330, 0), (10, 330, 0)])
    def at(s, t):
        g = s.way(t); low = np.array([[np.interp(g, s.S, s.L[:, k, i]) for i in range(3)] for k in range(2)]); n = up(t, OV.TAUT_B, OV.LOOSE_B) * (1 - up(t, OV.LOOSE_B, OV.LOOSE_B + 1.2)); return g, low + np.array([-0.0015, 0, 0.0015]) * n, s.t0 + math.degrees(g / RW) + float(s.slip(t)[0])


@shot("ea1b_stuck", spp=8, noise=0.05, ev=0.45)
def ea1b_stuck(o):
    p = Place([(DigInB(), 8.0)], small=True); d = p.drive; tm = lambda t: p.m.ev["cock0"]; cam = Cam([(0, (0.56, -1.02, 0.185), (-0.13, 0.02, 0.115), 30, 11.0, (-0.05, -0.2, 0.1)), (2.6, (0.50, -0.88, 0.150), (-0.10, 0.02, 0.100), 30, 11.0, (0.05, -0.2, 0.08)), (5.8, (0.40, -0.75, 0.100), (-0.095, 0.0, 0.075), 30, 11.0, (0.05, -0.2, 0.05)), (8, (0.36, -0.69, 0.092), (-0.080, 0.0, 0.070), 30, 11.0, (0.05, -0.2, 0.05))], shake=lambda t: tuple(np.array(quake(t, 2.12, 0.003, 0.6)) + 0.0006 * d.gas(t) * np.array([math.sin(41 * t), 0, math.sin(53 * t)]))); G_ = []
    for b, (a, e, rev) in enumerate(d.B):
        for sd in (-1, 1):
            for k, x in enumerate(AX):
                n = (1100, 3200, 4600)[b] if sd < 0 else (600, 1700, 2500)[b]; v = (1.30, 1.62, 1.92)[b] * (1.0 if k == 2 else 0.75); q = 300 + 10 * b + k + (sd > 0) * 5; bg = (0.0036, 0.0052, 0.0066)[b]
                G_.append(gust((x - 0.070, sd * TY, 0.022), (-0.80, 0.02 * sd, 0.95), v, 0.17, int(n * (1.6 if k == 2 else 0.7)), a + 0.06, e - a - 0.08, bg, q, g_=GB, lo=0.0006)); G_.append(gust((x - 0.045, sd * (TY + 0.034), 0.014), (-0.62, 0.42 * sd, 0.85), v * 0.62, 0.22, int(n * 0.6), a + 0.06, e - a - 0.08, bg * 0.75, q + 100, 0.010, g_=GB, lo=0.0006))
    G_.append(gust((0.10, -TY, 0.004), (0.5, -0.2, 0.7), 0.42, 0.6, 500, 2.10, 0.08, 0.003, 17, 0.03, g_=GB, lo=0.0006)); cl = Streaks(G_); quick(); rp = Cord2(cam.c, 1.3)
    def fr(i):
        t = i / FPS; p.rover(i); p.soil.set(t, sum(up(t, a, b, lin) * w for (a, b, _), w in zip(d.B, (0.25, 0.35, 0.40)))); cam.set(t); J = p.m.joints(tm(t)); J.pop("rover"); p.L.set(J, off=OFF); p.dart(i, tm); q = p.line(t, tm(t)); rp.set(F.clean_rope(q, 0.02), q[33]); cl.set(t)
    fr.marks = lambda i: dict(rover=tuple(p.A(i / FPS) @ Vector((-0.05, 0, 0.3)))); return fr


class Kick(Stand):
    """the stuck rover when it fires: rocks a few times in its hole. w = second of the shot -> second of the rocking"""
    def __init__(s, w): super().__init__(); s.w = w
    def pose(s, t):
        M, h, q = super().pose(t); a = s.w(t); k = 0 if a <= 0 else math.exp(-3.6 * a) * math.sin(2 * math.pi * 3.0 * a); return M @ T(-0.0042 * k, 0, 0) @ T(-0.268, 0, 0) @ R("Y", -0.85 * k) @ T(0.268, 0, 0), h, q


def tremble(L, amp, turn):
    """the long springs swing like strings between their two hooks (the hooks stay where they are). amp in mm of the launcher"""
    c, q = math.cos(math.radians(34)), math.sin(math.radians(34))
    for k, nm in enumerate("lrm"):
        o = bpy.data.objects.get("base_coil_" + nm)
        if o is None or amp < 1e-3: continue
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); z = v[:, 0] * c + v[:, 2] * q; u = (z - z.min()) / max(float(np.ptp(z)), 1e-6); w = np.sin(np.pi * u) * amp / 1000; a, b = math.sin(turn + 1.9 * k), 0.6 * math.cos(1.3 * turn + k); v[:, 0] -= q * w * a; v[:, 2] += c * w * a; v[:, 1] += w * b; o.data.vertices.foreach_set("co", v.ravel()); o.data.update()


@shot("ea3b_shot", spp=8, noise=0.05, ev=0.45, quick=[(130, 152, 16), (153, 168, 8)])
def ea3b_shot(o):
    """near on the springs, back until the whole rover is there (0 to 111). Cut: very near, tension. BANG at 130 in slow motion, springs, sled and dart can be followed; then the camera goes with the dart"""
    CUT, GO, SEP = OV.CUT_B, OV.GO_B, OV.LEFT_B; rate = lambda t: 0.45 * min(t, 6.2) + 0.28 * max(t - 6.2, 0)          # everything that is not the dart also moves slowly
    dust = lambda t: rate(t) - rate(GO) if t > GO else -1.0; after = lambda t: rate(t) - rate(SEP) if t > SEP else 0.0
    d = Kick(after); p = Place([(DigInB(), 8.0), (d, 0.2)], small=True); quick(); e = p.m.ev; p.soil.set(0); raw = p.m; ms = (Steady(raw), raw); r, sep = e["release"], e["sep"]
    old = F.tmap([(0, e["cock0"]), (0.25, e["cock0"]), (OV.DRAWN_B, e["cocked"]), (OV.DRAWN_B + 0.35, e["cocked"]), (OV.DRAWN_B + 0.75, e["fire0"]), (5.45, r)]); v0 = (sep - r) / (SEP - GO); tau = 0.22; v1 = (0.062 - v0 * tau) / (9.0 - SEP - tau); aim = F.tmap([(CUT, old(CUT)), (GO, r), (SEP, sep)])
    def tm(t): return old(t) if t < CUT else aim(t) if t <= SEP else sep + v1 * (t - SEP) + (v0 - v1) * tau * (1 - math.exp(-(t - SEP) / tau))          # leaves the rail at the speed it had on it, then time brakes softly
    m = lambda x, y, z: tuple(EDGE + (np.array([x, y, z]) - EDGE) / TL.BIG)      # a point that was meant for the large launcher
    A0 = np.array(d.pose(0)[0]); fly = bpy.data.objects.new("fly", None); D.coll("DART").objects.link(fly); p.d.root.parent = fly
    def rocking(t):
        a = after(t); push = 0.45 * math.sin(math.pi * lin((t - GO) / (SEP - GO))) ** 2 if GO < t < SEP else 0.0; k = -push if a <= 0 else 2.6 * math.exp(-4.2 * a) * math.sin(2 * math.pi * 4.6 * a); c = np.array([0.075, 0, O2.DECK / 1000]); return np.array(T(*c)) @ np.array(R("Y", k)) @ np.array(T(*(-c)))
    rock = lambda t: Matrix(rocking(t) @ p.MINI); ride = lambda t: Matrix(A0 @ rocking(min(t, SEP)) @ p.MINI)          # the dart goes with the rail until it leaves it
    fly.matrix_basis = ride(0)          # keyed() writes only place and turn: without this a piece that starts at 131 to 141 has a dart without its scale
    mm = np.diag([0.001] * 3 + [1.0]) @ MT(OFF); at = lambda t, a=80.0: (np.array(ride(t)) @ mm @ raw.dart(tm(t)) @ [a, 0, 0, 1])[:3]; base = lambda t: np.array(d.pose(t)[0]) @ np.array(rock(t)) @ mm
    near = lambda t, back, lens, c, f=4.0: (t, tuple(at(t) + c), tuple(at(t) + back), lens, f, tuple(at(t)))
    cam1 = Cam([(0, m(-0.30, -0.98, 0.42), m(0.05, 0.04, 0.240), 42, 9.0, m(0.02, 0, 0.36)), (2.6, m(-0.26, -1.02, 0.41), m(0.05, 0.04, 0.235), 42, 9.0, m(0.02, 0, 0.36)), (5.15, (0.075, -1.02, 0.150), (-0.035, 0.0, 0.130), 38, 11.0, (0.1, -0.1, 0.2)), (5.71, (0.080, -1.01, 0.150), (-0.028, 0.0, 0.132), 38, 11.0, (0.1, -0.1, 0.2))])
    N0, N1 = m(0.12, -0.92, 0.385), m(0.10, -0.80, 0.360); cam2 = Cam([(CUT, N0, m(0.020, 0.05, 0.222), 42, 9.0, m(0.0, 0.02, 0.22)), (GO, N1, m(0.020, 0.05, 0.226), 42, 9.0, m(0.0, 0.02, 0.22)), (GO + 0.28, m(0.11, -0.80, 0.360), m(0.040, 0.05, 0.236), 42, 9.0, m(0.05, 0.02, 0.24)), (SEP + 0.10, m(0.20, -0.82, 0.375), m(0.20, 0.05, 0.340), 42, 9.0, tuple(at(SEP + 0.10))), near(6.75, (-0.052, 0, -0.016), 42, (0.02, -0.36, -0.045), 7.0), near(7.70, (-0.050, 0, -0.012), 42, (-0.05, -0.36, -0.005)), near(9.0, (-0.020, 0, -0.006), 40, (-0.128, -0.282, 0.044))], shake=lambda t: tuple(np.array(quake(t, GO, 0.0013, 0.35)) + np.array(quake(t, SEP - 0.16, 0.0026, 0.55)))); rp = Cord2(cam2.c, 2.6, 0.9)
    deck = lambda x, y: np.where((np.asarray(x) < 0.17) & (np.asarray(x) > -0.35) & (np.abs(y) < 0.158), 0.0715 - 0.067 * (np.asarray(x) - 0.12), 0.0); G_ = [gust((x, y, 0.0755 - 0.067 * (x - 0.12)), (-0.15 + 0.5 * (x - 0.08), 2.2 * (y - 0.02), 1.0), 0.95, 0.42, 900, 0.015 + 0.008 * k, 0.05, 0.0024, 500 + k, 0.024, g_=GB, lo=0.0005, floor=deck) for k, (x, y) in enumerate(((0.02, -0.06), (0.02, 0.06), (0.10, -0.075), (0.10, 0.10), (0.14, 0.0), (0.06, -0.11), (0.13, -0.10)))]
    G_ += [gust(tuple((np.array(ride(0)) @ mm @ [x, 140.0, z, 1])[:3]), (0.35, -0.25, 0.9), 0.42, 0.5, 260, 0.01 + 0.03 * k, 0.04, 0.0009, 530 + k, 0.010, g_=GB, lo=0.0002, floor=deck) for k, (x, z) in enumerate(((-90, 20), (0, 78), (90, 138), (175, 196)))]; cl = Streaks(G_); hub = lambda t: up(t, CUT + 0.10, GO)
    def fr(i):
        t = i / FPS; near_ = t >= CUT - 1e-6; p.m = ms[int(t > OV.DRAWN_B + 0.2)]; c = (cam2 if near_ else cam1).set(t); bpy.context.scene.camera = c; p.rover(i); moving(p.mini, i, rock); moving(fly, i, ride); p.launcher(i, tm); p.dart(i, tm); T_ = tm(t); q = np.c_[p.m.rope(T_), np.ones(len(p.m.rope(T_)))]; B = base(t); w = (q @ B.T)[:, :3] * 1000; tail = (np.array(ride(t)) @ mm @ np.r_[(p.m.dart(T_) @ [163.5, 1.5, -3.0, 1])[:3], 1])[:3] * 1000; n_ = len(w); free = False
        if near_: tremble(p.L, 0.12 + 0.75 * hub(t) if t < GO else 0.2 if t < SEP - 0.16 else 3.4 * math.exp(-3.0 * (rate(t) - rate(SEP - 0.16)) * 2.2), 58 * t if t < GO else 95 * (rate(t) - rate(SEP - 0.16)))
        if t <= GO + 0.02: u = np.linspace(0, 1, n_ - 10)[:, None]; q = np.vstack([w[:10], w[10] * (1 - u) + tail * u]); lip = q[33].copy()
        else:                                                          # over the roller at the tip of the rail as soon as the dart's tail has passed it; the data's own point wanders along the rail
            lip = (B @ np.array([235.9, 140.0, 230.2, 1.0]))[:3] * 1000; along = (lip - w[10]) / np.linalg.norm(lip - w[10]); free = float((tail - lip) @ along) > 3.0; q = np.vstack([w[:11], [lip], [tail]] if free else [w[:11], [tail]]); lip = lip if free else tail
        q = F.clean_rope(q, 0.02); k = int(np.linalg.norm(q - lip, axis=1).argmin())
        if free:
            a, b = lip, tail; L_ = np.linalg.norm(b - a); w0 = up(L_, 4.0, 70.0); n = np.linspace(0, 1, 220)[:, None]; dr = (b - a) / max(L_, 1e-3); y = np.array([0, 1.0, 0]); z = np.cross(dr, y); amp = (np.sin(np.pi * n) ** 0.8) * min(17.0 / TL.BIG, 0.085 * L_) * w0; ph = 2 * np.pi * n * max(L_ / (62.0 / TL.BIG), 1.2) - 16.0 * (0.31 + 0.30 * (t - 5.76)); q = np.vstack([q[:k], a + (b - a) * n - np.array([0, 0, 1.0]) * 0.05 * L_ * w0 * 4 * n * (1 - n) + amp * np.sin(ph) * z + amp * 0.9 * np.cos(ph) * y + amp * 0.55 * np.sin(ph) * dr])
        rp.cam = c; rp.set(q, lip, cam=c.location); cl.set(dust(t))
    def marks(i): t = i / FPS; return dict(dart=tuple(at(t)), nose=tuple(at(t, 0.0)), tail=tuple(at(t, 160.0)))
    fr.marks = marks; return fr


@shot("ea7b_pull", spp=8, noise=0.05, ev=0.45, quick=[(43, 46, 12), (47, 54, 4), (98, 105, 4)])
def ea7b_pull(o):
    d = ClimbB(); p = Place([(DigInB(), 8.0), (d, 10.0)], dart=False, small=True); m = p.m; e = m.ev; g = np.linspace(e["rover0"], e["rover1"], 4000); gx = np.array([m.joints(q)["rover"] for q in g]) / 1000 / TL.BIG; early = F.tmap([(0, e["tow0"] + 0.5), (OV.TAUT_B, e["taut"]), (OV.LOOSE_B, e["tension40"])])
    def tm(t): return early(t) if t < OV.LOOSE_B else float(np.interp(max(d.way(t) - d.way(OV.LOOSE_B), 0), gx, g))
    tie = EDGE + (np.array([4.794, 0.174, 0.0]) - EDGE) / TL.BIG; tie[2] = 0.014; fl = ground(p.f, 0.2, 3.0, -0.5, 0.6, 0.012); cam = Cam([(0, (0.60, -0.90, 0.215), (0.03, 0.0, 0.130), 34, 11.0, (0.12, -0.2, 0.1)), (OV.TAUT_B, (0.57, -0.86, 0.205), (0.02, 0.0, 0.130), 34, 11.0, (0.10, -0.2, 0.10)), (OV.LOOSE_B, (0.53, -0.79, 0.185), (0.01, 0.0, 0.125), 34, 11.0, (0.10, -0.2, 0.08)), (5.6, (0.58, -0.79, 0.185), (0.06, 0.0, 0.130), 34, 11.0, (0.2, -0.2, 0.08)), (9.0, (1.06, -0.82, 0.200), (0.50, 0.0, 0.140), 34, 11.0, (0.65, -0.2, 0.08)), (10, (1.12, -0.83, 0.200), (0.555, 0.0, 0.140), 34, 11.0, (0.7, -0.2, 0.08))], shake=lambda t: tuple(np.array(quake(t, OV.TAUT_B, 0.0016, 0.35)) + np.array(quake(t, OV.LOOSE_B + 0.02, 0.0060, 0.6)))); rp = Cord2(cam.c, 3.6, 1.0); G_ = []; quick()
    for sd in (-1, 1): G_ += [gust((AX[2] - 0.075, sd * TY, 0.0), (-0.8, 0, 0.7), 0.44, 0.3, 1100, OV.HELP_B + 0.1, 2.8, 0.0026, 61 + sd, g_=GB, lo=0.0006), gust((AX[0] - 0.075, sd * TY, -0.01), (-0.8, 0.2 * sd, 0.8), 0.36, 0.3, 600, OV.HELP_B + 0.1, 2.4, 0.0024, 66 + sd, g_=GB, lo=0.0006), gust((AX[0] + 0.16, sd * TY, 0.012), (0.5, 0.1 * sd, 0.5), 0.24, 0.5, 420, OV.LOOSE_B + 0.6, 1.8, 0.0028, 71 + sd, 0.025, g_=GB, lo=0.0006)]
    def line(t):
        q = p.line(t, tm(t)); lip = q[33].copy(); a = lip / 1000; L0 = np.linalg.norm(tie - a); sl = 0.150 - 0.030 * up(t, 0, OV.TAUT_B - 0.26) - 0.120 * up(t, OV.TAUT_B - 0.26, OV.TAUT_B, lambda u: lin(u) ** 1.4); n = 90; h = hang(a, tie, L0 * (1 + sl), n, lambda x, y: fl(np.clip(x, 0.2, 3.0), np.clip(y, -0.5, 0.6)) + 0.0045); u = np.linspace(0, 1, n); shiver = 0.0014 * up(t, OV.TAUT_B - 0.1, OV.TAUT_B + 0.2) * (1 - 0.75 * up(t, OV.LOOSE_B, OV.LOOSE_B + 1)); h[:, 2] += shiver * np.sin(np.pi * u * 5) * math.sin(97 * t) + (math.exp(-2.6 * (t - OV.TAUT_B)) * (0.026 * math.sin(30 * (t - OV.TAUT_B)) * np.sin(np.pi * u) + 0.022 * np.sin(np.pi * u) ** 0.5 * np.sin(5 * np.pi * u - 38 * (t - OV.TAUT_B))) * up(t, OV.TAUT_B, OV.TAUT_B + 0.05) if t > OV.TAUT_B else 0); return np.vstack([q[:33], h * 1000]), lip
    # the line tears itself out of the dust: a low, narrow spray only where it lay, every bit at the moment when the line leaves the ground there
    low = lambda x, y: fl(np.clip(x, 0.2, 3.0), np.clip(y, -0.5, 0.6)); lift = {}
    for t in np.r_[0.1:1.6:0.25, OV.TAUT_B - 0.30:OV.TAUT_B + 0.01:0.01]:
        h = line(t)[0][33:] / 1000; on = h[:, 2] < low(h[:, 0], h[:, 1]) + 0.0065
        for x in np.arange(0.30, 1.9, 0.02):
            k = int(np.abs(h[:, 0] - x).argmin())
            if on[k]: lift[round(float(x), 2)] = (max(t, OV.TAUT_B - 0.20), h[k])
    for k, (x, (t, h)) in enumerate(sorted(lift.items())):
        for n, v, big, lo, sd in ((18, 0.90, 0.0052, 0.0016, 540), (40, 0.62, 0.0014, 0.0006, 740)): G_.append(gust((h[0], h[1], float(low(h[0], h[1])) + 0.003), (0.05, 0.05, 1.0), v, 0.20, n, t, 0.05, big, sd + k, 0.004, g_=GB, lo=lo, floor=lambda x, y: low(x, y) - 0.002))
    for sd in (-1, 1): G_ += [gust((x - 0.07, sd * TY, 0.0), (-0.85, 0.15 * sd, 0.9), 1.25, 0.28, 1500, OV.LOOSE_B - 0.02, 0.40, 0.0064, 570 + k + 4 * (sd > 0), g_=GB, lo=0.0006) for k, x in enumerate(AX)]
    cl = Streaks(G_)
    def fr(i): t = i / FPS; p.rover(i); p.soil.set(t); p.launcher(i, tm); cam.set(t); q, lip = line(t); rp.set(F.clean_rope(q, 0.02), lip); cl.set(t)
    fr.marks = lambda i: dict(lip=tuple(line(i / FPS)[1] / 1000)); return fr
