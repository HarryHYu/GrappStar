"""What is in the box: the whole project on one table, everything at its true size, light from a window.
   python box_scene.py OUT.png W H SAMPLES [threads=4] [upright=1] [report=1]
All in millimetres, table top at z = 0. Real models: the plastic dart (kedge/out37, in white and orange PLA), the three garden pieces and the small screw with its key (the print
files), the small scoop (scoop_edge) in a tin of salt 30 x 14 x 5 cm, the test cart (test_cart/cart.py, exported to data/box), the opened wiper motor (base/cad motor.py,
exported to data/box; drawn from photos, not measured) in the white measuring card. Forms, pens, luggage scale and safety glasses are drawn here. No battery, nothing wound."""
import sys, os, re, math, json, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, bpy, bmesh, trimesh
from mathutils import Matrix, Vector
from scipy.spatial import ConvexHull
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
import dart_table as DT, first_week as FW

MM = D.MM; OPT = {}; REPO = os.path.abspath(os.path.join(HERE, "../../..")); BOX = os.path.join(HERE, "data", "box"); SIZES = {}


def pla(name, col, rough=0.38): return G.pla(name, col, rough)


def mesh_obj(name, v, f, mat, M4=None, smooth=35.0, coll="ENV", up=(0, 0, 1)):
    o = D.obj(name, D.mesh(name, np.asarray(v, float) * MM, [list(map(int, q)) for q in f], [mat], smooth=smooth), coll)
    if M4 is not None: X = np.array(M4, float); X[:3, 3] *= MM; o.matrix_world = Matrix(X.tolist())
    o["print_up"] = [float(q) for q in up]; o["dirt"] = 0.0; o["dirt_z"] = -1e4
    return o


def placed(v, X, x, y, z=0.0, yaw=0.0):
    """4x4 that turns the piece by X, then by yaw, puts the middle of its footprint at (x, y) and its lowest point at z"""
    X = DT.rz(yaw) @ X; w = v @ X.T; lo, hi = w.min(0), w.max(0); M4 = np.eye(4); M4[:3, :3] = X
    M4[:3, 3] = [x - (lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, z - lo[2]]
    return M4, hi - lo


def long_along_y(v, X):
    """turn so that the long side of the footprint runs from front to back"""
    w = v @ X.T; h = w[ConvexHull(w[:, :2]).vertices]
    return DT.rz(min(np.arange(0, 180, 1.0), key=lambda a: np.ptp((h @ DT.rz(a).T)[:, 0]))) @ X


# ------------------------------------------------------------------------------------------------ the dart
def dart(x, y, yaw):
    """the plastic dart, put together: printed parts white, drills and soft nose orange; screws and wire stay, everything electric is left out"""
    d = D.Dart(wires=False, inside=True); white = pla("boxwhite", "#e4e2da"); orange = pla("boxorange", "#ff6a13")
    for n, o in list(d.O.items()):
        p = d.PJ.get(n, {})
        if p.get("material"):
            mat = orange if (p["material"] in ("TPU",) or n.endswith("_auger") or p["material"] == "PLA" or n == "nose") else white
            o.data.materials.clear(); o.data.materials.append(mat)
            for f in o.data.polygons: f.material_index = 0
        elif not (n == "screws" or n == "inserts" or n.endswith(("_wire", "shaft"))):
            bpy.data.objects.remove(o); del d.O[n]
    bpy.context.view_layer.update()
    def corners(): return np.array([o.matrix_world @ v.co for o in d.O.values() for v in o.data.vertices]) / MM
    d.root.matrix_basis = Matrix.Rotation(math.radians(yaw), 4, "Z"); bpy.context.view_layer.update(); w = corners(); lo, hi = w.min(0), w.max(0)
    d.root.matrix_basis = Matrix.Translation(Vector((x - (lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, -lo[2] + 0.05)) * MM) @ d.root.matrix_basis
    SIZES["dart"] = hi - lo


# ------------------------------------------------------------------------------------------------ garden pieces, screw and key
def garden(x, y):
    blue = FW.blue_pla()
    for k, ((v, f), dx) in enumerate(zip(FW.meshes(), (-34, 2, 33))):
        X = None
        for height, area, Xr in DT.rests(v):
            if abs((Xr @ [0, 0, 1.0])[2]) < 0.4: X = Xr; break
        a = X @ [0, 0, 1.0]; X = DT.rz(-90 - math.degrees(math.atan2(a[1], a[0]))) @ X           # the points towards us
        M4, size = placed(v, X, x + dx, y, 0.03); mesh_obj(f"garden{k}", v, f, blue, M4, coll="DART"); SIZES[f"garden{k}"] = size


def screw_and_key(x, y):
    z = zipfile.ZipFile(os.path.join(REPO, "docs/next_version/faster_print/print_these_next/02_small_screw_and_key.3mf")); red = pla("boxred", "#d0252a")
    for i, (nm, dx, dy) in enumerate((("screw", -13, 6), ("key", 17, -10))):
        s = z.read(f"3D/Objects/object_{i + 1}.model").decode()
        v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', s), float); f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', s), int)
        X = long_along_y(v, np.eye(3)); M4, size = placed(v, X, x + dx, y + dy, 0.03); mesh_obj(nm, v, f, red, M4, coll="DART"); SIZES[nm] = size


