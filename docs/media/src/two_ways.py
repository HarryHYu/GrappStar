"""The still "two_ways" (docs/media/two_ways.jpg): the same small rover stuck to its axles, twice in one picture.
Left a light scoop laid by hand in the sand in front of it, right a plain round stick standing in the sand; a cord from each to its winch.
    python two_ways.py OUT.png W H SAMPLES [key=value ...]        needs what farm.sh sets up
DRAWN, NOT CALCULATED: the whole scene. The rover is the stand-in of the films (outside2.py), its winch is only drawn, the distances are
chosen for the picture. True to the report: the stick is 2 cm thick with 20 cm out of 40 above the sand and the cord at the sand
(docs/report/STAKE.md), the scoop is the printed one (middle_scoop_sharp.stl with its coins), laid with the nose just in (bite_salt.png).
Nothing here says which of the two holds. Metres."""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, trimesh
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E, scoopcut as K, outside2 as O2
from gs_mats import N, srgb
from gs_models import mesh, obj

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OPT = dict(a.split("=", 1) for a in sys.argv[5:])
def o(k, d): v = OPT.get(k); return d if v is None else tuple(float(x) for x in v.split(",")) if isinstance(d, tuple) else type(d)(v)
ss = K.ss
CORD = "#e25d08"
data = K.Data()

# ------------------------------------------------------------------------------------------------ where things are
HEAD = math.radians(o("head", -52.0))                              # both rovers look this way, toward the anchor
H = np.array([math.cos(HEAD), math.sin(HEAD), 0.0]); LEFT = np.array([-H[1], H[0], 0.0]); UP = np.array([0.0, 0, 1])
SUNK = 0.060                                                       # the rover's wheels are this deep: up to the axles
FRONT = 0.196                                                      # the rover's front face, ahead of its x = 0 (outside2.Rover)
DRUM = np.array([FRONT + 0.030, 0.0, 0.110 - 0.007 - SUNK])        # the winch drum, ahead of the front face (rover frame: ahead, left, up)
DRUM_R = 0.017
OUT_ = 0.42                                                        # from the drum to the anchor
HALF = o("half", 0.56)                                             # the two rigs stand so far left and right of the middle
RIGS = []
for sx in (-1, 1):
    mid = np.array([sx * HALF, 0.0, 0.0]); p0 = mid - H * 0.25                                  # rover's x = 0; rover and anchor together stand about the middle
    W = p0 + H * DRUM[0] + UP * (DRUM[2] - DRUM_R)                 # the cord leaves under the drum
    A = p0 + H * (DRUM[0] + OUT_)                                  # the anchor
    RIGS.append((p0, W, A))


def stl_scoop():
    """the printed file turned back to the frame of the design (as in beach.py): (u - hinge, -y, n) in mm and the faces"""
    m = trimesh.load(os.path.join(REPO, "docs/next_version/scoop_edge/middle_scoop_sharp.stl")); v, f = np.asarray(m.vertices, float), np.asarray(m.faces)
    s = 0.8125; a = math.radians(14.0); base = 0.9 * s; keel = 3.7 * s ** 0.5 * 1.05
    x, y, z = v[:, 0], v[:, 1] - 128.0, v[:, 2] + base; u, n = -math.sin(a) * x + math.cos(a) * z, math.cos(a) * x + math.sin(a) * z
    tx = (n.min() + keel) / math.cos(a); u, n = u + math.sin(a) * tx, n - math.cos(a) * tx
    return np.c_[u - 20 * s, -y, n], f


# how the scoop lies: resting with its eye on the sand and the nose just in
EYE_L = np.array([data.d["eye"][0], 0.0, data.d["eye"][1]]); NOSE_L = np.array([168 * 0.8125 - 20 * 0.8125, 0.0, -0.5])
_d = EYE_L - NOSE_L
_a = np.linspace(-1.2, 0.2, 2801); ANG = float(_a[np.argmin(np.abs(np.sin(_a) * _d[0] + np.cos(_a) * _d[2] - 11.0))])      # eye 11 mm higher than the nose tip
_c, _s = math.cos(ANG), math.sin(ANG)


