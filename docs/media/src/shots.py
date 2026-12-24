"""The still pictures.   python shots.py SHOT OUT.png W H SAMPLES [--set key=value ...]"""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector, Matrix
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb, M
from mission import Mission, Flight, T, Rot
from mission import DATA
NEAR = 1105.0                                                   # mm: the launcher stands this much nearer than in the mission data (range 4.83 m with the newest springs, base/out/d51/physics)
GZ = -173.0                                                     # the ground in the base's frame (mm)
SHOTS = {}
EV = dict(hero=0.9, hero_tall=0.9, drills=0.9, launcher=0.5, launcher_tall=0.5, launcher_motor=0.5, winch=0.5, flight=0.6, dart_exploded=0.05, dart_cut=0.35, dart_cutout=0.2, launcher_cutout=0.1, rover_hero=0.6, rover_shot=0.6, cart_sand=0.0, cart_sand_tall=0.0, scoop_salt=0.0, scoop_salt_tall=0.0, one_hole=0.55, drill_macro=0.8, launcher_night=0.3, sticks=0.8, sticks_tall=0.8, table_test=0.0, table_test_tall=0.0)      # exposure in stops
OPT = {}


def shot(f): SHOTS[f.__name__] = f; return f
def o(k, d): v = OPT.get(k); return d if v is None else type(d)(v) if not isinstance(d, (tuple, list)) else tuple(float(x) for x in v.split(","))


class World:
    """the mission's frame (mm) moved so that x0 is at 0 and the ground at 0"""
    def __init__(s, x0=0.0, y0=0.0, z0=GZ, near=0.0): s.S = T((-x0, -y0, -z0)); s.o = np.array([x0, y0, z0], float); s.m = Mission(near=near)
    def M(s, X): return s.S @ X
    def p(s, q): return np.asarray(q, float) - s.o


def dart_at(w, d, t, dz=0.0):
    j = w.m.joints(t); X = w.M(w.m.dart(t)); X[2, 3] += dz; d.pose(leg=j["dart_leg"], podL=j["dart_pod_L"], podR=j["dart_pod_R"], augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=X); return X, j


def drill_line(d, X, side, deg):
    """pivot and tip of a drill in the scene (mm)"""
    P = X @ T(d.piv["pod" + side]) @ Rot((0, 1, 0), deg); a = P @ [0, 0, 0, 1]; b = P @ [102.6, 0, 0, 1]; return a[:3], b[:3]


def entry(d, X, deg):
    """where each drill goes through the ground (m)"""
    out = []
    for s in "LR": a, b = drill_line(d, X, s, deg); u = a[2] / (a[2] - b[2]); q = a + u * (b - a); out.append(q[:2] / 1000.0)
    return out


def rope_far(w, t, near=400.0, name="rope", grow=0.0):
    p = w.p(w.m.rope(t)); a = np.array([q for i, q in enumerate(p) if i == 0 or np.linalg.norm(q - p[i - 1]) > 0.05]); return D.line_obj(name, a, "LINE", 1.0, near=(0, near), grow=grow)


def launcher_at(w, t, block=True, **kw):
    L = D.Launcher(DATA, **kw); J = w.m.joints(t); rov = J.pop("rover"); L.set(J, off=w.p((rov, 0, 0)))
    if block: put_block(L)
    return L


def feet(L):
    """outline of everything that stands on the deck's level (mm in the scene, before the object moves)"""
    bpy.context.view_layer.update(); q = []
    for k in ("frame_deck_1", "frame_deck_2", "launch_side_l", "launch_side_r", "frame_ebay"):
        o_ = L.O[k]; n = len(o_.data.vertices); v = np.empty(n * 3, np.float32); o_.data.vertices.foreach_get("co", v); m = np.array(o_.matrix_world); w = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; q.append(w * 1000)
    q = np.vstack(q); q = q[q[:, 2] < q[:, 2].min() + 4]; return q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min()


def put_block(L, h=30.0, over=9.0):
    """a plain dark block that carries the launcher (its real carrier is not part of this design)"""
    x0, x1, y0, y1, z = feet(L); b = D.Build(); b.box((x0 - over, y0 - over, z - h), (x1 + over, y1 + over, z - 0.05), M("block"), 3.0, 3); return b.make("block", "BASE"), (x0, x1, y0, y1)


# ------------------------------------------------------------------------------------------------ 1 the hero: anchored, line tight
def anchored(t=None, film=False):
    """dart in the soil as the mission page has it; returns world, dart, matrix"""
    w = World(); t = t or w.m.ev["tension40"]; X0 = w.m.dart(t); c = X0 @ [75, 0, 0, 1]; w = World(c[0], c[1], near=NEAR); d = D.Dart(dirt=0.16); X, j = dart_at(w, d, t); return w, d, X, j, t


def field_anchor(d, X, deg, crumbs=52000, heap=0.0095, near=(0.5, 0.42), seed=3, more=()):
    en = entry(d, X, deg); heaps = [(q[0] - 0.002, q[1], 0.024, heap) for q in en] + [(q[0] + 0.014, q[1] + s * 0.010, 0.017, heap * 0.7) for q, s in zip(en, (1, -1))] + list(more)
    f = E.Field(seed, near=near, heaps=heaps, flat=[(-0.085, 0.045, -0.013, 0.013, -0.0012, 0.03), (-0.092, -0.06, -0.02, 0.02, -0.002, 0.02)]); f.build(); return f, en


def meadow(f, clear=0.42, dense=1.0, film=False, track=None, trees=8.5):
    """grass that gets thicker away from the bare patch. track: (y0, half width): a bare way along x < 0, where the line lies"""
    k = 0.5 if film else 1.0
    def tr(x, y):
        if track is None: return 1.0
        q = np.abs(y - track[0]) + 0.10 * f._s(f.a2, x * 5, y * 5, 0.02); return np.where(x < 0.2, np.clip((q - track[1]) / 0.25, 0, 1), 1.0)
    def wh(x, y): r = np.hypot(x, y); n = f._s(f.a2, x * 6, y * 6, 0.02); return np.clip((r - clear) / 0.55 + 0.30 * n, 0, 1) * 0.9 * tr(x, y)
    f.grass(int(3000 * dense), (-1.6, 1.6, -1.6, 1.6), wh, 0.046, 30, 21, "grass_near"); f.grass(int(13000 * dense * k), (-6.5, 6.5, -6.5, 6.5), lambda x, y: (np.hypot(x, y) > 1.45) * 0.85 * tr(x, y), 0.055, 26, 22, "grass_mid", 0.7, 1.4, 0.03, 0.0024)
    f.grass(int(10000 * k), (-14, 14, -14, 14), lambda x, y: (np.maximum(abs(x), abs(y)) > 6.4) * 0.9 * tr(x, y), 0.07, 16, 23, "grass_far", 0.9, 1.6, 0.07, 0.006); E.far_grass(13.0); E.horizon(h=trees)


@shot
def hero():
    """the dart in the soil, the line, the launcher on its stand-in rover far behind; real trees in the haze like the films"""
    import outside2 as O2
    G.rope(col=CORD); w, d, X, j, t = anchored(); f, en = field_anchor(d, X, j["dart_pod_L"], more=O2.NOSE); f.crumbs(int(o("crumbs", 60000)), R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 26000)); O2.nose_clods(f)
    x = float(w.m.joints(t)["rover"]); xm = float(w.p((x, 0, 0))[0]); py = float(w.p((0, O2.MIDY, 0))[1]); O2.soft_ground(f, xm, py, xm + 0.092, xm - 1.1, xm + 1.35); meadow2(f, o("clear", 0.36), track=(0.03, 0.42), h=o("trees", 11.0))
    L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT))); rv = O2.Rover(); rv.set(np.array([x, 0, GZ]) - w.o, 0.0)
    d.set_dirt(0.14, 0.0, {k: 0.6 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); E.sun_sky(o("az", 218.0), o("el", 15.0), o("sun", 4.4), o("sky", 1.0))
    cam = o("cam", (0.453, -0.211, 0.098)); tg = o("tgt", (-0.027, -0.073, 0.048)); cam = E.camera(cam, tg, o("lens", 50.0), o("f", 16.0), focus=o("focus", (0.03, -0.018, 0.045)))
    q = w.p(O2.rope_up(w.m, t)); q = np.array([a for i, a in enumerate(q) if i == 0 or np.linalg.norm(a - q[i - 1]) > 0.05]); O2.Line2(cam, px=o("linepx", 3.4), thin=1.0).set(q)


@shot
def hero_tall():
    """the same place for a phone: 1080 x 1920, the dart in the lower third, sky for words above"""
    for k, v in (("cam", "0.497,-0.152,0.175"), ("tgt", "-0.485,0.035,0.114"), ("lens", "44")): OPT.setdefault(k, v)
    hero()


@shot
def drills():
    """drills down, leg over: standing on the ground with the leg thrown over the nose"""
    w, d, X, j, t = anchored(); d.pose(leg=o("leg", 178.0), podL=j["dart_pod_L"], augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=X); f, en = field_anchor(d, X, j["dart_pod_L"], seed=8); f.crumbs(52000, R=0.6, clear=[(-0.075, 0.07, -0.016, 0.016)], seed=12); meadow(f, clear=0.40); rope_far(w, t, 500.0)
    d.set_dirt(0.14, 0.0, {k: 0.6 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); E.sun_sky(o("az", 20.0), o("el", 17.0), o("sun", 4.0), 1.0); E.camera(o("cam", (0.10, -0.44, 0.15)), o("tgt", (0.03, 0, 0.028)), o("lens", 50.0), o("f", 11.0), focus=(0.0, -0.03, 0.04))


# ------------------------------------------------------------------------------------------------ 2 the launcher
def launcher_field(t, seed=5, hb=22.0, crumbs=42000, **kw):
    w = World(-66.0, 144.5, GZ - hb); L = D.Launcher(DATA, **kw); J = w.m.joints(t); rov = J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(inside=True, wires=True); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t)))
    _, bx = put_block(L, hb + 30.0); bx = [v / 1000 for v in bx]; q = w.p(w.m.rope(t)); a = [p for i, p in enumerate(q) if i == 0 or np.linalg.norm(p - q[i - 1]) > 0.05]; k = np.array(a); D.line_obj("rope", k, "LINE", 1.0, near=(2000, 0)) if len(k) > 2 else None
    f = E.Field(seed, near=(0.55, 0.55), step=0.002, flat=[(bx[0] - 0.02, bx[1] + 0.02, bx[2] - 0.02, bx[3] + 0.02, -0.004, 0.05)]); f.build(); f.crumbs(crumbs, R=1.0, smax=0.011, clear=[(bx[0] - 0.016, bx[1] + 0.016, bx[2] - 0.016, bx[3] + 0.016)], stones=900, straws=600); return w, L, d, f


@shot
def launcher():
    w = World(); t = w.m.ev["fire0"] - 0.05; w, L, d, f = launcher_field(t); meadow2(f, 0.60, dense=1.8, h=o("trees", 9.5))
    for v in bpy.data.objects["grass_near"].data.vertices:
        if math.dist(v.co[:2], (-0.161, -0.020)) < 0.004: v.co.x -= 0.049; v.co.y += 0.011                    # one tuft stood over the plate's front edge: 5 cm aside
    E.sun_sky(o("az", 312.0), o("el", 16.0), o("sun", 4.0), 1.0); E.camera(o("cam", (-1.10, -0.68, 0.345)), o("tgt", (0.0, -0.005, 0.222)), o("lens", 53.0), o("f", 7.0), focus=o("focus", (-0.12, -0.08, 0.2)))


@shot
def launcher_tall():
    """upright, for a phone: the same view, the launcher in the lower half, sky for words above"""
    OPT.setdefault("lens", "52"); launcher(); c = bpy.context.scene.camera.data; c.shift_x, c.shift_y = o("shiftx", 0.074), o("shifty", 0.16)


@shot
def launcher_motor():
    w = World(); t = w.m.ev["fire0"] - 0.05; w, L, d, f = launcher_field(t, seed=6); meadow2(f, 0.60, 1.8, h=o("trees", 8.0)); E.sun_sky(o("az", 232.0), o("el", 18.0), o("sun", 4.0), 1.0); E.camera(o("cam", (0.42, -1.18, 0.36)), o("tgt", (0.0, 0, 0.195)), o("lens", 55.0), o("f", 8.0), focus=o("focus", (-0.03, -0.14, 0.18)))


@shot
def winch():
    w = World(); t = w.m.ev["tow0"] + 0.6; w, L, d, f = launcher_field(t, seed=7, crumbs=26000); d.root.hide_render = True
    for q in d.O.values(): q.hide_render = True
    meadow(f, clear=0.62); E.sun_sky(o("az", 165.0), o("el", 24.0), o("sun", 3.6), 1.1); c = w.p((-227.6, 138.5, -84.6)) / 1000; E.camera(tuple(c + np.array(o("cam", (-0.30, 0.16, 0.19)))), tuple(c + np.array(o("tgt", (0.02, -0.03, 0.0)))), o("lens", 60.0), o("f", 14.0), focus=tuple(c + np.array([-0.02, 0.0, 0.015])))


# ------------------------------------------------------------------------------------------------ studio
def on_table(d, yaw=0.0, z=21.0, x=-80.0, lift=0.0): d.root.matrix_basis = D.mat(Rot((0, 0, 1), yaw) @ T((x, 0, z + lift)))


