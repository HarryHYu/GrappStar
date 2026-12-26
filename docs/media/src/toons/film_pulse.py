"""Second version of the flight: ea4b_flight (16 s: it feels how it flies / its camera sees the stone / the rope pulses three times and holds it back / it lands short) and ea5b_flip (as ea5, with the stone near by).
The way is calculated: mission.Flight from the higher deck of the big rover, and three pulls of the rope, PULL newtons for LONG seconds each, towards the launcher. Every ring lies where the dart would come down
if nothing more happened. Drawn larger than true: the waves in the rope, the small jerk of the dart when a wave arrives, and the dart in the wide picture (SCALE). 0, 0 = where it comes down.
  python film_pulse.py map        looks for the points that the nose camera finds -> pulse_map.json"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import copy
import numpy as np, bpy
from mathutils import Matrix, Vector
import anim as A, shots as S, films as F, gs_mats as G, gs_env as E, gs_models as D, outside2 as O2, timeline as TL, ea_hazard as HZ, film_flight as FF, film_scan as SC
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


def rock(f, x, y, k=1.0, up=0.02, turn=0.6):
    """the big stone: rough, with broken edges, half in the soil"""
    n = G.N("rock_grey"); p = n.mm(); a = n.noise(p, 0.05, 5.0, 0.62); b = n.noise(p, 0.7, 5.0, 0.72); c = n.mix(n.remap(a, 0.35, 0.68, 0, 1), G.srgb("#5d5f61"), G.srgb("#8d8c88")); c = n.mix(n.remap(b, 0.55, 0.72, 0, 0.7), c, G.srgb("#3c3e41")); m = n.finish(n.bsdf(base=c, rough=0.88, spec=0.25, normal=n.bump(b, 0.0025, 1.0)))
    v, g = E.ico(6, 318, 0.20, 0.80, 1.0); q = np.random.default_rng(5)
    for _ in range(9): w = q.normal(size=3); w[2] = abs(w[2]) * 0.8; w /= np.linalg.norm(w); h = q.uniform(0.60, 0.80); e = np.maximum(v @ w - h, 0); v = v - 0.93 * e[:, None] * w                    # flat broken faces with edges between them
    v = v + 0.012 * np.sin(v @ q.normal(size=(3, 3)) * 17); o = D.obj("hazard_stone", D.mesh("hazard_stone", v * np.array((0.165, 0.200, 0.150)) * k, g, m, smooth=24), "ENV"); o.location = (x, y, float(f.z(x, y)) + up * k); o.rotation_euler = (0.10, -0.12, turn); return o


class Field2:
    """the field of film_flight.Place, with the big rover, the hump and the stone"""
    def __init__(s, dirt=0.0):
        FF.quick(); bigger(); s.m = m = Mission(near=S.NEAR); t1 = m.ev["anchored"]; G.rope(col=F.CORD); w, d, X, j, t = S.anchored(t1); s.w, s.d = w, d; s.way = Way(m); s.L, s.rv = F._on_rover(w, t1); J = m.joints(t1); s.rx = J.pop("rover"); s.off = np.asarray(w.p((s.rx, 0, O2.LIFT)), float)
        s.off[0] += XEND * 1000 - (s.way.cg(3, 9)[0] + s.off[0]); x0 = s.off[0] / 1000; py = (O2.MIDY - w.o[1]) / 1000; s.x0, s.py = x0, py; s.spot = spot = tuple(float(q) for q in (s.way.cg(0, 9)[:2] + s.off[:2]) / 1000)
        print("free %.3f m, with the pulls %s m; they shorten it by %.2f m; the stone at %.2f" % (s.way.fl[0].range, ["%.3f" % f.range for f in s.way.fl[1:]], s.way.fl[0].range - s.way.fl[3].range, spot[0]))
        s.f = f = E.Field(3, near=(0.62, 0.5), flat=[(-0.11, 0.09, -0.09, 0.09, 0.0022, 0.07)]); HZ.shape(f, spot); f.build(); f.crumbs(46000, R=0.70, clear=[(-0.05, 0.05, -0.04, 0.04)], track=(0.0, 0.35, 20000)); front = x0 + O2.AXLES[2] / 1000; O2.soft_ground(f, x0, py, front, x0 - 2.3, x0 + 1.2, half=0.95, step=0.007); s.stone = rock(f, spot[0] - HZ.STONE["back"], spot[1], up=0.035)
        strip(f, spot)
        s.L.set(J, off=s.off); s.rv.set(np.array([s.off[0], s.off[1], s.off[2] + S.GZ - O2.LIFT]), 0.0); s.sun = E.sun_sky(292.0, 17.0, 4.4, 1.0); d.set_dirt(dirt); s.t1 = t1; st = s.stone; bpy.context.view_layer.update(); s.inv = st.matrix_world.inverted()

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
    def tm(s, q): return float((s.one if q < CUT1 - 1e-6 else s.two if q < CUT2 - 1e-6 else s.three)(q)[0])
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


@shot("ea4b_flight", ev=0.6, noise=0.04, spp=8)
def ea4b_flight(o):
    pl = Field2(); d, L, m = pl.d, pl.L, pl.m; air = Air2(pl); way = beside(air); cam = E.camera((0, -1, 0), (0, 0, 0), 30, 9.0); cam.data.clip_start = 0.002; line = O2.Line2(cam, 2.0); sep = m.ev["sep"]; cyc = bpy.context.scene.cycles; spp = cyc.samples; cyc.transparent_max_bounces = 24
    pts = json.load(open(MAP))["points"] if os.path.exists(MAP) and "nomap" not in o else []; rings = [ring(pl, n) for n in range(4)]
    # the skin that turns to glass for a moment, and the small sensor that glows
    smoke, soft = ((0.90, 0.925, 0.95), (0.14, 0.17, 0.22)), ((1.0, 0.86, 0.72), (0.90, 0.32, 0.07), 0.07, (1.0, 0.16, 0.012)); C, front, swap = {}, [], []
    for k in SKIN:
        b = d.O[k]; q = b.data.materials[0]
        if q.name not in C: C[q.name], v = F.glassy(q, d.root, *(dict(petg=((0.95, 0.97, 0.98), (0.35, 0.42, 0.50)), tpu_soft=soft).get(q.name, smoke))); front.append(v)
        swap.append((b, q, C[q.name]))
    sens = d.O["bno085"]; me = bpy.data.materials.new("sensor_glow"); me.use_nodes = True; sh = me.node_tree.nodes["Principled BSDF"]; sh.inputs["Base Color"].default_value = (0.01, 0.05, 0.04, 1); sh.inputs["Emission Color"].default_value = (0.10, 1.0, 0.62, 1); old = list(sens.data.materials); mid = np.mean([(sens.matrix_local @ Vector(q))[:] for q in sens.bound_box], 0) * 1000
    ways = [[(pl.way.cg(n, t) + pl.off) / 1000 for t in np.linspace(0, pl.way.fl[n].T, 97)] for n in range(4)]
    def fr(i):
        s = i / FPS; a, b = s < CUT1 - 1e-6, CUT1 - 1e-6 <= s < CUT2 - 1e-6; lo, hi = (0, CUT1 - 1e-4) if a else (CUT1, CUT2 - 1e-4) if b else (CUT2, END); hold = lambda q: min(max(q, lo), hi); d.pose(); FF.key(d.root, i, lambda q: mm(air.X(hold(q))), s, 0.5 if a else 0.3); d.root.scale = (air.scale(s),) * 3; J = m.joints(sep + air.tm(s)); J.pop("rover"); L.set(J, off=pl.off); cyc.samples = max(4, round(spp * 0.6)) if b else spp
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
@shot("ea5b_flip", ev=0.9, noise=0.04, spp=10)
def ea5b_flip(o):
    """ea5 as it was, with the same stone beside the place. The camera looks back along the way it came, so the stone stands a little to the side to be seen at all"""
    had = F._meadow2; F._meadow2 = lambda f, *a, **k: strip(f, (0.40, 0.0))                     # the same place as before and after: SCAN's strip instead of the meadow
    try: fr = FF.ea5_flip(o)
    finally: F._meadow2 = had
    rock(fr.pl.f, 0.085, 0.53, 1.0, 0.0, 1.9); return fr


if __name__ == "__main__" and "map" in sys.argv: find_points()
