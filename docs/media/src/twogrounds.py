"""What the film r_two_grounds needs: the same dart with the same line on two soils, both cut open along the near drill. Metres, the line pulls to the left (-x).

Calculated: how far the drills are in at every second (docs/next_version/drill_bite/timeline/measured.json, written by turning/turned.py: the second team's sum, the soil in the middle of 160,
up to 90 s, line 1 N and then 2 N; "dug bed" and "settled loam"), and from that the pose: arms on their stops, the dart stands on the edge of its nose and on its drills (as in kedge/entry37.py);
the drill goes only along itself and takes the dart with it. Drawn: how fast the drills turn (in reality 60 times or more for this), the soil, grass, roots, stones, crumbs."""
import json, math, os, bpy
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import gs_env as E, gs_mats as G, gs_models as D
from scoopcut import Stones, ss, rgb, attr
from drillcut import CUT, material, half, LONG
STOP, TOUCH, REST = 49.75, 18.2, 11.1                        # arm angles: on the stop, points on the ground, folded
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
T_ = np.arange(0, 8.0 + 1e-9, 1 / 48)                        # film seconds at which everything is worked out


def lean(arm, L):
    """how far the tail stands up (degrees): nose edge on the ground, L of the drill in the ground"""
    f = lambda p: (LONG - L) * math.sin(math.radians(arm - p)) - 0.028 * math.sin(math.radians(p)) - 0.032 * math.cos(math.radians(p)); lo, hi = 0.0, arm
    if f(0.0) <= 0: return 0.0
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo


class Way:
    """arm, depth, pose of the dart at every film second; clock: (film second, second of the calculation) pairs"""
    def __init__(s, ground, clock, nose, turns=1.7):
        J = json.load(open(os.path.join(REPO, "docs/next_version/drill_bite/timeline/measured.json"))); t = np.interp(T_, *np.array(clock, float).T); q = np.interp(t, J["t"], J["data"][ground + "|second|90 s, rope"]["q"][1]) / 1000; s.L = np.maximum.accumulate(gaussian_filter1d(q, 9)) * ss(TOUCH - 0.5, TOUCH + 4, np.interp(t, [0, 1.1, 3.4], [REST, TOUCH, STOP]))
        s.arm = gaussian_filter1d(np.interp(t, [0, 1.1, 3.4], [REST, TOUCH, STOP]), 3); s.L[s.arm < TOUCH] = 0; s.phi = gaussian_filter1d(np.array([lean(a, l) for a, l in zip(s.arm, s.L)]), 2); on = np.interp(t, [0.3, 1.0], [0, 1]) * np.interp(T_, [7.3, 7.7], [1, 0]); s.turn = -np.cumsum(on) * 360 * turns / 48
        r = np.radians(s.phi); piv = np.c_[-(0.028 * np.cos(r) - 0.032 * np.sin(r)), 0.028 * np.sin(r) + 0.032 * np.cos(r)]; a = np.radians(s.arm - s.phi); s.dir = np.c_[-np.cos(a), -np.sin(a)]; tip = piv + LONG * s.dir; x = np.full(len(T_), float(nose)); k0 = int(np.argmax(t >= 3.4))
        for k in range(k0 + 1, len(T_)): x[k] = x[k - 1] + (s.L[k] - s.L[k - 1]) * 0.5 * (s.dir[k, 0] + s.dir[k - 1, 0]) - (tip[k, 0] - tip[k - 1, 0])          # the point goes along the drill
        s.nose = x; s.piv = piv + np.c_[x, 0 * x]; s.tip = s.piv + LONG * s.dir; s.ent = s.piv[:, 0] + (s.piv[:, 1] / np.maximum(-s.dir[:, 1], 0.05)) * s.dir[:, 0]
    def at(s, v, t): v = np.asarray(v); return np.interp(t, T_, v) if v.ndim == 1 else np.array([np.interp(t, T_, c) for c in v.T])
    def root(s, t):
        """the dart (its own frame, mm) in the scene (mm)"""
        p = math.radians(float(s.at(s.phi, t))); c, q = math.cos(p), math.sin(p); M = np.array([[-c, 0, q, 0], [0, -1, 0, 0], [q, 0, c, 0], [0, 0, 0, 1.0]]); e = M @ [22.0, 0, -21.0, 0]; M[:3, 3] = [1000 * float(s.at(s.nose, t)) - e[0], 0, -e[2]]; return M


