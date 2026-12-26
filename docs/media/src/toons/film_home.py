"""The dart comes home to the big rover (second version, way 1: the rover is really 2.4 times as big). Over the soil, up by its tail along the front of the high rover, over the roller, down the rail, click.
Copied from ea9_home (film_launch.py). New: the deck is much higher, so the dart hangs longer; and the nose of the big rover reaches a little further forward than the roller, so the hanging dart slides
up over it (the line leans a few degrees). How far it has to stand off is computed from the dart's own surface, see Clear."""
import math
import numpy as np, bpy
from anim import *
from film import shot
import films as F, shots as SH, outside2 as O2, gs_models as D, gs_mats as G, gs_env as E
from mission import Mission, T as MT, Rot
import over_home as OV
SUN = (292, 17, 4.4, 1.0)


EYE_AT = np.array([128.0, 12.0, 0.0])                               # foot of the camera post on the rover's deck, launcher's frame (mm)
class Watch:
    """the camera on the base: a webcam on a thin post at the front of the deck, under the rail (stand-in, as in our older drawing with the camera on a column)"""
    H = 226.0
    def __init__(s, parent):
        b = D.Build(); x, y, _ = EYE_AT; g, k = G.pla("grey", "#a3a7ab", 0.38), G.plain("cam_black", (0.012, 0.012, 0.014, 1), 0.42, 0.5, bev=0.0008); b.box((x - 24, y - 18, SH.GZ), (x + 14, y + 18, SH.GZ + 7), g, 1.2); b.cyl((x - 6, y, SH.GZ + 5), (x - 6, y, SH.GZ + s.H - 22), 6.5, g); b.box((x - 15, y - 9, SH.GZ + s.H - 30), (x + 3, y + 9, SH.GZ + s.H - 18), g, 1.5); b.make("base_watch_post", "BASE", parent)
        b = D.Build(); b.box((-20, -35, -20), (16, 35, 20), k, 7.0, 4); b.cyl((14, 0, 0), (19, 0, 0), 14.5, k); b.cyl((19, 0, 0), (19.6, 0, 0), 12.0, G.plain("cam_ring", (0.35, 0.36, 0.38, 1), 0.3, 0.5, metal_=0.8), r2=11.4); b.cyl((18, 0, 0), (20.0, 0, 0), 9.6, M_glass()); b.ball((17.5, 0, 0), 7.6, M_glass(), (0.55, 1, 1)); b.cyl((16, 26, 12), (16.7, 26, 12), 1.6, K.mat("led_on", "#38ff6a", vary=0, bevel=0, emit=4.0)); b.cyl((-6, 0, -26), (-6, 0, -16), 5.0, k); s.o = b.make("base_watch", "BASE", parent); s.set(0)
    def set(s, nod): s.o.matrix_basis = s.at(nod)
    def at(s, nod): return D.mat(MT(EYE_AT + [-6 + 6, 0, SH.GZ + s.H]) @ Rot((0, 1, 0), 7.0 + nod))
def M_glass(): return G.plain("cam_glass", (0.010, 0.012, 0.030, 1), 0.06, 0.8, coat=1.0, tex=0.0)


def quick(bounces=(3, 2, 2, 3, 4)):
    """less light that goes round many corners: nobody sees it in this light, half the time"""
    c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = bounces
    for m in bpy.data.materials:                                       # the soil without its very finest grain, which is smaller than a pixel here
        if m.name.startswith(("soil", "crumb")) and m.node_tree:
            for q in m.node_tree.nodes:
                if q.type == "TEX_NOISE": q.inputs["Detail"].default_value = min(q.inputs["Detail"].default_value, 2.5)
                elif q.type == "TEX_VORONOI" and q.feature == "SMOOTH_F1": q.feature = "F1"        # looks the same from here and is much quicker



# ------------------------------------------------------------------ the dart stands off the rover's nose
def nose_line():
    """side view of the front of the big rover (mm: x forward from the main shaft, z above the ground), from the outline in outside2.Rover"""
    P = np.array([(176, 92), (196, 104), (196, 118), (166, 134)], float); return O2.FRONT - O2.BIG * (O2.FRONT - P[:, 0]), O2.BIG * P[:, 1] - O2.SINK


