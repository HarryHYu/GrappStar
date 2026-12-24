"""Coins on the scoop: the orange scoop on the kitchen table, 2 x 60 g of plain metal discs in stacks of two against the rear bar, clear tape over them; scale, tape, scissors.
   python coins_scoop.py OUT.png W H SAMPLES [threads=4] [upright=1] [report=1]
The scoop is the real drawing (docs/next_version/one_scoop/scoop_cad.py, middle size), the places of the stacks those of docs/next_version/scoop_tips/coins_pic.py.
In the scoop's own frame: u forward from the rear edge, v sideways, n up from the flat top of the blade. All in millimetres, table top at z = 0."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
ONE = os.path.join(HERE, "../../next_version/one_scoop"); sys.path.insert(0, ONE)
import numpy as np, bpy
from mathutils import Matrix, Vector
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
import dart_table as DT
import scoop_cad as SC

MM = D.MM; OPT = {}
P = SC.par(edge=0.32); KEEL = P["keel"] * P["keelx"]            # it rests on the flat of its keel, so the blade lies level this high above the table
COIN_R, COIN_T = 12.3, 2.4
PLACES = ((17.6, 21.0), (17.6, 47.0), (39.8, 33.0), (62.6, 21.0))          # coins_pic.py, the two rear ones pushed against the bar


class Frame:
    """the scoop's frame put on the table: heading of the nose in degrees, (x, y) of the middle of the rear edge"""
    def __init__(s, x, y, yaw):
        a = math.radians(yaw); s.X = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]]); s.t = np.array([x, y, KEEL + 0.02])

    def __call__(s, p): return np.asarray(p, float) @ s.X.T + s.t

    def matrix(s):
        M = np.eye(4); M[:3, :3] = s.X; M[:3, 3] = s.t * MM; return Matrix(M.tolist())


# ------------------------------------------------------------------------------------------------ the scoop
def scoop(F):
    m, T = SC.piece(P); m = m.copy(); m.apply_transform(np.linalg.inv(T))
    o = D.obj("scoop", D.mesh("scoop", np.asarray(m.vertices) * MM, [list(map(int, f)) for f in m.faces], [G.pla("scoop", "#ff6a13", 0.36)], smooth=30.0), "DART"); o.matrix_world = F.matrix()
    up = T[:3, :3].T @ np.array([0, 0, 1.0]); o["print_up"] = [float(q) for q in up]; o["dirt"] = 0.0; o["dirt_z"] = -1000.0
    return o


# ------------------------------------------------------------------------------------------------ plain discs
def metals():
    return [G.metal("disc_steel", "#dadde1", 0.34, brush=0.15, dirt=False), G.metal("disc_brass", "#ddbb68", 0.34, brush=0.15, dirt=False), G.metal("disc_copper", "#cf845a", 0.36, brush=0.15, dirt=False)]


def disc(name, c, r, t, m, axis=None, seg=72):
    """a plain round disc with rounded edges; c: middle of its under side; axis: its normal"""
    prof = [(0.0, 0.0), (r - 0.45, 0.0), (r - 0.12, 0.12), (r, 0.45), (r, t - 0.45), (r - 0.12, t - 0.12), (r - 0.45, t), (0.0, t)]
    a = np.arange(seg) * 2 * math.pi / seg; v = np.array([(q * math.cos(k), q * math.sin(k), z) for q, z in prof for k in a])
    if axis is not None: v = v @ np.array(Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix()).T
    v = v + np.asarray(c, float)
    f = [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(len(prof) - 1) for i in range(seg)]
    return D.obj(name, D.mesh(name, v * MM, f, [m], smooth=35.0), "ENV")


def coins(F):
    """the same on both sides: place by place the same size and metal; the upper one a hair off the lower, as laid by hand. Returns (u, v, radius, top) of each stack"""
    M = metals(); r = np.random.default_rng(5); out = []
    kinds = (((12.3, 0), (12.3, 0)), ((12.3, 1), (11.6, 0)), ((12.3, 0), (12.3, 1)), ((12.3, 2), (11.6, 1)))
    for i, ((u, v), kind) in enumerate(zip(PLACES, kinds)):
        for k in (1, -1):
            z = 0.0
            for j, (rad, m) in enumerate(kind):
                d = r.uniform(-0.45, 0.45, 2) * (j > 0); disc(f"coin{i}{k}{j}", F((u + d[0], k * v + d[1], z)), rad, COIN_T, M[m]); z += COIN_T
            out.append((u, k * v, max(q for q, _ in kind), z))
    disc("coin_nose", F((117.0, 0.0, 0.0)), 10.0, 3.6, M[0]); out.append((117.0, 0.0, 10.0, 3.6))            # the weight near the nose stays
    return out