@shot
def dart_studio():
    d = D.Dart(); on_table(d); E.studio(0.0, 1.0, key=o("key", 1.0), rim=o("rim", 1.0)); inner_light(d); E.camera(o("cam", (-0.30, -0.34, 0.175)), o("tgt", (0.002, 0, 0.018)), o("lens", 85.0), o("f", 16.0), focus=(-0.04, -0.02, 0.03))


def inner_light(d, p=0.02):
    """nothing glows inside the dart: a very weak lamp under the clear cover only opens the shadows a little"""
    return


@shot
def dart_exploded():
    d = D.Dart(wires=False); on_table(d, z=75.0); X = {k: v for k, v in EXPL.items()}
    for n, q in X.items():
        if n in d.O: ob = d.O[n]; ob.matrix_basis = Matrix.Translation(Vector([v * 0.001 for v in q])) @ ob.matrix_basis
    split_small(d)
    E.studio(-0.04, 1.75, centre=(0, 0, 0.08), key=o("key", 2.2), rim=o("rim", 1.8), glow=0); E.camera(o("cam", (-0.52, -0.66, 0.40)), o("tgt", (0.012, 0.0, 0.092)), o("lens", 80.0), o("f", 22.0), focus=(-0.02, -0.03, 0.08))


EXPL = dict(cover_top=(0, 0, 62), hatch=(-6, 0, 74), righting_leg=(0, 0, 98), leg_coupler_L=(0, 22, 98), leg_coupler_R=(0, -22, 98), leg_shaft=(0, 0, 0), deck2=(0, 0, 44), mp1584=(0, 0, 47), drv8833_1=(0, 0, 47), drv8833_2=(0, 0, 47), xiao=(0, 0, 47), xiao_antenna=(0, 0, 47), antenna=(0, 0, 47),
            deck=(0, 0, 25), vtx=(0, 0, 28), ina219=(0, 0, 28), bno085=(0, 0, 28), cover_belly=(0, 0, -40), nose=(-52, 0, 0), camera=(-26, 0, 0), ballast=(-16, 0, 0), tail_plate=(36, 0, 0), tow_line=(48, 0, 0), cap_L=(0, 26, 0), cap_R=(0, -26, 0), jst_plug=(52, 0, 0))


def split_small(d):
    """screws, inserts and drills go with the parts they hold"""
    for n, q in (("drill_leg_L", (0, 44, 0)), ("drill_leg_R", (0, -44, 0))):
        g = d.g["podL" if n.endswith("L") else "podR"]; g.matrix_basis = Matrix.Translation(Vector([v * 0.001 for v in q])) @ g.matrix_basis
    for n in ("coupler_L", "coupler_R"): d.O[n].matrix_basis = Matrix.Translation(Vector((0, 0.016 if n.endswith("L") else -0.016, 0))) @ d.O[n].matrix_basis
    for k, q in list(d.O.items()):
        if k.startswith("dart_span"): q.hide_render = True
    me = d.O["screws"].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); m = v * 1000
    for a, s in (((np.abs(m[:, 1]) > 20), None), ((m[:, 0] > 140), (56, 0, 0)), ((m[:, 0] < 30) & (np.abs(m[:, 1]) < 10), (0, 0, -52))):
        if s is None: m[a] += np.c_[np.zeros(a.sum()), np.sign(m[a, 1]) * 42, np.zeros(a.sum())]
        else: m[a] += s
    me.vertices.foreach_set("co", (m / 1000).astype(np.float32).ravel()); me.update()


def keyed(o, i, m0, m1):
    """object o goes from m0 to m1 (4x4, metres) between the frames i - 0.5 and i + 0.5: gives the motion blur"""
    if o.animation_data: o.animation_data_clear()
    o.rotation_mode = "QUATERNION"; q0, q1 = m0.to_quaternion(), m1.to_quaternion()
    if q0.dot(q1) < 0: q1.negate()
    for f, m, q in ((i - 0.5, m0, q0), (i + 0.5, m1, q1)): o.location = m.to_translation(); o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    act = o.animation_data.action
    for c in (act.fcurves if hasattr(act, "fcurves") else act.layers[0].strips[0].channelbags[0].fcurves):
        for k in c.keyframe_points: k.interpolation = "LINEAR"


def env_objects(): return list(bpy.data.collections["ENV"].objects)


# ------------------------------------------------------------------------------------------------ in the air
def flight_field(film=False):
    f = E.Field(9, near=(0.4, 0.4), step=0.005); f.build(); k = 0.6 if film else 1.0
    f.grass(int(90000 * k), (-7.5, 7.5, -3.5, 7.5), lambda x, y: 0.55 + 0.45 * (f._s(f.a2, x * 3, y * 3, 0.02) > -0.6), 0.055, 26, 31, "grass_mid", 0.7, 1.4, 0.035, 0.0026); E.far_grass(7.5); E.horizon(); return f


@shot
def flight():
    """going out: the dart in the air with the line behind it. The camera goes along with it, so the field is blurred"""
    m = Mission(); F = Flight(m); t = o("dt", 0.42); X, rp = F.at(t); c = (X @ [80, 0, 0, 1])[:3]; v = ((F.at(t + 0.001)[0] - F.at(t - 0.001)[0]) @ [80, 0, 0, 1])[:3] / 0.002; h = c[2] - GZ; d = D.Dart(); d.pose(root=T(-c) @ X); p = rp - c; D.line_obj("rope", np.array([q for i, q in enumerate(p) if i == 0 or np.linalg.norm(q - p[i - 1]) > 0.05]), "LINE", 1.0, near=(0, 900), grow=o("grow", 1.6)); flight_field()
    L = Launcher_behind(m, t, c); sh = o("shutter", 1 / 300.0) * v / 1000 * 2; bpy.context.scene.render.use_motion_blur = True; bpy.context.scene.frame_set(1)
    for q in env_objects(): keyed(q, 1, Matrix.Translation(Vector((0, 0, -h / 1000)) + Vector(sh / 2)), Matrix.Translation(Vector((0, 0, -h / 1000)) - Vector(sh / 2)))
    for q in (L.root, bpy.data.objects["block"]): z = Matrix.Translation(q.matrix_basis.to_translation()); keyed(q, 1, Matrix.Translation(Vector(sh / 2)) @ z, Matrix.Translation(-Vector(sh / 2)) @ z)
    E.sun_sky(o("az", 222.0), o("el", 15.0), o("sun", 4.2), 1.0); print("speed", v, "height", h); E.camera(o("cam", (0.30, -0.17, 0.07)), o("tgt", (-0.651, 0.139, -0.124)), o("lens", 32.0), o("f", 9.0), focus=o("focus", (-0.02, -0.02, 0.0)))


def Launcher_behind(m, t, c):
    """the launcher just after the shot, seen from the flying dart (c: the dart's place, mm)"""
    L = D.Launcher(DATA); J = m.joints(m.ev["sep"] + t); J.pop("rover"); L.set(J, off=-c); put_block(L); return L


