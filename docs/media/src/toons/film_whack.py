"""mo6_whack: the hardest blow of the film. He gets up where he came down, turns to us, and our dart takes him off his feet.

The blow is one function, blow(), for this shot and for en4b_anchor:
    at = blow(root0, way, floor)          root0 = his root matrix as he stands at the hit (size included), way = (x, y) he flies, floor(x, y) or None
    root, pose = at(tb)                   tb = seconds after the hit (0 = he still stands). Then pose.update(face) and Actor.set(pose, root)
It is a small movement calculation: a stiff trunk, a loose head, loose arms and legs, gravity 1.62 m/s2, bounce, slide. With floor=None he flies on for ever
(out of the picture); speed, rise, spin (turns per second, backwards) say how. at.P(tb) gives the places of the joints in metres, names in blow.NAMES."""
import math
from anim import *
from film import shot, FPS
import timeline as TL
import scenes as Q, gs_models as D, visor
from toon import Kit, mat, glass, bend
from film_far import Land as FarLand, MARS, MOON, Sky, Stage, stars, quick

# ------------------------------------------------------------------ the ground as the pictures of this shot were made
# film_far.py made its Moon hill half as high and places its stones differently since; this shot keeps its own, or pieces rendered at different times do not fit
class Land(FarLand):
    def z(s, x, y, micro=True):
        h = FarLand.z(s, x, y, micro); x, y = np.asarray(x, float), np.asarray(y, float)
        if s.kind != MOON: return h
        b = np.clip((y - 34) / 95, 0, 1) ** 1.5; a = np.arctan2(y, x - 8); return h + b * 0.5 * (13 + 8 * np.sin(a * 4 + 2.2) + 4 * np.sin(a * 9 + 1.0) + 1.0 * np.sin(a * 23))


