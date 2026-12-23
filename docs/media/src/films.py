"""The films, one per stage.   python films.py NAME [W H SAMPLES] [key=value ...]
Every frame goes to GS_FRAMES/NAME/0000.png; a frame that is there already is left alone, so it can be stopped and started again. farm.sh does everything, down to the mp4."""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector, Matrix
import shots as S, gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import M
from mission import Mission, T, Rot
FR = os.environ.get("GS_FRAMES") or os.path.join(os.path.expanduser("~"), "gs_render", "frames")
FPS = 24
FILMS = {}
POSTER = dict(turn_dart=0, turn_launcher=0, a_draw=150, b_shot=100, c_flight=60, d_righting=120, e_drills=150, f_pull=120, g_home=60)                                                   # which frame is shown before the film runs (else the middle one)
OPT = S.OPT


def film(sec, blur=False):
    def d(f): FILMS[f.__name__] = (f, int(round(sec * FPS)), blur); return f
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
    def __init__(s, near): s.near, s.o = near, None
    def set(s, p, name="rope"):
        for o in [o for o in bpy.data.objects if o.name.startswith(name)]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if p is not None and len(p) > 2: s.o = D.line_obj(name, p, "LINE", 1.0, near=s.near)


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
    E.studio(0.0, 3.4, centre=(0, 0, 0.12)); E.camera((0.98, -1.12, 0.66), (0, 0, 0.145), 62, 16.0, focus=(0.08, -0.1, 0.2)); n = FILMS["turn_launcher"][1]
    def fr(i): piv.rotation_euler = (0, 0, 2 * math.pi * i / n)
    return fr


# ---------------------------------------------------------------- a the launcher draws itself, b the shot
@film(6.5)
def a_draw():
    w = S.World(); e = w.m.ev; t0 = e["cock0"]; w, L, d, f = S.launcher_field(t0); S.meadow(f, clear=0.62, film=True); E.sun_sky(300.0, 15.0, 4.0, 1.0); cam = E.camera((0.52, -0.92, 0.40), (0.03, -0.02, 0.20), 56, 11.0, focus=(0.0, -0.12, 0.22)); tm = tmap([(0, t0 - 0.3), (0.5, t0), (5.9, e["cocked"]), (6.5, e["cocked"] + 0.6)]); rp = Rope((2000, 0))
    def fr(i):
        t = tm(i / FPS); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); rp.set(clean_rope(w.p(w.m.rope(t)))); u = ease(i / FPS / 6.5); cam_key(cam, (0.52 + 0.14 * u, -0.92 + 0.10 * u, 0.40 + 0.02 * u), (0.03, -0.02, 0.20), None, (0.0, -0.12, 0.22))
    return fr


@film(6.0, blur=True)
def b_shot():
    w = S.World(); e = w.m.ev; t0 = e["fire3"]; w, L, d, f = S.launcher_field(t0); S.meadow(f, clear=0.62, film=True); E.sun_sky(300.0, 15.0, 4.0, 1.0); cam = E.camera((0.72, -0.86, 0.36), (0.12, -0.02, 0.23), 50, 8.0, focus=(0.08, -0.1, 0.26))
    r = e["release"]; tm = tmap([(0, r - 0.35), (1.2, r - 0.004), (4.6, e["sep"]), (6.0, e["sep"] + 0.055)]); rp = Rope((2000, 300))
    def fr(i):
        s = i / FPS; t = tm(s); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); rp.set(clean_rope(w.p(w.m.rope(t)))); u = ease(s / 6.0); cam_key(cam, (0.72 + 0.10 * u, -0.86, 0.36), (0.10 + 0.10 * u, -0.02, 0.23 + 0.03 * u), None, (0.08, -0.1, 0.26))
    return fr


