"""The films, one per stage.   python films.py NAME [W H SAMPLES] [key=value ...]
Every frame goes to GS_FRAMES/NAME/0000.png; a frame that is there already is left alone, so it can be stopped and started again. farm.sh does everything, down to the mp4."""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector, Matrix
import shots as S, gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import M, N
from mission import Mission, Flight, T, Rot
import build_plan as BP, outside2 as O2
FR = os.environ.get("GS_FRAMES") or os.path.join(os.path.expanduser("~"), "gs_render", "frames")
FPS = 24
FILMS = {}
heaps = []                                                    # where the ground itself changes
EV = dict(u_turned_pull=0.3, u_turned_pull_tall=0.3, s_lay_scoop=0.25, s_lay_scoop_tall=0.25, turn_dart=0.0, turn_launcher=0.0, a_draw=0.5, b_shot=0.5, c_flight=0.6, b_shot2=0.5, c_flight2=0.6, j_gears=0.9, k_glass=0.0, m_glass_launcher=0.2, g_home3=0.9, e_drills2=0.9, d_righting2=0.9, a_draw2=0.5, o_scoop_cut=0.4, p_drill_cut=0.7, r_two_grounds=0.7, r_two_grounds_tall=0.7)
POSTER = dict(turn_dart=0, turn_launcher=0, a_draw=150, b_shot=100, c_flight=60, d_righting=120, e_drills=150, f_pull=120, g_home=60, h_build_dart=165, i_build_launcher=280, j_gears=96, k_glass=70, m_glass_launcher=72, f_pull2=110, g_home2=120, g_home3=88, e_drills2=110, d_righting2=96, a_draw2=120, b_shot2=100, c_flight2=60, h_build_dart2=165, i_build_launcher2=280, o_scoop_cut=108, p_drill_cut=132, r_two_grounds=184, r_two_grounds_tall=184)                                                   # which frame is shown before the film runs (else the middle one)
OPT = S.OPT


def film(sec, blur=False, still=None):
    """still = (zoom at the start, zoom at the end, x, y): the camera stands; the field is rendered once with many samples, every frame only what moves (with its
    shadow), and the slow push in towards the point x, y of the picture is made from a picture 1.0833 times as large"""
    def d(f): FILMS[f.__name__] = (f, int(round(sec * FPS)), blur, still); return f
    return d


def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def tmap(pts):
    """film second -> mission second, through the given pairs (straight between them)"""
    a = np.array(pts, float); return lambda s: float(np.interp(s, a[:, 0], a[:, 1]))


class Landing:
    """a computed landing on the back that needs the leg (base/out/system/landing/sim_pick_d51_cap.json): poses of the dart, mm, ground at 0"""
    def __init__(s, file=None):
        """file: another landing, written by export_landing.mjs"""
        d = json.load(open(file or os.path.join(D.REPO, "base/out/system/landing/sim_pick_d51_cap.json"))); c = {k: i for i, k in enumerate(d["cols"])}; s.A = np.array([[r[c[k]] for k in ("t", "px", "py", "pz", "qw", "qx", "qy", "qz", "leg_deg", "podL_deg", "podR_deg")] for r in d["rows"]], float); s.cg = d["meta"]["hull"]["cgX"]
        for i in range(1, len(s.A)):
            if s.A[i, 4:8] @ s.A[i - 1, 4:8] < 0: s.A[i, 4:8] *= -1

    def at(s, t):
        A = s.A; a = [float(np.interp(t, A[:, 0], A[:, k])) for k in range(1, 11)]; p, q = np.array(a[:3]) * 1000.0, np.array(a[3:7]); q /= np.linalg.norm(q); w, x, y, z = q
        Rb = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
        C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]); Q = np.array([[-1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]]); X = np.eye(4); X[:3, :3] = C @ Rb @ Q; X[:3, 3] = C @ (p + Rb @ np.array([s.cg, 0, 0])); return X, a[7], a[8], a[9]


class Rope:
    """a line whose points change from frame to frame"""
    def __init__(s, near, grow=0.0): s.near, s.o, s.grow = near, None, grow
    def set(s, p, name="rope"):
        for o in [o for o in bpy.data.objects if o.name.startswith(name)]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if p is not None and len(p) > 2: s.o = D.line_obj(name, p, "LINE", 1.0, near=s.near, grow=s.grow)


def clean_rope(q, tol=0.05): return np.array([p for i, p in enumerate(q) if i == 0 or np.linalg.norm(p - q[i - 1]) > tol])


def cam_key(cam, loc, tgt, lens=None, focus=None): cam.location = loc; E.look_at(cam, tgt); cam.data.lens = lens or cam.data.lens; cam.data.dof.focus_distance = (Vector(focus if focus is not None else tgt) - cam.location).length


# ---------------------------------------------------------------- turntables
@film(7.0)
def turn_dart():
    d = D.Dart(); d.root.matrix_basis = D.mat(T((-80, 0, 21))); piv = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(piv); d.root.parent = piv; E.studio(0.0, 1.0); cam = E.camera((-0.30, -0.34, 0.175), (0, 0, 0.018), 72, 16.0, focus=(-0.03, -0.02, 0.03)); n = FILMS["turn_dart"][1]
    def fr(i): piv.rotation_euler = (0, 0, 2 * math.pi * i / n)
    return fr


@film(7.0)
def turn_launcher():
    w = S.World(); t = w.m.ev["fire0"] - 0.05; w = S.World(-66.0, 125.0, S.GZ); L = D.Launcher(S.DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); piv = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(piv); L.root.parent = piv; d.root.parent = piv
    q = clean_rope(w.p(w.m.rope(t))); o = D.line_obj("rope", q, "LINE", 1.0) if len(q) > 2 else None
    if o: o.parent = piv
    E.studio(0.0, 3.4, centre=(0, 0, 0.12), key=1.3, rim=1.25, glow=0); E.camera((0.0, -1.42, 0.60), (0, 0, 0.18), 55, 16.0, focus=(0.0, -0.15, 0.2)); n = FILMS["turn_launcher"][1]
    def fr(i): piv.rotation_euler = (0, 0, 2 * math.pi * i / n)
    return fr


# ---------------------------------------------------------------- a the launcher draws itself, b the shot
@film(6.5, still=(1.0, 1.08, 0.5, 0.5))
def a_draw():
    w = S.World(); e = w.m.ev; t0 = e["cock0"]; w, L, d, f = S.launcher_field(t0); S.meadow(f, clear=0.60, dense=1.7, film=True); E.sun_sky(300.0, 16.0, 4.0, 1.0); E.camera((-0.36, -1.20, 0.42), (0.0, 0.0, 0.195), 45, 7.0, focus=(-0.05, -0.1, 0.2)); tm = tmap([(0, t0 - 0.3), (0.5, t0), (5.9, e["cocked"]), (6.5, e["cocked"] + 0.6)]); rp = Rope((2000, 0))
    def fr(i): t = tm(i / FPS); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); rp.set(clean_rope(w.p(w.m.rope(t))))
    return fr


@film(6.0, still=(1.0, 1.05, 0.6, 0.4))
def b_shot():
    w = S.World(); e = w.m.ev; t0 = e["fire3"]; w, L, d, f = S.launcher_field(t0); S.meadow(f, clear=0.60, dense=1.7, film=True); E.sun_sky(300.0, 15.0, 4.0, 1.0); E.camera((0.62, -1.25, 0.42), (0.17, 0, 0.315), 40, 5.6, focus=(0.08, -0.03, 0.3))
    r = e["release"]; tm = tmap([(0, r - 0.35), (1.2, r - 0.004), (3.8, e["sep"]), (6.0, e["sep"] + 0.048)]); rp = Rope((2000, 300))
    def fr(i): t = tm(i / FPS); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); rp.set(clean_rope(w.p(w.m.rope(t))))
    return fr


# ---------------------------------------------------------------- c the flight: the dart stays in the middle, the field goes by
@film(5.0, blur=True)
def c_flight():
    m = Mission(); e = m.ev; S.flight_field(True); E.sun_sky(300.0, 14.0, 4.2, 1.0); d = D.Dart(); F = Flight(m); tm = tmap([(0, 0.05), (5.0, F.T - 0.012)]); rp = Rope((0, 500)); cam = E.camera((0, -1, 0), (0, 0, 0), 60, 7.0); cg = lambda t: (F.at(t)[0] @ [80, 0, 0, 1])[:3]; en = S.env_objects(); at = lambda t: Matrix.Translation(Vector(-(cg(t) - [0, 0, S.GZ]) / 1000))
    def fr(i):
        s = i / FPS; t = tm(s); X, line = F.at(t); c = cg(t); d.pose(root=T(-c) @ X); rp.set(clean_rope(line - c)); bpy.context.scene.frame_set(i + 10); A, B = at(tm(s - 0.5 / FPS)), at(tm(s + 0.5 / FPS))
        for q in en: S.keyed(q, i + 10, A, B)
        u = ease(s / 5.0); a = math.radians(-58 - 50 * u); h = (c[2] - S.GZ) / 1000; z = max(0.05 - 0.06 * u, 0.07 - h); cam_key(cam, (0.60 * math.cos(a), 0.60 * math.sin(a), z), (-0.035, 0, 0.0), 58, (0, 0, 0))
    return fr


# ---------------------------------------------------------------- d landing on the back and righting by the leg
@film(8.0, blur=True, still=(1.0, 1.06, 0.5, 0.55))
def d_righting():
    L = Landing(); X, *_ = L.at(1.0); c = (X @ [75, 0, 0, 1])[:3]; f = E.Field(13, near=(0.5, 0.42), flat=[(-0.10, 0.10, -0.05, 0.05, -0.0004, 0.05)]); f.build(); f.crumbs(60000, R=0.6, clear=[(-0.11, 0.11, -0.07, 0.10)], seed=14, stones=500); S.meadow(f, clear=0.38, film=True); E.sun_sky(236.0, 17.0, 4.2, 1.0); d = D.Dart(dirt=0.08); E.camera((0.16, -0.52, 0.18), (-0.01, 0.0, 0.036), 43, 11.0, focus=(0, -0.01, 0.03)); S0 = T((-c[0], -c[1], 0)); rp = Rope((400, 0)); lip = np.array([413.0 + S.NEAR - c[0], 91.5 - c[1], 271.0])
    tm = tmap([(0, 0.0), (1.5, 0.42), (2.0, 1.25), (5.4, 5.3), (7.0, 7.0), (7.6, 8.4), (8.0, 8.7)])
    def fr(i):
        s = i / FPS; X, lg, pl, pr = L.at(tm(s)); d.pose(leg=max(lg, 0), podL=max(pl, 0), podR=max(pr, 0)); bpy.context.scene.frame_set(i + 10); q = [D.mat(S0 @ L.at(tm(max(0, s + k / FPS)))[0]) for k in (-0.5, 0.5)]; S.keyed(d.root, i + 10, *q); bpy.context.view_layer.update(); a = (S0 @ X @ [173.0, 3.6, -1.1, 1])[:3]; u = np.linspace(0, 1, 60)[:, None]; p = a * (1 - u) + lip * u; p[:, 2] -= 170 * 4 * u[:, 0] * (1 - u[:, 0]); p[:, 2] = np.maximum(p[:, 2], np.minimum(a[2], 5.0)); rp.set(p)
    return fr


# ---------------------------------------------------------------- e drills down and in, f pull, g let go and home
def _anchor_scene(t, seed=3, track=True, heap=0.0095, film_=True, crumbs=46000, trees=8.5):
    w, d, X, j, t = S.anchored(t); f, en = S.field_anchor(d, X, 50.0, seed=seed, heap=heap); f.crumbs(crumbs, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000) if track else None); S.meadow(f, clear=0.36, film=film_, track=(0.03, 0.42) if track else None, trees=trees); return w, d, f, en


class Heaps:
    """the loose soil round the drills grows as they go in: ground and crumbs between height 0 and the full height"""
    def __init__(s, f):
        s.f = f; s.sets = []; heaps[:] = list(f.heaps)
        for n in ("ground", "crumbs", "stones", "straw"):
            o = bpy.data.objects.get(n)
            if o is None: continue
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); near = np.zeros(len(v), bool)
            for a, b, r, h in f.heaps: near |= np.hypot(v[:, 0] - a, v[:, 1] - b) < 2.6 * r
            hp = f.heaps; full = f.z(v[near, 0], v[near, 1], n == "ground"); f.heaps = (); zero = f.z(v[near, 0], v[near, 1], n == "ground"); f.heaps = hp; s.sets.append((o, v, near, full - zero))
            if n == "crumbs": s.sc = o.data.attributes["scl"]; a = np.empty(len(v), np.float32); s.sc.data.foreach_get("value", a); s.a = a; s.k0 = 46000
            if n == "ground": s.moist = o.data.attributes["moist"]; q = np.empty(len(v), np.float32); s.moist.data.foreach_get("value", q); s.q = q
        s.last = None
    def set(s, u):
        if s.last is not None and abs(u - s.last) < 1e-4: return
        s.last = u
        for o, v, near, dz in s.sets: w = v.copy(); w[near, 2] -= (1 - u) * dz; o.data.vertices.foreach_set("co", w.ravel()); o.data.update()
        a = s.a.copy(); m = len(a) - s.extra() if s.extra() else len(a); a[m:] *= np.clip(u * 1.6 - np.linspace(0, 0.6, len(a) - m), 0, 1); s.sc.data.foreach_set("value", a); s.moist.data.foreach_set("value", s.q * u)
    def extra(s): return int(getattr(s.f, "extra_n", 0))


class HeapsOne(Heaps):
    """the same, but every heap has its own time: the drill cuts its way forward while the arm swings down, so the soil comes up first at the back"""
    def __init__(s, f, own, more=()):
        """own: the heaps that grow; all the others are there from the beginning; more: other loose things on the ground"""
        s.f = f; s.sets = []; s.last = None; keep = [q for q in f.heaps if q not in own]; hp = f.heaps; s.extra_ = None
        for n in ("ground", "crumbs", "stones", "straw") + tuple(more):
            o = bpy.data.objects.get(n)
            if o is None: continue
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); dist = np.array([np.hypot(v[:, 0] - a, v[:, 1] - b) / r for a, b, r, h in own]); near = dist.min(0) < 2.6; x, y = v[near, :2].T; f.heaps = keep; z0 = f.z(x, y, n == "ground"); D_ = []
            for q in own: f.heaps = keep + [q]; D_.append(f.z(x, y, n == "ground") - z0)
            f.heaps = hp; s.sets.append((o, v, near, np.array(D_)))
            if n == "crumbs": s.sc = o.data.attributes["scl"]; a = np.empty(len(v), np.float32); s.sc.data.foreach_get("value", a); m = len(a) - int(getattr(f, "extra_n", 0)); s.extra_ = (a, m, dist[:, m:].argmin(0), np.linspace(0, 0.6, len(a) - m))
            if n == "ground": s.moist = o.data.attributes["moist"]; q = np.empty(len(v), np.float32); s.moist.data.foreach_get("value", q); s.q = q; s.wet = np.exp(-dist[:, near] ** 2); s.wn = near
    def set(s, u):
        """u: how far every heap has grown, 0 to 1"""
        u = np.asarray(u, float)
        if s.last is not None and np.abs(u - s.last).max() < 1e-4: return
        s.last = u
        for o, v, near, dz in s.sets: w = v.copy(); w[near, 2] -= ((1 - u)[:, None] * dz).sum(0); o.data.vertices.foreach_set("co", w.ravel()); o.data.update()
        a, m, of, late = s.extra_; a = a.copy(); a[m:] *= np.clip(u[of] * 1.6 - late, 0, 1); s.sc.data.foreach_set("value", a); q = s.q.copy(); q[s.wn] *= np.clip((u[:, None] * s.wet).sum(0) / np.maximum(s.wet.sum(0), 1e-6), 0, 1); s.moist.data.foreach_set("value", q.astype(np.float32))