# ------------------------------------------------------------------------------------------------ the kitchen table test (docs/next_version/wheel_test, table_test)
def cart_meshes():
    """the cart's frame and one wheel, cut out of the common print plate: (frame v, f), (wheel v, f), mm, in the cart's own frame (cart.py)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a = np.fromfile(os.path.join(D.REPO, "docs/next_version/wheel_test/table_plate_common.stl"), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)
    v, inv = np.unique(np.round(a["v"].reshape(-1, 3).astype(float), 3), axis=0, return_inverse=True); f = inv.reshape(-1, 3); e = np.r_[f[:, :2], f[:, 1:]]; _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False)
    frame = wheel = None
    for k in range(lab.max() + 1):
        q = f[lab[f[:, 0]] == k]; i, j = np.unique(q, return_inverse=True); w = v[i].copy(); c = (w.min(0) + w.max(0)) / 2
        if c[1] < 60 and np.ptp(w[:, 0]) > 120: frame = (np.c_[w[:, 0] - 128.0, 36.0 - w[:, 1], 17.0 - w[:, 2]], j.reshape(-1, 3))           # it lies upside down on the plate
        elif c[1] > 190 and wheel is None: wheel = (w - [c[0], c[1], 0.0], j.reshape(-1, 3))
    return frame, wheel


def salt_mat(name="salt", grain=False):
    n = N(name); p = n.mm(); f = n.noise(p, 1.4, 3.0, 0.7); base = n.mix(f, srgb("#e4e2dd"), srgb("#f7f6f2"))
    rough = n.add(0.04, n.mul(n.math("POWER", n.rnd(), 0.6), 0.55)) if grain else 0.55
    return n.finish(n.bsdf(base=base, rough=rough, spec=0.6, coat=0.3 if grain else 0.0, coat_rough=0.04, normal=None if grain else n.bump(n.noise(p, 2.2, 2.0, 0.6), 0.0005, 1.0)))


def wood_mat():
    n = N("wood"); p = n.geo().outputs["Position"]; q = n.sep(p); y = n.math("DIVIDE", q[1], 0.135); plank = n.math("FLOOR", y); seam = n.remap(n.math("ABSOLUTE", n.sub(n.math("FRACT", y), 0.5)), 0.488, 0.498, 0.0, 1.0)
    warp = n.noise(n.comb(n.mul(q[0], 3.0), n.mul(q[1], 14.0), n.mul(plank, 7.3)), 1.0, 4.0, 0.6); ring = n.math("FRACT", n.add(n.mul(q[1], 55.0), n.add(n.mul(warp, 7.0), n.mul(plank, 0.37)))); ring = n.remap(n.math("ABSOLUTE", n.sub(ring, 0.5)), 0.0, 0.5, 0.0, 1.0)
    fine = n.noise(n.comb(n.mul(q[0], 30.0), n.mul(q[1], 700.0), n.mul(q[2], 700.0)), 1.0, 2.0, 0.6); tone = n.noise(n.comb(n.mul(plank, 5.1), 0.0, 0.0), 1.0, 0.0, 0.5)
    c = n.mix(ring, srgb("#8a5a34"), srgb("#b98555")); c = n.mix(n.remap(fine, 0.45, 0.7, 0.0, 0.55), c, srgb("#6e4526")); c = n.mix(n.remap(tone, 0.35, 0.65, 0.0, 0.45), c, srgb("#c49563")); c = n.mix(seam, c, srgb("#3a2414"))
    return n.finish(n.bsdf(base=c, rough=n.add(0.34, n.mul(fine, 0.18)), spec=0.4, coat=0.15, coat_rough=0.2, normal=n.bump(n.sub(n.mul(fine, 0.25), seam), 0.0004, 1.0)))


def rounded(x0, x1, y0, y1, r, k=10):
    """outline of a rectangle with round corners, anticlockwise"""
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, k)): out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(out)


def loft(name, rings, mats, mi=None, smooth=50, cap0=False, cap1=False, loop=False):
    """rings of the same number of points (mm) joined to a surface"""
    m = len(rings[0]); V = np.vstack(rings); n = len(rings); F = [[j * m + i, j * m + (i + 1) % m, ((j + 1) % n) * m + (i + 1) % m, ((j + 1) % n) * m + i] for j in range(n if loop else n - 1) for i in range(m)]
    if cap0: F.append(list(range(m))[::-1])
    if cap1: F.append([(n - 1) * m + i for i in range(m)])
    return D.obj(name, D.mesh(name, V * D.MM, F, mats, smooth=smooth), "ENV")


def circle(c, r, z, k=72): a = np.linspace(0, 2 * math.pi, k, endpoint=False); return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(k, float(z))]


def cord(name, pts, r, m): v, f = D.tube(D.resample(pts, 1.0), r, 8); return D.obj(name, D.mesh(name, v * D.MM, f, m, smooth=80), "ENV")


def grains(name, pts, mat_, size=(0.28, 0.6), seed=1, bev=0.12):
    """salt grains: small cubes with broken corners; pts in mm"""
    r = np.random.default_rng(seed); src = []
    for i in range(6):
        b = D.Build(); b.box((-0.5, -0.5, -0.5), (0.5, 0.5, 0.5), mat_, bev + (0.02 if bev > 0.05 else 0.006) * i, 1); o_ = b.make("gr", "ENV"); o_.data.transform(Matrix.Diagonal((1.0, 0.75 + 0.05 * i, 0.65 + 0.06 * i, 1.0))); src.append(o_)
    k = len(pts); return E.scatter(name, src, np.asarray(pts) * D.MM, r.uniform(0, 6.283, (k, 3)), r.uniform(*size, k), r.integers(0, 6, k))


@shot
def table_test():
    """the test anybody can do in a kitchen. Cart in a tin of salt, thread over the guide on the rim, cup, scale with its display off (nothing has been measured)"""
    mm = D.MM; rng = np.random.default_rng(4); XW = -4.0; X0 = XW - 302.0; HY = 70.0; RIM = 51.0; SALT = 46.0      # tin: end walls at X0 and XW, +-HY, rim top, salt surface (mm above the table)
    cart_x = X0 + 80.0                                          # rear wheels 1 cm from the back wall (test sheet)
    # table: ends at x = 0, the cup hangs in front of that end
    b = D.Build(); b.box((-900, -520, -28), (0, 480, 0), wood_mat(), 3.0, 3); b.make("table", "ENV")
    b = D.Build(); b.box((-3000, -2500, -760), (2500, 2500, -740), G.plain("floor_k", "#4a3b30", 0.6), 0.0); b.box((-3000, 1100, -760), (2500, 1140, 1500), G.plain("wall_k", "#cdbb9f", 0.85, 0.2), 0.0); b.box((-1900, -2500, -760), (-1860, 1100, 1500), G.plain("wall_k", "#cdbb9f", 0.85, 0.2), 0.0)
    for y in (-460, 420): b.box((-70, y - 25, -740), (-20, y + 25, -28), G.plain("leg_k", "#6e4526", 0.45), 4.0)
    b.make("room", "ENV")
    # tin: a thin pressed baking tin with a rolled rim
    tin = G.metal("bake", (0.56, 0.57, 0.58, 1), 0.34, 0.9, (1, 0, 0), dirt=False)
    R_ = lambda g, z, r=16.0: np.c_[rounded(X0 - g, XW + g, -HY - g, HY + g, r + g), np.full(40, float(z))]
    loft("tin", [R_(-7, 1.8), R_(-2.6, 2.6), R_(-0.9, 6), R_(-0.5, RIM - 3), R_(0.5, RIM - 3), R_(0.4, 6), R_(-1.6, 1.4), R_(-7, 0.6)], tin, cap0=True, cap1=True, smooth=60)
    loft("rim", [R_(1.0 + 2.2 * math.cos(a), RIM - 2.6 + 2.6 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], tin, loop=True, smooth=80)
    # salt: a surface with small hills, a little heaped where the wheels were pushed in
    wheels = [(cart_x + sx * 50.0, sy * 31.5) for sx in (-1, 1) for sy in (-1, 1)]
    f = E.Field(3); wave = E.fft_noise(1024, 1024, 0.0008, 2.4, 0.006, 0.08, 9); fine = E.fft_noise(1024, 1024, 0.0008, 1.4, 0.0016, 0.008, 10)
    def zs(x, y):
        z = SALT - 1.0 + 1.3 * f._s(wave, x * mm, y * mm, 0.0008) + 0.35 * f._s(fine, x * mm, y * mm, 0.0008)
        for wx, wy in wheels:
            d = np.maximum(np.abs(x - wx) / 22.0, np.abs(y - wy) / 13.0); z = z * (1 - np.clip(1.6 - d, 0, 1)) + (SALT + 0.3 * f._s(fine, x * mm, y * mm, 0.0008)) * np.clip(1.6 - d, 0, 1) + 2.6 * np.exp(-((d - 1.25) / 0.3) ** 2)
        return z
    xs = np.linspace(X0 + 0.3, XW - 0.3, 420); ys = np.linspace(-HY + 0.3, HY - 0.3, 200); gx, gy = np.meshgrid(xs, ys)
    cx_ = np.clip(gx, X0 + 16, XW - 16); cy_ = np.clip(gy, -HY + 16, HY - 16); d = np.hypot(gx - cx_, gy - cy_); k = np.where(d > 15.7, 15.7 / np.maximum(d, 1e-9), 1.0); gx, gy = cx_ + (gx - cx_) * k, cy_ + (gy - cy_) * k      # round corners
    nx, ny = len(xs), len(ys); i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]; F = np.stack([i, i + 1, i + nx + 1, i + nx], -1).reshape(-1, 4)
    D.obj("salt", D.mesh("salt", np.c_[gx.ravel(), gy.ravel(), zs(gx, gy).ravel()] * mm, F, salt_mat(), smooth=60), "ENV")
    gm = salt_mat("salt_grain", True); q = rng.integers(0, gx.size, 90000); px = gx.ravel()[q] + rng.uniform(-0.4, 0.4, len(q)); py = gy.ravel()[q] + rng.uniform(-0.4, 0.4, len(q))
    grains("in_tin", np.c_[px, py, zs(px, py) + 0.1], gm, seed=2)
    # cart: printed frame, four wheels with their screws and paperclip pins, coins taped on top
    frame, wheel = cart_meshes(); O = np.array([cart_x, 0.0, SALT])
    def part(name, v, fc, m, up):
        o_ = D.obj(name, D.mesh(name, (v + O) * mm, fc, m, smooth=32), "ENV"); o_["print_up"] = up; return o_
    part("cart_frame", frame[0], frame[1], G.pla("cart", "#e8641c", 0.4), (0.0, 0.0, 1.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            Q = np.array([[1, 0, 0], [0, 0, sy], [0, -sy, 0]], float); T_ = np.array([sx * 50.0, sy * 22.5, 0.0]); part("cart_wheel", wheel[0] @ Q.T + T_, wheel[1], G.pla("wheel", "#3c4046", 0.42), (0.0, 1.0, 0.0))
            b = D.Build(); b.cyl(O + [sx * 50, sy * (22.5 + 3), 0], O + [sx * 50, sy * (22.5 + 6), 0], 2.75, M("zinc")); b.cyl(O + [sx * 50, sy * (22.5 + 5.9), 0], O + [sx * 50, sy * (22.5 + 6.1), 0], 1.2, M("black"), seg=6); b.make("screw", "ENV")
            y1 = sy * (22.5 + 18 + 1.5); cord("pin", np.array([[sx * 50, sy * 15.0, 10.0], [sx * 50, y1 - sy * 1.5, 10.0], [sx * 50, y1, 11.5], [sx * 50, y1, 24.0]]) + O, 0.5, M("steel"))
    coin = [M("brass"), M("zinc")]
    for i, (dx, n_) in enumerate(((-30.0, 6), (0.0, 7), (30.0, 6))):
        for j in range(n_):
            b = D.Build(); c = O + [dx + rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), 17.05 + 2.1 * j]; b.cyl(c, c + [0, 0, 2.0], 12.2, coin[(i + j // 3) % 2], seg=48); b.make("coin", "ENV")
    tape = G.plain("tape", "#d8c08c", 0.6, 0.3, tex=1.5); path = [(-52, 17.1), (-44, 24), (-33, 29.4), (-18, 29.6), (-12, 31.7), (12, 31.7), (18, 29.6), (33, 29.4), (44, 24), (52, 17.1)]
    loft("tape", [np.array([[x, -7, z], [x, 7, z], [x, 7, z + 0.15], [x, -7, z + 0.15]]) + O for x, z in path], tape, smooth=30)
    # guide on the rim (pieces.py): round top, a slot that sits on the rim; 14 mm wide
    gz = RIM + 4.0; prof = [(5.5, -16), (9, -16)] + [(9 * math.cos(a), 9 * math.sin(a)) for a in np.linspace(0, math.pi, 28)] + [(-9, -16), (-4.5, -16), (-4.5, -4), (5.5, -4)]
    g_ = loft("guide", [np.array([[XW + u, y, gz + v] for u, v in prof]) for y in (-7.0, 7.0)], G.pla("guide", "#2b2e33", 0.38), cap0=True, cap1=True, smooth=35); g_["print_up"] = (0.0, 1.0, 0.0)
    # thread: eye of the cart, over the guide, down to the cup's bail
    eye = O + [61.5, 0, 5.0]; c = np.array([XW, gz]); r_ = 9.3; d_ = np.array([eye[0], eye[2]]) - c; a0 = math.atan2(d_[1], d_[0]) - math.acos(r_ / np.linalg.norm(d_))
    arc = [(XW + r_ * math.cos(a), 0.0, gz + r_ * math.sin(a)) for a in np.linspace(a0, 0.0, 30)]; apex = np.array([XW + r_, 0.0, -48.0]); th = G.plain("thread", "#c8101c", 0.5, 0.4, bev=0.0, emit=0.16)
    cord("thread", np.array([eye, *arc, apex]), 0.68, th)
    b = D.Build(); b.ball(eye, 1.2, th); b.ball(apex, 1.3, th); b.make("knots", "ENV")
    # paper cup, partly filled
    cc = np.array([apex[0], 0.0]); top, bot, rt, rb = -92.0, -180.0, 36.0, 25.0; paper = G.plain("paper", "#efe9dc", 0.75, 0.25, tex=1.0)
    rr = lambda z: rb + (rt - rb) * (z - bot) / (top - bot)
    loft("cup", [circle(cc, rr(z) + dr, z) for z, dr in ((bot + 2, -2.5), (bot + 3, -0.7), (top, -0.7), (top, 0.0), (bot, 0.0), (bot, -2.5))], paper, cap0=True, smooth=40)
    loft("lip", [circle(cc, rt + 0.2 + 1.5 * math.cos(a), top + 1.5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], paper, loop=True, smooth=80)
    for s_ in (-1, 1): hole = np.array([cc[0], s_ * (rr(top - 7) + 0.5), top - 7]); cord("bail", np.array([apex, hole, hole - [0, s_ * 2.5, 1.5]]), 0.45, th)
    lv = bot + 70.0; rings = [circle(cc, (rr(lv) - 0.8) * s_, lv + 12.0 * (1 - s_ ** 1.6)) for s_ in (1.0, 0.75, 0.5, 0.25, 0.02)]; loft("cup_salt", rings, salt_mat(), cap1=True, smooth=60)
    th_, rd = rng.uniform(0, 6.283, 9000), np.sqrt(rng.random(9000)); grains("in_cup", np.c_[cc[0] + (rr(lv) - 1.3) * rd * np.cos(th_), (rr(lv) - 1.3) * rd * np.sin(th_), lv + 12.0 * (1 - rd ** 1.6) + 0.15], gm, seed=3)
    # teaspoon on the table, heaped with salt
    sp = np.array(o("spoon", (-58.0, -138.0))); an = math.radians(196.0); ax = np.array([math.cos(an), math.sin(an), 0]); ay = np.array([-ax[1], ax[0], 0]); P = lambda u, v, z: np.array([sp[0], sp[1], 0]) + ax * u + ay * v + [0, 0, z]
    steel = G.metal("spoon", (0.72, 0.72, 0.73, 1), 0.18, 0.3, (0, 0, 0), dirt=False); ang = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    ov = lambda s_, z: np.array([P(-23 * s_ * math.cos(a), 15 * s_ * math.sin(a) * (1 - 0.12 * math.cos(a)), z) for a in ang])
    loft("bowl", [ov(0.05, 1.0), ov(0.45, 1.3), ov(0.8, 3.2), ov(1.0, 7.0), ov(0.95, 7.3), ov(0.76, 4.2), ov(0.42, 2.4), ov(0.04, 2.1)], steel, cap0=True, cap1=True, smooth=60)
    hs = [(20, 3.0, 6.6, 1.3), (32, 2.2, 7.6, 1.4), (55, 3.0, 5.5, 1.5), (80, 4.5, 3.0, 1.5), (110, 5.8, 1.6, 1.6), (118, 4.0, 1.5, 1.4)]
    loft("handle", [np.array([P(u, w * math.cos(a), z + t * 0.8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]) for u, w, z, t in hs], steel, cap0=True, cap1=True, smooth=60)
    loft("spoon_salt", [ov(s_ * 0.86, 4.6 + 11.0 * (1 - s_ ** 1.5)) for s_ in (1.0, 0.75, 0.5, 0.25, 0.03)], salt_mat(), cap1=True, smooth=60)
    th_, rd = rng.uniform(0, 6.283, 1800), np.sqrt(rng.random(1800)); grains("on_spoon", np.array([P(-19 * r2 * math.cos(a), 12.5 * r2 * math.sin(a), 4.75 + 11.0 * (1 - r2 ** 1.5)) for a, r2 in zip(th_, rd)]), gm, seed=4)
    spill = np.r_[np.c_[rng.normal(sp[0] + 13, 17, 260), rng.normal(sp[1] - 8, 13, 260)], np.c_[rng.normal(-12, 9, 90), rng.normal(-55, 45, 90)]]; spill = spill[(spill[:, 0] < -3) & (np.hypot(spill[:, 0] + 45, spill[:, 1] + 150) > 0)]; grains("spilled", np.c_[spill, np.full(len(spill), 0.2)], gm, seed=5)
    # kitchen scale: steel plate, dark window that shows nothing
    sx0, sy0 = o("scale", (-325.0, -275.0)); sx1, sy1 = sx0 + 135.0, sy0 + 170.0; body = G.plain("scale_body", "#d9dadb", 0.32, 0.5, coat=0.3)
    S = lambda g, z, r: np.c_[rounded(sx0 - g, sx1 + g, sy0 - g, sy1 + g, r), np.full(40, float(z))]
    loft("scale", [S(-3, 0.3, 14), S(0, 3, 17), S(0, 17, 17), S(-2, 20, 15)], body, cap0=True, cap1=True, smooth=40)
    loft("plate", [np.c_[rounded(sx0 + 8, sx1 - 8, sy0 + 46, sy1 - 8, 12), np.full(40, z)] for z in (20.0, 22.6, 23.0)], G.plain("scale_top", (0.55, 0.56, 0.57, 1), 0.3, 0.5, metal_=1.0, tex=0.0, bev=0.0006), cap0=True, cap1=True, smooth=40)
    b = D.Build(); xm = (sx0 + sx1) / 2; b.box((xm - 34, sy0 + 10, 19.8), (xm + 34, sy0 + 36, 20.5), G.plain("lcd_off", "#3c4640", 0.12, 0.6, coat=0.6), 0.3)
    for u in (-52, 52): b.cyl((xm + u, sy0 + 23, 19.5), (xm + u, sy0 + 23, 21.2), 6.5, G.plain("button", "#8d9093", 0.35))
    b.make("scale_face", "ENV")
    # light: a window at the side, warm; a small bright source for the glints
    E.world((0.20, 0.165, 0.13), o("sky", 1.0))
    E.area("window", (-0.25, -0.95, 0.55), (-0.12, 0.0, 0.0), (0.55, 0.7), o("key", 11.0), (1.0, 0.88, 0.70))
    E.area("glint", (-0.70, -0.30, 0.50), (-0.15, 0.0, 0.04), 0.022, o("glint", 4.5), (1.0, 0.92, 0.80))
    E.area("fill", (0.75, -0.20, 0.25), (-0.1, 0.0, 0.0), 0.7, o("fill", 2.0), (0.82, 0.88, 1.0))
    E.area("room", (-0.3, 0.2, 1.3), (-0.3, 0.6, 0.0), 1.2, o("room", 9.0), (1.0, 0.93, 0.83))
    E.camera(o("cam", (0.43, -0.64, 0.43)), o("tgt", (-0.105, -0.060, -0.040)), o("lens", 53.0), o("f", 4.5), focus=o("focus", (-0.17, -0.04, 0.07)))


@shot
def table_test_tall():
    """the same table upright, for a phone: looked at more along the thread, the cart above, the cup below"""
    for k, v in (("cam", "0.50,-0.40,0.50"), ("tgt", "-0.085,-0.025,-0.035"), ("lens", "53"), ("scale", "-278,108"), ("spoon", "-24,-112")): OPT.setdefault(k, v)
    table_test()


# ------------------------------------------------------------------------------------------------ cut open
@shot
def dart_cut():
    """the near half of the shell taken away; the parts inside are whole. The near drill leg is left out"""
    d = D.Dart(skip=[n for n in json.load(open(os.path.join(D.REPO, "kedge/out37/parts.json")))["P"].get("_none", [])]); on_table(d); cutm = G.plain("cutface", "#d8451c", 0.55, bev=0.0)
    for n in list(d.O):
        if "leg_R" in n and "righting" not in n or n in ("cap_R", "coupler_R", "dart_span_R0", "dart_span_R1") or n.startswith("dart_span_R"): d.O[n].hide_render = True
    b = D.Build(); b.box((-20, -60, -60), (200, o("cuty", -0.02), 60), cutm, 0.0); k = b.make("cutter", "ENV"); k.hide_render = True; k.parent = d.root
    for n in ("frame", "cover_top", "cover_belly", "hatch", "nose", "tail_plate", "leg_carrier", "cell_pads", "ballast"):
        if n not in d.O: continue
        md = d.O[n].modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = k; md.solver = "EXACT"
        try: md.material_mode = "TRANSFER"
        except Exception as e: print(e)
    E.studio(0.0, 1.0, key=o("key", 1.2), rim=o("rim", 1.0)); E.camera(o("cam", (-0.10, -0.42, 0.20)), o("tgt", (0.002, 0, 0.018)), o("lens", 80.0), o("f", 16.0), focus=(0.0, -0.01, 0.022))


@shot
def dart_cutout():
    """for transparent pictures: no floor (call with cut=1)"""
    d = D.Dart(); on_table(d); E.studio(0.0, 1.0, floor=False, key=1.5, rim=1.1); E.camera(o("cam", (-0.30, -0.34, 0.175)), o("tgt", (0.002, 0, 0.018)), o("lens", 100.0))
    E.area("under", (-0.1, -0.3, -0.3), (0, 0, 0), 0.6, 0.9, (0.9, 0.95, 1.0))


@shot
def launcher_cutout():
    w = World(); t = w.m.ev["fire0"] - 0.05; w = World(-66.0, 125.0, GZ); L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(); j = w.m.joints(t); d.pose(root=w.M(w.m.dart(t))); q = w.p(w.m.rope(t)); q = np.array([p for i, p in enumerate(q) if i == 0 or np.linalg.norm(p - q[i - 1]) > 0.05])
    if len(q) > 2: D.line_obj("rope", q, "LINE", 1.0)
    E.studio(0.0, 3.2, floor=False, centre=(0, 0, 0.13), key=1.5, rim=1.1); E.camera(o("cam", (0.98, -1.12, 0.66)), o("tgt", (0.0, 0, 0.145)), o("lens", 62.0)); E.area("under", (-0.2, -1.0, -0.4), (0, 0, 0.1), 1.6, 9.0, (0.9, 0.95, 1.0))


@shot
def launcher_studio():
    w = World(); t = w.m.ev["fire0"] - 0.05; w = World(-66.0, 125.0, GZ); L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(); j = w.m.joints(t); d.pose(root=w.M(w.m.dart(t))); q = w.p(w.m.rope(t)); q = np.array([p for i, p in enumerate(q) if i == 0 or np.linalg.norm(p - q[i - 1]) > 0.05])
    if len(q) > 2: D.line_obj("rope", q, "LINE", 1.0)
    E.studio(0.0, 3.2, centre=(0, 0, 0.13), key=o("key", 1.15), rim=o("rim", 1.1), glow=0); E.camera(o("cam", (-0.96, -0.86, 0.50)), o("tgt", (0.0, 0, 0.195)), o("lens", 47.0), o("f", 16.0), focus=(-0.08, -0.08, 0.2))


# ------------------------------------------------------------------------------------------------ on the stand-in rover (outside2.py), a drill from very near, the launcher at night
CORD = "#e25d08"


def meadow2(f, clear, dense=1.0, track=None, h=11.0, haze=430.0):
    """meadow with real trees in the haze"""
    import outside2 as O2
    k, g = E.horizon, E.far_grass; E.horizon, E.far_grass = (lambda **kw: None), (lambda a: g(a, 330.0))
    try: meadow(f, clear=clear, dense=dense, track=track)
    finally: E.horizon, E.far_grass = k, g
    O2.field_haze(haze); O2.woods(h=h, haze=haze)


def on_rover(t, deg=0.0, seed=5):
    """launcher and dart at the moment t on the stand-in rover's deck, on level ground or on a gentle slope (deg); the ground with its tracks"""
    import outside2 as O2
    G.rope(col=CORD); w = World(-66.0, 144.5, GZ - O2.LIFT); L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(inside=True, wires=True); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); rv = O2.Rover(); rv.set(np.array([66.0, -144.5, 0.0]), 0.0)
    px, py = 0.066, (O2.MIDY - 144.5) / 1000; kw = dict(near=(0.55, 0.55), step=0.002); f = O2.Bank(seed, deg=deg, **kw) if deg else E.Field(seed, **kw); f.build(); f.crumbs(52000, R=1.0, smax=0.011, stones=900, straws=600); O2.soft_ground(f, px, py, px + 0.092, px - 1.1, px + 1.35, step=0.003, clods=14000)
    if deg:
        car = bpy.data.objects.new("carrier", None); D.coll("BASE").objects.link(car); car.rotation_euler = (0, -math.radians(deg), 0)
        for q in (L.root, d.root, rv.root): q.parent = car
    return w, L, d, f, rv


