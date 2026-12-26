"""Second version of the flight: ea4b_flight (16 s: it feels how it flies / its camera sees the stone / the rope pulses three times and holds it back / it lands short) and ea5b_flip (it tips over onto its back, the leg pushes it over its nose onto its belly).
The way is calculated: mission.Flight from the higher deck of the big rover, and three pulls of the rope, PULL newtons for LONG seconds each, towards the launcher. Every ring lies where the dart would come down
if nothing more happened. Drawn larger than true: the waves in the rope, the small jerk of the dart when a wave arrives, and the dart in the wide picture (SCALE). 0, 0 = where it comes down.
  python film_pulse.py map        looks for the points that the nose camera finds -> pulse_map.json"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import copy
import numpy as np, bpy
from mathutils import Matrix, Vector
import anim as A, shots as S, films as F, gs_mats as G, gs_env as E, gs_models as D, outside2 as O2, timeline as TL, ea_hazard as HZ, film_flight as FF, film_scan as SC, film_launch as FL
from mission import Mission, Flight, T, Rot
from film import shot
FPS = 24; MAP = os.path.join(HERE, "pulse_map.json"); mm = D.mat
CUT1, CUT2, END = 3.0, 7.0, 16.0                                   # seconds: out of the nose from CUT1, from the side from CUT2
WHEN = (0.600, 0.680, 0.760); PULL, LONG = 3.0, 0.050               # the pulls: seconds after leaving the sled, newtons, seconds
SENT, HIT = (7.9, 9.55, 11.1), (9.0, 10.6, 12.1)                    # seconds of the shot: a wave leaves the rover, it arrives at the dart
XEND = -0.06                                                       # m: the middle of the dart when it touches the ground


def bigger(k=TL.BIG):
    """the big rover (way 1), set here because this shot stands in one process with the old ones"""
    O2.BIG = k; O2.TRACK, O2.R_ = 208.0 * k, 72.0 * k; O2.AXLES = tuple(O2._bx(q) for q in (-268.0, -88.0, 92.0)); O2.SINK, O2.DECK = 7.0 * math.sqrt(k), 142.0 * k; O2.LIFT = O2.DECK - O2.SINK


class Way:
    """the free flight, and the same one with 1, 2, 3 pulls. fl[n] = mission.Flight with n pulls"""
    def __init__(s, m):
        s.fl = [Flight(m, ground=S.GZ - O2.LIFT, T=None)]; f = s.fl[0]; f.E = 3e-2; H = (f.x0[2] - S.GZ + O2.LIFT) / 1000
        for n in (1, 2, 3):
            a = math.radians(f.PITCH); v = f.V * np.array([math.cos(a), math.sin(a)]); p = np.zeros(2); dt = 1e-4; P, W = [p], [v]
            while P[-1][1] + H > 0.024:
                t = len(P) * dt; q = np.linalg.norm(v); acc = np.array([0, -9.81]) - v / q * (0.6 * f.CDA * q * q + f.LINE) / f.MASS
                if any(w <= t < w + LONG for w in WHEN[:n]): acc = acc - PULL / f.MASS * p / np.linalg.norm(p)
                v = v + acc * dt; p = p + v * dt; P.append(p); W.append(v)
            g = copy.copy(f); g.P, g.W, g.T = np.array(P), np.array(W), len(P) * dt; g.range = g.P[-1, 0]; s.fl.append(g)
    def cg(s, n, t): f = s.fl[n]; return (f.at(t)[0] @ [80, 0, 0, 1])[:3]


class Shifted:
    """SCAN's place, seen from here: its x, y are ours + d"""
    def __init__(s, f, d): s.f, s.d, s.a2 = f, d, f.a2
    def z(s, x, y, micro=True): return s.f.z(np.asarray(x, float) - s.d[0], np.asarray(y, float) - s.d[1], micro)
    def _s(s, *a): return s.f._s(*a)
    def grass(s, *a, **k): return E.Field.grass(s, *a, **k)


def strip(f, spot):
    """the ground of ea2b_scan round our spot: the brown strip from the rover to behind the stone, the same tufts and stones beside it, meadow outside, woods"""
    d = (HZ.PICKED - spot[0], SC.LANE - spot[1]); had = set(bpy.data.objects); SC.ground(Shifted(f, d)); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - had:
        if o.parent is None and any(c.name for c in o.users_collection): o.location.x -= d[0]; o.location.y -= d[1]
    import bmesh
    for name in ("clods_a", "grass_near", "grass_mid"):                  # the dart lands on smooth soil: no big clods there
        o = bpy.data.objects.get(name); me = o.data; n = len(me.vertices); v = np.empty(3 * n, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); z = np.empty(n, np.float32); me.attributes["scl"].data.foreach_get("value", z); bad = np.hypot((v[:, 0] - d[0] - 0.02) / 1.25, v[:, 1] - d[1]) < 0.25
        if name == "clods_a": bad &= z > 0.0036
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in np.flatnonzero(bad)], context="VERTS"); bm.to_mesh(me); bm.free()
    for m in bpy.data.materials:                                        # as in film_scan.quick: the soil without its finest noise, nobody sees it, saves time
        if m.name.startswith(("soil", "crumb")) and m.node_tree:
            for q in m.node_tree.nodes:
                if q.type == "TEX_NOISE" and not q.inputs["Detail"].is_linked: q.inputs["Detail"].default_value = min(q.inputs["Detail"].default_value, 2.5)
                elif q.type == "TEX_VORONOI" and q.feature == "SMOOTH_F1": q.feature = "F1"


def rock(f, x, y, k=1.0, up=0.02, turn=0.6, broken=True):
    """the big stone: rough, with broken edges, half in the soil. broken=False: a round field stone, for near views"""
    n = G.N("rock_grey"); p = n.mm(); a = n.noise(p, 0.05, 5.0, 0.62); b = n.noise(p, 0.7, 5.0, 0.72); c = n.mix(n.remap(a, 0.35, 0.68, 0, 1), G.srgb("#5d5f61"), G.srgb("#8d8c88")); c = n.mix(n.remap(b, 0.55, 0.72, 0, 0.7), c, G.srgb("#3c3e41")); m = n.finish(n.bsdf(base=c, rough=0.88, spec=0.25, normal=n.bump(b, 0.0025, 1.0)))
    v, g = E.ico(6, 318, 0.20, 0.80, 1.0); q = np.random.default_rng(5)
    if not broken: v, g = E.ico(6, 311, 0.13, 0.78, 2.4)
    for _ in range(9 if broken else 0): w = q.normal(size=3); w[2] = abs(w[2]) * 0.8; w /= np.linalg.norm(w); h = q.uniform(0.60, 0.80); e = np.maximum(v @ w - h, 0); v = v - 0.93 * e[:, None] * w                    # flat broken faces with edges between them
    v = v + 0.012 * np.sin(v @ q.normal(size=(3, 3)) * 17); o = D.obj("hazard_stone", D.mesh("hazard_stone", v * np.array((0.165, 0.200, 0.150)) * k, g, m, smooth=24), "ENV"); o.location = (x, y, float(f.z(x, y)) + up * k); o.rotation_euler = (0.10, -0.12, turn); return o


