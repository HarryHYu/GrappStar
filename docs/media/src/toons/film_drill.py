"""The most important scene: the dart stands up on its drill tips and screws itself down (ea6_drill), and comes out again (ea8_up). The movement is geometry, see drill_pose.py and its test: in slanted and straight, lifted twice by the rope.
The ground is cut open through the axis of the near drill; dart and drill are whole. Metres here, the rope pulls to the left (-x).
From the drawing: every place of the dart, the thread and its hand, the hole, how crumbs climb in the thread. Drawn, not calculated: how many crumbs, how high the heaps get, layers, stones, roots."""
import math
import numpy as np, bpy
from mathutils import Matrix, Vector
from scipy.spatial import cKDTree
from anim import *
from film import shot
import films as F, shots as SH, gs_mats as G, gs_models as D, drill_pose as P, scoopcut
from drillcut import material, layers, PAL
from scoopcut import Stones, ss, rgb, attr
CORD = F.CORD; MM = 0.001; CUT = -0.023; Y2 = (CUT, -CUT); X0 = 0.1768; B0 = -28.0 - 12.0          # B0: the drills are turned so that a crest of the thread lies on the ground when they touch
EXW = lambda w: X0 - P.CROSS(w) * MM; EX = EXW(P.W4)                             # where the drills go through the ground at every way (the rope moves the place a little); EX: during the last straight way, the middle of the heaps
SX = X0 - P.pose(P.FULL)["tip"][0] * MM + 0.0135; NW = 260; WS = np.linspace(0, P.WAY, NW); SOFT = ("#6b4d34", "#7c5a3c", "#8e6a47", "#5d4330", "#9b7650")


def place(p):
    """pose of drill_pose -> 4x4 of the dart's root (mm)"""
    c, s = math.cos(math.radians(p["tilt"])), math.sin(math.radians(p["tilt"])); return np.array([[-c, 0, s, X0 / MM - p["u"]], [0, -1, 0, 0], [s, 0, c, p["z"]], [0, 0, 0, 1.0]])


def drill(p): a = math.radians(p["slope"]); return np.array([X0 - p["tip"][0] * MM, -p["depth"] * MM]), np.array([math.cos(a), math.sin(a)])          # tip, way up along the drill


class Hole:
    """the room that the near drill takes at every way (mm screwed in), seen on the cut"""
    def __init__(s): s.q = [drill(P.pose(P.FULL, max(w, 1e-6))) for w in WS]; s.slope = np.array([math.asin(a[1]) for _, a in s.q]); s.deep = np.array([-t[1] for t, _ in s.q])
    def dist(s, X, tip, a): v = X - tip; d = v @ a; return d, v @ np.array([-a[1], a[0]])
    def room(s, X, tip, a, more=0.0003):
        """radius of the hole at that place and distance from its middle"""
        d, k = s.dist(X, tip, a); r = np.where((d > -0.0004) & (d < 0.093), P.CREST(np.clip(d / MM, 0, 93)) * MM + more, 0.0); return r, np.abs(k)
    def times(s, X, more):
        """first and last way at which the drill is there (inf, -inf: never)"""
        n = len(X); a, b = np.full(n, np.inf), np.full(n, -np.inf)
        for w, (t, u) in zip(WS, s.q): r, k = s.room(X, t, u, more); i = k < r; a[i] = np.minimum(a[i], w); b[i] = w
        return a, b