@shot
def rover_hero():
    """the loaded launcher on the stand-in rover, going up a gentle slope in low sun"""
    w = World(); w, L, d, f, rv = on_rover(w.m.ev["fire0"] - 0.05, deg=o("deg", 8.0)); meadow2(f, 0.75, 1.8); E.sun_sky(o("az", 306.0), o("el", 11.0), o("sun", 4.4), o("sky", 1.0)); E.camera(o("cam", (-1.08, -1.12, 0.47)), o("tgt", (0.02, -0.05, 0.283)), o("lens", 43.0), o("f", 4.0), focus=o("focus", (0.0, -0.12, 0.32)))


@shot
def rover_shot():
    """the dart has just left, the line runs out behind it, seen from low beside the rover"""
    import outside2 as O2
    w = World(); t = w.m.ev["sep"] + o("dt", 0.030); w, L, d, f, rv = on_rover(t); meadow2(f, 0.70, 1.8); E.sun_sky(o("az", 296.0), o("el", 15.0), o("sun", 4.4), 1.0); c = E.camera(o("cam", (-0.52, -0.98, 0.085)), o("tgt", (0.31, 0.0, 0.42)), o("lens", 31.0), o("f", 9.0), focus=o("focus", (0.15, -0.1, 0.45))); q = w.p(w.m.rope(t)); q = np.array([a for i, a in enumerate(q) if i == 0 or np.linalg.norm(a - q[i - 1]) > 0.05]); O2.Line2(c, 1.6).set(q, w.p(w.m.rope(t))[33])


@shot
def drill_macro():
    """one drill on its way into the soil, from very near"""
    G.OPT["bevel_samples"] = 6; m = Mission(near=NEAR); e = m.ev; w = World(); q = np.linspace(e["deploy0"], e["anchored"], 900); g = np.array([m.joints(x)["dart_pod_L"] for x in q]); t = float(q[np.argmax(g >= o("pod", 22.0))]); w, d, X, j, t = anchored(t); en = entry(d, X, j["dart_pod_L"]); a, b = drill_line(d, X, "L", j["dart_pod_L"]); c = np.array([*en[0], 0.0])
    f = E.Field(3, near=(0.16, 0.13), step=0.0007, heaps=[(c[0], c[1], 0.012, 0.0045)], flat=[(-0.085, 0.045, -0.013, 0.013, -0.0012, 0.03)]); f.build(far=40.0); f.crumbs(90000, R=0.30, smin=0.0005, smax=0.0042, clear=[(-0.075, 0.07, -0.016, 0.016)], stones=260, straws=160); meadow2(f, 0.36, track=(0.03, 0.42)); d.set_dirt(0.10, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")})
    u = (a - b) / np.linalg.norm(a - b); r = np.random.default_rng(6); bpy.context.view_layer.update(); A = d.O["drill_leg_L_auger"]; k = len(A.data.vertices); v = np.empty(k * 3, np.float32); A.data.vertices.foreach_get("co", v); n = np.empty(k * 3, np.float32); A.data.vertices.foreach_get("normal", n); Q = np.array(A.matrix_world); v = v.reshape(-1, 3) @ Q[:3, :3].T + Q[:3, 3]; n = n.reshape(-1, 3) @ Q[:3, :3].T      # crumbs that lie on the thread
    s = (v - b / 1000) @ u; ok = np.flatnonzero((n[:, 2] > 0.55) & (s > 0) & (s < 0.050) & (v[:, 2] > 0.001)); i = r.choice(ok, int(o("bits", 130.0))) if len(ok) else np.zeros(0, int); sz = 0.00025 + 0.0011 * r.random(len(i)) ** 3; src = []; sm = E.soil_mat("crumb4", True)
    for z in range(6): vv, ff = E.ico(3, 240 + z, 0.24, 0.72); src.append(D.obj("t", D.mesh("t", vv, ff, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
    if len(i): E.scatter("bits", src, v[i] + n[i] * sz[:, None] * 0.5, r.uniform(0, 6.283, (len(i), 3)), sz, r.integers(0, 6, len(i)))
    p = c + u * o("up", 11.0) / 1000 * np.array([1, 1, 1]); print("drill goes in at", c.round(4), "way up", u.round(2), "crumbs on it", len(i)); E.sun_sky(o("az", 236.0), o("el", 14.0), o("sun", 4.4), 1.0); E.camera(tuple(p + np.array(o("cam", (-0.030, -0.160, 0.050)))), tuple(p + np.array(o("off", (0.0, 0.0, 0.002)))), o("lens", 90.0), o("f", 11.0), focus=tuple(p + np.array([0, -0.004, 0])))


@shot
def launcher_night():
    """the launcher alone in the dark, two lights from behind"""
    w = World(); t = w.m.ev["fire0"] - 0.05; w = World(-66.0, 125.0, GZ); L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(); j = w.m.joints(t); d.pose(root=w.M(w.m.dart(t))); q = w.p(w.m.rope(t)); q = np.array([p for i, p in enumerate(q) if i == 0 or np.linalg.norm(p - q[i - 1]) > 0.05])
    if len(q) > 2: D.line_obj("rope", q, "LINE", 1.0)
    E.studio(0.0, 3.0, centre=(0, 0, 0.13), key=o("key", 0.06), rim=o("rim", 3.6), glow=0); bpy.data.objects["top"].data.energy *= o("top", 0.25); E.area("low", (-0.75, -1.15, 0.16), (0.0, 0.0, 0.2), (0.03, 1.1), o("low", 1.0), (1.0, 0.90, 0.78)); E.camera(o("cam", (-0.80, -1.00, 0.30)), o("tgt", (0.02, 0.0, 0.192)), o("lens", 55.0), o("f", 11.0), focus=(-0.06, -0.10, 0.2))


# ------------------------------------------------------------------------------------------------ the sand test with the printed cart
CART = os.path.join(HERE, "..", "..", "next_version", "test_cart", "stl")
SAND = 42.0                                                     # mm above the hard ground: the loose sand; round the wheels it is pushed up to the hubs (axles at 47.5)


def stl(name):
    """one printed part, corners joined (mm, as it lies on the print bed)"""
    a = np.fromfile(os.path.join(CART, name + ".stl"), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)
    v, i = np.unique(a["v"].reshape(-1, 3).round(4), axis=0, return_inverse=True); return v.astype(float), i.reshape(-1, 3)


def cart(mats):
    """the cart standing on hard ground at z = 0, wheels locked: the moves are those of test_cart/cart.py"""
    root = bpy.data.objects.new("cart", None); D.coll("CART").objects.link(root); R_, XA, HW, HUBH, EAR, PR, PS = 47.5, 98.0, 88.0, 16.0, 10.0, 28.0, 8.0
    def add(name, v, f, mat, X):
        v = v @ X[:3, :3].T + X[:3, 3]; me = D.mesh(name, v * D.MM, f, mat, smooth=35); return D.obj(name, me, "CART", root)
    def mx(r, t=(0, 0, 0)): X = np.eye(4); X[:3, :3] = r; X[:3, 3] = t; return X
    v, f = stl("deck"); v = v * [1, -1, -1]; v += [-116.0, -(v[:, 1].max() + v[:, 1].min()) / 2, 60.0 - v[:, 2].max()]; add("deck", v, f, mats[0], np.eye(4))
    W, A, P = stl("wheel"), stl("axle"), stl("pin"); w = W[0] - [47.5, 47.5, 0]; a = A[0] @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float).T + [4.6, -10.0, -4.5]; p = P[0] + [-9.0, -4.9, -PS / 2]                                                 # its rounded shaft (radius 4.9) is the lowest point as printed
    for sx in (-1, 1):
        for sy in (-1, 1):
            r = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]] if sy > 0 else [[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); X = mx(r)
            if sx < 0: X = mx(np.diag([-1.0, 1, -1])) @ X
            add("wheel", w, W[1], mats[1], mx(np.eye(3), (sx * XA, sy * (HW + 0.8 + HUBH), R_)) @ X)
            add("axle", a, A[1], mats[2], mx([[0, sy, 0], [0, 0, -sy], [1, 0, 0]], (sx * XA, sy * (HW + 1.2 + HUBH), R_)))
            X = mx(np.array([[0, 1, 0], [-sy, 0, 0], [0, 0, sy]], float)); X = mx([[0, 0, -1], [0, 1, 0], [1, 0, 0]]) @ X                                      # pin in, lever up
            add("pin", p, P[1], mats[3], mx(np.eye(3), (sx * (XA - PR), sy * (HW + 0.8 + HUBH), R_)) @ X)
    return root


def lathe(name, xs, rs, mat, centre, col="CART", seg=72, wob=None, flip=False):
    """turned part with its axis along x (mm)"""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); xs, rs = np.asarray(xs, float), np.asarray(rs, float); r = rs[:, None] * np.ones(seg)
    if wob is not None: r = wob(xs[:, None], a[None], r)
    v = np.stack([xs[:, None] + 0 * r, r * np.cos(a), r * np.sin(a)], -1).reshape(-1, 3) + centre; n = len(xs); i = np.arange(n - 1)[:, None] * seg; j = np.arange(seg); k = (j + 1) % seg
    f = np.stack([i + j, i + k, i + seg + k, i + seg + j], -1).reshape(-1, 4).tolist() + [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
    if not flip: f = [q[::-1] for q in f]
    return D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=50), col)