def stones(name, land, mt, n, area, smin, smax, seed, clear=0.62, lane=0.0, p=-1.6):
    """stones lying on the land; area (x0, x1, y0, y1); lane: nothing big nearer than this to the line of the throw"""
    g = np.random.default_rng(seed); src = []
    for i in range(8): v, f = E.ico(3, 60 + i, 0.16, 0.7); q = E.obj("rk", E.mesh("rk", v, f, mt, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
    x, y = g.uniform(area[0], area[1], n), g.uniform(area[2], area[3], n); sz = (smin ** p + g.random(n) * (smax ** p - smin ** p)) ** (1 / p); d = np.maximum(np.abs(x - np.clip(x, -0.35, 0.25)), np.abs(y)); k = ((d > clear * 0.55) | (sz < 0.006)) & ((np.abs(y) > lane) | (sz < 0.012)); x, y, sz = x[k], y[k], sz[k]
    return E.scatter(name, src, np.c_[x, y, land.z(x, y, False) + sz * 0.15], g.uniform(0, 6.283, (len(x), 3)) * [0.2, 0.2, 1], sz, g.integers(0, 8, len(x)))


# ------------------------------------------------------------------ the blow
#        figure's own lengths (toon.guy, about 1.6 high), the man standing
BODY = dict(hip=(0, 0, 0.50), neck=(0, 0, 1.04), sL=(0, 0.25, 0.915), sR=(0, -0.25, 0.915), back=(-0.36, 0, 0.75), hL=(0, 0.125, 0.45), hR=(0, -0.125, 0.45))
LOOSE = dict(head=(0, 0, 1.305), L=(0.10, 0.55, 0.64), R=(0.10, -0.55, 0.64), aL=(0.0, 0.15, 0.13), aR=(0.0, -0.15, 0.13))
NAMES = list(BODY) + list(LOOSE); IX = {n: i for i, n in enumerate(NAMES)}; NB = len(BODY)
RAD = dict(hip=0.27, neck=0.24, sL=0.13, sR=0.13, back=0.08, hL=0.16, hR=0.16, head=0.39, L=0.09, R=0.09, aL=0.14, aR=0.14)
WEIGHT = dict(hip=1.6, neck=1.0, sL=0.8, sR=0.8, back=1.0, hL=0.8, hR=0.8, head=1.2, L=0.25, R=0.25, aL=0.4, aR=0.4)


def blow(root0, way, floor=None, g=1.62, speed=2.25, rise_=0.85, spin=0.90, roll=0.90, bounce=0.62, sec=5.0, seed=3, trail=0.0, plough=2.6):
    G = root0.to_scale()[0]; R0 = np.array(root0.to_3x3().normalized()); o = np.array(root0.translation)
    rest = np.array([(BODY.get(n) or LOOSE[n]) for n in NAMES], float); x = o + rest @ R0.T * G; v = np.zeros_like(x); n = len(x)
    w = np.array([WEIGHT[q] for q in NAMES]); rad = np.array([RAD[q] for q in NAMES]) * G
    cm = (rest[:NB] * w[:NB, None]).sum(0) / w[:NB].sum(); Qr = rest[:NB] - cm
    d = np.array((way[0], way[1], 0.0), float); d /= np.linalg.norm(d); Z = np.array((0, 0, 1.0)); back = np.cross(Z, d)        # turning round this: the head goes back, along the way
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 6.283, (n, 3)); R = R0.copy()
    dt = 1 / 960; steps = int(sec / dt); keep = 8; P = [x.copy()]; M = [R0.copy()]; hits = []; stage = 0; landed = None; second = None; air = True

    def trunk(x):
        c = (x[:NB] * w[:NB, None]).sum(0) / w[:NB].sum(); H = ((x[:NB] - c) * w[:NB, None]).T @ Qr
        U, _, Vt = np.linalg.svd(H); E_ = np.diag([1, 1, np.linalg.det(U @ Vt)]); Rt = U @ E_ @ Vt; x[:NB] = c + Qr @ Rt.T * G; return Rt

    def dist(x, a, b, lo, hi):
        i, j = IX[a], IX[b]; q = x[j] - x[i]; L = np.linalg.norm(q) + 1e-9; t = min(max(L, lo * G), hi * G)
        if t != L: c = q * (L - t) / L; k = (1 / w[i]) / (1 / w[i] + 1 / w[j]); x[i] += c * k; x[j] -= c * (1 - k)

    for s in range(1, steps + 1):
        t = s * dt; v[:, 2] -= g * dt
        # ---- the hit goes through him: head first, then the shoulders, then all of him, last the feet
        if stage == 0: v[IX["head"]] = d * speed * 1.9 + Z * 0.5; stage = 1
        if stage == 1 and t >= 0.07:
            for q in ("neck", "sL", "sR", "back"): v[IX[q]] = d * speed * 1.5 + Z * rise_
            stage = 2
        if stage == 2 and t >= 0.15:
            wv = back * spin * 2 * math.pi; c = x[:NB].mean(0)
            for i in range(n): v[i] = d * speed * (1 - trail if i > NB else 1.0) + Z * rise_ + np.cross(wv, x[i] - c) * (0.7 if i >= NB else 1.0)
            v[IX["head"]] += d * 0.4; stage = 3
        # ---- loose head, arms and legs: a weak pull towards where they hang, and they flail
        c = (x[:NB] * w[:NB, None]).sum(0) / w[:NB].sum(); vc = (v[:NB] * w[:NB, None]).sum(0) / w[:NB].sum()
        r_ = x[:NB] - c; I_ = sum(w[i] * (np.dot(q, q) * np.eye(3) - np.outer(q, q)) for i, q in enumerate(r_)); om = np.linalg.solve(I_, (w[:NB, None] * np.cross(r_, v[:NB] - vc)).sum(0))      # how fast he turns
        flail = 1.0 if t > 0.15 else 0.0
        if landed is not None: flail *= math.exp(-(t - landed) * 2.2)
        for q, k, damp, f in (("head", 90.0, 6.0, 0.0), ("L", 22.0, 2.0, 9.0), ("R", 22.0, 2.0, 9.0), ("aL", 45.0, 3.0, 7.0), ("aR", 45.0, 3.0, 7.0)):
            i = IX[q]; tgt = c + R @ (np.array(LOOSE[q]) - cm) * G
            v[i] += (k * (tgt - x[i]) - damp * (v[i] - vc - np.cross(om, x[i] - c))) * dt + flail * f * G * dt * np.sin(np.array((13.0, 11.0, 9.0)) * t + ph[i])
        old = x.copy(); x = x + v * dt
        if t < 0.16:                                                   # his boots still stick
            for q in ("aL", "aR", "hL", "hR", "hip"):
                if q.startswith("a") or t < 0.09: x[IX[q]] = old[IX[q]] + (x[IX[q]] - old[IX[q]]) * (t / 0.16) ** 2
        for it in range(3):
            R = trunk(x)
            dist(x, "neck", "head", 0.262, 0.268); dist(x, "hip", "head", 0.735, 2.0)
            dist(x, "sL", "L", 0.20, 0.46); dist(x, "sR", "R", 0.20, 0.46); dist(x, "hL", "aL", 0.27, 0.42); dist(x, "hR", "aR", 0.27, 0.42); dist(x, "aL", "aR", 0.22, 0.95)
            a, b = x[IX["hip"]], x[IX["neck"]]; ab = b - a
            for q, r in (("L", 0.36), ("R", 0.36), ("aL", 0.30), ("aR", 0.30)):      # not through his own belly or helmet
                i = IX[q]; u = min(max((x[i] - a) @ ab / (ab @ ab), 0), 1); e = x[i] - (a + ab * u); L = np.linalg.norm(e) + 1e-9
                if L < r * G: x[i] += e / L * (r * G - L)
                e = x[i] - x[IX["head"]]; L = np.linalg.norm(e) + 1e-9
                if L < 0.46 * G: x[i] += e / L * (0.46 * G - L)
        low = np.zeros(n, bool)
        if floor is not None:
            z = floor(x[:, 0], x[:, 1]) + rad; low = x[:, 2] < z
            x[low, 2] = z[low]
        v = (x - old) / dt
        if low.any():
            v[low, 2] = np.minimum(v[low, 2], 0.6)
            v[low, :2] *= math.exp(-6.0 * dt)
        big = low[[IX[q] for q in ("hip", "neck", "back", "head", "sL", "sR")]].any()
        if big and t > 0.5:
            vc = (v * w[:, None]).sum(0) / w.sum()
            if landed is None:                                         # first time down: he bounces and rolls over once
                landed = t; hits.append((t, x[IX["neck"]].copy())); up_ = bounce; v[:, 2] += up_ - vc[2]; v[:, :2] *= 0.85
                c = x[:NB].mean(0); vm = v.mean(0); axis = back * roll * 2 * math.pi       # he goes on turning backwards: heels over head, then down on his back
                for i in range(n): v[i] = vm + np.cross(axis, x[i] - c) * (0.8 if i >= NB else 1.0)
            elif second is None and t > landed + 0.35:
                second = t; hits.append((t, x[IX["neck"]].copy())); v[:, 2] += 0.12 - vc[2]; c = x[:NB].mean(0)
                v = v.mean(0) * 0.6 + (v - v.mean(0)) * 0.25
        if second is not None and t > second + 0.10:                 # ploughing: the whole of him slows down, and rolls onto his back
            v *= math.exp(-plough * dt); turn = np.cross(R[:, 0], Z) + np.cross(R[:, 2], d) * 0.8; c = x[:NB].mean(0); v[:NB] += np.cross(turn, x[:NB] - c) * 26.0 * dt; v[:NB] -= (v[:NB] - v[:NB].mean(0)) * 2.5 * dt
        if s % keep == 0: P.append(x.copy()); M.append(R.copy())
    P, M = np.array(P), np.array(M); rate = 1 / (dt * keep)

    def state(tb):
        u = min(max(tb * rate, 0), len(P) - 1); i = int(u); j = min(i + 1, len(P) - 1); a = u - i; p = P[i] * (1 - a) + P[j] * a
        U, _, Vt = np.linalg.svd(M[i] * (1 - a) + M[j] * a); return p, U @ Vt

    def at(tb):
        p, Rt = state(max(tb, 0.0)); return pose_of(p, Rt, G)
    at.P = lambda tb: state(max(tb, 0.0))[0]; at.state = state; at.G = G; at.landed = landed; at.second = second; at.hits = hits; at.way = d
    return at


def pose_of(p, R, G):
    """joints in metres -> root matrix and pose of toon.guy"""
    hip = p[IX["hip"]]; Rm = Matrix([list(r) for r in R]).to_4x4(); root = T(*hip) @ Rm @ S(G) @ T(0, 0, -0.50)
    own = lambda q: tuple(R.T @ (p[IX[q]] - hip) / G + np.array((0, 0, 0.50)))
    u = R.T @ (p[IX["head"]] - p[IX["neck"]]); u /= np.linalg.norm(u) + 1e-9
    pitch = max(-48.0, min(48.0, math.degrees(math.atan2(u[0], u[2])))); side = max(-35.0, min(35.0, -math.degrees(math.asin(max(-1, min(1, u[1]))))))
    f = lambda q: tuple(np.array(own(q)) - (0, 0, 0.13))
    pose = dict(K.REST, hip=(0, 0, 0.50), head=(side, pitch, 0), L=own("L"), R=own("R"), fL=f("aL"), fR=f("aR"), helmet=True)
    return root, pose


# ------------------------------------------------------------------ the shot
VISOR = [(-9, 36), (104, 120), (148, 256)]                              # pictures in which the face showed through the glass; fades over 4 more
SIZE = Q.G3 * TL.BIG
T_HIT = 169 / FPS                                                     # the nose touches the visor
T_HOLD = 175 / FPS                                                    # pictures 176, 177 stand still
T_BLOW = 178 / FPS                                                    # picture 178: white, and off he goes
DENT = 0.080                                                          # how far the visor gives way (figure's lengths)
NC = Vector((1.0, -0.05, 0.30)).normalized()                          # where on the visor, from the middle of his head
DIN = Vector((0.90, 0.30, -0.30)).normalized()                       # the way the dart comes in


CLOCK = ([0, 1.06, 2.25, 8.0], [0, 1.06, 2.70, 8.45])          # second after the flash -> second of the flight: the bounce is snapped together


def clock(t):
    a = t - T_BLOW
    return 0.0 if a <= 0 else float(np.interp(a, *CLOCK))


def dent(him, depth):
    """the visor gives way like rubber"""
    if depth <= 1e-4: return
    k = him.k; H = k.H; Cm = H @ Vector((0, 0, 0.265)); nc = (H.to_3x3() @ NC).normalized()
    for o in list(k.parts):
        name = o.data.materials[0].name if o.data.materials else ""
        if name == "visor":
            k.parts.remove(o); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
            o = k.cap(0.368, 178, glass(), (0, 0, 0), NC, 72, 56); q = NC.to_track_quat("Z", "Y").to_matrix().to_4x4(); o.matrix_basis = H @ T(0, 0, 0.265) @ q
        elif name != "shine": continue
        M = o.matrix_basis; Mi = M.inverted(); n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); A = np.array(M); W = co @ A[:3, :3].T + A[:3, 3]
        e = W - np.array(Cm); e /= np.linalg.norm(e, axis=1)[:, None]; ang = np.arccos(np.clip(e @ np.array(nc), -1, 1)); s = ang * 0.368
        push = depth * np.exp(-(s / 0.105) ** 2) - 0.20 * depth * np.exp(-((s - 0.19) / 0.050) ** 2)
        W = W - np.array(nc) * push[:, None]; B = np.array(Mi); o.data.vertices.foreach_set("co", (W @ B[:3, :3].T + B[:3, 3]).ravel()); o.data.update()
    u = nc.orthogonal().normalized(); w_ = nc.cross(u); f = depth / DENT                  # creases in the rubber round the nose, so that one sees it give
    for r_, th in ((0.075, 0.0055), (0.135, 0.0040), (0.200, 0.0028)):
        a = r_ / 0.368; h = 0.369 - depth * math.exp(-(r_ / 0.105) ** 2) + 0.20 * depth * math.exp(-((r_ - 0.19) / 0.050) ** 2)
        k.tube([Cm + (nc * math.cos(a) + (u * math.cos(b) + w_ * math.sin(b)) * math.sin(a)) * h for b in np.linspace(0, 2 * math.pi, 40, endpoint=False)], th * min(f, 1), mat("crease", "#fff1c9", 0.3, vary=0, bevel=0, emit=0.9), 5, True); k.parts[-1].visible_shadow = False