@film(7.0, still=(1.0, 1.08, 0.5, 0.55))
def e_drills():
    m = Mission(near=S.NEAR); e = m.ev; w, d, f, en = _anchor_scene(e["anchored"], track=False); E.sun_sky(236.0, 16.0, 4.2, 1.0); H = Heaps(f); cam = E.camera((0.20, -0.36, 0.13), (0.004, -0.01, 0.030), 60, 11.0, focus=(0.01, -0.025, 0.035)); tm = tmap([(0, e["deploy0"] - 0.05), (0.3, e["deploy0"]), (6.6, e["anchored"]), (7.0, e["anchored"] + 0.3)]); full = m.joints(e["anchored"])["dart_pod_L"]; rp = S.rope_far(w, e["anchored"], 400.0); rp["static"] = 1
    def fr(i):
        t = tm(i / FPS); X, j = S.dart_at(w, d, t); g = j["dart_pod_L"]; H.set(ease((g - 16.0) / (full - 16.0))); k = min(1.0, max(0.0, (g - 14) / 30)); d.set_dirt(0.08, 0.0, {q: 0.10 + 0.65 * k for q in ("drill_leg_L_auger", "drill_leg_R_auger")})
    return fr


@film(7.0, still=(1.0, 1.05, 0.6, 0.6))
def f_pull():
    m = Mission(near=S.NEAR); e = m.ev; w, d, f, en = _anchor_scene(e["tension40"]); E.sun_sky(232.0, 15.0, 4.2, 1.0); t0 = e["tow0"]; L = S.launcher_at(w, t0); bl = bpy.data.objects["block"]; b0 = bl.matrix_basis.copy(); r0 = m.joints(t0)["rover"]; cam = E.camera((0.59, -0.19, 0.088), (0.0, -0.096, 0.056), 60, 16.0, focus=(0.03, -0.018, 0.045)); tm = tmap([(0, t0 - 0.1), (0.4, t0), (1.0, e["taut"]), (2.2, e["tension40"]), (7.0, e["rover0"] + 0.72 * (e["rover1"] - e["rover0"]))]); rp = Rope((0, 700), 0.55)
    d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")})
    def fr(i):
        t = tm(i / FPS); S.dart_at(w, d, t); J = m.joints(t); rv = J.pop("rover"); L.set(J, off=w.p((rv, 0, 0))); bl.matrix_basis = Matrix.Translation(((rv - r0) / 1000, 0, 0)) @ b0; rp.set(clean_rope(w.p(m.rope(t)))[-40:])
    return fr


@film(7.5, still=(1.0, 1.04, 0.5, 0.5))
def g_home():
    m = Mission(near=S.NEAR); e = m.ev; w, d, f, en = _anchor_scene(e["tension40"], trees=15.0); E.sun_sky(232.0, 15.0, 4.2, 1.0); t0 = e["release0"]; L = S.launcher_at(w, t0); H = Heaps(f); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); cam = E.camera((0.52, -0.30, 0.13), (-0.12, -0.03, 0.055), 40, 16.0, focus=(0.0, -0.018, 0.04)); tm = tmap([(0, t0 - 0.2), (0.3, t0), (4.4, e["release1"]), (4.8, e["reel0"]), (7.5, e["reel1"])]); rp = Rope((0, 700), 0.55)
    def fr(i): t = tm(i / FPS); S.dart_at(w, d, t); J = m.joints(t); rv = J.pop("rover"); L.set(J, off=w.p((rv, 0, 0))); rp.set(clean_rope(w.p(m.rope(t))))
    return fr


# ---------------------------------------------------------------- h, i: the two machines go together (order and ways: build_plan.py)
def pieces(o):
    """number of the connected piece for every vertex"""
    me = o.data; e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(len(me.vertices))
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); new = lab.copy(); np.minimum.at(new, e[:, 0], m); np.minimum.at(new, e[:, 1], m); new = new[new]
        if (new == lab).all(): return np.unique(lab, return_inverse=True)[1]
        lab = new


def verts(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3).astype(float)


def split(o, mids):
    """one object for each of the given middles (mm): the loose pieces nearest to it"""
    lab = pieces(o); v = verts(o) * 1000; f = [list(q.vertices) for q in o.data.polygons]; K = list(mids); near = {}
    for n in range(lab.max() + 1): w = v[lab == n]; c = (w.min(0) + w.max(0)) / 2; near[n] = min(K, key=lambda k: np.linalg.norm(np.array(mids[k]) - c))
    out = {}
    for k in K:
        sel = np.array([near[n] == k for n in lab]); ix = np.cumsum(sel) - 1; q = D.obj("dart_" + k[2:], D.mesh(k[2:], v[sel] * D.MM, [[int(ix[a]) for a in p] for p in f if sel[p[0]]], o.data.materials[0], smooth=40), "DART", o.parent); q["print_up"] = [0.0, 0.0, 1.0]; q["dirt"] = 0.0; q["dirt_z"] = -1.0; out[k] = q
    bpy.data.objects.remove(o); return out


def along(o, seed):
    """0..1 along every loose piece of a wire, from the end nearest to the seed (mm)"""
    me = o.data; e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = pieces(o); v = verts(o) * 1000; d = np.linalg.norm(v - np.array(seed), axis=1); L = np.full(len(v), 10 ** 9)
    for n in range(lab.max() + 1): i = np.where(lab == n)[0]; L[i[d[i].argmin()]] = 0
    while True:
        new = L.copy(); np.minimum.at(new, e[:, 0], L[e[:, 1]] + 1); np.minimum.at(new, e[:, 1], L[e[:, 0]] + 1)
        if (new == L).all(): break
        L = new
    top = np.zeros(lab.max() + 1); np.maximum.at(top, lab, L); return L / np.maximum(top[lab], 1)


def growing(o, u):
    """the object can be shown up to a part of its length (u: 0..1 for every vertex)"""
    g = o.vertex_groups.new(name="u"); q = np.round(np.asarray(u) * 60).astype(int)
    for k in range(61):
        i = np.where(q == k)[0]
        if len(i): g.add([int(x) for x in i], 1 - 0.98 * k / 60, "REPLACE")
    m = o.modifiers.new("grow", "MASK"); m.vertex_group = "u"; m.mode = "VERTEX_GROUP"; return o


def grown(o, g):
    o.hide_render = g <= 0.0; m = o.modifiers.get("grow")
    if m: m.show_render = m.show_viewport = g < 1.0; m.threshold = 1 - 0.98 * max(g, 0.001)


def grow_at(pl, what, t): return next((ease((t - a) / b) for w, a, b in pl.grow if w == what), 1.0)


class Movers:
    """puts every piece where the plan has it at the time t; what moves is blurred"""
    def __init__(s, pl, objs): s.pl, s.ob = pl, objs; s.base = {k: [(o, o.matrix_basis.copy()) for o in v] for k, v in objs.items()}; s.mid = pl.B["mid"]
    def m(s, k, base, o, a, ax, n=None):
        if n: c = Vector([q * 0.001 for q in n[1]]); base = Matrix.Translation(c) @ Matrix.Rotation(math.radians(n[0]), 4, Vector(n[2])) @ Matrix.Translation(-c) @ base
        X = Matrix.Translation(Vector(o * 0.001)) @ base
        if a and ax is not None:
            if k in s.mid: c = Vector([q * 0.001 for q in s.mid[k]]); X = X @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, Vector(ax)) @ Matrix.Translation(-c)
            else: X = X @ Matrix.Rotation(math.radians(a), 4, "Z")
        return X
    def set(s, t, f, shutter=0.5):
        for k, L in s.base.items():
            on, o, a, ax = s.pl.place(k, t); _, o0, a0, _ = s.pl.place(k, max(0.0, t - shutter / 2 / FPS)); on1, o1, a1, _ = s.pl.place(k, t + shutter / 2 / FPS)
            h = shutter / 2 / FPS; n, n0, n1 = s.pl.tilt(k, t), s.pl.tilt(k, max(0.0, t - h)), s.pl.tilt(k, t + h)
            for ob, base in L:
                ob.hide_render = not on
                if not on: continue
                if np.abs(o1 - o0).max() > 0.02 or n0 != n1: S.keyed(ob, f, s.m(k, base, o0, a0, ax, n0), s.m(k, base, o1, a1, ax, n1))
                else:
                    if ob.animation_data: ob.animation_data_clear()
                    ob.rotation_mode = "XYZ"; ob.matrix_basis = s.m(k, base, o, a, ax, n)


@film(10.0, blur=True)
def h_build_dart(pl=None):
    pl = pl or BP.dart_plan(); mid = pl.B["mid"]; d = D.Dart(ways=True); d.root.matrix_basis = D.mat(T((-80, 0, 21))); G_ = {}; ob = {}
    for n, o in list(d.O.items()):
        if n.startswith("dart_span"): G_.setdefault("lead_" + n[10], []).append(o); continue
        if n in ("screws", "inserts"): ob.update({k: [q] for k, q in split(o, {k: v for k, v in mid.items() if k.startswith("d:" + n[:-1])}).items()}); continue
        if n == "tow_line": bpy.data.objects.remove(o); continue
        if n.endswith("_lead"): G_.setdefault("arm_" + n[-6], []).append(growing(o, along(o, (200, 0, 10)))); ob["d:" + n] = [o]; continue
        if n.startswith("drill_lead_"): G_.setdefault("lead_" + n[-1], []).append(growing(o, along(o, (61, 13 if n[-1] == "L" else -13, 15)))); continue
        ob["d:" + n] = [o]
    p, knot, tail = d._tie(parts=True); q = D.resample(p, 0.25); v, f = D.braid(p, 1.0); o = D.obj("dart_rope", D.mesh("rope", v * D.MM, f, G.rope(), smooth=80), "DART", d.root); n_ = len(v) // 8; per = 6; G_["rope"] = [growing(o, np.tile(np.repeat(np.linspace(0, 1, n_ // per), per), 8))]
    for nm, (v, f) in (("knot", knot), ("ends", tail)): G_.setdefault("knot", []).append(D.obj("dart_" + nm, D.mesh(nm, v * D.MM, f, G.rope(), smooth=80), "DART", d.root))
    kn = Vector([x * 0.001 for x in np.array(d.P["TIE"]["knot"])])
    for (way, col), L in d.ways.items():
        n = 0; V, F, U = [], [], []
        for v, f in L: V.append(v); F.append(f + n); n += len(v); U.append(np.repeat(np.linspace(0, 1, len(v) // 10), 10))
        o = D.obj(f"dart_wires_{way}_{col}", D.mesh(f"w_{way}_{col}", np.vstack(V) * D.MM, np.vstack(F), M("wire_" + col), smooth=80), "DART", d.root); o["print_up"] = [0.0, 0.0, 1.0]
        if way == "bench": ob.setdefault("d:wires_bench", []).append(o)
        else: G_.setdefault(way, []).append(growing(o, np.concatenate(U)))
    miss = sorted((set(pl.by) | set(pl.start)) - set(ob)); print("not found:", miss, "; without a move:", sorted(set(ob) - set(pl.by) - set(pl.start)))
    mv = Movers(pl, ob); piv = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(piv); d.root.parent = piv; E.studio(0.0, 1.0); cam = E.camera((-0.30, -0.34, 0.175), (0, 0, 0.018), 72, 16.0, focus=(-0.03, -0.02, 0.03)); A, B_ = pl.down
    c0, t0, l0, f0 = np.array((-0.25, -0.31, 0.45)), np.array((0.012, 0.0, 0.088)), 62.0, np.array((-0.02, -0.02, 0.10)); key = bpy.data.objects["key"].data; e0 = key.energy; c1, t1, l1, f1 = np.array((-0.30, -0.34, 0.175)), np.array((0, 0, 0.018)), 72.0, np.array((-0.03, -0.02, 0.03))
    def fr(i):
        t = i / FPS; bpy.context.scene.frame_set(i + 10); mv.set(t, i + 10); u = ease((t - A) / B_); h = 75.0 * (1 - u); d.root.matrix_basis = D.mat(T((-80, 0, 21 + h))); piv.rotation_euler = (0, 0, math.radians(-72.0 * (1 - ease(t / (A + B_)))))
        for w, L in G_.items():
            g = grow_at(pl, w, t)
            for o in L:
                if w == "knot": o.hide_render = g <= 0; k = max(g, 0.01); o.matrix_basis = Matrix.Translation(kn) @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-kn)
                elif o.name.startswith("dart_span"): o.hide_render = g < 0.9
                else: grown(o, g)
        w = ease((t - (A - 1.6)) / (B_ + 1.6)); key.energy = e0 * (1.65 - 0.65 * w); wu = np.array((w, w, u)); cam_key(cam, tuple(c0 + (c1 - c0) * w), tuple(t0 + (t1 - t0) * wu), l0 + (l1 - l0) * w, tuple(f0 + (f1 - f0) * wu))                                                   # the aim sinks with the dart (u), not before it
    return fr


@film(12.0, blur=True)
def i_build_launcher(pl=None, eye=None):
    pl = pl or BP.launcher_plan(); w = S.World(); w = S.World(-66.0, 125.0, S.GZ); L = D.Launcher(S.DATA); tm = 1.0; J = w.m.joints(tm); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(); j = w.m.joints(tm); d.pose(root=w.M(w.m.dart(tm)))
    ob = {k: [o] for k, o in L.O.items()}; pl.by["winch_line_pack"] = pl.by["winch_drum"]
    for q in "lrm":
        o = bpy.data.objects.get("base_coil_" + q)
        if o: ob["coil_" + q] = [o]
    ob["dart"] = [d.root]; kids = [o for o in d.O.values()]; print("not found:", sorted((set(pl.by) | set(pl.start)) - set(ob)), "; without a move:", sorted(set(ob) - set(pl.by) - set(pl.start)))
    mv = Movers(pl, ob); piv = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(piv); L.root.parent = piv; d.root.parent = piv; rq = clean_rope(w.p(w.m.rope(tm))); ro = None
    if len(rq) > 2: ro = D.line_obj("rope", rq, "LINE", 1.0); ro.parent = piv; growing(ro, along(ro, rq[0]))
    E.studio(0.0, 3.4, centre=(0, 0, 0.12), key=1.3, rim=1.25, glow=0); cam = E.camera((-0.96, -0.86, 0.50), (0.0, 0, 0.195), 47, 16.0, focus=(-0.08, -0.08, 0.2)); T_ = pl.length
    def fr(i):
        t = i / FPS; bpy.context.scene.frame_set(i + 10); mv.set(t, i + 10); on = pl.place("dart", t)[0]; u = ease(t / (T_ - 0.3)); piv.rotation_euler = (0, 0, math.radians(float(OPT.get("yaw0", 150.0)) * (1 - u)))
        for o in kids: o.hide_render = not on
        if ro: grown(ro, grow_at(pl, "rope", t))
        if eye: eye(cam, t); return
        z = 1 - ease((t - 4.5) / 2.0); q = 1 - ease((t - 5.4) / 4.5); cam_key(cam, (-0.96, -0.86, 0.50 + 0.13 * z), (0.0, 0.0, 0.195 + 0.135 * z), 47 - 7.5 * q, (-0.08, -0.08, 0.2 + 0.15 * z))
    return fr


@film(10.0, blur=True)
def h_build_dart2():
    """the dart goes together in the order of the newer building page"""
    return h_build_dart(BP.dart_plan2())


@film(12.0, blur=True)
def i_build_launcher2():
    """the launcher goes together in the order of the newer building page: first on the big deck tile, then lifted off, then set down on both"""
    def eye(cam, t):
        z = ease((t - 3.35) / 1.05) * (1 - ease((t - 5.65) / 1.45)); q = 1 - ease((t - 6.4) / 4.2); cam_key(cam, (-0.96, -0.86, 0.50 + 0.10 * z), (0.0, 0.0, 0.195 + 0.100 * z), 45.5 - 6.0 * q - 6.5 * z + 8.0 * (1 - ease((t - 1.2) / 2.6)), (-0.08, -0.08, 0.2 + 0.12 * z))
    return i_build_launcher(BP.launcher_plan2(), eye)


# ---------------------------------------------------------------- j the heart of the launcher: the gear with the gap walks the sled back and lets it go
def cut_away(ob, k):
    """takes everything away that is inside the object k, for good (the cut faces get k's material)"""
    md = ob.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = k; md.solver = "EXACT"
    try: md.material_mode = "TRANSFER"
    except Exception as e: print(e)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me


class Squash:
    """the soft bumpers: pushed together by the calculated travel of the sled (how far: real; the shape of a squeezed ring: simplified)"""
    C, S_ = math.cos(math.radians(34)), math.sin(math.radians(34))
    def __init__(s, L, touch=3.0):
        s.touch = touch; s.b = []
        for q in "lr":
            o = L.O["launch_bumper_" + q]; v = verts(o); M0 = np.array(L.pos["launch_bumper_" + q]); X = v * 1000 @ M0[:3, :3].T + M0[:3, 3]; u = X[:, 0] * s.C + X[:, 2] * s.S_; h = -X[:, 0] * s.S_ + X[:, 2] * s.C; s.b.append((o, X, u, h, X[:, 1], np.linalg.inv(M0), u.min(), u.max() - 14.0))
    def set(s, sled):
        c = max(0.0, s.touch - sled)
        for o, X, u, h, y, I, u0, u1 in s.b:
            L = u1 - u0; k = np.clip((u1 - u) / L, 0, 1); m = 4 * k * (1 - k) * c / L * 0.55; U = u + k * c; hm, ym = (h.min() + h.max()) / 2, (y.min() + y.max()) / 2; H = hm + (h - hm) * (1 + m); Y = ym + (y - ym) * (1 + 0.4 * m); P = np.c_[U * s.C - H * s.S_, Y, U * s.S_ + H * s.C]; o.data.vertices.foreach_set("co", ((P @ I[:3, :3].T + I[:3, 3]) / 1000).astype(np.float32).ravel()); o.data.update()


def split_off(L, name, new, keep):
    """a second object with the faces for which keep(middle of the face in the launcher's frame, mm) is true; the first one keeps the rest"""
    import bmesh
    a = L.O[name]; b = a.copy(); b.data = a.data.copy(); b.name = "base_" + new; a.users_collection[0].objects.link(b); M = np.array(L.pos[name])
    for o, want in ((a, False), (b, True)):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if keep(M[:3, :3] @ (np.array(f.calc_center_median()) * 1000) + M[:3, 3]) != want], context="FACES"); bm.to_mesh(o.data); bm.free()
    L.O[new] = b; L.info["parts"][new] = L.info["parts"][name]; L.M0[new] = L.M0[name]; return b


