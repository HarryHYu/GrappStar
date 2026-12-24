"""sand_cart and sand_cart_tall: the printed test cart (docs/next_version/test_cart) before a turned pull, as page 3 of
docs/next_version/which_ground/SAND_DAY.pdf draws it: four sticks tied along two thin spokes of each wheel, turned to ten o'clock, a cross stick over each
pair, the wheels dug in to the axles in damp sand, the cord running forward out of the picture. No words, no numbers.
data/test_cart.npz holds deck, wheels and axles as cart.py places them (mm, x forward, hard ground at z = 0). shots.py takes it in by register()."""
import os, math
import numpy as np, bpy
from mathutils import Matrix
import gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
from shot_mornings import wood_mat

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "test_cart.npz")
R, XA, FACE, SAND = 47.5, 98.0, 104.8, 45.0                    # mm: wheel radius, half the wheelbase, the wheels' outer face, the sand's height (the axles)
ANG = math.radians(-60.0)                                      # ten o'clock: the tops lean back, against the way of the pull


def turned(x, z):
    """(x, z) round an axle, in the sticks' own frame -> turned to ten o'clock (as in sticks.py)"""
    return x * math.cos(ANG) + z * math.sin(ANG), -x * math.sin(ANG) + z * math.cos(ANG)


def cart():
    Z = np.load(DATA)
    mats = dict(deck=G.pla("cart_blue", "#2f5f9e", 0.4), wheel=G.pla("cart_black", "#26282c", 0.42), axle=G.pla("cart_orange", "#ff6a13", 0.36))
    for n in sorted({k.split("|")[0] for k in Z.files}):
        v, f = Z[n + "|v"].astype(float), Z[n + "|f"].astype(np.int64)
        if n.startswith("wheel"):                                                     # pins out and turned 30 degrees on: two thin spokes that stood at 11 o'clock lie along the stick at 10
            a = math.radians(-30.0); x0 = XA if n[6] == "F" else -XA; x, z = v[:, 0] - x0, v[:, 2] - R
            v = np.c_[x0 + x * math.cos(a) + z * math.sin(a), v[:, 1], R - x * math.sin(a) + z * math.cos(a)]
        D.obj(n, D.mesh(n, v * D.MM, f, mats[n.split("_")[0]], smooth=30), "BASE")


def loop_(pts, r, m, name="twine"):
    v, f = D.tube(D.resample(np.array(pts, float), 1.5), r, 8); D.obj(name, D.mesh(name, v * D.MM, f, m, smooth=70), "BASE")


def sticks():
    wood = wood_mat("stick", 1.05); twine = G.plain("jute", "#b08a55", 0.85, 0.2, tex=6.0, bev=0.0)
    for sy in (-1, 1):
        tops = []
        for sx in (-1, 1):
            a = np.array(turned(15.5, -40.0)); b = np.array(turned(15.5, 280.0)); y = sy * (FACE + 5.3)
            b_ = D.Build(); b_.cyl((sx * XA + a[0], y, R + a[1]), (sx * XA + b[0], y, R + b[1]), 5.0, wood, seg=40); b_.make("stick", "BASE")
            u = (b - a) / np.linalg.norm(b - a); p = np.array([-u[1], u[0]])
            for s in (42.0, -39.0):                                                   # tied twice, round the stick and the rim
                c = np.array(turned(15.5, s)); pts = []
                for k in range(5):
                    o_ = c + u * (k * 1.7 - 3.4); q = lambda d, yy: (sx * XA + o_[0] + p[0] * d, sy * yy, R + o_[1] + p[1] * d)
                    pts += [q(-5.9, FACE - 14.8), q(-5.9, FACE + 9.5), q(-3.0, FACE + 11.0), q(3.0, FACE + 11.0), q(5.9, FACE + 9.5), q(5.9, FACE - 14.8), q(3.0, FACE - 15.4)]
                loop_(pts, 0.8, twine)
            top = np.array(turned(15.5, 270.0)); tops.append((sx * XA + top[0], R + top[1]))
        (x0, z0), (x1, z1) = tops; y = sy * (FACE + 14.6); b_ = D.Build(); b_.cyl((x0 - 52, y, z0), (x1 + 52, y, z1), 5.0, wood, seg=40); b_.make("cross", "BASE")
        for x, z in tops:                                                             # tied loosely
            t = np.linspace(0, 8 * math.pi, 200); loop_(np.c_[x + (t / (8 * math.pi) - 0.5) * 9, sy * (FACE + 10.0) + 10.4 * np.cos(t), z + 6.4 * np.sin(t)], 0.8, twine)