def pitched(q):
    """scoop frame (mm) -> (ahead, up) in metres after the tilt"""
    q = np.atleast_2d(q) / 1000.0; return _c * q[:, 0] - _s * q[:, 2], _s * q[:, 0] + _c * q[:, 2]


_ef, _ez = pitched(EYE_L); EYE_F, EYE_Z = float(_ef[0]), float(_ez[0])
EYE_UP = 0.004                                                     # the eye's height over the sand
_P = RIGS[0][2]                                                    # the scoop's eye stands at the left rig's anchor place
SCOOP0 = _P + H * EYE_F + UP * (EYE_UP - EYE_Z)


def scoop_world(q):
    f, z = pitched(q); v = np.atleast_2d(q)[:, 1] / 1000.0
    return SCOOP0 - np.outer(f, H) + np.outer(v, LEFT) + np.outer(z, UP)      # its arm and eye point back to the rover, the pull goes that way


NOSE_W = scoop_world(NOSE_L)[0]
STICK = RIGS[1][2]                                                 # where the stick stands
CAM = np.array(o("cam", (0.0, -2.70, 1.25))); TGT = np.array(o("tgt", (0.02, -0.11, 0.03)))


# ------------------------------------------------------------------------------------------------ the sand
noise = E.Field(17, rough=1.0)


def rover_frame(x, y, p0):
    dx, dy = x - p0[0], y - p0[1]; return dx * H[0] + dy * H[1], dx * LEFT[0] + dy * LEFT[1]


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = noise._s(noise.a, x, y, noise.dx); b = noise._s(noise.b, x, y, noise.dx); c = noise._s(noise.c, x, y, noise.dx)
    ph = (x * 0.62 + y * 0.78) / 0.085 * 6.283 + 2.2 * noise._s(noise.a2, x * 9, y * 9, 0.02); u = (ph / 6.283) % 1.0; rip = np.where(u < 0.7, u / 0.7, (1 - u) / 0.3); rip = 0.0062 * (rip - 0.5) * (0.65 + 0.35 * np.clip(a, -1.5, 1.5)) * (1 - 0.75 * ss(0.30, 1.10, y))      # flatter far away, or the ripples draw streaks there
    dug = np.zeros_like(x); h = np.zeros_like(x)
    for p0, W, A in RIGS:
        f, l = rover_frame(x, y, p0)
        for sd in (-1, 1):
            q = np.abs(l - sd * 0.208)
            rut = np.clip((0.036 - q) / 0.014, 0, 1) * (1 - ss(-0.30, -0.26, f)) * ss(-1.15, -0.45, f)      # the track it came in, deeper the nearer
            h = h - 0.018 * rut * (1 + 0.15 * np.sin(f * 278)) + 0.007 * np.exp(-((q - 0.047) / 0.011) ** 2) * (1 - ss(-0.30, -0.26, f)) * ss(-1.15, -0.45, f)
            for ax in (-0.268, -0.088, 0.092):                     # each wheel has spun itself in: a hollow and sand thrown out behind it
                d = np.hypot((f - ax) / 0.085, (l - sd * 0.208) / 0.048); heap = np.exp(-(((f - ax + 0.092) / 0.035) ** 2 + ((l - sd * 0.213) / 0.040) ** 2))
                h = h + 0.010 * np.exp(-((d - 1.05) / 0.28) ** 2) * (1 + 0.3 * b) - 0.010 * np.exp(-d ** 4) + 0.020 * heap * (1 + 0.2 * b)
                dug = np.maximum(dug, np.maximum(np.exp(-d ** 4), heap))
    flat = sum(np.exp(-(np.hypot(x - A[0], y - A[1]) / 0.17) ** 4) for p0, W, A in RIGS)      # the sand where the anchor was put down is smoothed by the hand
    flat = np.clip(flat, 0, 1)
    fine = 1 - ss(1.2, 1.9, np.abs(y))                                   # far away the mesh is too coarse for small shapes
    h = h + fine * (0.0014 * a + 0.0004 * b + 0.00018 * c) + rip * fine * (1 - np.clip(dug + 0.85 * flat, 0, 1)) + dug * (0.0016 * b + 0.0006 * c)
    # round the stick: sand pressed up a little
    d = np.hypot(x - STICK[0], y - STICK[1]); h = h + 0.0045 * np.exp(-((d - 0.022) / 0.012) ** 2)
    # the scoop's nose is just in: a little sand lies round it; the eye and the cord stay clear of the sand
    d = np.hypot(x - NOSE_W[0], y - NOSE_W[1]); h = h + 0.0070 * np.exp(-(d / 0.024) ** 2) * (1 + 0.2 * b)
    for p0, W, A in RIGS:
        f = (x - A[0]) * H[0] + (y - A[1]) * H[1]; l = (x - A[0]) * LEFT[0] + (y - A[1]) * LEFT[1]
        near = ss(-OUT_, -OUT_ + 0.05, f) * (1 - ss(0.0, 0.03, f)) * np.exp(-(l / 0.02) ** 2)
        zl = EYE_UP + np.clip(-f / OUT_, 0, 1) * (W[2] - EYE_UP)
        h = h - near * np.maximum(h - (zl - 0.0035), 0)
    far = ss(1.5, 4.0, np.hypot(x, y))
    return h + far * 0.02 * noise._s(noise.a2, x, y, 0.02)