class Clear:
    """at(t): how far (mm) the dart is moved forward at second t of the mission, so that no point of it is inside the rover. A little more than needed, and it starts and ends softly"""
    GAP, DT = 6.0, 0.05
    def __init__(s, d, m, H, pose, end, n=60000):
        pose(m.ev["approach0"]); bpy.context.view_layer.update(); inv = np.linalg.inv(np.array(d.root.matrix_world)); V = []; r = np.random.default_rng(5)
        for o in [d.root, *d.root.children_recursive]:
            if o.type != "MESH": continue
            me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); M_ = inv @ np.array(o.matrix_world); v = v.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3]; V.append(v[np.array([q.vertices for q in me.loop_triangles])])
        tri = np.concatenate(V); area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); k = r.choice(len(tri), n, p=area / area.sum()); u, v = r.random((2, n)); w = u + v > 1; u[w], v[w] = 1 - u[w], 1 - v[w]
        P = np.r_[tri[k, 0] + (tri[k, 1] - tri[k, 0]) * u[:, None] + (tri[k, 2] - tri[k, 0]) * v[:, None], tri.reshape(-1, 3)]                  # points all over the surface, in the dart root's frame (scene units)
        s.scale = 1000.0 * np.linalg.norm(np.array(d.root.matrix_world)[:3, 0]); s.P = P; s.d = d
        nx, nz = nose_line(); deck = O2.FRONT; T_ = np.arange(m.ev["approach0"], 131.5, s.DT); need = np.zeros(len(T_))
        for i, t in enumerate(T_):
            pose(t); bpy.context.view_layer.update(); M_ = np.array(d.root.matrix_world); q = (P @ M_[:3, :3].T + M_[:3, 3]) * 1000.0; x = q[:, 0] - end; z = q[:, 2]; face = np.full(len(q), -1e9); a = (z >= nz[0] - s.GAP) & (z <= nz[-1] + s.GAP); face[a] = np.interp(z[a], nz, nx); b = (z > nz[-1] + s.GAP) & (z < O2.LIFT + O2.SINK + 2); face[b] = deck
            need[i] = max(0.0, float((face + s.GAP - x).max()))
        n_ = int(0.5 / s.DT); big = np.array([need[max(i - n_, 0):i + n_ + 1].max() for i in range(len(need))]); k = np.hanning(2 * n_ + 3)[1:-1]; k /= k.sum(); s.T, s.x, s.need = T_, np.convolve(np.pad(big, n_, mode="edge"), k, "valid"), need
    def at(s, t): return float(np.interp(t, s.T, s.x, left=0.0, right=0.0))


