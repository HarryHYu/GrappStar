"""The flight and the flip: ea4_flight (beside the dart, then through its own nose camera) and ea5_flip (it lies on its back like a beetle and helps itself up).
Both happen in one and the same field: 0, 0 = where the dart comes down, the rover stands at x = -5.1 m. The flight is mission.Flight (as in films.c_flight2), the landing is the calculated one
of films.d_righting2 (data/landing_v48.json). Only the time is stretched, the cameras are new. Drawn, not calculated: crumbs, and the line where it lies on the ground.
  python film_flight.py map        looks for the points that the nose camera finds (stones, clods, tufts that really stand in the scene) -> flight_map.json"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import numpy as np, bpy
from mathutils import Matrix, Vector
import anim as A, shots as S, films as F, gs_mats as G, gs_env as E, gs_models as D, outside2 as O2
from mission import Mission, Flight, T, Rot
from film import shot
FPS = 24; MAP = os.path.join(HERE, "flight_map.json")
NOSE0 = 3.60                                                       # ea4: from this second on we look out of the nose camera
CUT5 = 2.0                                                         # ea5: the second camera


def quick():
    """settings of the old outside films: they save a third of the time and look the same"""
    G.OPT["layers"], G.OPT["bevel_samples"] = 0.8, 2; c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 4, 2, 3, 6, 6; c.denoising_quality = "BALANCED"; c.denoising_prefilter = "ACCURATE"; c.use_light_tree = False


class Place:
    """the field with the rover that has fired. lane: the bare way under the line, as in the old films; without it the grass grows thick between rover and landing place"""
    def __init__(s, lane=True, dirt=0.12):
        quick(); s.m = m = Mission(near=S.NEAR); t1 = m.ev["anchored"]; x0 = (S.NEAR - 6216.888) / 1000; G.rope(col=F.CORD); w, d, X, j, t = S.anchored(t1); s.w, s.d = w, d; py = (O2.MIDY - w.o[1]) / 1000
        s.f = f = E.Field(3, near=(0.5, 0.42), flat=[(-0.11, 0.09, -0.09, 0.09, 0.0022, 0.07)]); f.build(); f.crumbs(46000, R=0.62, clear=[(-0.05, 0.05, -0.04, 0.04)], track=(0.0, 0.35, 20000)); O2.soft_ground(f, x0, py, x0 + 0.092, x0 - 1.1, x0 + 1.35)
        F._meadow2(f, 0.36, track=(0.03, 0.42), h=11.0)
        if not lane:
            n = lambda x, y: f._s(f.a2, x * 5, y * 5, 0.02); car = lambda x, y: np.clip((np.maximum(np.abs(y - py) - 0.42, x - x0 - 1.1) + 0.10 * n(x, y)) / 0.3, 0, 1); bare = lambda x, y: np.clip((np.hypot(x / 1.25, y) - 0.62) / 0.4 + 0.25 * n(x, y), 0, 1)
            f.grass(36000, (-7.0, 5.0, -3.5, 6.0), lambda x, y: (0.45 + 0.55 * (f._s(f.a2, x * 3, y * 3, 0.02) > -0.6)) * car(x, y) * bare(x, y), 0.055, 26, 31, "grass_way", 0.7, 1.4, 0.035, 0.0026)
            s.things(py, x0)
        s.L, s.rv = F._on_rover(w, t1); import film_base; film_base.dress(s.L); J = m.joints(t1); s.rx = J.pop("rover"); s.off = w.p((s.rx, 0, O2.LIFT)); s.L.set(J, off=s.off); s.rv.set(np.array([s.rx, 0, S.GZ]) - w.o, 0.0); s.sun = E.sun_sky(292.0, 17.0, 4.4, 1.0); d.set_dirt(dirt); s.X, s.t1 = X, t1


    def things(s, py, x0):
        """some bigger stones and higher tufts that a camera can hold on to; none where the dart comes down or where the wheels stand"""
        q = np.random.default_rng(12); f = s.f; free = lambda x, y, a: (np.hypot(x, y) > a) & ~((np.abs(y - py) < 0.45) & (x < x0 + 1.2)); st, src = E.stone_mat(), []
        for i in range(8): v, g = E.ico(4, 330 + i, 0.13, 0.62, 2.6); src.append(D.obj("r", D.mesh("r", v, g, st, smooth=0), "ENV")); src[-1].data.shade_smooth()
        x, y = np.r_[q.uniform(-3.4, 2.6, 150), q.normal(0, 0.55, 60)], np.r_[q.uniform(-1.9, 1.9, 150), q.normal(0, 0.5, 60)]; ok = free(x, y, 0.34); x, y = x[ok], y[ok]; n = len(x); z = 0.013 + 0.024 * q.random(n) ** 1.8; E.scatter("rocks", src, np.c_[x, y, f.z(x, y, False) + z * 0.18], np.c_[q.normal(0, 0.15, (n, 2)), q.uniform(0, 6.283, n)], z, q.integers(0, 8, n))
        f.grass(110, (-3.4, 3.0, -2.0, 2.0), lambda x, y: free(x, y, 0.55) * 1.0, 0.105, 46, 41, "grass_tall", 0.8, 1.3, 0.030, 0.0030)


def mm(X): return D.mat(X)                                        # 4x4 in mm -> Blender's in metres


def key(o, i, at, s, h=0.5):
    """o moves by at(second of the shot): place now, blur of half a picture"""
    A.move(o, i, at(s - h / FPS), at(s + h / FPS), at(s))


def look(p, q, roll=0.0):
    p, q = Vector(p), Vector(q); R = (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z"); R.translation = p; return R


# ------------------------------------------------------------------------------------------------ ea4
class Air:
    """the dart in the air, in the frame of the field (mm)"""
    def __init__(s, off):
        s.F = Flight(Mission(), ground=S.GZ - O2.LIFT, T=None); s.off = np.asarray(off, float); q = np.linspace(0.85, s.F.T, 200); low = [min((s.X(t) @ [a, 0, b, 1])[2] for a, b in ((0, -11), (0, 11), (14, -21), (160, -21))) for t in q]; s.T1 = float(q[int(np.argmax(np.array(low) < 4.0))]) if min(low) < 4.0 else s.F.T
        s.time = A.path([(0.0, 0.012), (0.55, 0.115), (1.3, 0.205), (2.6, 0.375), (NOSE0, 0.490), (4.6, 0.590), (5.8, 0.735), (6.6, 0.852), (7.0, s.T1)])
    def tm(s, q): return float(s.time(q)[0]) if q >= 0 else 0.012 + q * 0.19
    def X(s, t): return T(s.off) @ s.F.at(t)[0]
    def line(s, t): return s.F.at(t)[1] + s.off
    def cg(s, t): return (s.X(t) @ [80, 0, 0, 1])[:3]
    def eye(s, t):
        """the nose camera, fixed in the nose: it turns and shakes with the dart. 4x4 in metres"""
        X = s.X(t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = X[:3, 1], X[:3, 2], X[:3, 0]; M[:3, 3] = (X @ [-1.5, 0, -2.4, 1])[:3]; return mm(M)


NOSELENS = 15.5                                                    # mm on 36: a wide lens, like the small cameras of this kind


def outside(air):
    """the camera beside the dart: one single turn from behind its tail along its side to the front and into its lens. at(second) -> 4x4, lens, distance"""
    w = A.path([(0.0, -140, 15, math.log(0.42), 27, 0.0, 0), (0.6, -143, 13, math.log(0.35), 27, 0.0, 5), (1.5, -108, 8, math.log(0.33), 29, 0.0, 6), (2.3, -58, 15, math.log(0.35), 29, 0.10, -3), (2.95, -17, 11, math.log(0.25), 32, 0.72, -2), (3.3, -4, -10, math.log(0.075), 38, 1.0, 0), (NOSE0, 0, -19, math.log(0.0042), 38, 1.0, 0)])
    def at(q):
        a, e, d, lens, b, roll = w(q); X = air.X(air.tm(q)); c = air.cg(air.tm(q)) / 1000; n = (X @ [1.2, 0, -2.4, 1])[:3] / 1000; P = c + (n - c) * b; a, e = math.radians(a), math.radians(e); v = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); k = A.soft((q - 2.9) / 0.45); v = v * (1 - k) + -X[:3, 0] * k; v /= np.linalg.norm(v); d = math.exp(d)
        side = (np.array([0.0, 0, 0.012]) + X[:3, 0] * 0.03) * (1 - b); return look(P + v * d, P + side, roll), float(lens), d
    return at


@shot("ea4_flight", ev=0.6, noise=0.04, spp=7)
def ea4_flight(o):
    pl = Place(lane=False, dirt=0.0); d, L, m = pl.d, pl.L, pl.m; air = Air(pl.off); way = outside(air); print("flight %.2f m, %.2f s in the air, ends at %.3f s" % (air.F.range, air.F.T, air.T1)); cam = E.camera((0, -1, 0), (0, 0, 0), 30, 9.0); cam.data.clip_start = 0.0005; line = O2.Line2(cam, 1.9); sep = m.ev["sep"]; cyc = bpy.context.scene.cycles; spp = cyc.samples                # the raw picture of the nose camera needs fewer samples
    pts = json.load(open(MAP))["points"] if os.path.exists(MAP) and "nomap" not in o else []
    def fr(i):
        s = i / FPS; t = air.tm(s); nose = s >= NOSE0; cyc.samples = max(4, round(spp * 0.62)) if nose else spp; d.pose(); key(d.root, i, lambda q: mm(air.X(air.tm(q))), s); J = m.joints(sep + t); J.pop("rover"); L.set(J, off=pl.off)
        if nose: key(cam, i, lambda q: air.eye(air.tm(max(q, NOSE0))), s, 0.18); cam.data.lens = NOSELENS; cam.data.dof.use_dof = False; cam.data.clip_start = 0.002
        else: key(cam, i, lambda q: way(min(q, NOSE0))[0], s); _, cam.data.lens, k = way(s); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = k; cam.data.dof.aperture_fstop = 9.0 * max(1.0, 0.3 / k); cam.data.clip_start = 0.0005
        q = air.line(t); C = np.array((air.eye(t) if nose else way(s)[0]).translation); line.set(F.clean_rope(q), q[33], cam=C); c = air.cg(t); key(line.o, i, lambda u: Matrix.Translation(Vector((air.cg(air.tm(u)) - c) / 1000)), s)
    def marks(i):
        s = i / FPS
        if s < NOSE0: return {}
        E_ = np.array(air.eye(air.tm(s)).inverted()); return {str(k): p["p"] for k, p in enumerate(pts) if p["s"] <= s and (E_ @ [*p["p"], 1])[2] < -0.03}
    fr.marks = marks; fr.air = air; fr.pl = pl; return fr


def find_points():
    """walks along the flight and takes stones, clods and tufts that the nose camera can really see (a ray goes to each one)"""
    import gs_render as Rr, toon as K
    Rr.clean(); K._m.clear(); Rr.setup(640, 360, 4, threads=4); fr = ea4_flight(dict(nomap=1)); air, pl = fr.air, fr.pl; r = np.random.default_rng(4); C, kind = [], []
    for name, up, least in (("rocks", 0.55, 0.0), ("stones", 0.5, 0.0075), ("clods", 0.5, 0.0115), ("grass_tall", 0.07, 0.0), ("grass_way", 0.036, 1.25)):
        ob = bpy.data.objects.get(name)
        if ob is None: continue
        n = len(ob.data.vertices); v = np.empty(3 * n, np.float32); ob.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); z = np.empty(n, np.float32); ob.data.attributes["scl"].data.foreach_get("value", z); g = name.startswith("grass"); ok = z > least; v[:, 2] += z * up; C.append(v[ok]); kind += [("Tuft" if name == "grass_tall" else "tuft") if g else ("Stone" if name == "rocks" else "stone")] * int(ok.sum())
    C = np.vstack(C); kind = np.array(kind); print("things to look at:", len(C)); got = []; pic = []; fr(int(NOSE0 * FPS)); pl.d.root.location = (0, 0, 50); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); f0 = NOSELENS / 36
    first, last = int(round((NOSE0 + 0.45) * FPS)), int(round(6.6 * FPS))
    def flat(P, s): M = np.array(air.eye(air.tm(s)).inverted()); q = P @ M[:3, :3].T + M[:3, 3]; z = -q[:, 2]; zz = np.maximum(z, 1e-6); return 0.5 + f0 * q[:, 0] / zz, 0.5 - f0 * q[:, 1] / zz * 16 / 9, z
    for i in range(first, last + 1):
        s = i / FPS; x, y, z = flat(C, s); now = [flat(np.array([g["p"]]), s) for g in got]; now = [(float(a[0]), float(b[0])) for a, b, c in now if c > 0]; ok = np.flatnonzero((z > 0.12) & (z < 3.2) & (x > 0.05) & (x < 0.68) & (y > 0.06) & (y < 0.94)); first = np.array([dict(Stone=3.0, Tuft=2.0, stone=1.0, tuft=0.0)[q] for q in kind[ok]]); r_ = first + r.random(len(ok)) * 1.3; new = 0; want = 3 if s < 4.5 else 2; eye = air.eye(air.tm(s)).translation
        for k in ok[np.argsort(-r_)][:600]:
            if new >= want: break
            if any(math.hypot(x[k] - a, (y[k] - b) * 9 / 16) < 0.045 for a, b in now): continue
            p = Vector(C[k]); v = p - eye; hit = sc.ray_cast(dg, eye, v.normalized(), distance=v.length + 0.004)
            if hit[0] and (hit[1] - eye).length < v.length - (0.045 if "uft" in kind[k] else 0.010): continue
            new += 1; got.append(dict(p=[round(float(a), 4) for a in C[k]], s=round(s + float(r.uniform(-0.02, 0.02)), 3), kind=str(kind[k]).lower(), **{"from": [round(float(v_[0]), 3) for v_ in flat(C[k:k + 1], s + 0.14)[:2]]})); now.append((x[k], y[k]))
    way = [[round(float(a), 4) for a in air.cg(t) / 1000] for t in np.linspace(0, air.T1, 60)]; at = [[round(i / FPS, 3)] + [round(float(a), 4) for a in air.cg(air.tm(i / FPS)) / 1000] for i in range(0, 169)]
    json.dump(dict(what="ea4_flight: things in the drawn field that the nose camera can see (metres; x = the way of the flight, 0, 0 = landing place), s = second of the shot at which the point appears; way: the calculated way of the dart; at: where it is at each second of the shot", nose=NOSE0, rover=[round(pl.off[0] / 1000 - 0.08, 3), round((O2.MIDY + pl.off[1]) / 1000, 3)], way=way, at=at, points=got), open(MAP, "w")); print(MAP, len(got), "points", sum(g["kind"] == "stone" for g in got), "stones and clods")


# ------------------------------------------------------------------------------------------------ ea5
@shot("ea5_flip", ev=0.9, noise=0.04, spp=10)
def ea5_flip(o):
    pl = Place(); d, w, m, f, X = pl.d, pl.w, pl.m, pl.f, pl.X; H = F.Landing(os.path.join(S.DATA, "landing_v48.json"))
    # the time: the fall and the hop slowed down, a second of nothing, the first push of the leg as a twitch, waiting, then the real push, faster and faster
    one = A.path([(-0.1, -0.135), (0.30, 0.0), (0.55, 0.06), (1.45, 0.46), (1.8, 0.66), (2.0, 0.80)]); two = A.path([(2.0, 1.70), (3.22, 1.70), (3.36, 2.25), (3.80, 2.32), (4.75, 3.85), (5.05, 4.18), (5.33, 4.47), (5.70, 4.76), (6.10, 5.08), (6.35, 5.55), (6.92, 7.50), (7.04, 8.44), (7.66, 9.55), (8.15, 10.2)]); tm = lambda s: float((one if s < CUT5 else two)(s)[0])
    S0 = T((-12.0, -75.0, 0)); v0 = 6.8 * (H.at(0.0)[0][:3, :3] @ [-1000.0, 0, 0]); full = w.p(O2.rope_up(m, pl.t1, 0.0)); tie = np.linalg.inv(X) @ [*full[-1], 1.0]; lip = full[33]
    def pose(t):
        """before the first pose of the calculation: the same speed, backwards"""
        Y, lg, a, b = H.at(max(t, 0.0)); Y = S0 @ Y
        if t < 0: Y[:3, 3] += v0 * t - np.array([0, 0, 4905.0 * t * t])
        return Y, max(lg, 0.0), max(a, 0.0), max(b, 0.0)
    def dart(s): Y, lg, a, b = pose(tm(s)); d.pose(leg=lg, podL=a, podR=b, root=Y)
    end = lambda t: (pose(t)[0] @ tie)[:3]; rest = end(1.2)
    # the line, as in films.d_righting2
    def bed(p): g = f.z(p[:, 0] / 1000, p[:, 1] / 1000) * 1000; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; q = np.arange(0, L_[-1] + 4, 4.0); v = np.interp(q, L_, g); v = np.max([np.roll(v, k) for k in range(-4, 5)], 0); v = np.convolve(np.pad(v, 5, "edge"), np.hanning(13)[1:-1] / np.hanning(13).sum(), "valid"); return np.interp(L_, q, v) + 3.4
    def cord(t):
        b = end(t) if t < 0.8 else rest; u = 1 - np.linspace(1, 0, 900) ** 1.8; k = np.clip((t - 0.02) / 0.5, 0, 1); p = lip + u[:, None] * (b - lip); h = max(620.0 - 4905.0 * max(t + 0.02, 0.0) ** 2, -620.0); p[:, 2] += 4 * u * (1 - u) * h; p[:, 1] += k * 4 * u * (1 - u) * (38 * np.sin(9.0 * u + 0.6) + 22 * np.sin(23.0 * u)); p[:, 2] = np.maximum(p[:, 2], np.minimum(bed(p), np.linalg.norm(p - b, axis=1) * 0.5 + b[2])); return p
    lie = cord(1.2); n0 = int(np.flatnonzero(np.linalg.norm(lie - rest, axis=1) > 330.0)[-1])
    def last(t):
        Y = pose(t)[0]; b = end(t); a = lie[n0]; ta = lie[n0] - lie[n0 - 3]; ta = ta / np.linalg.norm(ta) * 330.0; tb = Y[:3, :3] @ [-1.0, 0, 0] * 260.0; u = np.linspace(0, 1, 70)[:, None]; p = a * (2 * u ** 3 - 3 * u * u + 1) + ta * (u ** 3 - 2 * u * u + u) + b * (3 * u * u - 2 * u ** 3) + tb * (u ** 3 - u * u); g = bed(p); q = np.linalg.norm(p - b, axis=1); p[:, 2] = np.maximum(np.minimum(g, b[2] + q * 0.5), b[2] - q * 0.55); p[-1] = b; return p
    falls = [F.O2.Falling(d, f, [q], when, seed=88 + k, ride=0, jump=n, up=up) for k, (q, when, n, up) in enumerate((((0.052, -0.076), (0.004, 0.030), 300, (0.45, 1.5)), ((0.030, 0.092), (0.33, 0.42), 170, (0.25, 0.9)), ((-0.035, 0.078), (0.50, 0.58), 150, (0.2, 0.7))))]
    # cameras: low on the ground while it hops, then nose to nose with the beetle, then back and round while it gets up
    camA = A.path([(0.0, 0.40, -0.42, 0.055, 0.00, -0.04, 0.140, 30), (0.5, 0.40, -0.42, 0.055, 0.01, -0.04, 0.115, 30), (1.0, 0.40, -0.41, 0.058, 0.01, 0.00, 0.110, 30), (1.5, 0.38, -0.38, 0.064, 0.025, 0.04, 0.050, 38), (2.0, 0.37, -0.36, 0.070, 0.03, 0.055, 0.035, 47)])
    # camB stands quite still until 3.8 s, so that the ground can not flicker in the silence; over_flight.py makes the slow push
    camB = A.path([(2.0, 0.238, -0.199, 0.048, 0.033, 0.050, 0.030, 40), (3.80, 0.238, -0.199, 0.048, 0.033, 0.050, 0.030, 40), (5.0, 0.310, -0.310, 0.110, 0.010, 0.010, 0.050, 38), (6.35, 0.275, -0.380, 0.135, 0.000, -0.025, 0.045, 38), (7.35, 0.220, -0.375, 0.125, -0.005, -0.030, 0.036, 47), (8.0, 0.200, -0.370, 0.120, -0.005, -0.030, 0.034, 50)])
    cam = E.camera((0.4, -0.4, 0.06), (0, 0, 0.1), 32, 11.0); line = O2.Line2(cam); B = [d.root] + [d.g[k] for k in ("leg", "podL", "podR", "axle")]
    def fr(i):
        s = i / FPS; t = tm(s); a = s < CUT5 - 1e-6; way = camA if a else camB; edge = lambda q: min(q, CUT5 - 0.001) if a else max(q, CUT5)
        F.blurred(B, i, lambda q: dart(edge(q)), s); [q.set(t) for q in falls]
        def at(q): c = way(edge(q)); return look(c[:3] + np.array(A.quake(q, 0.31, 0.0035, 0.35) if a else (0, 0, 0)), c[3:6])
        key(cam, i, at, s); cam.data.lens = float(way(s)[6]); cam.data.dof.focus_distance = float(np.linalg.norm(way(s)[:3] - (pose(t)[0] @ [30, 0, 0, 1])[:3] / 1000))
        q = np.vstack([full[:33], cord(t)]) if a else np.vstack([full[:33], lie[:n0], last(t)]); line.set(F.clean_rope(q), lip, cam=way(s)[:3])
    fr.pose = pose; fr.tm = tm; fr.pl = pl; return fr


if __name__ == "__main__" and "map" in sys.argv: find_points()