# ---------------------------------------------------------------- c the flight
@film(5.0, blur=True)
def c_flight():
    m = Mission(); e = m.ev; w = S.World(0, 0); f = E.Field(9, near=(0.5, 0.5), step=0.004); f.build(); f.grass(26000, (-1.5, 8.5, -1.2, 7.0), lambda x, y: 0.9 + 0 * x, 0.055, 26, 31, "grass_mid", 0.7, 1.4, 0.03, 0.0024); E.far_grass(8.0); E.horizon(); E.sun_sky(300.0, 15.0, 4.0, 1.0); d = D.Dart(); tm = tmap([(0, e["sep"] + 0.015), (5.0, e["impact"] - 0.02)]); rp = Rope((0, 500)); cam = E.camera((0, -1, 0.5), (0, 0, 0.5), 60, 6.3)
    def fr(i):
        s = i / FPS; t = tm(s); j = m.joints(t); X = w.M(m.dart(t)); d.pose(podL=j["dart_pod_L"], podR=j["dart_pod_R"], leg=j["dart_leg"], augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=X); rp.set(clean_rope(w.p(m.rope(t)))); c = (X @ [80, 0, 0, 1])[:3] / 1000; u = ease(s / 5.0); a = math.radians(-62 - 40 * u); b = c + np.array([0.52 * math.cos(a), 0.52 * math.sin(a), 0.045 - 0.05 * u]); b[2] = max(b[2], 0.09); cam_key(cam, tuple(b), tuple(c + np.array([-0.03, 0, 0.0])), 46, tuple(c))
    return fr


# ---------------------------------------------------------------- d landing on the back and righting by the leg
@film(8.0, blur=True)
def d_righting():
    L = Landing(); X, *_ = L.at(1.0); c = (X @ [75, 0, 0, 1])[:3]; f = E.Field(13, near=(0.5, 0.42), flat=[(-0.10, 0.10, -0.05, 0.05, -0.0004, 0.05)]); f.build(); f.crumbs(46000, R=0.6, clear=[(-0.11, 0.11, -0.07, 0.10)], seed=14, stones=500); S.meadow(f, clear=0.38, film=True); E.sun_sky(236.0, 17.0, 4.2, 1.0); d = D.Dart(dirt=0.08); cam = E.camera((0.16, -0.50, 0.17), (-0.01, 0.015, 0.045), 48, 11.0, focus=(0, 0, 0.03)); S0 = T((-c[0], -c[1], 0))
    tm = tmap([(0, 0.0), (1.5, 0.42), (2.0, 1.25), (5.4, 5.3), (7.0, 7.0), (7.6, 8.4), (8.0, 8.7)])
    def fr(i): X, lg, pl, pr = L.at(tm(i / FPS)); d.pose(leg=max(lg, 0), podL=max(pl, 0), podR=max(pr, 0), root=S0 @ X)
    return fr


# ---------------------------------------------------------------- e drills down and in, f pull, g let go and home
def _anchor_scene(t, seed=3, track=True, heap=0.0095, film_=True, crumbs=46000):
    w, d, X, j, t = S.anchored(t); f, en = S.field_anchor(d, X, 50.0, seed=seed, heap=heap); f.crumbs(crumbs, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000) if track else None); S.meadow(f, clear=0.36, film=film_, track=(0.03, 0.42) if track else None); return w, d, f, en


class Heaps:
    """the loose soil round the drills grows as they go in: ground and crumbs between height 0 and the full height"""
    def __init__(s, f):
        s.f = f; s.sets = []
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


@film(7.0)
def e_drills():
    m = Mission(); e = m.ev; w, d, f, en = _anchor_scene(e["anchored"], track=False); E.sun_sky(236.0, 16.0, 4.2, 1.0); H = Heaps(f); cam = E.camera((0.20, -0.36, 0.115), (0.012, -0.01, 0.035), 48, 11.0, focus=(0.01, -0.025, 0.035)); tm = tmap([(0, e["deploy0"] - 0.05), (0.3, e["deploy0"]), (6.6, e["anchored"]), (7.0, e["anchored"] + 0.3)]); full = m.joints(e["anchored"])["dart_pod_L"]; rp = S.rope_far(w, e["anchored"], 400.0)
    def fr(i):
        t = tm(i / FPS); X, j = S.dart_at(w, d, t); g = j["dart_pod_L"]; H.set(ease((g - 16.0) / (full - 16.0))); k = min(1.0, max(0.0, (g - 14) / 30)); d.set_dirt(0.08, 0.0, {q: 0.10 + 0.65 * k for q in ("drill_leg_L_auger", "drill_leg_R_auger")}); u = ease(i / FPS / 7.0); cam_key(cam, (0.20 + 0.04 * u, -0.36 + 0.03 * u, 0.115 - 0.01 * u), (0.012, -0.01, 0.035), None, (0.01, -0.025, 0.035))
    return fr