def ground():
    X = E.graded(0.0, 0.0024, 1.45, 30.0, 1.06); Y = E.graded(0.0, 0.0024, 2.0, 30.0, 1.06); gx, gy = np.meshgrid(X, Y); Z = height(gx, gy); n, m = len(X), len(Y); v = np.c_[gx.ravel(), gy.ravel(), Z.ravel()]
    i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; F = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4)
    mm = N("two_sand"); p = mm.vm("SCALE", mm.geo().outputs["Position"], scale=1000.0); big = mm.noise(p, 0.006, 4.0, 0.6); mid = mm.noise(p, 0.09, 4.0, 0.65); g = mm.voro(p, 1.15, "F1", "Color"); gd = mm.voro(p, 1.15, "F1"); fine = mm.noise(p, 1.9, 3.0, 0.7)
    c = mm.ramp(mm.add(mm.mul(big, 0.5), mm.mul(mid, 0.5)), [(0.35, srgb("#c4a577")), (0.5, srgb("#d3b688")), (0.65, srgb("#ddc69c"))])
    t = mm.sep(g)[0]; c = mm.mix(mm.mul(mm.math("GREATER_THAN", t, 0.80), 0.55), c, srgb("#f1e6cc")); c = mm.mix(mm.mul(mm.math("LESS_THAN", t, 0.13), 0.55), c, srgb("#8a6c4a"))
    mat = mm.finish(mm.bsdf(base=c, rough=mm.add(0.86, mm.mul(fine, 0.1)), spec=0.22, normal=mm.bump(mm.add(mm.mul(gd, -0.8), fine), 0.00075, 0.85)))
    me = mesh("ground", v, F, mat, smooth=0); me.shade_smooth(); obj("ground", me, "ENV")
    print("sand mesh", n * m, "points", flush=True)


