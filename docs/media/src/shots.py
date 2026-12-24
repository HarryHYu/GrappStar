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
EV = dict(hero=0.9, hero_tall=0.9, drills=0.9, launcher=0.5, launcher_tall=0.5, launcher_motor=0.5, winch=0.5, flight=0.6, dart_exploded=0.05, dart_cut=0.35, dart_cutout=0.2, launcher_cutout=0.1, rover_hero=0.6, rover_shot=0.6, cart_sand=0.0, cart_sand_tall=0.0, drill_macro=0.8, launcher_night=0.3, sticks=0.8, sticks_tall=0.8, table_test=0.0, table_test_tall=0.0, sand_trench=0.3, sand_trench_tall=0.3, garden_evening=0.0, garden_evening_tall=0.0, drill_tip=1.2, drill_tip_tall=1.2, gear_disc=0.0, gear_disc_tall=0.0, hero_settled=0.9, hero_settled_tall=0.9)      # exposure in stops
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


def grains(name, pts, mat_, size=(0.28, 0.6), seed=1):
    """salt grains: small cubes with broken corners; pts in mm"""
    r = np.random.default_rng(seed); src = []
    for i in range(6):
        b = D.Build(); b.box((-0.5, -0.5, -0.5), (0.5, 0.5, 0.5), mat_, 0.12 + 0.02 * i, 1); o_ = b.make("gr", "ENV"); o_.data.transform(Matrix.Diagonal((1.0, 0.75 + 0.05 * i, 0.65 + 0.06 * i, 1.0))); src.append(o_)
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


# ------------------------------------------------------------------------------------------------ the opened wiper motor on the bench
@shot
def gear_disc():
    """the white wheel and the black disc: the opened wiper motor with the printed check sheet on its rim, the two steel pins of the white wheel, the disc that goes on it, a small screwdriver.
    Frame: cad/parts/motor.py M (z = 0 on the gearbox rim). The motor's sizes are the guesses from photos (spec/params.py MOTOR); the wheel's teeth are only drawn here"""
    mm = D.MM; Z = np.load(os.path.join(DATA, "base_mesh.npz")); RIM_C = np.array([-2.8, -1.5]); FLOOR = -38.5; CAN = math.radians(-117.1); u = np.array([math.cos(CAN), math.sin(CAN)])
    def mesh_(name, key, m, shift=(0, 0, 0), up=(0, 0, 1), smooth=30):
        v = Z[key + "|v"].astype(float) + shift; o_ = D.obj(name, D.mesh(name, v * mm, Z[key + "|f"].astype(np.int64), m, smooth=smooth), "ENV"); o_["print_up"] = up; o_["dirt"] = 0.0; o_["dirt_z"] = -1.0; return o_
    # bench
    b = D.Build(); b.box((-420, -520, FLOOR - 30), (520, 380, FLOOR), wood_mat(), 3.0, 3); b.make("bench", "ENV")
    b = D.Build(); b.box((-3000, -900, -800), (2500, -860, 900), G.plain("wall_k", "#cdbb9f", 0.85, 0.2), 0.0); b.make("wall", "ENV")
    # gearbox with its can; a boss under the gearbox rests on the bench
    cast = G.metal("cast_m", (0.27, 0.28, 0.30, 1), 0.42, 2.0, (0, 0, 0), bev=0.0009, scale=0.12, dirt=False); can = G.metal("can_m", (0.34, 0.36, 0.38, 1), 0.34, 0.8, (0, 0, 1), bev=0.0008, scale=0.5, dirt=False)
    v = Z["motor_gearbox|v"].astype(float); f = Z["motor_gearbox|f"].astype(np.int64); along = (v[f].mean(1)[:, :2] - RIM_C) @ u; D.obj("gearbox", D.mesh("gearbox", v * mm, f, [cast, can], (along > 40.0).astype(np.int32), smooth=35), "ENV")
    b = D.Build(); b.cyl((RIM_C[0], RIM_C[1], FLOOR), (RIM_C[0], RIM_C[1], -23.9), 20.0, cast, seg=64); b.make("boss", "ENV")
    # the white wheel: nylon, teeth set a little slanting as on a worm wheel
    nylon = G.plain("nylon_w", (0.82, 0.81, 0.74, 1), 0.33, 0.5, bev=0.0003, tex=0.25); N_T, k = 44, 44 * 12
    a = np.linspace(0, 2 * math.pi, k, endpoint=False); ph = (np.arange(k) % 12) / 12.0; rt = 25.3 + 2.2 * np.clip(1.6 - 3.6 * np.abs(ph - 0.5), 0, 1)
    ring = lambda r, z, tw=0.0: np.c_[r * np.cos(a + tw), r * np.sin(a + tw), np.full(k, z)]; R = lambda q: np.full(k, q)
    loft("wheel", [ring(R(3.1), -19.0), ring(rt - 0.5, -19.0), ring(rt, -18.4), ring(rt, -13.0, 0.022), ring(rt, -7.6, 0.044), ring(rt - 0.5, -7.0, 0.049), ring(R(23.6), -7.0), ring(R(23.0), -8.2), ring(R(19.6), -8.2), ring(R(19.0), -7.0), ring(R(5.2), -7.0), ring(R(4.6), -6.3), ring(R(3.1), -6.3)], nylon, loop=True, smooth=35)
    steel = G.metal("pin_s", (0.72, 0.72, 0.74, 1), 0.2, 0.6, (0, 0, 1), bev=0.0004, scale=0.5, dirt=False)
    mesh_("centre_pin", "motor_wheel_pin", steel)
    b = D.Build(); b.cyl((13.7, 0, -7.2), (13.7, 0, 1.0), 2.75, steel, seg=40); b.cyl((13.7, 0, 1.0), (13.7, 0, 1.6), 2.75, steel, r2=2.15, seg=40); b.cyl((13.7, 0, -7.0), (13.7, 0, -6.2), 4.3, steel, seg=40); b.make("crank_pin", "ENV")
    # the printed check sheet on the rim: outline of the cover, a hole 1 mm wider than the wheel, the ear holes, the notch towards the can
    ears = [(-40.0, -3.1), (23.1, -28.3), (5.6, 34.8)]; th = np.linspace(0, 2 * math.pi, 240, endpoint=False); rr = np.linspace(20, 52, 1600); px, py = rr[None] * np.cos(th)[:, None], rr[None] * np.sin(th)[:, None]
    inside = (np.hypot(px, py) < 37.5) | (np.hypot(px - RIM_C[0], py - RIM_C[1]) < 35.7)
    for ex, ey in ears:
        q = np.clip((px * ex + py * ey) / (ex * ex + ey * ey), 0, 1); inside |= np.hypot(px - q * ex, py - q * ey) < 8.0
    rad = rr[inside.shape[1] - 1 - np.argmax(inside[:, ::-1], axis=1)]
    for _ in range(3): rad = (np.roll(rad, 1) + 2 * rad + np.roll(rad, -1)) / 4
    out = lambda z, d: np.c_[(rad - d) * np.cos(th), (rad - d) * np.sin(th), np.full(240, z)]; hole = lambda z, d: np.c_[(28.5 + d) * np.cos(th), (28.5 + d) * np.sin(th), np.full(240, z)]
    card = loft("sheet", [hole(0.05, 0.0), out(0.05, 0.3), out(0.35, 0.0), out(1.35, 0.0), out(1.65, 0.3), hole(1.65, 0.3), hole(1.35, 0.0), hole(0.35, 0.0)], G.pla("sheet_white", "#e6e4de", 0.42), loop=True, smooth=0); card["print_up"] = (0.0, 0.0, 1.0)
    for n_, (cx, cy, r_) in enumerate([(x, y, 1.9) for x, y in ears] + [(38.0 * u[0], 38.0 * u[1], 3.0)]):
        b = D.Build(); b.cyl((cx, cy, -3), (cx, cy, 5), r_, G.pla("sheet_white", "#e6e4de", 0.42), seg=40); c_ = b.make("hole%d" % n_, "ENV"); c_.hide_render = True
        md = card.modifiers.new("h%d" % n_, "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = c_; md.solver = "EXACT"
    # the black disc beside it, dogs up, as it comes off the printer
    at = o("disc", (42.0, 62.0)); d_ = mesh_("disc", "motor_disc", G.ppacf(), (at[0], at[1], FLOOR + 7.0))
    # a small screwdriver: its handle and its tip lie on the bench
    p0 = np.array([*o("driver", (80.0, 6.0)), FLOOR + 7.6]); ang = math.radians(o("driver_a", 100.0)); w = np.array([math.cos(ang), math.sin(ang), 0]); grip = G.plain("grip", "#1d5a8c", 0.32, 0.5, coat=0.4); blk = M("black")
    tip = p0 + w * 128.0; tip[2] = FLOOR + 1.8; e = p0 + w * 58.0; dz = lambda s_: p0 + w * s_ + [0, 0, (tip[2] - p0[2]) * s_ / 128.0]
    b = D.Build(); b.cyl(dz(0), dz(4), 6.0, grip, r2=7.6, seg=8); b.cyl(dz(4), dz(36), 7.6, grip, seg=8); b.cyl(dz(36), dz(46), 7.6, blk, r2=5.2, seg=32); b.cyl(dz(46), dz(56), 5.2, grip, seg=32); b.cyl(dz(56), dz(120), 2.2, steel, seg=24); b.cyl(dz(120), dz(128), 2.2, steel, r2=1.0, seg=8); b.make("driver", "ENV")
    # soft window light from the side
    E.world((0.20, 0.165, 0.13), 1.0)
    E.area("window", (-0.55, 0.45, 0.42), (0.0, 0.0, -0.02), (0.5, 0.65), o("key", 9.0), (1.0, 0.90, 0.75))
    E.area("glint", (0.30, -0.55, 0.40), (0.0, 0.0, 0.0), 0.12, o("glint", 2.5), (0.9, 0.94, 1.0))
    E.area("fill", (0.60, 0.40, 0.25), (0.0, 0.0, -0.02), 0.7, o("fill", 1.4), (0.85, 0.90, 1.0))
    E.area("room", (0.0, 0.0, 1.2), (0.0, -0.3, 0.0), 1.2, o("room", 5.0), (1.0, 0.93, 0.83))
    tg = np.array(o("tgt", (0.018, -0.008, -0.022))); az, el, dist = math.radians(o("az", 18.0)), math.radians(o("el", 50.0)), o("dist", 0.61)
    E.camera(tuple(tg + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])), tuple(tg), o("lens", 72.0), o("f", 8.0), focus=o("focus", (0.014, 0.0, -0.004)))


