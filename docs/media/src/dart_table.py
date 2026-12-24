"""The plastic dart on a kitchen table, evening: every printed piece (kedge/pack_v37) in the order of the build, and the small things beside it.
   python dart_table.py OUT.png W H SAMPLES [threads=4] [upright=1] [report=1]
All in millimetres, table top at z = 0. A printed piece is its STL as printed (so the layer lines are right) laid down on a face of its convex hull
on which it stays by itself (the middle of its volume is over that face)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, bmesh, trimesh
from scipy.spatial import ConvexHull, Delaunay
from mathutils import Vector, Matrix
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb

PACK = os.path.join(HERE, "../../../kedge/pack_v37/"); MM = D.MM; OPT = {}
PAPER = 0.25                                                    # top of the sheet of paper


# ------------------------------------------------------------------------------------------------ the printed pieces
def rests(v):
    """the ways a solid can lie: (height of its middle, -area, rotation that turns that face down)"""
    h = ConvexHull(v); t = v[h.simplices]; o = v[h.vertices].mean(0)
    vol = np.abs(np.einsum("ij,ij->i", t[:, 0] - o, np.cross(t[:, 1] - o, t[:, 2] - o))) / 6
    com = (vol[:, None] * (t.sum(1) + o) / 4).sum(0) / vol.sum()
    groups = {}
    for eq, s in zip(h.equations, h.simplices): groups.setdefault(tuple(np.round(eq, 2)), [eq, set()])[1].update(s)
    out = []
    for eq, ids in groups.values():
        n, d = eq[:3], eq[3]; p = v[list(ids)]; a = np.cross(n, [1, 0, 0] if abs(n[0]) < 0.9 else [0, 1, 0]); a /= np.linalg.norm(a); b = np.cross(n, a)
        q = np.c_[p @ a, p @ b]
        if len(q) < 3 or np.linalg.matrix_rank(q - q[0], tol=0.05) < 2 or Delaunay(q).find_simplex([com @ a, com @ b]) < 0: continue
        height = -(com @ n + d); area = ConvexHull(q).volume
        X = np.array(Vector(n).rotation_difference(Vector((0, 0, -1))).to_matrix())
        out.append((height, -area, X))
    return sorted(out, key=lambda r: (round(r[0], 1), r[1]))


def rz(deg):
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])


class Piece:
    def __init__(s, name, mat, pose=0, flip=False, turn=None):
        m = trimesh.load(PACK + name + ".stl"); s.name, s.mat = name, mat; s.v, s.f = np.asarray(m.vertices, float), np.asarray(m.faces)
        r = rests(s.v); s.ways = len(r); X = r[min(pose, len(r) - 1)][2]; w = s.v @ X.T
        hull = w[ConvexHull(w[:, :2]).vertices]                  # the long side from front to back
        yaw = turn if turn is not None else min(np.arange(0, 180, 0.5), key=lambda a: np.ptp((hull @ rz(a).T)[:, 0]) + 0.02 * -np.ptp((hull @ rz(a).T)[:, 1]))
        s.X = rz(yaw + (180 if flip else 0)) @ X; w = s.v @ s.X.T; s.lo, s.hi = w.min(0), w.max(0); s.size = s.hi - s.lo

    def put(s, x, y):
        """middle of the footprint at (x, y), lowest point on the paper"""
        t = np.array([x - (s.lo[0] + s.hi[0]) / 2, y - (s.lo[1] + s.hi[1]) / 2, PAPER - s.lo[2]])
        o = D.obj(s.name, D.mesh(s.name, s.v * MM, s.f, [s.mat]), "DART")
        M4 = np.eye(4); M4[:3, :3] = s.X; M4[:3, 3] = t * MM; o.matrix_world = Matrix(M4.tolist())
        o["print_up"] = [0.0, 0.0, 1.0]; o["dirt"] = 0.0; o["dirt_z"] = -1000.0
        return o


def pieces():
    CF, CL = G.ppacf(), glass("petg_table", (0.62, 0.72, 0.80, 1), 0.16, 0.72); DR = G.pla("drill", "#ff6a13", 0.34); SOFT = G.tpu("soft", "#ff6a13"); P = Piece
    # the order in which it is put together, left to right; the far row first
    far = [[P("frame", CF)], [P("drill_leg_L_auger", DR, flip=True)], [P("drill_leg_L", CF)], [P("drill_leg_R_auger", DR, flip=True)], [P("drill_leg_R", CF)],
           [P("leg_carrier", CF)], [P("coupler_L", CF)], [P("coupler_R", CF)], [P("deck", CF)], [P("deck2", CF)]]
    near = [[P("hatch", CL)], [P("cover_belly", CL)], [P("cover_top", CL)], [P("tail_plate", CF)], [P("righting_leg", CF)],
            [P("leg_coupler_L", CF), P("leg_coupler_R", CF)], [P("leg_coupler_L", CF), P("leg_coupler_R", CF)], [P("cap_L", CF)], [P("cap_R", CF)], [P("nose", SOFT)]]
    return far, near


def row(groups, width, y, x0=0.0):
    """groups side by side over the width, pieces of one group one behind the other"""
    w = [max(p.size[0] for p in g) for g in groups]; gap = (width - sum(w)) / max(1, len(groups) - 1); x = x0 - width / 2
    for g, wi in zip(groups, w):
        d = [p.size[1] for p in g]; yy = y + (sum(d) + 9 * (len(g) - 1)) / 2
        for p, di in zip(g, d): p.put(x + wi / 2, yy - di / 2); yy -= di + 9
        x += wi + gap


# ------------------------------------------------------------------------------------------------ materials of the room
def wood():
    n = N("wood"); p = n.obj(); q = n.sep(p); x, y = q[0], q[1]
    plank = n.math("FLOOR", n.mul(y, 1 / 0.14)); shift = n.noise(n.comb(plank, 0.0, 0.0), 7.3, 0.0, 0.0)
    v = n.comb(n.add(n.mul(x, 2.2), n.mul(shift, 9.0)), n.mul(y, 38.0), 0.0); a = n.noise(v, 1.0, 5.0, 0.62, dist=1.2); b = n.noise(n.comb(n.mul(x, 14.0), n.mul(y, 420.0), 0.0), 1.0, 3.0, 0.6)
    c = n.ramp(n.add(n.mul(a, 0.8), n.mul(b, 0.2)), [(0.30, srgb("#4f3320")), (0.50, srgb("#7a5233")), (0.72, srgb("#9a7048"))])
    seam = n.math("LESS_THAN", n.math("FRACT", n.mul(y, 1 / 0.14)), 0.012); c = n.mix(seam, c, srgb("#24160d"))
    return n.finish(n.bsdf(base=c, rough=n.add(0.34, n.mul(b, 0.18)), spec=0.45, normal=n.bump(b, 0.00006, 0.6)))


def paint(name, col, rough=0.7):
    n = N(name); g = n.noise(n.obj(), 260.0, 3.0, 0.6); return n.finish(n.bsdf(base=srgb(col), rough=rough, spec=0.3, normal=n.bump(g, 0.00012, 0.5)))


def paper_mat():
    n = N("paper"); p = n.obj(); g = n.noise(p, 900.0, 3.0, 0.7); b = n.noise(p, 14.0, 3.0, 0.6)
    return n.finish(n.bsdf(base=n.mix(n.mul(b, 0.25), (0.60, 0.59, 0.56, 1), (0.52, 0.51, 0.49, 1)), rough=0.82, spec=0.2, normal=n.bump(g, 0.00006, 0.6)))


def sky_mat():
    """the evening outside: deep blue above, pale towards the ground"""
    n = N("evening"); z = n.sep(n.obj())[2]; c = n.ramp(n.remap(z, 0.02, 0.15), [(0.0, srgb("#93a6c6")), (0.45, srgb("#4a6ca8")), (1.0, srgb("#223d70"))])
    em = n.node("ShaderNodeEmission"); n.put(em.inputs[0], c); em.inputs[1].default_value = 1.15; return n.finish(em.outputs[0])


def glass(name, col=(0.9, 0.95, 0.96, 1), rough=0.02, trans=1.0):
    n = N(name); return n.finish(n.bsdf(base=col, rough=rough, trans=trans, ior=1.5, spec=0.5))


# ------------------------------------------------------------------------------------------------ helpers
def solid(name, build): return build.make(name, "ENV")


def tube_obj(name, pts, r, m, seg=12, cap=True):
    p = D.smooth_path(np.array(pts, float), 8); rr = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.ndim(r) else r
    v, f = D.tube(p, rr, seg); f = [list(q) for q in f]
    if cap: f += [list(range(seg - 1, -1, -1)), list(range(len(v) - seg, len(v)))]
    return D.obj(name, D.mesh(name, v * MM, f, [m], smooth=50.0), "ENV")


def lathe(name, profile, m, seg=72, at=(0, 0, 0)):
    """profile: (radius, z) from the axis outwards and back"""
    a = np.arange(seg) * 2 * math.pi / seg; v = np.array([(r * math.cos(t) + at[0], r * math.sin(t) + at[1], z + at[2]) for r, z in profile for t in a])
    f = [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(len(profile) - 1) for i in range(seg)]
    return D.obj(name, D.mesh(name, v * MM, f, [m], smooth=40.0), "ENV")


# ------------------------------------------------------------------------------------------------ the room
def room(upright):
    W = wood(); b = D.Build(); b.box((-900, -600, -32), (900, 520, 0), W, 4.0, 3); solid("table", b)
    b = D.Build(); b.box((-258, -188, 0.02), (258, 188, PAPER), paper_mat(), 0.0); solid("paper", b)
    wall = paint("wall", "#b9a68c"); white = paint("frame_white", "#d8d2c6", 0.4); Y = 640.0; L, Rr, z0, z1 = -250.0, 330.0, 45.0, 560.0
    b = D.Build()
    for lo, hi in (((-1400, Y, -700), (L, Y + 40, 900)), ((Rr, Y, -700), (1400, Y + 40, 900)), ((L, Y, -700), (Rr, Y + 40, z0)), ((L, Y, z1), (Rr, Y + 40, 900))): b.box(lo, hi, wall, 0.0)
    solid("wall", b); b = D.Build()
    for lo, hi in (((L, Y - 6, z0), (L + 22, Y + 30, z1)), ((Rr - 22, Y - 6, z0), (Rr, Y + 30, z1)), ((L, Y - 28, z0 - 18), (Rr, Y + 30, z0 + 10)), ((L, Y - 6, z1 - 22), (Rr, Y + 30, z1)), ((30, Y + 8, z0), (48, Y + 26, z1))): b.box(lo, hi, white, 2.0)
    solid("window", b); b = D.Build(); b.box((L - 200, Y + 230, -200), (Rr + 200, Y + 240, 800), sky_mat(), 0.0); solid("outside", b)
    dark = G.plain("trees", "#1a2a44", 0.9, 0.1, tex=0.0, emit=0.12); r = np.random.default_rng(4); b = D.Build()
    for x in np.arange(L - 80, Rr + 90, 11.0): b.ball((x + r.uniform(-5, 5), Y + 205 + r.uniform(-8, 8), z0 - 42 + r.uniform(-8, 20) + 14 * math.sin(x / 70.0)), r.uniform(12, 26), dark, (1, 0.3, 1))
    solid("hedge", b)


def mug(x, y):
    m = G.plain("mug", "#2f5d62", 0.18, 0.5, coat=0.4)
    lathe("mug", [(0, 1.5), (33, 0), (38, 4), (40, 92), (38.5, 95), (36.5, 92), (35, 8), (0, 7)], m, at=(x, y, 0))
    tube_obj("mug_handle", [(x + 38, y, 76), (x + 58, y, 70), (x + 62, y, 48), (x + 54, y, 28), (x + 37, y, 22)], 5.0, m)


def screws(x, y):
    zinc = G.M("zinc"); hole = G.plain("socket", "#101112", 0.5)
    for i, (dx, dy, yaw) in enumerate(((0, 0, 20), (19, 7, 75), (6, -17, 140), (27, -12, 5), (14, 23, 110))):
        u = np.array([math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0]); p = np.array([x + dx, y + dy, 2.75]); b = D.Build()
        b.cyl(p, p + u * 3.0, 2.75, zinc, seg=32); b.cyl(p - u * 0.05, p + u * 0.4, 1.3, hole, seg=6)
        q = p + u * 3.0 + np.array([0, 0, -1.25]); tip = p + u * 11.0 + np.array([0, 0, -1.25]); b.cyl(q, tip, 1.35, zinc, seg=20)
        for k in range(10): c = q + u * (0.9 + 0.7 * k); b.cyl(c, c + u * 0.3, 1.5, zinc, seg=20)
        solid(f"screw{i}", b)


def lid_with_inserts(x, y):
    tin = G.metal("lid", "#b9bcc0", 0.32); brass = G.M("brass"); hole = G.plain("bore", "#2a1f0c", 0.6)
    lathe("lid", [(0, 1.0), (36, 1.0), (39, 0.2), (40, 1.0), (40.6, 11), (39.6, 11.6), (38.6, 11), (38, 2.6), (0, 2.2)], tin, at=(x, y, 0))
    r = np.random.default_rng(7); placed = []
    while len(placed) < 9:
        p = r.uniform(-27, 27, 2); yaw = r.uniform(0, 180)
        if np.hypot(*p) > 27 or any(np.hypot(*(p - q)) < 9.5 for q in placed): continue
        placed.append(p); u = np.array([math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0]); c = np.array([x + p[0], y + p[1], 2.3 + 2.4]); b = D.Build()
        for lo, hi, rad in ((-2.9, -1.0, 2.4), (-1.0, -0.4, 1.9), (-0.4, 1.6, 2.3), (1.6, 2.9, 2.0)): b.cyl(c + u * lo, c + u * hi, rad, brass, seg=18)
        b.cyl(c - u * 2.95, c - u * 2.5, 1.4, hole, seg=18); solid(f"insert{len(placed)}", b)


def hex_key(x, y):
    m = G.metal("hexkey", "#3a3c40", 0.3)
    tube_obj("hexkey", [(x, y, 1.45), (x + 20, y + 1, 1.45), (x + 52, y + 2.6, 1.45), (x + 58, y + 3.6, 1.45), (x + 61, y + 7, 1.45), (x + 61.6, y + 13, 1.45), (x + 61.8, y + 25, 1.45)], 1.5, m, seg=6)


def iron(x, y):
    base = G.plain("ironbase", "#232529", 0.45); steel = G.M("steel_x"); grip = G.plain("irongrip", "#1f4e8c", 0.4); black = G.plain("cable", "#141414", 0.5); sponge = G.plain("sponge", "#b39b3a", 0.95, 0.1, tex=3.0); tip = G.metal("tip", "#6f6a66", 0.35)
    b = D.Build(); b.box((x - 48, y - 42, 0), (x + 48, y + 42, 17), base, 6.0, 3); solid("iron_base", b)
    b = D.Build(); b.box((x - 40, y - 34, 17), (x + 2, y - 2, 21), sponge, 1.5); solid("sponge", b)
    a = np.array([x + 22, y - 20, 26.0]); u = np.array([-0.10, 0.62, 0.78]); u /= np.linalg.norm(u)
    b = D.Build(); b.cyl((x + 22, y - 2, 17), (x + 22, y + 2, 52), 4.0, base); solid("iron_post", b)
    t = np.linspace(0, 1, 500); s = 6 + 66 * t; rad = 9.0 + 7.0 * (1 - t); ang = t * 2 * math.pi * 14; e1 = np.cross(u, [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1)
    coil = a + s[:, None] * u + rad[:, None] * (np.cos(ang)[:, None] * e1 + np.sin(ang)[:, None] * e2); v, f = D.tube(coil, 1.1, 8); D.obj("iron_spring", D.mesh("spring", v * MM, f, [steel], smooth=60.0), "ENV")
    b = D.Build(); b.cyl(a + u * 4, a + u * 16, 1.4, tip, 2.6); b.cyl(a + u * 16, a + u * 66, 3.4, steel); b.cyl(a + u * 66, a + u * 82, 7.5, black); b.cyl(a + u * 82, a + u * 168, 9.0, grip, 10.0); b.cyl(a + u * 168, a + u * 182, 7.0, black, 4.0); solid("iron", b)
    e = a + u * 182; tube_obj("iron_cable", [e, e + u * 26, e + u * 34 + np.array([-30, 10, -40]), (x - 45, y + 125, 60), (x - 100, y + 105, 3), (x - 200, y + 80, 3), (x - 420, y + 60, 3)], 3.0, black)


def cutters(x, y, yaw):
    steel = G.metal("cutter_steel", "#585c62", 0.35); red = G.plain("cutter_grip", "#a3271f", 0.42)
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a); P = lambda u, v, z: (x + c * u - s * v, y + s * u + c * v, z)
    for k in (1, -1):
        tube_obj(f"cut_arm{k}", [P(0, 1.5 * k, 5), P(-18, 7 * k, 5), P(-36, 11 * k, 5)], 3.6, steel)
        tube_obj(f"cut_grip{k}", [P(-34, 10.6 * k, 5.6), P(-60, 15 * k, 5.6), P(-88, 14 * k, 5.6), P(-100, 12 * k, 5.6)], 5.6, red)
        b = D.Build(); pts = [(2, 0.4 * k), (30, 0.4 * k), (18, 6.5 * k), (-6, 9 * k), (-8, 2 * k)]; vv = [P(u, v, z) for z in (1.0, 8.5) for u, v in pts]; n = len(pts)
        fc = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
        b._add(vv, fc, steel); solid(f"cut_jaw{k}", b)
    b = D.Build(); b.cyl(P(0, 0, 1), P(0, 0, 10.5), 5.0, steel); b.cyl(P(0, 0, 10.5), P(0, 0, 11.6), 2.6, G.M("zinc")); solid("cut_pin", b)


def tweezers(x, y, yaw):
    m = G.metal("tweezer", "#c4c7cb", 0.28); a = math.radians(yaw); c, s = math.cos(a), math.sin(a); P = lambda u, v, z: (x + c * u - s * v, y + s * u + c * v, z)
    for k in (1, -1):
        tube_obj(f"tw{k}", [P(-62, 0.6 * k, 2.2), P(-44, 3.6 * k, 2.2), P(-5, 6.0 * k, 2.2), P(30, 3.5 * k, 1.6), P(58, 0.7 * k, 0.8)], [1.6, 2.2, 2.2, 1.6, 0.5], m, seg=8)
    b = D.Build(); b.cyl(P(-64, 0, 2.2), P(-56, 0, 2.2), 2.4, m); solid("tw_end", b)


def glasses(x, y, yaw):
    lens = glass("lens", (0.88, 0.94, 0.95, 1)); fr = G.plain("glassframe", "#2c2f34", 0.3); a = math.radians(yaw); c, s = math.cos(a), math.sin(a)
    P = lambda u, v, z: (x + c * u - s * v, y + s * u + c * v, z); W = 72.0
    bow = lambda u: -14.0 * (u / W) ** 2 * 2.0 + 14.0               # the front bends round the face
    U = np.linspace(-W, W, 72); top = 44 - 3 * np.abs(U / W) ** 4; bot = 4.5 + 13 * np.exp(-(U / 11.0) ** 2) + 10 * np.abs(U / W) ** 6
    V, F = [], []
    for t in (0.0, 1.8):
        for u, z0, z1 in zip(U, bot, top):
            for k in range(9): V.append(P(u, bow(u) - t, z0 + (z1 - z0) * k / 8))
    n, m9 = len(U), 9
    for side in (0, 1):
        o = side * n * m9
        for i in range(n - 1):
            for k in range(m9 - 1):
                q = [o + i * m9 + k, o + (i + 1) * m9 + k, o + (i + 1) * m9 + k + 1, o + i * m9 + k + 1]; F.append(q if side == 0 else q[::-1])
    b = D.Build(); b._add(V, F, lens); solid("glass_front", b)
    tube_obj("glass_brow", [P(u, bow(u) - 0.9, z + 0.5) for u, z in zip(U[::5].tolist() + [W], top[::5].tolist() + [top[-1]])], 2.6, fr)
    tube_obj("glass_low", [P(u, bow(u) - 0.9, z) for u, z in zip(U[::3].tolist() + [W], bot[::3].tolist() + [bot[-1]])], 1.0, fr)
    for k in (1, -1):
        tube_obj(f"temple{k}", [P(k * W, bow(W), 36), P(k * (W + 2), bow(W) + 30, 33), P(k * (W - 2), bow(W) + 90, 24), P(k * (W - 8), bow(W) + 120, 9), P(k * (W - 12), bow(W) + 132, 2.6)], [3.0, 2.8, 2.4, 2.4], fr)


def phone(x, y):
    """a phone on a small stand, turned to the pieces (it films them); the screen is off"""
    body = G.plain("phonebody", "#26282c", 0.28, 0.6); scr = G.plain("screen", "#05070a", 0.06, 0.8, tex=0.0); stand = G.plain("stand", "#1b1c1f", 0.4)
    c = np.array([x, y, 150.0]); aim = np.array([0.0, -10.0, 0.0]); n = aim - c; n /= np.linalg.norm(n)          # the lens looks along n
    side = np.cross(n, [0, 0, 1]); side /= np.linalg.norm(side); up = np.cross(side, n)
    X = np.eye(4); X[:3, 0] = side; X[:3, 1] = n; X[:3, 2] = up; X[:3, 3] = c
    def slab(name, lo, hi, m, bev):
        lo, hi = np.array(lo, float), np.array(hi, float); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); d = hi - lo
        for q in bm.verts: q.co = Vector([q.co[i] * d[i] + (lo[i] + hi[i]) / 2 for i in range(3)])
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, d.min() * 0.45), segments=3, affect="EDGES", profile=0.5); b = D.Build(); b._bm(bm, m, X); solid(name, b)
    slab("phone", (-76, -4, -37), (76, 4, 37), body, 3.5); slab("screen", (-72, -4.3, -34), (72, -3.9, 34), scr, 0.1)          # held sideways
    for k, (u, w) in enumerate(((-58, 20), (-58, 2))):
        b = D.Build(); b.cyl(c + side * u + up * w + n * 3.5, c + side * u + up * w + n * 6.0, 7.5, stand); b.cyl(c + side * u + up * w + n * 5.8, c + side * u + up * w + n * 6.3, 4.6, G.glass_lens()); solid(f"lens{k}", b)
    foot = np.array([x, y, 0.0]); b = D.Build(); b.cyl(foot, foot + [0, 0, 8], 46.0, stand, 42.0, seg=64); b.cyl(foot + [0, 0, 8], c - up * 44, 5.0, stand)
    b.cyl(c - up * 44, c - up * 38, 9.0, stand); solid("stand", b); slab("clamp", (-20, -6, -44), (20, 6, -36.5), stand, 1.5)


def lights():
    E.world((0.010, 0.016, 0.034), 1.0)
    A = E.area; k = 1.0
    A("lamp", (-0.78, -0.16, 0.58), (0.05, 0.02, 0.0), (0.20, 0.20), 8.5 * k, (1.0, 0.70, 0.42))
    A("room", (0.25, -0.75, 0.95), (0.0, 0.0, 0.0), (0.9, 0.9), 2.6 * k, (1.0, 0.86, 0.70))
    A("dusk", (0.10, 0.60, 0.42), (0.0, -0.05, 0.0), (0.50, 0.30), 2.2 * k, (0.45, 0.62, 1.0))
    A("wall", (-0.85, 0.10, 0.45), (-0.35, 0.64, 0.12), (0.25, 0.25), 2.4 * k, (1.0, 0.66, 0.36))


def scene(upright):
    far, near = pieces(); row(far, 450.0, 84.0); row(near, 440.0, -92.0)
    room(upright); lights()
    if not upright:
        mug(-285, 355); phone(300, 250); iron(-352, 95); screws(286, 40); lid_with_inserts(312, -45); hex_key(276, -132); cutters(-274, -60, 66); tweezers(-316, -50, 80); glasses(-160, 262, 6)
        E.camera((0.0, -0.74, 0.50), (0.0, 0.055, 0.0), lens=41.0, fstop=7.1, focus=(0.0, -0.03, 0.01), shift=(0.0, 0.07))
    else:
        mug(-170, 400); phone(175, 330); iron(-165, 275); glasses(35, 250, 8); screws(-205, -250); lid_with_inserts(-85, -262); hex_key(5, -262); cutters(175, -235, 8); tweezers(150, -288, -6)
        E.camera((0.0, -0.95, 1.02), (0.0, 0.055, 0.0), lens=55.0, fstop=8.0, focus=(0.0, -0.03, 0.01), shift=(0.0, 0.02))
    return far + near


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[5:]:
        k, v = q.split("=", 1); OPT[k] = v
    G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", os.cpu_count())), exposure=float(OPT.get("ev", 0.25)), noise=0.015)
    groups = scene(int(OPT.get("upright", 0)))
    if "report" in OPT:
        for g in groups:
            for p in g: print(f"{p.name:20} ways {p.ways:4d}  lies {p.size.round(1)}")
    R.render(out)


if __name__ == "__main__": main()