def thumb(him, k_, size, eye):
    """the glove that says all is well, built in place of the toy's ball hand: a fist lying across, four curled fingers towards us, a short thick thumb
    rising from the wrist end, bent a little back. size 0..1: the fist grows from the old hand; k_ 0..1: the thumb comes up. eye = the camera's place"""
    k = him.k; h = Vector(him.pose["R"]); Mi = him.root.inverted(); grey = mat("suitgrey", "#9aa0a6", 0.6); dark = mat("glovefold", "#4a4f56", 0.7)
    for o in list(k.parts):                                            # the old ball hand and its little thumb go
        if o.data.materials and o.data.materials[0].name == grey.name and len(o.data.vertices) < 200 and (o.matrix_basis.translation - h).length < 0.085:
            k.parts.remove(o); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    B = T(*him.pose["hip"]) @ R("Z", him.pose["lean"][2]) @ R("Y", him.pose["lean"][1]) @ R("X", him.pose["lean"][0]); sh = B @ Vector((0, -0.225 * 1.12, 0.415)); el = bend(sh, h, 0.24, 0.23, B.to_3x3() @ Vector(him.pose["eR"]))
    N = (Mi @ Vector(eye) - h).normalized(); U = (Mi.to_3x3() @ Vector((0, 0, 1))).normalized(); U = (U - N * U.dot(N)).normalized(); X = U.cross(N).normalized()
    if X.dot(h - el) < 0: X = -X                                       # X: from the wrist to the knuckles, lying level in the picture
    F = Matrix(((X.x, U.x, N.x, 0), (X.y, U.y, N.y, 0), (X.z, U.z, N.z, 0), (0, 0, 0, 1))); c = h + X * 0.060 * size; f = 0.62 + 0.76 * size; M = T(*c) @ F @ S(f)
    k.box(0.150, 0.190, 0.105, grey, M @ T(-0.022, 0, -0.022), 1.0, 0.28)                                       # the palm
    for j, y in enumerate((0.070, 0.0235, -0.0235, -0.069)):                                                    # four curled fingers, stacked, knuckles forward
        w = 0.150 - 0.012 * (j == 3); k.box(w, 0.041, 0.072, grey, M @ T(0.026 - 0.006 * (j == 3), y, 0.050), 0.92, 0.30); k.ball((0.030, 0.0205, 0.036), grey, M @ T(0.026 + w / 2 - 0.012, y, 0.042), 2, 0.0)
    for y in (0.047, 0.0, -0.047): k.box(0.146, 0.009, 0.066, dark, M @ T(0.024, y, 0.048))                      # the folds between them
    a = M @ Vector((-0.068, 0.055, 0.030)); top = M @ Vector((-0.092, 0.055 + 0.040 + 0.098 * k_, 0.030)); mid = a.lerp(top, 0.55) + X * 0.006 * f
    k.limb(a, mid, 0.060 * f, 0.058 * f, grey, 10); k.limb(mid, top, 0.058 * f, 0.052 * f, grey, 10); k.ball(0.058 * f, grey, T(*mid), 2, 0.0); k.ball(0.053 * f, grey, T(*top), 2, 0.0)


def dark_in_furrow(ob):
    """the turned up soil is darker: the ground reads an attribute "furrow" """
    m = ob.data.materials[0].copy(); ob.data.materials[0] = m; nt = m.node_tree; b = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"][0]; src = b.inputs["Base Color"].links[0].from_socket
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "furrow"; r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 1.0; r.inputs["To Max"].default_value = 0.42; nt.links.new(a.outputs["Fac"], r.inputs["Value"])
    v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; nt.links.new(src, v.inputs[0]); nt.links.new(r.outputs[0], v.inputs["Scale"]); nt.links.new(v.outputs[0], b.inputs["Base Color"])


class Furrow:
    """the ground opens where he ploughs: pts = the way (x, y), depth and half width in metres"""
    def __init__(s, ob, pts, D_=0.055, wide=0.16):
        me = ob.data; n = len(me.vertices); s.me = me; s.co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", s.co); s.co = s.co.reshape(-1, 3); s.z = s.co[:, 2].copy()
        pts = np.array(pts, float); seg = np.diff(pts, axis=0); L = np.linalg.norm(seg, axis=1); arc = np.r_[0, np.cumsum(L)]; s.len = arc[-1]
        lo, hi = pts.min(0) - 0.5, pts.max(0) + 0.5; s.i = np.where((s.co[:, 0] > lo[0]) & (s.co[:, 0] < hi[0]) & (s.co[:, 1] > lo[1]) & (s.co[:, 1] < hi[1]))[0]; q = s.co[s.i, :2].astype(float)
        best, where = np.full(len(q), 1e9), np.zeros(len(q))
        for a, b, l, a0 in zip(pts[:-1], seg, L, arc[:-1]):
            u = np.clip((q - a) @ b / max(l * l, 1e-12), 0, 1); d = np.linalg.norm(q - a - u[:, None] * b, axis=1); m = d < best; best[m] = d[m]; where[m] = a0 + u[m] * l
        g = np.random.default_rng(4).random(len(q)); w = wide * (0.9 + 0.2 * g); inside = np.clip(1 - (best / w) ** 2, 0, 1)
        rag = 0.82 + 0.22 * np.sin(where * 8.3 + best * 6) * np.sin(where * 13.7 - best * 11 + 1) + 0.16 * (g - 0.5); s.dz = (-D_ * inside ** 0.6 + 0.85 * D_ * np.exp(-((best - wide * 1.12) / (wide * 0.26)) ** 2) * rag * 1.3) * np.clip(where / 0.12, 0.25, 1); s.s = where; s.done = -1; s.dark = np.clip(1.25 - best / wide, 0, 1) * np.clip(where / 0.12, 0.25, 1); s.att = me.attributes.get("furrow") or me.attributes.new("furrow", "FLOAT", "POINT")
    def set(s, far):
        if abs(far - s.done) < 1e-6: return
        s.done = far; k = np.clip((far - s.s) / 0.06 + 0.5, 0, 1) if far > 0 else 0.0; z = s.z.copy(); z[s.i] += (s.dz * k).astype(np.float32); s.co[:, 2] = z; s.me.vertices.foreach_set("co", s.co.ravel()); d_ = np.zeros(len(s.z), np.float32); d_[s.i] = s.dark * k; s.me.attributes["furrow"].data.foreach_set("value", d_); s.me.update()


