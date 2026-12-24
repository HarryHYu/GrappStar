"""One still picture: what ribs do in dry sand. Left the smooth narrow wheel of the test cart, dug in to its hub; right the same wheel with the printed ring screwed on, standing on top.
    python ribs.py ribs OUT.png W H SAMPLES [key=value ...]       same arguments as shots.py; ribs_tall is the upright version
Wheel, axle and ring are the printed files (docs/next_version/test_cart/stl, docs/next_version/wheels_first/rib_ring/stl). The ribbed track is rolled with that ring: every groove is where a rib was. The heap and the pit are drawn by us, nothing was measured."""
import math, os, sys
import numpy as np, bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import shots as S, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb, M
from shots import o, shot
NEXT = os.path.join(S.HERE, "..", "..", "next_version"); R_, RO = 47.5, 54.9                      # radius of the wheel, over the ribs (mm)
RC, HZ, MID = 52.1, 9.45, 8.5                                                                 # ring's own frame (rib_ring.py): middle of the screw, half its width, middle of the wheel's width
S.EV.update(ribs=0.20, ribs_tall=0.20)


# ------------------------------------------------------------------------------------------------ parts
def stl(path):
    """one printed part, corners joined (mm, as it lies on the print bed). From cart_sand in shots.py, branch render/helper-19"""
    a = np.fromfile(os.path.join(NEXT, path), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84); v, i = np.unique(a["v"].reshape(-1, 3).round(4), axis=0, return_inverse=True); return v.astype(float), i.reshape(-1, 3)


def X4(r=np.eye(3), t=(0, 0, 0)): X = np.eye(4); X[:3, :3] = r; X[:3, 3] = t; return X
def turn(p): c, s = math.cos(p), math.sin(p); return X4([[c, 0, s], [0, 1, 0], [-s, 0, c]])             # about the axle; forward is +x


UP = X4([[1, 0, 0], [0, 0, -1], [0, 1, 0]], (0, MID, 0))                                         # ring's frame -> standing, axle along y, its outside to -y
WHEEL = X4(np.diag([-1.0, 1, -1]), (0, 0, 15.5)) @ X4(t=(-R_, -R_, 0))                          # wheel as printed -> in the ring (rib_ring/draw.py, body)
HALF = X4(t=(0.8, -109.987434 / 2, 0))                                                         # half ring as printed -> round the axle


def sandy(m):
    """the dust on a part in the colour of this sand"""
    for n in m.node_tree.nodes:
        if n.type == "MIX":
            for q in n.inputs:
                if q.type == "RGBA" and not q.is_linked:
                    for a, b in (("#4a3524", "#b39468"), ("#8a6b4a", "#dcc59c")):
                        if max(abs(x - y) for x, y in zip(q.default_value, srgb(a))) < 1e-4: q.default_value = srgb(b)
    return m


def put(name, v, f, mat, X, dirt=0.0, dz=-1.0, smooth=35):
    p = D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=smooth), "CART", None, X); p["print_up"] = [0.0, 0.0, 1.0]; p["dirt"] = dirt; p["dirt_z"] = dz; return p


def screw(X):
    """M3 x 8 with a hexagon socket, head on +x (frame of the ring)"""
    k = 48; a = np.arange(k) * 2 * math.pi / k; hexa = 1.25 / np.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6); g = 0.8 + 2.6
    rings = [(g - 8, 1.1), (g - 7.6, 1.5), (g, 1.5), (g, 2.6), (g + 0.15, 2.75), (g + 2.75, 2.75), (g + 3.0, 2.5), (g + 3.0, None), (g + 1.4, None)]
    v = np.vstack([np.c_[np.full(k, x), RC + (hexa if r is None else r) * np.cos(a), HZ + (hexa if r is None else r) * np.sin(a)] for x, r in rings]); n = len(rings); i = np.arange(n - 1)[:, None] * k; j = np.arange(k)
    f = np.stack([i + j, i + (j + 1) % k, i + k + (j + 1) % k, i + k + j], -1).reshape(-1, 4)[:, ::-1].tolist() + [list(range(k)), list(range((n - 1) * k, n * k))[::-1]]; return put("screw", v, f, M("zinc"), X)