# ------------------------------------------------ the bottles and their strings: the model of render/helper-27 (commit bd397de8)
def turned_part(name, xs, rs, mat, centre, col="BASE", seg=72, wob=None, flip=False):
    """turned part with its axis along x (mm)"""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); xs, rs = np.asarray(xs, float), np.asarray(rs, float); r = rs[:, None] * np.ones(seg)
    if wob is not None: r = wob(xs[:, None], a[None], r)
    v = np.stack([xs[:, None] + 0 * r, r * np.cos(a), r * np.sin(a)], -1).reshape(-1, 3) + centre; n = len(xs); i = np.arange(n - 1)[:, None] * seg; j = np.arange(seg); k = (j + 1) % seg
    f = np.stack([i + j, i + k, i + seg + k, i + seg + j], -1).reshape(-1, 4).tolist() + [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
    if not flip: f = [q[::-1] for q in f]
    return D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=50), col)


def clear_mat_(name, ior, tint, rough, shade):
    """clear stuff; for shadow rays nearly open, so that light comes through it without caustics"""
    n = N(name); b = n.bsdf(base=tint, rough=rough, ior=ior, trans=1.0, spec=0.5); lp = n.node("ShaderNodeLightPath"); t = n.node("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = shade
    m = n.node("ShaderNodeMixShader"); n.put(m.inputs[0], lp.outputs["Is Shadow Ray"]); n.nt.links.new(b.outputs[0], m.inputs[1]); n.nt.links.new(t.outputs[0], m.inputs[2]); return n.finish(m)


def pet_mat():
    """the thin wall: nearly open, a little shine at flat angles"""
    n = N("pet"); w = n.node("ShaderNodeLayerWeight"); w.inputs["Blend"].default_value = 0.22; t = n.node("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (0.965, 0.985, 0.99, 1); g = n.node("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = 0.07
    m = n.node("ShaderNodeMixShader"); n.put(m.inputs[0], n.mul(w.outputs["Fresnel"], 0.55)); n.nt.links.new(t.outputs[0], m.inputs[1]); n.nt.links.new(g.outputs[0], m.inputs[2]); return n.finish(m)


LEVEL = 24.0                                                    # mm above the middle of a lying bottle: the water, air above it
TIES = (-70.0, 24.0)                                            # where the two strings go over (mm along the cart)


def bottle(c, turn, water, cap, pet):
    """1.5 litre, lying with the neck to +x, not quite full; c: the middle of the body (mm)"""
    x = np.r_[-160, -159, -156, -151, -143, np.linspace(-136, -60, 77), np.linspace(-58, 40, 98), np.linspace(41, 80, 40), 90, 100, 110, 118, 126, 132, 136, 139]
    r = np.r_[20, 29, 37, 42, 44, 44 - 0.9 * np.maximum(0, np.cos((np.linspace(-136, -60, 77) + 136) / 76 * 8 * 2 * math.pi)) ** 6, np.full(98, 44.0) - 2.2 * np.exp(-((np.linspace(-58, 40, 98) + 9) / 46) ** 8), 44 - 0.8 * np.maximum(0, np.cos((np.linspace(41, 80, 40) - 41) / 39 * 4 * 2 * math.pi)) ** 6, 42.5, 39, 33.5, 27, 20.5, 16, 14, 13.2]
    def shape(xs, a, rr):
        rr = rr * (1 - 0.13 * np.clip((-143 - xs) / 17, 0, 1) * np.maximum(0, -np.cos(5 * a + turn)) ** 0.7)
        for t in TIES: rr = rr - 2.4 * np.exp(-((xs + c[0] - t) / 4.5) ** 2) * np.clip((np.sin(a) + 0.35) / 0.6, 0, 1)                  # the string presses the wall in
        return rr
    turned_part("bottle", x, r, pet, c, wob=shape, seg=96)
    q = turned_part("water", x, r - 0.7, water, c, wob=shape, seg=96); n = len(q.data.vertices); v = np.empty(n * 3, np.float32); q.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v[:, 2] = np.minimum(v[:, 2], (c[2] + LEVEL) * D.MM); q.data.vertices.foreach_set("co", v.ravel()); q.data.update()
    m = G.plain("waterline", (0.75, 0.85, 0.88, 1), 0.12, coat=0.5); o_ = x > -150; xs, rs = x[o_], r[o_] - 0.45
    for a0 in (math.radians(143), math.radians(37)):                                                                  # both walls
        a = np.full(len(xs), a0)
        for _ in range(8): rr = shape(xs, a, rs); a = np.arcsin(np.clip(LEVEL / np.maximum(rr, 1.0), -1, 1)); a = a if a0 < math.pi / 2 else math.pi - a
        rr = shape(xs, a, rs); ok = rr > LEVEL + 0.5; line = np.stack([xs, rr * np.cos(a), rr * np.sin(a)], 1)[ok] + c; v, f = D.tube(D.resample(line, 2.0), 0.55, 8); D.obj("waterline", D.mesh("waterline", v * D.MM, f, m, smooth=80), "BASE")
    turned_part("thread", [139, 141, 141.5, 143.5, 144, 146, 146.5], [13.2, 13.2, 16.5, 16.5, 13.4, 14.3, 13.4], pet, c, seg=48)
    turned_part("cap", [145, 146, 160, 161.5, 162], [15.4, 15.9, 15.9, 14.8, 13.0], cap, c, wob=lambda xs, a, rr: rr + 0.35 * (np.cos(40 * a) > 0.2) * ((xs > 148) & (xs < 159)), seg=240)


def cord_(name, pts, r, mat, col="BASE"):
    p = D.resample(D.smooth_path(np.asarray(pts, float), 8), 0.8); v, f = D.tube(p, r, 10); return D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=80), col)