def line_weights(F):
    """5 g on each side of the line end stay: a small disc flat on each side of the arm, a band of tape round both"""
    M = metals(); e = SC.eye(P); d = np.array([math.cos(math.radians(P["ang"])), 0, math.sin(math.radians(P["ang"]))]); c = np.array([e[0], 0, e[2]]) - d * 15.0; half = P["tw"] / 2
    side = F.X @ np.array([0, 1.0, 0])
    for k in (1, -1): disc(f"eye_coin{k}", F((c[0], k * half, c[2])), 7.0, 2.0, M[1], axis=tuple(side * k))
    n = np.array([-d[2], 0, d[0]]); h = 6.0                        # the band goes round: over the disc, under and over the arm
    ring = []
    for a in np.linspace(0, 2 * math.pi, 64):
        ca, sa = math.cos(a), math.sin(a); ring.append((np.sign(sa) * abs(sa) ** 0.5 * (half + 2.15), np.sign(ca) * abs(ca) ** 0.5 * 7.2))
    V = [F(c + d * w + n * z + np.array([0, y, 0])) for w in (-h, h) for y, z in ring]; m = len(ring)
    f = [[i, i + 1, m + i + 1, m + i] for i in range(m - 1)]
    D.obj("eye_tape", D.mesh("eye_tape", np.array(V) * MM, f, [tape_mat()], smooth=50.0), "ENV")


# ------------------------------------------------------------------------------------------------ clear tape
def tape_mat():
    if "clear_tape" in G.MATS: return G.MATS["clear_tape"]
    n = N("clear_tape"); p = n.obj(); g = n.noise(p, 160.0, 3.0, 0.6); w = n.node("ShaderNodeLayerWeight"); w.inputs["Blend"].default_value = 0.25
    gl = n.bsdf(base=(0.92, 0.95, 0.97, 1), metal=1.0, rough=0.12, normal=n.bump(g, 0.00028, 0.8))
    tr = n.node("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.95, 0.97, 0.97, 1)
    mix = n.node("ShaderNodeMixShader"); n.put(mix.inputs[0], n.add(0.17, n.mul(w.outputs["Fresnel"], 0.6)))
    n.put(mix.inputs[1], tr.outputs[0]); n.put(mix.inputs[2], gl.outputs[0])
    return n.finish(mix.outputs[0])


def tape_edge():
    n = N("tape_edge"); gl = n.bsdf(base=(0.95, 0.97, 1.0, 1), rough=0.2, spec=1.0, alpha=0.13); return n.finish(gl)


def tape(name, F, stacks, a, b, width, vmin=8.0, step=0.6):
    """a strip from a to b (u, v), lying on the blade and drawn tight over the discs: its height is that of the nearest disc's top, falling away beside it"""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); nr = np.array([-d[1], d[0]]); L = np.linalg.norm(b - a)
    ni, nj = int(L / step) + 1, int(width / step) + 1; S = np.linspace(0, L, ni); W = np.linspace(-width / 2, width / 2, nj)
    q = a[None, None] + S[:, None, None] * d + W[None, :, None] * nr                       # (ni, nj, 2)
    z = np.full((ni, nj), 0.10); side = np.sign(a[1] + b[1])
    for u, v, rad, top in stacks:
        dist = np.hypot(q[..., 0] - u, q[..., 1] - v); z = np.maximum(z, top + 0.12 - 0.75 * np.maximum(dist - rad + 0.2, 0))
    rng = np.random.default_rng(int(a[0] * 7 + a[1])); z = z + (z > 0.3) * 0.05 * np.sin(q[..., 0] * 0.55 + rng.uniform(0, 6)) * np.sin(q[..., 1] * 0.4)
    V = F(np.dstack([q, z]).reshape(-1, 3)); keep = (q[..., 1] * side >= vmin) & (q[..., 0] >= 6.0)
    f = [[i * nj + j, (i + 1) * nj + j, (i + 1) * nj + j + 1, i * nj + j + 1] for i in range(ni - 1) for j in range(nj - 1) if keep[i:i + 2, j:j + 2].all()]
    D.obj(name, D.mesh(name, V * MM, f, [tape_mat()], smooth=60.0), "ENV")
    edge = tape_edge(); g = V.reshape(ni, nj, 3)
    for k, (line, on) in enumerate([(g[:, 0], keep[:, 0]), (g[:, -1], keep[:, -1]), (g[0], keep[0]), (g[-1], keep[-1])]):
        pts = line[on]
        if len(pts) > 3: v_, f_ = D.tube(pts + [0, 0, 0.02], 0.09, 6); D.obj(f"{name}_edge{k}", D.mesh("edge", v_ * MM, [list(q) for q in f_], [edge], smooth=60.0), "ENV")