def wheel(c, psi, ring, dust=0.10):
    """the cart's wheel with its axle, standing at c (mm, middle of the wheel); ring: with the two halves and their screws"""
    X = X4(t=c) @ turn(psi); w, a = stl("test_cart/stl/wheel.stl"), stl("test_cart/stl/axle.stl"); g = [put("wheel", *w, sandy(G.pla("cartwheel", o("wheelcol", "#383b41"), 0.5)), X @ UP @ WHEEL, dust, 0.0)]
    A = X4([[0, 0, -1], [0, 1, 0], [1, 0, 0]], (4.6, -10.0, -4.5))                                 # axle as printed -> axle() in cart.py: head outside, flat side up
    g.append(put("axle", *a, sandy(G.pla("cartaxle", "#d8a020", 0.42)), X4(t=c) @ X4([[0, -1, 0], [0, 0, 1], [1, 0, 0]], (0, -7.4, 0)) @ A, dust * 0.6, 0.0))           # as in the cart
    if ring:
        h = stl("wheels_first/rib_ring/stl/rib_cart_piece.stl"); m = sandy(G.pla("ribring", o("ringcol", "#ea6200"), 0.42))
        for t in (0.0, math.pi): Y = X @ turn(t) @ UP; g.append(put("ring", *h, m, Y @ HALF, dust * 0.8, 0.0)); g.append(screw(Y))
    return g