HOLE = (0.166, 0.108)                                              # m: how deep the front and the rear wheels are in: to the hubs, as in ea1b (film_launch.DigInB) times TL.BIG


def dug(x, y, z, x0, py, f):
    """the ground z (m) at x, y with the holes that the six wheels have dug, the thrown-up soil beside them and the heap behind"""
    k = O2.BIG; R_, xs, half = O2.R_ / 1000, [x0 + a / 1000 for a in O2.AXLES], 0.029 * k; n = f._s(f.b, x, y, f.dx); m = f._s(f.a, x, y, f.dx); out = z.copy(); dep = lambda a: np.interp(a, (xs[0], xs[2]), (HOLE[1], HOLE[0])); c = 0.70 * R_; h = R_ - math.sqrt(R_ * R_ - c * c)
    for sd in (-1, 1):
        q = np.abs(y - py - sd * O2.TRACK / 1000) + 0.004 * m; fl = np.full(np.shape(x), 9.0)
        for a in xs: u = np.abs(x - a); fl = np.minimum(fl, -dep(a) + np.where(u < c, R_ - np.sqrt(np.maximum(R_ * R_ - u * u, 0)), h + (u - c) * 1.0))
        d = np.maximum(-fl, 0) * 0.55 + 0.45 * np.interp(x, (xs[0] - 0.24, xs[0] - 0.05, xs[2] + 0.05, xs[2] + 0.17), (0, HOLE[1], HOLE[0], 0)); inner = (y - py) * sd < O2.TRACK / 1000
        rim = d * 0.42 * np.exp(-((q - half - 0.030 - 0.25 * d) / (0.026 + 0.24 * d)) ** 2) * np.clip(0.95 + 0.20 * n + 0.22 * m, 0.4, 1.6) * np.where(inner, 0.55, 1.0); back = xs[0] - R_ - 0.12; heap = 0.080 * np.exp(-((x - back) / np.where(x < back, 0.21, 0.09)) ** 2 - (q / 0.115) ** 2) * np.clip(1 + 0.22 * m + 0.20 * n, 0.4, 1.6)
        out = np.maximum(out, z + rim + heap); wall = fl + 0.003 * n + np.maximum(q - half, 0) * 2.0; out = np.where(wall < out, np.maximum(wall, fl), out)
    return out


def stuck(s):
    """the rover sits in the soil to its hubs, as before and after this shot. Rover and launcher hang on one empty; s.low: its place (m)"""
    k = O2.BIG; xs = [s.x0 + a / 1000 for a in O2.AXLES]; a = math.asin((HOLE[0] - HOLE[1]) / (xs[2] - xs[0])); s.low = np.array(Matrix.Translation((xs[2], 0, O2.SINK / 1000 - HOLE[0])) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((-xs[2], 0, 0)))
    car = bpy.data.objects.new("car", None); D.coll("BASE").objects.link(car); car.matrix_basis = Matrix(s.low); s.rv.root.parent = car; s.L.root.parent = car; FL.Watch(s.L.root).set(0.0)
    me = bpy.data.objects["ground2"].data; v = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); near = lambda x, y: (np.abs(x - s.x0 + 0.2) < 1.3) & (np.abs(y - s.py) < 0.93); i = near(v[:, 0], v[:, 1]); z = v[i, 2].copy(); v[i, 2] = dug(v[i, 0], v[i, 1], z, s.x0, s.py, s.f); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.update()
    w = np.empty(len(v), np.float32); me.attributes["moist"].data.foreach_get("value", w); w[i] = np.maximum(w[i], np.clip(np.abs(v[i, 2] - z) / 0.05, 0, 0.6)); me.attributes["moist"].data.foreach_set("value", w)
    for o in list(bpy.data.objects):                                   # everything that lies there goes along with the ground
        if o.type != "MESH" or "scl" not in o.data.attributes or not o.name.startswith(("clods", "crumbs", "stones", "straw", "grass")): continue
        p = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", p); p = p.reshape(-1, 3); i = near(p[:, 0], p[:, 1])
        if i.any(): b = p[i, 2].astype(float); g = s.f.z(p[i, 0].astype(float), p[i, 1].astype(float)); e = dug(p[i, 0].astype(float), p[i, 1].astype(float), g, s.x0, s.py, s.f) - g; p[i, 2] = b + e; o.data.vertices.foreach_set("co", p.ravel()); o.data.update()
    q = np.random.default_rng(23); n = 5200; x, y = q.uniform(xs[0] - 0.75, xs[2] + 0.42, n), s.py + q.choice((-1, 1), n) * (O2.TRACK / 1000 + q.normal(0, 0.13, n)); g = s.f.z(x, y); e = dug(x, y, g, s.x0, s.py, s.f); ok = (e - g > 0.006) | (q.random(n) < 0.10) & (e - g > -0.004); x, y, e = x[ok], y[ok], e[ok]; z = 0.004 + 0.018 * q.random(len(x)) ** 2.6; src = []
    for j in range(6): vv, ff = E.ico(2, 610 + j, 0.24, 0.72); src.append(D.obj("t", D.mesh("t", vv, ff, E.soil_mat("crumb8", True), smooth=0), "ENV")); src[-1].data.shade_smooth()
    E.scatter("thrown", src, np.c_[x, y, e + 0.15 * z], q.uniform(0, 6.283, (len(x), 3)), z, q.integers(0, 6, len(x)))


class Field2:
    """the field of film_flight.Place, with the big rover, the hump and the stone"""
    def __init__(s, dirt=0.0):
        FF.quick(); bigger(); s.m = m = Mission(near=S.NEAR); t1 = m.ev["anchored"]; G.rope(col=F.CORD); w, d, X, j, t = S.anchored(t1); s.w, s.d = w, d; s.way = Way(m); s.L, s.rv = F._on_rover(w, t1); J = m.joints(t1); s.rx = J.pop("rover"); s.off = np.asarray(w.p((s.rx, 0, O2.LIFT)), float)
        s.off[0] += XEND * 1000 - (s.way.cg(3, 9)[0] + s.off[0]); x0 = s.off[0] / 1000; py = (O2.MIDY - w.o[1]) / 1000; s.x0, s.py = x0, py; s.spot = spot = tuple(float(q) for q in (s.way.cg(0, 9)[:2] + s.off[:2]) / 1000)
        print("free %.3f m, with the pulls %s m; they shorten it by %.2f m; the stone at %.2f" % (s.way.fl[0].range, ["%.3f" % f.range for f in s.way.fl[1:]], s.way.fl[0].range - s.way.fl[3].range, spot[0]))
        s.f = f = E.Field(3, near=(0.62, 0.5), flat=[(-0.11, 0.09, -0.09, 0.09, 0.0022, 0.07)]); HZ.shape(f, spot); f.build(); f.crumbs(46000, R=0.70, clear=[(-0.05, 0.05, -0.04, 0.04)], track=(0.0, 0.35, 20000)); front = x0 + O2.AXLES[2] / 1000; O2.soft_ground(f, x0, py, front, x0 - 2.3, x0 + 1.2, half=0.95, step=0.007); s.stone = rock(f, spot[0] - HZ.STONE["back"], spot[1], up=0.035, broken=False)
        strip(f, spot)
        s.L.set(J, off=s.off); s.rv.set(np.array([s.off[0], s.off[1], s.off[2] + S.GZ - O2.LIFT]), 0.0); stuck(s); s.sun = E.sun_sky(292.0, 17.0, 4.4, 1.0); d.set_dirt(dirt); s.t1 = t1; st = s.stone; bpy.context.view_layer.update(); s.inv = st.matrix_world.inverted()

    def top(s, x, y):
        """height of the ground or of the stone on it"""
        z = float(s.f.z(np.array([x]), np.array([y]))[0]); a, b = s.inv @ Vector((x, y, 1.0)), s.inv.to_3x3() @ Vector((0, 0, -1)); h = s.stone.ray_cast(a, b)
        return max(z, (s.stone.matrix_world @ h[1]).z) if h[0] else z


