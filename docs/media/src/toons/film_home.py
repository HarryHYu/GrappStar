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


# ------------------------------------------------------------------ the rope lifts the dart over the roller
class Tip:
    """From the moment the dart hangs from the roller: it rests its side on the rail's end, and turning goes together with sliding. It droops at least about atan(HEIGHT / depth), depth = how far
    the rope has pulled its tail in past the place where it rests; so it lies flat only when the tail is nearly home. Early on the mission data turns it (it droops more than that anyway).
    Timing and depth are the data's; settle() lets it down until it touches"""
    HEIGHT, END = 26.0, np.array([163.5, 1.5, -3.0, 1.0])                        # room for the tail above the rail (mm); where the line ends in the dart's frame
    LEVEL = (185.0, 250.0)                                                        # tail depth (mm) over which it lays itself into the rail
    T = D_ = None

    def __init__(s, m, H):
        s.H, s.t0, s.t9 = H, H.t2, m.ev["seated"]
        X = H.dart(s.t9); s.pitch = math.atan2(-X[2, 0], -X[0, 0])
        rows = [s.read(t)[1:3] for t in np.arange(s.t0, s.t9, 0.02) if -2.0 < s.read(t)[0] < -0.09]          # where the data rotates it, its side touches the roller: n . C - rho = n . P
        A = np.array([[n[0], n[1], -1.0] for n, P in rows]); b = np.array([n @ P for n, P in rows]); x = np.linalg.lstsq(A, b, rcond=None)[0]; s.C, s.rho = x[:2], -float(x[2])
        print("roller fitted: centre %.1f %.1f, axis stands %.1f off it, misfit %.2f mm at most" % (*s.C, s.rho, np.abs(A @ x - b).max()), flush=True)
        s.most = -s.read(s.t0)[0]; s.deep = next(s.depth(t) for t in np.arange(s.t0, s.t9, 0.02) if s.read(t)[0] > -0.009)          # tail depth at which the data has it level: its weight is behind the roller

    def read(s, t):
        """angle of the dart to the rail (nose up = plus), the upward normal of its axis and a point of the axis, side view"""
        X = s.H.dart(t); a = math.atan2(-X[2, 0], -X[0, 0]); return (a - s.pitch + math.pi) % (2 * math.pi) - math.pi, np.array([-math.sin(a), math.cos(a)]), X[[0, 2], 3].copy()

    def depth(s, t):
        """how far behind the place where it rests on the roller the line's end is, along the dart (mm)"""
        X = s.H.dart(t); d = -X[[0, 2], 0] / np.linalg.norm(X[[0, 2], 0]); return float((s.C - (X @ s.END)[[0, 2]]) @ d)

    def settle(s, d, pose, ride, step=0.25):
        """how far (mm) to let it down at each moment so that it really touches: measured between the surfaces of the dart and of the launcher, never into it"""
        from mathutils.bvhtree import BVHTree
        def soup(objs):
            V = [np.zeros((0, 3))]; F_ = [np.zeros((0, 3), int)]; n = 0
            for o in objs:
                if o.type != "MESH": continue
                me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); M_ = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3]); q = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", q); F_.append(q.reshape(-1, 3) + n); n += len(me.vertices)
            return np.concatenate(V), np.concatenate(F_)
        T_ = np.r_[s.t0, np.arange(s.t0 + step, s.t9 - step, step), s.t9]; s.T, s.D_ = T_, np.zeros(len(T_)); left = []
        # the dart (folded: one stiff body) and what can be under it, taken once; only the dart's place changes
        ride(float(T_[len(T_) // 2])); pose(float(T_[len(T_) // 2])); bpy.context.view_layer.update()
        V, F_ = soup([d.root, *d.root.children_recursive]); inv = np.linalg.inv(np.array(d.root.matrix_world)); V = V @ inv[:3, :3].T + inv[:3, 3]; F_ = F_.tolist()
        lo_, hi_ = np.full(3, 1e9), np.full(3, -1e9)
        for t in T_[::5]: pose(float(t)); bpy.context.view_layer.update(); M_ = np.array(d.root.matrix_world); q = V @ M_[:3, :3].T + M_[:3, 3]; lo_, hi_ = np.minimum(lo_, q.min(0)), np.maximum(hi_, q.max(0))
        CUBE = 0.004; o3 = lo_ - 0.05; size = np.ceil((hi_ + 0.05 - o3) / CUBE).astype(int) + 1; some = V[np.random.default_rng(3).choice(len(V), min(2500, len(V)), replace=False)]
        def put(q): c = np.floor((q - o3) / CUBE).astype(int); return c[((c >= 0) & (c < size)).all(1)]
        def rail(t):
            """what is under the dart at this moment (the carriage moves along the rail), and a grid of small cubes over it that tells which pieces of the dart are near"""
            ride(t); bpy.context.view_layer.update(); LV, LF = soup(ride.parts); tri = LV[LF]; keep = ((tri.max(1) > lo_ - 0.03) & (tri.min(1) < hi_ + 0.03)).all(1); grid = np.zeros(size, bool); r = np.random.default_rng(4); A = LV[LF[keep]]; n_ = np.clip((np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / CUBE ** 2 * 6).astype(int) + 4, 4, 4000); k = np.repeat(np.arange(len(A)), n_); u, v = r.random((2, len(k))); w_ = u + v > 1; u[w_], v[w_] = 1 - u[w_], 1 - v[w_]
            for q in (A[k, 0] + (A[k, 1] - A[k, 0]) * u[:, None] + (A[k, 2] - A[k, 0]) * v[:, None], A.reshape(-1, 3)): grid[tuple(put(q).T)] = True
            for ax in (0, 1, 2) * 2: grid = grid | np.roll(grid, 1, ax) | np.roll(grid, -1, ax)
            return BVHTree.FromPolygons(LV.tolist(), LF[keep].tolist()), grid
        Fa = np.array(F_); A = V[Fa]; r = np.random.default_rng(6); n_ = np.clip((np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / CUBE ** 2 * 2).astype(int), 0, 4000); of = np.repeat(np.arange(len(A)), n_); u, v = r.random((2, len(of))); w_ = u + v > 1; u[w_], v[w_] = 1 - u[w_], 1 - v[w_]
        In = np.r_[A[of, 0] + (A[of, 1] - A[of, 0]) * u[:, None] + (A[of, 2] - A[of, 0]) * v[:, None], V]; of = np.r_[of, np.full(len(V), -1)]          # points inside the faces too: a large flat face can touch far from its corners
        def near_(R_, o_, grid):
            c = np.floor((In @ R_.T + o_ - o3) / CUBE).astype(int); c = np.clip(c, 0, size - 1); hit = grid[tuple(c.T)]; keep = hit[len(In) - len(V):][Fa].any(1); j = of[hit]; keep[j[j >= 0]] = True; return Fa[keep].tolist()
        for i in range(1, len(T_) - 1):
            L_, grid = rail(float(T_[i]))
            def look(x, near=False):
                s.D_[i] = x; pose(float(T_[i])); bpy.context.view_layer.update(); M_ = np.array(d.root.matrix_world); R_, o_ = M_[:3, :3], M_[:3, 3]
                q = V @ R_.T + o_; F2 = near_(R_, o_, grid); n = len(BVHTree.FromPolygons(q.tolist(), F2).overlap(L_)) if F2 else 0
                return n, (min((L_.find_nearest(v)[3] or 9.0) for v in (some @ R_.T + o_).tolist()) * 1000.0 if near else 0.0)
            n0, g = look(0.0, True); lo, hi = 0.0, min(g + 6.0, 14.0)
            if not n0:
                for _ in range(5):
                    x = (lo + hi) / 2; lo, hi = (x, hi) if look(x)[0] == 0 else (lo, x)
            s.D_[i] = max(lo - 0.2, 0.0); left.append(look(s.D_[i], True)[1])
        k = np.array([0.25, 0.5, 0.25]); s.D_[1:-1] = np.minimum(s.D_[1:-1], np.convolve(s.D_, k, "same")[1:-1]); print("let down (mm): %.1f at most; gap left %.1f mm at most" % (s.D_.max(), max(left)), flush=True)

    def dart(s, t):
        X = s.H.dart(t)
        if not s.t0 < t < s.t9: return X
        a, n, P = s.read(t); d = max(s.depth(t), 0.0); b = math.atan2(s.HEIGHT, max(d, 1e-6)); phi = (max(-a, 0.0) ** 6 + b ** 6) ** (1 / 6)
        ss = lambda u: (lambda v: v * v * (3 - 2 * v))(min(max(u, 0.0), 1.0))
        phi = -a + (phi + a) * ss(d / 30.0); phi *= 1 - ss((d - s.LEVEL[0]) / (s.LEVEL[1] - s.LEVEL[0]))            # starts exactly as it hangs, ends exactly as seated
        q = float(n @ (P - s.C)); q += (s.rho - q) * min(1.0, phi / math.radians(12))
        if s.T is not None: q -= float(np.interp(t, s.T, s.D_, left=0.0, right=0.0)) * ss((phi - math.radians(1.0)) / math.radians(3.0))      # nearly home it is seated: nothing to let down
        k = -phi - a; R = np.eye(3); R[0, 0] = R[2, 2] = math.cos(k); R[2, 0] = math.sin(k); R[0, 2] = -math.sin(k)
        Y = X.copy(); Y[:3, :3] = R @ X[:3, :3]; w = s.pitch - phi; n2 = np.array([-math.sin(w), math.cos(w)])
        along = -float((s.C - P) @ (-X[[0, 2], 0]) / np.linalg.norm(X[[0, 2], 0]) ** 2) * np.linalg.norm(X[[0, 2], 0])   # place on the dart (from its nose, towards the tail) that touches the roller
        F = s.C + q * n2; xz = F - Y[[0, 2], 0] * along; Y[0, 3], Y[2, 3] = xz
        return Y


# ------------------------------------------------------------------ ea9b
@shot("ea9b_home", spp=8, noise=0.05, ev=0.9)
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
    tip = Tip(m, H)
    def pose(t, dx=0.0): J = m.joints(t); X_ = w.M(tip.dart(t)); X_[0, 3] += dx; d.pose(leg=J["dart_leg"], podL=J["dart_pod_L"], podR=J["dart_pod_R"], augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=X_)
    def ride(t): J = H.joints(t); x = J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT)))
    ride.parts = list(L.O.values()); tip.settle(d, pose, ride)
    cl = Clear(d, m, H, pose, float(w.p([end, 0, 0])[0]))
    print("stand off (mm): %.0f at most" % cl.x.max(), flush=True)
    def dart(s): t = ta(s); pose(t, cl.at(t))
    def base(s): J = H.joints(ta(s)); x = J.pop("rover"); L.set(J, off=w.p((x, 0, O2.LIFT)))
    def line(t):
        """the line, always straight and tight from the roller to the dart's tail"""
        r = H.rope(t).copy(); dx = cl.at(t)
        if H.t2 <= t < e["seated"]: b = (tip.dart(t) @ H.END)[:3] + [dx, 0, 0]; u = np.linspace(0, 1, len(r) - 33)[:, None]; r[33:] = r[33] * (1 - u) + b * u
        elif dx > 0 and t < H.t2:
            b = (H.dart(t) @ H.END)[:3] + [dx, 0, 0]; u = np.linspace(0, 1, len(r) - 33)[:, None]; r[33:] = r[33] * (1 - u) + b * u
        elif dx > 0: k = np.linspace(0, 1, len(r) - 33) ** 4; r[33:, 0] += dx * k
        return w.p(r)
    c = lambda x, y, z: (x0 + x, py + y, z); mid = lambda t: sc((tip.dart(ta(t)) @ [80, 0, 0, 1])[:3]) + np.array([cl.at(ta(t)) / 1000, 0, 0])
    cam = Cam([(t, c(*p), c(*g), lens, 11.0, tuple(mid(t))) for t, p, g, lens in OV.CAM], shake=lambda t: quake(t, OV.CLICK, 0.003, 0.25)); rp = O2.Line2(cam.c, 2.5, 0.8)
    def fr(i): s = i / FPS; t = ta(s); cam.set(s); F.blurred(A, i, dart, s); F.blurred(list(L.O.values()), i, base, s); p = line(t); rp.set(F.clean_rope(p), p[33]); tr.set(front(t), 1.0)
    fr.marks = lambda i: dict(dart=tuple(mid(i / FPS))); return fr