def grains():
    r = np.random.default_rng(4); mat = K.sand_mat("two_grain", "grain")
    def place(name, n, lo, hi, p, pal, sink, sub):
        x, y = r.uniform(-2.0, 2.0, n), r.uniform(-1.0, 2.2, n); u = r.random(n); q = 1 - p; sz = (lo ** q + u * (hi ** q - lo ** q)) ** (1 / q); keep = np.ones(n, bool)
        for p0, W, A in RIGS:                                      # nothing big under the cord, on the eye or inside the stick
            f = (x - A[0]) * H[0] + (y - A[1]) * H[1]; l = (x - A[0]) * LEFT[0] + (y - A[1]) * LEFT[1]
            keep &= ~((np.abs(l) < 0.006) & (f > -OUT_) & (f < 0.015)); keep &= ~((np.hypot(f, l) < 0.016) & (sz > 0.0012))
        keep &= np.hypot(x - STICK[0], y - STICK[1]) > 0.0105
        x, y, sz = x[keep], y[keep], sz[keep]; k = len(x); st = K.Stones(name, k, mat, r, sub=sub); col = np.array([K.rgb(h) for h in pal])[r.integers(0, len(pal), k)] * r.uniform(0.85, 1.12, k)[:, None]
        st.tone(np.clip(col, 0, 0.95)); st.set(np.c_[x, y, height(x, y) + sz * r.uniform(*sink, k)], sz)
    place("grains", 700000, 0.0006, 0.0022, 3.3, ("#d3b688", "#ddc69c", "#c4a577", "#e9dab8", "#b08f62", "#8a6c4a"), (-0.3, 0.35), 1)
    place("lumps", 2600, 0.0025, 0.0065, 3.0, ("#cdb084", "#d8bf92", "#bd9c6c"), (-0.45, 0.05), 2)
    place("shells", 1500, 0.0025, 0.0085, 2.6, ("#efe6d6", "#e3cdb8", "#d9d2c6", "#c99a80"), (-0.25, 0.05), 1)
    place("pebbles", 270, 0.003, 0.010, 2.8, ("#8b7e6e", "#6f665d", "#a08a6c", "#5a5048"), (-0.35, 0.1), 3)


# ------------------------------------------------------------------------------------------------ rover, winch, cord
def heading_matrix(p0):
    from mathutils import Matrix
    M = Matrix.Rotation(HEAD, 4, "Z"); M.translation = D.Vector(p0) if hasattr(D, "Vector") else p0.tolist(); return M


def rover(p0, k):
    from mathutils import Matrix, Vector
    rv = O2.Rover("BASE")
    car = bpy.data.objects.new(f"carrier{k}", None); D.coll("BASE").objects.link(car)
    M = Matrix.Rotation(HEAD, 4, "Z"); M.translation = Vector(p0.tolist()); car.matrix_basis = M
    rv.set(np.array([0.0, -O2.MIDY, -SUNK * 1000 + 0.0]), 0.0); rv.root.parent = car
    # the winch, only drawn: two cheeks, a drum with cord on it and a small motor beside it
    dark = G.pla("winch_frame", "#3a3f45", 0.45); grey = G.pla("winch_grey", "#8b9096", 0.4); wound = G.wound("pack", CORD, axis=1)
    x, z = DRUM[0] * 1000, DRUM[2] * 1000; fr = FRONT * 1000; r = DRUM_R * 1000; b = D.Build()
    for y in (-30.0, 30.0): b.box((fr - 4, y - 4, z - 21), (x + 14, y + 4, z + 17), dark, 2.0, 2)
    b.box((fr - 6, -36, z + 5), (fr + 3, 36, z + 17), dark, 1.5, 2); b.cyl((x, -38, z), (x, 40, z), 6.0, grey, seg=32); b.cyl((x, 36, z), (x, 66, z), 16.0, grey, seg=48)
    ob = b.make("winch", "BASE"); ob.parent = car
    b = D.Build(); b.cyl((x, -26, z), (x, 26, z), r, wound, seg=64); ob = b.make("drum", "BASE"); ob.parent = car