class Cake:
    XA, XB, DEEP, G = -0.235, 0.285, 0.128, 0.00064
    def __init__(s, out=False):
        """out: the drills come out again. The hole then stays open"""
        r = s.r = np.random.default_rng(12); s.out = out; s.m = [material("soil_grain", "grain"), material("soil_wall", "wall"), material("soil_top", "top")]; [setattr(q.inputs["Strength"], "default_value", 0.50) for q in s.m[0].node_tree.nodes if q.type == "BUMP"]; s.hole = H = Hole(); s.f = E.Field(9, step=0.0009, rough=0.42); s.w = None
        near = lambda q, m: min(np.hypot(*(q - (t + a * d))) - P.CREST(d / MM) * MM for t, a in H.q[::12] + H.q[-1:] for d in np.arange(0, 0.07, 0.004)) < m
        rm = G.plain("root", "#b08d62", 0.7, 0.3, tex=0.8); roots = []
        for x, side, L in ((0.098, 1, 0.075), (0.135, 1, 0.055), (0.165, -1, 0.066), (0.215, 1, 0.07), (-0.062, -1, 0.066), (-0.108, 1, 0.070), (-0.15, -1, 0.050), (0.245, -1, 0.06)):
            q = [np.array([x, float(s.h0(x, CUT)) + 0.001])]; a = -math.pi / 2 + side * 0.25
            for i in range(int(L / 0.002)): a += r.normal(0, 0.16) + (-math.pi / 2 + side * 0.55 - a) * 0.03; q.append(q[-1] + 0.002 * np.array([math.cos(a), math.sin(a)]))
            q = np.array(q); bad = [near(v, 0.006) for v in q]; n = bad.index(True) if any(bad) else len(q)
            if n < 8: continue
            q = q[:n]; roots.append(q); s._root(rm, q, np.linspace(0.75, 0.18, 3 * (n - 1) + 1) * r.uniform(0.7, 1.1))
            for j in range(4, n - 6, 7):
                b = [q[j]]; c = a + r.choice([-1, 1]) * r.uniform(0.7, 1.2)
                for _ in range(7): c += r.normal(0, 0.25); b.append(b[-1] + 0.0014 * np.array([math.cos(c), math.sin(c)]))
                b = np.array(b)
                if b[:, 1].max() < -0.002 and not any(near(v, 0.004) for v in b): s._root(rm, b, np.linspace(0.24, 0.08, 22))
        st = []; k = 0
        while len(st) < 26 and k < 4000:
            k += 1; q = r.uniform([s.XA + 0.01, -s.DEEP + 0.008], [s.XB - 0.01, -0.007]); a = 0.0024 + 0.0052 * r.random() ** 2.2
            if q[1] > -a - 0.003 or any(np.hypot(*(q - p)) < a + b + 0.012 for p, b in st) or any(np.hypot(*(q - p).T).min() < a + 0.002 for p in roots) or near(q, a + 0.004): continue
            st.append((q, a))
        sm = E.stone_mat()
        for i, (q, a) in enumerate(st): v, f = E.ico(4, 830 + i, 0.13, 0.75, 2.4); o = D.obj(f"stone_{i}", D.mesh("stone", v * a, f, sm, smooth=0), "ENV"); o.data.shade_smooth(); o.location = (q[0], CUT + 0.15 * a, q[1]); o.rotation_euler = (0, r.uniform(0, 6.28), 0)
        # grains of the cut face: fine ones, lumps, and above the ground those of the heap
        a, b = np.arange(s.XA, s.XB, s.G), np.arange(-s.DEEP, 0.006, s.G); Q = np.stack(np.meshgrid(a, b), -1).reshape(-1, 2) + r.uniform(-0.3, 0.3, (len(a) * len(b), 2)) * s.G; Q = Q[Q[:, 1] < s.h0(Q[:, 0], CUT) - 0.3 * s.G]
        n = 4200; L = r.uniform([s.XA, -s.DEEP], [s.XB, 0], (n, 2)); a = 0.0009 + 0.0019 * r.random(n) ** 3; k = L[:, 1] < s.h0(L[:, 0], CUT) - a; L, a = L[k], a[k]; keep = np.ones(len(L), bool); T_ = cKDTree(L)
        for i in np.argsort(-a):
            if keep[i]: j = np.array(T_.query_ball_point(L[i], 2 * a[i])); j = j[j != i]; keep[j[a[j] <= a[i]]] = False
        L, a = L[keep], a[keep]; d, i = cKDTree(L).query(Q); Q = Q[d > 0.8 * a[i]]
        for q, b in st: Q, k = Q[np.hypot(*(Q - q).T) > 0.78 * b], np.hypot(*(L - q).T) > b + 0.6 * a; L, a = L[k], a[k]
        n, k = len(Q), len(L); s.P = np.vstack([Q, L]); s.size = np.r_[s.G * np.clip(r.normal(0.66, 0.12, n), 0.4, 1.1), a]; y = np.r_[r.uniform(0.0001, 0.0009, n), 0.0003 + 0.3 * a]; s.plain = layers(s.P[:, 0], s.P[:, 1] - s.h0(s.P[:, 0], CUT), r); u = r.random(n + k); c = s.plain * r.uniform(0.70, 1.22, n + k)[:, None]; c[u < 0.02] = rgb("#2e2119"); c[u > 0.985] = rgb("#c9ab82")
        s.a, s.b = np.full(n + k, np.inf), np.full(n + k, -np.inf); s.mid = (np.abs(s.P[:, 0] - EX) < 0.075) & (s.P[:, 1] > -0.062); s.a[s.mid], s.b[s.mid] = H.times(s.P[s.mid] + 0.0, 0.0002 + 0.25 * s.size[s.mid]); s.g = Stones("grains", n + k, s.m[0], r); s.g.tone(np.clip(c, 0, 0.9)); s.g.set(np.c_[s.P[:, 0], CUT + y, s.P[:, 1]], s.size); s.gn = None
        # loose soil that stays where the drill has been before: it was cut, mixed and fell back
        n = 5200; q = r.uniform([EX - 0.055, -0.052], [EX + 0.045, 0.0], (60000, 2)); q = q[q[:, 1] < s.h0(q[:, 0], CUT)]; a, b = H.times(q, 0.0001); k = np.flatnonzero(np.isfinite(a) & (b < P.WAY - 1e-6))[:n]; s.lq, s.lb = q[k], b[k] + r.uniform(0.3, 2.6, len(k)); n = len(k); s.ls = 0.00042 + 0.0011 * r.random(n) ** 2.2; s.ly = r.uniform(0.0004, 0.0032, n); s.la = a[k]; s.fill = Stones("fill", n, s.m[0], r); s.fill.tone(s._mixed(n, 0.62, 1.12)); s.fn = r.random(n)
        # when the drills have gone: crumbs lie at the bottom of the hole
        q = r.uniform([EX - 0.055, -0.052], [EX + 0.045, -0.002], (90000, 2)); a, b = H.times(q, 0.0); i = np.isfinite(a); q, b = q[i], b[i]; below, _ = H.times(q - [0, 0.0042], 0.0); k = np.flatnonzero(~np.isfinite(below))[:1500]; s.oq, s.ob, n = q[k], a[i][k], len(k); s.os = 0.0005 + 0.0012 * r.random(n) ** 2; s.oy = r.uniform(0.0008, 0.0060, n); s.rest = Stones("rest", n, s.m[0], r); s.rest.tone(s._mixed(n, 0.62, 1.1)); s.od = r.uniform(1.0, 9.0, n)
        a, b = np.arange(EX - 0.040, EX + 0.045, s.G), np.arange(-0.001, 0.011, s.G); q = np.stack(np.meshgrid(a, b), -1).reshape(-1, 2) + r.uniform(-0.3, 0.3, (len(a) * len(b), 2)) * s.G; s.hq = q; s.hs = s.G * np.clip(r.normal(0.72, 0.2, len(q)), 0.4, 1.6); s.hy = r.uniform(0.0001, 0.0012, len(q)); s.heap = Stones("heap", len(q), s.m[0], r); s.heap.tone(s._mixed(len(q), 0.72, 1.2))
        # the ground behind the cut, the slice of ground in front of it, the wall behind the grains
        X = E.graded(0.03, 0.0011, 0.17, 60.0, 1.10); Y = E.graded(0.0, 0.0011, 0.10, 60.0, 1.07); Y = Y[Y >= -1e-9]; s.gx, s.gy, s.base, s.top = s._ground("ground", X, Y + CUT + 0.0006); s.slice = []
        if not out: s.slice.append(s._ground("slice", X, (CUT + 0.0005 - Y)[::-1])[3])
        if out:                                                              # no skin of ground across the open mouth of the near hole
            import bmesh
            k = ((s.pit(s.gx, s.gy, 0.0) < -0.004) & (s.gy < 0)).ravel(); bm = bmesh.new(); bm.from_mesh(s.top.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[q for q in bm.faces if any(k[v.index] for v in q.verts)], context="FACES_ONLY"); bm.to_mesh(s.top.data); bm.free()
        wx, wz = np.arange(s.XA + 0.002, s.XB - 0.002, 0.0008), np.r_[np.linspace(-0.26, -s.DEEP, 5)[:-1], np.arange(-s.DEEP, -0.056, 0.0016), np.linspace(-0.056, 0.0, 71)]; s.wx, s.wz = wx, wz; a, b = len(wx), len(wz); i = np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]; s.wall = D.obj("wall", D.mesh("wall", np.zeros((a * b, 3)), np.stack([i, i + a, i + a + 1, i + 1], -1).reshape(-1, 4), s.m[1], smooth=0), "ENV"); s.wall.data.shade_smooth(); attr(s.wall.data, "glow", "FLOAT", "value", np.zeros(a * b)); s.tree = cKDTree(s.P)
        W = np.stack(np.meshgrid(wx, wz), -1).reshape(-1, 2); s.wc = s.plain[s.tree.query(W)[1]]; s.wc = np.where((W[:, 1] < -s.DEEP)[:, None], s.wc * 0.5, s.wc)
        n = 74000; x, y = r.uniform(-0.27, 0.32, n), CUT + 0.0008 + 0.34 * r.random(n) ** 1.7; s._loose("loose", x, y)
        if not out: x, y = r.uniform(-0.27, 0.32, 60000), CUT - 0.0004 - 0.42 * r.random(60000) ** 1.4; s.slice.append(s._loose("loose2", x, y, False))
        # crumbs that make the heaps rough
        n = 2600; k = r.integers(0, 2, n); w = r.uniform(0, 6.283, n); d = 0.0095 + 0.0068 * np.abs(r.normal(0, 1, n)); s.cx, s.cy = EX + 0.001 + 1.35 * d * np.cos(w), np.array(Y2)[k] + d * np.sin(w); i = (s.cy > CUT + 0.0008) & (np.abs(s.cy) > 0.0155); s.cx, s.cy = s.cx[i], s.cy[i]; n = len(s.cx); s.cs = 0.0006 + 0.0021 * r.random(n) ** 2.4; s.ct = r.uniform(0.05, 0.9, n); s.cz = r.uniform(-0.3, 0.5, n); s.c = Stones("crumbs", n, s.m[0], r); s.c.tone(s._mixed(n, 0.7, 1.2))
    def _root(s, m, q, thick): v, f = D.tube(D.smooth_path(np.c_[q[:, 0], CUT - 0.0002 + 0.0005 * np.sin(np.arange(len(q)) * 0.5), q[:, 1]] * 1000, 3), thick, 8); D.obj("root", D.mesh("root", v * MM, f, m, smooth=80), "ENV")
    def _mixed(s, n, a, b): return np.clip(np.array([rgb(h) for h in SOFT])[s.r.integers(0, len(SOFT), n)] * s.r.uniform(a, b, n)[:, None], 0, 0.9)
    def _ground(s, name, X, Y):
        gx, gy = np.meshgrid(X, Y); z = s.h0(gx, gy, True); nx, ny = len(X), len(Y); i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]; o = D.obj(name, D.mesh(name, np.c_[gx.ravel(), gy.ravel(), z.ravel()], np.stack([i, i + 1, i + nx + 1, i + nx], -1).reshape(-1, 4), s.m[2], smooth=0), "ENV"); o.data.shade_smooth()
        v = s.f._s(s.f.a2, gx * 8, gy * 8, 0.02).ravel(); m = np.clip(0.5 + 0.25 * v, 0, 1)[:, None]; attr(o.data, "tone", "FLOAT_COLOR", "color", np.c_[rgb("#6f5037") * m + rgb("#87643f") * (1 - m), np.ones(len(v))]); attr(o.data, "glow", "FLOAT", "value", np.zeros(len(v))); return gx, gy, z, o
    def _loose(s, name, x, y, keep=True):
        r = s.r; n = len(x); q = 1 - 2.9; z = (0.00035 ** q + r.random(n) * (0.0042 ** q - 0.00035 ** q)) ** (1 / q); way = (x > EX - 0.10) & (x < X0 + 0.004) & (np.abs(y) < 0.0215) & (z > 0.0006); dr = (np.abs(np.abs(y) - 0.023) < 0.011) & (x > EX - 0.05) & (x < 0.13) & (z > 0.0009); z[way | dr] = 0; c = np.array([rgb(h) for h in ("#6f5037", "#87643f", "#5d4330", "#9b7650")])[r.integers(0, 4, n)] * r.uniform(0.7, 1.2, n)[:, None]
        g = Stones(name, n, s.m[0], r); g.tone(np.clip(c, 0, 0.9)); h = r.uniform(-0.25, 0.45, n)
        if keep: s.l, s.lp, s.lz = g, (x, y), (z, h)
        g.set(np.c_[x, y, s.h0(x, y) + z * h], z); return g.o
    def h0(s, x, y, micro=False):
        """the ground before anything happens: rough soil, nearly flat where the dart lies and slides"""
        x = np.asarray(x, float); y = np.broadcast_to(np.asarray(y, float), x.shape); z = s.f.z(x, y, micro); d = np.maximum(np.maximum(EX - 0.10 - x, x - X0 - 0.005), np.abs(y) - 0.027); w = 1 - ss(0.0, 0.03, d); return z * (1 - w) + w * (-0.0003 + 0.10 * np.minimum(z, 0))
    def _slope(s, w): i = int(np.clip(np.searchsorted(WS, w), 0, NW - 1)); return float(s.hole.slope[i])
    def grown(s, w): return P.part(w, 5.0, P.WAY * 0.97) ** 0.8 if not s.out else 1.0
    def lift(s, x, y, w):
        """how high the soil has come up round the two holes. It stays low enough to pass under the round body"""
        x, y = np.asarray(x, float), np.asarray(y, float); u = s.grown(w); lump = 1 + 0.16 * np.sin(x * 520 + 1) * np.sin(y * 610) + 0.12 * np.sin(x * 1130 + y * 840); z = 0
        for c in Y2: d = np.hypot((x - EX + 0.002) / 1.35, y - c); z = z + 0.0088 * u * lump * np.where(d < 0.0105, ss(0.002, 0.0105, d) * 0.45 + 0.55, np.exp(-((d - 0.0105) / (0.0052 + 0.0025 * u)) ** 2))
        a = np.minimum(np.abs(y), 0.0205); return np.minimum(z, np.where(np.abs(y) < 0.0205, 0.75 * (0.021 - np.sqrt(0.021 ** 2 - a ** 2)), 1.0))
    def pit(s, x, y, w):
        """how much deeper the ground is inside the holes"""
        if w < 6.5 and not s.out: return 0 * np.asarray(x, float)
        k = math.sin(s._slope(P.WAY if s.out else w)); x0 = EXW(P.WAY if s.out else w); z = 0
        for c in Y2: d = np.hypot((np.asarray(x, float) - x0) * k, np.asarray(y, float) - c); z = z + (1 - ss(0.0066, 0.0092, d))
        return -z * (0.055 if s.out else 0.0075 * P.part(w, 6.5, 13.0) + 0.045 * P.part(w, 18.0, P.WAY))
    def scrape(s, x, y, u):
        """while it still slips, the first turn of the thread scrapes a shallow dish and pushes a little soil out of it. u: 0 to 1"""
        z = 0
        for c in Y2: a, b = (np.asarray(x, float) - SX) / 0.0100, (np.asarray(y, float) - c) / 0.0062; d = np.hypot(a, b); z = z - 0.0022 * (1 - ss(0.45, 1.0, d)) + 0.0021 * np.exp(-((d - 1.28) / 0.24) ** 2) * (1 + 0.4 * np.sin(x * 1900 + y * 1300))
        return z * u * np.clip((np.abs(y) - 0.012) / 0.006, 0, 1)
    def track(s, x, y, nose):
        """the nose leaves a flat way with two small edges"""
        x = np.asarray(x, float); return 0.0012 * ss(nose, nose + 0.006, x) * (1 - ss(X0 - 0.024, X0 - 0.018, x)) * np.exp(-((np.abs(y) - 0.0085) / 0.0020) ** 2) * (1 + 0.5 * np.sin(x * 900))
    def height(s, x, y, w, nose): return s.h0(x, y) + s.lift(x, y, w) + s.track(x, y, nose) + (s.scrape(x, y, s.u) if s.u > 0 else 0)
    def set(s, p, nose, down=0.0, u=0.0):
        """p: pose; nose: place of the nose (m); down: how far the slice of ground in front has sunk"""
        w = p["way"]; tip, a = drill(p); inside = w > 0; s.u = 0.0 if s.out else u
        for o in s.slice: o.location.z = -down; o.hide_render = down > 0.30
        z = s.base + s.lift(s.gx, s.gy, w) + s.pit(s.gx, s.gy, w) + s.track(s.gx, s.gy, nose) + s.scrape(s.gx, s.gy, s.u); pit = s.pit(s.gx, s.gy, w) < -0.004; gy = np.where(pit & (s.gy < 0), np.maximum(s.gy, CUT + 0.0095), s.gy); me = s.top.data; me.vertices.foreach_set("co", np.c_[s.gx.ravel(), gy.ravel(), z.ravel()].astype(np.float32).ravel()); me.update(); x, y = s.lp; hid = np.abs(s.pit(x, y, w)) > 0.0015; s.l.set(np.c_[x, y, s.height(x, y, w, nose) + s.lz[0] * s.lz[1]], np.where(hid, 0, s.lz[0]))
        u = np.clip((s.grown(w) * 1.05 - s.ct) / 0.10, 0, 1); z = s.height(s.cx, s.cy, w, nose); s.c.set(np.c_[s.cx, s.cy, z + s.cs * s.cz], np.where(np.abs(s.pit(s.cx, s.cy, w)) > 0.002, 0, s.cs * u))
        if s.w is not None and abs(w - s.w) + abs(s.u - s.wu) < 1e-7: return
        s.w, s.wu = w, s.u; gone = s.a <= (P.WAY if s.out else w) if inside or s.out else np.zeros(len(s.a), bool); gone = gone | (s.P[:, 1] > s.h0(s.P[:, 0], CUT) + np.minimum(s.scrape(s.P[:, 0], np.full(len(s.P), CUT), s.u), 0) + 0.0001) if s.u > 0 else gone; attr(s.g.o.data, "scl", "FLOAT", "value", np.where(gone, 0, s.size)); s.g.o.data.update(); s.g.o.update_tag()
        q = s.lq; r, k = s.hole.room(q, tip, a, 0.0003); free = (k > r + 0.3 * s.ls) if inside else np.ones(len(q), bool)
        if s.out: r1, k1 = s.hole.room(q, *s.hole.q[-1], 0.0002); on = k1 > r1          # what the drill passes on its way out falls back behind it, only the last hole stays open
        else: on = s.lb <= w
        s.fill.set(np.c_[q[:, 0], CUT + s.ly, q[:, 1]], np.where(on & free, s.ls, 0))
        r, k = s.hole.room(s.oq, tip, a, 0.0004); on = s.out & ((k > r + 0.4 * s.os) | (not inside)); g = np.clip((s.ob - w + 6 - s.od) / 3 if s.out else np.zeros(len(s.ob)), 0, 1); s.rest.set(np.c_[s.oq[:, 0], CUT + s.oy, s.oq[:, 1]], np.where(on, s.os * g, 0))
        up = s.lift(s.hq[:, 0], CUT, w) + np.maximum(s.scrape(s.hq[:, 0], np.full(len(s.hq), CUT), s.u), 0); top = s.h0(s.hq[:, 0], CUT) + up; r, k = s.hole.room(s.hq, tip, a, 0.0004); e = np.abs(s.hole.dist(s.hq, *s.hole.q[-1])[1]) < 0.0082 if s.out else np.zeros(len(s.hq), bool); s.heap.set(np.c_[s.hq[:, 0], CUT + s.hy, s.hq[:, 1]], np.where((s.hq[:, 1] < top - 0.2 * s.hs) & (s.hq[:, 1] > top - up - 0.0003) & ((k > r) | (not inside)) & ~e, s.hs, 0))
        # the wall goes back where the hole is: half a tube, as wide as the thread
        t = s.height(s.wx, np.full(len(s.wx), CUT), w, 9.0); zz = np.repeat(s.wz[:, None], len(s.wx), 1); m = s.wz > -0.056; zz[m] = -0.056 + (s.wz[m, None] + 0.056) / 0.056 * (t + 0.056)[None]; W = np.c_[np.repeat(s.wx[None], len(s.wz), 0).ravel(), zz.ravel()]; back = np.zeros(len(W)); i = np.flatnonzero((np.abs(W[:, 0] - EX) < 0.08) & (W[:, 1] > -0.06)); V = W[i]
        for t_, a_ in ([(tip, a)] if inside else []) + (s.hole.q[-1:] if s.out else []): r, k = s.hole.room(V, t_, a_, 0.0003); back[i] = np.maximum(back[i], np.sqrt(np.maximum(r ** 2 - k ** 2, 0)))
        c = s.wc * (0.62 - 0.42 * np.clip(back / 0.006, 0, 1))[:, None]; me = s.wall.data; me.vertices.foreach_set("co", np.c_[W[:, 0], CUT + 0.0007 + back, W[:, 1]].astype(np.float32).ravel()); attr(me, "tone", "FLOAT_COLOR", "color", np.c_[c, np.ones(len(c))]); me.update()