STYLE = dict(bed=dict(seed=9, rough=0.42, grain=0.00062, lumps=3000, lump=(0.0009, 0.0019), heap=0.0052, up=0.0046, stones=13, roots=((0.098, 1, 0.060), (-0.118, -1, 0.055)), thin=0, wet=0.45,
                      pal=[("#6b4d34", 0.014), ("#7c5a3c", 0.013), ("#5d4330", 0.010), ("#8e6a47", 0.016), ("#74543a", 0.012), ("#a37d55", 0.018), ("#8a6746", 0.09)], top=("#6f5037", "#87643f"), crumbs=26000, biggest=0.0042),
             lawn=dict(seed=15, rough=0.13, grain=0.00050, lumps=500, lump=(0.0006, 0.0006), heap=0.0012, up=0.0016, stones=9, roots=((0.110, 1, 0.075), (0.085, 1, 0.060), (-0.105, -1, 0.070), (-0.080, 1, 0.050), (0.030, 1, 0.058), (-0.125, 1, 0.060)), thin=95, wet=0.2,
                      pal=[("#4f3a28", 0.016), ("#5a4330", 0.016), ("#6b5038", 0.020), ("#7d6044", 0.022), ("#8d6d4c", 0.09)], top=("#54402c", "#66503a"), crumbs=15000, biggest=0.0016))