@shot
def gear_disc_tall():
    """the same bench upright: the motor above, the disc and the screwdriver below"""
    for k, v in (("az", "88"), ("disc", "24,66"), ("driver", "68,104"), ("driver_a", "184"), ("tgt", "-0.006,-0.014,-0.022"), ("dist", "0.70"), ("el", "52")): OPT.setdefault(k, v)
    gear_disc()


@shot
def hero_settled():
    """the hero's honest twin: the same dart, light and camera on settled garden soil with short grass. Both drills only 15 mm in along themselves (the film r_two_grounds, right half,
    calculates 11 mm in settled loam), arms on their stops, the dart on the edge of its nose with the tail up on the line"""
    import outside2 as O2
    from twogrounds import lean, STOP
    G.rope(col=CORD); w, d, X, j, t = anchored(); deep = o("deep", 15.0); phi = lean(STOP, deep / 1000.0); c_, q_ = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    M0 = np.array([[-c_, 0, q_, 0], [0, -1, 0, 0], [q_, 0, c_, 0], [0, 0, 0, 1.0]]); M0[:3, 3] = -(M0 @ [22.0, 0, -21.0, 0])[:3]; edge = X @ [22.0, 0, -21.0, 1]; yaw = math.degrees(math.atan2(X[1, 0], X[0, 0])) - 180.0
    X2 = T((edge[0], edge[1], 0.0)) @ Rot((0, 0, 1), yaw) @ M0; d.pose(leg=j["dart_leg"], podL=STOP, podR=STOP, augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=X2)
    tips = [drill_line(d, X2, s_, STOP)[1] for s_ in "LR"]; en = entry(d, X2, STOP); print("tail up", round(phi, 1), "tips", [np.round(q, 1).tolist() for q in tips])
    mid = (X2 @ [90.0, 0, 0, 1])[:2] / 1000.0; along = X2[:2, 0] / np.linalg.norm(X2[:2, 0])
    def off(x, y):                                                                                  # distance from the dart's middle line (m)
        u = np.clip((x - mid[0]) * along[0] + (y - mid[1]) * along[1], -0.085, 0.085); return np.hypot(x - mid[0] - u * along[0], y - mid[1] - u * along[1])
    f = E.Field(8, near=(0.5, 0.42), rough=0.30, heaps=[(q[0], q[1], 0.011, o("heap", 0.0024)) for q in en], flat=[(-0.085, 0.07, -0.018, 0.018, -0.0004, 0.035)]); f.build()
    f.crumbs(int(o("crumbs", 62000)), R=0.62, smin=0.0006, smax=0.0037, clear=[(-0.08, 0.07, -0.016, 0.016)], stones=260, straws=520)
    r = np.random.default_rng(12); sm = E.soil_mat("crumb5", True); n = int(o("loose", 170.0)); pts, sz = [], []                  # a little loose earth round the points
    for q in en:
        th = r.uniform(0, 6.283, n); rad = 0.0035 + 0.011 * r.random(n) ** 1.7; k = 0.0005 + 0.0021 * r.random(n) ** 3; x, y = q[0] + rad * np.cos(th), q[1] + rad * np.sin(th); pts.append(np.c_[x, y, f.z(x, y, False) + k * r.uniform(0.1, 0.6, n)]); sz.append(k)
    E.scatter("loose", [D.obj("u", D.mesh("u", *E.ico(3, 330 + z, 0.24, 0.72), sm, smooth=0), "ENV") for z in range(6)], np.vstack(pts), r.uniform(0, 6.283, (2 * n, 3)) * [0.3, 0.3, 1], np.concatenate(sz), r.integers(0, 6, 2 * n))
    def turf(x, y):                                                                                 # short grass in patches, open round the dart and thin in front of it
        p = f._s(f.a2, x * 9, y * 9, 0.02); return np.clip(0.42 + 0.5 * p, 0.05, 1) * np.clip((off(x, y) - 0.035) / 0.06, 0, 1) * np.where((x > 0.04) & (y < -0.02), 0.22, 1.0)
    f.grass(int(o("turf", 5200.0)), (-1.3, 0.7, -0.9, 0.9), turf, o("hgt", 0.019), 13, 41, "turf", 0.55, 1.15, 0.008, 0.0012)
    f.grass(9000, (-5.0, -1.2, -1.4, 1.4), lambda x, y: np.clip(0.30 + 0.5 * f._s(f.a2, x * 4, y * 4, 0.02), 0.03, 0.8), o("hgt", 0.019) * 1.4, 11, 43, "turf_way", 0.55, 1.15, 0.012, 0.0022)
    n = 16000; x, y = r.uniform(-4.6, -0.45, n), r.normal(0.03, 0.55, n); k = 0.0022 + 0.0075 * r.random(n) ** 3                                # small clods on the way to the rover
    E.scatter("way", [D.obj("y", D.mesh("y", *E.ico(2, 340 + z, 0.24, 0.72), sm, smooth=0), "ENV") for z in range(6)], np.c_[x, y, f.z(x, y, False)], r.uniform(0, 6.283, (n, 3)) * [0.15, 0.15, 1], k, r.integers(0, 6, n))
    meadow2(f, o("clear", 0.55), track=(0.03, 0.14), h=o("trees", 11.0))
    x = float(w.m.joints(t)["rover"]); L = D.Launcher(DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT))); rv = O2.Rover(); rv.set(np.array([x, 0, GZ]) - w.o, 0.0)
    d.set_dirt(0.12, 0.0, {k: 0.45 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); E.sun_sky(o("az", 218.0), o("el", 15.0), o("sun", 4.4), o("sky", 1.0))
    cam = E.camera(o("cam", (0.453, -0.211, 0.098)), o("tgt", (-0.027, -0.073, 0.048)), o("lens", 50.0), o("f", 16.0), focus=o("focus", (0.03, -0.018, 0.045)))
    q = w.p(O2.rope_up(w.m, t)); tail = (X2 @ [172.0, 3.6, -1.1, 1])[:3]; q = np.vstack([q[:34], q[33] + (tail - q[33]) * np.linspace(0.02, 1, 120)[:, None]]); q = np.array([a for i, a in enumerate(q) if i == 0 or np.linalg.norm(a - q[i - 1]) > 0.05]); O2.Line2(cam, px=o("linepx", 3.4), thin=1.0).set(q)


@shot
def hero_settled_tall():
    """upright, the view of hero_tall"""
    for k, v in (("cam", "0.497,-0.152,0.175"), ("tgt", "-0.485,0.035,0.114"), ("lens", "44")): OPT.setdefault(k, v)
    hero_settled()


# ------------------------------------------------------------------------------------------------ one evening before the garden
def luggage_scale(bx, BT, HZ):
    """a luggage scale lying on a board at height BT, its hook (outermost point at bx, wire at HZ) toward -x, its screen blank"""
    # the hook lies on the board: an eye, a shank, the bend
    steel = M("zinc"); arc = [(bx + 7 - 7 * math.sin(q), 7 * math.cos(q), HZ) for q in np.linspace(0, math.pi, 24)]                        # shank, bend round its outermost point at (bx, 0), tip
    path = np.array([(bx + 30, 0, HZ), (bx + 23, 1.5, HZ), (bx + 16, 6, HZ)] + arc + [(bx + 12, -7, HZ), (bx + 19, -6.4, HZ)], float); v, f = D.tube(D.resample(path, 1.0), 1.8, 14); D.obj("hook", D.mesh("hook", v * D.MM, f, steel, smooth=60), "BASE")
    e = np.linspace(0, 2 * math.pi, 40); v, f = D.tube(np.c_[bx + 34.5 + 4.5 * np.cos(e), 4.5 * np.sin(e), np.full(40, HZ)], 1.6, 10); D.obj("eye", D.mesh("eye", v * D.MM, f, steel, smooth=60), "BASE")
    web = G.plain("webbing", (0.012, 0.012, 0.014, 1), 0.8, 0.3, tex=5.0, sheen=0.3); xa, xb = bx + 37.0, bx + 66.0
    V = [(x, y, z + dz) for x, z in ((xa, HZ), (xa + 9, HZ + 0.4), (xb, BT + 11.0)) for y, dz in ((-7, -0.8), (7, -0.8), (7, 0.8), (-7, 0.8))]; F = [[0, 1, 2, 3]] + [[s * 4 + j, s * 4 + 4 + j, s * 4 + 4 + (j + 1) % 4, s * 4 + (j + 1) % 4] for s in range(2) for j in range(4)] + [[11, 10, 9, 8]]; D.obj("strap", D.mesh("strap", np.array(V) * D.MM, F, web, smooth=30), "BASE")
    # the scale, flat on the board, its screen blank
    sc = D.Build(); shell = G.plain("scale_shell", (0.020, 0.021, 0.024, 1), 0.33, 0.5, bev=0.001); sx0 = bx + 62.0
    sc.box((sx0, -21, BT + 0.02), (sx0 + 104, 21, BT + 22), shell, 7.0, 4); sc.box((sx0 + 22, -15.5, BT + 21.8), (sx0 + 78, 15.5, BT + 22.5), G.plain("bezel", (0.30, 0.31, 0.32, 1), 0.3, metal_=0.8), 0.3, 2)
    sc.box((sx0 + 25, -13, BT + 22.3), (sx0 + 75, 13, BT + 22.8), G.plain("lcd_blank", "#8d9d86", 0.12, 0.6, tex=0.0), 0.2, 1); sc.cyl((sx0 + 91, 0, BT + 21.5), (sx0 + 91, 0, BT + 23.6), 6.0, G.plain("button", (0.05, 0.05, 0.055, 1), 0.45)); sc.make("scale", "BASE")
    e = np.linspace(-math.pi * 0.5, math.pi * 0.5, 30); v, f = D.tube(D.resample(np.r_[[[sx0 + 101, -13, BT + 3.0]], np.c_[sx0 + 126 + 15 * np.cos(e), 13 * np.sin(e), np.full(30, BT + 3.0)], [[sx0 + 101, 13, BT + 3.0]]], 2.0), 3.0, 12); D.obj("handle", D.mesh("handle", v * D.MM, f, web, smooth=60), "BASE")


def plank_mat():
    n = N("plank_b"); p = n.mm(); q = n.vm("MULTIPLY", p, (0.12, 1.0, 1.0)); a = n.noise(q, 0.12, 4.0, 0.65); f = n.noise(n.vm("MULTIPLY", p, (0.04, 1.0, 1.0)), 1.1, 3.0, 0.6)
    c = n.ramp(n.add(n.mul(a, 0.65), n.mul(f, 0.4)), [(0.38, srgb("#a88558")), (0.52, srgb("#c9a773")), (0.66, srgb("#e0c595"))])
    return n.finish(n.bsdf(base=c, rough=0.7, spec=0.3, normal=n.bump(f, 0.00012, 0.8)))


def lying_piece(name, col, at, yaw, neck, top):
    """a printed test piece (true size, from its print file) lying on the table as it comes to rest, the head's face covered (no names or numbers), a cord tied round the neck. at: middle of it (mm); returns the matrix"""
    a = np.fromfile(os.path.join(D.REPO, "docs", "next_version", "anchor_tests", "stl", name + ".stl"), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)
    v, i = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True); v = v.astype(float); com = a["v"].reshape(-1, 3).mean(0)
    def rest(deg): R_ = np.array(Matrix.Rotation(math.radians(90 + deg), 3, "Y")); w = v @ R_.T; return float((R_ @ com)[2] - w[:, 2].min())
    tilt = min(np.linspace(-9, 9, 73), key=rest); X = np.eye(4); X[:3, :3] = np.array(Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(90 + tilt), 3, "Y"))
    X[:3, 3] = (at[0], at[1], 0) - X[:3, :3] @ np.array([0, 0, 50.0]); X[2, 3] -= (v @ X[:3, :3].T + X[:3, 3])[:, 2].min()
    place = lambda q: np.asarray(q, float) @ X[:3, :3].T + X[:3, 3]
    D.obj(name, D.mesh(name, place(v) * D.MM, i.reshape(-1, 3), col, smooth=35), "ENV")
    b = D.Build(); b.cyl(place((0, 0, -0.04)), place((0, 0, 0.85)), top, col, seg=96); b.make("cap", "ENV")
    return place