# ------------------------------------------------------------------------------------------------ the small scoop in its tin
def scoop_tin(x, y):
    tin = G.metal("bake", "#8f9294", 0.34, dirt=False); L, W, H, t = 300.0, 140.0, 50.0, 1.0
    b = D.Build()
    b.box((x - L / 2 - t, y - W / 2 - t, 0.02), (x + L / 2 + t, y + W / 2 + t, t), tin, 0.4)
    for lo, hi in (((x - L / 2 - t, y - W / 2 - t), (x + L / 2 + t, y - W / 2)), ((x - L / 2 - t, y + W / 2), (x + L / 2 + t, y + W / 2 + t)), ((x - L / 2 - t, y - W / 2), (x - L / 2, y + W / 2)), ((x + L / 2, y - W / 2), (x + L / 2 + t, y + W / 2))):
        b.box((*lo, t), (*hi, H), tin, 0.3)
    b.make("tin", "ENV")
    b = D.Build(); c = [(x - L / 2 - 0.5, y - W / 2 - 0.5, H), (x + L / 2 + 0.5, y - W / 2 - 0.5, H), (x + L / 2 + 0.5, y + W / 2 + 0.5, H), (x - L / 2 - 0.5, y + W / 2 + 0.5, H)]
    for k in range(4): b.cyl(c[k], c[(k + 1) % 4], 2.2, tin, seg=20); b.ball(c[k], 2.2, tin)
    b.make("tin_rim", "ENV")
    n = N("salt"); p = n.obj(); g = n.voro(n.vm("SCALE", p, scale=1000.0), 1.1, "F1"); f = n.noise(p, 500.0, 3.0, 0.7)
    salt = n.finish(n.bsdf(base=n.mix(n.mul(f, 0.4), (0.78, 0.77, 0.74, 1), (0.60, 0.59, 0.56, 1)), rough=0.75, spec=0.35, normal=n.bump(n.add(g, n.mul(f, 0.5)), 0.0008, 0.9)))
    nx, ny = 301, 141; X = np.linspace(x - L / 2, x + L / 2, nx); Y = np.linspace(y - W / 2, y + W / 2, ny); XX, YY = np.meshgrid(X, Y, indexing="ij")
    rng = np.random.default_rng(2); Z = 45.0 + 0.8 * np.sin(XX * 0.05 + 1) * np.sin(YY * 0.07) + 0.35 * np.sin(XX * 0.17) * np.sin(YY * 0.13 + 2) + rng.uniform(-0.15, 0.15, XX.shape)
    V = np.dstack([XX, YY, Z]).reshape(-1, 3); F = [[i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1] for i in range(nx - 1) for j in range(ny - 1)]
    mesh_obj("salt", V, F, salt, smooth=40.0)
    m = trimesh.load(os.path.join(REPO, "docs/next_version/scoop_edge/small_scoop_sharp.stl")); v, f = np.asarray(m.vertices, float), np.asarray(m.faces)
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); area = np.linalg.norm(n, axis=1); n /= np.maximum(area[:, None], 1e-9)
    keys = {}
    for q, a in zip(np.round(n, 2), area): keys[tuple(q)] = keys.get(tuple(q), 0) + a
    flat = np.array(max(keys, key=keys.get)); X = max(DT.rests(v), key=lambda q: (q[2] @ flat)[2])[2]; print("scoop: flat of the blade looks up by", round(float((X @ flat)[2]), 2)); X = long_along_y(v, X); M4, size = placed(v, X, x - 40, y, 45.4, yaw=-62); mesh_obj("scoop", v, f, pla("boxscoop", "#ff6a13"), M4, coll="DART"); SIZES["scoop"] = size; SIZES["tin"] = np.array([L, W, H])


