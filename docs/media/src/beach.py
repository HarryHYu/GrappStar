"""The still "scoop_beach" for the website and the class lesson: the middle scoop with the sharp edge, dug into dry beach sand, its line running to the test cart.
    python beach.py OUT.png W H SAMPLES [key=value ...]        (cam=x,y,z tgt=x,y,z lens= f= az= el= sun= ev= shift= threads=)

From the repository: the scoop is docs/next_version/scoop_edge/middle_scoop_sharp.stl (its coins: data/scoop_cut.npz), the cart is docs/next_version/test_cart/stl
(95 mm wheels, a third of each in the sand, eye 50 mm above hard ground). Blade angle 27 degrees, nose 78 mm deep and the line's 5.2 degrees are the last moment of
data/scoop_cut.npz (export_scoop.py), as is the shape of the furrow and of the heap along the middle.
DRAWN, NOT CALCULATED: all the sand round the scoop. In that flat calculation the sand covers the blade and the arm (the eye is 20 mm below the sand). Here a hollow is
drawn by the scoop, so that the blade's edge is seen going down into the sand, with low banks of sand beside it. Only the furrow behind follows the calculation along the
middle. The V the line cuts, the ripples, the sea and the grass are drawn too. Do not read a depth of sand off this picture.
Metres. The pull goes toward -x. x = 0 where the arm leaves the blade."""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, trimesh
from mathutils import Matrix
from scipy.ndimage import gaussian_filter, gaussian_filter1d
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E, scoopcut as K
from gs_mats import N, srgb
from gs_models import mesh, obj

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OPT = dict(a.split("=", 1) for a in sys.argv[5:])
def o(k, d): v = OPT.get(k); return d if v is None else tuple(float(x) for x in v.split(",")) if isinstance(d, tuple) else type(d)(v)
ss = K.ss
CORD = "#e25d08"
HEAP = 0.45                                                        # share of the heap of the flat calculation that is drawn
SINK = 0.095 / 3                                                   # the wheels stand a third deep

# ------------------------------------------------------------------------------------------------ where things are
data = K.Data()
HX, HZ, ANG, _, LINE = data.pose(data.last)                        # hinge: way x, height; blade angle (below 0: nose down); angle of the line
_c, _s = math.cos(ANG), math.sin(ANG)
TURN = np.array([[_c, 0, _s], [0, 1, 0], [-_s, 0, _c]])


def world(p):
    """scoop frame (mm: u - hinge toward the nose, v, n) -> scene (m)"""
    q = np.atleast_2d(p) / 1000.0; return (q * [-1, 1, 1]) @ TURN.T + [0, 0, HZ]


EYE = world([data.d["eye"][0], 0, data.d["eye"][1]])[0]
Q = np.array([-math.cos(LINE), 0.0, math.sin(LINE)])
EYE_H = 0.050 - SINK                                               # height of the cart's eye above the sand
KNOT = EYE + Q * (EYE_H - EYE[2]) / Q[2]
CART_X = KNOT[0] - 0.016 - 0.106                                   # the middle of the cart: its tie hole is 106 mm ahead of it


def profile():
    """height of the sand along the middle, from the grains of the last moment (as scoopcut.Sand does it)"""
    X = data.grains(data.last); r = 0.0011 + data.grain; x0, z0 = data.home[:, 0].min(), -0.23; nx, nz = int((data.home[:, 0].max() - x0) / r) + 2, int(0.42 / r)
    M, _, _ = np.histogram2d(X[:, 0], X[:, 1], bins=(nx, nz), range=((x0, x0 + nx * r), (z0, z0 + nz * r))); xc, zc = x0 + (np.arange(nx) + 0.5) * r, z0 + (np.arange(nz) + 0.5) * r
    sandy = gaussian_filter(M / (r * r / data.grain ** 2), (1.0, 0.7)) > 0.42; h = np.where(sandy.any(1), zc[nz - 1 - sandy[:, ::-1].argmax(1)] + 0.35 * r, -0.2); h = np.minimum(gaussian_filter1d(h, 1.0), h + 0.0015)
    far = (xc < x0 + 0.02) | (xc > xc[-1] - 0.02); h[far] = np.median(h[~far][:20]); h -= np.median(h[~far][:20]); x = HX - xc; k = np.argsort(x); return x[k], gaussian_filter1d(h[k], 3.0)


