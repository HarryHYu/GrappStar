"""The films, one per stage.   python films.py NAME [W H SAMPLES] [key=value ...]
Every frame goes to GS_FRAMES/NAME/0000.png; a frame that is there already is left alone, so it can be stopped and started again. farm.sh does everything, down to the mp4."""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector, Matrix
import shots as S, gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import M
from mission import Mission, Flight, T, Rot
import build_plan as BP
FR = os.environ.get("GS_FRAMES") or os.path.join(os.path.expanduser("~"), "gs_render", "frames")
FPS = 24
FILMS = {}
heaps = []                                                    # where the ground itself changes
EV = dict(turn_dart=0.0, turn_launcher=0.0, a_draw=0.5, b_shot=0.5, c_flight=0.6)
POSTER = dict(turn_dart=0, turn_launcher=0, a_draw=150, b_shot=100, c_flight=60, d_righting=120, e_drills=150, f_pull=120, g_home=60, h_build_dart=165, i_build_launcher=280)                                                   # which frame is shown before the film runs (else the middle one)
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
    def __init__(s):
        d = json.load(open(os.path.join(D.REPO, "base/out/system/landing/sim_pick_d51_cap.json"))); c = {k: i for i, k in enumerate(d["cols"])}; s.A = np.array([[r[c[k]] for k in ("t", "px", "py", "pz", "qw", "qx", "qy", "qz", "leg_deg", "podL_deg", "podR_deg")] for r in d["rows"]], float); s.cg = d["meta"]["hull"]["cgX"]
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
def h_build_dart():
    pl = BP.dart_plan(); mid = pl.B["mid"]; d = D.Dart(ways=True); d.root.matrix_basis = D.mat(T((-80, 0, 21))); G_ = {}; ob = {}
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
def i_build_launcher():
    pl = BP.launcher_plan(); w = S.World(); w = S.World(-66.0, 125.0, S.GZ); L = D.Launcher(S.DATA); tm = 1.0; J = w.m.joints(tm); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(); j = w.m.joints(tm); d.pose(root=w.M(w.m.dart(tm)))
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
        z = 1 - ease((t - 4.5) / 2.0); q = 1 - ease((t - 5.4) / 4.5); cam_key(cam, (-0.96, -0.86, 0.50 + 0.13 * z), (0.0, 0.0, 0.195 + 0.135 * z), 47 - 7.5 * q, (-0.08, -0.08, 0.2 + 0.15 * z))
    return fr


# ----------------------------------------------------------------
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