def turned(name, col, c, ax=1, rough=0.24):
    """metal with the fine rings of a lathe round the axis ax through c (mm, the part's own frame)"""
    n = N(name); q = n.sep(n.mm()); a, b = [i for i in range(3) if i != ax]; x, y = n.sub(q[a], c[a]), n.sub(q[b], c[b]); r = n.math("SQRT", n.add(n.mul(x, x), n.mul(y, y))); g = n.noise(r, 9.0, 3.0, 0.7, dim="1D"); u = n.noise(n.mm(), 0.12, 3.0, 0.6)
    return n.finish(n.bsdf(base=n.mix(n.mul(g, 0.4), (*col, 1), (*[min(1, v * 1.25) for v in col], 1)), rough=n.add(rough, n.add(n.mul(n.sub(g, 0.5), 0.16), n.mul(u, 0.08))), metal=1.0, aniso=0.6, normal=n.bump(g, 0.000008, 1.0, n.bevel(0.0004))))


def only(light, objs):
    """the light shines on these things only"""
    c = bpy.data.collections.new(light.name + "_only")
    for o in objs: c.objects.link(o)
    light.light_linking.receiver_collection = c


def glow_wall(c, size, col, power, at):
    """a soft patch of light far behind the machine, so that dark parts stand out"""
    n = N("glow_wall"); p = n.obj(); d = n.vm("LENGTH", p); f = n.remap(d, 0.0, size, 1.0, 0.0, smooth=True); e = n.node("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); n.put(e.inputs[1], n.mul(n.math("POWER", f, 1.6), power)); m = n.finish(e)
    k = size * 2; o = D.obj("glow_wall", D.mesh("glow_wall", [(-k, 0, -k), (k, 0, -k), (k, 0, k), (-k, 0, k)], [[0, 1, 2, 3]], m), "ENV"); o.location = at; return o


@film(7.0)
def j_gears():
    m = Mission(); e = m.ev; r = e["release"]; w = S.World(40.6, 134.0, S.GZ); L = D.Launcher(S.DATA); d = D.Dart(); J0 = w.m.joints(e["cocked"]); J0.pop("rover"); L.set(J0, off=w.p((0, 0, 0)))
    off = ("motor_", "drum_", "winch_", "frame_ebay", "frame_pcb", "frame_perf", "frame_fuse", "base_jetson", "launch_side_r", "launch_sw_home", "s:gear", "s:motor", "s:plate", "s:third", "s:box", "s:lever home", "i:stand", "i:motor", "i:cover")          # the near side and the motor are taken away, and the near wall of the rail is cut open
    for k, o in L.O.items():
        if k.startswith(off) or (k.startswith("s:rail screw") and k.endswith("side -1")): o.hide_render = True
    b = D.Build(); b.box((-400, -200, -300), (400, 130.0, 400), G.plain("cutface", "#83888e", 0.42, bev=0.0), 0.0); k = b.make("cutter", "ENV"); k.hide_render = True; k.parent = L.root; bpy.context.view_layer.update()
    for n in ("launch_rail_front", "launch_rail_rear", "launch_gear_stub", "launch_sleeve"): cut_away(L.O[n], k)
    front = split_off(L, "launch_big_gear", "launch_big_gear_front", lambda q: q[1] < 146.4)          # the near half of the big gear (the one with the gap) gets its own light
    sq = Squash(L); rp = Rope((2000, 0)); P0 = np.array([0.0, 0.0, (87.7 - S.GZ) / 1000]); uu, ww = np.array([Squash.C, 0, Squash.S_]), np.array([-Squash.S_, 0, Squash.C])
    # film second -> second of the calculation: the pauses between the strokes of the motor are left out, the release is 1 ms for a picture
    tm = tmap([(0, 42.05), (0.9, 42.62), (0.95, 43.55), (1.85, 44.25), (1.9, 46.0), (2.7, 46.7), (2.75, 48.385), (3.1, 48.47), (3.5, r - 0.045), (3.95, r - 0.004), (4.2, r + 0.001), (5.75, e["home"] - 0.001), (6.6, e["home"] + 0.030), (7.0, e["home"] + 0.075)])
    E.studio(0.0, 1.5, centre=tuple(P0), key=float(OPT.get("key", 0.8)), rim=float(OPT.get("rim", 1.6)), glow=0); E.area("low", tuple(P0 + [0.05, -0.55, -0.22]), tuple(P0), (0.5, 0.12), float(OPT.get("low", 3.0)), (1.0, 0.95, 0.88)); cam = E.camera((0, -1, 0.3), tuple(P0), 60, float(OPT.get("f", 9.0)))
    at = lambda u, y, h: tuple(P0 + uu * u + ww * h + np.array([0, y, 0])); a = E.area("teeth", at(-0.10, -0.30, 0.20), at(0.03, 0, -0.02), (0.05, 0.40), float(OPT.get("teeth", 4.0)), (1.0, 0.87, 0.70)); only(a, [front, L.O["launch_carriage"]])
    a = E.area("bar", at(-0.12, -0.12, -0.26), at(-0.03, 0, 0), (0.30, 0.04), float(OPT.get("bar", 9.0)), (1.0, 0.87, 0.70)); only(a, [L.O["launch_carriage"]])
    for n in ("launch_sprag", "launch_backstop"):
        v = verts(L.O[n]) * 1000; L.O[n].data.materials.clear(); L.O[n].data.materials.append(turned("ring_" + n, (0.52, 0.53, 0.55), (v.min(0) + v.max(0)) / 2))
    glow_wall(P0, 0.62, (0.16, 0.27, 0.55), float(OPT.get("wall", 0.2)), at(0.10, 0.75, 0.28))
    def fr(i):
        s = i / FPS; t = tm(s); J = m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); sq.set(J["launch_carriage"]); d.pose(augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=w.M(m.dart(t))); rp.set(clean_rope(w.p(m.rope(t))))
        z = ease((s - 3.9) / 1.6); a = math.radians(float(OPT.get("below", 26.0)) - 10.0 * z); q = float(OPT.get("dist", 0.30)) + 0.05 * ease(s / 3.5) + 0.245 * z; T_ = P0 + uu * (-0.002 + 0.010 * z) + ww * (-0.016 + 0.020 * z); cam_key(cam, T_ + q * (-math.cos(a) * np.array([0, 1.0, 0]) - math.sin(a) * ww + 0.10 * uu * (1 - 2 * ease(s / 7.0))), T_, 58, P0 + np.array([0, -0.006, 0]))
    return fr


