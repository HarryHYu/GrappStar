"""What the film p_drill_cut needs: garden soil cut open along the near drill of the dart. Metres; the line pulls to the left (-x). The cut goes through the axis of the near drill (y = CUT),
the soil in front of it is taken away, dart and drill are whole.

From the project's own numbers: arm angle and turns against time (data/mission.npz), arm axle 32 mm above the ground, drill 102.6 mm long, 49.75 degrees fully out, tip 46 mm deep
(kedge/soil/geom.json), and the wedge of soil that has to be pushed out (kedge/soil/soil.py, freshly dug garden bed: 2 kPa, 28 degrees, 13 kN/m3; both drills share one wedge).
Drawn, not calculated: how the grains move along the thread, how high the soil comes up, the crumbs, the layers, stones and roots."""
import math, bpy
import numpy as np
from scipy.spatial import cKDTree
import gs_env as E, gs_mats as G, gs_models as D
from gs_mats import N, srgb
from gs_models import mesh, obj
from scoopcut import Stones, ss, rgb, attr
CUT, PIV, LONG, FULL = -0.023, np.array([0.050, 0.032]), 0.10263, 49.75
SLIP = 56.25                                                   # degrees, where the wedge breaks: wedge(0.04652, 0.062, 49.75, 28, 28/3, 2000, 13000) in kedge/soil/soil.py
ROOT = np.array([[-1.0, 0, 0, 100], [0, -1, 0, 0], [0, 0, 1, 21], [0, 0, 0, 1]])          # the dart lies level, tail to the left (mm)
way = lambda deg: np.array([-math.cos(math.radians(deg)), -math.sin(math.radians(deg))])          # along the drill, seen from the side
TIP = PIV + LONG * way(FULL); ENTRY = PIV + PIV[1] / math.sin(math.radians(FULL)) * way(FULL); OUT = np.array([TIP[0] + TIP[1] / math.tan(math.radians(SLIP)), 0.0])


def material(name, kind):
    n = N(name)
    if kind == "grain": c = n.node("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="tone").outputs["Color"]; g = n.node("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="glow").outputs["Fac"]; q = n.noise(n.obj(), 2.2, 3.0, 0.7); c = n.mix(n.mul(n.remap(q, 0.35, 0.7), 0.4), c, srgb("#3b2a1c")); nrm = n.bump(q, 0.15, 0.7)
    else:
        c = n.attr("tone", "Color"); g = n.attr("glow"); p = n.vm("SCALE", n.geo().outputs["Position"], scale=1000.0); f = n.voro(p, 1.1, "F1"); q = n.noise(p, 0.8, 4.0, 0.72); c = n.mix(n.mul(n.remap(q, 0.35, 0.7), 0.45), c, srgb("#3f2d1e")); nrm = n.bump(n.add(n.mul(f, -0.8), q), 0.0006, 0.9)
    s = n.node("ShaderNodeValue"); s.name = "GLOW"; s.outputs[0].default_value = 0.0; t = n.mul(g, s.outputs[0]); c = n.mix(t, c, n.mix(1.0, n.mix(0.55, c, (0.30, 0.30, 0.30, 1)), (3.6, 1.15, 0.16, 1), "MULTIPLY"))          # the tint: the soil's own light and dark stays in it
    b = n.bsdf(base=c, rough=0.9, spec=0.22, normal=nrm, emit=(1.0, 0.33, 0.035, 1)); n.put(b.inputs["Emission Strength"], n.mul(t, 0.10)); return n.finish(b)


PAL = [("#6b4d34", 0.013), ("#7c5a3c", 0.012), ("#5d4330", 0.009), ("#8e6a47", 0.014), ("#74543a", 0.010), ("#a37d55", 0.016), ("#8a6746", 0.03)]
def layers(x, z, r):
    w = -(z + 0.0018 * np.sin(x * 31 + 0.4) + 0.0011 * np.sin(x * 83 + 1.7) + 0.0006 * r.standard_normal(len(x))); e = np.cumsum([t for _, t in PAL]); return np.array([rgb(c) for c, _ in PAL])[np.clip(np.searchsorted(e, w), 0, len(PAL) - 1)]