def clear_mat(name, ior, tint, rough, shade):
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
    lathe("bottle", x, r, pet, c, wob=shape, seg=96)
    q = lathe("water", x, r - 0.7, water, c, wob=shape, seg=96); n = len(q.data.vertices); v = np.empty(n * 3, np.float32); q.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v[:, 2] = np.minimum(v[:, 2], (c[2] + LEVEL) * D.MM); q.data.vertices.foreach_set("co", v.ravel()); q.data.update()
    m = G.plain("waterline", (0.75, 0.85, 0.88, 1), 0.12, coat=0.5); o_ = x > -150; xs, rs = x[o_], r[o_] - 0.45
    for a0 in (math.radians(143), math.radians(37)):                                                                  # both walls
        a = np.full(len(xs), a0)
        for _ in range(8): rr = shape(xs, a, rs); a = np.arcsin(np.clip(LEVEL / np.maximum(rr, 1.0), -1, 1)); a = a if a0 < math.pi / 2 else math.pi - a
        rr = shape(xs, a, rs); ok = rr > LEVEL + 0.5; line = np.stack([xs, rr * np.cos(a), rr * np.sin(a)], 1)[ok] + c; v, f = D.tube(D.resample(line, 2.0), 0.55, 8); D.obj("waterline", D.mesh("waterline", v * D.MM, f, m, smooth=80), "CART")
    lathe("thread", [139, 141, 141.5, 143.5, 144, 146, 146.5], [13.2, 13.2, 16.5, 16.5, 13.4, 14.3, 13.4], pet, c, seg=48)
    lathe("cap", [145, 146, 160, 161.5, 162], [15.4, 15.9, 15.9, 14.8, 13.0], cap, c, wob=lambda xs, a, rr: rr + 0.35 * (np.cos(40 * a) > 0.2) * ((xs > 148) & (xs < 159)), seg=240)


def braid(name, pts, r, mat, col="CART"):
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
    p = D.resample(np.array(line, float), 3.0); v, f = D.tube(p, 1.1, 10); D.obj("tie", D.mesh("tie", v * D.MM, f, mat, smooth=80), "CART")
    s = knot_side; k = np.array([x, s * 80.0, 84.0]); t = np.linspace(0, 4 * math.pi, 60); braid("knot", k + np.stack([2.6 * np.sin(t), s * (1.6 + 1.4 * np.cos(1.5 * t)), 2.6 * np.cos(t)], 1), 1.15, mat)
    braid("tail", [k + [1, s * 2, -1], k + [6, s * 6, -10], k + [8, s * 7, -24], k + [6, s * 5, -34]], 1.0, mat); braid("tail", [k + [-1, s * 2, -1], k + [-8, s * 5, -8], k + [-13, s * 6, -17]], 1.0, mat)


def sand_mat(name="sand", grain=False):
    n = N(name); p = n.geo().outputs["Position"]; mm = n.vm("SCALE", p, scale=1000.0)
    speck = n.voro(mm, 1.3, "F1", "Color"); g = n.sep(speck)[0]; fine = n.noise(mm, 1.1, 3.0, 0.7); soft = n.noise(mm, 0.02, 4.0, 0.6)
    dry = n.ramp(g, [(0.0, srgb("#8d7658")), (0.25, srgb("#c2a983")), (0.6, srgb("#d8c29b")), (0.9, srgb("#e8d9ba")), (1.0, srgb("#f4ecda"))]); wet = n.ramp(g, [(0.0, srgb("#4c3c2a")), (0.4, srgb("#786044")), (0.8, srgb("#8f7453")), (1.0, srgb("#b09a78"))])
    d = n.attr("moist") if not grain else n.math("GREATER_THAN", n.rnd(), 0.88); d = n.remap(n.add(d, n.mul(n.sub(n.noise(mm, 0.05, 6.0, 0.72), 0.5), 0.7)), 0.25, 0.80, smooth=True)
    c = n.mix(d, dry, wet); c = n.mix(n.mul(n.remap(soft, 0.45, 0.7), 0.25), c, srgb("#b79a70"))
    h = n.add(n.mul(n.voro(mm, 1.3, "SMOOTH_F1"), -0.7), fine); return n.finish(n.bsdf(base=c, rough=n.add(0.82, n.mul(d, -0.2)), spec=0.28, normal=n.bump(h, 0.0006, 0.9)))