# ------------------------------------------------------------------------------------------------ the dart in the air
def hump(c): return 0.150 - 0.065 * min(max(c, 0.0), 1.0)              # half length of a wave (part of the rope) when it is at c


def jerk(a):
    """the little jerk when a wave arrives: back at once, slowly forward again, a bit too far"""
    return 0.0 if a < 0 or a > 1.3 else math.sin(min(a / 0.13, 1) * math.pi / 2) * math.exp(-3.4 * max(a - 0.13, 0)) * math.cos(5.2 * max(a - 0.13, 0))


class Air2:
    def __init__(s, pl):
        s.pl, s.way = pl, pl.way; T3 = s.way.fl[3].T; s.T1 = T3 - 0.004
        s.one = A.path([(-0.1, 0.030), (0.0, 0.040), (1.5, 0.125), (3.1, 0.215)]); s.two = A.path([(2.9, 0.395), (3.0, 0.40), (5.0, 0.490), (7.1, 0.640)])
        s.three = A.path([(6.9, 0.535), (7.0, 0.540), (8.95, 0.598), (9.25, 0.606), (10.55, 0.677), (10.85, 0.686), (12.05, 0.757), (12.35, 0.766), (13.5, 0.830), (14.9, 0.905), (15.75, s.T1), (16.1, s.T1 + 1e-4)])
        lo = 0.0; f = pl.f; deep = lambda t: (lambda n: float(f.z(n[0] / 1000, n[1] / 1000)) * 1000 - n[2])((T(pl.off) @ s.way.fl[3].at(t)[0] @ [0, 0, 0, 1])[:3]); a, b = 0.9, s.T1      # it stops as deep in the soil as ea5b_flip begins (Tip.sink)
        for _ in range(40): m = (a + b) / 2; a, b = (m, b) if deep(m) < DEEP else (a, m)
        s.stop, s.t0 = b, float(s.three(BRAKE)[0]); s.v0 = (float(s.three(BRAKE)[0]) - float(s.three(BRAKE - 0.01)[0])) / 0.01
    def tm(s, q):
        if q > BRAKE: D_ = s.stop - s.t0; return s.t0 + D_ * (1 - math.exp(-s.v0 * (q - BRAKE) / D_))
        return float((s.one if q < CUT1 - 1e-6 else s.two if q < CUT2 - 1e-6 else s.three)(q)[0])
    def scale(s, q): return 1.0 if q < CUT2 - 1e-6 else 1.0 + 0.7 * (1 - A.soft((q - 12.6) / 2.6))      # the dart in the wide picture is drawn larger while it is far from the camera, and true when it lands
    def raw(s, q): return s.way.fl[3].at(s.tm(q))
    def X(s, q):
        Y = T(s.pl.off) @ s.raw(q)[0]
        if q < CUT1 - 1e-6: Y = Y @ T((0, 0, -4)) @ Rot((1, 0, 0), 24 * math.sin(2.1 * q + 0.3)) @ T((0, 0, 4))
        if q >= CUT2 - 1e-6:
            k = sum(jerk(q - h) for h in HIT); f = s.way.fl[3]; W = f.W[min(int(s.tm(q) / f.T * (len(f.W) - 1)), len(f.W) - 1)]; W = W / np.linalg.norm(W); c = (Y @ [80, 0, 0, 1])[:3]
            Y = T(-np.array([W[0], 0, W[1]]) * 170.0 * k) @ T(c) @ Rot((0, 1, 0), 13.0 * k) @ T(-c) @ Y @ T((80, 0, 0)) @ np.diag([s.scale(q)] * 3 + [1.0]) @ T((-80, 0, 0))
        return Y
    def cg(s, q): return (s.X(q) @ [80, 0, 0, 1])[:3]
    def eye(s, q):
        X = s.X(q); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = X[:3, 1], X[:3, 2], X[:3, 0]; M[:3, 3] = (X @ [-1.5, 0, -2.4, 1])[:3]; return mm(M)
    def line(s, q):
        """the rope's points (mm). From the side: with the three waves"""
        r = s.raw(q)[1].copy(); X = s.X(q); v = np.linspace(0, 1, len(r) - 33) ** 0.8; r[:33, 0] -= S.NEAR; r[33:, 0] -= S.NEAR * (1 - v); r = r + s.pl.off      # the line of the mission data counts from another place than the flight: back to the rail
        tie = (X @ [173.0, 3.6, -1.1, 1])[:3]; a = r[33:]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; u = np.linspace(0, 1, 420); p = np.stack([np.interp(u * L[-1], L, a[:, c]) for c in range(3)], 1); p += (u ** 3)[:, None] * (tie - p[-1])
        if q >= CUT2 - 1e-6:                                            # from the side: a plain bow (the line follows the way of the dart), it gets straighter while it is pulled
            low = lambda v: (np.c_[v / 1000, np.ones(len(v))] @ s.pl.low.T)[:, :3] * 1000; r[:33] = low(r[:33]); p[:1] = low(p[:1])      # from the mouth of the launcher, which sits deep
            tight = min(1.0, sum(A.up(q, z, h) * (1 - A.up(q, h + 0.15, h + 1.0)) for z, h in zip(SENT, HIT))); u = u[:, None]; e = tie - p[0]; n = np.linalg.norm(e); e = e / n; up = np.array([0, 0, 1.0]) - e * e[2]; up /= np.linalg.norm(up); side = np.cross(e, up); p = p[0] + u * (tie - p[0]) + up * 4 * u * (1 - u) * n * 0.085 * (1 - 0.65 * tight) + side * np.sin(math.pi * 3 * u + 0.7 * q) * u * (1 - u) * 60; u = u[:, 0]; edge = np.minimum(np.minimum(u / 0.05, (1 - u) / 0.05), 1.0)
            for _, c in s.waves(q):                                     # one round hump that travels; near the rover, where we look along the rope, it is longer
                w = hump(c); k = A.soft((c + 0.06) / 0.34) * np.array([A.soft(v) for v in np.minimum(u / 0.10, (1 - u) / 0.12)]); see = p - SIDE(q)[:3] * 1000; out = np.cross(see, np.gradient(p, axis=0)); out /= np.linalg.norm(out, axis=1)[:, None]; out = out * np.sign(out[:, 2:]) + up * 1.2; out /= np.linalg.norm(out, axis=1)[:, None]; p = p + (np.exp(-((u - c) / w) ** 2) * k * (400 - 150 * c))[:, None] * out      # at right angles to the rope, as the camera sees it
        return r[:33], p
    def waves(s, q): return [(j, -0.12 + 1.16 * (q - z) / (h - z)) for j, (z, h) in enumerate(zip(SENT, HIT)) if 0 <= q - z <= (h - z) * 1.12]