# ------------------------------------------------------------------------------------------------ the test cart
def cart(x, y, yaw):
    deck = pla("cartdeck", "#c9ced6"); wheel = pla("cartwheel", "#3c424b"); red = pla("cartpin", "#ff6a13")
    X = DT.rz(yaw); vs = []
    for name in ["deck"] + [f"{n}{i}" for i in range(4) for n in ("wheel", "axle", "pin")]:
        d = np.load(os.path.join(BOX, f"cart_{name}.npz")); v, f = d["v"].astype(float), d["f"]; M4 = np.eye(4); M4[:3, :3] = X; M4[:3, 3] = (x, y, 0.03)
        mesh_obj("cart_" + name, v, f, deck if name == "deck" else wheel if name.startswith(("wheel", "axle")) else red, M4, coll="DART"); vs.append(v @ X.T)
    w = np.vstack(vs); SIZES["cart"] = w.max(0) - w.min(0)


# ------------------------------------------------------------------------------------------------ the wiper motor in its white card
def motor_card(x, y):
    white = pla("cardwhite", "#efeee9", 0.45)
    m = trimesh.load(os.path.join(BOX, "measuring_card.stl")); v = np.asarray(m.vertices, float); c = (v.min(0) + v.max(0)) / 2
    M4 = np.eye(4); M4[:3, 3] = (x - c[0], y - c[1], 0.03 - v[:, 2].min()); mesh_obj("card", v, m.faces, white, M4, coll="DART"); SIZES["card"] = v.max(0) - v.min(0)
    cast = G.metal("cast", "#9aa0a6", 0.5, brush=0.1, dirt=False); nylon = pla("nylon", "#f1efe6", 0.3); steel = G.metal("pinsteel", "#c0c6cc", 0.3, dirt=False)
    g = np.load(os.path.join(BOX, "motor_gearbox.npz")); gv = g["v"].astype(float); lo = gv.min(0); hi = gv.max(0)
    off = np.array([x - (lo[0] + hi[0]) / 2 + 4, y - (lo[1] + hi[1]) / 2 + 6, 1.25 - lo[2]])
    T = np.eye(4); T[:3, 3] = off; mesh_obj("motor_gearbox", gv, g["f"], cast, T); SIZES["motor"] = hi - lo
    for n, mat in (("motor_wheel", nylon), ("motor_pin", steel)):
        d = np.load(os.path.join(BOX, n + ".npz")); mesh_obj(n, d["v"], d["f"], mat, T)
    # the wheel's teeth (the drawing has a plain disc) and the label place on the can, blank
    a = np.linspace(0, 2 * math.pi, 56, endpoint=False); z1 = -7.0; z0 = z1 - 7.0
    for k, t in enumerate(a):
        u = np.array([math.cos(t), math.sin(t), 0]); s = np.array([-u[1], u[0], 0]); pts = [u * 27.3 + s * 1.1, u * 29.6 + s * 0.55, u * 29.6 - s * 0.55, u * 27.3 - s * 1.1]
        V = [off + p + [0, 0, h] for h in (z0, z1) for p in pts]; F = [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)]
        mesh_obj(f"tooth{k}", V, F, nylon, smooth=0.0)
    b = D.Build()
    for r_, z_ in ((21.0, -6.9), (10.0, -6.8)): b.cyl(off + [0, 0, z1 - 0.2], off + [0, 0, z1 + 0.7], r_, nylon, seg=64); break
    b.cyl(off + [0, 0, z1], off + [0, 0, z1 + 3.5], 5.0, nylon); b.cyl(off + [0, 0, z1 + 3.5], off + [0, 0, z1 + 5.0], 3.0, steel); b.make("hub", "ENV")


# ------------------------------------------------------------------------------------------------ paper, pens, scale
def forms(x, y, yaw):
    """a pile of filled forms: ruled boxes and scribbles that say nothing"""
    paper = DT.paper_mat(); ink = G.plain("ink", "#1b2a63", 0.6, 0.2); grey = G.plain("print", "#55575c", 0.7, 0.2)
    rng = np.random.default_rng(8); z = 0.03; W, H = 210.0, 297.0
    def turn(px, py, ang): a = math.radians(ang); return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
    for k in range(34):
        ang = yaw + rng.normal(0, 1.4); dx, dy = rng.normal(0, 2.0, 2); t = 0.62
        V = [(*turn(px + dx, py + dy, ang), h) for h in (z + 0.08, z + t) for px, py in ((-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2))]
        mesh_obj(f"sheet{k}", V, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)], paper, smooth=0.0); z += t
        last = (ang, dx, dy)
    ang, dx, dy = last; P = lambda px, py: (*turn(px + dx, py + dy, ang), z + 0.06)
    def stroke(name, pts, r, m):
        v, f = D.tube(np.array(pts, float), r, 5); mesh_obj(name, v, f, m, smooth=60.0)
    stroke("head", [P(-85, 128), P(20, 128)], 1.5, grey)
    for i, py in enumerate(np.arange(100, -121, -22.0)): stroke(f"rule{i}", [P(-90, py), P(90, py)], 0.3, grey)
    for i, px in enumerate((-90, -15, 40, 90)): stroke(f"col{i}", [P(px, 100), P(px, -120)], 0.3, grey)
    k = 0
    for row in range(10):
        for x0, x1 in ((-86, -28), (-10, 30), (46, 82)):
            if rng.random() < 0.2: continue
            py = 89.0 - 22.0 * row; end = x0 + (x1 - x0) * rng.uniform(0.5, 1.0); xs = np.arange(x0, end, 1.6)
            stroke(f"scrib{k}", [P(a, py + 3.2 * math.sin(a * 1.7 + k) * rng.uniform(0.3, 1.0) + rng.normal(0, 0.8)) for a in xs], 0.35, ink); k += 1
    SIZES["forms"] = np.array([W, H, z]); return z