class Thread:
    """where the grooves of the left drill are. x runs from the axle to the tip (mm), psi: angle round the drill, 0 = towards the camera, 90 = up; b = angle of the drill in degrees"""
    CREST0 = 60.95                                                           # read from the drawing: a crest lies at angle 60.95 - 30 x
    @staticmethod
    def groove(psi, b, k): return 12.0 * (Thread.CREST0 + b - psi) / 360.0 + 6.0 + 12.0 * k


class Riders:
    """crumbs in the thread. Each keeps its side of the drill while the groove carries it up; above the ground it falls onto the heap. For both drills, the right one is the mirror of the left"""
    def __init__(s, cake, clock, n=3300, seed=77):
        r = np.random.default_rng(seed); s.c, s.k, s.n = cake, clock, n; s.side = np.where(r.random(n) < 0.8, 0, 1); s.psi = np.where(s.side == 0, r.uniform(-100, 100, n), r.uniform(-180, 180, n)); s.size = 0.00045 + 0.0012 * r.random(n) ** 2.0; s.dq = np.clip(r.normal(0, 2.0, n), -3.9, 3.9); s.rho = 0.62 * r.random(n); s.o = Stones("riders", n, cake.m[0], r); s.o.tone(cake._mixed(n, 0.72, 1.25)); s.j = r.integers(0, 24, n)
        T_ = s.T = np.arange(0, clock.END + 0.02, 1 / 96); Q = [clock.pose(t) for t in T_]; b = np.array([B0 - 360 * (q["turn"] + s.start()) for q in Q]); L = np.array([max(q["depth"], 0) / math.sin(math.radians(max(q["slope"], 5))) if q["way"] > 0 else 0 for q in Q]); s.L = L
        k0 = math.floor((P.LONG - 12 * (Thread.CREST0 + b[0]) / 360) / 12); x = 12 * (Thread.CREST0 + b[:, None] - s.psi) / 360 + 6 + 12 * (k0 - 6 + s.j) + s.dq; d = P.LONG - x; s.more = r.uniform(0.5, 9.0, n); s.d = d
        out = (d > L[:, None] + s.more) & (d > 0.5); was = np.maximum.accumulate((d > 0.8) & (d < L[:, None] - 0.5), 0); go = out & was; s.off = np.where(go.any(0), T_[go.argmax(0)], 1e9); born = (d > 0.8) & (d < L[:, None] - 0.3); s.on = np.where(born.any(0), T_[born.argmax(0)], 1e9); w = r.uniform(0, 6.283, n); e = 0.0088 + 0.0065 * np.abs(r.normal(0, 0.8, n)); s.lx = EX + 0.001 + 1.35 * e * np.cos(w); s.ly = np.array(Y2)[s.side] + np.where(s.side == 0, np.abs(e * np.sin(w)) + 0.001, e * np.sin(w)); s.ly = np.where(np.abs(s.ly) < 0.016, np.sign(s.ly) * 0.016, s.ly); s.hop = r.uniform(0.001, 0.005, n); s.z = r.uniform(-0.2, 0.5, n)
        # whose way to the heap leads through the drill? Those get smaller in the groove and come up in the heap, both over 6 pictures, instead of vanishing in one
        s.o2 = Stones("landed", n, cake.m[0], r); s.o2.tone(np.array([q.color[:3] for q in s.o.o.data.attributes["tone"].data])); s.cross = np.zeros(n, bool)
        for i in np.flatnonzero(s.off < clock.END):
            x = s.at(s.off[i], np.array([i]))[0][0]; g = np.array([s.lx[i], s.ly[i], 0.003]); T1 = 0.13 + 9 * s.hop[i]
            for u in np.linspace(0.1, 0.9, 7):
                tip, a = drill(clock.pose(s.off[i] + u * T1)) if u in (0.1,) else (tip, a); h = x + (g - x) * np.array([u, u, u * u]); h[2] += s.hop[i] * 4 * u * (1 - u); q = h[[0, 2]] - tip; d = q @ a / MM; core = 2.95 + 0.042 * max(d - 14.5, 0) if d < 58 else 9.4
                if 0 < d < 93 and math.hypot(q @ np.array([-a[1], a[0]]), abs(h[1]) - 0.023) < core * MM + 0.4 * s.size[i]: s.cross[i] = True; break
        s.cross |= (s.side == 0) & (np.abs(s.psi) < 80) & (s.off < clock.END)          # in front of the near drill: the heap always lies behind it
        print("crumbs in the thread:", n, " their way would lead through the drill:", int(s.cross.sum()))
    def start(s): return 0.0 if isinstance(s.k, P.In) else s.k.full
    def at(s, t, i):
        """places of the crumbs i at the second t while they ride"""
        p = s.k.pose(t); tip, a = drill(p); u = t * 96; k = min(int(u), len(s.T) - 2); d = s.d[k, i] * (1 - u + k) + s.d[k + 1, i] * (u - k); core = np.where(d > 14.5, 2.95 + 0.042 * (d - 14.5), np.maximum(0.2, 2.95 * d / 14.5)); R_ = np.maximum(P.CREST(np.clip(d, 0, 92)) - 0.9, core); e = (core + s.size[i] / MM * 0.7 + s.rho[i] * np.maximum(R_ - core - s.size[i] / MM, 0)) * MM; q = np.radians(s.psi[i]); up = np.array([-a[1], a[0]]); v = e * np.sin(q); x = tip[0] + d * MM * a[0] + v * up[0]; z = tip[1] + d * MM * a[1] + v * up[1]; return np.c_[x, np.where(s.side[i] == 0, CUT - e * np.cos(q), -CUT + e * np.cos(q)), z], d
    def set(s, t, nose):
        X, S_ = np.zeros((s.n, 3)), np.zeros(s.n); w = s.k.way(t); i = np.flatnonzero((t >= s.on) & (t < s.off + 0.25 * s.cross)); X2, S2 = np.zeros((s.n, 3)), np.zeros(s.n); m = np.flatnonzero(s.cross & (t >= s.off))
        if len(m): X2[m] = np.c_[s.lx[m], s.ly[m], s.c.height(s.lx[m], s.ly[m], w, nose) + s.z[m] * s.size[m]]; S2[m] = s.size[m] * np.clip((t - s.off[m]) / 0.25, 0, 1)
        s.o2.set(X2, S2)
        if len(i): x, d = s.at(t, i); lim = float(np.interp(t, s.T, s.L)); X[i] = x; S_[i] = s.size[i] * np.clip((d - 0.6) / 3.0, 0, 1) * np.where(s.cross[i], np.clip(1 - (t - s.off[i]) / 0.25, 0, 1), d < lim + s.more[i] + 0.5)
        for k in np.unique(np.round(s.off[(t >= s.off) & ~s.cross] * 96)):
            j = np.flatnonzero((np.round(s.off * 96) == k) & (t >= s.off) & ~s.cross); x, _ = s.at(min(k / 96, s.k.END), j); g = np.c_[s.lx[j], s.ly[j], np.zeros(len(j))]; g[:, 2] = s.c.height(g[:, 0], g[:, 1], w, nose) + s.z[j] * s.size[j]; T_ = 0.13 + 9 * s.hop[j]; u = np.clip((t - s.off[j]) / T_, 0, 1)[:, None]; h = x + (g - x) * np.c_[u, u, u * u]; h[:, 2] += s.hop[j] * 4 * u[:, 0] * (1 - u[:, 0]); X[j] = h; S_[j] = s.size[j]
        s.o.set(X, S_)