# ------------------------------------------------------------------------------------------------ the things beside it
def scale(x, y, yaw):
    """a kitchen scale: flat body, steel plate, a display that shows nothing"""
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a); X = np.eye(4); X[:2, :2] = [[c, -s], [s, c]]; X[:3, 3] = (x, y, 0)
    body = G.plain("scalebody", "#d9d9d6", 0.3, 0.5, coat=0.2); steel = G.metal("platter", "#b9bdc2", 0.28, brush=0.6, dirt=False); glass = G.plain("display", "#1b221f", 0.08, 0.8, tex=0.0); foot = G.plain("foot", "#22242a", 0.6)
    def slab(name, lo, hi, m, bev, seg=4):
        import bmesh
        lo, hi = np.array(lo, float), np.array(hi, float); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); d = hi - lo
        for q in bm.verts: q.co = Vector([q.co[i] * d[i] + (lo[i] + hi[i]) / 2 for i in range(3)])
        if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, d.min() * 0.45), segments=seg, affect="EDGES", profile=0.5)
        b = D.Build(); b._bm(bm, m, X); b.make(name, "ENV")
    for i, (px, py) in enumerate(((-66, -84), (66, -84), (-66, 84), (66, 84))): slab(f"sfoot{i}", (px - 9, py - 9, 0), (px + 9, py + 9, 4), foot, 1.0)
    slab("scale_body", (-82, -104, 4), (82, 104, 25), body, 9.0); slab("scale_neck", (-60, -38, 25), (60, 82, 29), foot, 1.0)
    slab("platter", (-78, -48, 29), (78, 100, 32.5), steel, 6.0); slab("scale_display", (-34, -94, 24.6), (34, -64, 25.4), glass, 0.3, 2)
    for i, px in enumerate((-58, 58)): slab(f"button{i}", (px - 9, -88, 24.6), (px + 9, -70, 26.2), steel, 3.0)


def tape_roll(x, y):
    core = G.plain("core", "#a8855a", 0.75, 0.2); clear = DT.glass("roll_clear", (0.90, 0.86, 0.70, 1), 0.12, 0.8)
    DT.lathe("roll_core", [(33.0, 0.6), (36.0, 0.6), (36.5, 1.2), (36.5, 46.8), (36.0, 47.4), (33.0, 47.4), (33.0, 0.6)], core, at=(x, y, 0))
    DT.lathe("roll", [(36.5, 0.2), (48.5, 0.0), (50.0, 1.5), (50.0, 46.5), (48.5, 48.0), (36.5, 47.8), (36.5, 0.2)], clear, at=(x, y, 0))


def scissors(x, y, yaw):
    steel = G.metal("sc_steel", "#c6c9cd", 0.22, brush=0.3, dirt=False); grip = G.plain("sc_grip", "#1d1f24", 0.38)
    base = math.radians(yaw)
    for k, lift in ((1, 0.0), (-1, 2.3)):
        a = base + k * math.radians(9); c, s = math.cos(a), math.sin(a); Pt = lambda u, v, z: (x + c * u - s * v, y + s * u + c * v, z)
        out = [(-6, -5.5 * k), (20, -6 * k), (92, -0.6 * k), (92, 0.6 * k), (6, 4.5 * k), (-6, 4.0 * k)]; n = len(out)
        V = [Pt(u, v, h) for h in (lift + 0.2 if k > 0 else lift + 1.0, lift + 2.6 if k > 0 else lift + 2.8) for u, v in out]
        b = D.Build(); b._add(V, [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], steel); b.make(f"blade{k}", "ENV")
        DT.tube_obj(f"shank{k}", [Pt(-4, 0, 3.0 + lift * 0.3), Pt(-20, -5 * k, 4.2), Pt(-34, -12 * k, 4.6)], 3.2, grip)
        ang = np.linspace(0, 2 * math.pi, 40); ring = [Pt(-58 + 25 * math.cos(t), -18 * k + 15 * math.sin(t), 4.6) for t in ang]
        DT.tube_obj(f"ring{k}", ring, 4.6, grip, cap=False)
    b = D.Build(); b.cyl((x, y, 0.2), (x, y, 6.2), 3.4, steel); b.cyl((x, y, 6.2), (x, y, 7.0), 1.8, G.M("zinc")); b.make("pivot", "ENV")