def pen(name, x, y, z, yaw, col):
    body = G.plain("pen" + name, col, 0.25, 0.5); steel = G.M("zinc"); a = math.radians(yaw); u = np.array([math.cos(a), math.sin(a), 0]); c = np.array([x, y, z + 5.2])
    b = D.Build(); b.cyl(c - u * 66, c + u * 48, 4.6, body); b.cyl(c + u * 48, c + u * 62, 4.6, steel, 1.4); b.cyl(c + u * 62, c + u * 70, 1.2, steel, 0.3); b.cyl(c - u * 72, c - u * 24, 5.2, body); b.cyl(c - u * 74, c - u * 72, 3.0, steel)
    b.box(c - u * 66 + [-1.2, -1.2, 5.0], c - u * 66 + [1.2, 1.2, 6.2], steel, 0.3); b.make(name, "ENV")
    s = np.array([-u[1], u[0], 0]); DT.tube_obj(name + "_clip", [c - u * 68 + [0, 0, 5.6], c - u * 50 + [0, 0, 7.0], c - u * 30 + [0, 0, 6.0]], 1.3, steel)


def luggage_scale(x, y, yaw):
    body = G.plain("lscale", "#22252a", 0.34, 0.5); steel = G.metal("lhook", "#b2b7bd", 0.3, dirt=False); glass = G.plain("lscreen", "#22322a", 0.08, 0.8, tex=0.0); strap = G.plain("strap", "#2b2d31", 0.85, 0.15, tex=2.0)
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a); X = np.eye(4); X[:2, :2] = [[c, -s], [s, c]]; X[:3, 3] = (x, y, 0)
    def slab(name, lo, hi, m, bev):
        lo, hi = np.array(lo, float), np.array(hi, float); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); d = hi - lo
        for q in bm.verts: q.co = Vector([q.co[i] * d[i] + (lo[i] + hi[i]) / 2 for i in range(3)])
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, d.min() * 0.45), segments=4, affect="EDGES", profile=0.5); b = D.Build(); b._bm(bm, m, X); b.make(name, "ENV")
    slab("lscale_body", (-30, -46, 0.05), (30, 46, 26), body, 11.0); slab("lscale_screen", (-19, 2, 25.6), (19, 30, 26.4), glass, 0.3); slab("lscale_btn", (-7, -26, 25.6), (7, -16, 27), steel, 1.0)
    P = lambda u, v, z: (x + c * u - s * v, y + s * u + c * v, z)
    DT.tube_obj("lscale_strap", [P(-16, -42, 13), P(-22, -66, 6), P(0, -84, 4.2), P(22, -66, 6), P(16, -42, 13)], 4.0, strap)
    DT.tube_obj("lscale_hook", [P(0, 45, 13), P(0, 62, 11), P(0, 74, 8), P(9, 82, 4), P(14, 72, 3.2), P(9, 66, 3.2)], 3.0, steel)
    SIZES["scale"] = np.array([60, 92, 26])


# ------------------------------------------------------------------------------------------------ table and window
def room():
    W = DT.wood(); b = D.Build(); b.box((-1500, -1000, -34), (1500, 1500, 0), W, 4.0, 3); b.make("table", "ENV")