class Pops:
    """crumbs that jump up from the holes: when = [(second, how many, how fast m/s)]"""
    def __init__(s, cake, clock, when, seed=5, x=None, y=Y2):
        r = np.random.default_rng(seed); s.c = cake; n = s.n = sum(q[1] for q in when); t = np.concatenate([np.full(k, a) for a, k, _ in when]); v = np.concatenate([np.full(k, c) for _, k, c in when]); s.t = t + r.uniform(0, 0.10, n); s.i = r.integers(0, len(y), n); w = r.uniform(0, 6.283, n); c = np.array(y)[s.i]; X = EX if x is None else x; near = c < CUT + 0.003; sy = np.where(near, np.abs(np.sin(w)), np.sin(w)); s.p = np.c_[X + 0.007 * np.cos(w), c + 0.006 * sy + near * 0.001, np.full(n, 0.001)]; s.v = np.c_[np.cos(w) * 0.4, sy * 0.4, np.ones(n)] * (v * r.uniform(0.3, 1.0, n))[:, None]; s.size = 0.0005 + 0.0021 * r.random(n) ** 2.4; s.T = 2 * s.v[:, 2] / 9.81 * 1.03; s.o = Stones("pops", n, cake.m[0], r); s.o.tone(cake._mixed(n, 0.72, 1.25))
        s.e = s.p + s.v * s.T[:, None]; k = np.abs(s.e[:, 1]) < 0.0225; s.size[k & (s.i == 1)] *= 0.6; s.v[k, 1] = np.where(s.i[k] == 0, 0.02, 0.4 * np.abs(s.v[k, 1])); s.e = s.p + s.v * s.T[:, None]; s._slow(clock, v, X, np.array(y), r)
    def _slow(s, clock, v, X, y, r):
        """at their true speed they would be in the air for one or two pictures and only blink. So every crumb lands where and when it did, but flies 4 to 6 pictures long, and never through a drill:
        lower and lower ways are tried, and if none is free it only comes up out of the soil where it lies"""
        n = s.n; s.end = s.t + s.T; s.long = r.uniform(0.17, 0.24, n); c = np.c_[np.full(n, X), y[s.i]]; way = s.e[:, :2] - c; far = np.maximum(np.hypot(*way.T), 1e-6); s.a = c.copy(); s.h = np.minimum(s.v[:, 2] ** 2 / 19.6, 0.013); todo = np.ones(n, bool); ok = ~todo; T_ = np.linspace(0.05, 1, 9); TT, TA = (np.array(o) for o in zip(*[drill(clock.pose(t / 96)) for t in range(int(clock.END * 96) + 1)]))
        for k, m in ((1.0, 0.6), (1.0, 0.8), (0.65, 0.7), (0.65, 0.88), (0.4, 0.8), (0.4, 0.95), (0.2, 0.95)):
            free = todo.copy(); s.a[free] = (c + way * (np.minimum(0.0085 + 0.012 * (m - 0.6), m * far) / far)[:, None])[free]
            for u in T_:
                q = s.a + (s.e[:, :2] - s.a) * u; z = 0.001 + 4 * u * (1 - u) * s.h * k + 0.004 * (1 if isinstance(clock, P.Out) else 0)
                j = np.clip(np.round((s.end - s.long * (1 - u)) * 96), 0, len(TT) - 1).astype(int); p = np.c_[q[:, 0], z] - TT[j]; d = (p * TA[j]).sum(1); side = p[:, 1] * TA[j, 0] - p[:, 0] * TA[j, 1]; free &= ~((d > -0.002) & (d < 0.094) & (np.hypot(side, np.abs(q[:, 1]) - 0.023) < P.CREST(np.clip(d / MM, 0, 93)) * MM + s.size * 1.1))
            s.h[free] *= k; ok |= free; todo &= ~free
        s.h[~ok] = 0; s.flies = ok; print("crumbs that fly:", int(s.flies.sum()), "of", n)
    def set(s, t, w, nose):
        u = np.clip(1 - (s.end - t) / s.long, 0, 1); q = np.where(s.flies[:, None], s.a + (s.e[:, :2] - s.a) * u[:, None], s.e[:, :2]); g = s.c.height(q[:, 0], q[:, 1], w, nose) + 0.2 * s.size; s.o.set(np.c_[q, g + 4 * u * (1 - u) * s.h], s.size * np.clip(u / 0.5, 0, 1))