PX, PH = profile()
noise = E.Field(17, rough=1.0)
CAM = np.array(o("cam", (0.350, -0.666, 0.336))); TGT = np.array(o("tgt", (-0.240, 0.0, 0.166)))
FWD = (TGT - CAM)[:2] / np.linalg.norm((TGT - CAM)[:2]); RIGHT = np.array([FWD[1], -FWD[0]])


def seen(x, y):
    """(metres ahead of the camera, metres to the right) of a place on the ground"""
    dx, dy = x - CAM[0], y - CAM[1]; return dx * FWD[0] + dy * FWD[1], dx * RIGHT[0] + dy * RIGHT[1]


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = noise._s(noise.a, x, y, noise.dx); b = noise._s(noise.b, x, y, noise.dx); c = noise._s(noise.c, x, y, noise.dx)
    ay = np.abs(y + 0.010 * a); side = 1 - ss(0.050, 0.105, ay); p = np.interp(x, PX, PH)
    run = ss(0.02, 0.07, x) * (1 - ss(0.38, 0.46, x))
    cut = np.where(x > 0.05, p * side, 0.0)                                                   # the furrow behind, as calculated along the middle
    # the sand still open where the scoop has just gone through (drawn: the flat calculation lets it cover the blade)
    pit = (1 - ss(0.045, 0.105, np.hypot(np.maximum(x - 0.05, 0) * 0.8 + np.maximum(-0.085 - x, 0) * 1.6, y * 0.92 + 0.004 * b))); cut = cut * (1 - pit) + np.minimum(cut, -0.027 - 0.05 * x * (x < 0)) * pit
    # the low heap in front of the blade, pushed to both sides of the arm
    d = np.hypot((x + 0.128 + 0.25 * y * y / 0.09) / 0.040, y / 0.085); cut = cut + np.where(y < 0, 0.012, 0.030) * np.exp(-d ** 2.4) * ss(0.008, 0.032, ay)
    # soft banks of the sand that ran off to both sides
    bank = ss(-0.07, 0.0, x) * (1 - ss(0.36, 0.46, x)); cut = cut + 0.0150 * np.exp(-((ay - 0.108 - 0.004 * b) / 0.025) ** 2) * bank
    dug = np.clip(np.maximum(side * run, pit) + np.exp(-d ** 2.4) + np.exp(-((ay - 0.112) / 0.035) ** 2) * bank, 0, 1)
    # wind ripples where nothing has moved the sand
    ph = (x * 0.55 + y * 0.83) / 0.085 * 6.283 + 2.2 * noise._s(noise.a2, x * 9, y * 9, 0.02); u = (ph / 6.283) % 1.0; rip = np.where(u < 0.7, u / 0.7, (1 - u) / 0.3); rip = 0.0058 * (rip - 0.5) * (0.65 + 0.35 * np.clip(a, -1.5, 1.5))
    h = 0.0014 * a + 0.0004 * b + rip * (1 - dug) + cut + dug * (0.0014 * b + 0.0005 * c) + 0.00018 * c
    # tracks of the cart behind it
    for s in (-1, 1):
        t = np.exp(-((y - s * 0.117) / 0.010) ** 4) * (1 - ss(CART_X - 0.12, CART_X - 0.09, x)); h = h - 0.006 * t * (1 + 0.25 * np.sin(x * 330) * t)
    # sand pushed up round the wheels
    for sx in (-1, 1):
        for s in (-1, 1): d = np.hypot((x - CART_X - sx * 0.098) / 0.050, (y - s * 0.112) / 0.020); h = h + 0.0050 * np.exp(-((d - 0.95) / 0.30) ** 2)
    # the hollow round the eye and the slit of the taut line
    zl = EYE[2] + (EYE[0] - x) * math.tan(LINE)                    # height of the line over this place
    d = np.hypot((x - EYE[0] - 0.004) / 0.040, y / 0.030); hole = 1 - ss(0.45, 1.25, d); h = np.where(hole > 0, h * (1 - hole) + np.minimum(h, EYE[2] - 0.0095) * hole, h)
    arm = (1 - ss(0.010, 0.026, np.abs(y))) * ss(EYE[0] - 0.02, EYE[0], x) * (1 - ss(-0.08, -0.05, x)); h = h * (1 - arm) + np.minimum(h, -0.026) * arm
    # the near side of the hollow has slid down, so that the arm and the nose lie open to the eye of the camera
    near = (1 - ss(0.55, 1.15, np.hypot((x + 0.110) / 0.105, (y + 0.040) / 0.062))); h = h * (1 - near) + np.minimum(h, -0.0255 + 0.0016 * b) * near
    # the hollow by the blade: here its cutting edge is seen going down into the sand. The wall on the camera's side is flat enough to see over
    d = np.hypot(np.maximum(np.abs(x + 0.040) - 0.042, 0) * np.where(x > -0.040, 0.24, 0.70), np.where(y < 0, np.maximum(-y - 0.088, 0) * 0.20, np.maximum(y - 0.062, 0) * 0.85))
    h = np.minimum(h, o("dip", -0.056) + d + 0.0022 * b + 0.0008 * c)
    # a V along the line, flat enough on the near side that the line is seen all the way down to the eye
    on = ss(KNOT[0] - 0.01, KNOT[0] + 0.02, x) * (x < EYE[0] + 0.012); lid = zl - 0.0040 + np.maximum(np.abs(y) - 0.004, 0) * np.where(y < 0, 0.17, 0.55) * (1 + 0.12 * b); h = h - on * np.maximum(h - lid, 0)
    # far away: low dunes, then the beach falls to the sea
    f, s = seen(x, y); dune = ss(1.4, 2.6, f) * (1 - ss(3.8, 5.0, f)) * ss(0.9, 1.6, np.abs(s - 0.1)); h = h + dune * (0.08 + 0.05 * noise._s(noise.a2, x * 2, y * 2, 0.02))
    return h - 0.6 * ss(4.6, 6.5, f)