def ring(pl, n, r=0.15, k=36):
    """a flat ring where it comes down after n pulls, just above the ground or on the stone"""
    c = (pl.way.cg(n, 9) + pl.off) / 1000; z = float(np.mean([pl.top(c[0] + 0.05 * math.cos(a), c[1] + 0.05 * math.sin(a)) for a in range(6)])) + 0.006; return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for a in np.arange(k) / k * 2 * math.pi]


SIDE = A.path([(7.0, 0.42, -2.20, 1.05, -1.42, 0.10, 0.42, 19.0), (12.0, 0.40, -2.00, 0.92, -1.24, 0.08, 0.36, 19.3), (13.2, 0.40, -1.75, 0.78, -0.98, 0.06, 0.30, 20.5), (15.6, 0.48, -0.98, 0.42, -0.02, 0.05, 0.10, 27.0), (16.0, 0.48, -0.97, 0.415, -0.01, 0.05, 0.10, 27.0)])
SKIN = ("frame", "tail_plate", "cover_top", "hatch", "cover_belly", "nose", "cap_L", "cap_R", "leg_carrier", "deck", "deck2")


def beside(air):
    """the camera of the first three seconds: beside the dart, a little behind it. at(second) -> 4x4, lens, distance"""
    w = A.path([(-0.1, -133, 13, 0.37, 28, 3), (0.0, -132, 13, 0.37, 28, 3), (1.3, -108, 17, 0.275, 31, 2), (3.0, -84, 14, 0.275, 31, -1), (3.1, -83, 14, 0.275, 31, -1)])
    def at(q): a, e, d, lens, roll = w(q); a, e = math.radians(a), math.radians(e); c = air.cg(q) / 1000; return FF.look(c + d * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]), c + np.array([-0.012, 0, -0.010]), roll), float(lens), d
    return at


BRAKE, DEEP = 370 / 24, 36.0                                       # from this second on the soil stops it; mm that its nose is in at last
HITS = 15.42                                                       # second of the shot at which its nose meets the slope


def burst(pl):
    """a thump where it goes into the soil: 26 dry clods and many crumbs, a low thrown-up edge round the nose; lying still before the shot ends, none in the direction of the stone. Drawn, only the fall follows gravity. The dust: haze() in over_pulse.py"""
    n = G.N("dry_clod"); p = n.mm(); k = n.noise(p, 0.6, 4.0, 0.6); dry = n.finish(n.bsdf(base=n.mix(n.remap(k, 0.3, 0.7, 0, 1), G.srgb("#9a724c"), G.srgb("#c39c70")), rough=0.95, spec=0.15, normal=n.bump(k, 0.001, 0.8)))
    soil, B, e = E.soil_mat, [], np.array([-0.066, -0.004]); E.soil_mat = lambda *a, **k: dry; o = pl.stone; lo_ = np.array([o.location.x - o.dimensions.x / 2, o.location.y - o.dimensions.y / 2]) - 0.05; hi_ = np.array([o.location.x + o.dimensions.x / 2 + 1.0, o.location.y + o.dimensions.y / 2]) + 0.05
    try:
        for k, (n, up, lo, hi, y) in enumerate(((26, (1.00, 1.75), 0.0065, 0.0145, 0.036), (600, (0.75, 1.85), 0.0010, 0.0038, 0.034))):
            q = np.random.default_rng(60 + k); b = O2.Falling(pl.d, pl.f, [tuple(e)], (HITS, (HITS + 0.07) / 0.93), seed=70 + k, ride=0, jump=n, up=up); J = []
            for _, _, z, t in b.J:
                while True:
                    w = q.uniform(0, 6.283); c = e + y * np.array([math.cos(w), math.sin(w)]); h = q.uniform(0.20, 0.90); v = np.array([h * math.cos(w), h * math.sin(w), q.uniform(*up)]); way = c + v[:2] * np.linspace(0, 0.50, 26)[:, None]
                    if not ((way > lo_) & (way < hi_)).all(1).any(): break
                J.append((np.r_[c, float(pl.f.z(*c)) + 0.004], v, z, t))
            b.J = J; b.size = lo + (hi - lo) * q.random(n) ** 1.7; B.append(b)
        q = np.random.default_rng(66); m = 150; w = q.uniform(0, 6.283, m); r = 0.030 + 0.022 * q.random(m); x, y = e[0] + 0.002 + r * np.cos(w), e[1] + r * np.sin(w); top = pl.f.z(x, y) + 0.007 * np.exp(-((r - 0.038) / 0.009) ** 2); size = 0.0025 + 0.0065 * q.random(m) ** 2; src = []
        for i in range(6): v, g = E.ico(3, 480 + i, 0.24, 0.72); src.append(D.obj("k", D.mesh("k", v, g, dry if i % 2 else soil("crumb6", True), smooth=0), "ENV")); src[-1].data.shade_smooth()
        edge = E.scatter("edge", src, np.c_[x, y, top], q.uniform(0, 6.283, (m, 3)), np.zeros(m), q.integers(0, 6, m), "LINE")
    finally: E.soil_mat = soil
    def set_(s):
        for b in B: b.set(s)
        u = A.brake((s - HITS) / 0.14) if s > HITS else 0.0; edge.data.vertices.foreach_set("co", np.c_[x, y, top - 0.014 * (1 - u)].astype(np.float32).ravel()); edge.data.attributes["scl"].data.foreach_set("value", (size * min(1.0, 3 * u)).astype(np.float32)); edge.data.update()
    return set_