def cord_line(p, tight, t, wob, cake, w, nose):
    """the rope from the tail to the left: a heavy chain that leaves the ground the further out the tighter it is pulled, then straight; wob = [(second, mm)]"""
    A = (place(p) @ [172.0, 3.6, -1.1, 1])[:3] * MM; l = np.linspace(0, 1, 420) ** 1.5 * 2.6; T_ = min(max(tight, 0.0), 1.15); bow = 9.0 * math.exp(-6.4 * T_); s0 = 0.10 * ss(0.65, 1.05, T_); tail = math.radians(p["tilt"]); x = A[0] - l; lie_ = 1 - ss(0.35, 0.8, T_)
    y = A[1] + 0.010 * np.sin(l * 31) * ss(0.03, 0.16, l) * lie_ + 0.03 * np.sin(l * 4.1) * ss(0.1, 0.8, l) * lie_; g = cake.h0(x, y) + 0.0021; h = max(A[2] - 0.002, 0.004); l0 = math.sqrt(2 * h / bow); z = A[2] + s0 * l - bow * l0 * l + bow * l * l / 2 if l0 < 2.6 else A[2] + s0 * l - (h / 2.6) * (1 - ss(0.65, 1.0, T_)) * l; z = np.where((l > l0) & (s0 < 0.005), -1.0, z); z = z + (math.tan(tail) + bow * min(l0, 0.3)) * l * np.exp(-l / 0.0075); z = np.maximum(z, g); k = np.exp(-(np.maximum(z - g, 0) / 0.0015)); z = z + 0.0006 * k
    for a, m, f in wob:
        q = t - a
        if 0 < q < 1.4: e = m * MM * (1 - math.exp(-30 * q)) * math.exp(-q / 0.26); u = ss(0, 0.05, l) * np.clip((z - g) / 0.008, 0, 1); z = z + e * u * np.sin(6.2832 * (l / 0.23 - f * q)) * 0.6 + e * u * np.sin(6.2832 * l / 0.31) * math.cos(6.2832 * f * 0.8 * q) * 0.6; y = y + 0.6 * e * u * np.sin(6.2832 * (l / 0.27 + f * 0.9 * q))
    return np.c_[x, y, np.maximum(z, g)]