# ------------------------------------------------------------------------------------------------ sand
def sand_mat():
    n = N("beach_sand"); p = n.vm("SCALE", n.geo().outputs["Position"], scale=1000.0)
    big = n.noise(p, 0.006, 4.0, 0.6); mid = n.noise(p, 0.09, 4.0, 0.65); g = n.voro(p, 1.15, "F1", "Color"); gd = n.voro(p, 1.15, "F1"); fine = n.noise(p, 1.9, 3.0, 0.7)
    c = n.ramp(n.add(n.mul(big, 0.5), n.mul(mid, 0.5)), [(0.35, srgb("#c4a577")), (0.5, srgb("#d3b688")), (0.65, srgb("#ddc69c"))])
    t = n.sep(g)[0]; c = n.mix(n.mul(n.math("GREATER_THAN", t, 0.80), 0.55), c, srgb("#f1e6cc")); c = n.mix(n.mul(n.math("LESS_THAN", t, 0.13), 0.55), c, srgb("#8a6c4a"))
    c = n.mix(n.mul(n.attr("moist"), 0.55), c, srgb("#a98a5f"))
    return n.finish(n.bsdf(base=c, rough=n.add(0.86, n.mul(fine, 0.1)), spec=0.22, normal=n.bump(n.add(n.mul(gd, -0.8), fine), 0.00075, 0.85)))