@shot("ea4b_flight", ev=0.6, noise=0.04, spp=8)
def ea4b_flight(o):
    pl = Field2(); d, L, m = pl.d, pl.L, pl.m; air = Air2(pl); way = beside(air); cam = E.camera((0, -1, 0), (0, 0, 0), 30, 9.0); cam.data.clip_start = 0.002; line = O2.Line2(cam, 2.0); sep = m.ev["sep"]; cyc = bpy.context.scene.cycles; spp = cyc.samples; cyc.transparent_max_bounces = 24
    pts = json.load(open(MAP))["points"] if os.path.exists(MAP) and "nomap" not in o else []; rings = [ring(pl, n) for n in range(4)]; clods = burst(pl)
    # the skin that turns to glass for a moment, and the small sensor that glows
    smoke, soft = ((0.90, 0.925, 0.95), (0.14, 0.17, 0.22)), ((1.0, 0.86, 0.72), (0.90, 0.32, 0.07), 0.07, (1.0, 0.16, 0.012)); C, front, swap = {}, [], []
    for k in SKIN:
        b = d.O[k]; q = b.data.materials[0]
        if q.name not in C: C[q.name], v = F.glassy(q, d.root, *(dict(petg=((0.95, 0.97, 0.98), (0.35, 0.42, 0.50)), tpu_soft=soft).get(q.name, smoke))); front.append(v)
        swap.append((b, q, C[q.name]))
    sens = d.O["bno085"]; me = bpy.data.materials.new("sensor_glow"); me.use_nodes = True; sh = me.node_tree.nodes["Principled BSDF"]; sh.inputs["Base Color"].default_value = (0.01, 0.05, 0.04, 1); sh.inputs["Emission Color"].default_value = (0.10, 1.0, 0.62, 1); old = list(sens.data.materials); mid = np.mean([(sens.matrix_local @ Vector(q))[:] for q in sens.bound_box], 0) * 1000
    ways = [[(pl.way.cg(n, t) + pl.off) / 1000 for t in np.linspace(0, pl.way.fl[n].T, 97)] for n in range(4)]
    def fr(i):
        s = i / FPS; a, b = s < CUT1 - 1e-6, CUT1 - 1e-6 <= s < CUT2 - 1e-6; lo, hi = (0, CUT1 - 1e-4) if a else (CUT1, CUT2 - 1e-4) if b else (CUT2, END); hold = lambda q: min(max(q, lo), hi); d.pose(); FF.key(d.root, i, lambda q: mm(air.X(hold(q))), s, 0.5 if a else 0.3); d.root.scale = (air.scale(s),) * 3; clods(s); J = m.joints(sep + air.tm(s)); J.pop("rover"); L.set(J, off=pl.off); cyc.samples = max(4, round(spp * 0.6)) if b else spp
        g = A.up(s, 0.75, 1.35) * (1 - A.up(s, 2.55, 2.95)) if a else 0.0
        for o_, q0, q1 in swap: o_.data.materials[0] = q1 if g > 0.001 else q0
        for v in front: v.default_value = -0.012 + 0.205 * g
        for j in range(len(old)): sens.data.materials[j] = me if g > 0.001 else old[j]
        sh.inputs["Emission Strength"].default_value = 2.6 * g
        if a: FF.key(cam, i, lambda q: way(hold(q))[0], s); M, cam.data.lens, k = way(s); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = k; cam.data.dof.aperture_fstop = 9.0
        elif b: FF.key(cam, i, lambda q: air.eye(hold(q)), s, 0.18); M = air.eye(s); cam.data.lens = FF.NOSELENS; cam.data.dof.use_dof = False
        else: at = lambda q: FF.look(SIDE(q)[:3], SIDE(q)[3:6]); FF.key(cam, i, lambda q: at(hold(q)), s, 0.3); M = at(s); cam.data.lens = float(SIDE(s)[6]); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 22.0; cam.data.dof.focus_distance = float(np.linalg.norm(SIDE(s)[:3] - air.cg(s) / 1000))
        q, p = air.line(s); line.px = 2.0 if s < CUT2 else 3.0; line.set(F.clean_rope(np.vstack([q, p])), p[0], cam=np.array(M.translation))
    def marks(i):
        s = i / FPS; R = {}
        if s < CUT1 - 1e-6: c = air.X(s) @ [*mid, 1]; c = Vector(c[:3] / 1000); return {"S": tuple(c), "U": tuple(c + Vector((0, 0, 0.066)))}
        if s < CUT2 - 1e-6:
            E_ = np.array(air.eye(s).inverted()); R = {str(k): p["p"] for k, p in enumerate(pts) if p["s"] <= s and (E_ @ [*p["p"], 1])[2] < -0.03}; R.update({"R0_%d" % k: p for k, p in enumerate(rings[0])}); return R
        for n in range(4): R.update({"R%d_%d" % (n, k): p for k, p in enumerate(rings[n])}); R.update({"W%d_%d" % (n, k): tuple(p) for k, p in enumerate(ways[n])})
        X = air.X(s); R.update({"D%d_%d" % (j, k): tuple((X @ [x, 30 * math.cos(q), -6 + 29 * math.sin(q), 1])[:3] / 1000) for j, x in enumerate((-6, 20, 178)) for k, q in enumerate(np.arange(10) / 10 * 2 * math.pi)}); p = air.line(s)[1] / 1000
        for j, c in air.waves(s):
            for k, u in enumerate(np.linspace(c - 1.7 * hump(c), c + 1.7 * hump(c), 41)):
                if 0 <= u <= 1: R["H%d_%d" % (j, k)] = tuple(p[int(round(u * (len(p) - 1)))])
        return R
    fr.marks = marks; fr.air = air; fr.pl = pl; return fr


def find_points():
    """as film_flight.find_points, for the new way and the second part of ea4b"""
    import gs_render as Rr, toon as K
    Rr.clean(); K._m.clear(); Rr.setup(640, 360, 4, threads=4); fr = ea4b_flight(dict(nomap=1)); air, pl = fr.air, fr.pl; r = np.random.default_rng(4); C, kind = [], []
    for ob in list(bpy.data.objects):
        name = ob.name; row = next((q for q in (("stones", 0.5, 0.0060), ("clods_a", 0.5, 0.0090), ("clods", 0.5, 0.0090), ("grass_thick", 0.05, 0.0), ("grass_mid", 0.036, 1.1), ("grass_near", 0.036, 1.0)) if name.startswith(q[0])), None)
        if name.startswith("stone_"): C.append(np.array([list(ob.location + Vector((0, 0, ob.scale[2] * 0.55)))])); kind.append("Stone"); continue
        if row is None or ob.type != "MESH" or "scl" not in ob.data.attributes: continue
        _, up, least = row; n = len(ob.data.vertices); v = np.empty(3 * n, np.float32); ob.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float) + np.array(ob.location); z = np.empty(n, np.float32); ob.data.attributes["scl"].data.foreach_get("value", z); g = name.startswith("grass"); ok = z > least; v[:, 2] += z * up; C.append(v[ok]); kind += [("Tuft" if "thick" in name else "tuft") if g else "stone"] * int(ok.sum())
    C = np.vstack(C); kind = np.array(kind); got = []; fr(int(CUT1 * FPS)); pl.d.root.animation_data_clear(); pl.d.root.location = (0, 0, 50); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); f0 = FF.NOSELENS / 36
    def flat(P, s): M = np.array(air.eye(s).inverted()); q = P @ M[:3, :3].T + M[:3, 3]; z = -q[:, 2]; zz = np.maximum(z, 1e-6); return 0.5 + f0 * q[:, 0] / zz, 0.5 - f0 * q[:, 1] / zz * 16 / 9, z
    for i in range(int(round((CUT1 + 0.45) * FPS)), int(round((CUT2 - 0.3) * FPS)) + 1):
        s = i / FPS; x, y, z = flat(C, s); now = [flat(np.array([g["p"]]), s) for g in got]; now = [(float(a[0]), float(b[0])) for a, b, c in now if c > 0]; ok = np.flatnonzero((z > 0.12) & (z < 4.0) & (x > 0.05) & (x < 0.68) & (y > 0.06) & (y < 0.94) & (np.hypot(C[:, 0] - pl.spot[0], C[:, 1]) > 0.24)); rank = np.array([dict(Stone=3.0, Tuft=0.9, stone=1.0, tuft=0.3)[q] for q in kind[ok]]) + r.random(len(ok)) * 1.3; new = 0; want = 3 if s < 4.2 else 1; eye = air.eye(s).translation
        for k in ok[np.argsort(-rank)][:2500]:
            if new >= want: break
            if any(math.hypot(x[k] - a, (y[k] - b) * 9 / 16) < 0.045 for a, b in now): continue
            p = Vector(C[k]); v = p - eye; hit = sc.ray_cast(dg, eye, v.normalized(), distance=v.length + 0.004)
            if hit[0] and (hit[1] - eye).length < v.length - (0.045 if "uft" in kind[k] else 0.018): continue
            new += 1; got.append(dict(p=[round(float(a), 4) for a in C[k]], s=round(s + float(r.uniform(-0.02, 0.02)), 3), kind=str(kind[k]).lower(), **{"from": [round(float(v_[0]), 3) for v_ in flat(C[k:k + 1], s + 0.14)[:2]]})); now.append((x[k], y[k]))
    R4 = lambda p: [round(float(a), 4) for a in p]; at = [[round(i / FPS, 3)] + R4(air.cg(i / FPS) / 1000) for i in range(int(CUT1 * FPS), int(CUT2 * FPS))]; way = [R4((pl.way.cg(3, t) + pl.off) / 1000) for t in np.linspace(0, air.tm(CUT2 - 0.01), 60)]
    json.dump(dict(what="ea4b_flight: things in the drawn field that the nose camera can see (metres), s = second of the shot at which the point appears; way: the calculated way of the dart; spot: where it would come down without the pulls (the stone); land: where it comes down with them", rover=R4((pl.x0 - 0.45, pl.py)), spot=R4(pl.spot), land=R4((pl.way.cg(3, 9) + pl.off) / 1000), way=way, at=at, T=[round(f.T, 4) for f in pl.way.fl], when=WHEN, clock=[round(air.tm(i / FPS), 4) for i in range(int(END * FPS))], points=got), open(MAP, "w")); print(MAP, len(got), "points", sum(g["kind"] == "stone" for g in got), "stones and clods")