def half(r): return np.where(r > LONG - 0.014, np.clip((LONG - r) / 0.014, 0, 1) * 0.008, 0.008)          # half the width of the thread, thinner in the point


class Soil:
    X0, X1, DEEP, G = -0.185, 0.185, 0.108, 0.00062
    def __init__(s):
        r = s.r = np.random.default_rng(12); s.m = [material("soil_grain", "grain"), material("soil_wall", "wall"), material("soil_top", "top")]
        s.f = E.Field(9, step=0.0009, rough=0.42, flat=[(-0.062, 0.088, -0.014, 0.014, -0.0010, 0.022)]); s.h0 = lambda x, y=CUT: s.f.z(x, np.full(np.shape(x), y) if np.isscalar(y) else y, False)
        # stones and roots, kept away from everything the drill sweeps
        rm = G.plain("root", "#b08d62", 0.7, 0.3, tex=0.8); s.roots = []
        for x, side, L in ((0.098, 1, 0.075), (0.125, 1, 0.055), (0.150, -1, 0.066), (-0.108, -1, 0.070), (-0.135, 1, 0.050), (0.078, 1, 0.045)):
            p = [np.array([x, float(s.h0(np.array([x]))[0]) + 0.001])]; a = -math.pi / 2 + side * 0.25
            for i in range(int(L / 0.002)): a += r.normal(0, 0.16) + (-math.pi / 2 + side * 0.55 - a) * 0.03; p.append(p[-1] + 0.002 * np.array([math.cos(a), math.sin(a)]))
            p = np.array(p); ok = (np.hypot(*(p - PIV).T) > LONG + 0.007) | (p[:, 0] > PIV[0] + 0.012); n = len(p) if ok.all() else int(np.argmin(ok))
            if n < 8: continue
            p = p[:n]; q = np.c_[p[:, 0], CUT - 0.0002 + 0.0005 * np.sin(np.arange(n) * 0.5), p[:, 1]] * 1000; v, f = D.tube(D.smooth_path(q, 3), np.linspace(0.75, 0.18, 3 * (n - 1) + 1) * r.uniform(0.7, 1.1), 8); obj("root", mesh("root", v * 0.001, f, rm, smooth=80), "ENV"); s.roots.append(p)
            for j in range(4, n - 6, 7):                                                        # fine side roots
                b = [p[j]]; c = a + r.choice([-1, 1]) * r.uniform(0.7, 1.2)
                for _ in range(7): c += r.normal(0, 0.25); b.append(b[-1] + 0.0014 * np.array([math.cos(c), math.sin(c)]))
                b = np.array(b)
                if ((np.hypot(*(b - PIV).T) > LONG + 0.004) | (b[:, 0] > PIV[0] + 0.01)).all() and b[:, 1].max() < -0.002: v, f = D.tube(D.smooth_path(np.c_[b[:, 0], np.full(len(b), CUT), b[:, 1]] * 1000, 3), np.linspace(0.24, 0.08, 22), 6); obj("root", mesh("root", v * 0.001, f, rm, smooth=80), "ENV")
        st = []; k = 0
        while len(st) < 17 and k < 4000:
            k += 1; q = r.uniform([s.X0 + 0.01, -s.DEEP + 0.008], [s.X1 - 0.01, -0.007]); a = 0.0024 + 0.0052 * r.random() ** 2.2; d = np.hypot(*(q - PIV))
            if (d < LONG + a + 0.006 and q[0] < PIV[0] + 0.012) or q[1] > -a - 0.002 or any(np.hypot(*(q - p)) < a + b + 0.012 for p, b in st) or any(np.hypot(*(q - p).T).min() < a + 0.002 for p in s.roots): continue
            st.append((q, a))
        sm = E.stone_mat()
        for i, (q, a) in enumerate(st): v, f = E.ico(4, 830 + i, 0.13, 0.75, 2.4); o = obj(f"stone_{i}", mesh("stone", v * a, f, sm, smooth=0), "ENV"); o.data.shade_smooth(); o.location = (q[0], CUT + 0.15 * a, q[1]); o.rotation_euler = (0, r.uniform(0, 6.28), 0)
        # the grains of the cut face: fine ones, and lumps that stay together
        a, b = np.arange(s.X0, s.X1, s.G), np.arange(-s.DEEP, 0.006, s.G); H = np.stack(np.meshgrid(a, b), -1).reshape(-1, 2) + r.uniform(-0.3, 0.3, (len(a) * len(b), 2)) * s.G; H = H[H[:, 1] < s.h0(H[:, 0]) - 0.3 * s.G]
        n = 2600; L = r.uniform([s.X0, -s.DEEP], [s.X1, 0], (n, 2)); a = 0.0009 + 0.0019 * r.random(n) ** 3; L, a = L[L[:, 1] < s.h0(L[:, 0]) - a], a[L[:, 1] < s.h0(L[:, 0]) - a]; keep = np.ones(len(L), bool); T = cKDTree(L)
        for i in np.argsort(-a):
            if keep[i]: j = np.array(T.query_ball_point(L[i], 2 * a[i])); j = j[j != i]; keep[j[a[j] <= a[i]]] = False
        L, a = L[keep], a[keep]; d, i = cKDTree(L).query(H); H = H[d > 0.8 * a[i]]
        for q, b in st: H, k = H[np.hypot(*(H - q).T) > 0.78 * b], np.hypot(*(L - q).T) > b + 0.6 * a; L, a = L[k], a[k]
        s.P = np.vstack([H, L]); n, k = len(H), len(L); s.size = np.r_[s.G * np.clip(r.normal(0.64, 0.12, n), 0.4, 1.1), a]; s.y = np.r_[r.uniform(0.0001, 0.0009, n), 0.0003 + 0.3 * a]; c = layers(s.P[:, 0], s.P[:, 1] - s.h0(s.P[:, 0]), r); s.plain = c.copy(); u = r.random(n + k); c = c * r.uniform(0.70, 1.22, n + k)[:, None]; c[u < 0.02] = rgb("#2e2119"); c[u > 0.985] = rgb("#c9ab82"); s.c = np.clip(c, 0, 0.9)
        s.g = Stones("grains", n + k, s.m[0], r); s.g.tone(s.c); s.g.glow(s.wedge(s.P[:, 0], s.P[:, 1])); q = s.P - PIV; s.rad = np.hypot(*q.T); s.ang = np.degrees(np.arctan2(-q[:, 1], -q[:, 0])); s.jit = r.normal(0, 1, (n + k, 3)); print(n, "grains,", k, "lumps,", len(st), "stones,", len(s.roots), "roots")
        # the ground and the wall behind the grains
        X = E.graded(-0.01, 0.0011, 0.18, 60.0, 1.10); Y = E.graded(0.0, 0.0011, 0.10, 60.0, 1.07); Y = Y[Y >= -1e-9] + CUT + 0.0006; s.gx, s.gy = np.meshgrid(X, Y); s.base = s.f.z(s.gx, s.gy); s.base = np.where(s.gy < CUT + 0.004, s.f.z(s.gx, s.gy, False), s.base); nx, ny = len(X), len(Y); i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]; F = np.stack([i, i + 1, i + nx + 1, i + nx], -1).reshape(-1, 4)
        s.top = obj("ground", mesh("ground", np.c_[s.gx.ravel(), s.gy.ravel(), s.base.ravel()], F, s.m[2], smooth=0), "ENV"); s.top.data.shade_smooth(); v = s.f._s(s.f.a2, s.gx * 8, s.gy * 8, 0.02).ravel(); m = np.clip(0.5 + 0.25 * v, 0, 1)[:, None]; attr(s.top.data, "tone", "FLOAT_COLOR", "color", np.c_[rgb("#6f5037") * m + rgb("#87643f") * (1 - m), np.ones(len(v))])
        attr(s.top.data, "glow", "FLOAT", "value", s.over(s.gx.ravel(), s.gy.ravel()))
        wx, wt = np.arange(s.X0 + 0.002, s.X1 - 0.002, 0.0012), np.linspace(0, 1, 90); a, b = len(wx), len(wt); s.wx, s.wt = wx, wt; i = np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]; s.wall = obj("wall", mesh("wall", np.zeros((a * b, 3)), np.stack([i, i + a, i + a + 1, i + 1], -1).reshape(-1, 4), s.m[1], smooth=0), "ENV"); s.wall.data.shade_smooth()
        # loose crumbs on the ground
        n = 52000; s.lx, s.ly = r.uniform(-0.20, 0.20, n), CUT + 0.0008 + 0.30 * r.random(n) ** 1.7; q = 1 - 2.9; s.ls = (0.00035 ** q + r.random(n) * (0.0042 ** q - 0.00035 ** q)) ** (1 / q); bad = (s.lx > -0.068) & (s.lx < 0.105) & (s.ly > -0.021) & (s.ly < 0.024) & (s.ls > 0.0007); trench = lambda y0: (np.abs(s.ly - y0) < 0.010) & (s.lx > OUT[0] - 0.004) & (s.lx < 0.03) & (s.ls > 0.0009); s.ls[bad | trench(CUT) | trench(-CUT)] = 0; s.lz = r.uniform(-0.25, 0.45, n); c = np.array([rgb(h) for h in ("#6f5037", "#87643f", "#5d4330", "#9b7650")])[r.integers(0, 4, n)] * r.uniform(0.7, 1.2, n)[:, None]; s.l = Stones("loose", n, s.m[0], r); s.l.tone(np.clip(c, 0, 0.9)); s.l.glow(s.over(s.lx, s.ly))

    def wedge(s, x, z):
        """the soil that has to be pushed out: between the drill, the slip line that rises from the tip, and the ground"""
        x, z = np.asarray(x, float), np.asarray(z, float); a = way(FULL); front = (x - PIV[0]) * a[1] - (z - PIV[1]) * a[0]; k = math.tan(math.radians(SLIP)); slip = (z - TIP[1]) + k * (x - TIP[0]); return ((slip > 0) & (front > 0) & (z > TIP[1])) * (1 - 0.75 * ss(-0.010, 0.003, z))          # it fades towards the ground under the dart

    def over(s, x, y):
        """the same wedge seen on the ground; it gets wider towards the drills: side = sqrt(cot b^2 + 2 cot a cot b) x depth, as in the formula"""
        ca, cb = 1 / math.tan(math.radians(FULL)), 1 / math.tan(math.radians(SLIP)); side = -TIP[1] * math.sqrt(cb ** 2 + 2 * ca * cb); u = (x - OUT[0]) / (ENTRY[0] - OUT[0]); return 0.25 * ((u > 0) & (u < 1) & (np.abs(y) < 0.031 + side * np.clip(u, 0, 1)))

    def lift(s, x, y, deg):
        """how high the ground has come up over the two slots"""
        x = np.asarray(x, float); q = np.degrees(np.arctan2(PIV[1], PIV[0] - x)); q = np.where(x > PIV[0] - 0.002, 90, q); r = np.hypot(PIV[1], PIV[0] - x); u = ss(q - 3, q + 5, deg) * ss(LONG + 0.003, LONG - 0.014, r); lump = 0.8 + 0.35 * np.sin(x * 420 + 1) * np.sin(x * 157); return 0.0056 * u * lump * (np.exp(-((y - CUT) / 0.0105) ** 2) + np.exp(-((y + CUT) / 0.0105) ** 2))

    def place(s, deg):
        """the grains when the arm stands at deg: what the thread has passed was cut loose, mixed and lifted a little along the drill"""
        hw = np.degrees(np.arcsin(np.clip((half(s.rad) + 0.001) / s.rad, 0, 0.9))); u = ss(s.ang - hw, s.ang + hw, deg) * (s.rad < LONG); b = 4 * u * (1 - u); up = 0.0046 * (1 + 0.45 * s.jit[:, 0]) * u + 0.004 * b * s.jit[:, 2]; a = np.radians(s.ang - np.degrees(0.0022 / np.maximum(s.rad, 0.02)) * u * s.jit[:, 1]); r = np.where(u > 0, s.rad - np.clip(up, -0.002, 0.012), s.rad); P = np.c_[PIV[0] - r * np.cos(a), PIV[1] - r * np.sin(a)]; P = np.where((u > 0)[:, None], P, s.P); top = s.h0(P[:, 0]) + s.lift(P[:, 0], CUT, deg) + 0.0003; P[:, 1] = np.where(u > 0, np.minimum(P[:, 1], top - 0.3 * s.size), P[:, 1]); return P

    def set(s, deg, lit):
        P = s.place(deg); s.g.set(np.c_[P[:, 0], CUT + s.y, P[:, 1]], s.size); z = s.base + s.lift(s.gx, s.gy, deg); me = s.top.data; me.vertices.foreach_set("co", np.c_[s.gx.ravel(), s.gy.ravel(), z.ravel()].astype(np.float32).ravel()); me.update()
        h = s.h0(s.wx) + s.lift(s.wx, CUT, deg); zz = -s.DEEP + s.wt[:, None] * (h + s.DEEP)[None]; xx = np.broadcast_to(s.wx, zz.shape); _, k = cKDTree(P).query(np.c_[xx.ravel(), zz.ravel()]); me = s.wall.data; me.vertices.foreach_set("co", np.stack([xx, np.full(xx.shape, CUT + 0.0007), zz], -1).astype(np.float32).ravel()); attr(me, "tone", "FLOAT_COLOR", "color", np.c_[s.plain[k] * 0.62, np.ones(len(k))]); attr(me, "glow", "FLOAT", "value", s.wedge(xx.ravel(), zz.ravel())); me.update()
        s.g.glow(s.wedge(P[:, 0], P[:, 1])); s.l.set(np.c_[s.lx, s.ly, s.f.z(s.lx, s.ly, False) + s.lift(s.lx, s.ly, deg) + s.ls * s.lz], s.ls)
        for m in s.m: m.node_tree.nodes["GLOW"].outputs[0].default_value = lit
    def ground(s, x, y, deg): return s.f.z(x, y, False) + s.lift(x, y, deg)