def _scene(clock, out):
    c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 4, 2, 2, 4; G.OPT["bevel_samples"] = 2; G.rope(col=CORD); d = D.Dart(dirt=0.12, inside=False); [setattr(q.inputs["Specular IOR Level"], "default_value", 0.10) for q in G.MATS["ppacf"].node_tree.nodes if q.type == "BSDF_PRINCIPLED"]; cake = Cake(out); ride = Riders(cake, clock); scoopcut.behind(); f = cake.f; f.grass(2600, (-1.7, 1.7, 0.42, 2.0), lambda x, y: np.clip((y - 0.45 + 0.10 * f._s(f.a2, x * 6, y * 6, 0.02)) / 0.5, 0, 1) * 0.85, 0.046, 30, 21, "grass_near"); E.sun_sky(292.0, 19.0, 4.4, 1.0)
    A = [d.root] + [d.g[k] for k in ("podL", "podR", "augL", "augR", "axle")]; rp = F.Rope((330, 0)); b = lambda p: B0 - 360 * (p["turn"] + ride.start())
    def dart(s): p = clock.pose(min(max(s, 0), clock.END)); d.pose(podL=p["arm"], podR=p["arm"], augL=b(p), augR=-b(p), root=place(p))
    def common(i, wob, pops, down=0.0, nose=None):
        s = i / FPS; p = clock.pose(s); n = X0 - clock.trace(s) * MM if nose is None else nose; F.blurred(A, i, dart, s, 0.5); cake.set(p, n, down, 0.0 if out else P.part(s, clock.SPIN + 0.1, clock.BITE) ); ride.set(s, n); [q.set(s, p["way"], n) for q in pops]; g = 0.10 + 0.55 * min(P.WAY if out else p["way"], 40) / 40; d.set_dirt(0.12, 0.0, {q: g for q in ("drill_leg_L_auger", "drill_leg_R_auger")}); rp.set(F.clean_rope(cord_line(p, clock.rope(s), s, wob, cake, p["way"], n) / MM)); return s, p
    return d, cake, common