# ------------------------------------------------------------------------------------------------ ea5b
FALL, THUD1, PUSH, OVER, THUD2, FOLD, REST = 0.50, 1.25, 3.00, 4.72, 5.20, 5.42, 6.25      # seconds: it tips over / lies on its back / the leg starts to push / past the balance / on its belly / the leg folds / it is at rest
ROPE5 = os.path.join(HERE, "flip_rope.npz")
LEGMAX = 112.0                                                     # degrees: so far the leg opens here (it can go to 178)


class Tip:
    """From nose down in the soil over its nose onto its back, and with the leg over its nose again onto its belly. All in one plane, seen from the side.
    al = angle of the axis from the nose to the tail: 117 as at the end of ea4b, 90 upright, 0 on its back with the tail to the right, 180 on its belly with the tail to the left.
    Geometry, not a calculated landing: the outlines of body and leg are those of the printed parts, the body stands on its nose and on the foot of the leg, so the angle of the leg gives the angle of the body.
    Past 96 degrees the middle of the weight is over the nose: then it falls by itself."""
    def __init__(s, g0=0.0):
        from scipy.spatial import ConvexHull
        base = os.path.join(D.REPO, "kedge", "out37"); P = {p["name"]: p for p in json.load(open(os.path.join(base, "parts.json")))["parts"]}; B = []
        for n, p in P.items():
            if (p["group"] == "electronics" and n != "camera") or n in ("leg_shaft", "leg_carrier", "tow_line") or "coupler" in n: continue
            v = np.load(os.path.join(base, n + ".npz"))["v"].astype(float)
            if n == "righting_leg": L = v[:, [0, 2]]; s.piv = np.array(p["pos"], float)[[0, 2]]; continue
            B.append((v + (np.array(p["pos"]) if n.startswith("drill_leg") and not p.get("parent") else np.array(P[p["parent"]]["pos"]) if p.get("parent") else 0))[:, [0, 2]])
        B = np.vstack(B); s.B, s.L, s.g0 = B[ConvexHull(B).vertices], L[ConvexHull(L).vertices], g0
        s.open = A.path([(PUSH, 0), (3.40, 13), (3.95, 50), (4.35, 84), (4.60, 103), (OVER, 109), (4.86, LEGMAX), (FOLD, LEGMAX), (5.85, 52), (6.12, 8), (REST, 0)])
        s.t = np.arange(-0.05, 8.1, 1 / 480); s.al = np.array([s._al(q) for q in s.t]); s.th = np.array([s.leg(q) for q in s.t]); x = 0.0; s.R = []; last = None
        for q, al in zip(s.t, s.al):                                    # it rolls over the point it stands on, without slipping
            w = s.world(s.B, al); k = int(w[:, 1].argmin()); x = x if last is None else x + last[0][k, 0] - w[k, 0]; last = (w,); s.R.append((x, g0 - s.sink(q, al) - w[k, 1]))
        s.R = np.array(s.R)
    def leg(s, q): return 0.0 if q < PUSH else float(s.open(q)[0])
    def blade(s, th): a = math.radians(th); c, d = math.cos(a), math.sin(a); return s.piv + np.c_[s.L[:, 0] * c - s.L[:, 1] * d, s.L[:, 0] * d + s.L[:, 1] * c]
    @staticmethod
    def world(p, al): a = math.radians(al); c, d = math.cos(a), math.sin(a); return np.c_[p[:, 0] * c + p[:, 1] * d, p[:, 0] * d - p[:, 1] * c]
    def stand(s, th):
        """the body's angle when it stands on its nose and on the foot of the leg"""
        L = s.blade(th); lo, hi = -3.0, th + 4.0
        for _ in range(40):
            m = (lo + hi) / 2
            if s.world(L, m)[:, 1].min() < s.world(s.B, m)[:, 1].min(): lo = m
            else: hi = m
        return (lo + hi) / 2
    def _al(s, q):
        if q < FALL: return 117.0 - 24.0 * A.up(q, 0.0, 0.42) + 3.5 * math.exp(-5 * max(q, 0)) * math.sin(30 * max(q, 0))
        if q < THUD1: u = (q - FALL) / (THUD1 - FALL); return 93.0 * (1 - u ** 2.6) + 4 * 1.0 * u * (1 - u) * -2.0
        if q < PUSH: a = q - THUD1; return 6.0 * math.sin(math.pi * a / 0.20) if a < 0.20 else 1.6 * math.sin(math.pi * (a - 0.20) / 0.11) if a < 0.31 else 0.0
        if q < OVER: return max(s.stand(s.leg(q)), 0.0)
        a0 = s.stand(s.leg(OVER)); v = (a0 - s.stand(s.leg(OVER - 0.02))) / 0.02; T_ = THUD2 - OVER
        if q < THUD2: u = (q - OVER) / T_; return a0 + v * T_ * u + (180 - a0 - v * T_) * u ** 2.8
        a = q - THUD2; return 180.0 - (4.5 * math.sin(math.pi * a / 0.17) if a < 0.17 else 1.2 * math.sin(math.pi * (a - 0.17) / 0.10) if a < 0.27 else 0.0)
    def sink(s, q, al):
        """mm that it stands in the soil: deep with its nose at first, then only pressed in a little; more while the leg pushes"""
        return 3.0 + 33.0 * float(np.interp(al, (40, 92), (0, 1))) if q < THUD1 else 3.0 + 1.6 * A.up(q, PUSH, 3.5) * (1 - A.up(q, 5.0, THUD2))
    def X(s, q):
        al, x, z = (float(np.interp(q, s.t, v)) for v in (s.al, s.R[:, 0], s.R[:, 1])); a = math.radians(al); c, d = math.cos(a), math.sin(a); return np.array([[c, 0, d, x], [0, -1, 0, 0], [d, 0, -c, z], [0, 0, 0, 1.0]])
    def foot(s, q): w = s.world(s.blade(s.leg(q)), float(np.interp(q, s.t, s.al))); k = int(w[:, 1].argmin()); return w[k] + [np.interp(q, s.t, s.R[:, 0]), np.interp(q, s.t, s.R[:, 1])]