def cords():
    m = G.rope("cord", CORD); thick = 3.4
    for k, (p0, W, A) in enumerate(RIGS):
        if k == 0:
            eye = scoop_world(EYE_L)[0]; end = eye + H * 0.001; t = np.linspace(0, 1, 300)[:, None]; P = W + (end - W) * t
            D.line_obj("cord0", P * 1000, "SCOOP", thick, m=m)
            w = 0.0052; pts = ((-0.004, 0), (-0.001, -w), (0.004, -w), (0.008, 0), (0.004, w), (-0.001, w), (-0.004, 0))
            D.line_obj("loop_eye", D.smooth_path(np.array([eye + H * a + LEFT * b for a, b in pts]) * 1000, 6), "SCOOP", thick * 0.9, m=m)
        else:
            z = float(height(STICK[0], STICK[1] - 0.012)) + 0.008; end = np.array([STICK[0], STICK[1], z]) - H * 0.0114
            t = np.linspace(0, 1, 300)[:, None]; P = W + (end - W) * t; D.line_obj("cord1", P * 1000, "SCOOP", thick, m=m)
            a = np.linspace(0, 4 * math.pi, 200); P = np.c_[STICK[0] + 0.0114 * np.cos(a + HEAD + math.pi), STICK[1] + 0.0114 * np.sin(a + HEAD + math.pi), z + 0.0024 * a / (2 * math.pi)]
            D.line_obj("loop_stick", P * 1000, "SCOOP", thick, m=m)


# ------------------------------------------------------------------------------------------------ the two anchors
def scoop():
    V, f = stl_scoop(); me = mesh("scoop", scoop_world(V), f, G.tpu("scoop", "#ff6a13"), smooth=30); parts = [obj("scoop", me, "SCOOP")]
    cv, cf = data.d["coins_v"].astype(float), data.d["coins_f"]; coin = G.metal("coin", (0.78, 0.60, 0.34, 1), 0.34, 0.2, (0, 0, 0), dirt=False, scale=0.1)
    for side in (1, -1): parts.append(obj("coins", mesh("coins", scoop_world(cv * [1, side, 1]), cf if side < 0 else cf[:, ::-1], coin, smooth=30), "SCOOP"))
    for q in parts: q["print_up"] = (0.0, 0.0, 1.0); q["dirt"] = 0.0; q["dirt_z"] = -1.0
    print("scoop: tilt %.1f deg, nose %.0f mm under the sand, eye %.0f mm over it" % (math.degrees(ANG), -NOSE_W[2] * 1000, scoop_world(EYE_L)[0][2] * 1000), flush=True)


def stick():
    n = N("stick_wood"); p = n.vm("MULTIPLY", n.mm(), (1.0, 1.0, 0.06)); g = n.remap(n.noise(p, 0.22, 4.0, 0.6), 0.40, 0.62, 0.0, 1.0, smooth=True)
    wood = n.finish(n.bsdf(base=n.mix(g, srgb("#c49a62"), srgb("#8b6337")), rough=0.68, spec=0.25, normal=n.bump(g, 0.0002, 1.0)))
    x, y = STICK[0] * 1000, STICK[1] * 1000; b = D.Build(); b.cyl((x, y, -60.0), (x, y, 200.0), 10.0, wood, seg=72); b.make("stick", "BASE")


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time()
    G.OPT["layers"] = 1.0; G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(o("threads", os.cpu_count())), exposure=o("ev", 0.25), noise=0.012)
    ground(); grains()
    for k, (p0, W, A) in enumerate(RIGS): rover(p0, k)
    scoop(); stick(); cords()
    E.sun_sky(o("az", 196.0), o("el", 13.0), o("sun", 5.0), o("skyk", 1.0))
    E.camera(tuple(CAM), tuple(TGT), o("lens", 51.0), o("f", 5.6), focus=o("focus", (0.0, -0.14, 0.02)))
    bpy.context.scene.cycles.use_light_tree = False; print("built in %.0f s" % (time.time() - t), flush=True); R.render(out)


if __name__ == "__main__": main()