def ground():
    X = E.graded(-0.17, 0.0016, 0.66, 16.0, 1.06); Y = E.graded(0.0, 0.0016, 0.40, 16.0, 1.06); gx, gy = np.meshgrid(X, Y); Z = height(gx, gy); n, m = len(X), len(Y); v = np.c_[gx.ravel(), gy.ravel(), Z.ravel()]
    i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; F = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = mesh("ground", v, F, sand_mat(), smooth=0); me.shade_smooth()
    x, y = v[:, 0], v[:, 1]; moist = np.clip((1 - ss(0.05, 0.12, np.abs(y))) * ss(-0.20, -0.14, x) * (1 - ss(0.38, 0.47, x)), 0, 1) * (0.55 + 0.45 * np.clip(noise._s(noise.b, x, y, noise.dx), -1, 1))
    K.attr(me, "moist", "FLOAT", "value", moist); obj("ground", me, "ENV")
    print("sand mesh", n * m, "points", flush=True)


def grains():
    """real grains, bits of shell and small pebbles on the sand"""
    r = np.random.default_rng(4); mat = K.sand_mat("beach_grain", "grain")
    def place(name, n, lo, hi, p, pal, sink, sub, centre=(-0.17, 0.0), rad=1.0):
        th = r.uniform(0, 6.283, n); d = rad * r.random(n) ** 0.85; x, y = centre[0] + d * np.cos(th), centre[1] + d * np.sin(th); u = r.random(n); q = 1 - p; sz = (lo ** q + u * (hi ** q - lo ** q)) ** (1 / q)
        keep = ~((np.abs(y) < 0.006) & (x < EYE[0] + 0.01) & (x > KNOT[0]))                                      # nothing lies in the slit of the line
        keep &= np.hypot(x - EYE[0], y) > 0.022
        for sx in (-1, 1):
            for s in (-1, 1): keep &= ~((np.abs(x - CART_X - sx * 0.098) < 0.045) & (np.abs(y - s * 0.112) < 0.009) & (sz > 0.002))
        x, y, sz = x[keep], y[keep], sz[keep]; k = len(x); st = K.Stones(name, k, mat, r, sub=sub); col = np.array([K.rgb(h) for h in pal])[r.integers(0, len(pal), k)] * r.uniform(0.85, 1.12, k)[:, None]
        st.tone(np.clip(col, 0, 0.95)); st.set(np.c_[x, y, height(x, y) + sz * r.uniform(*sink, k)], sz)
    place("grains", 230000, 0.0004, 0.0015, 3.3, ("#d3b688", "#ddc69c", "#c4a577", "#e9dab8", "#b08f62", "#8a6c4a"), (-0.3, 0.35), 1)
    place("grains_far", 70000, 0.0008, 0.0028, 3.2, ("#d3b688", "#ddc69c", "#c4a577", "#b08f62"), (-0.4, 0.2), 1, rad=2.8)
    place("lumps", 450, 0.0018, 0.0045, 3.0, ("#cdb084", "#d8bf92", "#bd9c6c"), (-0.45, 0.05), 2, centre=(0.0, 0.0), rad=0.42)
    place("shells", 320, 0.0020, 0.0070, 2.6, ("#efe6d6", "#e3cdb8", "#d9d2c6", "#c99a80"), (-0.25, 0.05), 1, rad=1.3)
    place("pebbles", 70, 0.0025, 0.0080, 2.8, ("#8b7e6e", "#6f665d", "#a08a6c", "#5a5048"), (-0.35, 0.1), 3, rad=1.6)


# ------------------------------------------------------------------------------------------------ the scoop
def stl(path):
    m = trimesh.load(path); return np.asarray(m.vertices, float), np.asarray(m.faces)