def loose(tip, f, n=150, dt=1 / 960):
    """the rope behind it, worked out as a chain (mm): tight and up to the left at first, then it falls to the ground and lies there; it does not go through dart or ground. -> at(second)
    Worked out once and kept in flip_rope.npz, so that every computer draws the same rope:  python film_pulse.py rope   after any change of the movement"""
    if os.path.exists(ROPE5) and "rope" not in sys.argv: d = np.load(ROPE5); return _between(d["t"], d["p"].astype(float) / 20.0)
    tie = lambda q: (tip.X(q) @ [173.0, 3.6, -1.1, 1])[:3]; far = A.path([(-0.1, 0), (0.08, 0), (1.0, 1), (4.5, 1), (6.4, 2), (8.1, 2)]); b = tie(-0.04); e = np.array([-math.cos(math.radians(35)), 0.02, math.sin(math.radians(35))]); P0 = b + 640.0 * e; W = np.array([P0, [-430.0, 75.0, 4.0], [-640.0, 60.0, 4.0]])
    def end(q): u = float(far(q)[0]); return W[0] + (W[1] - W[0]) * A.soft(u) if u < 1 else W[1] + (W[2] - W[1]) * (u - 1)
    p = np.linspace(P0, b, n); L = 648.0 / (n - 1); v = np.zeros_like(p); old = p.copy(); T_, K = [], []; r = np.random.default_rng(3); wob = np.cumsum(r.normal(0, 1, (n, 3)), 0); wob = (wob - np.linspace(wob[0], wob[-1], n)) * [0.0, 1.0, 0.0]
    for j, q in enumerate(np.arange(-0.04, 8.05, dt)):
        e0, e1 = end(q), tie(q)
        g = np.array([0, 0, -9810.0]) * 0.45; side = wob * 60.0 + [0.0, 260.0 * (0.3 < q < 1.6), 0.0]; new = p + (p - old) * 0.994 + (g + side) * dt * dt; X = tip.X(q); a0, a1 = X[:3, 3], (X @ [160.0, 0, 0, 1])[:3]; ax = (a1 - a0) / 160.0; h = np.where(new[:, 2] < 60, f.z(new[:, 0] / 1000, new[:, 1] / 1000, False) * 1000 + 1.6, -1e9)
        for _ in range(26):
            new[0], new[-1] = e0, e1
            for o in (0, 1): d = new[o + 1::2] - new[o:-1:2]; l = np.linalg.norm(d, axis=1)[:, None]; c = d * (0.5 * (l - L) / np.maximum(l, 1e-6)); new[o:-1:2] += c; new[o + 1::2] -= c
            m = (new[:-2] + new[2:]) / 2; new[1:-1] += 0.015 * (m - new[1:-1])                     # it is a little stiff
            u = np.clip((new - a0) @ ax, 0, 150); w = new - a0 - u[:, None] * ax + [0.0, 12.0, 0.0]; l = np.linalg.norm(w, axis=1); k = (l < 36) & (np.arange(n) < n - 5); new[k] += (w[k] / np.maximum(l[k], 1e-6)[:, None]) * (36 - l[k])[:, None]                # out of the dart, to the side away from us
            new[:, 2] = np.maximum(new[:, 2], h)
        rub = (new[:, 2] <= h + 0.3)[:, None]; old = np.where(rub, new - (new - p) * 0.35, p); p = new
        if j % 16 == 0: T_.append(q); K.append(p.copy())
    T_, K = np.array(T_), on_top(np.array(K), n, f); K = slide(tip, T_, slide(tip, T_, K, THUD1), THUD2); np.savez_compressed(ROPE5, t=T_, p=np.round(K * 20).astype(np.int16)); return _between(T_, K)


def slide(tip, T_, K, a, n=8.5):
    """with a thud (second a) the rope lies on top of the dart: it slides down behind it evenly in n pictures, not in one. Outside that time nothing changes"""
    b = a + n / 24; p0 = _between(T_, K.copy())(a); m = len(p0); out = K.copy(); along = lambda q, x: np.clip((x - tip.X(q)[0, 3]) / tip.X(q)[0, 0], 0, 160); high = lambda q, c: tip.X(q)[2, 3] + tip.X(q)[2, 0] * c; c0 = along(a, p0[:, 0]); on = (c0 > 0) & (p0[:, 2] > 12)
    for k in np.flatnonzero((T_ > a) & (T_ < b)):
        q = T_[k]; u = (q - a) / (b - a); wy, wz = A.soft(min(1.0, 1.6 * u)), A.mix(u ** 1.4, A.soft(u), 0.5); p = K[k]; lift = np.where(on, high(q, c0) - high(a, c0), 0.0); v = np.c_[p0[:, 0] * (1 - wz) + p[:, 0] * wz, (p0[:, 1] + 9.0 * math.sin(math.pi * u) * on) * (1 - wy) + p[:, 1] * wy, (p0[:, 2] + lift) * (1 - wz) + p[:, 2] * wz]
        out[k] = v + (p[-1] - v[-1]) * (np.clip((np.arange(m) - (m - 9)) / 8.0, 0, 1) ** 2)[:, None]; out[k][:, 2] = np.where(on, out[k][:, 2], np.maximum(out[k][:, 2], p[:, 2]))
    return out