def loose_cord(place, neck, coil, seed):
    """round the neck, a knot, and the rest of the cord in a loose coil beside the piece, ending in an eye"""
    r = np.random.default_rng(seed); line = G.rope(col=CORD); a = np.linspace(0, 2 * math.pi, 120); R_ = neck + 0.55
    ring = place(np.c_[R_ * np.cos(a), R_ * np.sin(a), np.full(120, 16.5) + 0.0 * a]); ring[:, 2] = np.maximum(ring[:, 2], 0.55); D.line_obj("tie", ring, "ENV", 1.1, m=line)
    k = ring[np.argmax(ring[:, 1])]; b = D.Build(); b.ball(tuple(k), 1.7, line, sc=(1.4, 1.1, 1.0)); b.make("knot", "ENV")
    cx, cy, cr = coil; t = np.linspace(0, 1, 500); th = math.atan2(k[1] - cy, k[0] - cx) + t * 2 * math.pi * 3.2; rad = cr * (1 + 0.10 * np.sin(th * 1.37 + seed) - 0.12 * t)
    q = np.c_[cx + rad * np.cos(th), cy + rad * np.sin(th) * 0.72, 0.6 + 1.1 * t]; lead = np.linspace(0, 1, 60)[:, None]; mid = (k + q[0]) / 2 + [r.uniform(-6, 6), 6.0, 0]; mid[2] = 0.8
    head = (1 - lead) ** 2 * k + 2 * lead * (1 - lead) * mid + lead ** 2 * q[0]; head[:, 2] = np.maximum(head[:, 2], 0.6)
    end = q[-1]; d_ = q[-1] - q[-8]; d_ /= np.linalg.norm(d_); n_ = np.array([-d_[1], d_[0], 0]); e = np.linspace(0, 2 * math.pi, 60)[:, None]; eye = end + d_ * 8.0 - np.cos(e) * 8.0 * d_ + np.sin(e) * 4.0 * n_
    D.line_obj("cord", np.r_[head, q, eye], "ENV", 1.1, m=line)