# ---------------------------------------------------------------- k the dart as glass: the skin turns clear, one sees the parts at work, the skin comes back
def glassy(mat, root, tint, edge, body=0.02, col=(0.6, 0.65, 0.7), line=0.7):
    """a copy of the material that can turn into thin smoky glass. The border between the two runs along the dart (value "front", metres from the tip); no refraction, so there is hardly any grain"""
    m = mat.copy(); m.name = mat.name + "_glass"; nt = m.node_tree; n = N.__new__(N); n.m, n.nt, n._c = m, nt, {}; out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); old = out.inputs["Surface"].links[0].from_socket
    v = n.node("ShaderNodeValue"); v.name = "front"; tc = n.node("ShaderNodeTexCoord"); tc.object = root; x = n.sep(tc.outputs["Object"])[0]; w = 0.010
    u = n.math("DIVIDE", n.sub(v.outputs[0], x), w, clamp=True); f = n.mul(n.mul(u, u), n.sub(3.0, n.mul(2.0, u)))
    g = n.geo(); c = n.math("ABSOLUTE", n.vm("DOT_PRODUCT", g.outputs["Normal"], g.outputs["Incoming"])); k = n.sub(1.0, c)
    t = n.node("ShaderNodeBsdfTransparent"); n.put(t.inputs[0], n.mix(n.math("POWER", k, 2.2), (*tint, 1), (*edge, 1))); r = n.node("ShaderNodeBsdfGlossy"); r.inputs["Color"].default_value = (1, 1, 1, 1); r.inputs["Roughness"].default_value = 0.09; b = n.node("ShaderNodeBsdfDiffuse"); b.inputs[0].default_value = (*col, 1)
    a = n.node("ShaderNodeMixShader"); n.put(a.inputs[0], n.add(0.035, n.mul(0.75, n.math("POWER", k, 4.0)))); nt.links.new(t.outputs[0], a.inputs[1]); nt.links.new(r.outputs[0], a.inputs[2])
    a2 = n.node("ShaderNodeMixShader"); a2.inputs[0].default_value = body; nt.links.new(a.outputs[0], a2.inputs[1]); nt.links.new(b.outputs[0], a2.inputs[2])
    sh = n.node("ShaderNodeBsdfTransparent"); sh.inputs[0].default_value = (0.95, 0.96, 0.97, 1); lp = n.node("ShaderNodeLightPath"); a3 = n.node("ShaderNodeMixShader"); n.put(a3.inputs[0], n.math("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"])); nt.links.new(a2.outputs[0], a3.inputs[1]); nt.links.new(sh.outputs[0], a3.inputs[2])
    e = n.node("ShaderNodeEmission"); e.inputs[0].default_value = (0.45, 0.70, 1.0, 1); n.put(e.inputs[1], n.mul(n.mul(n.mul(f, n.sub(1.0, f)), 4.0), line)); z = n.node("ShaderNodeMixShader"); n.put(z.inputs[0], f); nt.links.new(old, z.inputs[1]); nt.links.new(a3.outputs[0], z.inputs[2])
    ad = n.node("ShaderNodeAddShader"); nt.links.new(z.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Surface"]); return m, v.outputs[0]


@film(8.0)
def k_glass():
    d = D.Dart(); d.root.matrix_basis = D.mat(T((-78, 0, -4))); piv = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(piv); d.root.parent = piv; H = 0.105; piv.location = (0, 0, H)
    smoke, amber = ((0.90, 0.925, 0.95), (0.14, 0.17, 0.22)), ((1.0, 0.80, 0.60), (0.92, 0.32, 0.05), 0.07, (1.0, 0.16, 0.012)); skin = dict(ppacf=smoke, petg=((0.95, 0.97, 0.98), (0.35, 0.42, 0.50)), tpu_soft=((1.0, 0.86, 0.72), (0.90, 0.32, 0.07), 0.07, (1.0, 0.16, 0.012)), pla_drill=amber); C, front = {}, []
    for k in ("frame", "tail_plate", "cover_top", "hatch", "cover_belly", "nose", "cap_L", "cap_R", "leg_carrier", "deck", "deck2", "drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger"):
        o = d.O[k]; q = o.data.materials[0]
        if q.name not in C: C[q.name], v = glassy(q, d.root, *skin[q.name]); front.append(v)
        o.data.materials[0] = C[q.name]
    E.studio(0.0, 1.0, centre=(0, 0, 0), key=float(OPT.get("key", 1.0)), rim=float(OPT.get("rim", 1.0)), glow=0); only(E.area("pool", (0.26, 0.30, 0.75), (0.26, 0.30, 0.0), (0.25, 0.25), float(OPT.get("pool", 3.0)), (0.50, 0.70, 1.0), 95), [bpy.data.objects["floor"]]); cam = E.camera((-0.30, -0.34, 0.25), (0, 0, H), 72, 14.0); bpy.context.scene.cycles.transparent_max_bounces = 48
    pick = lambda *a: [o for k, o in d.O.items() if k in a]; two = lambda k: tuple(k.replace("*", q) for q in "LR"); warm = (1.0, 0.62, 0.30)
    G3 = dict(leg=pick("righting_leg", "leg_coupler_L", "leg_coupler_R", "leg_shaft", "n20_leg"), arm=pick("n20_deploy", "deploy_shaft", *two("coupler_*"), *two("drill_leg_*")), drill=pick(*two("drill_leg_*_motor"), *two("drill_leg_*_shaft"), *two("drill_leg_*_nut"), *two("drill_leg_*_auger"))); lamp = {}
    for k, objs in G3.items():
        a = E.area("warm_" + k, (-0.20, -0.22, H + 0.16), (0, 0, H), (0.16, 0.10), 1.0, warm); b = E.area("warm2_" + k, (0.24, -0.10, H - 0.05), (0, 0, H), (0.05, 0.20), 1.0, warm); only(a, objs); only(b, objs); lamp[k] = (a, b)
    tt = np.linspace(4.5, 6.15, 200); sp = np.minimum(np.clip((tt - 4.5) / 0.25, 0, 1), np.clip((6.15 - tt) / 0.25, 0, 1)); ang = np.r_[0, np.cumsum((sp[1:] + sp[:-1]) / 2)]; ang *= 360 / ang[-1]          # one turn of the drills, about 0.7 turns a second as in the calculation
    inside = [q for k, q in d.O.items() if q.data.materials[0].name[-6:] != "_glass" and k not in ("righting_leg", "tow_line")]
    for k, (l, sz, w_) in enumerate((((-0.26, -0.20, 0.20), (0.30, 0.10), 1.0), ((0.12, -0.34, -0.06), (0.30, 0.06), 0.6))): a = E.area(f"inside_{k}", tuple(np.array(l) + [0, 0, H]), (0, 0, H), sz, float(OPT.get("inside", 4.0)) * w_, (1.0, 0.97, 0.93)); only(a, inside); lamp.setdefault("in", []).append(a)
    a = E.area("cells", (-0.085, -0.100, H - 0.085), (0, 0, H - 0.013), (0.32, 0.10), 1.0, (0.86, 0.92, 1.0)); only(a, pick("cell_1", "cell_2", "contacts_front_spring", "contacts_mid_strip", "contacts_rear_plate", "capacitor")); lamp["in"].append(a)
    n = FILMS["k_glass"][1]; up = lambda s, a, b: ease((s - a) / (b - a)); P = float(OPT.get("warm", 5.0))
    def fr(i):
        s = i / FPS; piv.rotation_euler = (0, 0, math.radians(float(OPT.get("a0", 0.0))) + 2 * math.pi * i / n)
        x = -0.012 + 0.200 * (up(s, 0.6, 1.9) - up(s, 6.8, 7.9))
        for v in front: v.default_value = x
        leg = 178 * (up(s, 2.8, 4.0) - up(s, 6.35, 7.4)); pod = 49.75 * (up(s, 3.9, 4.7) - up(s, 6.1, 6.75)); a = float(np.interp(s, tt, ang))
        d.pose(leg=leg, podL=pod, podR=pod, augL=-a, augR=a)                     # going in: left drill left-hand thread, right drill right-hand (check_drill_hand.py)
        for k, (p, q, r, h) in dict(leg=(2.4, 2.9, 3.9, 4.3), arm=(3.6, 4.0, 4.6, 5.0), drill=(4.4, 4.8, 6.0, 6.5)).items():
            y = up(s, p, q) - up(s, r, h)
            for j, l in enumerate(lamp[k]): l.data.energy = max(1e-6, P * y * (1.0, 0.5)[j]); l.hide_render = y <= 0
        y = up(s, 1.0, 2.2) - up(s, 6.8, 7.6)
        for j, l in enumerate(lamp["in"]): l.data.energy = max(1e-6, float(OPT.get("inside", 4.0)) * (1.0, 0.6, 1.0)[j] * y); l.hide_render = y <= 0
        z = up(s, 2.1, 3.1) - up(s, 7.0, 7.95); D_ = 1.0 + 0.50 * z; tg = np.array([0, 0, H - 0.006 * z + 0.060 * (up(s, 2.5, 3.2) - up(s, 3.55, 4.2) + up(s, 6.3, 6.8) - up(s, 7.0, 7.6))]); cam_key(cam, tuple(tg + np.array([-0.29, -0.33, 0.150]) * D_), tuple(tg), 72, (-0.02, -0.03, H + 0.005))
    return fr


# ---------------------------------------------------------------- m the launcher as glass: plates and rail turn clear, one sees a draw, the shot and the line coming in, then the plates come back
@film(8.0)
def m_glass_launcher():
    m = Mission(); e = m.ev; w = S.World(-66.0, 125.0, S.GZ); L = D.Launcher(S.DATA); d = D.Dart(); piv = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(piv); L.root.parent = piv; d.root.parent = piv; C, front = {}, []; H = 0.2
    skins = dict(pla_blue=((0.86, 0.91, 1.0), (0.06, 0.16, 0.62), 0.03, (0.05, 0.16, 0.75), 0.6), pla_grey=((0.93, 0.945, 0.96), (0.22, 0.25, 0.29), 0.02, (0.6, 0.65, 0.7), 0.6))
    for k in ("launch_side_l", "launch_side_r", "launch_rail_rear", "launch_rail_front", "launch_spacer_big", "launch_spacer_drive", "winch_frame", "winch_bracket", "winch_idler_bar", "motor_plate", "frame_ebay", "frame_ebay_lid"):
        o = L.O[k]; q = o.data.materials[0]
        if q.name not in C: C[q.name], v = glassy(q, L.root, *skins[q.name]); front.append(v)
        o.data.materials[0] = C[q.name]
    for n in ("launch_sprag", "launch_backstop"):
        v = verts(L.O[n]) * 1000; L.O[n].data.materials.clear(); L.O[n].data.materials.append(turned("ring_" + n, (0.52, 0.53, 0.55), (v.min(0) + v.max(0)) / 2))
    E.studio(0.0, 3.2, centre=(0, 0, 0.12), key=float(OPT.get("key", 0.9)), rim=float(OPT.get("rim", 1.3)), glow=0); cam = E.camera((-0.96, -0.86, 0.5), (0, 0, H), 47, 16.0); bpy.context.scene.cycles.transparent_max_bounces = 64
    pick = lambda *a: [L.O[k] for k in a if k in L.O]; lamp = {}
    for k, objs in dict(draw=pick("launch_big_gear", "launch_drive_gear", "launch_sprag", "launch_backstop", "launch_sleeve", "launch_gear_stub", "launch_carriage", "launch_carriage_yoke"), reel=pick("winch_gear", "winch_idler_1", "winch_idler_2", "winch_idler_3", "winch_shaft", "winch_collar", "winch_drum", "winch_line_pack", "drum_coupler")).items():
        a = E.area("warm_" + k, (-0.55, -0.75, H + 0.50), (0, 0, H), (0.40, 0.30), 1.0, (1.0, 0.70, 0.42)); b = E.area("warm2_" + k, (0.70, -0.55, H - 0.02), (0, 0, H), (0.15, 0.60), 1.0, (1.0, 0.70, 0.42)); only(a, objs); only(b, objs); lamp[k] = (a, b)
    # the draw without the pauses of the motor: the moment of the calculation follows the turning of the drive gear
    g = np.linspace(e["cock0"], e["release"] - 0.004, 9000); q = np.array([m.joints(t)["launch_drive"] for t in g]); q = np.maximum.accumulate(q); keep = np.r_[True, np.diff(q) > 1e-6]; g, q = g[keep], q[keep]; q0, q1, q2 = q[0], q[-1], m.joints(e["fire_end"])["launch_drive"]
    TJ = tmap([(4.1, e["release"] - 0.004), (4.25, e["release"] + 0.002), (4.80, e["home"]), (5.15, e["home"] + 0.055), (5.40, e["home"] + 0.17)]); TR = tmap([(5.55, e["reel0"] - 0.02), (5.85, e["reel0"] + 0.45), (6.30, 121.5), (7.55, e["seated"]), (8.0, e["seated"] + 0.3)])
    base = m.joints(e["cock0"]); gear = {"drum_main": 1.0, "winch_shaft": 1.5, "winch_idler_1": -15 / 13, "winch_idler_2": 15 / 13, "winch_idler_3": -15 / 13, "motor_pinion": -2.75, "motor_wheel": -2.75}; turns = (q2 - q0) + 720.0; qh = m.joints(e["home"])["launch_drive"]      # turns: the way back while the line is wound in, much shorter than in reality, so that shaft and gears end as they began
    ropeA, ropeB = m.rope(float(TJ(5.40))), m.rope(e["reel0"]) - np.array([m.joints(e["reel0"])["rover"], 0, 0]); rp = Rope((0, 300)); n = FILMS["m_glass_launcher"][1]; up = lambda s, a, b: ease((s - a) / (b - a)); drum1 = m.joints(float(TJ(5.40)))["winch_drum"] - m.joints(float(TJ(4.1)))["winch_drum"]; P = float(OPT.get("warm", 14.0))
    free = -(drum1 - 1.5 * turns) % 360.0                                       # so much further the empty drum runs out, unseen in the blur, so that the end fits the start
    def fr(i):
        s = i / FPS; x = -0.36 + 0.70 * (up(s, 0.4, 1.6) - up(s, 6.8, 7.9)); drum = 0.0; hide = False
        for v in front: v.default_value = x
        if s < 4.1: a = q0 + (q1 - q0) * float(np.interp(s, [0.9, 1.3, 3.7, 4.1], [0, 0.07, 0.94, 1.0])); t = float(np.interp(a, q, g)); shift = 0.0
        elif s < 5.40: t = float(TJ(s)); a = m.joints(t)["launch_drive"] if s < 4.8 else qh + (q2 - qh) * float(np.interp(s, [4.8, 5.3, 5.6], [0, 0.72, 1.0])); drum = m.joints(t)["winch_drum"] - m.joints(float(TJ(4.1)))["winch_drum"]; shift = 0.0
        else: t = max(float(TR(s)), e["reel0"] - 0.02); a = q2; drum = drum1 + free * up(s, 5.40, 5.55); shift = m.joints(t)["rover"]; hide = s < 5.95
        J = m.joints(t); J.pop("rover"); back_ = turns * float(np.interp(s, [5.7, 5.95, 7.3, 7.6], [0, 0.07, 0.92, 1.0])); a = a if s < 5.40 else qh + (q2 - qh) * float(np.interp(s, [4.8, 5.3, 5.6], [0, 0.72, 1.0])); main = a - q0 - back_
        for k, r in gear.items(): J[k] = base[k] + r * main
        J["launch_sleeve"] = base["launch_sleeve"] + main; J["launch_drive"] = a; J["launch_big_gear"] = base["launch_big_gear"] - (a - q0) * 360.0 / (q2 - q0); J["winch_drum"] = base["winch_drum"] + drum - 1.5 * back_; J["winch_collar"] = J["winch_shaft"]; J["winch_collar_slide"] = -5.5 * (up(s, 0.7, 0.95) - up(s, 5.45, 5.65)); L.set(J, off=w.p((0, 0, 0)))
        Q = m.dart(t).copy(); Q[0, 3] -= shift; d.pose(leg=J["dart_leg"], podL=J["dart_pod_L"], podR=J["dart_pod_R"], augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=w.M(Q))
        for o in d.O.values(): o.hide_render = hide
        r_ = m.rope(t) - np.array([shift, 0, 0]); r_ = ropeA + (ropeB - ropeA) * up(s, 5.40, 5.85) if 5.40 <= s < 5.85 else r_; rp.set(clean_rope(w.p(r_)))
        if rp.o: rp.o.parent = piv
        for k, (p1, p2, p3, p4) in dict(draw=(0.9, 1.6, 4.9, 5.6), reel=(5.2, 5.8, 7.0, 7.7)).items():
            y = up(s, p1, p2) - up(s, p3, p4)
            for j, l in enumerate(lamp[k]): l.data.energy = max(1e-6, P * y * (1.0, 0.5)[j]); l.hide_render = y <= 0
        piv.rotation_euler = (0, 0, math.radians(float(OPT["yaw"]) if "yaw" in OPT else -14 + 96.0 * i / n + 130.0 * up(s, 0.1, 2.1) + 134.0 * up(s, 4.9, 6.7)))          # quickly to the side of the big gear, slowly during the draw and the shot, quickly to the side of the winch
        z = up(s, 1.0, 2.2) - up(s, 4.6, 5.4); y = up(s, 4.6, 5.6) - up(s, 6.9, 7.9); tg = np.array([0, 0, H - 0.010 + 0.020 * y]); D_ = 1.07 - 0.13 * z + 0.12 * y; cam_key(cam, tuple(tg + np.array([-0.90, -0.95, 0.26]) * D_), tuple(tg), float(OPT.get("lens", 50)), (-0.06, -0.08, H))
    return fr


# ---------------------------------------------------------------- second version of the films outside: real trees, a stand-in rover, a line one can see against the sky
EXTRA = []                                                                # places (m) that have to be drawn in every picture of a film with a standing camera
CORD = "#e25d08"


def _meadow2(f, clear, dense=1.0, track=None, h=11.0, haze=430.0):
    k = E.horizon; E.horizon = lambda **kw: None; g = E.far_grass; E.far_grass = lambda a: g(a, 330.0)
    try: S.meadow(f, clear=clear, dense=dense, film=True, track=track)
    finally: E.horizon, E.far_grass = k, g
    O2.field_haze(haze); O2.woods(h=h, haze=haze)


def _anchor2(t, x0, front, trees=11.0, seed=3, crumbs=46000):
    """the dart in the soil and the rover's ground. x0: the rover's place (m)"""
    G.rope(col=CORD); w, d, X, j, t = S.anchored(t); f, en = S.field_anchor(d, X, 50.0, seed=seed, more=O2.NOSE); f.crumbs(crumbs, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000)); O2.nose_clods(f); py = (O2.MIDY - w.o[1]) / 1000; press = O2.soft_ground(f, x0, py, front, x0 - 1.1, x0 + 1.35); _meadow2(f, 0.36, track=(0.03, 0.42), h=trees); return w, d, f, press, py


def _on_rover(w, t):
    L = S.launcher_at(w, t, block=False); return L, O2.Rover()