def outline(na=2880, nz=25):
    """how far the ring reaches out, for each angle and each place over its width, measured on the printed mesh"""
    v, f = stl("wheels_first/rib_ring/stl/rib_cart_piece.stl"); v = v + HALF[:3, 3]; t = BVHTree.FromPolygons(v.tolist(), f.tolist()); z = np.linspace(0.05, 18.85, nz); T = np.zeros((na, nz))
    for i in range(na // 2):
        a = (i + 0.5) * 2 * math.pi / na; d = Vector((math.sin(a), math.cos(a), 0))
        for k in range(nz): q = t.ray_cast(Vector((d.x * 70, d.y * 70, z[k])), -d, 30.0); T[i, k] = 70 - q[3] if q[0] is not None else R_
    T[na // 2:] = T[:na // 2]; return T, z


# ------------------------------------------------------------------------------------------------ sand. Colours, ripples and grains begun from cart_sand (class Sand, sand_mat) in shots.py, branch render/helper-19
def sand_mat(name="sand", grain=False):
    n = N(name); p = n.geo().outputs["Position"]; mm = n.vm("SCALE", p, scale=1000.0); gs = o("grain", 2.7)
    g = n.rnd() if grain else n.sep(n.voro(mm, gs, "F1", "Color"))[0]; fine = n.noise(mm, 1.6, 3.0, 0.7); soft = n.noise(mm, 0.02, 4.0, 0.6)
    dry = n.ramp(g, [(0.0, srgb("#8a7456")), (0.08, srgb("#c0a680")), (0.45, srgb("#dfccaa")), (0.85, srgb("#eee0c4")), (1.0, srgb("#faf4e6"))]); wet = n.ramp(g, [(0.0, srgb("#5a4630")), (0.3, srgb("#9a7f5a")), (0.8, srgb("#b89c72")), (1.0, srgb("#d8c39c"))])
    d = n.attr("moist") if not grain else n.math("GREATER_THAN", n.sep(n.voro(mm, 0.7, "F1", "Color"))[1], 0.85); c = n.mix(d, dry, wet); c = n.mix(n.mul(n.remap(soft, 0.42, 0.7), 0.22), c, srgb("#bd9f73"))
    h = n.add(n.mul(n.voro(mm, gs, "SMOOTH_F1"), -0.8), n.mul(fine, 0.8)); return n.finish(n.bsdf(base=c, rough=0.86, spec=0.25, normal=n.bump(h, 0.00036 if not grain else 0.0001, 0.9)))


def blur1(a, k):
    w = np.hanning(k + 2)[1:-1]; w /= w.sum(); return np.convolve(np.pad(a, k, mode="edge"), w, "same")[k:-k]


class Sand:
    """dry sand (mm). A fine height map (window win) with all that the wheels did, let slide down until no slope is steeper than sand can stand; plain soft sand outside"""
    def __init__(s, L, R, sink, psi, win=(-640, 230, -300, 300), step=0.6, seed=5, slide=160):
        s.a = E.fft_noise(1024, 1024, 0.004, 2.8, 0.03, 0.9, seed); s.b = E.fft_noise(1024, 1024, 0.0012, 2.0, 0.004, 0.05, seed + 1); s.c = E.fft_noise(1024, 1024, 0.0006, 1.2, 0.0011, 0.006, seed + 2); s.F = E.Field(seed, near=(0.1, 0.1), step=0.004)
        s.L, s.R, s.win, s.st = np.array(L, float), np.array(R, float), win, step; x = np.arange(win[0], win[1], step); y = np.arange(win[2], win[3], step); gx, gy = np.meshgrid(x, y, indexing="ij"); h = s.base(gx, gy); s.moistmap = np.zeros_like(h, np.float32)
        h = s.ribbed(h, x, y, gx, gy, sink, psi); h = s.dug(h, gx, gy); h = s.slump(h.astype(np.float32), slide); h += (0.09 * s.noise(s.c, gx, gy, 0.0006) + 0.11 * s.noise(s.b, gx, gy, 0.0012)).astype(np.float32); s.H = h

    def noise(s, g, x, y, step): return s.F._s(g, x / 1000, y / 1000, step)

    def base(s, x, y):
        r = np.hypot(x, y); far = np.clip((r - 230) / 480, 0, 1); far = far * far * (3 - 2 * far); warp = s.noise(s.a, x * 0.35 + 900, y * 0.35, 0.004); u = (x * 0.35 + y * 0.94) / 92.0 + warp * 0.6; t = u % 1.0; rip = np.where(t < 0.68, t / 0.68, (1 - t) / 0.32); rip = rip * rip * (3 - 2 * rip) - 0.5
        return 1.5 * s.noise(s.a, x * 0.8, y * 0.8, 0.004) * (1 + far) + far * (8.0 * rip + 9.0 * s.noise(s.a, x * 0.25, y * 0.25, 0.004)) + np.clip((r - 2500) / 9000, 0, 1) * 160 * s.noise(s.a, x * 0.012, y * 0.012, 0.004)

    def level(s, x, y): return float(np.mean(s.base(np.array([x - 30, x, x + 30.0]), np.array([y] * 3))))

    def ribbed(s, h, x, y, gx, gy, sink, psi):
        """roll the ring along x up to where it stands and keep the lowest it reached everywhere"""
        T, zr = outline(); na, nz = T.shape; xe, yc = s.R[0], s.R[1]; roll = RO - 1.6; b = np.arange(-400, 401) * 2 * math.pi / na; env = np.full(len(x) * nz, 1e3); off = np.arange(nz)[None]; path = np.arange(x[0] - 40, xe + 1e-6, 0.5); path += xe - path[-1]
        zb = blur1(s.base(path, np.full(len(path), yc)), 160); zb += s.level(xe, yc) - zb[-1]
        for xc, z0 in zip(path, zb):
            q = T[np.round((math.pi + b - psi - (xc - xe) / roll) / (2 * math.pi / na) - 0.5).astype(int) % na]; ix = np.round((xc - q * np.sin(b)[:, None] - x[0]) / s.st).astype(int); zz = z0 + RO - sink - q * np.cos(b)[:, None]; k = (ix >= 0) & (ix < len(x)); np.minimum.at(env, (ix * nz + off)[k], zz[k])
        env = env.reshape(len(x), nz); e = np.full((len(x), len(y)), 1e3); ry = yc + MID - y; k = np.flatnonzero((ry > 0) & (ry < 18.9))
        for j in k: u = np.interp(ry[j], zr, np.arange(nz)); i = min(int(u), nz - 2); e[:, j] = env[:, i] * (1 - u + i) + env[:, i + 1] * (u - i)
        side = np.maximum(np.abs(gy - (yc - 0.95)) - 9.45, 0); berm = 1.9 * np.exp(-((side - 5.0) / 4.5) ** 2) * (side > 0) * (1 + 0.45 * s.noise(s.b, gx, gy, 0.0012)); berm *= np.clip((xe - 5 - gx) / 40, 0, 1); front = 1.8 * np.exp(-((gx - xe - 34) / 11) ** 2 - ((gy - yc) / 12) ** 2)
        inside = (e < 500); s.moistmap = np.maximum(s.moistmap, np.clip((h - np.where(inside, e, h)) / 9.0, 0, 1) * 0.35).astype(np.float32); return np.where(inside, np.minimum(h, e), h + berm + front)

    def dug(s, h, gx, gy):
        """the smooth wheel: its narrow rut that gets deeper, the pit it dug, the sand it threw behind"""
        X, Y = gx - s.L[0], gy - s.L[1]; lump = s.noise(s.b, gx * 0.8, gy * 0.8, 0.0012); deep = 4.0 + 7.0 * np.clip((X + 260) / 180, 0, 1); a = np.abs(Y); rut = np.clip((7.6 - a) / 1.2, 0, 1) * (X < 0); h = h - deep * rut + 1.8 * np.exp(-((a - 12.5) / 4.0) ** 2) * (X < -40) * (1 + 0.4 * lump)
        h -= o("pit", 6.0) * np.exp(-((X - 2) / 58.0) ** 2 - (Y / 27.0) ** 2)                                      # sand has slid in from the front and the sides
        h += 3.2 * np.exp(-((np.hypot(X / 1.75, Y) - 40) / 11.0) ** 2) * (X < 60) * (1 + 0.10 * lump) * np.clip((60 - X) / 50, 0, 1)
        t = X + o("heapx", 84.0); sx = np.where(t > 0, 21.0, 31.0); w = 27.0 + np.clip(-t, 0, 90) * 0.30; heap = np.exp(-(np.abs(t) / sx) ** 1.9 - (np.abs(Y + 2) / w) ** 2.0); H = o("heap", 27.0) * heap * (1 + 0.10 * lump) + 3.0 * np.exp(-(np.clip(-t, 0, None) / 75) ** 2 - (Y / (30 + np.clip(-t, 0, None) * 0.25)) ** 2) * (t < 0)
        ch = np.exp(-(Y / 9.0) ** 2) * np.exp(-((X + 52) / 8.0) ** 2); h = h + deep * rut * np.clip(heap * 1.5, 0, 1) + H - 7.0 * ch; s.moistmap = np.maximum(s.moistmap, np.clip(heap * 1.3 + ch - 0.12, 0, 1) * 0.55 + 0.25 * np.exp(-(X / 60) ** 2 - (Y / 30) ** 2)).astype(np.float32); return h

    def slump(s, h, n, tan=0.70):
        lim = tan * s.st
        for _ in range(n):
            d = np.zeros_like(h)
            for ax in (0, 1):
                g = np.diff(h, axis=ax); q = np.sign(g) * np.maximum(np.abs(g) - lim, 0) * 0.24
                if ax == 0: d[:-1] += q; d[1:] -= q
                else: d[:, :-1] += q; d[:, 1:] -= q
            h = h + d
        return h

    def look(s, g, x, y, other):
        x, y = np.asarray(x, float), np.asarray(y, float); u, v = (x - s.win[0]) / s.st, (y - s.win[2]) / s.st; n, m = g.shape; ok = (u > 0) & (v > 0) & (u < n - 1.01) & (v < m - 1.01); u, v = np.clip(u, 0, n - 1.01), np.clip(v, 0, m - 1.01); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
        q = (g[i, j] * (1 - a) + g[i + 1, j] * a) * (1 - b) + (g[i, j + 1] * (1 - a) + g[i + 1, j + 1] * a) * b; e = np.minimum(np.minimum(u, n - 1 - u), np.minimum(v, m - 1 - v)) * s.st; w = np.where(ok, np.clip(e / 40, 0, 1), 0); return q * w + other * (1 - w)

    def z(s, x, y): return s.look(s.H, x, y, s.base(np.asarray(x, float), np.asarray(y, float)))

    def build(s, c, half, step=0.7, far=60000.0):
        X, Y = E.graded(c[0], step, half[0], far, 1.05), E.graded(c[1], step, half[1], far, 1.05); gx, gy = np.meshgrid(X, Y); v = np.c_[gx.ravel(), gy.ravel(), s.z(gx, gy).ravel()]; n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]
        me = D.mesh("sandground", v * D.MM, np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4), sand_mat(), smooth=0); me.shade_smooth(); me.attributes.new("moist", "FLOAT", "POINT").data.foreach_set("value", s.look(s.moistmap, v[:, 0], v[:, 1], 0.0).astype(np.float32)); D.obj("sand", me, "ENV"); print("sand", len(v), "points", flush=True)

    def lay(s, name, x, y, sz, mat, sub=2, sink=(-0.3, 0.5), rough=0.2, clear=True):
        """grains on the sand, never inside a wheel"""
        if clear:
            for c, w, r in ((s.L, 7.4, R_ + 1), (s.R, 10.8, RO + 1)): k = (np.abs(y - c[1]) < w + sz) & (np.abs(x - c[0]) < r); x, y, sz = x[~k], y[~k], sz[~k]
        r = s.rng; src = []
        for k in range(8): v, f = E.ico(sub, 400 + k, rough, 0.78, 2.0); q = D.obj("g", D.mesh("g", v, f, mat, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
        k = len(x); E.scatter(name, src, np.c_[x, y, s.z(x, y) + sz * r.uniform(*sink, k)] / 1000, r.uniform(0, 6.283, (k, 3)) * [0.5, 0.5, 1], sz / 1000, r.integers(0, 8, k))

    def grains(s, c, spread, k=260000, seed=17):
        s.rng = r = np.random.default_rng(seed); s.gm = m = sand_mat("grain", True); n = int(k); s.lay("fine", r.normal(c[0], spread[0], n), r.normal(c[1], spread[1], n), 0.13 + 0.19 * r.random(n) ** 2, m, 1)
        n = int(k * 0.05); s.lay("coarse", r.normal(c[0], spread[0], n), r.normal(c[1], spread[1], n), 0.26 + 0.34 * r.random(n) ** 3, m, 2)
        L = s.L; q = r.normal(size=(9000, 2)); d = np.abs(q[:, 0]) ** 1.3; s.lay("thrown", L[0] - 70 - 62 * d, L[1] + q[:, 1] * (13 + 0.16 * 62 * d), 0.20 + 0.45 * r.random(9000) ** 3, m, 2)                             # spray behind the smooth wheel
        for nm, p, hw in (("by_left", L, 10.0), ("by_right", s.R, 13.0)): n = 2200; t = r.uniform(-1, 1, n) * 62; sd = r.choice([-1, 1], n); s.lay(nm, p[0] + t, p[1] + sd * (hw + np.abs(r.normal(0, 7, n))), 0.18 + 0.36 * r.random(n) ** 3, m, 2)
        n = 60; u = r.random(n); st = E.stone_mat(); s.lay("bits", r.normal(c[0], spread[0] * 1.3, n), r.normal(c[1], spread[1] * 1.3, n), 0.7 + 2.0 * u ** 5, st, 3, (-0.2, 0.3), 0.14)

    def stick(s, parts, n, top, seed):
        """single grains that lie on the parts, more of them low down"""
        r = np.random.default_rng(seed); P, Q = [], []
        for ob in parts:
            me = ob.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); X = np.array(ob.matrix_basis); v = v.reshape(-1, 3) @ X[:3, :3].T + X[:3, 3]; a = v[t.reshape(-1, 3)] * 1000
            w = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); A = np.linalg.norm(w, axis=1) / 2; nz = w[:, 2] / (2 * A + 1e-9); k = (nz > 0.55) & (A > 1e-3); a, A = a[k], A[k]; i = r.choice(len(a), n * 4, p=A / A.sum()); u = r.random((n * 4, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; P.append(a[i, 0] + (a[i, 1] - a[i, 0]) * u[:, :1] + (a[i, 2] - a[i, 0]) * u[:, 1:])
        p = np.vstack(P); g = s.z(p[:, 0], p[:, 1]); up = p[:, 2] - g; k = (up > 0.2) & (r.random(len(p)) < np.exp(-up / top)); p = p[k][r.permutation(k.sum())[:n]]; sz = 0.12 + 0.20 * r.random(len(p)) ** 2; src = []
        for j in range(6): v, f = E.ico(1, 430 + j, 0.2, 0.8, 2.0); q = D.obj("g", D.mesh("g", v, f, s.gm, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
        E.scatter(f"stick{seed}", src, (p + np.c_[0 * sz, 0 * sz, sz * 0.6]) / 1000, r.uniform(0, 6.283, (len(p), 3)), sz / 1000, r.integers(0, 6, len(p)))


def scene(L, R, view, psi=-55.0, win=(-640, 230, -300, 300), half=(330, 230), spread=(190, 130)):
    """L, R: where the two wheels stand (mm, x is the way they roll)"""
    sink = o("sink", 7.0); p = math.radians(o("psi", psi)); s = Sand(L, R, sink, p, win, o("map", 0.6)); s.build(view, half, o("step", 0.8)); s.grains(view, spread, o("grains", 420000.0))
    zl, zr = s.level(*L) + o("dug", -2.7), s.level(*R) + RO - sink; a = wheel((L[0], L[1], zl), p, False, 0.0); b = wheel((R[0], R[1], zr), p, True, 0.0); s.stick(a, 1700, 8.0, 71); s.stick(b, 700, 6.0, 72); print("wheels at", L, round(zl, 1), R, round(zr, 1)); return s


def light(az, el):
    """low warm sun; the picture is balanced for daylight a little on the warm side"""
    E.sun_sky(o("az", az), o("el", el), o("sun", 5.4), o("sky", 0.66)); v = bpy.context.scene.view_settings; v.use_white_balance = True; v.white_balance_temperature = o("white", 7900.0)


@shot
def ribs():
    """side by side, seen from behind: where the wheels came from lies in front"""
    th = math.radians(o("theta", 35.0)); d = o("apart", 200.0); u = np.array([math.sin(th), -math.cos(th)]) * d / 2; el = math.radians(o("up", 29.0)); k = o("dist", 0.81)
    scene(tuple(-u), tuple(u), (-70.0, 0.0)); light(203.0, 11.5)
    t = np.array(o("tgt", (-0.034, -0.002, 0.024))); c = t + k * np.array([-math.cos(th) * math.cos(el), -math.sin(th) * math.cos(el), math.sin(el)]); E.camera(tuple(c), tuple(t), o("lens", 70.0), o("f", 14.0), focus=o("focus", (0.0, 0.0, 0.035)))


@shot
def ribs_tall():
    """upright: the stuck wheel farther back on the left, the ribbed one in front on the right, its track runs down through the picture"""
    th = math.radians(o("theta", 25.0)); a, b = o("apart", 130.0) / 2, o("deep", 80.0) / 2; u, w = np.array([math.sin(th), -math.cos(th)]), np.array([math.cos(th), math.sin(th)]); el = math.radians(o("up", 33.0)); k = o("dist", 0.88)
    scene(tuple(-a * u + b * w), tuple(a * u - b * w), (-60.0, 0.0), win=(-640, 260, -280, 280), half=(360, 190), spread=(210, 120)); light(203.0, 11.5)
    t = np.array(o("tgt", (-0.0275, 0.003, 0.0))); c = t + k * np.array([-math.cos(th) * math.cos(el), -math.sin(th) * math.cos(el), math.sin(el)]); E.camera(tuple(c), tuple(t), o("lens", 60.0), o("f", 14.0), focus=o("focus", (0.0, 0.0, 0.035)))


if __name__ == "__main__": S.main()