def sheet_of_paper(cx, cy, yaw, z0, seed, lines=True):
    """a sheet that was folded once, on it only scribbled lines and a little sketch nobody can read"""
    r = np.random.default_rng(seed); X = Matrix.Rotation(math.radians(yaw), 3, "Z"); R_ = np.array(X); W_, H_ = 105.0, 148.0
    crease = lambda u, v: z0 + 0.35 + 3.2 * np.clip(1 - np.abs(v - 6.0) / 30.0, 0, 1) ** 2 + 0.5 * np.clip(u / W_ * 2, 0, 1) ** 3
    u, v = np.meshgrid(np.linspace(-W_ / 2, W_ / 2, 40), np.linspace(-H_ / 2, H_ / 2, 60)); P = lambda a, b, dz=0.0: np.c_[np.ravel(a), np.ravel(b), np.zeros(np.size(a))] @ R_.T + np.c_[np.full(np.size(a), cx), np.full(np.size(a), cy), np.ravel(crease(a, b)) + dz]
    i = (np.arange(59)[:, None] * 40 + np.arange(39)[None]).ravel(); F = [[q, q + 1, q + 41, q + 40] for q in i]
    D.obj("sheet", D.mesh("sheet", P(u, v) * D.MM, F, G.plain("paper_s", (0.72, 0.70, 0.63, 1), 0.85, 0.15, tex=5.0, bev=0.0), smooth=50), "ENV")
    if not lines: return
    ink = G.plain("ink_s", (0.025, 0.03, 0.08, 1), 0.5, bev=0.0)
    def stroke(a, b): v_, f_ = D.tube(P(a, b, 0.12), 0.28, 5); D.obj("ink", D.mesh("ink", v_ * D.MM, f_, ink, smooth=60), "ENV")
    for k in range(9):                                                                              # wavy strokes with gaps, like words from far away but no letters
        y = 58 - k * 9.5 - r.uniform(0, 2); x = -42.0
        while x < 20 + r.uniform(0, 24):
            L = r.uniform(5, 14); a = np.linspace(x, x + L, 40); stroke(a, y + 0.9 * np.sin(a * r.uniform(1.4, 2.6) + r.uniform(0, 6)) * r.uniform(0.4, 1.0)); x += L + r.uniform(2.5, 5)
    t = np.linspace(0, 1, 60); stroke(-30 + 50 * t, -48 + 3 * np.sin(t * 9)); stroke(-30 + 3 * np.sin(t * 7), -48 - 18 * t); e = np.linspace(0, 6.6, 70); stroke(22 + 9 * np.cos(e), -56 + 6 * np.sin(e))