# ------------------------------------------------------------------ ea9b
@shot("ea9b_home", spp=8, noise=0.05, ev=0.9, quick=[(104, 118, 4)])     # the dart tips over the roller
def ea9b_home(o):
    assert O2.BIG > 1.0, "the rover has to be the big one (GS_ROVER, film.py sets it)"
    m = Mission(near=SH.NEAR); e = m.ev; H = O2.Higher(m); end = m.joints(e["rover1"])["rover"]; G.rope(col=F.CORD); w, d, X, j, t0 = SH.anchored(e["release0"]); sc = lambda q: w.p(q) / 1000.0; x0, py = float(sc([end, 0, 0])[0]), float(sc([0, O2.MIDY, 0])[1])
    tm = F.tmap([(0, 111.9), (1.55, e["reel1"]), (1.60, e["approach0"]), (1.90, 118.1), (2.75, H.t1 - 0.55), (2.92, H.t1), (4.35, H.t2), (4.90, 131.1), (OV.CLICK, e["seated"]), (6.5, e["seated"] + 0.3)]); ta = lambda s: tm(min(max(s, 0.0), 6.5))
    q = np.linspace(e["reel0"], H.t1, 500); root = np.array([sc(H.dart(t)[:3, 3])[:2] for t in q]); tail = np.array([sc((H.dart(t) @ [160.0, 0, 0, 1])[:3])[:2] for t in q]); xl = float(np.interp(H.lift0, q, tail[:, 0])); xe = float(root[-1, 0]); fx = np.minimum.accumulate([float(np.interp(t, q, np.minimum(np.where(q < H.lift0, tail[:, 0], 9.0), root[:, 0]))) for t in q]); front = lambda t: float(np.interp(t, q, fx))
    way = np.vstack([[[root[0, 0] + 0.05, root[0, 1]]], root, [[root[-1, 0] - 0.2, root[-1, 1]]]]); en = SH.entry(d, X, j["dart_pod_L"]); hp = 0.0095; heaps_ = [(q_[0] - 0.002, q_[1], 0.024, hp) for q_ in en] + [(q_[0] + 0.014, q_[1] + k * 0.010, 0.017, hp * 0.7) for q_, k in zip(en, (1, -1))] + list(O2.NOSE)
    f = O2.Way(3, near=(0.5, 0.42), heaps=heaps_, flat=[(-0.085, 0.045, -0.013, 0.013, -0.0012, 0.03), (-0.092, -0.06, -0.02, 0.02, -0.002, 0.02)], way=way, high=0.0074); f.build(); f.crumbs(46000, R=0.62, clear=[(-0.075, 0.07, -0.016, 0.016)], track=(0.0, 0.35, 20000)); O2.nose_clods(f); O2.soft_ground(f, x0, py, x0 + 0.07, x0 - 1.55, -0.33, half=0.80, step=0.004, clods=17000, tuck=True); F._meadow2(f, 0.36, 1.6, track=(py, 0.60)); far = bpy.data.objects["farfield"].data
    for k in range(len(far.vertices) // 3): far.vertices[k].co.z = -0.08
    quick(); E.sun_sky(*SUN); R_ = float(d.P["R_OUT"]) / 1000.0; wide = lambda x: np.where(np.asarray(x) > xl, 0.0168, 0.0060 + 0.0060 * np.clip((np.asarray(x) - xe) / (xl - xe), 0, 1)); tr = O2.Trail(f, wide, 0.0002, R_, float(tail[0, 0]) + 0.05, holes=[tuple(q_) for q_ in en])
    L, rv = F._on_rover(w, e["release0"]); Watch(L.root); rv.set(np.array([end, 0, SH.GZ]) - w.o, 420.0); d.set_dirt(0.14, 0.0, {k: 0.75 for k in ("drill_leg_L_auger", "drill_leg_R_auger")}); A = [d.root] + [d.g[k] for k in ("podL", "podR", "augL", "augR")]
    def pose(t, dx=0.0): J = m.joints(t); X_ = w.M(H.dart(t)); X_[0, 3] += dx; d.pose(leg=J["dart_leg"], podL=J["dart_pod_L"], podR=J["dart_pod_R"], augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=X_)
    cl = Clear(d, m, H, pose, float(w.p([end, 0, 0])[0]))
    print("stand off (mm): %.0f at most" % cl.x.max(), flush=True)
    def dart(s): t = ta(s); pose(t, cl.at(t))
    def base(s): J = H.joints(ta(s)); x = J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT)))
    def line(t):
        """the line, always straight and tight from the roller to the dart's tail"""
        r = H.rope(t).copy(); dx = cl.at(t)
        if dx > 0 and t < H.t2:
            b = (H.dart(t) @ H.END)[:3] + [dx, 0, 0]; u = np.linspace(0, 1, len(r) - 33)[:, None]; r[33:] = r[33] * (1 - u) + b * u
        elif dx > 0: k = np.linspace(0, 1, len(r) - 33) ** 4; r[33:, 0] += dx * k
        return w.p(r)
    c = lambda x, y, z: (x0 + x, py + y, z); mid = lambda t: sc((H.dart(ta(t)) @ [80, 0, 0, 1])[:3]) + np.array([cl.at(ta(t)) / 1000, 0, 0])
    cam = Cam([(t, c(*p), c(*g), lens, 11.0, tuple(mid(t))) for t, p, g, lens in OV.CAM], shake=lambda t: quake(t, OV.CLICK, 0.003, 0.25)); rp = O2.Line2(cam.c, 2.5, 0.8)
    def fr(i): s = i / FPS; t = ta(s); cam.set(s); F.blurred(A, i, dart, s); F.blurred(list(L.O.values()), i, base, s); p = line(t); rp.set(F.clean_rope(p), p[33]); tr.set(front(t), 1.0)
    fr.marks = lambda i: dict(dart=tuple(mid(i / FPS))); return fr