@film(6.0, still=(1.0, 1.05, 0.55, 0.6))
def f_pull2():
    """the last 42 cm of the pull at the calculated speed: the line goes tight in slow motion, then the rover rolls"""
    m = Mission(near=S.NEAR); e = m.ev; end = m.joints(e["rover1"])["rover"]; way = 420.0; z = lambda v: (v - 6216.888) / 1000; w, d, f, press, py = _anchor2(e["tension40"], z(end - way), z(end - way) + 0.092); E.sun_sky(float(OPT.get("az", 292.0)), float(OPT.get("el", 17.0)), 4.4, 1.0); t0 = e["tow0"]; L, rv = _on_rover(w, t0); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")})
    v = lambda q: np.array([float(x) for x in q.split(",")]); cam = E.camera(tuple(v(OPT.get("cam", "0.55,-0.45,0.17"))), tuple(v(OPT.get("tgt", "-0.739,0.097,0.085"))), float(OPT.get("lens", 35)), float(OPT.get("f", 20)), focus=tuple(v(OPT.get("focus", "-0.55,0.0,0.08")))); rp = O2.Line2(cam)
    r0 = e["rover0"]; g = np.linspace(r0, e["rover1"], 4000); gx = np.array([m.joints(q)["rover"] for q in g]); tr = float(np.interp(gx[0] + way, gx, g)); tm = tmap([(0, t0 - 0.1), (0.3, t0), (0.9, e["taut"]), (1.8, e["tension40"]), (1.9, r0), (1.9 + tr - r0, tr), (6.0, tr + 0.01)]); EXTRA.append(np.array([(z(end) + a, py + b, 0.0) for a in (-0.6, 0.45) for b in (-0.3, 0.3)]))
    def fr(i):
        t = tm(i / FPS); J = m.joints(t); go = J.pop("rover") - gx[0]; S.dart_at(w, d, t); x = end - way + go; L.set(J, off=w.p((x, 0, O2.LIFT))); rv.set(np.array([x, 0, S.GZ]) - w.o, go); press(z(x) + 0.092); q = w.p(O2.rope_up(m, t, x - gx[0] - go)); rp.set(clean_rope(q), q[33])
    return fr


@film(7.5, still=(1.0, 1.04, 0.5, 0.5))
def g_home2():
    """the dart comes home, seen from beside the rover: the winch turns close by, the sun is on our side"""
    m = Mission(near=S.NEAR); e = m.ev; end = m.joints(e["rover1"])["rover"]; z = lambda v: (v - 6216.888) / 1000; w, d, f, press, py = _anchor2(e["tension40"], z(end) - 0.42, z(end) + 0.092); E.sun_sky(float(OPT.get("az", 292.0)), float(OPT.get("el", 17.0)), 4.4, 1.0); t0 = e["release0"]; L, rv = _on_rover(w, t0); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")})
    v = lambda q: np.array([float(x) for x in q.split(",")]); cam = E.camera(tuple(v(OPT.get("cam", "-3.30,-1.25,0.42"))), tuple(v(OPT.get("tgt", "-2.05,-0.25,0.31"))), float(OPT.get("lens", 30)), float(OPT.get("f", 16)), focus=tuple(v(OPT.get("focus", "-2.2,-0.15,0.3")))); tm = tmap([(0, t0 - 0.2), (0.3, t0), (4.4, e["release1"]), (4.8, e["reel0"]), (7.5, e["reel1"])]); rp = O2.Line2(cam); rv.set(np.array([end, 0, S.GZ]) - w.o, 420.0)
    def fr(i): t = tm(i / FPS); S.dart_at(w, d, t); J = m.joints(t); x = J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT))); q = w.p(O2.rope_up(m, t)); rp.set(clean_rope(q), q[33])
    return fr


def _opt(k, a): return tuple(float(x) for x in OPT.get(k, a).split(","))


@film(6.0, still=(1.0, 1.05, 0.6, 0.4))
def b_shot2():
    """the shot from the stand-in rover's deck, in slow motion"""
    G.rope(col=CORD); w = S.World(-66.0, 144.5, S.GZ - O2.LIFT); e = w.m.ev; L = D.Launcher(S.DATA); rv = O2.Rover(); g = np.array([66.0, -144.5, 0.0]); rv.set(g, 0.0); d = D.Dart(inside=True, wires=True); px, py = 0.066, (O2.MIDY - 144.5) / 1000
    f = E.Field(5, near=(0.55, 0.55), step=0.003); f.build(); f.crumbs(42000, R=1.0, smax=0.011, stones=900, straws=600); O2.soft_ground(f, px, py, px + 0.092, px - 1.1, px + 1.35); _meadow2(f, 0.60, 1.7); E.sun_sky(float(OPT.get("az", 300.0)), float(OPT.get("el", 16.0)), 4.2, 1.0)
    cam = E.camera(_opt("cam", "0.70,-1.48,0.37"), _opt("tgt", "0.20,-0.04,0.350"), float(OPT.get("lens", 31)), float(OPT.get("f", 9)), focus=_opt("focus", "0.10,-0.10,0.40")); r = e["release"]; tm = tmap([(0, r - 0.35), (1.2, r - 0.004), (3.8, e["sep"]), (6.0, e["sep"] + 0.043)]); rp = O2.Line2(cam, 2.2)
    def fr(i): t = tm(i / FPS); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); q = w.p(w.m.rope(t)); rp.set(clean_rope(q), q[33])
    return fr


@film(5.0, blur=True)
def c_flight2():
    """the flight from the rover's deck: first one looks back along the line, the rover gets smaller; then the camera swings to the dart's side"""
    G.rope(col=CORD); m = Mission(); e = m.ev; gz = S.GZ - O2.LIFT; F = Flight(m, ground=gz, T=None); print("flight %.2f m, %.2f s, highest %.2f m" % (F.range, F.T, F.apex)); d = D.Dart(); tm = tmap([(0, 0.05), (5.0, F.T - 0.012)]); cam = E.camera((0, -1, 0), (0, 0, 0), 60, 7.0); rp = O2.Line2(cam); cg = lambda t: (F.at(t)[0] @ [80, 0, 0, 1])[:3]; py = O2.MIDY / 1000
    f = E.Field(9, near=(0.4, 0.4), step=0.005); f.build(); O2.soft_ground(f, 0.0, py, 0.092, -1.1, 1.35); free = lambda x, y: np.clip((np.maximum(np.abs(y - py) - 0.42, x - 1.1) + 0.10 * f._s(f.a2, x * 5, y * 5, 0.02)) / 0.3, 0, 1)
    f.grass(54000, (-7.5, 7.5, -3.5, 7.5), lambda x, y: (0.55 + 0.45 * (f._s(f.a2, x * 3, y * 3, 0.02) > -0.6)) * free(x, y), 0.055, 26, 31, "grass_mid", 0.7, 1.4, 0.035, 0.0026); E.far_grass(7.5, 330.0); O2.field_haze(); O2.woods(); E.sun_sky(float(OPT.get("az", 300.0)), float(OPT.get("el", 16.0)), 4.4, 1.0)
    L = D.Launcher(S.DATA); rv = O2.Rover(); rv.set(np.zeros(3), 0.0); car = bpy.data.objects.new("carrier", None); D.coll("ENV").objects.link(car); L.root.parent = car; rv.root.parent = car; en = S.env_objects(); at = lambda t: Matrix.Translation(Vector(-(cg(t) - [0, 0, gz]) / 1000))
    def fr(i):
        s = i / FPS; t = tm(s); X, line = F.at(t); c = cg(t); d.pose(root=T(-c) @ X); J = m.joints(e["sep"] + t); J.pop("rover"); L.set(J, off=(0, 0, -gz)); bpy.context.scene.frame_set(i + 10); A, B = at(tm(s - 0.5 / FPS)), at(tm(s + 0.5 / FPS))
        for q in en: S.keyed(q, i + 10, A, B)
        q = line - c; b = -q[33] / np.linalg.norm(q[33]); u = ease(np.clip((s - 1.7) / 3.3, 0, 1)); a = math.radians(-13 - 1.6 * s - 85 * u); el0, el1 = math.asin(np.clip(b[2], -1, 1)) + math.radians(9), math.radians(1.5); el = el0 + (el1 - el0) * u; k = 0.66 - 0.04 * u; h = (c[2] - gz) / 1000; z = max(k * math.sin(el), 0.07 - h)
        cam_key(cam, (k * math.cos(el) * math.cos(a), k * math.cos(el) * math.sin(a), z), tuple(-b * 0.11 * (1 - u) + np.array([-0.035, 0, 0]) * u), 40 + 16 * u, (0, 0, 0)); rp.set(clean_rope(q), q[33])
    return fr


def blurred(ob, i, pose, s, h=0.25):
    """motion blur for objects that are put in their place by pose(second): ob: the objects, i: picture, h: half the opening time in pictures"""
    A = []
    for q in (s - h / FPS, s + h / FPS): pose(q); A.append([o.matrix_basis.copy() for o in ob])
    pose(s)
    for o, a, b in zip(ob, *A):
        if max(abs(a[r][c] - b[r][c]) for r in range(3) for c in range(4)) > 2e-5: S.keyed(o, i + 10, a, b)
        elif o.animation_data: o.animation_data_clear(); o.matrix_basis = a


class Shots:
    """a film of a few standing cameras. Each camera sees a picture GRID times as large as the film's; the film shows a window of it, which wanders and gets smaller (pan and push without
    computing the field again). The background is computed once for each camera, without anything that moves"""
    def __init__(s, parts):
        """parts: (first picture, last picture, GRID, ((second, middle x, middle y, size), ...)[, "last"]): place and size of the window, 1 = the whole large picture. last: the background shows
        the ground as it is in the last picture of the part, not in the first"""
        s.parts = parts; s.K = []
        for q in parts:                                                              # a soft way through the places, without a stop in between
            K = np.array(q[3], float); h = np.diff(K[:, 0]); d = np.diff(K[:, 1:], axis=0) / h[:, None]; g = np.zeros((len(K), 3)); g[0] = d[0] * 0.8
            for j in range(1, len(K) - 1): g[j] = np.where(d[j - 1] * d[j] > 0, 2 * d[j - 1] * d[j] / np.where(np.abs(d[j - 1] + d[j]) > 1e-12, d[j - 1] + d[j], 1), 0)
            s.K.append((K, h, g))
    def part(s, i): return next(k for k, q in enumerate(s.parts) if q[0] <= i <= q[1])
    def grid(s, i): return s.parts[s.part(i)][2]
    def plate(s, i): q = s.parts[s.part(i)]; return q[1] if len(q) > 4 and q[4] == "last" else q[0]
    def window(s, i):
        K, h, g = s.K[s.part(i)]; t = i / FPS; j = int(np.clip(np.searchsorted(K[:, 0], t, "right") - 1, 0, len(K) - 2)); u = min(max((t - K[j, 0]) / h[j], 0.0), 1.0); x, y, z = K[j, 1:] * (2 * u ** 3 - 3 * u * u + 1) + K[j + 1, 1:] * (3 * u * u - 2 * u ** 3) + h[j] * (g[j] * (u ** 3 - 2 * u * u + u) + g[j + 1] * (u ** 3 - u * u))
        x, y = float(np.clip(x, z / 2, 1 - z / 2)), float(np.clip(y, z / 2, 1 - z / 2)); return x - z / 2, y - z / 2, float(z)


@film(8.0, blur=True, still="shots")
def g_home3():
    """the drills turn back and fold in, the line drags the dart home; then beside the rover: it is lifted by its tail, goes over the roller and down into the rail"""
    m = Mission(near=S.NEAR); e = m.ev; H = O2.Higher(m); end = m.joints(e["rover1"])["rover"]; CUT = 90; c = CUT / FPS; G.rope(col=CORD); w, d, X, j, t0 = S.anchored(e["release0"]); sc = lambda q: w.p(q) / 1000.0; x0, py = float(sc([end, 0, 0])[0]), float(sc([0, O2.MIDY, 0])[1])
    CAMS = (((0.42, -0.43, 0.205), (-0.60, 0.02, 0.045), 28), ((-1.42, -0.92, 0.800), (-1.92, 0.05, 0.300), 26))          # place, target, lens of the two cameras (sounds/cues.py reads this line, CUT and the times)
    tm = tmap([(0, e["release0"]), (2.05, e["release1"] - 2.1), (2.50, e["release1"]), (2.56, e["reel0"]), (2.64, e["reel0"] + 0.10), (2.74, e["reel0"] + 0.36), (c - 0.0001, 111.5), (c, 114.75), (4.20, e["reel1"]), (4.22, e["approach0"]), (4.50, 118.1),
               (5.36, H.t1 - 0.55), (5.50, H.t1), (6.35, H.t2), (6.95, 131.1), (7.62, e["seated"]), (8.0, e["seated"] + 0.3)]); half = 0.5 / FPS; part = lambda s, i: min(max(s, 0.0 if i < CUT else c), c - 0.0002 if i < CUT else 8.0); ta = lambda s: tm(s)
    q = np.linspace(e["reel0"], H.t1, 500); root = np.array([sc(H.dart(t)[:3, 3])[:2] for t in q]); tail = np.array([sc((H.dart(t) @ [160.0, 0, 0, 1])[:3])[:2] for t in q]); xl = float(np.interp(H.lift0, q, tail[:, 0])); xe = float(root[-1, 0]); front = lambda t: float(np.interp(t, q, np.minimum(np.where(q < H.lift0, tail[:, 0], 9.0), root[:, 0]))) if t > q[0] else float(tail[0, 0]); fx = np.minimum.accumulate([front(t) for t in q]); front = lambda t: float(np.interp(t, q, fx))
    way = np.vstack([[[root[0, 0] + 0.05, root[0, 1]]], root, [[root[-1, 0] - 0.2, root[-1, 1]]]]); en = S.entry(d, X, j["dart_pod_L"]); hp = 0.0095; heaps_ = [(q_[0] - 0.002, q_[1], 0.024, hp) for q_ in en] + [(q_[0] + 0.014, q_[1] + k * 0.010, 0.017, hp * 0.7) for q_, k in zip(en, (1, -1))] + list(O2.NOSE)
    f = O2.Way(3, near=(0.5, 0.42), heaps=heaps_, flat=[(-0.085, 0.045, -0.013, 0.013, -0.0012, 0.03), (-0.092, -0.06, -0.02, 0.02, -0.002, 0.02)], way=way, high=0.0074); f.build(); f.crumbs(46000, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000)); O2.nose_clods(f); O2.soft_ground(f, x0, py, x0 + 0.092, x0 - 0.95, -0.33, step=0.0032, clods=11000, tuck=True); _meadow2(f, 0.36, 1.6, track=(0.03, 0.42)); far = bpy.data.objects["farfield"].data
    for k in range(len(far.vertices) // 3): far.vertices[k].co.z = -0.08                      # the edge of the far green goes under the field: no dark gap from a high camera
    E.sun_sky(float(OPT.get("az", 292.0)), float(OPT.get("el", 17.0)), 4.4, 1.0)
    R_ = float(d.P["R_OUT"]) / 1000.0; wide = lambda x: np.where(np.asarray(x) > xl, 0.0168, 0.0060 + 0.0060 * np.clip((np.asarray(x) - xe) / (xl - xe), 0, 1)); tr = O2.Trail(f, wide, 0.0002, R_, float(tail[0, 0]) + 0.05, holes=[tuple(q_) for q_ in en])
    L, rv = _on_rover(w, e["release0"]); rv.set(np.array([end, 0, S.GZ]) - w.o, 420.0); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); A = [d.root] + [d.g[k] for k in ("podL", "podR", "augL", "augR")]
    def dart(s): t = ta(s); J = m.joints(t); d.pose(leg=J["dart_leg"], podL=J["dart_pod_L"], podR=J["dart_pod_R"], augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=w.M(H.dart(t)))
    def base(s): J = H.joints(ta(s)); x = J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT)))
    fall = O2.Falling(d, f, en, (0.0, 2.05)); fall.learn(dart); cam = E.camera(CAMS[0][0], CAMS[0][1], CAMS[0][2], 16.0); rp = O2.Line2(cam)
    sh = Shots([(0, CUT - 1, float(OPT.get("gridA", 1.45)), ((0.0, 0.69, 0.67, 0.62), (1.9, 0.675, 0.665, 0.60), (2.5, 0.65, 0.65, 0.60), (c + 0.1, 0.43, 0.350, 0.60))), (CUT, 191, float(OPT.get("gridB", 1.6)), ((c, 0.525, 0.57, 0.95), (4.6, 0.405, 0.555, 0.76), (5.5, 0.36, 0.495, 0.67), (6.6, 0.35, 0.40, 0.63), (8.0, 0.335, 0.40, 0.56)), "last")]); ways = [set(), set()]
    for k, q_ in enumerate((np.linspace(0, c - 0.001, 5), np.linspace(c, 8.0, 7))):              # what turns or moves on the launcher in each part; all the rest of launcher and rover belongs to the background
        base(q_[0]); first = {o.name: o.matrix_basis.copy() for o in L.O.values()}
        for v in q_[1:]: base(v); ways[k] |= {o.name for o in L.O.values() if max(abs(o.matrix_basis[a][b] - first[o.name][a][b]) for a in range(3) for b in range(4)) > 2e-5}
    print("turning parts:", len(ways[0]), len(ways[1]))
    def fr(i):
        s = i / FPS; k = int(i >= CUT); lim = lambda q_: part(q_, i); t = ta(s)
        if fr.k != k:
            for c_ in ("BASE",):
                for o in bpy.data.collections[c_].objects:
                    if o.name in ways[k]: o.pop("static", None)
                    else: o["static"] = 1
            fr.k = k
        cam_key(cam, *CAMS[k], ((0.0, -0.02, 0.04), (-1.98, 0.05, 0.30))[k]); cam.data.dof.aperture_fstop = (18.0, 11.0)[k]
        blurred(A, i, lambda q_: dart(lim(q_)), s); blurred(list(L.O.values()), i, lambda q_: base(lim(q_)), s); bpy.context.scene.frame_set(i + 10); fr.rope = clean_rope(w.p(H.rope(t))); rp.set(fr.rope, w.p(H.rope(t))[33]); hole = up_(s, 0.5, 2.0); tr.set(front(t), hole); fall.set(s)
    def changed(i):
        """groups of points round everything that is not as in the background picture"""
        bpy.context.view_layer.update(); t = ta(i / FPS); mv = list(moving()); G_ = [np.vstack([points(o) for o in mv if o.name.startswith("dart")])] + [points(o) for o in mv if o.name.startswith("base")]; a, b = sorted((front(t), front(ta(sh.plate(i) / FPS)))); G_ += [tr.seen(u, u + 0.10) for u in np.arange(a, b, 0.10)] if b - a > 1e-5 else []
        if i < CUT: G_.append(np.vstack([fall.P, [(a + k, b + n_, z) for a, b in en for k in (-0.03, 0.03) for n_ in (-0.03, 0.03) for z in (0, 0.012)]]))
        return G_, fr.rope * 0.001
    fr.shots, fr.changed, fr.k = sh, changed, None; return fr