class Ground:
    X0, X1, DEEP = -0.150, 0.168, 0.150
    def __init__(s, style, way):
        o = s.o = STYLE[style]; s.way = way; r = s.r = np.random.default_rng(o["seed"]); before = set(bpy.data.objects); n_ = "g_" + style; s.m = [material(n_ + k, k) for k in ("grain", "wall", "top")]; G_ = o["grain"]
        s.f = E.Field(o["seed"], step=0.0009, rough=o["rough"], flat=[(-0.30, 0.30, -0.016, 0.016, -0.0008, 0.020)]); s.h0 = lambda x, y=CUT: s.f.z(x, np.full(np.shape(x), y) if np.isscalar(y) else y, False)
        k = np.arange(0, len(T_), 12); s.path = np.vstack([way.piv[i] + way.dir[i] * u for i in k for u in np.linspace(0.035, LONG, 24)]); s.pt = cKDTree(s.path)          # wherever the drill comes along
        rm = G.plain("root", "#b08d62", 0.7, 0.3, tex=0.8); s.roots = []
        def root(p, r0, r1):
            q = np.c_[p[:, 0], CUT - 0.0002 + 0.0004 * np.sin(np.arange(len(p)) * 0.5), p[:, 1]] * 1000; v, f = D.tube(D.smooth_path(q, 3), np.linspace(r0, r1, 3 * (len(p) - 1) + 1), 7); obj_("root", D.mesh("root", v * 0.001, f, rm, smooth=80)); s.roots.append(p)
        obj_ = lambda nm, me: D.obj(nm, me, "ENV")
        def grow(x, side, L, wob, r0, z=None):
            p = [np.array([x, float(s.h0(np.array([x]))[0]) + 0.0005 if z is None else z])]; a = -math.pi / 2 + side * 0.25
            for i in range(int(L / 0.002)): a += r.normal(0, wob) + (-math.pi / 2 + side * 0.55 - a) * 0.03; p.append(p[-1] + 0.002 * np.array([math.cos(a), math.sin(a)]))
            p = np.array(p); ok = s.pt.query(p)[0] > 0.0115; n = len(p) if ok.all() else int(np.argmin(ok))
            if n > 6: root(p[:n], r0, r0 * 0.25)
        for x, side, L in o["roots"]: grow(x, side, L, 0.16, r.uniform(0.5, 0.75))
        for _ in range(o["thin"]): grow(r.uniform(s.X0, s.X1), r.choice([-1, 1]), 0.012 + 0.045 * r.random() ** 1.6, 0.26, r.uniform(0.10, 0.24))
        st, k = [], 0; big = s.roots[:len(o["roots"])]
        while len(st) < o["stones"] and k < 4000:
            k += 1; q = r.uniform([s.X0 + 0.01, -s.DEEP + 0.008], [s.X1 - 0.01, -0.009]); a = 0.0022 + 0.0048 * r.random() ** 2.2
            if s.pt.query(q)[0] < a + 0.013 or q[1] > -a - 0.002 or any(np.hypot(*(q - p)) < a + b + 0.012 for p, b in st) or any(np.hypot(*(q - p).T).min() < a + 0.002 for p in big): continue
            st.append((q, a))
        sm = E.stone_mat()
        for i, (q, a) in enumerate(st): v, f = E.ico(4, 860 + i + o["seed"], 0.13, 0.75, 2.4); b = obj_("stone", D.mesh("stone", v * a, f, sm, smooth=0)); b.data.shade_smooth(); b.location = (q[0], CUT + 0.15 * a, q[1]); b.rotation_euler = (0, r.uniform(0, 6.28), 0)
        # grains and lumps of the cut face
        a, b = np.arange(s.X0, s.X1, G_), np.arange(-s.DEEP, 0.006, G_); H = np.stack(np.meshgrid(a, b), -1).reshape(-1, 2) + r.uniform(-0.3, 0.3, (len(a) * len(b), 2)) * G_; H = H[H[:, 1] < s.h0(H[:, 0]) - 0.3 * G_]; n = o["lumps"]; P = r.uniform([s.X0, -s.DEEP], [s.X1, 0], (n, 2)); a = o["lump"][0] + o["lump"][1] * r.random(n) ** 3; k = P[:, 1] < s.h0(P[:, 0]) - a; P, a = P[k], a[k]; keep = np.ones(len(P), bool); T = cKDTree(P)
        for i in np.argsort(-a):
            if keep[i]: j = np.array(T.query_ball_point(P[i], 2 * a[i])); j = j[j != i]; keep[j[a[j] <= a[i]]] = False
        P, a = P[keep], a[keep]; d, i = cKDTree(P).query(H); H = H[d > 0.8 * a[i]]
        for q, b in st: H, k = H[np.hypot(*(H - q).T) > 0.78 * b], np.hypot(*(P - q).T) > b + 0.6 * a; P, a = P[k], a[k]
        s.P = np.vstack([H, P]); n, k = len(H), len(P); s.size = np.r_[G_ * np.clip(r.normal(0.64, 0.12, n), 0.4, 1.1), a]; s.y = np.r_[r.uniform(0.0001, 0.0009, n), 0.0003 + 0.3 * a]; w = -(s.P[:, 1] - s.h0(s.P[:, 0]) + 0.0018 * np.sin(s.P[:, 0] * 31 + o["seed"]) + 0.0011 * np.sin(s.P[:, 0] * 83 + 1.7) + 0.0006 * r.standard_normal(n + k)); c = np.array([rgb(h) for h, _ in o["pal"]])[np.clip(np.searchsorted(np.cumsum([t for _, t in o["pal"]]), w), 0, len(o["pal"]) - 1)]
        s.plain = c.copy(); u = r.random(n + k); v = o["wet"]; c = c * r.uniform(1 - 0.6 * v, 1 + 0.45 * v, n + k)[:, None]; c[u < 0.02] = rgb("#2e2119"); c[u > 0.988] = rgb("#c9ab82"); s.g = Stones("grains", n + k, s.m[0], r); s.g.tone(np.clip(c, 0, 0.9)); s.jit = r.normal(0, 1, (n + k, 3))
        # when does the drill reach a grain, and where does it stand then
        s.t0 = np.full(n + k, 1e9); s.ax = np.zeros((n + k, 2))
        for i in range(0, len(T_), 2):
            if way.L[i] <= 0: continue
            q = s.P - way.tip[i]; b = way.dir[i]; back = -(q @ b); side = np.abs(q[:, 0] * b[1] - q[:, 1] * b[0]); hit = (s.t0 > 1e8) & (back > -0.0005) & (back < LONG) & (side < half(LONG - back) + 0.0008); s.t0[hit] = T_[i]; s.ax[hit] = -b
        # the ground, the wall behind the grains, loose crumbs
        X = E.graded(0.0, 0.0011, 0.170, 60.0, 1.10); Y = E.graded(0.0, 0.0011, 0.10, 60.0, 1.07); Y = Y[Y >= -1e-9] + CUT + 0.0006; s.gx, s.gy = np.meshgrid(X, Y); s.base = np.where(s.gy < CUT + 0.004, s.f.z(s.gx, s.gy, False), s.f.z(s.gx, s.gy)); nx, ny = len(X), len(Y); i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]
        s.top = obj_("ground_" + style, D.mesh("ground", np.c_[s.gx.ravel(), s.gy.ravel(), s.base.ravel()], np.stack([i, i + 1, i + nx + 1, i + nx], -1).reshape(-1, 4), s.m[2], smooth=0)); s.top.data.shade_smooth(); v = s.f._s(s.f.a2, s.gx * 8, s.gy * 8, 0.02).ravel(); m = np.clip(0.5 + 0.25 * v, 0, 1)[:, None]; attr(s.top.data, "tone", "FLOAT_COLOR", "color", np.c_[rgb(o["top"][0]) * m + rgb(o["top"][1]) * (1 - m), np.ones(len(v))]); attr(s.top.data, "glow", "FLOAT", "value", np.zeros(len(v)))
        s.wx, s.wt = np.arange(s.X0 + 0.002, s.X1 - 0.002, 0.0012), np.linspace(0, 1, 120); a, b = len(s.wx), len(s.wt); i = np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]; s.wall = obj_("wall_" + style, D.mesh("wall", np.zeros((a * b, 3)), np.stack([i, i + a, i + a + 1, i + 1], -1).reshape(-1, 4), s.m[1], smooth=0)); s.wall.data.shade_smooth(); attr(s.wall.data, "glow", "FLOAT", "value", np.zeros(a * b))
        n = o["crumbs"]; s.lx, s.ly = r.uniform(-0.17, 0.17, n), CUT + 0.0008 + 0.28 * r.random(n) ** 1.7; q = 1 - 2.9; hi = o["biggest"]; s.ls = (0.00035 ** q + r.random(n) * (hi ** q - 0.00035 ** q)) ** (1 / q); s.ls[(np.abs(s.ly) < 0.034) & (s.ls > 0.0007)] = 0; s.lz = r.uniform(-0.25, 0.45, n); c = np.array([rgb(o["pal"][k][0]) for k in range(4)])[r.integers(0, 4, n)] * r.uniform(0.75, 1.25, n)[:, None]; s.l = Stones("loose", n, s.m[0], r); s.l.tone(np.clip(c, 0, 0.9))
        if style == "lawn":                                                                       # thin short grass behind the place where the dart stands, a few blades at the edge of the cut to both sides of it
            s.f.grass(5200, (-0.75, 0.75, 0.036, 1.1), lambda x, y: 0.35 + 0.6 * ss(0.04, 0.35, y), 0.026, 15, 31, "turf", 0.55, 1.1, 0.008, 0.0011); s.f.grass(20000, (-2.6, 2.6, 1.0, 3.2), lambda x, y: 0 * x + 0.9, 0.034, 18, 32, "turf_far", 0.7, 1.2, 0.02, 0.0020)
            s.f.grass(110, (-0.150, -0.112, CUT + 0.003, 0.03), lambda x, y: 0 * x + 0.8, 0.020, 8, 33, "turf_l", 0.5, 1.0, 0.004, 0.0009); s.f.grass(70, (0.142, 0.166, CUT + 0.003, 0.03), lambda x, y: 0 * x + 0.8, 0.020, 8, 34, "turf_r", 0.5, 1.0, 0.004, 0.0009)
        s.own = [b for b in set(bpy.data.objects) - before if b.name in bpy.context.scene.objects]
        x = s.lift_x = np.linspace(-0.16, 0.16, 640); lump = 0.8 + 0.35 * np.sin(x * 420 + 1) * np.sin(x * 157); full = np.interp(way.L, [0, 0.004, 0.054], [0, 0.2, 1.0]); s.lift_z = np.maximum.accumulate(o["heap"] * full[:, None] * np.exp(-((x[None] - way.ent[:, None]) / 0.013) ** 2) * lump, 0)
    def lift(s, x, y, t):
        k = min(int(round(t * 48)), len(T_) - 1); return np.interp(x, s.lift_x, s.lift_z[k], 0, 0) * (np.exp(-((y - CUT) / 0.0105) ** 2) + np.exp(-((y + CUT) / 0.0105) ** 2))
    def ground(s, x, y, t): return s.f.z(x, y, False) + s.lift(x, y, t)
    def set(s, t):
        u = ss(0.0, 0.30, t - s.t0); up = s.o["up"] * (1 + 0.45 * s.jit[:, 0]) * u; side = 0.0016 * s.jit[:, 1] * u; P = s.P + s.ax * up[:, None] + np.c_[-s.ax[:, 1], s.ax[:, 0]] * side[:, None]; top = s.ground(P[:, 0], CUT, t) + 0.0003; P[:, 1] = np.where(u > 0, np.minimum(P[:, 1], top - 0.3 * s.size), P[:, 1]); s.g.set(np.c_[P[:, 0], CUT + s.y, P[:, 1]], s.size)
        z = s.base + s.lift(s.gx, s.gy, t); me = s.top.data; me.vertices.foreach_set("co", np.c_[s.gx.ravel(), s.gy.ravel(), z.ravel()].astype(np.float32).ravel()); me.update(); h = s.ground(s.wx, CUT, t); zz = -s.DEEP + s.wt[:, None] * (h + s.DEEP)[None]; xx = np.broadcast_to(s.wx, zz.shape); _, k = cKDTree(P).query(np.c_[xx.ravel(), zz.ravel()]); me = s.wall.data
        me.vertices.foreach_set("co", np.stack([xx, np.full(xx.shape, CUT + 0.0007), zz], -1).astype(np.float32).ravel()); attr(me, "tone", "FLOAT_COLOR", "color", np.c_[s.plain[k] * 0.62, np.ones(len(k))]); me.update(); s.l.set(np.c_[s.lx, s.ly, s.ground(s.lx, s.ly, t) + s.ls * s.lz], s.ls)
    def show(s, on):
        for b in s.own: b.hide_render = not on