def on_top(K, n, f):
    """lays the rope on the soil as it is drawn, with all its crumbs and clods: 1.5 mm above the highest thing within its width, and softly from one lump to the next"""
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d, maximum_filter
    X, Y = np.arange(-0.68, 0.24, 0.001), np.arange(-0.07, 0.13, 0.001); H = 1000 * f.z(*np.meshgrid(X, Y, indexing="ij")); V = {}
    for q in bpy.context.evaluated_depsgraph_get().object_instances:
        o = q.object
        if o.type != "MESH" or o.name.startswith(("dart", "rope", "farfield", "grass", "hazard")) or not (q.is_instance or o.name.startswith(("ground", "stone"))): continue
        M = np.array(q.matrix_world); r = max(np.linalg.norm(M[:3, 0]), 1e-9)
        if q.is_instance and (r > 0.05 or not (X[0] - r < M[0, 3] < X[-1] + r and Y[0] - r < M[1, 3] < Y[-1] + r)): continue
        k = o.data.name
        if k not in V: v = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", v); V[k] = v.reshape(-1, 3).astype(float)
        p = V[k] @ M[:3, :3].T + M[:3, 3]; i, j = np.round((p[:, 0] - X[0]) / 0.001).astype(int), np.round((p[:, 1] - Y[0]) / 0.001).astype(int); g = (i >= 0) & (i < len(X)) & (j >= 0) & (j < len(Y)) & (p[:, 2] < 0.04); np.maximum.at(H, (i[g], j[g]), p[g, 2] * 1000)
    H = maximum_filter(H, size=(3, 5)); print("soil under the rope: from %.1f to %.1f mm" % (H.min(), H.max())); out = K.copy(); w = np.clip((np.arange(n)[::-1] - 1) / 6.0, 0, 1)
    for p in out:
        i, j = np.clip(np.round((p[:, 0] / 1000 - X[0]) / 0.001).astype(int), 0, len(X) - 1), np.clip(np.round((p[:, 1] / 1000 - Y[0]) / 0.001).astype(int), 0, len(Y) - 1); m = np.linspace(0, 1, 4, endpoint=False)
        h = np.full(n, -9.0)
        for u in m: q = p[:-1] * (1 - u) + p[1:] * u; a, b = np.clip(np.round((q[:, 0] / 1000 - X[0]) / 0.001).astype(int), 0, len(X) - 1), np.clip(np.round((q[:, 1] / 1000 - Y[0]) / 0.001).astype(int), 0, len(Y) - 1); g = H[a, b]; h[:-1] = np.maximum(h[:-1], g); h[1:] = np.maximum(h[1:], g)
        h = gaussian_filter1d(maximum_filter1d(h, 5), 1.2) + 1.5; p[:, 2] = np.where(w > 0, np.maximum(p[:, 2], h * w + p[:, 2] * (1 - w)), p[:, 2])
    return out


def _between(T_, K):
    def at(q): i = int(np.clip(np.searchsorted(T_, q) - 1, 0, len(T_) - 2)); u = min(max((q - T_[i]) / (T_[i + 1] - T_[i]), 0), 1); return K[i] * (1 - u) + K[i + 1] * u
    return at


# from the side and low: second, camera, what it looks at (m), lens
EYE5 = A.path([(0.0, 0.060, -0.70, 0.150, 0.050, 0.0, 0.086, 41), (1.3, 0.150, -0.62, 0.150, 0.062, 0.0, 0.070, 41), (3.0, 0.235, -0.53, 0.165, 0.058, 0.0, 0.066, 41), (4.8, 0.200, -0.535, 0.165, 0.020, 0.0, 0.072, 41), (6.2, 0.000, -0.53, 0.140, -0.068, 0.0, 0.036, 44), (8.0, -0.109, -0.50, 0.125, -0.105, 0.0, 0.002, 47)])


@shot("ea5b_flip", ev=0.75, noise=0.04, spp=10)
def ea5b_flip(o):
    """no quick=: blended pictures make the ground half as sharp (measured), so the blur comes from the renderer. The same dart in the same soil, nearer and from the side: it stands on its nose, tips over onto its back, lies there; the leg pushes it up and over its nose onto its belly, and folds"""
    had, field = F._meadow2, E.Field; F._meadow2 = lambda f, *a, **k: strip(f, (0.40, 0.0))
    class Soft(field):                                               # smooth soil where it moves, a small hole under its nose
        def __init__(s, *a, **k): field.__init__(s, 3, near=(0.5, 0.42), flat=[(-0.24, 0.20, -0.07, 0.07, 0.0022, 0.08)], dents=[(0.0, 0.0, 0.021, 0.022)])
    E.Field = Soft
    try: pl = FF.Place()
    finally: F._meadow2, E.Field = had, field
    d, f, m = pl.d, pl.f, pl.m; rock(f, 0.375, 0.14, 1.0, 0.030, broken=False); x = np.linspace(-0.17, 0.16, 40); g0 = float(np.mean([f.z(x[np.abs(x) > 0.03], 0 * x[np.abs(x) > 0.03] + y, False) for y in (-0.02, 0.0, 0.02)])) * 1000; tip = Tip(g0); rope = loose(tip, f)
    cam = E.camera((0.0, -0.7, 0.1), (0, 0, 0.08), 40, 11.0); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 11.0; line = O2.Line2(cam, 2.4); B = [d.root, d.g["leg"]]
    nose = float(tip.X(3.0)[0, 3]) / 1000; foot = float(tip.foot(3.6)[0]) / 1000; end = float(tip.X(7.0)[0, 3]) / 1000
    puff = [([(0.004, 0.0), (-0.012, 0.012), (0.014, -0.014)], (0.02, 0.10), 60, (0.15, 0.55)), ([(0.012, -0.012), (0.018, 0.010)], (0.55, 1.05), 50, (0.05, 0.35)), ([(nose + q, y) for q in (0.03, 0.07, 0.11, 0.15) for y in (-0.034, 0.034)], (THUD1, THUD1 + 0.03), 60, (0.25, 0.95)),
            ([(foot, -0.016), (foot, 0.016), (foot + 0.012, 0.0)], (PUSH + 0.10, 4.30), 60, (0.06, 0.34)), ([(nose, -0.018), (nose - 0.008, 0.012)], (3.3, 4.7), 45, (0.05, 0.28)), ([(end - q, y) for q in (0.02, 0.06, 0.10, 0.15) for y in (-0.034, 0.034)], (THUD2, THUD2 + 0.03), 60, (0.25, 0.95))]
    falls = [O2.Falling(d, f, a, (w[0], w[1] / 0.93), seed=120 + k, ride=0, jump=n, up=up) for k, (a, w, n, up) in enumerate(puff)]; shake = lambda q: np.array(A.quake(q, THUD1, 0.0028, 0.30)) + np.array(A.quake(q, THUD2, 0.0028, 0.30))
    def fr(i):
        s = i / FPS; edge = lambda q: min(max(q, 0.0), 8.0); F.blurred(B, i, lambda q: d.pose(leg=tip.leg(q), root=tip.X(q)), s, 0.5); [q.set(s) for q in falls]; e = EYE5(s); cam.data.lens = float(e[6]); cam.data.dof.focus_distance = float(np.hypot(e[1], e[0] - e[3]))
        FF.key(cam, i, lambda q: FF.look(EYE5(edge(q))[:3] + shake(q), EYE5(edge(q))[3:6]), s, 0.5); line.set(F.clean_rope(rope(s)), None, cam=e[:3])
    fr.tip = tip; fr.pl = pl; return fr


if __name__ == "__main__" and "map" in sys.argv: find_points()
if __name__ == "__main__" and "rope" in sys.argv:
    import gs_render as Rr, toon as K; Rr.clean(); K._m.clear(); Rr.setup(480, 270, 4, threads=4); ea5b_flip({}); print(ROPE5, os.path.getsize(ROPE5) // 1000, "kB")