def evening_table(tall):
    mm = D.MM; blue = G.pla("pla_blue_e", "#2f5f9e", 0.42); grey = G.pla("pla_grey_e", "#73767b", 0.42)
    b = D.Build(); b.box((-700, -520, -30), (700, 420, 0), wood_mat(), 3.0, 3); b.make("table", "ENV")
    b = D.Build(); b.box((-3000, -2500, -780), (3000, 2500, -760), G.plain("floor_e", "#3a2c22", 0.7), 0.0); b.box((-3000, 1000, -760), (3000, 1040, 1500), G.plain("wall_e", "#b9a184", 0.85, 0.2), 0.0); b.make("room", "ENV")
    L = dict(pieces=(((-112.0, -62.0), 6.0), ((14.0, -70.0), -4.0), ((132.0, -58.0), 8.0)), coils=((-106.0, -16.0, 21.0), (14.0, -22.0, 19.0), (124.0, -12.0, 20.0)), scale=(-52.0, 62.0, 4.0), sheets=((-148.0, 68.0, 14.0), (-128.0, 58.0, -6.0)), pen=(-104.0, 46.0, 38.0), tape=(-206.0, 8.0), mug=(-48.0, 156.0))
    if tall: L = dict(pieces=(((-12.0, -18.0), 8.0), ((10.0, -88.0), -6.0), ((-6.0, -158.0), 10.0)), coils=((-78.0, 6.0, 19.0), (-70.0, -92.0, 18.0), (72.0, -140.0, 19.0)), scale=(-100.0, 72.0, -3.0), sheets=((62.0, -250.0, 16.0), (48.0, -262.0, -5.0)), pen=(52.0, -268.0, 62.0), tape=(-62.0, -240.0), mug=(30.0, 208.0))
    for k, ((name, col, neck, top), (at, yaw), coil) in enumerate(zip((("thick_stick", blue, 11.5, 11.4), ("long_screw", blue, 12.0, 11.4), ("middle_stick", grey, 9.0, 8.4)), L["pieces"], L["coils"])):
        loose_cord(lying_piece(name, col, at, yaw, neck, top), neck, coil, 3 + k)
    # the board with the luggage scale on it, its screen blank
    sx, sy, syaw = L["scale"]; BT, HZ = 12.0, 14.8; M_ = Matrix.Translation((sx * mm, sy * mm, 0)) @ Matrix.Rotation(math.radians(syaw), 4, "Z")
    def board_and_scale():
        luggage_scale(0.0, BT, HZ); b = D.Build(); b.box((-18, -46, 0.0), (214, 46, BT), plank_mat(), 2.0, 3); b.make("board", "ENV")
    moved(board_and_scale, M_)
    (x1, y1, a1), (x2, y2, a2) = L["sheets"]; sheet_of_paper(x1, y1, a1, 0.0, 21, lines=False); sheet_of_paper(x2, y2, a2, 1.2, 22)
    # a pen
    px, py, pa = L["pen"]; d_ = np.array([math.cos(math.radians(pa)), math.sin(math.radians(pa)), 0]); c = np.array([px, py, 10.2]); body = G.plain("pen_body", "#1d1f23", 0.25, 0.5, coat=0.5); trim = M("zinc")
    b = D.Build(); b.cyl(c - d_ * 55, c + d_ * 40, 4.4, body); b.cyl(c + d_ * 40, c + d_ * 52, 4.4, trim, r2=2.4); b.cyl(c + d_ * 52, c + d_ * 60, 2.4, trim, r2=0.5); b.cyl(c - d_ * 66, c - d_ * 55, 4.9, G.plain("pen_cap", "#a3271f", 0.3, coat=0.4)); b.make("pen", "ENV")
    # a roll of masking tape, lying flat
    tx, ty = L["tape"]; mask = G.plain("mask_e", (0.66, 0.52, 0.28, 1), 0.7, 0.3, tex=7.0); core = G.plain("core_e", "#7a5a3a", 0.8, 0.15, tex=4.0)
    loft("tape_roll", [circle((tx, ty), r_, z) for r_, z in ((30, 1.0), (31, 0.2), (46, 0.2), (47.5, 1.8), (47.5, 22.2), (46, 23.8), (31, 23.8), (30, 23.0))], mask, loop=True, smooth=40)
    loft("tape_core", [circle((tx, ty), r_, z) for r_, z in ((26.5, 0.0), (29.9, 0.0), (29.9, 24.0), (26.5, 24.0))], core, loop=True, smooth=30)
    a = np.linspace(-0.2, 0.9, 30); tail = np.c_[tx + 47.6 * np.cos(a), ty + 47.6 * np.sin(a)]; loft("tape_tail", [np.c_[tail[:, 0] + q * np.linspace(0, 1, 30) ** 2 * 7, tail[:, 1], np.full(30, z)] for q, z in ((1, 2.0), (1, 22.0))], mask, smooth=60)
    # the phone in a mug: its back, with the camera, looks at the pieces
    mx, my = L["mug"]; glaze = G.plain("mug_e", "#2f5d62", 0.18, 0.5, coat=0.4)
    loft("mug", [circle((mx, my), r_, z) for r_, z in ((1, 1.5), (33, 0), (38, 4), (40, 92), (38.5, 95), (36.5, 92), (35, 8), (1, 7))], glaze, cap0=True, cap1=True, smooth=40)
    cord_mug = [(mx + 38, my, 76), (mx + 58, my, 70), (mx + 62, my, 48), (mx + 54, my, 28), (mx + 37, my, 22)]; v_, f_ = D.tube(D.smooth_path(np.array(cord_mug, float), 8), 5.0, 12); D.obj("mug_handle", D.mesh("mug_handle", v_ * mm, f_, glaze, smooth=50), "ENV")
    lean = math.radians(10.0); O_ = np.array([mx, my - 16.0, 8.0]); up = np.array([0, math.sin(lean), math.cos(lean)]); fw = np.array([0, -math.cos(lean), math.sin(lean)]); side = np.array([1.0, 0, 0])
    def slab(x0, x1, h0, h1, d0, d1, m, rad, name):
        q = rounded(x0, x1, h0, h1, rad, 8); rings = [np.array([O_ + side * x + up * h + fw * d for x, h in q]) for d in (d0, d1)]; return loft(name, rings, m, cap0=True, cap1=True, smooth=40)
    slab(-37, 37, 0, 152, -4.0, 4.0, G.plain("phone", "#23262b", 0.22, 0.5, coat=0.6, metal_=0.3), 11, "phone")
    slab(-31, -5, 118, 146, 4.0, 5.4, G.plain("bump", "#15171a", 0.3, 0.5, coat=0.4), 7, "bump")
    for hx, hy in ((-24.0, 139.0), (-24.0, 125.0), (-12.0, 132.0)):
        c = O_ + side * hx + up * hy + fw * 5.4; b = D.Build(); b.cyl(c, c + fw * 1.2, 5.6, M("zinc"), seg=40); b.cyl(c + fw * 1.0, c + fw * 1.5, 4.4, G.glass_lens(), seg=40); b.make("lens", "ENV")
    # warm lamp in the evening, a little cool light left from the window
    E.world((0.055, 0.045, 0.042), 1.0)
    E.area("lamp", (-0.42, -0.08, 0.55), (-0.02, 0.0, 0.0), 0.16, o("lamp", 5.2), (1.0, 0.76, 0.52))
    E.area("bounce", (0.1, -0.6, 0.7), (0.0, 0.0, 0.0), 0.9, o("bounce", 1.3), (1.0, 0.88, 0.74))
    E.area("window", (0.75, 0.35, 0.3), (0.0, 0.05, 0.0), 0.5, o("cool", 1.8), (0.55, 0.68, 1.0))
    E.area("wall_lamp", (-0.5, 0.45, 0.65), (0.1, 1.0, 0.1), 0.3, o("wall", 9.0), (1.0, 0.68, 0.40))


@shot
def garden_evening():
    """one evening before the garden: the three printed pieces with their cords, the board, the luggage scale (blank), tape, scribbled sheets, a pen, the phone in a mug that will film it. No people"""
    evening_table(False); E.camera(o("cam", (0.02, -0.56, 0.45)), o("tgt", (-0.012, 0.038, 0.048)), o("lens", 45.0), o("f", 7.0), focus=o("focus", (0.0, -0.05, 0.012)))