def hull(q):
    q = sorted(map(tuple, q)); cr = lambda o_, a, b: (a[0] - o_[0]) * (b[1] - o_[1]) - (a[1] - o_[1]) * (b[0] - o_[0])
    def half(s):
        h = []
        for p in s:
            while len(h) > 1 and cr(h[-2], h[-1], p) >= 0: h.pop()
            h.append(p)
        return h
    return np.array(half(q)[:-1] + half(q[::-1])[:-1])


def tie(x, z0, centres, mat, knot_side):
    """a string over the three bottles and through two windows of the deck"""
    a = np.linspace(0, 2 * math.pi, 180); q = [(cy + 42.9 * math.cos(t), cz + 42.9 * math.sin(t)) for cy, cz in centres for t in a] + [(-68, z0 + 2), (68, z0 + 2)]
    h = hull(q); i = int(np.argmin(h[:, 0] + h[:, 1])); h = np.roll(h, -i, 0); j = int(np.argmax(h[:, 0] - h[:, 1])); up = h[j:][::-1] if h[j:, 1].max() > h[:j, 1].max() else h[:j + 1]
    if up[0, 0] > up[-1, 0]: up = up[::-1]
    line = [(x, -62, z0 - 14), (x, -67, z0 - 2)] + [(x, a_, b_) for a_, b_ in up] + [(x, 67, z0 - 2), (x, 62, z0 - 14)]
    p = D.resample(np.array(line, float), 3.0); v, f = D.tube(p, 1.1, 10); D.obj("tie", D.mesh("tie", v * D.MM, f, mat, smooth=80), "BASE")
    s = knot_side; k = np.array([x, s * 80.0, 84.0]); t = np.linspace(0, 4 * math.pi, 60); cord_("knot", k + np.stack([2.6 * np.sin(t), s * (1.6 + 1.4 * np.cos(1.5 * t)), 2.6 * np.cos(t)], 1), 1.15, mat)
    cord_("tail", [k + [1, s * 2, -1], k + [6, s * 6, -10], k + [8, s * 7, -24], k + [6, s * 5, -34]], 1.0, mat); cord_("tail", [k + [-1, s * 2, -1], k + [-8, s * 5, -8], k + [-13, s * 6, -17]], 1.0, mat)


def bottles():
    water = clear_mat_("water", 1.22, (0.93, 0.98, 0.985, 1), 0.008, (0.86, 0.91, 0.93, 1)); water.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22; pet = pet_mat(); cap = G.plain("cap", "#2a66b8", 0.35, coat=0.1)
    zc = 60.0 + 44.2; centres = [(-44.3, zc), (44.3, zc), (0.0, zc + math.sqrt(88.6 ** 2 - 44.3 ** 2))]
    for i, ((cy, cz), dx) in enumerate(zip(centres, (2.0, -5.0, -1.0))): bottle(np.array([dx - 6.0, cy, cz]), i * 1.9, water, cap, pet)
    string = G.rope("twine", "#e3d6b4"); [tie(t, 60.0, centres, string, -1) for t in TIES]
    c = bpy.context.scene.cycles; c.max_bounces, c.transmission_bounces, c.glossy_bounces = 14, 14, 8


def sand_mat():
    n = N("damp_sand"); p = n.mm(); big = n.noise(p, 0.012, 4.0, 0.6); mid = n.noise(p, 0.12, 4.0, 0.65); g = n.noise(p, 0.9, 2.0, 0.6); dk, md, lt = srgb("#6e5436"), srgb("#8d6f4a"), srgb("#b59a72")
    c = n.ramp(n.add(n.mul(big, 0.55), n.mul(mid, 0.45)), [(0.38, dk), (0.52, md), (0.68, lt)]); c = n.mix(n.remap(g, 0.62, 0.72, 0.0, 0.7), c, srgb("#d9c39a")); c = n.mix(n.remap(g, 0.28, 0.40, 0.6, 0.0), c, srgb("#45331f"))
    return n.finish(n.bsdf(base=c, rough=0.82, spec=0.25, normal=n.bump(n.add(g, n.mul(mid, 1.6)), 0.0009, 1.0)))