def scoop():
    """the printed file turned back to the frame of the design (scoop_cad.py: printed leaning 14 degrees on its rear edge)"""
    v, f = stl(os.path.join(REPO, "docs/next_version/scoop_edge/middle_scoop_sharp.stl")); s = 0.8125; a = math.radians(14.0); base = 0.9 * s; keel = 3.7 * s ** 0.5 * 1.05; hinge = 20 * s
    x, y, z = v[:, 0], v[:, 1] - 128.0, v[:, 2] + base; u, n = -math.sin(a) * x + math.cos(a) * z, math.cos(a) * x + math.sin(a) * z
    tx = (n.min() + keel) / math.cos(a); u, n = u + math.sin(a) * tx, n - math.cos(a) * tx
    nose = u[(n > -0.45) & (n < 0.05)].max(); print(f"scoop: nose tip at {nose:.1f} mm (design {168 * s:.1f}), far end of the arm {u.max():.1f} mm, lowest {n.min():.2f} mm", flush=True); assert abs(nose - 168 * s) < 1.0
    P = world(np.c_[u - hinge, -y, n]); body = G.tpu("scoop", "#ff6a13"); me = mesh("scoop", P, f, body, smooth=30); q = obj("scoop", me, "SCOOP"); parts = [q]
    cv, cf = data.d["coins_v"].astype(float), data.d["coins_f"]; coin = G.metal("coin", (0.78, 0.60, 0.34, 1), 0.34, 0.2, (0, 0, 0), dirt=False, scale=0.1)
    for side in (1, -1):
        w = world(cv * [1, side, 1]); parts.append(obj("coins", mesh("coins", w, cf if side < 0 else cf[:, ::-1], coin, smooth=30), "SCOOP"))
    for q in parts: q["print_up"] = (-math.cos(a), 0.0, math.sin(a)); q["dirt"] = 0.0; q["dirt_z"] = -1.0
    tip = world([168 * s - hinge, 0, -0.5])[0]; print(f"nose {-tip[2] * 1000:.0f} mm deep, blade {math.degrees(-ANG):.0f} degrees, eye {-EYE[2] * 1000:.0f} mm deep, line {math.degrees(LINE):.1f} degrees, {np.linalg.norm(KNOT - EYE) * 1000:.0f} mm to the cart", flush=True)


# ------------------------------------------------------------------------------------------------ cart and line
def cart():
    d = os.path.join(REPO, "docs/next_version/test_cart/stl"); grey = G.pla("cart_deck", "#7d858d", 0.42); dark = G.pla("cart_wheel", "#2b3035", 0.45); off = np.array([CART_X, 0.0, -SINK])
    def put(name, v, f, m): q = obj(name, mesh(name, v / 1000.0 + off, f, m, smooth=30), "SCOOP"); q["print_up"] = (0.0, 0.0, 1.0); q["dirt"] = 0.0; q["dirt_z"] = -1.0
    v, f = stl(d + "/deck.stl"); v = v * [1, -1, -1]; lo, hi = v.min(0), v.max(0); v = v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] - 60.0]; put("deck", v, f, grey)
    w, wf = stl(d + "/wheel.stl"); w = w - [47.5, 47.5, 0]
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = np.c_[w[:, 0], -w[:, 2], w[:, 1]] if sy > 0 else np.c_[w[:, 0], w[:, 2], -w[:, 1]]                   # as cart.py place()
            if sx < 0: p = p * [-1, 1, -1]
            put("wheel", p + [sx * 98.0, sy * (88 + 0.8 + 16), 47.5], wf, dark)
            c = trimesh.creation.cylinder(10.0, 4.5, sections=64); p = c.vertices[:, [0, 2, 1]] * [1, 1, 1]; p = p + [sx * 98.0, sy * (88 + 0.8 + 16 + 0.4 + 2.25), 47.5]; put("axle_head", p, c.faces[:, ::-1], grey)


def line():
    m = G.rope("cord", CORD); L = np.linalg.norm(KNOT - EYE); thick = 1.6; q = Q
    P = EYE + q * np.linspace(0.009, L, 420)[:, None]; D.line_obj("rope", P * 1000, "SCOOP", thick, m=m)
    def loop(name, c, a, b, pts): D.line_obj(name, D.smooth_path(np.array([c + a * x + b * y for x, y in pts]) * 1000, 6), "SCOOP", thick * 0.9, m=m)
    w = 0.0052; loop("loop_eye", EYE, q, np.array([0, 1.0, 0]), ((0, 0), (0, -w), (0.0035, -w - 0.0003), (0.0065, -w * 0.7), (0.009, 0), (0.0065, w * 0.7), (0.0035, w + 0.0003), (0, w), (0, 0)))
    hole = np.array([CART_X + 0.106, 0.0, EYE_H]); w = 0.0058; loop("loop_cart", hole, np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), ((0, 0), (0, -w), (0.006, -w - 0.0005), (0.012, -w * 0.8), (0.016, 0), (0.012, w * 0.8), (0.006, w + 0.0005), (0, w), (0, 0)))
    for at in (EYE + q * 0.009, KNOT):
        k = np.linspace(-0.0028, 0.0028, 16); D.line_obj("knot", np.array([at + q * u + np.array([0, math.cos(u * 2600), math.sin(u * 2600)]) * 0.0011 for u in k]) * 1000, "SCOOP", thick * 0.8, m=m)