@shot
def garden_evening_tall():
    """the same things laid out for an upright picture: the phone above, the pieces in the middle"""
    evening_table(True); E.camera(o("cam", (0.02, -0.66, 0.66)), o("tgt", (-0.004, -0.010, 0.022)), o("lens", 59.0), o("f", 8.0), focus=o("focus", (0.0, -0.08, 0.012)))


def moved(make, M_):
    """run make(), then move everything it added by M_"""
    before = set(bpy.data.objects); make()
    for q in set(bpy.data.objects) - before: q.matrix_world = M_ @ q.matrix_world


# ------------------------------------------------------------------------------------------------ the sand trench on a beach (drawn, not tried)
def sand_trench_scene(tall):
    """mm, z = 0: the levelled sand. A trench 1200 x 500 (12 cm deep, so only its top is seen): filled with pale dry sand, round it the damp rim, beside it the dark sand that was left over"""
    mm = D.MM; rng = np.random.default_rng(8); HX, HY = 600.0, 250.0
    heap = (790.0, 170.0) if not tall else (800.0, 215.0); ruler_x = 210.0
    fa = E.fft_noise(1024, 1024, 0.004, 2.8, 0.03, 0.9, 5); fb = E.fft_noise(1024, 1024, 0.0015, 2.0, 0.005, 0.05, 6); F_ = E.Field(5, near=(0.1, 0.1), step=0.004)
    nz = lambda g, x, y, step: F_._s(g, x / 1000, y / 1000, step)
    def out(x, y):                                                                                  # distance outside the trench's outline (negative inside), its edge a little uneven
        dx, dy = np.abs(x) - HX, np.abs(y) - HY; d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0); return d + 7.0 * nz(fb, x * 0.6, y * 0.6, 0.0015) + 6.0 * nz(fa, x * 2.0, y * 2.0, 0.004)
    def z(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); d = out(x, y); beach = 7.0 * nz(fa, x * 0.45, y * 0.45, 0.004) + 3.0 * nz(fa, x * 1.3 + 700, y * 1.3, 0.004) + 0.8 * nz(fb, x, y, 0.0015)
        fill = 0.35 * nz(fb, x, y, 0.0015) + np.where(x > ruler_x + 8, 3.2 * nz(fa, x * 3.0, y * 3.0, 0.004) + 1.6 * nz(fb, x * 0.5 + 300, y * 0.5, 0.0015), 0.0)          # cut flat behind the ruler, still rough in front of it
        ridge = 15.0 * np.exp(-((x - ruler_x - 20 - 4 * nz(fb, y, x, 0.0015)) / 13.0) ** 2) * np.clip((HY + 10 - np.abs(y)) / 30, 0, 1)
        w = np.clip((d + 8) / 40.0, 0, 1); h = (fill + ridge) * (1 - w) + beach * w + 5.0 * np.exp(-((d - 32) / 22.0) ** 2)
        r = np.hypot(x - heap[0], y - heap[1]) / 170.0; lump = nz(fb, x * 1.4, y * 1.4, 0.0015)
        return h + 105.0 * np.clip(1 - r * (1 + 0.10 * lump), 0, 1) ** 1.15 + 3.5 * lump * (r < 1)
    def moist(x, y):
        d = out(x, y); rim = np.clip((d + 6) / 14, 0, 1) * np.clip((112 + 30 * nz(fa, x * 3.3, y * 3.3, 0.004) - d) / 35, 0, 1)
        r = np.hypot(x - heap[0], y - heap[1]) / 170.0; return np.clip(np.maximum(rim, np.clip((1.12 + 0.18 * nz(fb, x, y, 0.0015) - r) / 0.2, 0, 1)), 0, 1)
    X = E.graded(0, 3.5, 1900, 40000, 1.06); Y = E.graded(0, 3.5, 1700, 40000, 1.06); gx, gy = np.meshgrid(X, Y); v = np.c_[gx.ravel(), gy.ravel(), z(gx, gy).ravel()]; n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]
    me = D.mesh("beach", v * mm, np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4), sand_mat("beach_sand"), smooth=0); me.shade_smooth(); me.attributes.new("moist", "FLOAT", "POINT").data.foreach_set("value", moist(v[:, 0], v[:, 1]).astype(np.float32)); D.obj("beach", me, "ENV")
    # grains, and clods of damp sand on the heap and the rim
    def lay(name, m_, x, y, sz, sink=(-0.1, 0.5)):
        src = []
        for k in range(6): vv, ff = E.ico(2, 420 + k, 0.22, 0.75, 2.0); q = D.obj("g", D.mesh("g", vv, ff, m_, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
        k = len(x); E.scatter(name, src, np.c_[x, y, z(x, y) + sz * rng.uniform(*sink, k)] * mm, rng.uniform(0, 6.283, (k, 3)) * [0.3, 0.3, 1], sz * mm, rng.integers(0, 6, k))
    pale = sand_mat("pale_grain", True); damp = G.plain("damp_grain", (0.17, 0.11, 0.058, 1), 0.7, 0.3, tex=3.0, bev=0.0)
    k = 150000; x, y = rng.uniform(-1100, 1100, k), rng.uniform(-850, 750, k); keep = (moist(x, y) < 0.3) & ~((np.abs(y) < HY) & (x > -HX) & (x < ruler_x)); lay("grains", pale, x[keep], y[keep], 0.6 + 1.4 * rng.random(keep.sum()) ** 3)
    k = 500; x, y = rng.uniform(-1500, 1500, k), rng.uniform(-1100, 1200, k); keep = out(x, y) > 90; lay("pebbles", E.stone_mat(), x[keep], y[keep], 2.0 + 7.0 * rng.random(keep.sum()) ** 5, (0.0, 0.3))
    th = rng.uniform(0, 6.283, 2600); rad = 205 * rng.random(2600) ** 0.7; lay("clods", damp, heap[0] + rad * np.cos(th), heap[1] + rad * np.sin(th), 1.2 + 6.0 * rng.random(2600) ** 6)
    x = rng.uniform(-HX - 90, HX + 90, 9000); y = rng.uniform(-HY - 90, HY + 90, 9000); d = out(x, y); keep = (d > 4) & (d < 90); lay("crumbs_rim", damp, x[keep], y[keep], 0.8 + 2.6 * rng.random(keep.sum()) ** 4)
    # the ruler: on its long edge across the fill, leaning on the little ridge it has pushed up; marks only
    wood = G.plain("ruler_w", "#d8b36a", 0.5, 0.35, coat=0.2, tex=4.0); ink = G.plain("ruler_ink", (0.012, 0.01, 0.008, 1), 0.5)
    def ruler():
        b = D.Build(); b.box((-3, -310, 0), (3, 310, 58), wood, 0.8); b.make("ruler", "ENV"); b = D.Build()
        for k in range(121): yy = -300 + 5 * k; L = 16 if k % 20 == 0 else 11 if k % 2 == 0 else 6.5; b.box((2.9, yy - 0.9, 58 - 1.5 * L), (3.3, yy + 0.9, 57.4), ink, 0.05, 1); b.box((-3.3, yy - 0.9, 58 - 1.5 * L), (-2.9, yy + 0.9, 57.4), ink, 0.05, 1)
        b.make("marks", "ENV")
    moved(ruler, Matrix.Translation(((ruler_x + 0.0) * mm, 0.0, -5.0 * mm)) @ Matrix.Rotation(math.radians(-30.0), 4, "Y"))
    # the spade, lying beside the trench, the red tape 10 cm above its edge
    steel = G.metal("spade_steel", (0.33, 0.34, 0.35, 1), 0.36, 1.2, (1, 0, 0), dirt=False); ash = G.plain("ash_wood", "#b9854e", 0.45, 0.35, coat=0.2, tex=5.0); red = G.plain("red_tape", "#c3121c", 0.38, 0.5, coat=0.3)
    def spade():                                                                                    # along +x, the edge at x = 0
        def sec(x, hw, t=0.0):
            yy = np.linspace(-hw, hw, 17); zz = 13.0 * (yy / 95.0) ** 2; return np.r_[np.c_[np.full(17, x), yy, zz + 2.2 + t], np.c_[np.full(17, x), yy[::-1], zz[::-1] - 2.2 - t]]
        loft("blade", [sec(0, 84, -1.7), sec(12, 88, -0.4), sec(100, 92), sec(200, 94), sec(262, 94), sec(276, 70), sec(288, 34)], steel, cap0=True, cap1=True, smooth=40)
        loft("tape_red", [sec(x_, hw, 1.1) for x_, hw in ((89, 92.6), (111, 93.1))], red, cap0=True, cap1=True, smooth=40)
        b = D.Build(); b.cyl((270, 0, 8), (380, 0, 20), 22.0, steel, r2=19.0, seg=40); b.cyl((370, 0, 19), (880, 0, 24), 17.5, ash, seg=40); b.cyl((880, -70, 24), (880, 70, 24), 17.0, ash, seg=32); b.make("shaft", "ENV")
    at, yaw = ((110.0, -470.0), 6.0) if not tall else ((-640.0, -365.0), 0.0)
    moved(spade, Matrix.Translation((at[0] * mm, at[1] * mm, max(float(z(at[0] + a_, at[1] + b_)) for a_ in range(0, 301, 25) for b_ in range(-90, 91, 30)) * mm + 0.001)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"))
    # the small cart of docs/next_version/test_cart with two bottles of water tied on, beside the trench
    (cx, cy), cyaw = ((-455.0, -500.0), 16.0) if not tall else ((-815.0, -25.0), -20.0)
    M_ = Matrix.Translation((cx * mm, cy * mm, (float(z(cx, cy)) - 7.0) * mm)) @ Matrix.Rotation(math.radians(cyaw), 4, "Z")
    root = cart([G.pla("cartdeck", "#3f6f9a", 0.46), G.pla("cartwheel", "#3a3e45", 0.42), G.pla("cartaxle", "#d8a020", 0.42), G.pla("cartpin", "#c9481f", 0.42)]); root.matrix_world = M_
    water = clear_mat("water", 1.22, (0.93, 0.98, 0.985, 1), 0.008, (0.86, 0.91, 0.93, 1)); water.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22; pet = pet_mat(); cap = G.plain("cap", "#2a66b8", 0.35, coat=0.1)
    zc = 60.0 + 44.2; centres = [(-44.3, zc), (44.3, zc)]
    def load():
        for k, ((by, bz), dx) in enumerate(zip(centres, (2.0, -5.0))): bottle(np.array([dx - 6.0, by, bz]), k * 1.9, water, cap, pet)
        string = G.rope("twine", "#e3d6b4"); [tie(t, 60.0, centres, string, -1) for t in TIES]
    moved(load, M_)
    # a towel with two cloth hats and a water bottle
    (tx, ty), tyaw = ((-640.0, 500.0), 9.0) if not tall else ((980.0, -150.0), -76.0)
    tz = max(float(z(tx + a, ty + b)) for a in range(-230, 231, 46) for b in range(-150, 151, 50)) + 3.0
    def cloth(name, col, col2=None):
        n = N(name); p = n.mm(); g = n.noise(p, 0.8, 3.0, 0.75); big = n.noise(p, 0.03, 3.0, 0.6); c = n.mix(n.mul(big, 0.4), srgb(col), tuple(q * 0.6 for q in srgb(col)[:3]) + (1,))
        if col2: q = n.sep(n.obj()); c = n.mix(n.math("GREATER_THAN", n.math("FRACT", n.mul(q[0], 11.0)), 0.72), c, srgb(col2))
        return n.finish(n.bsdf(base=c, rough=0.95, spec=0.08, sheen=0.6, normal=n.bump(g, 0.0012, 1.0)))
    def towel_():
        u, v_ = np.meshgrid(np.linspace(-240, 240, 97), np.linspace(-160, 160, 65)); h = 3.0 + 3.5 * np.sin(u / 47 + v_ / 90) * np.sin(v_ / 31 - u / 140) + 1.5 * np.sin(u / 19) * np.clip((np.abs(v_) - 110) / 50, 0, 1)
        V = np.c_[(u + 5 * np.sin(v_ / 40)).ravel(), (v_ + 5 * np.sin(u / 55)).ravel(), h.ravel()]; i = (np.arange(64)[:, None] * 97 + np.arange(96)[None]).ravel(); F = [[a, a + 1, a + 98, a + 97] for a in i]
        D.obj("towel_b", D.mesh("towel_b", V * mm, F, cloth("towel_cloth", "#2f6f86", "#e8e0cc"), smooth=60), "ENV")
    def hat(name, col):
        m_ = cloth(name, col); rings = []
        for r_, h in ((142, 6), (138, 10), (106, 25), (90, 34), (87, 62), (80, 80), (62, 91), (35, 97), (3, 99)): a = np.linspace(0, 2 * math.pi, 72, endpoint=False); wob = 1 + (0.035 * np.sin(3 * a + 1) if r_ > 100 else 0); rings.append(np.c_[r_ * wob * np.cos(a), r_ * wob * np.sin(a), h + (5 * np.sin(2 * a) if r_ > 100 else 0) * np.ones(72)])
        loft(name, rings, m_, cap1=True, smooth=55); band = cloth(name + "_band", "#2b2b30"); loft(name + "_b", [circle((0, 0), r_, h) for r_, h in ((90.6, 34), (89.4, 47))], band, smooth=50)
    T_ = Matrix.Translation((tx * mm, ty * mm, tz * mm)) @ Matrix.Rotation(math.radians(tyaw), 4, "Z")
    moved(towel_, T_)
    moved(lambda: hat("hat_a", "#c9b48a"), T_ @ Matrix.Translation((-0.105, 0.042, 0.004)) @ Matrix.Rotation(0.06, 4, "X"))
    moved(lambda: hat("hat_b", "#a34a34"), T_ @ Matrix.Translation((0.140, 0.072, 0.006)) @ Matrix.Rotation(-0.09, 4, "Y"))
    moved(lambda: bottle(np.array([0.0, 0.0, 0.0]), 0.7, water, cap, pet), T_ @ Matrix.Translation((0.045, -0.150, 0.047)) @ Matrix.Rotation(math.radians(5.0), 4, "Z"))
    # the sea far off, a low morning sun
    sea = G.plain("sea", "#2e5a70", 0.16, 0.6, tex=40.0); b = D.Build(); b.box((-600000, 16000, -40), (600000, 39000, 6), sea, 0.0); b.make("sea", "ENV")
    E.sun_sky(o("az", 205.0 if not tall else 250.0), o("el", 12.0), o("sun", 4.4), o("sky", 1.0))
    c = bpy.context.scene.cycles; c.max_bounces, c.transmission_bounces, c.glossy_bounces = 14, 14, 8


@shot
def sand_trench():
    """early morning on an open beach: the trench filled with dry sand and being levelled with a ruler. Drawn, not tried"""
    sand_trench_scene(False); E.camera(o("cam", (0.55, -1.95, 1.22)), o("tgt", (0.02, -0.01, -0.05)), o("lens", 45.0), o("f", 9.0), focus=o("focus", (0.0, -0.3, 0.0)))


@shot
def sand_trench_tall():
    """the same upright: looking along the trench"""
    sand_trench_scene(True); E.camera(o("cam", (-1.95, -0.62, 1.55)), o("tgt", (0.02, -0.02, -0.02)), o("lens", 44.0), o("f", 9.0), focus=o("focus", (-0.2, -0.1, 0.0)))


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
def drill_tip():
    """the sharp end of one drill from very near: the first two turns of its thread in the crumbs, spoil riding up on the thread (left drill, left-hand thread, turning anticlockwise
    seen towards the tip: check_drill_hand.py). The light of the hero"""
    G.OPT["bevel_samples"] = 6; w, d, X, j, t = anchored()
    def under(deg): a, b = drill_line(d, X, "L", deg); return -b[2] / ((a - b)[2] / np.linalg.norm(a - b))                              # mm of the drill's axis under the ground
    q = np.linspace(2.0, 49.75, 960); pod = float(q[np.argmin([abs(under(g) - o("in", -9.0)) for g in q])]); d.pose(leg=j["dart_leg"], podL=pod, podR=pod, augL=o("turn", -40.0), augR=-o("turn", -40.0), root=X)
    a, b = drill_line(d, X, "L", pod); u = (a - b) / np.linalg.norm(a - b); c = np.array([b[0] / 1000, b[1] / 1000, 0.0])                        # c: the ground under the point
    f = E.Field(3, near=(0.14, 0.12), step=0.0005, heaps=[(c[0], c[1], 0.011, o("heap", 0.0012))], flat=[(-0.085, 0.045, -0.013, 0.013, -0.0012, 0.03)]); f.build(far=40.0)
    f.crumbs(110000, R=0.28, smin=0.00035, smax=0.0028, clear=[(-0.075, 0.07, -0.016, 0.016)], stones=220, straws=120); meadow2(f, 0.36, track=(0.03, 0.42)); d.set_dirt(0.10, 0.0, {k: 0.7 for k in ("drill_leg_L_auger", "drill_leg_R_auger")})
    r = np.random.default_rng(6); bpy.context.view_layer.update(); A = d.O["drill_leg_L_auger"]; k = len(A.data.polygons); cen = np.empty(k * 3, np.float32); A.data.polygons.foreach_get("center", cen); nor = np.empty(k * 3, np.float32); A.data.polygons.foreach_get("normal", nor); area = np.empty(k, np.float32); A.data.polygons.foreach_get("area", area)
    Q = np.array(A.matrix_world); cen = cen.reshape(-1, 3) @ Q[:3, :3].T + Q[:3, 3]; nor = nor.reshape(-1, 3) @ Q[:3, :3].T; along = (cen - b / 1000) @ u                                  # the faces of the thread that look back up the drill carry the soil
    ok = np.flatnonzero((nor @ u > 0.30) & (nor[:, 2] > 0.25) & (cen[:, 2] > 0.0) & (along < 0.050)); wt = area[ok] * np.exp(-cen[ok, 2] / 0.011); i = r.choice(ok, int(o("bits", 800.0)), p=wt / wt.sum())
    sz = 0.00014 + 0.00062 * r.random(len(i)) ** 2.5; pts = cen[i] + r.normal(0, 0.00025, (len(i), 3)) * [1, 1, 0.2] + nor[i] * sz[:, None] * 0.6; src = []; sm = E.soil_mat("crumb4", True)
    for z in range(6): vv, ff = E.ico(3, 240 + z, 0.24, 0.72); src.append(D.obj("t", D.mesh("t", vv, ff, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
    E.scatter("bits", src, pts, r.uniform(0, 6.283, (len(i), 3)), sz, r.integers(0, 6, len(i)))
    n = int(o("spoil", 1100.0)); th = r.uniform(0, 6.283, n); rad = 0.0032 + 0.0085 * r.random(n) ** 1.6; x, y = c[0] + rad * np.cos(th), c[1] + rad * np.sin(th); sz = 0.0003 + 0.0012 * r.random(n) ** 3      # thrown out round the hole
    E.scatter("spoil", [D.obj("u", D.mesh("u", *E.ico(3, 260 + z, 0.24, 0.72), sm, smooth=0), "ENV") for z in range(6)], np.c_[x, y, f.z(x, y, False) + sz * r.uniform(0.1, 0.6, n)], r.uniform(0, 6.283, (n, 3)) * [0.3, 0.3, 1], sz, r.integers(0, 6, n))
    n = int(o("mound", 1500.0)); sa = r.uniform(9.0, 34.0, n); side = r.normal(2.5, 4.5, n); axis = b[None] + u[None] * sa[:, None]; x, y = axis[:, 0] / 1000 + 0 * sa, (axis[:, 1] + side) / 1000; z0 = f.z(x, y, False); sz = 0.0005 + 0.0014 * r.random(n) ** 2.5
    top = np.maximum(z0, np.where(side > 1.0, axis[:, 2] / 1000 - 0.002, z0 + 0.0015)); h = z0 + (top - z0) * r.random(n) ** 1.7 * np.exp(-((side - 3.0) / 8.0) ** 2)                 # soil heaped against the first two turns, lower on the side of the camera
    E.scatter("mound", [D.obj("m", D.mesh("m", *E.ico(3, 280 + z, 0.24, 0.72), sm, smooth=0), "ENV") for z in range(6)], np.c_[x, y, h], r.uniform(0, 6.283, (n, 3)), sz, r.integers(0, 6, n))
    p = b + u * o("up", 13.0) / 1000 * 1000; p = p / 1000; print("pod", round(pod, 1), "hole", c.round(4), "way up", u.round(2), "crumbs on the thread", len(i))
    E.sun_sky(o("az", 218.0), o("el", 15.0), o("sun", 4.4), o("sky", 1.0)); E.camera(tuple(p + np.array(o("cam", (-0.022, -0.150, 0.084)))), tuple(p + np.array(o("off", (0.0, 0.0, 0.0)))), o("lens", 82.0), o("f", 11.0), focus=tuple(p + np.array([0, -0.006, 0])))


@shot
def drill_tip_tall():
    """the same upright: more of the drill above the tip"""
    for k, v in (("up", "21"), ("lens", "80"), ("cam", "-0.030,-0.150,0.095")): OPT.setdefault(k, v)
    drill_tip()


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
