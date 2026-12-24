"""What the film s_lay_scoop needs: the 140 g scoop is laid down on nose and line end; the finger goes away and it leans back; laid down again, the finger stays on the line end while the cord
draws 10 cm; then the cord pulls and the scoop digs in.  Metres. "Pull frame": x = the way of the pull, z up; in the scene x is turned round (the pull goes to the left).
CALCULATED: the way the scoop leans back and its first 10 cm (data/lay_scoop.npz, export_lay.py), the pull after that (data/scoop_cut.npz, export_scoop.py). DRAWN: the gloves, the cord when it is loose, all the sand.
The sand: a height for each place; the blade lifts what lies above it, sand slides where it is steeper than 33 degrees, and falls down again behind the blade. Good for a picture, not for numbers."""
import math, os
import numpy as np, bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
import gs_env as E, gs_mats as G, gs_models as D, scoopcut as K, beach as B, scoop_edge as SE, finger as FG
from gs_models import mesh, obj

HERE = os.path.dirname(os.path.abspath(__file__)); TIP = B.TIP - B.HINGE; EYE = np.array([B.data.d["eye"][0], 0.0, B.data.d["eye"][1]]); APEX = np.array([49.0, 0.0, 107.0]); FPS = 24
LAY = dict(np.load(os.path.join(HERE, "data", "lay_scoop.npz")))
# film seconds. Lay down, then a cut; the finger goes away, the scoop leans back; the finger brings it back and stays while the cord draws 10 cm; the cord pulls
T = dict(down=1.7, cut=2.5, lift=3.15, fall=3.35, fell=4.75, back=5.6, press=6.0, laid=7.1, draw=7.7, drawn=9.6, off=9.75, pull=10.35, stop=13.1, end=14.0)
SLOW = 0.24 / (T["fell"] - T["fall"])                              # the 0.24 s of falling take this long in the film: about six times slower than calculated


def ease(u): u = np.clip(u, 0.0, 1.0); return float(u * u * (3 - 2 * u))
def between(s, a, b): return ease((s - a) / (b - a))
def part(s, a, b): return between(s, T[a], T[b])


def smooth_way(P):
    """the first centimetres of the drawn way shake because the line is a spring: running mean"""
    k = 22; g = np.hanning(2 * k + 1); g /= g.sum(); Q = np.vstack([np.repeat(P[:1], k, 0), P, np.repeat(P[-1:], k, 0)]); return np.stack([np.convolve(Q[:, j], g, "valid") for j in range(3)], 1)


_u = np.linspace(0, 1, 400); _v = np.cumsum(np.minimum(1, np.minimum(_u, 1 - _u) / 0.18)); RAMP = (_u, (_v - _v[0]) / (_v[-1] - _v[0]))          # starts and stops gently, even in between


def poses():
    """for each film picture (turn, x of the nose, z of the nose)"""
    def of(l): R = l[:, 9:18].reshape(-1, 3, 3); q = l[:, 6:9] + R @ LAY["tip"]; return np.c_[np.arctan2(R[:, 2, 0], R[:, 0, 0]), q[:, 0], q[:, 2]]
    def at(P, i): return np.array([np.interp(i, np.arange(len(P)), P[:, k]) for k in range(3)])
    fall, hand = of(LAY["fall"]), smooth_way(of(LAY["hand"])); dt = float(LAY["dt"])
    s0 = fall[0].copy(); s0[2] = -0.004                              # the nose a few millimetres in, as after setting it down
    P = B.data.P; way = P[:, 0]; cut = np.c_[P[:, 3], P[:, 1] + TIP / 1000 * np.cos(P[:, 3]), P[:, 2] + TIP / 1000 * np.sin(P[:, 3])]
    def c(p): return np.array([np.interp(p, way, cut[:, k]) for k in range(3)])
    p0, pe = 0.107, way[-1]; off = hand[-1] - c(p0); out = []
    for i in range(int(T["end"] * FPS) + 1):
        s = i / FPS
        if s < T["fall"]: q = s0 + [0, 0, 0.045 * (1 - between(s, 0.0, T["down"]))]
        elif s < T["press"]: q = at(fall, min((s - T["fall"]) * SLOW, 1.4) / dt); u = ease((s - T["fall"]) / 0.12); q = s0 * (1 - u) + q * u
        elif s < T["draw"]: u = part(s, "press", "laid"); q = at(fall, 700) * (1 - u) + s0 * u; q[2] += 0.004 * math.sin(math.pi * u)
        elif s < T["pull"]: u = part(s, "draw", "drawn"); v = ease((s - T["draw"]) / 0.35); q = s0 * (1 - v) + at(hand, u * (len(hand) - 1)) * v
        else:                                                        # from the end of one sum over to the other: they differ by 4 degrees and 5 mm here
            u = min((s - T["pull"]) / (T["stop"] - T["pull"]), 1.0); u = float(np.interp(u, RAMP[0], RAMP[1])); k = 1 - ease(u * 3); q = c(p0 + (pe - p0) * u) + off * [k, 1, k]
        out.append(q)
    return np.array(out)