def ground():
    """damp sand up to the axles, smoothed where the cart was wiggled in: ridges beside the wheels, loose crumbs"""
    def axis(a, b, lo, hi, fine, coarse): return np.r_[np.arange(a, lo, coarse), np.arange(lo, hi, fine), np.arange(hi, b + coarse, coarse)]
    x = np.r_[np.arange(-25.0, -1.6, 0.4), axis(-1.6, 1.6, -0.42, 0.42, 0.0022, 0.02), np.arange(1.9, 25.0, 0.4)]; y = np.r_[np.arange(-6.0, -0.7, 0.4), axis(-0.7, 2.4, -0.42, 0.42, 0.0022, 0.02), np.arange(2.7, 40.0, 0.4)]; X, Y = np.meshgrid(x, y)
    def noise(wx, wy, seed):
        r = np.random.default_rng(seed); out = 0
        for _ in range(9): a = r.uniform(0, 6.283); k = r.uniform(0.6, 1.6); out = out + np.sin((X * math.cos(a) / wx + Y * math.sin(a) / wy) * 6.283 * k + r.uniform(0, 6.283))
        return out / 9
    z = SAND * D.MM + 0.0042 * noise(0.16, 0.16, 1) + 0.0022 * noise(0.045, 0.045, 2) + 0.0009 * noise(0.014, 0.014, 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * XA * D.MM, sy * (FACE - 7) * D.MM; d = np.hypot((X - cx) / 0.075, (Y - cy) / 0.035); z += 0.008 * np.exp(-((d - 1.0) / 0.35) ** 2) * (1 + 0.6 * noise(0.02, 0.02, 4))
    under = np.clip(1 - np.maximum(np.abs(X) - 0.11, np.abs(Y) - 0.075) / 0.03, 0, 1); z = z * (1 - under) + np.minimum(z, (SAND - 1.0) * D.MM) * under      # the belly stays just free
    V = np.c_[X.ravel(), Y.ravel(), z.ravel()]; ny, nx = X.shape; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m = sand_mat(); D.obj("sand", D.mesh("sand", V, F, m, smooth=60), "ENV")
    r = np.random.default_rng(5); t = (1 + 5 ** 0.5) / 2; ico = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float) / 1.9
    fi = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    n = 9000; px = r.uniform(-0.45, 0.45, n); py = r.uniform(-0.40, 0.45, n); keep = (np.abs(px) > 0.13) | (np.abs(py) > 0.115); px, py = px[keep], py[keep]
    pz = z[np.clip(np.searchsorted(y, py), 0, len(y) - 1), np.clip(np.searchsorted(x, px), 0, len(x) - 1)]; s = 0.0006 + 0.0032 * r.random(len(px)) ** 4
    V = (ico[None] * (s[:, None, None] * r.uniform(0.6, 1.3, (len(px), 12, 1))) + np.c_[px, py, pz][:, None]).reshape(-1, 3); F = (fi[None] + 12 * np.arange(len(px))[:, None, None]).reshape(-1, 3)
    D.obj("crumbs", D.mesh("crumbs", V, F, m, smooth=30), "ENV")


def scene(o):
    (ground() if o("ground", 1) else None); cart(); sticks(); bottles()
    a = np.linspace(106.0, 1500.0, 300); v, f = D.tube(np.c_[a, np.zeros(300), 50.0 + 4.0 * np.clip((a - 106.0) / 250.0, 0, 1)], 0.7, 10); orange = G.rope("cart_cord", "#e8650c"); D.obj("cord", D.mesh("cord", v * D.MM, f, orange, smooth=80), "LINE")
    t = np.linspace(0, 5 * math.pi, 100); loop_(np.c_[106 + 2.6 * np.sin(t), (t / (5 * math.pi) - 0.5) * 12, 50 + 6.0 * np.cos(t)], 0.75, orange, "knot")
    E.horizon(h=8.5); E.sun_sky(o("az", 235.0), o("el", 24.0), o("sun", 4.0), o("sky", 1.0))


def register(g):
    o = g["o"]

    def sand_cart():
        """the test cart from near by, the sticks at ten o'clock"""
        scene(o); E.camera(o("cam", (0.300, -0.730, 0.330)), o("tgt", (-0.045, -0.010, 0.125)), o("lens", 50.0), o("f", 8.0), focus=o("focus", (0.02, -0.11, 0.09)))

    def sand_cart_tall():
        """the same upright, from in front and to the side"""
        scene(o); E.camera(o("cam", (0.690, -0.740, 0.560)), o("tgt", (-0.005, -0.005, 0.135)), o("lens", 54.0), o("f", 8.0), focus=o("focus", (0.05, -0.10, 0.09)))

    for f in (sand_cart, sand_cart_tall): g["SHOTS"][f.__name__] = f; g["EV"][f.__name__] = 0.3