def window_light():
    """a low afternoon sun through a window with two bars, and the soft sky light of the room"""
    E.world((0.18, 0.19, 0.22), 1.0)
    l = bpy.data.lights.new("sun", "SUN"); l.energy = 4.2; l.color = (1.0, 0.86, 0.68); l.angle = math.radians(2.5); o = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(o)
    d = Vector((-0.68, 0.34, 0.65)).normalized(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-d).to_track_quat("-Z", "Y")
    dark = G.plain("frame_out", "#202020", 0.9, 0.0)
    c = d * 2200.0; s = d.orthogonal().normalized(); s = Vector((-d.y, d.x, 0)).normalized(); up = d.cross(s).normalized()
    def bar(name, u0, u1, v0, v1):
        V = [c + s * u + up * v for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; ob = mesh_obj(name, [list(q) for q in V], [[0, 1, 2, 3]], dark, smooth=0.0); ob.visible_camera = False; ob.visible_glossy = False; ob.visible_diffuse = False
    W2, H2 = 900.0, 620.0
    bar("win_l", -2600, -W2, -2600, 2600); bar("win_r", W2, 2600, -2600, 2600); bar("win_t", -W2, W2, H2, 2600); bar("win_b", -W2, W2, -2600, -H2); bar("win_mid", -22, 22, -H2, H2); bar("win_bar", -W2, W2, 110, 146)
    A = E.area
    A("sky", (-0.9, 0.2, 0.9), (0.0, 0.0, 0.0), (0.8, 0.8), 7.0, (0.82, 0.90, 1.0))
    A("fill", (0.5, -0.9, 0.9), (0.0, 0.0, 0.0), (1.2, 1.2), 5.0, (1.0, 0.92, 0.84))


def scene(upright):
    room(); window_light()
    if not upright:
        cart(-312, 150, -24); motor_card(-18, 168); top = forms(244, 128, -9)
        dart(-335, -130, 28); garden(-160, -128); screw_and_key(-62, -128); scoop_tin(150, -138)
        pen("pen1", 232, 100, top, 62, "#1f4e8c"); pen("pen2", 260, 92, top, 74, "#232428")
        luggage_scale(372, -128, -8); DT.glasses(466, 118, 0)
        E.camera((0.000, -0.800, 0.960), (0.012, -0.004, 0.0), lens=40.8, fstop=16.0, focus=(0.0, -0.08, 0.02))
    else:
        cart(-112, 372, -22); motor_card(-130, 108); top = forms(146, 250, -6)
        dart(-168, -148, 60); garden(-18, -140); screw_and_key(86, -138); luggage_scale(186, -132, -6)
        scoop_tin(-70, -362); DT.glasses(178, -300, 0)
        pen("pen1", 140, 208, top, 62, "#1f4e8c"); pen("pen2", 170, 198, top, 74, "#232428")
        E.camera((0.000, -1.130, 1.480), (0.004, -0.012, 0.0), lens=58.0, fstop=18.0, focus=(0.0, -0.14, 0.02))


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[5:]:
        k, v = q.split("=", 1); OPT[k] = v
    G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", os.cpu_count())), exposure=float(OPT.get("ev", 0.3)), noise=0.012)
    scene(int(OPT.get("upright", 0)))
    if "report" in OPT:
        from mathutils.bvhtree import BVHTree
        from bpy_extras.object_utils import world_to_camera_view as W2C
        bpy.context.view_layer.update(); sc = bpy.context.scene
        for k, v in SIZES.items(): print("size mm", k, np.round(v, 1))
        groups = dict(dart=("dart_",), garden=("garden",), screwkey=("screw", "key"), tin=("tin", "salt", "scoop"), cart=("cart_",), card=("card", "motor_", "tooth", "hub"), forms=("sheet", "head", "rule", "col", "scrib", "pen"), lscale=("lscale",), glasses=("glass", "shield", "temple"))
        T_, B_ = {}, {}
        for k, names in groups.items():
            V, F = [], []
            for o in sc.objects:
                if o.type == "MESH" and o.name.startswith(names):
                    n0 = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[n0 + i for i in q.vertices] for q in o.data.polygons]
            if not V: print("nothing for", k); continue
            T_[k] = BVHTree.FromPolygons(V, F); q = np.array([W2C(sc, sc.camera, v)[:2] for v in V]); B_[k] = (q.min(0), q.max(0))
        keys = list(T_)
        for i, a in enumerate(keys):
            lo, hi = B_[a]
            if lo.min() < 0.01 or hi.max() > 0.99: print("at the edge:", a, lo.round(3), hi.round(3))
            for b in keys[i + 1:]:
                if len(T_[a].overlap(T_[b])): print("overlap:", a, b)
    if "border" in OPT:                                          # only this part (x0,x1,y0,y1 from the lower left), the rest stays empty
        r = bpy.context.scene.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [float(x) for x in OPT["border"].split(",")]
    R.render(out)


if __name__ == "__main__": main()