def up_(s, a, b): return ease((s - a) / (b - a))


def turning(col, name, poses, set_):
    """which objects of a machine stand still in all these poses: they belong to the background. The others keep moving"""
    first = None; mv = set(); obs = [o for o in bpy.data.collections[col].objects if o.type == "MESH"]
    for q in poses:
        set_(q); bpy.context.view_layer.update(); m = {o.name: np.array(o.matrix_world) for o in obs}
        if first is None: first = m
        else: mv |= {k for k in m if np.abs(m[k] - first[k]).max() > 2e-5}
    for o in obs:
        if o.name in mv or o.name.startswith("dart_span"): o.pop("static", None)
        else: o["static"] = 1
    return mv


@film(6.0, blur=True, still="shots")
def e_drills2():
    """both arms swing down, the drills turn and go into the soil, which comes up round them. The body lies still, the line lies slack behind it, far away stands the rover"""
    m = Mission(near=S.NEAR); e = m.ev; t0, t1 = e["deploy0"], e["anchored"]; CAMS = (((0.33, -0.33, 0.175), (-0.15, -0.045, 0.045), 27), ((0.060, -0.215, 0.080), (0.001, -0.020, 0.0170), 39)); CUT = 32; c = CUT / FPS; x0 = (S.NEAR - 6216.888) / 1000; full = m.joints(t1)["dart_pod_L"]
    tm = tmap([(0, t0 - 0.03), (0.12, t0), (5.7, t1), (6.0, t1 + 0.3)]); ang = lambda s: m.joints(tm(s))["dart_pod_L"]
    G.rope(col=CORD); w, d, X, j, t = S.anchored(t1); at = lambda side, g: S.entry(d, X, max(g, 19.0))[side]; own = [(*(at(k, g) - (0.002, 0)), 0.018, h) for g, h in ((21, 0.0042), (26, 0.0050)) for k in (0, 1)]; f, en = S.field_anchor(d, X, 50.0, seed=3, more=own + list(O2.NOSE)); own = own + list(f.heaps[:4])
    f.crumbs(46000, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000)); O2.nose_clods(f); py = (O2.MIDY - w.o[1]) / 1000; O2.soft_ground(f, x0, py, x0 + 0.092, x0 - 1.1, x0 + 1.35); _meadow2(f, 0.36, track=(0.03, 0.42), h=11.0)
    L, rv = _on_rover(w, t1); J_ = m.joints(t1); rx = J_.pop("rover"); L.set(J_, off=w.p((rx, 0, O2.LIFT))); rv.set(np.array([rx, 0, S.GZ]) - w.o, 0.0); E.sun_sky(float(OPT.get("az", 292.0)), float(OPT.get("el", 17.0)), 4.4, 1.0)
    if "cam" in OPT: CAMS = (CAMS[0], (_opt("cam", ""), _opt("tgt", ""), float(OPT["lens"])))
    cs = [E.camera(a, b, c, k, focus=v) for (a, b, c), k, v in zip(CAMS, (16.0, float(OPT.get("f", 16))), ((0.0, -0.03, 0.03), (-0.01, -0.034, 0.012)))]; q = w.p(O2.rope_up(m, t1, 0.0)); [O2.Line2(c).set(clean_rope(q), q[33], name=n) for c, n in zip(cs, ("rope_a", "rope_b"))]; lines = [o for o in bpy.data.objects if o.name.startswith("rope_")]
    H = HeapsOne(f, own, ("clods", "clods3")); A = [d.g[k] for k in ("podL", "podR", "augL", "augR")]; when = [(19, 26)] * 2 + [(23, 33)] * 2 + [(30, 48)] * 4
    def dart(s): j = m.joints(tm(s)); d.pose(leg=j["dart_leg"], podL=j["dart_pod_L"], podR=j["dart_pod_R"], augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=X)
    turning("DART", "dart", (0.0, 2.0, 5.0), dart); fall = O2.Falling(d, f, en, (0.95, 5.5), ride=0, jump=450, up=(0.25, 0.75), place=lambda k, s: at(k, ang(s)))
    sh = Shots([(0, CUT - 1, float(OPT.get("gridA", 1.5)), ((0.0, 0.475, 0.46, 0.95), (1.36, 0.57, 0.53, 0.70)), "last"), (CUT, 143, float(OPT.get("gridB", 0.96)), ((1.33, 0.49, 0.5, 0.98), (6.0, 0.475, 0.51, 0.90)), "last")])
    for c_ in ("BASE", "LINE"):
        for o in bpy.data.collections[c_].objects:
            o["static"] = 1
    fall.set(6.0); fall.size[np.linalg.norm((fall.all[0] - np.array([q[0] for q in fall.J]))[:, :2], axis=1) > 0.026] = 0.0; fall.set(6.0); done = fall.all          # without the few that would fly far
    def fr(i):
        s = i / FPS; p = sh.part(i); bpy.context.scene.camera = cs[p]; g = ang(s); k = min(1.0, max(0.0, (g - 17) / 26)); blurred(A, i, dart, s); bpy.context.scene.frame_set(i + 10); fall.set(s); H.set([ease((g - a) / (b - a)) for a, b in when]); d.set_dirt(0.10, 0.0, {q: 0.10 + 0.65 * k for q in ("drill_leg_L_auger", "drill_leg_R_auger")})
        for o in lines: o.hide_render = o.name[:6] != ("rope_a", "rope_b")[p]
    def changed(i):
        """groups of points round what is not as in the background picture; from near by the body hides the far drill"""
        bpy.context.view_layer.update(); g = ang(i / FPS); up = lambda P: P[P[:, 2] > -0.006]; ob = [o for o in moving() if o.name.startswith("dart")]; G_ = [up(np.vstack([points(o) for o in ob if side in o.name])) for side in (("_L", "_R") if i < CUT else ("_L",))]
        for (a, b, q, _), u in zip(own, H.last):
            if u < 0.999 and (i < CUT or b < 0): G_.append(np.array([(a + x, b + y, z) for x in (-1.3 * q, 1.3 * q) for y in (-1.3 * q, 1.3 * q) for z in (0, 0.010)]))
        (P, n), (P1, n1) = fall.all, done; c = (np.abs(P - P1).max(1) > 2e-4) | (np.abs(n - n1) > 1e-6); c &= ((n > 0) | (n1 > 0)) & ((i < CUT) | (P1[:, 1] < 0)); P = np.vstack([P[c], P1[c]]); o = np.array(cs[sh.part(i)].location); P = o + (P - o) * ((o[2] + 0.004) / np.maximum(o[2] - P[:, 2], 1e-3))[:, None]; return G_ + ([P] if c.any() else []), None          # flying crumbs without the box for their long thin shadows
    fr.shots, fr.changed = sh, changed; return fr


@film(6.0, blur=True, still="shots")
def d_righting2():
    """the dart lands, jumps and lies on its back; the leg pushes it over, the two arms turn it upright. A landing worked out with the dart's own program 4.8 (export_landing.mjs), at 40 frames
    a second of film for the fall and faster for the rest. Drawn, not calculated: the crumbs and the line, which lies loose"""
    m = Mission(near=S.NEAR); t1 = m.ev["anchored"]; x0 = (S.NEAR - 6216.888) / 1000; CUT = 40; c = CUT / FPS; CAMS = (((0.46, -0.52, 0.23), (-0.075, 0.02, 0.088), 37), ((0.27, -0.42, 0.155), (-0.012, 0.012, 0.032), 40)); H = Landing(os.path.join(S.DATA, "landing_v48.json"))
    tm = tmap([(0, -0.05), (0.10, 0.0), (1.55, 0.70), (1.6666, 0.80), (1.6667, 1.56), (1.75, 1.66), (2.85, 3.90), (3.80, 5.00), (4.40, 7.60), (4.50, 8.45), (5.40, 9.70), (6.0, 10.2)])
    G.rope(col=CORD); w, d, X, j, t = S.anchored(t1); f = E.Field(3, near=(0.5, 0.42), flat=[(-0.11, 0.09, -0.09, 0.09, 0.0022, 0.07)]); f.build(); f.crumbs(46000, R=0.62, clear=[(-0.05, 0.05, -0.04, 0.04)], track=(0.0, 0.35, 20000)); py = (O2.MIDY - w.o[1]) / 1000; O2.soft_ground(f, x0, py, x0 + 0.092, x0 - 1.1, x0 + 1.35); _meadow2(f, 0.36, track=(0.03, 0.42), h=11.0)
    L, rv = _on_rover(w, t1); J_ = m.joints(t1); rx = J_.pop("rover"); L.set(J_, off=w.p((rx, 0, O2.LIFT))); rv.set(np.array([rx, 0, S.GZ]) - w.o, 0.0); E.sun_sky(float(OPT.get("az", 292.0)), float(OPT.get("el", 17.0)), 4.4, 1.0); d.set_dirt(0.12)
    S0 = T((-12.0, -75.0, 0)); v0 = 6.8 * (H.at(0.0)[0][:3, :3] @ [-1000.0, 0, 0]); full = w.p(O2.rope_up(m, t1, 0.0)); tie = np.linalg.inv(X) @ [*full[-1], 1.0]
    def pose(t):
        """before the first pose of the calculation: the same speed, backwards"""
        Y, lg, pl, pr = H.at(max(t, 0.0)); Y = S0 @ Y
        if t < 0: Y[:3, 3] += v0 * t - np.array([0, 0, 4905.0 * t * t])
        return Y, max(lg, 0.0), max(pl, 0.0), max(pr, 0.0)
    def dart(s): Y, lg, pl, pr = pose(tm(s)); d.pose(leg=lg, podL=pl, podR=pr, root=Y)
    lip = full[33]; end = lambda t: (pose(t)[0] @ tie)[:3]; rest = end(1.2)
    def bed(p):
        """how high the line lies at every one of its points: on top of the lumps, not in the gaps between them (mm)"""
        g = f.z(p[:, 0] / 1000, p[:, 1] / 1000) * 1000; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; q = np.arange(0, L_[-1] + 4, 4.0); v = np.interp(q, L_, g); v = np.max([np.roll(v, k) for k in range(-4, 5)], 0); v = np.convolve(np.pad(v, 5, "edge"), np.hanning(13)[1:-1] / np.hanning(13).sum(), "valid"); return np.interp(L_, q, v) + 3.4
    def cord(t):
        """the line in mm from the reel to the dart: it comes down out of the air and lies on the ground in soft bends; when the dart moves, the last bit goes with it"""
        b = end(t) if t < 0.8 else rest; u = 1 - np.linspace(1, 0, 900) ** 1.8; k = np.clip((t - 0.02) / 0.5, 0, 1); p = lip + u[:, None] * (b - lip); h = max(620.0 - 4905.0 * max(t + 0.02, 0.0) ** 2, -620.0); p[:, 2] += 4 * u * (1 - u) * h; p[:, 1] += k * 4 * u * (1 - u) * (38 * np.sin(9.0 * u + 0.6) + 22 * np.sin(23.0 * u))
        p[:, 2] = np.maximum(p[:, 2], np.minimum(bed(p), np.linalg.norm(p - b, axis=1) * 0.5 + b[2])); return p
    lie = cord(1.2); n0 = int(np.flatnonzero(np.linalg.norm(lie - rest, axis=1) > 330.0)[-1])
    def last(t):
        """the last bit of the line, from the place where it lies still to the dart"""
        Y = pose(t)[0]; b = end(t); a = lie[n0]; ta = lie[n0] - lie[n0 - 3]; ta = ta / np.linalg.norm(ta) * 330.0; tb = Y[:3, :3] @ [-1.0, 0, 0] * 260.0; u = np.linspace(0, 1, 70)[:, None]; p = a * (2 * u ** 3 - 3 * u * u + 1) + ta * (u ** 3 - 2 * u * u + u) + b * (3 * u * u - 2 * u ** 3) + tb * (u ** 3 - u * u)
        g = bed(p); q = np.linalg.norm(p - b, axis=1); p[:, 2] = np.maximum(np.minimum(g, b[2] + q * 0.5), b[2] - q * 0.55); p[-1] = b; return p
    if "cam" in OPT: CAMS = tuple((_opt("cam", ""), _opt("tgt", ""), float(OPT["lens"])) if k == int(OPT.get("which", 1)) else c for k, c in enumerate(CAMS))
    cs = [E.camera(a, b, c, k, focus=v) for (a, b, c), k, v in zip(CAMS, (14.0, 14.0), ((0.0, 0.0, 0.05), (0.02, -0.02, 0.03)))]; far = O2.Line2(cs[1]); far.set(clean_rope(np.vstack([full[:33], lie[:n0 + 1]])), lip, name="cord_far"); far.o["static"] = 1; lines = [O2.Line2(c) for c in cs]
    falls = [O2.Falling(d, f, [q], when, seed=88 + k, ride=0, jump=n, up=up) for k, (q, when, n, up) in enumerate((((0.052, -0.076), (0.004, 0.030), 260, (0.35, 1.25)), ((0.030, 0.092), (0.33, 0.42), 150, (0.20, 0.75)), ((-0.035, 0.078), (0.50, 0.58), 130, (0.15, 0.60))))]
    sh = Shots([(0, CUT - 1, float(OPT.get("gridA", 1.12)), ((0.0, 0.50, 0.48, 0.95), (1.7, 0.53, 0.53, 0.84))), (CUT, 143, float(OPT.get("gridB", 1.12)), ((1.66, 0.5, 0.5, 0.96), (6.0, 0.5, 0.52, 0.88)), "last")])
    A = [d.root] + [d.g[k] for k in ("leg", "podL", "podR", "axle")]; turning("DART", "dart", (0.2, 1.0, 3.5, 5.0), dart)
    for o in bpy.data.collections["BASE"].objects: o["static"] = 1
    for q in falls: q.set(9.0); q.done = q.all; q.o["static"] = 1
    def fr(i):
        s = i / FPS; p = sh.part(i); t = tm(s); bpy.context.scene.camera = cs[p]; edge = lambda q: min(max(q, 0.0), CUT / FPS - 0.001) if p == 0 else max(q, CUT / FPS); blurred(A, i, lambda q: dart(edge(q)), s); bpy.context.scene.frame_set(i + 10); [q.set(t) for q in falls]
        q = clean_rope(np.vstack([full[:33], cord(t)]) if p == 0 else last(t)); lines[p].set(q, lip if p == 0 else None); far.o.hide_render = p == 0; fr.rope = q
    def changed(i):
        """groups of points round what is not as in the background picture"""
        bpy.context.view_layer.update(); G_ = [np.vstack([points(o) for o in moving() if o.name.startswith("dart")])]
        for q in falls:
            (P, n), (P1, n1) = q.all, q.done; c = (np.abs(P - P1).max(1) > 2e-4) | (np.abs(n - n1) > 1e-6); c &= (n > 0) | (sh.part(i) > 0) | (n1 > 0)
            if sh.part(i) == 0: c = n > 0
            if c.any(): G_.append(P[c])
        return G_, fr.rope * 0.001
    fr.shots, fr.changed = sh, changed; return fr