def view(t, x, z, w, up=0.075, side=0.0, f=13.0, focus=None): c = (x, CUT, z); return (t, (x + side, CUT - w * 70 / 36, z + up), c, 70, f, (x, CUT, z))          # w: metres that the picture is wide at the cut


@shot("ea6_drill", ev=0.78, noise=0.05, spp=8)
def ea6_drill(o):
    k = P.In(); d, cake, common = _scene(k, False); cam = Cam([view(0, 0.085, 0.004, 0.36, 0.12, 0.05), view(1.5, 0.075, 0.004, 0.31, 0.10, 0.03), view(2.9, 0.074, 0.006, 0.250, 0.07), view(5.2, 0.080, 0.034, 0.335, 0.05), view(6.6, 0.040, 0.004, 0.180, 0.045), view(7.7, 0.038, 0.002, 0.185, 0.048, -0.01), view(8.9, 0.056, 0.022, 0.285, 0.055, -0.01), view(11.5, 0.050, 0.018, 0.275, 0.058, -0.01), view(13.4, 0.044, 0.022, 0.290, 0.060), view(16.2, 0.032, 0.006, 0.268, 0.065), view(17.3, 0.026, 0.004, 0.270, 0.070), view(20.0, 0.020, -0.002, 0.255, 0.072)])
    gave = [(k.LIFT1 + 0.35, 40, 0.35), (k.LIFT2 + 0.45, 80, 0.45), (k.TOW + 0.25, 90, 0.5), (k.TOW + 0.55, 60, 0.4)]          # where the soil gives way under the pull
    pops = [Pops(cake, k, [(k.TOUCHED, 26, 0.25)], 4, SX), Pops(cake, k, [(q, 34, 0.42) for q in np.arange(k.SPIN + 0.25, k.BITE + 0.8, 0.10)], 8, SX - 0.004), Pops(cake, k, gave + [(q, 9, 0.30) for q in np.concatenate([np.arange(k.BITE + 0.8, k.IN1, 0.13), np.arange(k.UP1, k.IN2, 0.13), np.arange(k.UP2, k.IN3, 0.11)])])]; wob = [(k.LIFT1 - 0.05, 3.0, 6.5), (k.LIFT2 - 0.05, 4.0, 6.5), (k.TOW, 5.0, 7.0)]
    def fr(i): s, p = common(i, wob, pops, 0.32 * P.part(s_(i), 0.35, 1.55)); cam.set(s)
    s_ = lambda i: i / FPS; fr.marks = lambda i: _marks(k.pose(i / FPS)); return fr