class Sand:
    """loose sand (mm): ripples across the wind, dry, sand up to the hubs, heaps before the wheels, hollows behind"""
    def __init__(s, seed=5):
        s.a = E.fft_noise(1024, 1024, 0.004, 2.8, 0.03, 0.9, seed); s.b = E.fft_noise(1024, 1024, 0.0015, 2.0, 0.005, 0.05, seed + 1); s.F = E.Field(seed, near=(0.1, 0.1), step=0.004)

    def noise(s, g, x, y, step): return s.F._s(g, x / 1000, y / 1000, step)

    def base(s, x, y):
        warp = s.noise(s.a, x * 0.35 + 900, y * 0.35, 0.004); u = (x * 0.80 + y * 0.60) / 74.0 + warp * 0.45 + 0.10 * s.noise(s.a, x * 1.1, y * 1.1 + 500, 0.004); t = u % 1.0; rip = np.where(t < 0.68, t / 0.68, (1 - t) / 0.32); rip = rip * rip * (3 - 2 * rip)
        calm = (1 - 0.55 * np.exp(-((x - 120) / 420.0) ** 2 - (y / 210.0) ** 2)); h = 90.0 * s.noise(s.a, x * 0.06 + 2000, y * 0.06, 0.004) * np.clip((np.hypot(x, y) - 2500) / 5000, 0, 1) + SAND + calm * 11.0 * (rip - 0.5) + 5.0 * s.noise(s.a, x * 0.3, y * 0.3, 0.004) * np.clip((np.hypot(x, y) - 250) / 500, 0, 1) + 0.22 * s.noise(s.b, x, y, 0.0015)
        return h

    def z(s, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); h = s.base(x, y); lump = s.noise(s.b, x * 1.7, y * 1.7, 0.0015)
        def bump(cx, cy, rx, ry, H): return H * np.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2) * (1 + 0.22 * lump)
        for sy in (-1, 1):
            for wx in (-98, 98):
                h += bump(wx, sy * 106, 46, 25, 12.0) + bump(wx + 48, sy * 106, 17, 23, 17.0) + bump(wx + 72, sy * 109, 20, 30, 6.0)                 # up to the hub, a little heap in front
                h -= bump(wx - 68, sy * 110, 25, 19, 15.0)                                                                                          # the hollow dug behind
            h -= bump(-98 - 130, sy * 105, 55, 15, 4.0)
        bx = np.maximum(np.maximum(BOARD[0] - x, x - BOARD[1]), np.maximum(BOARD[2] - y, y - BOARD[3])); w = np.clip(1 - bx / 45.0, 0, 1); w = w * w * (3 - 2 * w); h = h * (1 - w) + (np.where(bx < 0, 28.0, 33.0 + 1.5 * lump)) * w
        return h

    def moist(s, x, y): return np.zeros(np.shape(x))                                                             # plain dry sand: a wet patch looked like spilled oil

    def build(s):
        X = E.graded(100, 1.6, 620, 400000, 1.045); Y = E.graded(0, 1.6, 420, 400000, 1.045); gx, gy = np.meshgrid(X, Y); v = np.c_[gx.ravel(), gy.ravel(), s.z(gx, gy).ravel()]; n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]
        me = D.mesh("sandground", v * D.MM, np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4), sand_mat(), smooth=0); me.shade_smooth(); me.attributes.new("moist", "FLOAT", "POINT").data.foreach_set("value", s.moist(v[:, 0], v[:, 1]).astype(np.float32)); D.obj("sand", me, "ENV")

    def grains(s, seed=17):
        r = np.random.default_rng(seed); m = sand_mat("grain", True)
        def lay(name, x, y, sz, sub, sink=(-0.2, 0.55), rough=0.22):
            src = []
            for k in range(8): v, f = E.ico(sub, 400 + k, rough, 0.75, 2.0); q = D.obj("g", D.mesh("g", v, f, m, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
            keep = ~((x > BOARD[0] - 3) & (x < BOARD[1] + 3) & (y > BOARD[2] - 3) & (y < BOARD[3] + 3)); x, y, sz = x[keep], y[keep], sz[keep]; z = s.z(x, y) + sz * r.uniform(*sink, len(x)); k = len(x)
            E.scatter(name, src, np.c_[x, y, z] / 1000, r.uniform(0, 6.283, (k, 3)) * [0.3, 0.3, 1], sz / 1000, r.integers(0, 8, k))
        k = 110000; lay("fine", r.normal(80, 260, k), r.normal(0, 190, k), 0.35 + 0.65 * r.random(k) ** 2, 1)
        k = 420; lay("clumps", r.normal(60, 420, k), r.normal(30, 330, k), 1.0 + 3.0 * r.random(k) ** 5, 3)
        x, y = [], []
        for sx in (-1, 1):
            for sy in (-1, 1): x += [sx * 98 + r.normal(0, 30, 2600)]; y += [sy * 105 + r.normal(0, 14, 2600)]                                  # loose sand against the wheels
        x, y = np.r_[tuple(x)], np.r_[tuple(y)]; lay("round", x, y, 0.5 + 1.6 * r.random(len(x)) ** 4, 1, (0.0, 0.8))


BOARD = (385.0, 705.0, -78.0, 62.0)                             # x0, x1, y0, y1 of the board (mm)


def board_scale(eye_z):
    """a board bedded in the sand, on it a luggage scale that lies flat and a ruler; no names on anything"""
    x0, x1, y0, y1 = BOARD; top = eye_z - 12.0
    def wood(name, a, b, c):
        n = N(name); p = n.mm(); q = n.sep(p); w = n.comb(n.mul(q[0], 0.06), n.add(n.mul(q[1], 1.0), n.mul(n.noise(p, 0.012, 3.0, 0.6), 30.0)), q[2]); g = n.noise(w, 0.22, 4.0, 0.62); col = n.ramp(g, [(0.34, srgb(a)), (0.52, srgb(b)), (0.68, srgb(c))]); col = n.mix(n.mul(n.noise(p, 0.02, 4.0, 0.7), 0.35), col, srgb("#5d4a36"))
        return n.finish(n.bsdf(base=col, rough=0.62, spec=0.3, normal=n.bump(n.add(g, n.mul(n.noise(p, 1.5, 3.0, 0.7), 0.5)), 0.0004, 0.8, n.bevel(0.0015))))
    def box(name, lo, hi, m, bev=1.0, seg=3): b = D.Build(); b.box(lo, hi, m, bev, seg); return b.make(name, "CART")
    box("board", (x0, y0, top - 18), (x1, y1, top), wood("plank", "#6e5034", "#a47e54", "#c09a6c"), 2.5)
    ink = G.plain("ink", (0.015, 0.012, 0.01, 1), 0.5); rl = wood("rulerwood", "#b9924e", "#d9b56c", "#e8c987"); ry = y0 + 12
    box("ruler", (x0 + 6, ry, top + 0.05), (x1 - 8, ry + 30, top + 4.0), rl, 0.6)
    for k in range(int((x1 - x0 - 30) / 2)):
        x = x0 + 14 + 2 * k; L = 11.0 if k % 50 == 0 else (8.0 if k % 5 == 0 else 4.5); box("tick", (x - 0.22, ry + 30 - L - 0.4, top + 3.9), (x + 0.22, ry + 29.6, top + 4.15), ink, 0.05, 1)
    body = G.plain("scale_body", (0.020, 0.022, 0.026, 1), 0.34, coat=0.25, tex=0.5); steel = M("steel"); sx0, cy, z = 440.0, 14.0, top
    box("scale", (sx0, cy - 24, z + 0.3), (sx0 + 112, cy + 24, z + 24), body, 10.0, 6)
    box("face", (sx0 + 34, cy - 16, z + 23.6), (sx0 + 92, cy + 16, z + 24.8), G.plain("bezel", (0.35, 0.36, 0.37, 1), 0.3, metal_=1.0), 0.6)
    box("lcd", (sx0 + 37, cy - 13.5, z + 24.2), (sx0 + 89, cy + 13.5, z + 25.1), G.plain("lcd", "#3a3d3c", 0.12, coat=0.5), 0.3)          # switched off: no reading, nothing has been measured
    b = D.Build(); b.cyl((sx0 + 101, cy, z + 23), (sx0 + 101, cy, z + 26), 5.0, G.plain("button", (0.30, 0.31, 0.32, 1), 0.3, metal_=1.0)); b.make("button", "CART")
    hz = z + 12.0
    b = D.Build(); b.cyl((sx0 - 10, cy, hz), (sx0 + 2, cy, hz), 4.2, steel); b.make("shank", "CART")
    a = np.linspace(0, 2 * math.pi, 48); ring = np.stack([sx0 - 17 + 8 * np.cos(a), cy + 8 * np.sin(a), hz + 0 * a], 1); v, f = D.tube(ring, 2.0, 12); D.obj("ring", D.mesh("ring", v * D.MM, f, steel, smooth=80), "CART")
    web = G.plain("strap", (0.015, 0.016, 0.018, 1), 0.8, 0.2, tex=1.6, sheen=0.3)                                                               # its own strap, held by a screw in the board
    for dy in (-9.0, 9.0): braid("strap", [(sx0 + 108, cy + dy * 0.5, hz), (sx0 + 135, cy + dy, z + 6), (sx0 + 165, cy + dy * 0.7, z + 2.6), (sx0 + 196, cy + dy * 0.15, z + 3.0)], 2.4, web)
    b = D.Build(); b.cyl((sx0 + 198, cy, z - 1), (sx0 + 198, cy, z + 9), 3.0, steel); b.cyl((sx0 + 198, cy, z + 8), (sx0 + 198, cy, z + 11.5), 7.0, steel); b.make("screw", "CART")
    for y in (y0 + 24.0, y1 - 20.0): braid("peg", [(x0 - 7, y, top - 55), (x0 - 3.6, y, top - 12), (x0 - 3.4, y, top + 16), (x0 - 4.6, y, top + 25), (x0 - 9, y, top + 30), (x0 - 16, y, top + 28), (x0 - 18, y, top + 21)], 3.6, M("zinc"))
    v, f = E.ico(5, 923, 0.17, 0.9, 1.4); v = v * [33.0, 47.0, 28.0]; v[:, 2] = np.maximum(v[:, 2], -13.0); v += [x1 - 28.0, (y0 + y1) / 2 + 4, top + 4.0 - v[:, 2].min()]; q = D.obj("stone", D.mesh("stone", v * D.MM, f, E.stone_mat(), smooth=60), "CART")
    return np.array([sx0 - 25.0, cy, hz])


@shot
def cart_sand():
    """the printed cart dug in to its axles in dry sand, three bottles of water tied on top, the cord level to a luggage scale"""
    mats = [G.pla("cartdeck", "#3f6f9a", 0.46), G.pla("cartwheel", "#3a3e45", 0.42), G.pla("cartaxle", "#d8a020", 0.42), G.pla("cartpin", "#c9481f", 0.42)]
    cart(mats)
    lamp = E.area("wheel_fill", (0.45, -0.80, 0.30), (0.0, -0.1, 0.06), 0.45, o("fill", 1.6), (1.0, 0.93, 0.85)); only = bpy.data.collections.new("wheels_only"); [only.objects.link(q) for q in bpy.data.collections["CART"].objects if q.name.startswith("wheel")]; lamp.light_linking.receiver_collection = only
    water = clear_mat("water", 1.22, (0.93, 0.98, 0.985, 1), 0.008, (0.86, 0.91, 0.93, 1)); water.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22; pet = pet_mat(); cap = G.plain("cap", "#2a66b8", 0.35, coat=0.1)
    zc = 60.0 + 44.2; centres = [(-44.3, zc), (44.3, zc), (0.0, zc + math.sqrt(88.6 ** 2 - 44.3 ** 2))]
    for i, ((cy, cz), dx) in enumerate(zip(centres, (2.0, -5.0, -1.0))): bottle(np.array([dx - 6.0, cy, cz]), i * 1.9, water, cap, pet)
    string = G.rope("twine", "#e3d6b4"); [tie(t, 60.0, centres, string, -1) for t in TIES]
    line = G.rope("pullcord", "#e8641a"); end = board_scale(50.0)
    braid("eye", [(122.0, 0, 50.0), (115.0, -7.0, 50.0), (106.0, -6.2, 50.0), (106.0, 0, 50.0), (106.0, 6.2, 50.0), (115.0, 7.0, 50.0), (122.0, 0, 50.0)], 1.25, line)
    def knot(p, turn):
        t = np.linspace(0, 6 * math.pi, 90); braid("knot", p + np.stack([(t / (6 * math.pi) - 0.5) * 7, 2.5 * np.cos(t + turn), 2.5 * np.sin(t + turn)], 1), 1.25, line)
    A = np.array([123.0, 0, 50.0]); B = end; u = np.linspace(0, 1, 9)[:, None]; braid("pull", A + u * (B - A), 1.25, line)
    knot(A + [2.0, 0, 0], 0.0); knot(B - [5.0, 0, 0], 1.7)
    braid("tail", [A + [3, -2, 0], A + [8, -9, -3], A + [12, -17, -6]], 1.1, line); braid("tail", [B + [-6, -2, 0], B + [-13, -10, -5], B + [-15, -20, -10]], 1.1, line)
    sd = Sand(); sd.build(); sd.grains()
    E.sun_sky(o("az", 318.0), o("el", 13.0), o("sun", 4.6), o("sky", 0.9))
    c = bpy.context.scene.cycles; c.max_bounces, c.transmission_bounces, c.glossy_bounces = 14, 14, 8
    E.camera(o("cam", (0.82, -1.38, 0.56)), o("tgt", (0.285, 0.0, 0.085)), o("lens", 60.0), o("f", 6.3), focus=o("focus", (0.09, -0.09, 0.09)))


@shot
def cart_sand_tall():
    """the same test upright, for a phone: from behind the cart, the cord leading away to the scale, the cart in the lower third"""
    for k, v in (("cam", "-0.90,-0.67,0.62"), ("tgt", "0.095,0.001,0.289"), ("lens", "43"), ("focus", "0.0,-0.09,0.10")): OPT.setdefault(k, v)
    cart_sand()


def cord_loop(name, pts, mat_, r=1.5):
    """a closed loop of tying cord through the points (mm)"""
    q = np.asarray(pts, float); q = D.resample(np.vstack([q, q[:1]]), 2.0); v, f = D.tube(q, r, 7); return D.obj(name, D.mesh(name, v * 0.001, f, mat_, smooth=60), "BASE")


@shot
def sticks():
    """why the rover does not fall on its nose (docs/rover/LOW_ROPE.md): two sticks ahead of the front wheels, each on a flat shoe (base/cad/parts/stick_shoe.py), the line tight, the rear wheels 3 cm up"""
    import outside2 as O2
    w = World(); t = o("t", w.m.ev["tension40"]); G.rope(col=CORD); w = World(-66.0, 144.5, GZ - O2.LIFT); L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); rv = O2.Rover(); rv.set(np.array([66.0, -144.5, 0.0]), 0.0)
    px, py = 0.066, (O2.MIDY - 144.5) / 1000; front = px + 0.092; f = E.Field(5, near=(0.55, 0.55), step=0.002); f.build(); f.crumbs(52000, R=1.0, smax=0.011, stones=900, straws=600); O2.soft_ground(f, px, py, front, px - 1.1, px + 1.35, step=0.003, clods=14000)
    ax, mid = front * 1000, py * 1000; wb = O2.AXLES[2] - O2.AXLES[0]; th = math.degrees(math.asin(o("lift", 30.0) / wb))      # the rover tips about its front wheels until the rear ones are 3 cm up
    TIP = T((ax, 0, 0)) @ Rot((0, 1, 0), th) @ T((-ax, 0, 0)); tip = lambda q: (np.c_[np.atleast_2d(q), np.ones(len(np.atleast_2d(q)))] @ TIP.T)[:, :3]
    car = bpy.data.objects.new("carrier", None); D.coll("BASE").objects.link(car); car.matrix_basis = D.mat(TIP); L.root.parent = car; rv.root.parent = car
    Z = np.load(os.path.join(HERE, "data", "stick_shoe.npz")); sole_l, sole_w, floor, tilt, chan_l, h1, h2 = [float(a) for a in Z["info"]]
    def grain(name, along):                                            # the grain runs along the stick
        n = G.N(name); p = n.vm("MULTIPLY", n.mm(), along); g = n.remap(n.noise(p, 0.22, 4.0, 0.6), 0.40, 0.62, 0.0, 1.0, smooth=True); return n.finish(n.bsdf(base=n.mix(g, srgb("#c49a62"), srgb("#8b6337")), rough=0.68, spec=0.25, normal=n.bump(g, 0.0002, 1.0)))
    wood, cross = grain("stick_wood", (0.06, 1.0, 1.0)), grain("cross_wood", (1.0, 0.06, 1.0))
    xr = (ax - wb) / 1000; near = lambda x, y: np.clip((x - (xr - 0.16)) / 0.06, 0, 1) * np.clip((0.04 - x) / 0.06, 0, 1) * np.clip((y - (py - 0.50)) / 0.08, 0, 1) * np.clip((py - 0.16 - y) / 0.04, 0, 1)      # beside the rear wheels, towards the camera: flatter and with fewer loose clods, so that the gap under them can be seen
    for nm in ("ground", "ground2", "crumbs", "clods", "clods2", "stones", "straw"):
        ob = bpy.data.objects.get(nm)
        if ob is None: continue
        v = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); k = near(v[:, 0], v[:, 1])
        if nm.startswith("ground"): v[:, 2] -= k * np.clip(v[:, 2] + 0.007, 0, None) * o("flat", 0.85); ob.data.vertices.foreach_set("co", v.ravel())
        else:
            at = ob.data.attributes["scl"]; q = np.empty(len(v), np.float32); at.data.foreach_get("value", q); at.data.foreach_set("value", (q * (1 - 0.7 * k)).astype(np.float32)); v[:, 2] -= k * np.clip(v[:, 2] + 0.006, 0, None) * o("flat", 0.85); ob.data.vertices.foreach_set("co", v.ravel())
        ob.data.update()
    orange = G.pla("shoe_orange", "#ff6a13", 0.42); twine = G.plain("twine", (0.36, 0.27, 0.15, 1), 0.9, 0.15)
    heel = ax + o("reach", 200.0) - sole_l / 2; ys = [mid - o("side", 280.0), mid + o("side", 280.0)]; S_ = T((chan_l, 0, floor + 0.2)) @ Rot((0, 1, 0), tilt) @ T((-chan_l, 0, 0)); back = o("back", 45.0) - heel      # the stick in the shoe's frame; it reaches back to x = 45 in the scene
    axis = lambda x: (S_ @ [x, 0, 11.0, 1])[:3]                       # the middle of the stick at the shoe's x
    zs = []
    for y in ys:
        gx, gy = np.meshgrid(np.linspace(heel, heel + sole_l, 30), np.linspace(y - sole_w / 2, y + sole_w / 2, 24)); h = O2.track_z(f, gx / 1000, gy / 1000, px, py, front) * 1000; z = float(np.median(h)) - o("press", 0.5); zs.append(z)      # pressed a little into the loose soil
        M_ = T((heel, y, z)); me = D.mesh("shoe", Z["v"] * 0.001, Z["f"], orange, smooth=30); D.obj("shoe", me, "BASE", matrix=M_)
        b = D.Build(); b.box((back, -11, 0), (chan_l - 3.0, 11, 22), wood, 1.6, 3); so = b.make("stick", "BASE"); so.matrix_basis = D.mat(M_ @ S_)
        for k, hx in enumerate((h1, h2)):
            top = axis(hx)[2] + 12.5
            for n, dx in enumerate((-4.5, -1.5, 1.5, 4.5)):
                q = [(hx + dx, -19.6, 8.0), (hx + dx, -19.6, top - 6.0), (hx + dx, -12.5, top), (hx + dx, 12.5, top), (hx + dx, 19.6, top - 6.0), (hx + dx, 19.6, 8.0), (hx + dx, 0, 8.0)]; cord_loop(f"tie_shoe{k}{n}", np.array(q) + [heel, y, z], twine)
    zm = float(np.mean(zs)); rail = lambda x: float(np.interp(x, [-268, -88, 92], [110, 86, 110])) - O2.SINK
    for name, x, over, ylash in (("bar_rear", 68.0, rail(68.0 - 66.0), 153.0), ("bar_front", 256.0, 98.0 - O2.SINK, 100.0)):      # two cross sticks on top of the long ones, tied up to the rover
        a = axis(x - heel); zb = zm + a[2] + 11.0; b = D.Build(); b.box((x - 11, ys[0] - 24, zb), (x + 11, ys[1] + 24, zb + 22), cross, 1.6, 3); b.make(name, "BASE")
        top = tip([(x, 0, over)])[0][2] + 6.0
        for s_ in (-1, 1):
            y = mid + s_ * ylash
            for n, dy in enumerate((-5.0, -1.7, 1.7, 5.0)): cord_loop(f"{name}{s_}{n}", [(x - 13, y + dy, zb - 1.5), (x + 13, y + dy, zb - 1.5), (x + 13, y + dy, zb + 23), (x + 8, y + dy, top), (x - 8, y + dy, top), (x - 13, y + dy, zb + 23)], twine)
        for y0 in ys:                                                  # and the two sticks lashed to each other where they cross
            for n, dx in enumerate((-4.0, 0.0, 4.0)): cord_loop(f"x_{name}{int(y0)}{n}", [(x + dx, y0 - 13, zb - 23), (x + dx, y0 + 13, zb - 23), (x + dx, y0 + 13, zb + 24), (x + dx, y0 - 13, zb + 24)], twine)
    q = tip(w.p(w.m.rope(t))[:34]); lip = q[-1]; far = np.array([lip[0] + o("range", 3900.0), lip[1], 2.0]); line = np.vstack([q, lip + (far - lip) * np.linspace(0.004, 1, 400)[:, None]]); line = np.array([a for i, a in enumerate(line) if i == 0 or np.linalg.norm(a - line[i - 1]) > 0.05])
    print("tilt %.1f deg, soles at %s mm, line leaves the rail at %.0f mm over the ground" % (th, np.round(zs, 1), lip[2]))
    meadow2(f, o("clear", 1.45), 1.8); E.sun_sky(o("az", 218.0), o("el", 15.0), o("sun", 4.4), o("sky", 1.0))
    cam = E.camera(o("cam", (0.62, -1.75, 0.14)), o("tgt", (0.16, -0.08, 0.235)), o("lens", 50.0), o("f", 7.0), focus=o("focus", (0.30, -0.35, 0.05))); O2.Line2(cam, px=o("linepx", 3.4), thin=1.0).set(line)