# ------------------------------------------------------------------------------------------------ far things
def sea():
    n = N("sea"); p = n.geo().outputs["Position"]; a = n.noise(p, 1.4, 3.0, 0.6); b = n.noise(p, 0.05, 3.0, 0.6); c = n.mix(n.remap(b, 0.35, 0.65), srgb("#739fa6"), srgb("#adc8c8"))
    foam = n.mul(n.remap(n.noise(n.vm("MULTIPLY", p, (0.35, 0.35, 0.35)), 1.0, 5.0, 0.7), 0.62, 0.72), 0.8); c = n.mix(foam, c, srgb("#eef2f0"))
    m = n.finish(n.bsdf(base=c, rough=0.16, spec=1.0, normal=n.bump(a, 0.06, 0.5)))
    def at(f, s, z): q = CAM[:2] + FWD * f + RIGHT * s; return [q[0], q[1], z]
    V = np.array([at(5.0, -60, -0.09), at(5.0, 60, -0.09), at(2500, 1500, -0.09), at(2500, -1500, -0.09)]); obj("sea", mesh("sea", V, np.array([[0, 1, 2, 3]]), m, smooth=0), "ENV")


def dune_grass():
    r = np.random.default_rng(12); gm = E.grass_mat(True); src = []
    for i in range(8):
        v, f, h, b = E.tuft(900 + i, 90, 0.27, 0.035, lean=0.45, w=0.0042); me = mesh("g", v, f, gm, smooth=0); me.shade_smooth(); K.attr(me, "h", "FLOAT", "value", h); K.attr(me, "bl", "FLOAT", "value", b); src.append(obj("g", me, "ENV"))
    pts = []
    for f0, s0, spread, n in ((2.1, -1.0, 0.18, 12), (3.2, -1.15, 0.35, 30), (4.0, -2.0, 0.5, 40), (2.4, 1.15, 0.2, 14), (3.4, 1.3, 0.4, 34), (4.2, 2.1, 0.5, 40), (3.9, -0.55, 0.15, 6)):
        pts += [(f0 + r.normal(0, spread), s0 + r.normal(0, spread)) for _ in range(n)]
    q = np.array(pts); xy = CAM[:2] + FWD * q[:, :1] + RIGHT * q[:, 1:]; k = len(xy)
    E.scatter("dune_grass", src, np.c_[xy, height(xy[:, 0], xy[:, 1]) - 0.004], np.c_[r.normal(0, 0.08, k), r.normal(0, 0.08, k), r.uniform(0, 6.283, k)], r.uniform(0.55, 1.2, k), r.integers(0, 8, k))


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time()
    G.OPT["layers"] = 1.0; G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(o("threads", os.cpu_count())), exposure=o("ev", 0.25), noise=0.012)
    ground(); grains(); scoop(); cart(); line(); sea(); dune_grass()
    az = math.degrees(math.atan2(-RIGHT[1] - 0.55 * FWD[1], -RIGHT[0] - 0.55 * FWD[0])) % 360                    # low sun from the left side
    E.sun_sky(o("az", float(az)), o("el", 12.0), o("sun", 5.2), o("skyk", 1.0))
    E.camera(tuple(CAM), tuple(TGT), o("lens", 34.0), o("f", 2.8), focus=(-0.07, -0.02, 0.0), shift=(0.0, o("shift", -0.073)))
    bpy.context.scene.cycles.use_light_tree = False; print("built in %.0f s, sun at %.0f degrees" % (time.time() - t, az), flush=True); R.render(out)


if __name__ == "__main__": main()