@film(6.0, blur=True, still="shots")
def a_draw2():
    """on the stand-in rover: the crank turns once round, pushes the sled back and stretches the springs until the hook holds it. In truth it takes three quarters of a minute"""
    G.rope(col=CORD); w = S.World(-66.0, 144.5, S.GZ - O2.LIFT); m = w.m; e = m.ev; t0 = e["cock0"]; cm = ((-0.50, -1.10, 0.520), (0.0, 0.0, 0.350), 40); px, py = 0.066, (O2.MIDY - 144.5) / 1000; L = D.Launcher(S.DATA); rv = O2.Rover(); g = np.array([66.0, -144.5, 0.0]); rv.set(g, 0.0); d = D.Dart(inside=True, wires=True)
    tm = tmap([(0, t0 - 0.25), (0.25, t0), (5.55, e["cocked"]), (6.0, e["cocked"] + 0.4)]); f = E.Field(5, near=(0.55, 0.55), step=0.003); f.build(); f.crumbs(42000, R=1.0, smax=0.011, stones=900, straws=600); O2.soft_ground(f, px, py, px + 0.092, px - 1.1, px + 1.35); _meadow2(f, 0.60, 1.7); E.sun_sky(float(OPT.get("az", 292.0)), float(OPT.get("el", 17.0)), 4.4, 1.0)
    if "cam" in OPT: cm = (_opt("cam", ""), _opt("tgt", ""), float(OPT["lens"]))
    cam = E.camera(cm[0], cm[1], cm[2], float(OPT.get("f", 9)), focus=_opt("focus", "0.0,-0.10,0.36")); rp = O2.Line2(cam, 2.2); q = w.p(m.rope(e["cocked"])); q0 = w.p(m.rope(t0)); print("the line moves by %.2f mm" % np.abs(q - q0).max())
    def base(t): J = m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0)))
    def dart(t): j = m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(m.dart(t)))
    ts = np.linspace(t0, e["cocked"], 9); print("turning:", sorted(turning("BASE", "base", ts, base))); print("dart:", sorted(turning("DART", "dart", ts, dart)))
    sh = Shots([(0, 143, float(OPT.get("gridA", 1.15)), ((0.0, 0.50, 0.50, 0.97), (6.0, 0.475, 0.49, 0.76)))])
    def fr(i): s = i / FPS; A = [o for o in L.O.values() if "static" not in o]; blurred(A, i, lambda q: base(tm(q)), s); dart(tm(s)); bpy.context.scene.frame_set(i + 10); q = clean_rope(w.p(m.rope(tm(s)))); rp.set(q, w.p(m.rope(tm(s)))[33]); fr.rope = q
    def changed(i): bpy.context.view_layer.update(); return [points(o) for o in moving() if not o.name.startswith("rope")], fr.rope * 0.001
    fr.shots, fr.changed = sh, changed; return fr


# ----------------------------------------------------------------
@film(6.0)
def o_scoop_cut():
    """dry sand cut open along the middle of the scoop: the line pulls it to the left, it tips, bites, digs itself in until the sand holds it; then the sand that holds it glows a little"""
    import scoopcut as K
    tm = tmap([(0, 0), (0.60, 0), (1.45, 14), (1.95, 60), (4.40, 455), (4.82, 495), (5.00, 507), (6.0, 507)]); GLOW = (5.15, 5.65); way = lambda s: float(np.mean([tm(s + q) for q in np.linspace(-0.16, 0.16, 17)])) / 1000          # film second -> way of the pull, mm (data/scoop_cut.npz); sounds/tracks.py reads these times
    d = K.Data(OPT.get("data")); sand = K.Sand(d); sc = K.Scoop(d); line = K.Cord(d, CORD); K.behind(); E.sun_sky(float(OPT.get("az", 306.0)), float(OPT.get("el", 27.0)), 4.4, 1.0); cam = E.camera((-0.2, -1.5, 0.2), (-0.2, 0, 0), 70, 5.6, (-0.2, 0, 0)); high = float(OPT.get("high", 0.20))
    def fr(i):
        s = i / FPS; p = way(s); u = ease((s - 0.7) / 4.4); x, w = -0.17 - 0.33 * u, 0.76 - 0.10 * ease((s - 0.8) / 4.8); z = 0.004 + 0.012 * (1 - u); y = -w * 70 / 36.0; cam_key(cam, (x, y, z + high), (x, 0.0, z), 70, (x, 0.0, z)); sand.set(p, 2.2 * ease((s - GLOW[0]) / (GLOW[1] - GLOW[0]))); sc.set(p); line.set(p, 1 - ease((s - 0.12) / 0.5), sand)
    return fr


@film(6.0, blur=True)
def p_drill_cut():
    """garden soil cut open along the near drill: the dart lies on the ground, the arms swing down, the drills turn in until they are all the way in, the line gets tight, and the wedge of soil
    that would have to be pushed out is tinted. Arm angle and turns from the mission's data"""
    import drillcut as K, scoopcut
    m = Mission(near=S.NEAR); e = m.ev; tm = tmap([(0, e["deploy0"] - 0.05), (0.35, e["deploy0"]), (4.15, e["anchored"]), (6.0, e["anchored"] + 0.01)]); TIGHT, GLOW = (4.30, 4.70), (4.85, 5.35); arm = lambda s: m.joints(tm(s))["dart_pod_L"]; turn = lambda s: m.joints(tm(s))["dart_auger_L"]          # sounds read these times
    G.rope(col=CORD); d = D.Dart(dirt=0.10); soil = K.Soil(); line = K.Cord(soil, CORD); ride = K.Riders(soil, arm, turn, next(q / 50 for q in range(300) if arm(q / 50) > 19.0), 4.1); scoopcut.behind(); E.sun_sky(float(OPT.get("az", 306.0)), float(OPT.get("el", 27.0)), 4.4, 1.0); cam = E.camera((-0.01, -0.6, 0.08), (-0.01, 0, 0), 70, 13.0, (-0.01, K.CUT, 0)); A = [d.g[k] for k in ("podL", "podR", "augL", "augR")]
    def dart(s): a, b = arm(max(s, 0)), turn(max(s, 0)); d.pose(podL=a, podR=a, augL=b, augR=-b, root=K.ROOT)
    def fr(i):
        s = i / FPS; u = ease((s - 0.3) / 4.2); w = 0.330 - 0.085 * u; x, z = 0.004 - 0.016 * u, -0.004 - 0.008 * u; y = K.CUT - w * 70 / 36; cam_key(cam, (x, y, z + 0.075), (x, K.CUT, z), 70, (x, K.CUT, z)); g = arm(s); k = min(1.0, max(0.0, (g - 17) / 26)); blurred(A, i, dart, s); bpy.context.scene.frame_set(i + 10)
        soil.set(g, 0.85 * ease((s - GLOW[0]) / (GLOW[1] - GLOW[0]))); ride.set(s); line.set(1 - ease((s - TIGHT[0]) / (TIGHT[1] - TIGHT[0])), g); d.set_dirt(0.10, 0.0, {q: 0.10 + 0.45 * k for q in ("drill_leg_L_auger", "drill_leg_R_auger")})
    return fr


@film(8.0, blur=True, still="halves")
def r_two_grounds():
    """two halves with the same camera, the same dart and the same line: left a freshly dug bed, right settled soil with grass. The arms swing out and lift the tail; left the drill works itself in and the
    tail sinks, right the point stays at the top and the dart goes on standing on its drills"""
    import twogrounds as K, scoopcut
    tm = tmap([(0, 0), (0.40, 0), (1.75, 3.4), (2.7, 10), (4.4, 25), (7.0, 75), (8.0, 80)]); clock = [(0, 0), (0.40, 0), (1.75, 3.4), (2.7, 10), (4.4, 25), (7.0, 75), (8.0, 80)]; TIGHT = (1.75, 2.15)          # film second -> second of the calculation
    G.rope(col=CORD); d = D.Dart(dirt=0.10); gr = [K.Ground(k, K.Way(n, clock, float(OPT.get("nose", 0.107)))) for k, n in (("bed", "dug bed"), ("lawn", "settled loam"))]; ride = [K.Riders(gr[0], 1.8, 7.2, 1500, 0.016, 5), K.Riders(gr[1], 1.7, 7.3, 90, 0.004, 6)]; line = K.Cord(); scoopcut.behind(); E.sun_sky(float(OPT.get("az", 306.0)), float(OPT.get("el", 27.0)), 4.4, 1.0); cam = E.camera((0, -0.6, 0.08), (0, 0, 0), 70, 13.0, (0, K.CUT, 0)); A = [d.root] + [d.g[k] for k in ("podL", "podR", "augL", "augR")]
    def fr(i, k):
        s = i / FPS; g = gr[k]; w = g.way; [q.show(j == k) for j, q in enumerate(gr)]
        def dart(v): v = min(max(v, 0.0), 8.0); a, b = float(w.at(w.arm, v)), float(w.at(w.turn, v)); d.pose(podL=a, podR=a, augL=b, augR=-b, root=w.root(v))
        u = ease(s / 8.0); h = 0.264 - 0.010 * u; x, z = 0.026, 0.006 - 0.004 * u; y = K.CUT - h * 70 / 36; cam_key(cam, (x, y, z + 0.075), (x, K.CUT, z), 70, (x, K.CUT, z)); blurred(A, i, dart, s); bpy.context.scene.frame_set(i + 10); g.set(s); ride[k].set(s); line.set(g, 1 - ease((s - TIGHT[0]) / (TIGHT[1] - TIGHT[0])), s)
        q = min(1.0, float(w.at(w.L, s)) / 0.05); d.set_dirt(0.10, 0.0, {n: 0.08 + 0.5 * q for n in ("drill_leg_L_auger", "drill_leg_R_auger")})
    return fr


@film(8.0, blur=True, still="halves")
def r_two_grounds_tall():
    """the same for a phone held upright, 1080 x 1920: the two grounds one above the other"""
    return r_two_grounds()


@film(14.0)
def s_lay_scoop():
    """how the scoop is laid on dry sand: set down on nose and line end; let go it leans back; laid again with a finger on the line end while the cord draws 10 cm; then it is pulled and digs in"""
    import layscoop as L
    tm = tmap([(0, 0), (14, 14)])          # times and ways: layscoop.py (T, poses), for the sound in data/lay_film.npz
    return L.scene(False, cam_key, OPT)


@film(14.0)
def s_lay_scoop_tall():
    """the same for a phone held upright, 1080 x 1920"""
    import layscoop as L
    return L.scene(True, cam_key, OPT)


@film(13.0)
def u_turned_pull():
    """one pull of the sand morning with turned wheels: the helper holds the cross sticks, the pins come out, the sticks go from ten to two o'clock in four seconds while the cord draws the cart 4 cm"""
    import turnedpull as U
    tm = tmap([(0, 0), (13, 13)])          # times and ways: turnedpull.py
    return U.scene(False, cam_key, OPT)


@film(13.0)
def u_turned_pull_tall():
    """the same for a phone held upright, 1080 x 1920"""
    import turnedpull as U
    return U.scene(True, cam_key, OPT)