class Riders:
    """crumbs that come up in the thread and fall off beside the drill (n of them; long: how far they may ride, m)"""
    def __init__(s, g, t0, t1, n, long, seed):
        r = np.random.default_rng(seed); s.g, w = g, g.way; s.w = w; before = set(bpy.data.objects); s.b = np.sort(t0 + (t1 - t0) * r.random(n)); s.phi = r.uniform(-0.1, 1.45, n); s.size = 0.00045 + 0.0013 * r.random(n) ** 1.8; s.long = long * r.uniform(0.15, 1.0, n); s.n = n; s.dq, s.dr = np.clip(r.normal(0, 1.5, n), -2.6, 2.6), 1.7 * r.random(n) ** 1.5; s.lx, s.ly, s.hop = r.normal(0.0, 0.007, n), r.uniform(0.0075, 0.015, n), r.uniform(0.001, 0.006, n)
        s.o = Stones("riders", n, g.m[0], r); s.o.tone(np.clip(np.array([rgb(g.o["pal"][k][0]) for k in range(3)])[r.integers(0, 3, n)] * r.uniform(0.75, 1.25, n)[:, None], 0, 0.9)); s.own = [b for b in set(bpy.data.objects) - before if b.name in bpy.context.scene.objects]; g.own += s.own; s.s0, s.off = np.empty(n), np.empty(n)
        for i, b in enumerate(s.b):
            e = 1000 * (LONG - w.at(w.L, b)); c = 8.03 - 12 * (s.phi[i] - math.radians(w.at(w.turn, b))) / (2 * math.pi); s.s0[i] = min(c + 12 * math.ceil((e - c) / 12), 98.0); T = np.arange(b, min(b + 2.0, 8.0), 1 / 48); q = s.s0[i] + s.dq[i] + 12 * np.radians(w.at(w.turn, T) - w.at(w.turn, b)) / (2 * math.pi); k = (q < 48.5) | (q < e - 1000 * s.long[i]); s.off[i] = T[np.argmax(k)] if k.any() else T[-1]
    def at(s, i, t):
        w = s.w; q = s.s0[i] + s.dq[i] + 12 * math.radians(w.at(w.turn, t) - w.at(w.turn, s.b[i])) / (2 * math.pi); a = w.at(w.dir, t); up = np.array([a[1], -a[0]]); ft = 102.6 - q; core = max(0.4, 3.0 + 0.042 * (ft - 14.5) if ft > 14.5 else 0.21 * ft) + 0.35 * max(0.0, ft - 57.5) + 0.55 * s.size[i] * 1000 + s.dr[i]; p = w.at(w.piv, t) + q / 1000 * a + up * core / 1000 * math.sin(s.phi[i]); return np.array([p[0], CUT - core / 1000 * math.cos(s.phi[i]), p[1]])
    def set(s, t):
        P, S_ = np.zeros((s.n, 3)), np.zeros(s.n)
        for i in range(s.n):
            if t <= s.b[i]: continue
            S_[i] = s.size[i]; p = s.at(i, min(t, s.off[i]))
            if t > s.off[i]: k = np.array([p[0] + s.lx[i], CUT + s.ly[i]]); u = min(1.0, (t - s.off[i]) / (0.16 + 6 * s.hop[i])); z = float(s.g.ground(k[:1], k[1:], t)[0]) + 0.5 * s.size[i]; p = np.array([p[0] + (k[0] - p[0]) * u, p[1] + (k[1] - p[1]) * u, p[2] + (z - p[2]) * u * u + s.hop[i] * 4 * u * (1 - u)])
            P[i] = p
        s.o.set(P, S_)


class Cord:
    """from the tail: first loose on the ground, then one straight piece, 6 degrees upward"""
    def __init__(s, thick=1.3): s.t = thick
    def set(s, g, slack, t):
        w = s.t / 1000; a = (g.way.root(t) @ [172.0, 3.6, -1.1, 1])[:3] / 1000; l = np.linspace(0, 0.4, 240); P = np.c_[a[0] - l * math.cos(math.radians(6)), np.full(240, a[1]), a[2] + l * math.sin(math.radians(6))]
        if slack > 0: y = a[1] + 0.011 * np.sin(l * 34) * ss(0.02, 0.1, l); q = g.ground(P[:, 0], y, t) + 0.0022; low = q + (a[2] - q[0]) * np.exp(-(l / 0.011) ** 1.5); P[:, 1] = P[:, 1] * (1 - slack) + y * slack; P[:, 2] = P[:, 2] * (1 - slack) + low * slack
        for o in [o for o in bpy.data.objects if o.name.startswith("rope")]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        D.line_obj("rope", P * 1000, "LINE", s.t)
