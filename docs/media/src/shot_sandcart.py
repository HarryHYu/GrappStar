"""sand_cart and sand_cart_tall: the printed test cart (docs/next_version/test_cart) before a turned pull, as page 3 of
docs/next_version/which_ground/SAND_DAY.pdf draws it: four sticks along the thick spokes at ten o'clock, a cross stick over each
pair, the wheels dug in to the axles in damp sand, the cord running forward out of the picture. No words, no numbers.
data/test_cart.npz holds deck, wheels and axles as cart.py places them (mm, x forward, hard ground at z = 0). shots.py takes it in by register()."""
import os, math
import numpy as np, bpy
from mathutils import Matrix
import gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
from shot_mornings import wood_mat, lathe, clear_mat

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
        if n.startswith("wheel"):                                                     # turned on its axle: the thick spoke (the one with the pin hole) lies along the stick
            a = math.radians(30.0 if n[6] == "F" else -150.0); x0 = XA if n[6] == "F" else -XA; x, z = v[:, 0] - x0, v[:, 2] - R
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


def bottles():
    pet = clear_mat("pet", 1.08, (0.86, 0.94, 0.99, 1)); water = G.plain("cart_water", (0.42, 0.66, 0.80, 1), 0.14, 0.5, tex=0.0, bev=0.0); cap = G.pla("cap", "#e4e4e0", 0.4); twine = G.plain("jute", "#b08a55", 0.85, 0.2, tex=6.0, bev=0.0)
    for y, z in ((-42.5, 102.5), (42.5, 102.5), (0.0, 176.0)):
        prof = [(0.01, 0), (30, 0), (40, 5), (42, 14), (42, 60), (39.5, 66), (42, 72), (42, 175), (39.5, 181), (42, 187), (42, 215), (33, 245), (16, 272), (13.5, 278), (13.5, 290), (0.01, 290)]
        o_ = lathe("bottle", prof, pet); c = lathe("cap", [(0.01, 288), (15.5, 288), (15.5, 304), (0.01, 304)], cap)
        w = lathe("water_in", [(0.01, 2), (30, 2), (39, 7), (40.6, 14), (40.6, 60), (38, 66), (40.6, 72), (40.6, 175), (38, 181), (40.6, 187), (40.6, 214), (32, 243), (15, 268), (0.01, 268)], water)
        o_.visible_shadow = False
        for q in (o_, c, w): q.matrix_world = Matrix.Translation((-0.150, y * D.MM, z * D.MM)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    def arc(cy, cz, a0, a1): return [(cy + 43.4 * math.cos(t), cz + 43.4 * math.sin(t)) for t in np.radians(np.linspace(a0, a1, 14))]
    way = [(-87.0, 59.0)] + arc(-42.5, 102.5, 180, 150) + arc(0.0, 176.0, 150, 30) + arc(42.5, 102.5, 30, 0) + [(87.0, 59.0)]     # tied on: tight over the outside of all three
    for x in (-72.0, 62.0): loop_([(x, y, z) for y, z in way], 1.3, twine)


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
    ground(); cart(); sticks(); bottles()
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