def compose(plate, part, r, out, W, H, w, h, zoom, cx, cy, feather=20):
    from PIL import Image
    A = np.asarray(Image.open(plate).convert("RGB"), np.float32).copy(); B = np.asarray(Image.open(part).convert("RGB"), np.float32); hh, ww = B.shape[:2]
    if (ww, hh) != (r[2] - r[0], r[3] - r[1]): raise SystemExit(f"part {ww}x{hh} is not {r}")
    fx = np.ones(ww); fy = np.ones(hh); g = np.linspace(0, 1, feather + 2)[1:-1]
    if r[0] > 0: fx[:feather] = g
    if r[2] < W: fx[-feather:] = np.minimum(fx[-feather:], g[::-1])
    if r[1] > 0: fy[:feather] = g
    if r[3] < H: fy[-feather:] = np.minimum(fy[-feather:], g[::-1])
    m = np.minimum(fy[:, None], fx[None])[..., None]; A[r[1]:r[3], r[0]:r[2]] = A[r[1]:r[3], r[0]:r[2]] * (1 - m) + B * m; I = Image.fromarray(np.clip(A + 0.5, 0, 255).astype(np.uint8)); bw, bh = W / zoom, H / zoom; x, y = (W - bw) * cx, (H - bh) * cy; I.resize((w, h), Image.LANCZOS, box=(x, y, x + bw, y + bh)).save(out + ".tmp.png"); os.replace(out + ".tmp.png", out)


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
    pos = [q for q in a[1:] if "=" not in q]; w, h, spp = (int(pos[0]), int(pos[1]), int(pos[2])) if len(pos) >= 3 else (1920, 1080, 24 if name.startswith('turn') else 18)
    for q in a[1:]:
        if "=" in q: k, v = q.split("=", 1); OPT[k] = v
    f, n, blur, still = FILMS[name]; out = OPT.get("dir") or os.path.join(FR, name); os.makedirs(out, exist_ok=True); fl = [int(x) for x in OPT["frames"].split(",")] if "frames" in OPT else list(range(int(OPT.get("from", 0)), min(n, int(OPT.get("to", n - 1)) + 1))); todo = [i for i in fl if not os.path.exists(f"{out}/{i:04d}.png")]
    if not todo: print(name, "is complete"); return
    W, H = (int(round(w * 1.0833 / 2)) * 2, int(round(h * 1.0833 / 2)) * 2) if still else (w, h); G.OPT["layers"] = float(OPT.get("layers", 0.8)); G.OPT["bevel_samples"] = 2; t0 = time.time(); R.clean(); s = R.setup(W, H, spp, threads=int(OPT.get("threads", 2)), exposure=float(OPT.get("ev", EV.get(name, 0.9))), noise=float(OPT.get("noise", 0.03)), bounces=(4, 2, 3, 6, 6)); s.cycles.denoising_quality = "BALANCED"; s.cycles.denoising_prefilter = "FAST"; s.render.use_motion_blur = blur
    fr = f(); s.cycles.use_light_tree = "sun" not in bpy.data.objects; print(f"{name}: scene in {time.time() - t0:.0f} s, {len(todo)} frames to do", flush=True); plate = f"{out}/plate_{W}.png"; extra = None
    if still:
        z0, z1, cx, cy = still
        if not os.path.exists(plate) and "dry" not in OPT:
            fr(n - 1); mv = [o for o in moving()]
            for o in mv: o.hide_render = True
            s.cycles.samples = int(OPT.get("platespp", 4 * spp)); s.cycles.adaptive_threshold = 0.015; R.render(plate + ".tmp.png"); os.replace(plate + ".tmp.png", plate); s.cycles.samples = spp; s.cycles.adaptive_threshold = float(OPT.get("noise", 0.03))
            for o in mv: o.hide_render = False
        if "heaps" in globals() and heaps: extra = np.array([(x + i * 1.6 * q, y + j * 1.6 * q, k * hh * 1.4) for x, y, q, hh in heaps for i in (-1, 1) for j in (-1, 1) for k in (0, 1)])
    if "dry" in OPT:                                                                              # only says how much of the picture has to be rendered
        for i in todo:
            fr(i); q = rect(W, H, extra); p = project(bpy.context.scene.camera, np.vstack([points(o_) for o_ in moving() if o_.name.startswith("dart")]), W, H); print("dart x %.2f..%.2f y %.2f..%.2f" % (p[:, 0].min() / W, p[:, 0].max() / W, p[:, 1].min() / H, p[:, 1].max() / H), end="  "); print(i, q, f"{(q[2] - q[0]) * (q[3] - q[1]) / W / H:.2f}")
        return
    for i in todo:
        o = f"{out}/{i:04d}.png"
        if os.path.exists(o): continue
        c0 = os.times(); fr(i)
        if not still: R.render(o + ".tmp.png"); os.replace(o + ".tmp.png", o)
        else: q = rect(W, H, extra); region(W, H, q); R.render(o + ".part.png"); region(W, H, None); u = i / (n - 1); compose(plate, o + ".part.png", q, o, W, H, w, h, z0 + (z1 - z0) * (0.35 * u + 0.65 * ease(u)), cx, cy); os.remove(o + ".part.png"); print("  part of the picture", q, f"{(q[2] - q[0]) * (q[3] - q[1]) / W / H:.2f}")
        c1 = os.times(); print(f"  processor {c1.user + c1.system - c0.user - c0.system:.0f} s", flush=True)


if __name__ == "__main__": main()