@film(7.0)
def f_pull():
    m = Mission(); e = m.ev; w, d, f, en = _anchor_scene(e["tension40"]); E.sun_sky(232.0, 15.0, 4.2, 1.0); t0 = e["tow0"]; L = S.launcher_at(w, t0); bl = bpy.data.objects["block"]; b0 = bl.matrix_basis.copy(); r0 = m.joints(t0)["rover"]; cam = E.camera((0.59, -0.19, 0.088), (0.0, -0.096, 0.056), 60, 16.0, focus=(0.03, -0.018, 0.045)); tm = tmap([(0, t0 - 0.1), (0.4, t0), (1.0, e["taut"]), (2.2, e["tension40"]), (6.8, e["rover1"]), (7.0, e["rover1"])]); rp = Rope((0, 700))
    d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")})
    def fr(i):
        t = tm(i / FPS); S.dart_at(w, d, t); J = m.joints(t); rv = J.pop("rover"); L.set(J, off=w.p((rv, 0, 0))); bl.matrix_basis = Matrix.Translation(((rv - r0) / 1000, 0, 0)) @ b0; rp.set(clean_rope(w.p(m.rope(t)))[-40:])
    return fr


@film(7.5)
def g_home():
    m = Mission(); e = m.ev; w, d, f, en = _anchor_scene(e["tension40"]); E.sun_sky(232.0, 15.0, 4.2, 1.0); t0 = e["release0"]; L = S.launcher_at(w, t0); H = Heaps(f); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); cam = E.camera((0.52, -0.30, 0.13), (-0.12, 0.0, 0.05), 40, 11.0, focus=(0.0, -0.018, 0.04)); tm = tmap([(0, t0 - 0.2), (0.3, t0), (4.4, e["release1"]), (4.8, e["reel0"]), (7.5, e["reel1"])]); rp = Rope((0, 700))
    def fr(i): t = tm(i / FPS); S.dart_at(w, d, t); J = m.joints(t); rv = J.pop("rover"); L.set(J, off=w.p((rv, 0, 0))); rp.set(clean_rope(w.p(m.rope(t))))
    return fr


# ----------------------------------------------------------------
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
    pos = [q for q in a[1:] if "=" not in q]; W, H, spp = (int(pos[0]), int(pos[1]), int(pos[2])) if len(pos) >= 3 else (1920, 1080, 24)
    for q in a[1:]:
        if "=" in q: k, v = q.split("=", 1); OPT[k] = v
    f, n, blur = FILMS[name]; out = OPT.get("dir") or os.path.join(FR, name); os.makedirs(out, exist_ok=True); fl = [int(x) for x in OPT["frames"].split(",")] if "frames" in OPT else list(range(int(OPT.get("from", 0)), min(n, int(OPT.get("to", n - 1)) + 1))); step = int(OPT.get("step", 1)); fl = [i for i in fl if i % step == 0 and not os.path.exists(f"{out}/{i:04d}.png")]
    if not fl: print(name, "is complete"); return
    G.OPT["bevel"] = OPT.get("bevel", "0") == "1"; G.OPT["layers"] = float(OPT.get("layers", 0.8)); t0 = time.time(); R.clean(); s = R.setup(W, H, spp, threads=int(OPT.get("threads", 2)), exposure=float(OPT.get("ev", 0.8 if not name.startswith("turn") else 0.0)), noise=float(OPT.get("noise", 0.03)), bounces=(4, 2, 3, 6, 6), persistent=OPT.get("persist", "0") == "1"); s.cycles.denoising_quality = "BALANCED"; s.cycles.denoising_prefilter = "FAST"
    if blur: s.render.use_motion_blur = False
    fr = f(); s.cycles.use_light_tree = "sun" not in bpy.data.objects; print(f"{name}: scene in {time.time() - t0:.0f} s, {len(fl)} frames to do", flush=True); ck = OPT.get("limit"); t0 = time.time()
    for i in fl:
        if os.path.exists(f"{out}/{i:04d}.png"): continue
        fr(i); s.cycles.seed = i; R.render(f"{out}/{i:04d}.png")
        if ck and time.time() - t0 > float(ck): print("stopped by the time limit"); break


if __name__ == "__main__": main()