def line(P, i):
    """angle of the cord in the pull (data/scoop_cut.npz), at the same depth of the nose"""
    d = B.data.P; z = -(d[:, 2] + TIP / 1000 * np.sin(d[:, 3])); return float(np.interp(-P[i][2], np.maximum.accumulate(z), d[:, 5]))


def matrix(q):
    """scoop (m, u - hinge turned round to -x, v, n) -> scene"""
    a, x, z = q; c, s = math.cos(a), math.sin(a); L = TIP / 1000; return np.array([[c, 0, s, -(x - c * L)], [0, 1, 0, 0], [-s, 0, c, z - s * L], [0, 0, 0, 1.0]])


def local(p): return np.atleast_2d(p) * [-1, 1, 1] / 1000.0
def place(q, p): return (matrix(q) @ np.r_[local(p)[0], 1.0])[:3]


class Sand:
    D = 0.002; X0, X1, Y1 = -0.26, 0.66, 0.24
    def __init__(s, P, sub=3):
        s.P, s.sub = P, sub; s.x = np.arange(s.X0, s.X1, s.D); s.y = np.arange(-s.Y1, s.Y1 + 1e-9, s.D); s.gx, s.gy = np.meshgrid(s.x, s.y); r = np.random.default_rng(4)
        s.f = E.Field(31, rough=1.0); X = E.graded(-0.17, 0.0016, 0.50, 16.0, 1.035); Y = E.graded(0.0, 0.0016, 0.40, 16.0, 1.035); s.mx, s.my = np.meshgrid(X, Y); n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]
        s.base = s.rough(s.mx, s.my); me = mesh("ground", np.c_[s.mx.ravel(), s.my.ravel(), s.base.ravel()], np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4), B.sand_mat(), smooth=0)
        me.shade_smooth(); me.attributes.new("moist", "FLOAT", "POINT"); s.top = obj("ground", me, "ENV")
        mat = K.sand_mat("dry_grain", "grain"); pal = ("#d3b688", "#ddc69c", "#c4a577", "#e9dab8", "#b08f62", "#8a6c4a"); s.st = []; white = ("#efe6d6", "#e3cdb8", "#c99a80")
        for name, k, lo, hi, p, col, sink, sub_, rad in (("grains", 430000, 0.0003, 0.0010, 3.2, pal, (-0.3, 0.4), 1, 0.74), ("crumbs", 6500, 0.0010, 0.0026, 3.0, pal[:4], (-0.35, 0.25), 2, 0.62),
                                                         ("grains_far", 70000, 0.0006, 0.0018, 3.2, pal[:4], (-0.4, 0.2), 1, 2.6), ("shells", 150, 0.002, 0.006, 2.6, white, (-0.25, 0.05), 1, 0.9)):
            th = r.uniform(0, 6.283, k); d = rad * r.random(k) ** 0.8; q = 1 - p; sz = (lo ** q + r.random(k) * (hi ** q - lo ** q)) ** (1 / q); st = K.Stones(name, k, mat, r, sub=sub_)
            st.tone(np.clip(np.array([K.rgb(h) for h in col])[r.integers(0, len(col), k)] * r.uniform(0.85, 1.12, k)[:, None], 0, 0.95)); s.st.append((st, np.c_[0.29 - d * np.cos(th), d * np.sin(th)], sz, sz * r.uniform(*sink, k)))
        s.home = [q[1].copy() for q in s.st]; s.reset()

    def rough(s, x, y):
        """the sand before anybody touched it: smoothed by hand, low waves further away"""
        a, b, c = (s.f._s(k, x, y, s.f.dx) for k in (s.f.a, s.f.b, s.f.c)); ph = (x * 0.8 - y * 0.6) / 0.11 * 6.283 + 2.0 * s.f._s(s.f.a2, x * 8, y * 8, 0.02); u = (ph / 6.283) % 1.0; rip = np.where(u < 0.7, u / 0.7, (1 - u) / 0.3) - 0.5
        near = np.clip(1.5 - np.hypot((x + 0.34) / 1.9, y / 0.85) / 0.42, 0, 1); far = np.clip((np.hypot(x, y) - 0.8) / 1.5, 0, 1)
        return 0.0013 * a + 0.0006 * b + 0.0002 * c + rip * 0.006 * (1 - near) + far * 0.02 * s.f._s(s.f.a2, x * 2, y * 2, 0.02)

    def reset(s): s.i = 0; s.h = np.zeros_like(s.gx); s.lift = np.zeros_like(s.h); s.was = np.zeros(s.h.shape, bool); s.new = np.zeros_like(s.h); s.xy = [h.copy() for h in s.home]; s.z1 = np.zeros_like(s.h); s.under = s.was.copy(); s.show = s.h.copy(); s.cut = (0.0, 0.0)

    def blade(s, q):
        """height of the upper face of the blade over each place, and where the blade is"""
        a, xn, zn = q; d = xn - s.gx; u = TIP - d * 1000 / math.cos(a); return zn + d * math.tan(-a), (d > 0) & (u > -B.HINGE) & (np.abs(s.gy) * 1000 < B.half_width(u + B.HINGE))

    def step(s, q0, q1):
        i0, i1 = np.clip(((np.array([q1[1] - 0.24, q1[1] + 0.12]) - s.X0) / s.D).astype(int), 0, len(s.x)); w = np.s_[:, i0:i1]; h, lift, was, new = s.h[w], s.lift[w], s.was[w], s.new[w]          # only round the scoop
        z0, z1, in1 = s.blade(q0)[0][w], *(v[w] for v in s.blade(q1)); under = in1 & (z1 < h); up = np.where(was & under, z1 - z0, 0.0); h += up; lift[:] = np.where(under, lift + up, lift)
        gone = was & ~under; h -= np.where(gone, np.clip(lift, 0, None) * 0.92, 0.0); lift[~under] = 0.0; was[:] = under; floor = np.where(under, z1, -1.0); lim = s.D * math.tan(math.radians(33.0)); new *= 0.94; new[gone] = 1.0; new[under] = 0.0
        if new.max() > 0.05: soft = np.clip(gaussian_filter(new, 2.0) * 1.3, 0, 1) * ~under; h += (gaussian_filter(np.where(under, h - lift, h), (1.0, 4.0)) - h) * soft * 0.5                    # it falls down loosely, not in steps
        for _ in range(26):                                            # what is too steep slides down
            for ax in (0, 1):
                a, b = (h[:-1], h[1:]) if ax == 0 else (h[:, :-1], h[:, 1:]); fa, fb = (floor[:-1], floor[1:]) if ax == 0 else (floor[:, :-1], floor[:, 1:]); g = b - a
                e = np.sign(g) * np.clip(np.abs(g) - lim, 0, None) * 0.24; e = np.where(e > 0, np.minimum(e, np.clip(b - fb, 0, None) * 0.25), np.maximum(e, -np.clip(a - fa, 0, None) * 0.25)); a += e; b -= e
        s.z1[:] = 0.0; s.z1[w] = z1; s.under[:] = False; s.under[w] = under; dx = q1[1] - q0[1]
        for xy in s.xy: j, i, ok = s.cell(xy); xy[ok, 0] += dx * 0.55 * np.clip(s.lift[j, i] / 0.012, 0, 1)

    def cell(s, xy):
        i, j = ((xy[:, 0] - s.X0) / s.D + 0.5).astype(int), ((xy[:, 1] + s.Y1) / s.D + 0.5).astype(int); ok = (i >= 0) & (i < len(s.x)) & (j >= 0) & (j < len(s.y)); return j[ok], i[ok], ok

    def look(s, x, y):
        """how much higher the sand is now (scene x, y)"""
        u, v = np.clip((-x - s.X0) / s.D, 0, len(s.x) - 1.001), np.clip((y + s.Y1) / s.D, 0, len(s.y) - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; h = s.show
        return h[j, i] * (1 - a) * (1 - b) + h[j, i + 1] * a * (1 - b) + h[j + 1, i] * (1 - a) * b + h[j + 1, i + 1] * a * b

    def slit(s, x, y):
        """the cord cuts into the sand where it runs under it: a narrow groove from the line end to where it comes out"""
        a, b = s.cut; return 0.0 if b - a < 0.004 else K.ss(a, a + 0.06, x) * K.ss(b + 0.030, b - 0.03, x) * (0.0024 * np.exp(-((np.abs(y) - 0.0066) / 0.0028) ** 2) - 0.0060 * np.exp(-(y / 0.0032) ** 2)) * np.clip((b - x) / 0.05, 0.3, 1)

    def z(s, x, y): h = s.look(x, y) + s.slit(-x, y); return s.rough(x, y) * (1 - 0.35 * np.clip(np.abs(h) / 0.01, 0, 1)) + h

    def set(s, i, cut):
        s.cut = cut
        if i < s.i: s.reset()
        while s.i < i:
            q0, q1 = s.P[s.i], s.P[s.i + 1]
            if np.abs(q1 - q0).max() > 1e-6:
                for k in range(s.sub): s.step(q0 + (q1 - q0) * k / s.sub, q0 + (q1 - q0) * (k + 1) / s.sub)
            s.i += 1
        s.show = s.h.copy(); thin = s.under & (s.h - s.z1 < 0.0012); s.show[thin] = np.minimum(s.h, s.z1 - 0.004)[thin]
        me = s.top.data; me.vertices.foreach_set("co", np.c_[s.mx.ravel(), s.my.ravel(), s.z(s.mx, s.my).ravel()].astype(np.float32).ravel()); me.update()
        for (st, _, sz, dz), xy in zip(s.st, s.xy): x = -xy[:, 0]; st.set(np.c_[x, xy[:, 1], s.z(x, xy[:, 1]) + dz], sz)


class Scoop:
    def __init__(s):
        V, F = B.scoop_mesh(); SE.world = local; a = math.radians(14.0); s.o = [obj("scoop", mesh("scoop", local(V), F, G.tpu("scoop", "#ff6a13"), smooth=30), "SCOOP")]
        cv, cf = B.data.d["coins_v"].astype(float), B.data.d["coins_f"]; coin = G.metal("coin", (0.78, 0.60, 0.34, 1), 0.34, 0.2, (0, 0, 0), dirt=False, scale=0.1)
        for side in (1, -1): s.o.append(obj("coins", mesh("coins", local(cv * [1, side, 1]), cf if side < 0 else cf[:, ::-1], coin, smooth=30), "SCOOP"))
        s.o += SE.blade_coins(BVHTree.FromPolygons(V.tolist(), F.tolist()), coin); bpy.data.materials["tape"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.28
        for q in s.o: q["print_up"] = (-math.cos(a), 0.0, math.sin(a)); q["dirt"] = 0.0; q["dirt_z"] = -1.0; q.visible_diffuse = False          # no red light from the blade on the sand: with few samples it would flicker
        s.end = V[V[:, 0] > EYE[0] - 6.0]

    def set(s, q):
        for o in s.o: o.matrix_world = Matrix(matrix(q).tolist())

    def top(s, q):
        """highest point of the line end"""
        p = (matrix(q) @ np.c_[local(s.end), np.ones(len(s.end))].T).T[:, :3]; return p[p[:, 2].argmax()]


class Hand:
    """a glove of finger.py that moves: its anchor is the finger tip, or the closed fist"""
    def __init__(s, *a, **k): old = set(bpy.data.objects); FG.glove(*a, **k); bpy.context.view_layer.update(); s.at = np.array(a[2]); s.o = [(o, np.array(o.matrix_world)) for o in bpy.data.objects if o not in old]

    def set(s, p, tip=0.0):
        """p: where the anchor is; None: not in the picture. tip: degrees the hand is turned about the way of the pull"""
        for o, m in s.o:
            o.hide_render = p is None
            if p is None: continue
            c, q = math.cos(math.radians(tip)), math.sin(math.radians(tip)); R = np.array([[1, 0, 0], [0, c, -q], [0, q, c]]); w = m.copy(); w[:3, :3] = R @ m[:3, :3]; w[:3, 3] = R @ (m[:3, 3] - s.at) + p; o.matrix_world = Matrix(w.tolist())


class Cord:
    def __init__(s): s.m = G.rope("cord", B.CORD)

    def set(s, q, tight, sand, hand):
        """tight 0: loose on the sand; 1: straight from the line end to `hand` (scene point)"""
        for o in [o for o in bpy.data.objects if o.name.startswith("rope")]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        e = place(q, EYE); l = np.linspace(0, 1, 420) ** 1.3; g = hand - e; S = e + g * l[:, None]; d = l * np.linalg.norm(g); y = 0.020 * np.sin(d * 17) * K.ss(0.0, 0.12, d) + 0.010 * np.sin(d * 41 + 1) * K.ss(0.02, 0.15, d)
        x = e[0] + g[0] * l * 0.97; low = sand.z(x, y) + 0.0015; low = low + (e[2] + 0.001 - low[0]) * np.exp(-d / 0.028); u = ease(tight); P = np.c_[x, y, low] * (1 - u) + S * u; t = (P[14] - P[0]) / np.linalg.norm(P[14] - P[0])
        D.line_obj("rope", P * 1000, "SCOOP", 1.6, m=s.m); w = 0.0052; pts = ((0, 0), (0, -w), (0.0035, -w - 0.0003), (0.0065, -w * 0.7), (0.009, 0), (0.0065, w * 0.7), (0.0035, w + 0.0003), (0, w), (0, 0))
        D.line_obj("rope_loop", D.smooth_path(np.array([e + t * a + np.array([0, 1.0, 0]) * b for a, b in pts]) * 1000, 6), "SCOOP", 1.4, m=s.m)


def scene(tall, cam_key, OPT):
    P = poses(); sand = Sand(P); sc = Scoop(); cord = Cord(); s0 = P[int(2.8 * FPS)]; e0 = sc.top(s0)
    fin = Hand("point", (163, 27, -41.5), tuple(e0), (0.10, -0.80, -0.55), (0.0, 0.40, 1.0), left=True); fist = Hand("grip", (88, 8, -22), tuple(place(s0, APEX)), (-0.25, -0.75, -0.60), (0.3, -0.55, 0.8))
    E.sun_sky(float(OPT.get("az", 330)), float(OPT.get("el", 17.0)), float(OPT.get("sun", 4.6)), 1.0, warm=(1.0, 0.72, 0.48)); cam = E.camera((-0.5, -0.8, 0.4), (0, 0, 0), 55, 8.0, (0, 0, 0)); away = np.array([0.0, 0.10, 0.16])

    def fr(i):
        s = i / FPS; q = P[i]; e = place(q, EYE); u = between(s, T['drawn'], T['pull'] + 0.2); a = 0.0998 * (1 - u) + line(P, i) * u; q_ = np.array([-math.cos(a), 0, math.sin(a)]); tight = between(s, T['laid'] + 0.1, T['draw'] + 0.05); sand.set(i, (-e[0], -e[0] + max(0.0, 0.002 - e[2]) / math.tan(a)) if tight > 0.99 else (0.0, 0.0)); sc.set(q); top = sc.top(q); u = None
        if s < T["cut"]: u = 0.0
        elif s < T["fell"]: u = 0.0 if s < T["lift"] else 0.25 * part(s, "lift", "fall") + 0.75 * between(s, T["fall"], T["fall"] + 0.9)
        elif s < T["laid"]: u = 1 - between(s, T["back"] - 0.55, T["press"])
        else: u = (2.3 if tall else 1.6) * between(s, T["off"], T["pull"])
        gone = u in (1.0, 1.6, 2.3)
        if tall and T["lift"] < s < T["laid"]:                       # the tall picture shows more above: the hand goes further before it is out of it
            more = between(s, T["fall"] + 0.3, T["fall"] + 1.3) if s < T["fell"] else 1 - between(s, T["fell"], T["back"] + 0.1); u += more; gone = more == 1.0
        fist.set(place(q, APEX) if s < T["cut"] else None); fin.set(None if gone else (e0 if T["lift"] < s < T["fell"] else top) + away * u, -14 * min(u, 1.6))
        cord.set(q, tight, sand, e + q_ * 1.7)
        # the camera: near at first, then it goes along with the scoop
        v = part(s, "draw", "stop"); go = -(q[1] - s0[1]) * 0.90 if s > T["draw"] else 0.0; ahead = between(s, T['drawn'], T['stop']); tgt = np.array([-0.09 + go - (0.095 if tall else 0.075) * ahead, 0.0, 0.053 - 0.03 * v])
        if s < T["cut"]: pos = tgt + (np.array([-0.42 + 0.02 * s, -0.66, 0.46]) if tall else np.array([-0.60 + 0.02 * s, -0.53, 0.38]))
        elif tall: pos = tgt + np.array([-0.62, -0.40, 0.45 + 0.03 * v]) * (1.0 - 0.02 * v)
        else: pos = tgt + np.array([-0.34, -0.56, 0.26 + 0.05 * v]) * (1.0 + 0.06 * v)
        if "cam" in OPT: pos = tgt + np.array([float(z) for z in OPT["cam"].split(",")])
        cam_key(cam, tuple(pos), tuple(tgt), float(OPT.get("lens", 46 if tall else 50)), (tgt[0] + 0.02, -0.03, 0.03))
    return fr


if __name__ == "__main__":                                         # python layscoop.py: writes the times and the way of the scoop for the sound (sounds/tracks.py), after every change of T or poses()
    np.savez_compressed(os.path.join(HERE, "data", "lay_film.npz"), names=np.array(list(T)), times=np.array(list(T.values())), poses=poses().astype(np.float32))