def _marks(p):
    """the tip, the place where the near drill goes through the ground, and one 10 cm to the right of it on the ground and one 10 cm up along the drill: for the angle that is written on the picture (over_drill.py)"""
    t, a = drill(p); e = t + a * max(-t[1], 0) / a[1]; return dict(tip=(float(t[0]), CUT, float(t[1])), ground=(float(e[0]), CUT, 0.0), flat=(float(e[0]) + 0.1, CUT, 0.0), along=(float(e[0] + 0.1 * a[0]), CUT, float(0.1 * a[1])))


@shot("ea8_up", ev=0.78, noise=0.05, spp=8)
def ea8_up(o):
    k = P.Out(); d, cake, common = _scene(k, True); cam = Cam([view(0, 0.008, 0.002, 0.265, 0.070), view(1.3, 0.018, 0.012, 0.280, 0.060), view(2.5, 0.038, 0.028, 0.325, 0.055), view(3.2, 0.062, 0.022, 0.335, 0.055), view(4.1, 0.070, 0.012, 0.31, 0.070), view(5.0, 0.050, 0.006, 0.32, 0.085)]); pops = [Pops(cake, k, [(q, 20, 0.5) for q in np.arange(k.SPIN + 0.3, k.TIPS, 0.12)] + [(k.TIPS + 0.25, 60, 0.4)], 6, EXW(P.WAY))]; wob = [(k.PULL + 0.12, 4.0, 6.5)]
    def fr(i): s, p = common(i, wob, pops, 0.0, X0 - P.In().trace(20.0) * MM); cam.set(s)
    return fr