@shot("mo6_whack", ev=0.15, noise=0.05, spp=12, quick=[(132, 144, 16), (145, 154, 8), (155, 162, 4), (179, 190, 8), (191, 199, 4), (200, 210, 8), (211, 230, 4), (231, 240, 8), (241, 262, 4),
                                                   (179, 180, 40), (226, 230, 16), (241, 246, 16), (255, 262, 16),           # redone finer: double edges
                                                   (263, 263, 4), (264, 264, 3), (265, 265, 2)])                           # the ground does not turn crisp in one picture
def mo6_whack(o):
    quick(); G = SIZE
    land = Land(MOON, seed=9, tracks=(), near=(6.6, 1.9), step=0.011, craters=[(1.5, 5.2, 1.1, 0.20), (-2.6, 3.4, 0.7, 0.13), (-1.1, -1.55, 0.22, 0.035), (7.5, 4.6, 1.3, 0.24), (-7.0, 9.0, 2.2, 0.36), (3.0, 16.0, 3.0, 0.5)])
    ground_ob = Q.Moon.build(land); mg = Q.dust(False, True); stones("rocks2", land, mg, 900, (-4, 9, -3.2, 5), 0.004, 0.06, 8, 0.8, 0.0); stones("rocks2far", land, mg, 320, (-16, 22, 4, 34), 0.04, 0.5, 32)
    early = [q for q in bpy.data.objects if q.name == ground_ob.name or q.name.startswith(("rocks2_", "rocks2far_")) or q.name in ("rocks2", "rocks2far")]
    with Stage() as later:                                             # shown from the flash on: longer, with craters and big rocks that rush past
        land2 = Land(MOON, seed=9, tracks=(), near=(12.5, 3.0), step=0.012, craters=land.cr + [(3.3, 2.5, 0.75, 0.13), (5.6, -1.75, 0.55, 0.085), (7.3, 3.7, 1.2, 0.22), (2.2, -2.4, 0.45, 0.07), (10.4, 2.6, 0.8, 0.14)])
        ground2 = Q.Moon.build(land2); ground2.name = "moon_later"; dark_in_furrow(ground2)
        stones("rocks2b", land2, mg, 900, (-4, 9, -3.2, 5), 0.004, 0.06, 8, 0.8, 0.0); stones("rocks2farb", land2, mg, 320, (-16, 22, 4, 34), 0.04, 0.5, 32); stones("rocks3b", land2, mg, 420, (9, 15, -3.2, 5), 0.004, 0.06, 18, 0.8, 0.0)
        stone = Q.dust(False, True)
        for j, (x, y, r_) in enumerate(ROCKS := ((1.55, -1.95, 0.24), (3.7, -2.35, 0.19), (5.7, -2.95, 0.13), (6.6, -2.75, 0.2), (10.3, -1.5, 0.2), (2.7, 1.9, 0.30), (5.0, 2.9, 0.48), (7.5, 3.7, 0.34), (11.2, 1.9, 0.42))):
            v_, f_ = E.ico(5, 90 + j, 0.14, 0.85); q_ = E.obj("big%d" % j, E.mesh("big%d" % j, v_ * r_, f_, stone, smooth=0), "ENV"); q_.data.shade_smooth(); q_.location = (x, y, float(land2.z(x, y)) + r_ * 0.25); q_.rotation_euler = (0, 0, 1.7 * j)
    fl = ground(land, -5.0, 11.0, -4.0, 5.0, 0.012); fl2 = ground(land2, -5.0, 16.0, -4.5, 5.5, 0.012); zf = lambda x, y: float(fl(x, y)); zf2 = lambda x, y: float(fl2(x, y))
    Sky(MARS, MOON).set(1.0, -58.0)                              # the same sky and sun as at the end of mo5b_far
    cam = E.camera((-0.25, -4.1, 0.85), (-0.1, 0, 0.45), 46, 9.0); cam.data.clip_start = 0.02; cam.data.dof.use_dof = True
    him = Actor("astronaut", "him"); base = zf(0.0, 0.0) - 0.006; FACE, TURN = 250.0, 205.0
    yaw = path([(0.0, 215.0), (2.55, 215.0), (3.20, FACE), (5.50, FACE), (5.66, FACE - 6), (6.02, TURN - 6), (6.20, TURN), (12, TURN)])
    root = lambda t: T(0, 0, base) @ R("Z", yaw(t)[0]) @ S(G)
    LIE = dict(hip=(-0.40, 0, 0.40), lean=(0, -86, 0), head=(0, -2, 38), gaze=(1, 0, 0), fL=(0, 0.17, 0), fR=(0, -0.17, 0), kL=(0.3, 0.2, 1), kR=(0.3, -0.2, 1), L=(-0.74, 0.52, 0.12), R=(-0.74, -0.52, 0.12), eL=(0, 1, 0), eR=(0, -1, 0), helmet=True, lid=0.55, brow=0, mouth=0.0)
    SIT = dict(hip=(-0.40, 0, 0.17), lean=(0, -4, 0), L=(-0.44, 0.46, 0.20), R=(-0.44, -0.46, 0.20)); STAND = dict(hip=(0, 0, 0.50), lean=(0, 0, 0), head=(0, 0, 14), kL=(1, 0.15, 0), kR=(1, -0.15, 0), L=(0.10, 0.44, 0.62), R=(0.10, -0.44, 0.62), eL=(-0.6, 0.6, -0.5), eR=(-0.6, -0.6, -0.5))
    keys = Keys([
        (0.00, LIE), (0.10, dict(lid=0.9)), (0.34, dict(lid=0.35, mouth=0.55, head=(0, 6, 30), brow=-8)), (0.62, dict(mouth=0.15, gaze=(1, 0.3, 0.1))),
        (1.30, dict(SIT, lean=(0, 10, 0), head=(0, 12, 14), hip=(-0.40, 0, 0.17), brow=2, mouth=0.35, lid=0.45)), (1.52, dict(lean=(0, -3, 0), head=(0, -2, 18), mouth=0.0, lid=0.2)),
        (1.78, dict(R=(-0.30, -0.43, 0.94), eR=(0, -1, -0.4), head=(0, 6, 30), gaze=(1, 0.5, 0.25), brow=-6)), (2.45, dict(head=(0, 4, 6), gaze=(1, -0.5, 0.25))),
        (2.62, dict(R=(-0.05, -0.30, 0.36), L=(-0.05, 0.30, 0.36), head=(0, 0, 10), gaze=(1, 0, 0), lean=(0, 26, 0), hip=(-0.36, 0, 0.19))), (2.86, dict(hip=(-0.13, 0, 0.30), lean=(0, 42, 0), head=(0, -20, 0), L=(0.20, 0.20, 0.42), R=(0.20, -0.20, 0.42))),
        (3.15, dict(STAND, hip=(0, 0, 0.525), L=(0.10, 0.46, 0.66), R=(0.10, -0.46, 0.66), brow=8), pop), (3.30, dict(hip=(0, 0, 0.47), lean=(0, 10, 0), head=(0, 18, 8), gaze=(1, 0, -0.35), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1))),
        (3.90, dict(STAND, lean=(0, 8, 0), head=(0, 14, 4), brow=0)), (4.15, dict(lean=(0, -2, 0), head=(0, -2, 12), gaze=(1, 0.1, 0.0))),
        (4.40, dict(R=(0.40, -0.40, 0.80), head=(6, 0, 10), brow=10, lid=0.25)), (4.68, dict(R=(0.30, -0.52, 0.66), L=(0.40, 0.42, 0.82), head=(-7, 2, 8), brow=-6)), (4.92, dict(L=(0.20, 0.50, 0.66), head=(0, 0, 10))),
        (5.12, dict(head=(0, 0, 4), gaze=(1, 0, 0.02), brow=4, mouth=0.0, lid=0.42)), (5.32, dict(head=(9, 3, 4), brow=14, lid=0.2, L=(0.16, 0.46, 0.62), R=(0.16, -0.46, 0.62))),
        (5.48, dict(gaze=(1, -0.9, 0.2), lid=0.15)), (5.66, dict(head=(0, -6, -48), gaze=(1, -0.3, 0.2))), (6.04, dict(head=(0, -12, -6), gaze=(1, 0, 0.22), brow=16)),
        (6.22, dict(head=(0, -14, 0), gaze=(1, 0, 0.18), wide=1.0, lid=0.0, brow=26, browz=0.035, mouth=0.5, cross=0.02, lean=(0, -4, 0), L=(0.14, 0.56, 0.74), R=(0.14, -0.56, 0.74)), pop),
        (6.55, dict(mouth=0.22)), (6.75, dict(mouth=0.5, cross=0.09, lean=(0, -6, 0), L=(0.18, 0.60, 0.84), R=(0.18, -0.60, 0.84))),
        (T_HIT, dict(cross=0.20, mouth=0.85, head=(0, -15, 0), gaze=(1, 0, 0.05))), (T_HOLD, dict(cross=0.24, mouth=1.0, lid=0.0), brake)], dict(helmet=True))

    def standing(t):
        p = dict(keys(t)); b = math.sin(t * 2.6)
        if t < 5.0: p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] + 0.004 * b); p["lean"] = (p["lean"][0] + 0.6 * math.sin(t * 1.7), p["lean"][1] + 0.6 * b, p["lean"][2])
        s = up(t, 1.74, 1.88) * (1 - up(t, 2.36, 2.50)); w_ = math.sin((t - 1.8) * 2 * math.pi * 3.2); p["R"] = (p["R"][0] + 0.06 * s * w_, p["R"][1], p["R"][2] + 0.05 * s * w_)
        for sg, n_, t0 in ((1, "L", 3.34), (-1, "R", 3.46)):                  # pats his legs and his front clean
            for j in range(2):
                a = (t - t0 - 0.26 * j) / 0.24
                if 0 < a < 1: k_ = math.sin(math.pi * a); tg = ((0.17, sg * 0.24, 0.30), (0.36, sg * 0.15, 0.70))[j % 2]; p[n_] = tuple(u + (v_ - u) * k_ for u, v_ in zip(p[n_], tg))
        if 4.05 < t < 5.05: p["mouth"] = max(0.0, math.sin((t - 4.05) * 2 * math.pi * 4.3)) * (0.55 if int((t - 4.05) * 4.3) % 3 else 0.3)        # he mumbles
        for n_, a_ in (("fL", 5.62), ("fR", 5.84)):                           # turns round in two little steps
            u = (t - a_) / 0.22
            if 0 < u < 1: f = p[n_]; p[n_] = (f[0], f[1], f[2] + 0.10 * math.sin(math.pi * u))
        return blink(p, t, (0.95, 2.05, 3.75, 5.22))

    # ---- the blow, worked out once
    way = Vector((1.0, 0.30, 0)).normalized(); at = blow(root(T_HOLD), (way.x, way.y), fl2, speed=4.1, rise_=1.07, spin=0.60, roll=0.65, bounce=1.05, trail=0.45, plough=1.4)
    hold = standing(T_HOLD); r_hold = root(T_HOLD)
    H = K_head(hold); Cw = r_hold @ H @ Vector((0, 0, 0.265)); hr = (r_hold @ H).to_3x3().normalized(); n_w = (hr @ NC).normalized(); SKIN_AT = Cw + n_w * 0.368 * G
    print("visor at", SKIN_AT[:], "normal", n_w[:], "lands", at.landed, at.second)
    # the trunk on the ground: the furrow and the dust
    tb = np.arange(0, 5.0, 1 / 48); trunk = np.array([(at.P(q)[IX["neck"]] + at.P(q)[IX["hip"]]) / 2 for q in tb]); t2 = at.second or 2.4; way_pts = [trunk[0][:2]]
    for q, p in zip(tb, trunk):
        if t2 - 0.02 <= q <= t2 + 2.3 and (len(way_pts) == 1 or np.linalg.norm(p[:2] - way_pts[-1]) > 0.02): way_pts.append(p[:2])
    way_pts = way_pts[1:]; d0 = np.array(way_pts[1]) - np.array(way_pts[0]); way_pts.insert(0, np.array(way_pts[0]) - d0 / max(np.linalg.norm(d0), 1e-6) * 0.30)
    fur = Furrow(ground2, way_pts, 0.12, 0.25); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(way_pts), axis=0), axis=1))]
    far_of = lambda q: 0.0 if q < t2 else float(np.interp(np.dot(trunk[int(min(q * 48, len(trunk) - 1))][:2] - way_pts[0], way.to_2d()), [np.dot(p - way_pts[0], way.to_2d()) for p in way_pts], arc)) + 0.20
    flight_t = lambda q: T_BLOW + float(np.interp(q, CLOCK[1], CLOCK[0]))
    end_p, end_R = at.state(5.0); xf, yf = (end_p[IX["neck"]][:2] + end_p[IX["hip"]][:2]) / 2; print("comes to rest at", xf, yf, "front", end_R[:, 0], "head to", end_R[:, 2])

    # ---- after: he lies on his back where the sum left him, head on along the way; one leg stays up; thumb
    hd = end_p[IX["neck"]] - end_p[IX["hip"]]; hyaw = math.degrees(math.atan2(-hd[1], -hd[0]))
    rest_root = T(xf, yf, zf2(xf, yf) - 0.05) @ R("Z", hyaw) @ S(G) @ T(0.72, 0, 0)
    LIE2 = dict(LIE, head=(0, 14, 46), lid=0.55, mouth=0.25, cross=0.18, brow=6, L=(-0.62, 0.66, 0.14), R=(-0.62, -0.66, 0.14))
    ELBOW = dict(lean=(0, -61, 0), L=(-0.80, 0.50, 0.22), eL=(0, 1, -0.9)); UP_R = (-0.46, -0.56, 0.96); SHOW_R = (-0.50, -0.52, 0.80); SHOW_E = (-0.42, -0.90, 0.34)          # propped on his left elbow; where the fist with the thumb goes
    after = Keys([(10.0, LIE2), (10.18, dict()), (10.60, ELBOW, pop), (10.75, dict(lid=0.34, brow=10, mouth=0.0, gaze=(1, -0.2, 0.0))), (12.0, dict())], dict(helmet=True))
    HIPW = np.array((-0.40, -0.125, 0.40))

    def leg(t):
        """the right leg stays up, trembles, falls"""
        u = up(t, 10.30, 10.60, pop) * (1 - up(t, 11.02, 11.18, rush)); tr = 0.035 * math.sin(t * 2 * math.pi * 9) * up(t, 10.60, 10.70) * (1 - up(t, 10.98, 11.04))
        a = np.array((0.0, -0.17, 0.0)); b = np.array((0.16 + tr, -0.24, 0.42)); q = a + (b - a) * u
        if 11.18 < t < 11.36: q = q + np.array((0, 0, 0.05 * math.sin(math.pi * (t - 11.18) / 0.18)))
        return tuple(q)

    def man(t):
        """root matrix, pose"""
        if t <= T_HOLD: return root(min(t, T_HOLD)), standing(t)
        q = clock(t); r, p = at(q)
        v_ = np.linalg.norm(at.P(q + 0.05)[IX["neck"]] - at.P(max(q - 0.05, 0))[IX["neck"]]) * 10
        go = lin(q / 0.10)
        face = dict(wide=1.0, lid=0.0, brow=26 - 36 * up(t, 8.6, 9.0), browz=0.02, mouth=0.75 + 0.25 * math.sin(t * 23), cross=0.22 * (1 - up(t, T_BLOW + 0.2, T_BLOW + 0.6)), gaze=(1, 0.3 * math.sin(t * 9), 0.2 * math.sin(t * 7)))
        if at.landed and q > at.landed: face = dict(wide=0.0, lid=0.85, brow=-10, mouth=0.35, gaze=(1, 0, 0), cross=0.15)
        p.update(face)
        if go < 1: p = {k_: mix(hold.get(k_, v), v, go) if k_ in hold else v for k_, v in p.items()}
        def arm(p):                                                    # from 9.62 s the right arm comes up; at 10.7 it stands, with a tiny wobble
            k_ = up(t, 9.62, 10.68)
            if k_ > 0:
                wob = 0.010 * math.sin((t - 10.7) * 12) * up(t, 10.7, 10.85); m_ = up(t, 10.25, 10.66)          # from 10.25: the forearm comes down more level, so the thumb stands across it
                goal = mix(UP_R, SHOW_R, m_); goal = (goal[0] + wob * 0.6, goal[1], goal[2] + wob)
                p = dict(p, R=mix(tuple(p["R"]), goal, k_), eR=mix(tuple(p["eR"]), mix((0.2, -1.0, -0.2), SHOW_E, m_), k_))
            return p
        w_ = up(t, 10.15, 10.55)
        if w_ > 0:
            a = blink(after(t), t, (10.75, 11.74), 0.20); a["fR"] = leg(t); a["hip"] = (a["hip"][0], a["hip"][1], a["hip"][2] + 0.005 * math.sin((t - 10.6) * 4.6))
            if w_ >= 1: return rest_root, arm(a)
            m0 = r; q0, q1 = m0.to_quaternion(), rest_root.to_quaternion()
            body0 = m0 @ Vector((0, 0, 0.75)); body1 = rest_root @ Vector((-0.55, 0, 0.45)); rot = q0.slerp(q1, w_).to_matrix().to_4x4(); c = body0.lerp(body1, w_)
            local = Vector((0, 0, 0.75)).lerp(Vector((-0.55, 0, 0.45)), w_); r = T(*c) @ rot @ S(G) @ T(*(-local))
            p = {k_: mix(p[k_], a[k_], w_) if k_ in a and k_ in p else a.get(k_, p.get(k_)) for k_ in set(p) | set(a)}
        return r, arm(p)

    # ---- the dart: a light far behind him, comes near, presses in, springs off high, comes down beside him
    C0 = Vector((-0.25, -4.1, 0.85))
    far = path([(2.6, 102.0, 7.6, math.log(150)), (4.6, 103.5, 8.6, math.log(70)), (5.6, 105.5, 9.2, math.log(30)), (6.05, 108.0, 9.6, math.log(14))])
    A = SKIN_AT - DIN * 1.55
    def tip(t):
        if t < 6.05:
            a, b, c = far(t); a, b, c = math.radians(a), math.radians(b), math.exp(c); p = C0 + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * c
            w_ = soft((t - 5.6) / 0.45); return p.lerp(A, w_)
        if t < T_HIT:
            s = float(np.exp(np.interp(t, [6.05, 6.45, 6.85, T_HIT], np.log([1.55 + 0.004, 0.50, 0.17, 0.004])))) - 0.004
            return SKIN_AT - DIN * max(s, 0)
        return SKIN_AT - n_w * DENT * G * up(t, T_HIT, T_HOLD, brake)
    off = SKIN_AT - n_w * DENT * G; LAND_D = 10.55; aim = Vector((xf - 0.45, yf - 0.68, zf2(xf - 0.45, yf - 0.68) + 0.02))
    L0, T0, LENS0 = Vector((-0.30, -3.5, 0.97)), Vector((-0.14, 0.0, 0.85)), 58.0; fw = (T0 - L0).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); uv = rt.cross(fw)
    onscreen = lambda x, y, d: L0 + fw * d + rt * (x * d * 36 / LENS0) + uv * (y * d * 36 * 9 / 16 / LENS0)          # x, y as parts of the picture from its middle, d metres from the lens
    past = path([(0.0, *off), (0.083, *onscreen(-0.04, 0.25, 2.3)), (0.125, *onscreen(-0.13, 0.23, 1.45)), (0.167, *onscreen(-0.23, 0.21, 0.98)), (0.208, *onscreen(-0.33, 0.19, 0.72)), (0.25, *onscreen(-0.46, 0.18, 0.60)), (0.33, *onscreen(-0.80, 0.30, 0.55))])
    OUT = 0.33; P4 = Vector(past(OUT)); TD = LAND_D - T_BLOW - OUT; v0 = (aim - P4 + Vector((0, 0, 0.5 * 1.62 * TD * TD))) / TD
    flat = Vector((-0.8, 0.6, 0.02)).normalized().to_track_quat("X", "Z")
    def dart_at(t):
        q0 = (-DIN).to_track_quat("X", "Z")
        if t <= T_HOLD: return T(*tip(t)) @ q0.to_matrix().to_4x4()
        if t < T_BLOW: return T(*off) @ q0.to_matrix().to_4x4()
        a = t - T_BLOW
        if a < OUT: return T(*past(a)) @ (q0 @ R("Y", 900 * a).to_quaternion()).to_matrix().to_4x4() @ T(-0.08 * soft(a / 0.08), 0, 0)
        b = a - OUT
        if b < TD:
            p = P4 + v0 * b - Vector((0, 0, 0.5 * 1.62 * b * b)); u = b / TD; q = (q0 @ R("Y", 900 * OUT + 900 * brake(u)).to_quaternion()).slerp(flat, soft(u))
            return T(*p) @ q.to_matrix().to_4x4() @ T(-0.08, 0, 0)
        b -= TD; h = 0.07 * math.sin(math.pi * min(b / 0.40, 1)) * (b < 0.40)
        return T(aim.x + 0.10 * brake(b / 0.5), aim.y, aim.z + h) @ flat.to_matrix().to_4x4() @ R("X", 40 * math.sin(14 * b) * math.exp(-5 * b)) @ T(-0.08, 0, 0)
    d2 = Q.dart_free(Matrix()); tail = lambda t: np.array(dart_at(t) @ Vector((0.160, 0, 0)))
    st = Kit("glint6"); st.add([(q * math.cos(a), q * math.sin(a), 0) for a, q in ((math.pi / 4 * j, 1.0 if j % 4 == 0 else 0.62 if j % 4 == 2 else 0.085) for j in range(8))], [(0, 1, 7), (1, 2, 3), (3, 4, 5), (5, 6, 7), (1, 3, 5, 7)], mat("glintstar", "#fff6dc", 0.5, vary=0, bevel=0, emit=14)); st.parts[0].visible_shadow = False
    BACK = Vector((-4.0, 2.2, zf(-4.0, 2.2) + 0.02))
    def rope(t):
        e = tail(t)
        if t <= T_HOLD:
            far_end = np.array(e) - np.array(DIN) * 6.0; u = np.linspace(0, 1, 60)[:, None]; p = e + (far_end - e) * u; p[:, 2] -= 0.35 * np.sin(math.pi * u[:, 0]) ** 2; p[:, 2] += 0.02 * np.sin(u[:, 0] * 22 - t * 9) * u[:, 0]
        else:
            u = np.linspace(0, 1, 90); k_ = up(t, T_BLOW, T_BLOW + 2.4); p = np.array(hang(e, np.array(BACK), float(np.linalg.norm(e - np.array(BACK))) * (1.02 + 0.12 * k_), 90)); p[:, 1] += 0.04 * np.sin(u * 9 - t * 4) * u * (1 - u) * (1 - k_)
        p[:, 2] = np.maximum(p[:, 2], (fl if t <= T_HOLD else fl2)(p[:, 0], p[:, 1]) + 0.004); return p

    # ---- at the end the rope lies ON the ground the whole way to the dart: on the mesh as it is now (furrow and its walls, craters), round the big rocks
    def surface(x, y):
        h = zf2(x, y)
        hit, q, _, _ = ground2.ray_cast((x, y, 3.0), (0, 0, -1))
        return float(q.z) if hit else h
    def on_ground(p, t):
        k_ = up(t, 9.6, 10.45)
        if k_ <= 0: return p
        bpy.context.view_layer.update()
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; w = np.linspace(0, arc[-1], 420); q = np.stack([np.interp(w, arc, p[:, c]) for c in range(3)], 1)
        q[:, 1] += 0.035 * np.sin(q[:, 0] * 3.1) * np.clip(w / 0.6, 0, 1) * np.clip((arc[-1] - w) / 0.6, 0, 1) * k_      # a lazy snake, as a thrown rope lies
        q[:, 1] -= k_ * 0.20 * np.minimum(w, 2.6) * np.clip((7.0 - w) / 3.5, 0, 1)                        # on the near side of the furrow, not down inside it
        for x_, y_, r_ in ROCKS:                                       # round the rocks, not through them
            d = q[:, :2] - (x_, y_); L = np.linalg.norm(d, axis=1); m = L < r_ * 1.35
            if m.any(): side = np.where(q[m, 1] >= y_, 1.0, -1.0); dx = q[m, 0] - x_; q[m, 1] += k_ * (y_ + side * np.sqrt(np.maximum((r_ * 1.35) ** 2 - dx ** 2, 0)) - q[m, 1])
        z = np.array([surface(x, y) for x, y in q[:, :2]]); z = np.maximum.reduce([z, np.r_[z[1:], z[-1]], np.r_[z[0], z[:-1]]]) + 0.011
        u = k_ * np.clip(w / 0.45, 0, 1); q[:, 2] = np.maximum(q[:, 2] * (1 - u) + z * u, z - (1 - k_))
        return q

    # ---- dust
    feet = [r_hold @ Vector((0.03, s_ * 0.15, 0.02)) for s_ in (1, -1)]
    grit = [Grit("getup%d" % j, tuple(root(0) @ Vector((-0.55, 0.25 * s_, 0.02))), (0, 0.2 * s_, 0.6), 0.45, 0.7, 120, 1.62, 1.0 + 0.1 * j, 0.1, "#8f8b85", (0.002, 0.007), 71 + j, fl, 0.10) for j, s_ in enumerate((1, -1))]
    grit += [Grit("step%d" % j, tuple(f), (0, 0, 1), 0.35, 0.9, 80, 1.62, 5.84 + 0.2 * j, 0.05, "#a19d97", (0.002, 0.006), 75 + j, fl, 0.05) for j, f in enumerate(feet)]
    grit += [Grit("off%d" % j, tuple(f), (way.x * 0.6, way.y * 0.6, 0.8), 1.5, 0.55, 420, 1.62, flight_t(0.15), 0.05, "#a8a49d", (0.0025, 0.012), 30 + j, fl, 0.06) for j, f in enumerate(feet)]
    for j, (q, p) in enumerate(at.hits):
        big = j == 0; c_ = (p[0], p[1], zf2(p[0], p[1]) + 0.01)
        grit.append(Grit("down%d" % j, c_, (way.x * (0.85 if big else 0.3), way.y * (0.85 if big else 0.3), 1.0), 3.5 if big else 1.6, 0.55 if big else 0.75, 2600 if big else 800, 1.62, flight_t(q), 0.12, "#c2beb6" if big else "#a8a49d", (0.007, 0.028) if big else (0.004, 0.019), 40 + j, fl2, 0.16))
        if big: grit += [Grit("peb", c_, (way.x * 0.9, way.y * 0.9, 0.9), 3.3, 0.6, 220, 1.62, flight_t(q), 0.08, "#8a867f", (0.024, 0.055), 43, fl2, 0.18), Grit("ring", c_, (0, 0, 0.25), 1.5, 1.0, 700, 1.62, flight_t(q), 0.05, "#a8a49d", (0.004, 0.016), 44, fl2, 0.12)]
    across = np.array((-way.y, way.x))
    for j in range(11):                                                # the two walls: clods thrown to both sides as he goes
        q = t2 + 0.02 + 0.10 * j; p = trunk[int(min(q * 48, len(trunk) - 1))]; v_ = np.linalg.norm(trunk[int(min(q * 48 + 2, len(trunk) - 1))] - p) * 24
        if v_ < 0.12: continue
        for sg in (1, -1):
            c_ = p[:2] + across * sg * 0.20 + way.to_2d() * 0.12; grit.append(Grit("plough%d_%d" % (j, sg), (c_[0], c_[1], zf2(*c_) + 0.02), (across[0] * sg + way.x * 0.35, across[1] * sg + way.y * 0.35, 1.1), min(0.95, 0.3 + 0.5 * v_), 0.45, 150, 1.62, flight_t(q), 0.09, "#9d9992", (0.005, 0.024), 50 + 2 * j + (sg > 0), fl2, 0.05))
    grit.append(Grit("dartdown", tuple(aim), (0, 0, 1), 0.35, 0.9, 140, 1.62, LAND_D, 0.03, "#8f8b85", (0.0015, 0.005), 66, fl, 0.05))

    # ---- camera: calm, pushes in while time slows, jumps with the blow, goes with him
    trk_t = np.arange(T_BLOW, 12.6, 1 / 96); trk = np.array([(man_p[IX["neck"]] + man_p[IX["hip"]]) / 2 for man_p in (at.P(clock(q)) for q in trk_t)]); sm = 0.16; g_ = np.exp(-(np.arange(-3, 3, 1 / 96) * 1.0 / sm) ** 2 / 2); g_ /= g_.sum()
    lead = np.c_[[np.interp(trk_t + 0.12, trk_t, trk[:, c]) for c in range(3)]].T
    smo = np.array([np.convolve(np.pad(lead[:, c], len(g_) // 2, mode="edge"), g_, "same")[len(g_) // 2:-(len(g_) // 2)][:len(trk_t)] for c in range(3)]).T
    follow_ = lambda t: Vector([float(np.interp(t, trk_t, smo[:, c])) for c in range(3)])
    cam1 = path([(0.0, -0.25, -4.1, 0.85, -0.12, 0, 0.42, 48), (1.3, -0.25, -4.1, 0.85, -0.12, 0, 0.45, 48), (3.3, -0.25, -4.1, 0.85, -0.04, 0, 0.66, 47), (5.1, -0.25, -4.1, 0.85, -0.04, 0, 0.70, 47), (5.6, -0.25, -4.1, 0.85, -0.22, 0, 0.74, 46), (6.15, -0.35, -3.9, 0.90, -0.62, 0.05, 0.90, 45),
                 (6.55, -0.40, -3.7, 0.95, -0.40, 0, 0.93, 62), (7.0, -0.30, -3.5, 1.00, -0.18, 0, 0.99, 88), (T_HOLD, -0.28, -3.35, 1.02, -0.11, -0.02, 1.00, 100), (T_BLOW, -0.30, -3.5, 0.97, -0.14, 0, 0.85, 62), (13, -0.30, -3.5, 0.97, -0.14, 0, 0.85, 62)])
    def camera(t):
        a = cam1(t); loc, tgt, lens = Vector(a[:3]), Vector(a[3:6]), float(a[6])
        if t > T_BLOW:
            f = follow_(t); b = up(t, T_BLOW, T_BLOW + 0.12, brake); loc, tgt, lens = loc.lerp(L0, b), tgt.lerp(T0, b), lens + (LENS0 - lens) * b          # it jerks back, but stays where he was
            u = up(t, T_BLOW + 4 / 24, T_BLOW + 13 / 24); z_ = up(t, 10.0, 11.0)
            tgt1 = Vector((f.x, f.y, max(0.42, f.z * 0.7 + 0.22))).lerp(Vector((xf - 0.50, yf - 0.05, 0.47)), z_); loc1 = Vector((f.x * 0.93 - 0.25, -4.4 + f.y * 0.5, 1.1)).lerp(Vector((xf - 0.95, yf - 3.55, 1.95)), z_)
            loc, tgt, lens = loc.lerp(loc1, u), tgt.lerp(tgt1, u), lens + (44 - lens) * u
        sh = np.array(quake(t, T_BLOW, 0.042, 0.45)) + np.array(quake(t, flight_t(at.landed), 0.075, 0.38, 2)) + np.array(quake(t, flight_t(t2), 0.030, 0.30, 4))
        s_ = Vector(sh); put(cam, loc + s_, tgt + s_ * 1.6, lens, 9.0)

    def fr(i):
        t = i / FPS
        if T_HOLD < t < T_BLOW: t = T_HOLD                                  # the picture stands
        for q in grit: drop(q.name)
        drop("star0"); drop("star1")
        r, p = man(t); him.set(p, r); after_ = t >= T_BLOW - 0.01
        for q in later.ob:
            o_ = bpy.data.objects.get(q)
            if o_ is not None: o_.hide_render = not after_
        for q in early: q.hide_render = after_
        if T_HIT <= t <= T_HOLD: dent(him, DENT * up(t, T_HIT - 1e-3, T_HOLD, brake))
        elif T_HOLD < t < T_BLOW + 0.3: dent(him, DENT * math.exp(-(t - T_BLOW) * 16) * math.cos((t - T_BLOW) * 45) * (t >= T_BLOW))
        fur.set(far_of(clock(t)) if t > T_BLOW else 0.0)
        pressed = DENT * up(t, T_HIT - 1e-3, T_HOLD, brake) if T_HIT <= t <= T_HOLD else max(0.0, DENT * math.exp(-(t - T_BLOW) * 16) * math.cos((t - T_BLOW) * 45)) if T_BLOW <= t < T_BLOW + 0.3 else 0.0
        visor.fit(him.k, visor.ramp(t * FPS, VISOR), pressed, tuple(NC), shell=1.0)
        for q in grit:
            if t >= q.t.min(): q.set(t)
        camera(t)
        size = up(t, 10.27, 10.60)
        if size > 0: bpy.context.view_layer.update(); thumb(him, up(t, 10.45, 10.70, pop), size, cam.location)
        see = t > 6.05
        for q in d2.root.children_recursive: q.hide_render = not see
        moving(d2.root.parent, i, dart_at) if not (T_HOLD - 0.05 < t < T_BLOW + 0.05) else move(d2.root.parent, i, dart_at(t), dart_at(t))
        if see: thin_rope("rope", on_ground(rope(t), t), cam)
        else: drop("rope")
        c = tip(min(t, T_HIT)); dist_ = (c - cam.location).length
        g = (up(t, 2.6, 3.0) * (1 - up(t, 6.0, 6.35))) * (0.55 + 0.45 * up(t, 3.0, 6.0)) * (1 + 0.25 * math.sin(t * 17))
        st.root.matrix_basis = T(*(cam.location + (c - cam.location) * 0.96)) @ (cam.location - c).to_track_quat("Z", "Y").to_matrix().to_4x4() @ R("Z", 12 + 50 * t) @ S(max(g, 1e-4) * dist_ * (0.006 + 0.012 * up(t, 3.0, 6.0)))
        st.parts[0].hide_render = g <= 0.01
        if 10.50 <= t:
            Hw = r @ K_head(p) @ Vector((0, 0, 0.265)); a = t - 10.50
            stars((Hw.x, Hw.y - 0.05, Hw.z + 0.34 * G + 0.08), a, 2, 0.20 * 1.0, 2.0 * pop(a / 0.25) + 1e-3, 0.9)
    fr.marks = lambda i: dict(head=tuple(man(i / FPS)[0] @ Vector((0, 0, 1.3)))); return fr


def K_head(p):
    """the head's place in the figure, as toon.guy puts it"""
    p = dict(K.REST, **p); B = T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); return B @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])


def thin_rope(name, pts, cam, px=1.8):
    """never thinner in the picture than px pixels of a full HD picture"""
    drop(name); p = np.array([q for i, q in enumerate(pts) if i == 0 or np.linalg.norm(np.subtract(q, pts[i - 1])) > 1e-4], float)
    if len(p) < 3: return
    d = np.linalg.norm(p - np.array(cam.location), axis=1); r = np.maximum(0.0022, 0.5 * px * d / (cam.data.lens / 36.0 * 1920)); k = Kit(name); k.tube(p, [float(q) for q in r], mat("cord#f5b400", "#f5b400", 0.75, vary=0.0, bevel=0), 6)