def lights(k=1.0):                                              # k: more fill for the steeper, upright view
    E.world((0.012, 0.016, 0.030), 1.0)
    A = E.area
    A("lamp", (-0.70, -0.12, 0.55), (0.0, 0.0, 0.0), (0.18, 0.18), 8.0, (1.0, 0.68, 0.40))
    A("room", (0.20, -0.70, 0.85), (0.0, 0.0, 0.0), (0.9, 0.9), 1.7 * k, (1.0, 0.86, 0.70))
    A("dusk", (0.45, 0.55, 0.40), (0.0, 0.0, 0.0), (0.45, 0.25), 2.6, (0.45, 0.62, 1.0))
    A("soft", (0.02, 0.22, 0.62), (0.0, 0.0, 0.0), (0.55, 0.40), 1.2 * k, (1.0, 0.86, 0.72))      # what the flat discs and the tape mirror


def scene(upright):
    W = DT.wood(); b = D.Build(); b.box((-900, -700, -32), (900, 800, 0), W, 4.0, 3); b.make("table", "ENV"); lights(1.6 if upright else 1.0)
    F = Frame(-60.0, -52.0, 31.0) if not upright else Frame(-34.0, -96.0, 68.0)
    scoop(F); stacks = coins(F); line_weights(F)
    for k in (1, -1):
        tape(f"tape_rear{k}", F, stacks, (19.0, k * 6.0), (19.0, k * 68.0), 26.0)
        tape(f"tape_front{k}", F, stacks, (32.0, k * 40.0), (76.0, k * 14.5), 27.0)
    if not upright:
        scale(-182, 108, 16); tape_roll(182, -26); scissors(98, -106, 8)
        E.camera((-0.025, -0.512, 0.565), (0.000, -0.002, 0.012), lens=52.0, fstop=11.0, focus=tuple(F((30, 0, 6)) * MM))
    else:
        scale(-30, 232, 6); tape_roll(90, -18); scissors(-8, -192, 30)
        E.camera((-0.015, -0.570, 0.800), (0.0, 0.005, 0.010), lens=64.0, fstop=11.0, focus=tuple(F((30, 0, 6)) * MM))


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[5:]:
        k, v = q.split("=", 1); OPT[k] = v
    G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", os.cpu_count())), exposure=float(OPT.get("ev", 0.15)), noise=0.012)
    scene(int(OPT.get("upright", 0)))
    if "report" in OPT:
        from bpy_extras.object_utils import world_to_camera_view as W2C
        bpy.context.view_layer.update(); sc = bpy.context.scene
        for o in sc.objects:
            if o.type != "MESH" or o.name == "table": continue
            q = np.array([W2C(sc, sc.camera, o.matrix_world @ v.co)[:2] for v in o.data.vertices]); lo, hi = q.min(0), q.max(0)
            if lo.min() < 0.01 or hi.max() > 0.99: print("at the edge:", o.name, lo.round(3), hi.round(3))
    bpy.context.view_layer.update()
    if "report" in OPT:
        from mathutils.bvhtree import BVHTree
        def tree(names):
            V, F = [], []
            for o in bpy.context.scene.objects:
                if o.type == "MESH" and o.name.startswith(names):
                    k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[k + i for i in q.vertices] for q in o.data.polygons]
            return BVHTree.FromPolygons(V, F)
        things = dict(scoop=("scoop",), scale=("scale_", "platter", "sfoot", "button"), roll=("roll",), scissors=("blade", "shank", "ring", "pivot"))
        T_ = {k: tree(v) for k, v in things.items()}; keys = list(T_)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                n = len(T_[a].overlap(T_[b]))
                if n: print("overlap:", a, b, n)
        print("checked", keys)
    if "border" in OPT:                                          # only this part (x0,x1,y0,y1 from the lower left), the rest stays empty
        r = bpy.context.scene.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [float(x) for x in OPT["border"].split(",")]
    R.render(out)


if __name__ == "__main__": main()