def halves(fr, i, o, w, h):
    """one picture out of two: the same camera on two grounds, a thin dark line between them; side by side, or in a tall picture one above the other (loose soil on top)"""
    from PIL import Image
    s = bpy.context.scene; tall = h > w; s.render.resolution_x, s.render.resolution_y = (w, h // 2) if tall else (w // 2, h); P = Image.new("RGB", (w, h), (26, 22, 19)); gap = max(1, round(max(w, h) / 640))
    for k in (0, 1): fr(i, k); q = f"{o}.half{k}.png"; R.render(q); m = Image.open(q).convert("RGB"); box = [(0, 0, w, h // 2 - gap), (0, gap, w, h // 2)] if tall else [(0, 0, w // 2 - gap, h), (gap, 0, w // 2, h)]; P.paste(m.crop(box[k]), (0, 0) if k == 0 else (0, h // 2 + gap) if tall else (w // 2 + gap, 0)); os.remove(q)
    P.save(o + ".tmp.png"); os.replace(o + ".tmp.png", o)


def project(cam, p, W, H):
    """metres -> pixels from the top left"""
    q = (np.array(cam.matrix_world.inverted()) @ np.c_[p, np.ones(len(p))].T).T; q = q[q[:, 2] < -0.02]; z = -q[:, 2]; k = cam.data.lens / cam.data.sensor_width * W; return np.c_[W / 2 + k * q[:, 0] / z, H / 2 - k * q[:, 1] / z]


def moving():
    for c in ("DART", "BASE", "LINE"):
        if c in bpy.data.collections: yield from (o for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.hide_render and o.name != "block" and "static" not in o)


CACHE = {}


def points(o):
    """some 500 points of the object, in the scene (metres)"""
    live = o.name.startswith(("rope", "base_coil", "dart_span")); v = None if live else CACHE.get(o.name)
    if v is None: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v = v[::max(1, len(v) // 500)]; CACHE[o.name] = v
    m = np.array(o.matrix_world); return v @ m[:3, :3].T + m[:3, 3]


def rect(W, H, extra=None):
    """the part of the picture with everything that moves, and its shadow on the ground"""
    bpy.context.view_layer.update(); cam = bpy.context.scene.camera; cam.matrix_world; P = np.vstack([points(o) for o in moving()]); su = bpy.data.objects["sun"]; d = np.array(su.matrix_world.to_quaternion() @ Vector((0, 0, -1))); P = np.vstack([P] + ([extra] if extra is not None else [])); sh = P + np.maximum(P[:, 2:] + 0.004, 0) / -d[2] * d
    a = project(cam, P, W, H); b = project(cam, sh, W, H); q = np.vstack([a, b]); m = 0.028 * W; x0, y0 = np.floor(q.min(0) - m); x1, y1 = np.ceil(q.max(0) + m); return int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))


def region(W, H, r):
    s = bpy.context.scene.render
    if r is None: s.use_border = False; return
    s.use_border = True; s.use_crop_to_border = True; s.border_min_x, s.border_max_x = (r[0] + 0.25) / W, (r[2] + 0.25) / W; s.border_min_y, s.border_max_y = (H - r[3] + 0.25) / H, (H - r[1] + 0.25) / H


def compose(plate, part, r, out, W, H, w, h, zoom, cx, cy, feather=20, box=None):
    from PIL import Image
    A = np.asarray(Image.open(plate).convert("RGB"), np.float32).copy()
    for part, r in (part if isinstance(part, list) else [(part, r)]):
        B = np.asarray(Image.open(part).convert("RGB"), np.float32); hh, ww = B.shape[:2]
        if (ww, hh) != (r[2] - r[0], r[3] - r[1]): raise SystemExit(f"part {ww}x{hh} is not {r}")
        fx = np.ones(ww); fy = np.ones(hh); g = np.linspace(0, 1, feather + 2)[1:-1]
        if r[0] > 0: fx[:feather] = g
        if r[2] < W: fx[-feather:] = np.minimum(fx[-feather:], g[::-1])
        if r[1] > 0: fy[:feather] = g
        if r[3] < H: fy[-feather:] = np.minimum(fy[-feather:], g[::-1])
        m = np.minimum(fy[:, None], fx[None])[..., None]; A[r[1]:r[3], r[0]:r[2]] = A[r[1]:r[3], r[0]:r[2]] * (1 - m) + B * m
    I = Image.fromarray(np.clip(A + 0.5, 0, 255).astype(np.uint8)); bw, bh = W / zoom, H / zoom; x, y = (W - bw) * cx, (H - bh) * cy; I.resize((w, h), Image.LANCZOS, box=box or (x, y, x + bw, y + bh)).save(out + ".tmp.png"); os.replace(out + ".tmp.png", out)


def boxes(W, H, win, groups, rope, low=0.15, most=0.005):
    """the places of the large picture that have to be computed again: a box for each group of moving points (metres) and its shadow, short boxes along the line; boxes that overlap much become one"""
    cam = bpy.context.scene.camera; bpy.context.view_layer.update(); d = np.array(bpy.data.objects["sun"].matrix_world.to_quaternion() @ Vector((0, 0, -1))); m = 0.016 * W; B = []; fall = lambda P: P + np.maximum(P[:, 2:] + 0.004, 0) / -d[2] * d
    def add(P, m):
        q = project(cam, P, W, H)
        if len(q): B.append([*np.floor(q.min(0) - m), *np.ceil(q.max(0) + m)])
    for P in groups: add(P, m); add(fall(P), m)
    if rope is not None:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rope, axis=0), axis=1))]; g = np.linspace(0, L[-1], 400); q = np.c_[[np.interp(g, L, rope[:, k]) for k in range(3)]].T
        for line in (q, fall(q[q[:, 2] < low])):
            if len(line) < 2: continue
            a = project(cam, line, W, H); a = a[(a > -200).all(1) & (a < [W + 200, H + 200]).all(1)]
            if len(a) < 2: continue
            l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; k = max(1, int(l[-1] / (0.055 * W))); o, v = max(0.011 * W, 14), max(0.0085 * W, 14)          # the boxes of the line overlap by more than their soft edge
            for j in range(k): u = a[(l >= l[-1] * j / k - o) & (l <= l[-1] * (j + 1) / k + o)]; B.append([*np.floor(u.min(0) - v), *np.ceil(u.max(0) + v)]) if len(u) else None
    x, y, z = win; C = []
    for b in B:
        b = [int(max(b[0], x * W - 26, 0)), int(max(b[1], y * H - 26, 0)), int(min(b[2], (x + z) * W + 26, W)), int(min(b[3], (y + z) * H + 26, H))]
        if b[2] - b[0] > 8 and b[3] - b[1] > 8: C.append(b)
    ar = lambda b: (b[2] - b[0]) * (b[3] - b[1]); un = lambda a, b: [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
    while len(C) > 1:                                                                             # starting one more box costs about as much as 0.005 of the large picture
        g, i, j = min((ar(un(C[i], C[j])) - ar(C[i]) - ar(C[j]), i, j) for i in range(len(C)) for j in range(i))
        if g > most * W * H: break
        C[j] = un(C[i], C[j]); C.pop(i)
    return C


def shots(fr, name, out, todo, w, h, spp):
    """a film with class Shots: background once for each camera, then only what moves, inside the window"""
    sc = bpy.context.scene; sh = fr.shots; noise = float(OPT.get("noise", 0.03)); k = 0
    for i in todo:
        p = sh.part(i); W, H = (int(round(v * sh.grid(i) / 2)) * 2 for v in (w, h)); sc.render.resolution_x, sc.render.resolution_y = W, H; plate = f"{out}/plate{p}_{W}.png"
        if "dry" not in OPT and not os.path.exists(plate):
            fr(sh.plate(i)); mv = list(moving())
            for o in mv: o.hide_render = True
            sc.cycles.samples = int(OPT.get("platespp", 4 * spp)); sc.cycles.adaptive_threshold = 0.015; R.render(plate + ".tmp.png"); os.replace(plate + ".tmp.png", plate); sc.cycles.samples = spp; sc.cycles.adaptive_threshold = noise
            for o in mv: o.hide_render = False
        o = f"{out}/{i:04d}.png"
        if os.path.exists(o): continue
        c0 = os.times(); fr(i); x, y, z = sh.window(i); Q = boxes(W, H, (x, y, z), *fr.changed(i)); a = sum((q[2] - q[0]) * (q[3] - q[1]) for q in Q) / w / h; k += a
        if "dry" in OPT:
            P = project(sc.camera, np.vstack([points(o_) for o_ in moving() if o_.name.startswith("dart")]), W, H) / [W, H]; P = (P - [x, y]) / z; print(i, "dart x %.2f..%.2f y %.2f..%.2f" % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()), "launcher and rover x %.2f..%.2f y %.2f..%.2f" % tuple(np.percentile((project(sc.camera, np.vstack([points(o_) for o_ in bpy.data.collections["BASE"].objects if o_.type == "MESH"]), W, H)[:, k] / (W, H)[k] - (x, y)[k]) / z, v) for k in (0, 1) for v in (0, 100)), "to compute: %d boxes, %.2f of a picture" % (len(Q), a), [tuple(round(float(v), 2) for v in (*((np.array(q[:2]) / [W, H] - [x, y]) / z), *((np.array(q[2:]) / [W, H] - [x, y]) / z), (q[2] - q[0]) * (q[3] - q[1]) / w / h)) for q in Q], flush=True); continue
        J = []
        for j, q in enumerate(Q): region(W, H, q); R.render(f"{o}.part{j}.png"); J.append((f"{o}.part{j}.png", q))
        region(W, H, None); compose(plate, J, None, o, W, H, w, h, 1 / z, 0, 0, feather=10, box=(x * W, y * H, (x + z) * W, (y + z) * H)); [os.remove(q) for q, _ in J]; c1 = os.times(); print(f"  picture {i}: {len(Q)} boxes, {a:.2f} of a picture\n  processor {c1.user + c1.system - c0.user - c0.system:.0f} s", flush=True)
    print("on average %.2f of a picture" % (k / max(len(todo), 1)))


def main():
    a = sys.argv[1:]; name = a[0]
    if name == "list": [print(k, v[1]) for k, v in FILMS.items()]; return
    if name == "count": print(FILMS[a[1]][1]); return
    if name == "poster": print(POSTER.get(a[1], FILMS[a[1]][1] // 2)); return
    if name == "checkparts":
        n = FILMS[a[1]][1]; at = 0
        for f in sorted(q for q in os.listdir(a[2]) if q.startswith(a[1] + "_") and q.endswith(".mp4") and q[len(a[1]) + 1].isdigit()):
            x, y = [int(v) for v in f[:-4].split("_")[-2:]]
            if x != at: sys.exit(f"frames {at}..{x - 1} of {a[1]} are missing or there twice")
            at = y + 1
        if at != n: sys.exit(f"frames {at}..{n - 1} of {a[1]} are missing")
        print("all", n, "frames are there"); return
    pos = [q for q in a[1:] if "=" not in q]; w, h, spp = (int(pos[0]), int(pos[1]), int(pos[2])) if len(pos) >= 3 else (1280, 720, 18) if name == 'q_garden_round' else (*((1080, 1920) if name.endswith('_tall') else (1920, 1080)), 12 if name == 'turn_launcher' else 24 if name.startswith('turn') or name == 'c_flight2' else 6 if name.startswith(('s_lay_scoop', 'u_turned')) else 9 if name in ('o_scoop_cut', 'p_drill_cut', 'r_two_grounds', 'r_two_grounds_tall') else 18)
    for q in a[1:]:
        if "=" in q: k, v = q.split("=", 1); OPT[k] = v
    f, n, blur, still = FILMS[name]; two = still == "halves"; still = None if two else still; out = OPT.get("dir") or os.path.join(FR, name); os.makedirs(out, exist_ok=True); fl = [int(x) for x in OPT["frames"].split(",")] if "frames" in OPT else list(range(int(OPT.get("from", 0)), min(n, int(OPT.get("to", n - 1)) + 1))); todo = [i for i in fl if not os.path.exists(f"{out}/{i:04d}.png")]
    if not todo: print(name, "is complete"); return
    W, H = (int(round(w * 1.0833 / 2)) * 2, int(round(h * 1.0833 / 2)) * 2) if still and still != "shots" else (w, h); G.OPT["layers"] = float(OPT.get("layers", 0.8)); G.OPT["bevel_samples"] = 2; t0 = time.time(); R.clean(); s = R.setup(W, H, spp, threads=int(OPT.get("threads", 2)), exposure=float(OPT.get("ev", EV.get(name, 0.9))), noise=float(OPT.get("noise", 0.03)), bounces=(4, 2, 3, 6, 6)); s.cycles.denoising_quality = "BALANCED"; s.cycles.denoising_prefilter = "ACCURATE" if name == "c_flight2" else "FAST"; s.render.use_motion_blur = blur
    fr = f(); s.cycles.use_light_tree = "sun" not in bpy.data.objects; print(f"{name}: scene in {time.time() - t0:.0f} s, {len(todo)} frames to do", flush=True); plate = f"{out}/plate_{W}.png"; extra = None
    if still and still != "shots":
        z0, z1, cx, cy = still
        if not os.path.exists(plate) and "dry" not in OPT:
            fr(n - 1); mv = [o for o in moving()]
            for o in mv: o.hide_render = True
            s.cycles.samples = int(OPT.get("platespp", 4 * spp)); s.cycles.adaptive_threshold = 0.015; R.render(plate + ".tmp.png"); os.replace(plate + ".tmp.png", plate); s.cycles.samples = spp; s.cycles.adaptive_threshold = float(OPT.get("noise", 0.03))
            for o in mv: o.hide_render = False
        if EXTRA: extra = np.vstack(EXTRA)
        if "heaps" in globals() and heaps: extra = np.array([(x + i * 1.6 * q, y + j * 1.6 * q, k * hh * 1.4) for x, y, q, hh in heaps for i in (-1, 1) for j in (-1, 1) for k in (0, 1)])
    if still == "shots": return shots(fr, name, out, todo, w, h, spp)
    if "dry" in OPT:                                                                              # only says how much of the picture has to be rendered
        for i in todo:
            fr(i); q = rect(W, H, extra); p = project(bpy.context.scene.camera, np.vstack([points(o_) for o_ in moving() if o_.name.startswith("dart")]), W, H); print("dart x %.2f..%.2f y %.2f..%.2f" % (p[:, 0].min() / W, p[:, 0].max() / W, p[:, 1].min() / H, p[:, 1].max() / H), end="  "); print(i, q, f"{(q[2] - q[0]) * (q[3] - q[1]) / W / H:.2f}")
        return
    for i in todo:
        o = f"{out}/{i:04d}.png"
        if os.path.exists(o): continue
        c0 = os.times()
        if not two: fr(i)
        if two: halves(fr, i, o, w, h)
        elif not still: R.render(o + ".tmp.png"); os.replace(o + ".tmp.png", o)
        else: q = rect(W, H, extra); region(W, H, q); R.render(o + ".part.png"); region(W, H, None); u = i / (n - 1); compose(plate, o + ".part.png", q, o, W, H, w, h, z0 + (z1 - z0) * (0.35 * u + 0.65 * ease(u)), cx, cy); os.remove(o + ".part.png"); print("  part of the picture", q, f"{(q[2] - q[0]) * (q[3] - q[1]) / W / H:.2f}")
        c1 = os.times(); print(f"  processor {c1.user + c1.system - c0.user - c0.system:.0f} s", flush=True)


import film_q; film_q.register(globals())                             # q_garden_round, the instruction film of one garden pull
if __name__ == "__main__": main()