@shot
def sticks_tall():
    """the same for a phone: 1080 x 1920"""
    for k, v in (("cam", "0.50,-2.25,0.22"), ("tgt", "0.072,-0.08,0.36"), ("lens", "54"), ("clear", "2.5")): OPT.setdefault(k, v)
    sticks()


# ------------------------------------------------------------------------------------------------ one hole: the drill point, the pencil, a hole 1 cm deep
HOLE = [(0.008, -0.002), (0.062, 0.008)]                         # the empty hole and the one the second drill stands in (m)
HOLE_R, HOLE_DEEP = 0.0064, 0.0105


def auger(name, X, mat):
    """the printed drill of the dart's left leg (mm; its axis along x, the point at x = 102.6), moved by X"""
    d = np.load(os.path.join(D.REPO, "kedge", "out37", "drill_leg_L_auger.npz")); v, f = D.weld(d["v"].astype(float), d["f"]); v = v @ X[:3, :3].T + X[:3, 3]
    q = D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=35), "DART"); q["print_up"] = [float(x) for x in X[:3, :3] @ [1.0, 0, 0]]; q["dirt"] = 0.10; q["dirt_z"] = 0.0; return q


@shot
def one_hole():
    """the point of one drill over the soil of a lawn, beside it a pencil and a hole 1 cm deep; a second drill stands in such a hole"""
    f = E.Field(int(o("seed", 3)), near=(0.22, 0.16), step=0.0006, rough=0.35, flat=[(-0.135, 0.105, -0.05, 0.035, 0.0, 0.035)]); f.build(far=40.0)
    g_ = bpy.data.objects["ground"]; n = len(g_.data.vertices); v = np.empty(n * 3, np.float32); g_.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); wet = np.empty(n, np.float32); g_.data.attributes["moist"].data.foreach_get("value", wet)
    for x, y in HOLE:                                                                                  # pushed in with the pencil: straight walls, a round floor, darker inside
        d = np.hypot(v[:, 0] - x, v[:, 1] - y); u = np.clip((HOLE_R * 1.12 - d) / 0.0016, 0, 1); z0 = float(f.z(x + HOLE_R * 1.6, y)); v[:, 2] = np.where(u > 0, np.minimum(v[:, 2], z0 - HOLE_DEEP * u), v[:, 2]); wet = np.maximum(wet, u.astype(np.float32))
    g_.data.vertices.foreach_set("co", v.ravel()); g_.data.attributes["moist"].data.foreach_set("value", wet); g_.data.update()
    f.crumbs(42000, R=0.34, smin=0.0005, smax=0.0036, p=3.0, clear=[(-0.125, -0.012, -0.015, 0.015), (-0.052, 0.110, -0.047, -0.017)], stones=60, straws=260)
    def empty(name, keep_out):                                                                        # nothing lies in the holes
        q = bpy.data.objects.get(name)
        if not q: return
        for v in q.data.vertices:
            for x, y in HOLE:
                if math.hypot(v.co.x - x, v.co.y - y) < keep_out: v.co.z -= 1.0
    empty("crumbs", HOLE_R + 0.0022); empty("stones", HOLE_R + 0.008); empty("straw", HOLE_R + 0.016)
    r = np.random.default_rng(8); sm = E.soil_mat("crumbr", True); src = []
    for i in range(8): v, g = E.ico(3, 610 + i, 0.24, 0.72); src.append(D.obj("r", D.mesh("r", v, g, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
    k = 170; P = []                                                                                    # the little rim of soil that came out of each hole
    for x, y in HOLE:
        a = r.uniform(0, 6.283, k); d = HOLE_R + 0.0012 + np.abs(r.normal(0, 0.0024, k)); P.append(np.c_[x + d * np.cos(a), y + d * np.sin(a)])
    P = np.vstack(P); sz = 0.0004 + 0.0012 * r.random(len(P)) ** 3; E.scatter("rim", src, np.c_[P, f.z(P[:, 0], P[:, 1]) + sz * 0.2], r.uniform(0, 6.283, (len(P), 3)), sz, r.integers(0, 8, len(P)))
    def lawn(x, y):
        q = np.hypot(x / 0.15, (y + 0.004) / 0.072); return np.clip((q - 1.0 + 0.30 * f._s(f.a2, x * 25, y * 25, 0.02)) / 0.22, 0, 1)
    f.grass(2600, (-0.55, 0.55, -0.42, 0.6), lawn, 0.022, 30, 31, "lawn", 0.6, 1.25, 0.011, 0.0017); f.grass(5200, (-1.6, 1.6, 0.55, 2.2), lambda x, y: 0.9 + 0 * x, 0.028, 24, 32, "lawn_far", 0.7, 1.3, 0.03, 0.0026)
    f.grass(170, (-0.15, 0.15, -0.07, 0.065), lambda x, y: np.where((np.abs(y + 0.008) > 0.042) | (x > 0.115), 0.5, 0.04), 0.013, 6, 33, "lawn_thin", 0.5, 1.1, 0.004, 0.0013); E.far_grass(2.1)
    mat = G.pla("drill", "#ff6a13", 0.34)
    auger("drill_lying", T((-118.0, 1.0, 9.0)) @ Rot((0, 0, 1), o("lie", -3.0)) @ T((-8.7, 0, 0)), mat)
    tip = np.array([HOLE[1][0] * 1000, HOLE[1][1] * 1000, -9.0]); auger("drill_standing", T(tip) @ Rot((0, 1, 0), o("lean", -5.0)) @ Rot((0, 1, 0), 90.0) @ Rot((1, 0, 0), o("spin", 40.0)) @ T((-102.63, 0, 0)), mat)
    paint = G.plain("pencil", "#e2b020", 0.28, coat=0.5); wood = G.plain("pencilwood", "#d2a875", 0.6, tex=1.2); lead = G.plain("graphite", (0.06, 0.062, 0.066, 1), 0.3, metal_=0.8)
    parts = [lathe("pencil", [0, 0.6, 128], [3.6, 4.0, 4.0], paint, np.zeros(3), seg=6), lathe("sharpened", [127.0, 129.0, 141.5], [3.45, 3.5, 1.15], wood, np.zeros(3), seg=60, wob=lambda xs, a, rr: rr + 0.12 * np.sin(6 * a) * (xs < 130)), lathe("point", [141.4, 146.6], [1.16, 0.18], lead, np.zeros(3), seg=40)]
    for q in parts: q.location = (o("px", -0.044), o("py", -0.036), float(f.z(0.02, -0.031)) + 0.0047); q.rotation_euler = (0, 0, math.radians(o("pa", 8.0)))
    E.sun_sky(o("az", 232.0), o("el", 24.0), o("sun", 4.4), o("sky", 1.0)); E.camera(o("cam", (-0.012, -0.44, 0.335)), o("tgt", (-0.012, 0.0, 0.022)), o("lens", 80.0), o("f", 10.0), focus=o("focus", (0.0, -0.008, 0.012)))


# ------------------------------------------------------------------------------------------------ the small sharp scoop in a round tin of salt on the kitchen table
SCOOP_M = np.array([[-0.241922, 0.0, 0.970296, 29.033503], [0.0, -1.0, 0.0, 128.0], [0.970296, 0.0, 0.241922, -115.516968], [0, 0, 0, 1]])      # the print file -> the scoop's own frame (nose +x, eye at 63.5, 0, 31.1)


def beech(name, a="#b98a55", b="#d8ad78", c="#e8c596"):
    n = N(name); p = n.mm(); q = n.sep(p); w = n.comb(n.mul(q[0], 0.035), n.add(q[1], n.mul(n.noise(p, 0.02, 3.0, 0.6), 22.0)), q[2]); g = n.noise(w, 0.3, 4.0, 0.62)
    col = n.ramp(g, [(0.36, srgb(a)), (0.52, srgb(b)), (0.66, srgb(c))]); return n.finish(n.bsdf(base=col, rough=0.52, spec=0.35, normal=n.bump(n.noise(p, 1.6, 3.0, 0.7), 0.00012, 0.7, n.bevel(0.0012))))


def table_salt(name, grain=False):
    """white, a little light goes into it; single grains catch the sun"""
    n = N(name); p = n.mm(); f = n.noise(p, 1.4, 3.0, 0.7); base = n.mix(f, srgb("#f4f3ef"), srgb("#fdfcf9"))
    rough = n.add(0.015, n.mul(n.math("POWER", n.rnd(), 0.35), 0.55)) if grain else 0.5
    return n.finish(n.bsdf(base=base, rough=rough, spec=0.8, coat=0.6 if grain else 0.0, coat_rough=0.03, sss=0.25, emit=(1.0, 0.98, 0.95, 1), emit_s=0.015, normal=None if grain else n.bump(n.noise(p, 2.2, 2.0, 0.6), 0.0005, 1.0)))


def flat_spoon(at, ang, mat):
    """a flat wooden spatula lying on the table (mm)"""
    half = [(-128, 0), (-126, 6.5), (-118, 9), (-60, 7.5), (-5, 8.5), (12, 15), (30, 27), (52, 30), (88, 29), (96, 24), (98, 12), (98, 0)]
    pts = half + [(x, -y) for x, y in half[::-1][1:-1]]; pts = D.smooth_path(np.array([[x, y, 0] for x, y in pts + pts[:1]], float), 5)[:-1, :2]
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); P = pts @ np.array([[c, s_], [-s_, c]]); mid = P.mean(0)
    R_ = lambda k, z: np.c_[mid + (P - mid) * k + at, np.full(len(P), z)]
    return loft("wood_spoon", [R_(0.975, 0.2), R_(1.0, 1.4), R_(1.0, 4.4), R_(0.975, 5.6)], mat, cap0=True, cap1=True, smooth=40)


@shot
def scoop_salt():
    """the small sharp scoop half dug into salt in a round tin; its thin cord goes over the rim to a paper cup of coins"""
    mm = D.MM; rng = np.random.default_rng(int(o("seed", 5))); R0, RIM, SALT = 90.0, 72.0, 60.0; XE = 93.6
    # the table ends just beyond the tin, the room behind it
    b = D.Build(); b.box((-900, -620, -28), (XE, 520, 0), wood_mat(), 2.0, 3); b.make("table", "ENV")
    b = D.Build(); b.box((-3000, -2500, -760), (2500, 2500, -740), G.plain("floor_k", "#5a4636", 0.6), 0.0); b.box((-3000, 1000, -760), (2500, 1040, 1700), G.plain("wall_k", "#d6c6aa", 0.85, 0.2), 0.0)                  # no wall on the sun's side: it would shut the sun out
    for y in (-520, 440): b.box((-60, y - 25, -740), (-10, y + 25, -28), G.plain("leg_k", "#6e4526", 0.45), 4.0)
    b.make("room", "ENV")
    # the tin: pressed bright metal, a rolled rim, a few faint ribs
    tin = G.metal("cantin", (0.66, 0.66, 0.67, 1), 0.3, 0.7, (0, 0, 1), dirt=False); C = lambda r, z: circle((0, 0), r, z, 180)
    wall = [C(R0 - 8, 1.4), C(R0 - 1.6, 2.2), C(R0, 5)] + [C(R0 + d, z) for z, d in ((17, 0), (19, -0.7), (21, 0), (27, 0), (29, -0.7), (31, 0), (RIM - 2.5, 0))] + [C(R0 - 0.7, RIM - 2.5), C(R0 - 0.7, 4), C(R0 - 3, 2.6), C(R0 - 9, 2.0)]
    loft("tin", wall, tin, cap0=True, cap1=True, smooth=60)
    loft("tin_rim", [C(R0 + 0.3 + 2.0 * math.cos(a), RIM - 1.6 + 2.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], tin, loop=True, smooth=80)
    # the scoop: nose down, half under
    a = np.fromfile(os.path.join(D.REPO, "docs/next_version/scoop_edge/small_scoop_sharp.stl"), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84); v, i = np.unique(a["v"].reshape(-1, 3).round(4), axis=0, return_inverse=True)
    X = T((o("sx", -16.0), 0.0, o("sz", 56.0))) @ Rot((0, 0, 1), o("yaw", -7.0)) @ Rot((0, 1, 0), o("pitch", 15.0)) @ T((-30.0, 0, 0))
    L = v.astype(float) @ SCOOP_M[:3, :3].T + SCOOP_M[:3, 3]; V = L @ X[:3, :3].T + X[:3, 3]
    q = D.obj("scoop", D.mesh("scoop", V * mm, i.reshape(-1, 3), G.pla("scoop", "#ff6a13", 0.38), smooth=30), "ENV"); q["print_up"] = [float(x) for x in X[:3, :3] @ SCOOP_M[:3, :3] @ [0.0, 0, 1]]
    eye = (X @ [63.5, 0.0, 31.1, 1.0])[:3]; yaw = math.radians(o("yaw", -7.0)); u_ = np.array([math.cos(yaw), math.sin(yaw)])
    # salt: smoothed with the spoon, then the scoop dragged a little way through it
    f = E.Field(4); wave = E.fft_noise(1024, 1024, 0.0005, 2.4, 0.008, 0.08, 19); fine = E.fft_noise(1024, 1024, 0.0005, 1.4, 0.0012, 0.006, 20)
    sc = np.array([o("sx", -16.0), 0.0])
    def zs(x, y):
        u = (x - sc[0]) * u_[0] + (y - sc[1]) * u_[1]; w = -(x - sc[0]) * u_[1] + (y - sc[1]) * u_[0]; lump = f._s(fine, x * mm, y * mm, 0.0005)
        stroke = 0.35 * np.sin((x * 0.42 + y * 0.91) / 3.1 + 2.0 * f._s(wave, x * mm * 0.5, y * mm * 0.5, 0.0005)) * np.clip(np.sin((x * 0.91 - y * 0.42) / 27.0) * 2, 0, 1)
        z = SALT + 0.8 * f._s(wave, x * mm, y * mm, 0.0005) + 0.22 * lump + stroke
        behind = np.clip((-u - 12) / 8, 0, 1) * np.clip((u + 66) / 18, 0, 1)                                  # the furrow where it came from, with a low ridge on both sides
        z += behind * (-4.6 * np.exp(-(w / 17.0) ** 4) + 2.6 * np.exp(-((np.abs(w) - 24) / 5.0) ** 2)) * (1 + 0.18 * lump)
        z += 5.5 * np.exp(-((u - 17) / 9.0) ** 2 - (w / 17.0) ** 2) * (1 + 0.2 * lump) + 2.0 * np.exp(-((u + 2) / 16.0) ** 2 - ((np.abs(w) - 23) / 5.0) ** 2)      # pushed up before the nose and along the sides
        return z + 1.2 * np.clip((np.hypot(x, y) - (R0 - 10)) / 9, 0, 1)
    nr, na = 260, 720; rr_ = (R0 - 0.9) * np.linspace(0, 1, nr)[1:, None]; aa = np.linspace(0, 2 * math.pi, na, endpoint=False)[None]; gx, gy = rr_ * np.cos(aa), rr_ * np.sin(aa); V2 = np.r_[[[0, 0, float(zs(np.float64(0), np.float64(0)))]], np.c_[gx.ravel(), gy.ravel(), zs(gx, gy).ravel()]]
    n0 = np.arange(na); F = [[0, 1 + k, 1 + (k + 1) % na] for k in n0]; i_ = np.arange(nr - 2)[:, None] * na + 1; F += np.stack([i_ + n0, i_ + na + n0, i_ + na + (n0 + 1) % na, i_ + (n0 + 1) % na], -1).reshape(-1, 4).tolist()
    D.obj("salt", D.mesh("salt", V2 * mm, F, table_salt("salt_w"), smooth=60), "ENV")
    gm = table_salt("salt_wg", True)
    k = 120000; th, rad = rng.uniform(0, 6.283, k), (R0 - 1.2) * np.sqrt(rng.random(k)); px, py = rad * np.cos(th), rad * np.sin(th); grains("in_tin", np.c_[px, py, zs(px, py) + 0.15], gm, size=(0.45, 0.9), seed=2)
    k = 4200; px, py = rng.normal(sc[0] + 6, 24, k), rng.normal(0, 22, k); ok = np.hypot(px, py) < R0 - 3; px, py = px[ok], py[ok]; grains("crystals", np.c_[px, py, zs(px, py) + 0.35], gm, size=(0.8, 1.5), seed=6)
    top = L[:, 2] < 0.3; B_ = L[top]; k = 420; u = rng.uniform(8, 36, k); w = rng.uniform(-1, 1, k) * 20 * (1 - u / 44); P3 = np.c_[u, w, np.full(k, 0.35)] @ X[:3, :3].T + X[:3, 3]; grains("on_blade", P3, gm, size=(0.35, 0.75), seed=8, bev=0.02)
    rimk = 260; th = rng.uniform(0, 6.283, rimk); grains("on_table", np.c_[np.r_[rng.normal(-55, 20, rimk)], np.r_[rng.normal(-118, 12, rimk)], np.full(rimk, 0.25)], gm, size=(0.35, 0.75), seed=9, bev=0.02)
    # the cord: from the eye over the rim and down to the cup
    th_ = G.plain("thread", "#2b5fb0", 0.55, 0.35, bev=0.0)
    end = np.array([XE + 1.2, eye[1] * 0.2 + (eye[1] + (R0 - eye[0]) * u_[1] / u_[0]) * 0.8]); over = [(R0 + 0.3 - 0.8, end[1], RIM + 1.2), (R0 + 0.8, end[1], RIM + 1.5), (R0 + 2.4, end[1], RIM + 0.2), (XE + 1.0, end[1], RIM - 6)]
    apex = np.array([XE + 1.2, end[1], -22.0]); cord("cord", np.array([eye, *over, apex]), 0.62, th_)
    b = D.Build(); b.ball(eye, 1.25, th_); b.ball(apex, 1.3, th_); b.make("knots", "ENV")
    cc = np.array([apex[0], apex[1]]); top_, bot, rt, rb = -56.0, -142.0, 36.0, 25.0; paper = G.plain("paper", "#ece5d6", 0.78, 0.25, tex=1.0); rz = lambda z: rb + (rt - rb) * (z - bot) / (top_ - bot)
    loft("cup", [circle(cc, rz(z) + dr, z) for z, dr in ((bot + 2, -2.5), (bot + 3, -0.7), (top_, -0.7), (top_, 0.0), (bot, 0.0), (bot, -2.5))], paper, cap0=True, smooth=40)
    loft("lip", [circle(cc, rt + 0.2 + 1.5 * math.cos(a_), top_ + 1.5 * math.sin(a_)) for a_ in np.linspace(0, 2 * math.pi, 10, endpoint=False)], paper, loop=True, smooth=80)
    for s_ in (-1, 1): hole = np.array([cc[0], cc[1] + s_ * (rz(top_ - 7) + 0.5), top_ - 7]); cord("bail", np.array([apex, hole, hole - [0, s_ * 2.8, 1.6]]), 0.55, th_)
    coins = [G.metal(n_, c_, 0.36, 0.8, (0, 0, 0), bev=0.0, scale=0.4) for n_, c_ in (("coin_brass", (0.80, 0.60, 0.28, 1)), ("coin_nickel", (0.62, 0.63, 0.64, 1)), ("coin_copper", (0.70, 0.40, 0.25, 1)))]
    for layer in range(17):
        z = top_ - 45.0 + 2.45 * layer; room = rz(z) - 1.4; laid = []
        for _ in range(400):
            r_ = rng.uniform(8.0, 11.5); rad = math.sqrt(rng.random()) * max(room - r_, 0.0); a_ = rng.uniform(0, 6.283); q_ = np.array([cc[0] + rad * math.cos(a_), cc[1] + rad * math.sin(a_)])
            if any(np.linalg.norm(q_ - p_) < r_ + s2 for p_, s2 in laid): continue
            laid.append((q_, r_)); c_ = np.array([q_[0], q_[1], z + rng.uniform(0, 0.25)]); tx, ty = rng.normal(0, 0.012 if layer < 16 else 0.10, 2)
            Q = Rot((1, 0, 0), math.degrees(tx))[:3, :3] @ Rot((0, 1, 0), math.degrees(ty))[:3, :3]; mt = coins[rng.integers(0, 3)]; seg = 64
            rings = [circle((0, 0), r_ * k_, h) for k_, h in ((0.97, 0.0), (1.0, 0.25), (1.0, 1.75), (0.97, 2.0), (0.88, 2.0), (0.86, 1.72), (0.45, 1.72), (0.02, 1.76))]
            loft("coin", [v_ @ Q.T + c_ for v_ in rings], mt, cap0=True, cap1=True, smooth=28)
    # the spatula beside the tin
    flat_spoon(np.array(o("spoon", (-52.0, -128.0))), o("spa", 9.0), beech("beech"))
    # light: the morning sun through a window with a cross bar, warm; the room fills the shadows
    az, el = math.radians(o("az", 196.0)), math.radians(o("el", 29.0)); d_ = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)]); sx_ = np.array([-math.sin(az), math.cos(az), 0]); sy_ = np.cross(d_, sx_); c_ = d_ * 1500 + [0, 0, 30]
    blk = G.plain("blind", (0.0, 0.0, 0.0, 1), 1.0, 0.0)
    def bar(u0, u1, v0, v1):
        P = [c_ + sx_ * u + sy_ * v for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; q = D.obj("winbar", D.mesh("winbar", np.array(P) * mm, [[0, 1, 2, 3]], blk, smooth=0), "ENV"); q.visible_camera = False; q.visible_glossy = False; q.visible_diffuse = False
    for r_ in ((-900, -230, -600, 600), (250, 900, -600, 600), (-230, 250, 215, 600), (-230, 250, -600, -250), (108, 134, -250, 215), (-230, 250, 96, 120)): bar(*r_)                          # the two inner bars throw their shadows across the table, clear of the salt
    E.world((0.42, 0.40, 0.37), o("sky", 0.8))
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = o("sun", 4.2); sun.angle = math.radians(1.2); sun.color = (1.0, 0.84, 0.64); so = bpy.data.objects.new("sun", sun); bpy.context.scene.collection.objects.link(so); so.rotation_mode = "QUATERNION"; so.rotation_quaternion = (-Vector(d_)).to_track_quat("-Z", "Y")
    E.area("pane", (-0.75, 0.25, 0.42), (0.0, 0.0, 0.03), (0.45, 0.55), o("key", 1.4), (0.90, 0.94, 1.0)); E.area("fill", (0.55, -0.55, 0.30), (0.0, 0.0, 0.0), 0.6, o("fill", 0.8), (1.0, 0.92, 0.82))
    E.camera(o("cam", (0.335, -0.50, 0.415)), o("tgt", (0.022, -0.012, -0.010)), o("lens", 54.0), o("f", 6.3), focus=o("focus", (-0.005, -0.012, 0.064)))


@shot
def scoop_salt_tall():
    """the same upright, for a phone: from further along the cord, the tin above, the cup below, the spoon in front"""
    for k, v in (("cam", "0.46,-0.36,0.43"), ("tgt", "0.035,-0.012,-0.008"), ("lens", "58"), ("spoon", "4,-136"), ("spa", "38")): OPT.setdefault(k, v)
    scoop_salt()


def main():
    a = sys.argv[1:]
    if a[0] == "list": print(*SHOTS); return
    name, out, w, h, spp = a[0], a[1], int(a[2]), int(a[3]), int(a[4]); t0 = time.time()
    for q in a[5:]:
        if "=" in q: k, v = q.split("=", 1); OPT[k] = v
    G.OPT["layers"] = float(OPT.get("layers", 1.0)); G.OPT["bevel_samples"] = int(OPT.get("bs", 4)); R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", 2)), exposure=float(OPT.get("ev", EV.get(name, 0.0))), noise=float(OPT.get("noise", 0.015)), transparent="cut" in OPT); SHOTS[name](); bpy.context.scene.cycles.use_light_tree = 'sun' not in bpy.data.objects; print("built in %.0f s" % (time.time() - t0), flush=True)
    if "border" in OPT:
        b = [float(x) for x in OPT["border"].split(",")]; r = bpy.context.scene.render; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b
    if "save" in OPT: bpy.ops.wm.save_as_mainfile(filepath=OPT["save"])
    for i, v in enumerate(OPT.get("variants", "").split(";")):                                       # variants=az,el;az,el  tries of the sun without building again
        if v:
            a_, e_ = [float(x) for x in v.split(",")]; su = bpy.data.objects.get("sun"); e = math.radians(e_); d_ = Vector((math.cos(math.radians(a_)) * math.cos(e), math.sin(math.radians(a_)) * math.cos(e), math.sin(e))); su.rotation_quaternion = (-d_).to_track_quat("-Z", "Y")
            for n in bpy.context.scene.world.node_tree.nodes:
                if n.type == "TEX_SKY": n.sun_elevation = e; n.sun_rotation = math.radians(90 - a_)
        R.render(out if not v else out.replace(".png", f"_{i}.png"))


if __name__ == "__main__": main()