class Riders:
    """crumbs that come out of the ground in the groove of the thread, ride up a little and fall off beside the drill. They sit in the groove: for every turn 12 mm along the drill"""
    def __init__(s, soil, deg, turn, t0, t1, n=1700):
        """deg, turn: arm angle and drill angle (degrees, below 0) at a film second"""
        r = np.random.default_rng(77); s.soil, s.deg, s.turn = soil, deg, turn; s.b = np.sort(r.uniform(t0, t1, n)); s.phi = r.uniform(-0.1, 1.45, n); s.size = 0.00045 + 0.0014 * r.random(n) ** 1.8; s.long = r.uniform(0.002, 0.017, n); s.o = Stones("riders", n, soil.m[0], r); s.o.tone(np.clip(np.array([rgb(h) for h in ("#6b4d34", "#7c5a3c", "#8e6a47")])[r.integers(0, 3, n)] * r.uniform(0.75, 1.25, n)[:, None], 0, 0.9)); s.n = n
        s.lx, s.ly, s.hop = r.normal(0.002, 0.007, n), -np.abs(r.normal(0, 0.006, n)) , r.uniform(0.001, 0.006, n); s.side = r.random(n) < 0.5
        s.s0 = np.empty(n); q = np.random.default_rng(78); s.dq, s.dr = np.clip(q.normal(0, 1.5, n), -2.6, 2.6), 1.7 * q.random(n) ** 1.5          # lying loosely across the groove, not in a row
        for i, b in enumerate(s.b): e = PIV[1] / math.sin(math.radians(deg(b))) * 1000; c = 8.03 - 12 * (s.phi[i] - math.radians(turn(b))) / (2 * math.pi); s.s0[i] = c + 12 * math.ceil((e - c) / 12)          # the groove just under the ground
    def at(s, i, t, loose=True):
        a = s.deg(t); q = s.s0[i] + loose * s.dq[i] + 12 * math.radians(s.turn(t) - s.turn(s.b[i])) / (2 * math.pi); w = way(a); up = np.array([-w[1], w[0]]) * -1.0; up = up if up[1] > 0 else -up; ft = 102.6 - q; core = 3.0 + 0.042 * (ft - 14.5) + 0.35 * max(0.0, ft - 57.5) + 0.55 * s.size[i] * 1000 + loose * s.dr[i]; p = PIV + q / 1000 * w + up * core / 1000 * math.sin(s.phi[i]); return q, np.array([p[0], CUT - core / 1000 * math.cos(s.phi[i]), p[1]])
    def set(s, t):
        P, S_ = np.zeros((s.n, 3)), np.zeros(s.n)
        for i in range(s.n):
            if t <= s.b[i]: continue
            rate = max(1e-6, (s.turn(s.b[i]) - s.turn(s.b[i] + 0.1)) / 0.1); old = s.b[i] + s.long[i] * 1000 / 12 * 360 / rate; off = min(old, s.b[i] + max(0.0, s.s0[i] + s.dq[i] - 48.5) / 12 * 360 / rate); p = s.at(i, min(t, off))[1]          # at 48 mm the thread ends and the smooth arm begins: there it falls off at the latest
            S_[i] = s.size[i]
            if t > off:                                                                         # it falls: a small hop, then it lies behind the cut
                p, e = s.at(i, off)[1], s.at(i, old, False)[1]; k = np.array([e[0] + s.lx[i], CUT + 0.0095 + 0.8 * abs(s.ly[i]), 0.0]); T = 0.16 + 6 * s.hop[i]; u = min(1.0, (t - off) / T); z1 = float(s.soil.ground(k[:1], k[1:2], s.deg(t))[0]) + 0.5 * s.size[i]; p = np.array([p[0] + (k[0] - p[0]) * u, p[1] + (k[1] - p[1]) * u, p[2] + (z1 - p[2]) * u * u + s.hop[i] * 4 * u * (1 - u)])
            P[i] = p
        s.o.set(P, S_)


class Cord:
    """from the tail of the dart: loose on the ground, then one straight piece, 6 degrees upward as in kedge/soil/dart_hold.py"""
    def __init__(s, soil, col, thick=1.3): s.soil, s.t = soil, thick; G.rope(col=col)
    def set(s, slack, deg):
        t = s.t / 1000; a = (ROOT @ [172.0, 3.6, -1.1, 1])[:3] / 1000; l = np.linspace(0, 0.5, 260); P = np.c_[a[0] - l * math.cos(math.radians(6)), np.full(260, a[1]), a[2] + l * math.sin(math.radians(6))]
        if slack > 0: y = a[1] + 0.011 * np.sin(l * 34) * ss(0.02, 0.1, l) ; g = s.soil.ground(P[:, 0], y, deg) + 0.0022; low = g + (a[2] - g[0]) * np.exp(-(l / 0.011) ** 1.5); P[:, 1] = P[:, 1] * (1 - slack) + y * slack; P[:, 2] = P[:, 2] * (1 - slack) + low * slack
        for o in [o for o in bpy.data.objects if o.name.startswith("rope")]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        D.line_obj("rope", P * 1000, "LINE", s.t)
