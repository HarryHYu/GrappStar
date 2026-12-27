"""The Moon, second version: mo3b_yank (he pulls, it lets go, both fly) and mo4b_orbit (the anchor's way once round the Moon). One take: mo2_throw (film_moon.py) -> mo3b -> mo4b.
Everything until the end of mo2 comes from film_moon.py. This file loads its own private copy of it (F) and gives that copy a new clock, new poses and a new flight from T = M3 on; the shots of film_moon.py stay as they are.
T = seconds since the beginning of mo1 as in film_moon.py; t = seconds since the beginning of mo3b."""
import math, importlib.util
from anim import *
import film
from film import shot
import timeline as TL, scenes as Q, worlds as WO
from scenes import G3

_keep = dict(film.SHOTS); _s = importlib.util.spec_from_file_location("film_moon_copy", os.path.join(HERE, "film_moon.py")); F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F); film.SHOTS.clear(); film.SHOTS.update(_keep)
M3 = F.M3; REL = 3.80; Y = M3 + REL                                      # the fluke lets go
SNAP = 5.98; M4 = M3 + TL.SEC["mo3b_yank"]                                # the time snaps back
SLOW, FAST = 0.050, 1.20

# ------------------------------------------------------------------ the clock of the things
_x = np.arange(0, M4 + 14, 1 / 960); _d = _x - Y; _e = _x - M3 - SNAP
_r = np.where(_d > 0.02, 1 - (1 - SLOW) * np.array([soft((q - 0.02) / 0.07) for q in _d]), 1.0); _r = np.where(_e > 0, np.array([SLOW + (FAST - SLOW) * rush(q / 0.14) for q in _e]), _r); _r = np.where(_e > 0.75, np.array([FAST + (1 - FAST) * soft((q - 0.75) / 0.5) for q in _e]), _r)
F._x, F._w, F.YANK, F.SLOW_END = _x, np.r_[0, np.cumsum((_r[1:] + _r[:-1]) / 2 / 960)], Y, M3 + SNAP; W = F.W; Q1 = W(M3 + SNAP) - Y
U = 2.4; F.U, F.V_ANCHOR, F.LIFT, F.LET_GO = U, 3 * U, 3.55, Y + 0.62; RISE = 1.10        # he 2.4 m/s one way, the three times lighter anchor 7.2 m/s the other way


def noise(i, k): return math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1.0 * 2 - 1                      # chance that depends on the picture only
def strain(T_): t = T_ - M3; return up(t, 1.95, 2.5) * (0.55 + 0.45 * up(t, 2.5, 3.4)) if t < REL else 0.0
def tremble(T_): t = T_ - M3; return strain(T_) * (1 - up(t, REL - 0.34, REL - 0.27))                  # a quarter of a second of nothing before it lets go


# ------------------------------------------------------------------ the rover tips forward while he pulls and rocks when he is gone
AXF, AXR = -0.568, -0.928                                             # where the front and the back wheels touch the ground
def tilt(T_):
    """degrees, + = nose down"""
    if T_ <= Y: return 3.4 * strain(T_) ** 1.5 * (1 + 0.10 * math.sin(T_ * 47) * (tremble(T_) > 0.01))
    q = W(T_) - Y; return 3.4 * (1 - q / 0.10) if q < 0.10 else -7.5 * math.exp(-1.5 * (q - 0.10)) * math.sin(2 * math.pi * (q - 0.10) / 1.15)
def rock(T_): a = tilt(T_); x = AXF if a > 0 else AXR; return T(x, 0, 0) @ R("Y", a) @ T(-x, 0, 0)


# ------------------------------------------------------------------ the man
_root = F.root
def root(T_):
    if T_ <= Y: return rock(T_) @ _root(T_) if T_ > M3 else _root(T_)
    q = W(T_) - Y; b = max(q - Q1, 0.0); c = Vector((F.FRONT[0], F.FRONT[1], F.DECK + 0.75 * G3)) + Vector((U * q, 0.10 * q - 13.0 * b * b, RISE * q - F.G * q * q / 2))
    return T(*c) @ R("Z", -8 - 40 * soft(q / 0.13) - 72 * soft(b / 0.26)) @ R("Y", (26 * (1 - math.exp(-q / 0.05)) + 60 * q) * (1 - 0.8 * soft(b / 0.2))) @ T(0, 0, 0) @ R("X", -14 * soft(q / 0.15) - 620 * b) @ S(G3) @ T(0, 0, -0.75)
F.root = root
_b = F.BODY(M3 + 0.3); _a = F.ARMS(M3 + 0.3); _f = F.FACE(M3 + 0.3); k_ = lambda t: M3 + t
_old = lambda tr: [(a, p, f) for a, p, f in tr.k if a <= M3 + 0.01]
BODY = Keys([(k_(0.45), {}), (k_(0.66), dict(lean=(0, 2, 0), hip=(0, 0, 0.46))), (k_(0.80), dict(fR=(0.02, -0.16, 0.07), hip=(0, 0.02, 0.47))), (k_(0.98), dict(fR=(0.12, -0.16, -0.015), toe=(0, 12), hip=(0, 0, 0.44)), rush), (k_(1.14), dict(fL=(0.10, 0.15, 0.07), hip=(0.02, -0.01, 0.45))), (k_(1.28), dict(fL=(0.13, 0.16, -0.015), toe=(12, 12), hip=(0.01, 0, 0.42)), rush),
             (k_(1.40), {}), (k_(1.74), dict(lean=(0, 30, 0), hip=(-0.03, 0, 0.38), kL=(1, 0.45, 0), kR=(1, -0.45, 0))), (k_(1.84), {}), (k_(2.10), dict(lean=(0, -14, 0), hip=(-0.13, 0, 0.42)), pop), (k_(2.62), dict(lean=(0, -22, 5), hip=(-0.16, 0.01, 0.40))), (k_(2.80), dict(lean=(0, -18, -4), hip=(-0.16, 0, 0.42))), (k_(3.20), dict(lean=(0, -28, 3), hip=(-0.19, 0, 0.37))), (k_(REL), dict(lean=(0, -33, 0), hip=(-0.22, 0, 0.35)), rush),
             (k_(REL + 0.30), dict(lean=(0, 16, 0), hip=(0, 0, 0.50), fL=(-0.06, 0.18, 0.06), fR=(0.04, -0.17, 0.02), toe=(40, 30)), brake), (k_(4.8), dict(lean=(0, 8, 0), fL=(-0.22, 0.25, 0.05), fR=(0.14, -0.21, 0.15), toe=(35, 20))), (k_(SNAP), dict(lean=(6, -10, 0), fL=(0.12, 0.26, 0.18), fR=(-0.20, -0.26, 0.05), toe=(15, 40)))], _b)
ARMS = Keys([(k_(1.40), {}), (k_(1.74), dict(L=(0.44, 0.07, 0.60), R=(0.53, -0.07, 0.62), eL=(-0.2, 1, -0.2), eR=(-0.2, -1, -0.2))), (k_(1.84), {}), (k_(2.10), dict(L=(0.17, 0.09, 0.80), R=(0.27, -0.09, 0.82), eL=(-0.6, 1, 0), eR=(-0.6, -1, 0)), pop), (k_(2.62), dict(L=(0.12, 0.09, 0.80), R=(0.22, -0.09, 0.82))), (k_(2.76), dict(L=(0.02, 0.09, 0.80), R=(0.12, -0.09, 0.82)), rush), (k_(REL), dict(L=(-0.07, 0.10, 0.78), R=(0.03, -0.10, 0.80)), rush),
             (k_(REL + 0.22), dict(L=(0.47, 0.12, 0.98), R=(0.51, -0.12, 0.98)), brake), (F.LET_GO, dict(L=(0.45, 0.17, 1.02), R=(0.43, -0.19, 1.02))), (F.LET_GO + 0.28, dict(L=(0.30, 0.54, 1.16), R=(0.14, -0.57, 1.14), eL=(0, 1, -0.3), eR=(0, -1, -0.3)), pop), (k_(5.32), dict(L=(0.18, 0.60, 1.13), R=(-0.06, -0.54, 0.62))), (k_(SNAP), dict(L=(0.12, 0.62, 1.12), R=(-0.04, -0.60, 0.62)))], _a)
FACE = Keys([(k_(0.40), {}), (k_(0.60), dict(lid=0.30, low=0.20, brow=-26)), (k_(1.50), {}), (k_(1.74), dict(mouth=0.35, lid=0.15)), (k_(2.10), dict(lid=0.42, low=0.38, brow=-32, mouth=0.10)), (k_(2.62), dict(lid=0.62, low=0.45)), (k_(3.20), dict(lid=0.80, low=0.50, mouth=0.28)), (k_(REL - 0.34), dict(lid=0.92, low=0.55, mouth=0.42)), (k_(REL - 0.20), dict(lid=0.12, low=0.15, mouth=0.05, brow=16, browz=0.03, wide=0.5), pop), (k_(REL), {}), (k_(REL + 0.14), dict(lid=0.0, low=0.0, mouth=0.35, wide=1.5, brow=28, browz=0.06), pop), (k_(REL + 0.9), dict(mouth=0.75)), (k_(5.35), dict(mouth=1.0, wide=1.3, brow=34)), (k_(SNAP), {})], _f)
class Joined:
    """the old track until M3, then the new one"""
    def __init__(s, old, new): s.old, s.new, s.k = old, new, old.k
    def __call__(s, T_): return s.old(T_) if T_ <= M3 + 0.3 else s.new(T_)
F.BODY, F.ARMS, F.FACE = Joined(F.BODY, BODY), Joined(F.ARMS, ARMS), Joined(F.FACE, FACE)
F.BLINKS = tuple(q for q in F.BLINKS if q < M3) + (k_(0.56), k_(1.45)); F.LOOK[:] = [q for q in F.LOOK if q[0] <= M3] + [(k_(0.62), F._pt(0.9, F.LANE, 0.10)), (k_(0.82), F._pt(-0.40, -0.05, 0.10)), (k_(1.32), lambda T_: AN().at(T_).to_translation()), (k_(5.48), lambda T_: Vector(CW2(T_)[:3]))]


def shiver(T_):
    """he trembles with effort; before that the head as in film_moon.py"""
    s = tremble(T_); i = round(T_ * FPS * 2) / 2; j = _shake(T_) if T_ <= M3 else (0, 0, 0); return (j[0] + 3.4 * s * noise(i, 1), j[1] + 2.6 * s * noise(i, 2) - 10 * strain(T_), j[2] + 2.4 * s * noise(i, 3))
_shake = F.SHAKE; F.SHAKE = shiver; _pose = F.pose


def pose(T_, arms=True, quick=False):
    p = _pose(T_, arms, quick); s = tremble(T_)
    if s: i = round(T_ * FPS * 2) / 2; p["hip"] = tuple(Vector(p["hip"]) + Vector((0.005, 0.004, 0.006)) * s * noise(i, 5)); p["mouth"] = max(0.05, p["mouth"] + 0.10 * s * noise(i, 9))
    b = W(T_) - Y - Q1
    if T_ > Y and b > 0:                                                  # arms and legs fly about
        w = min(b / 0.06, 1); g = lambda n, a: a * w * math.sin(b * (21 + 5 * n) + n * 2.1)
        for n, k in enumerate(("L", "R")): sg = 1 if k == "L" else -1; p[k] = tuple(Vector(p[k]).lerp(Vector((0.10 + g(n, 0.34), sg * (0.52 + g(n + 2, 0.10)), 0.98 + g(n + 4, 0.34))), w))
        for n, k in enumerate(("fL", "fR")): sg = 1 if k == "fL" else -1; p[k] = tuple(Vector(p[k]).lerp(Vector((g(n + 1, 0.30), sg * 0.26, 0.10 + abs(g(n + 3, 0.16)))), w))
        p["head"] = (g(1, 16), g(2, 18), p["head"][2] * (1 - w) + g(3, 24))
    return p
F.pose = pose; F.hand.__globals__["pose"] = pose


# ------------------------------------------------------------------ the anchor: it sticks, trembles, gives 3 cm, sticks, lets go
_AN = []
def AN():
    if not _AN:
        lg = F.LET_GO; a = F.Anchor(); t = a.tab_t; x0 = float(np.interp(M3 + 0.4, t, a.tab)); g = np.array([x0 - 0.024 * soft((q - M3 - 2.68) / 0.06) - 0.008 * up(q - M3, 2.95, REL) for q in t]); a.tab = np.where(t > M3 + 0.4, g, a.tab); a.x0 = x0; a.end = (a.x_land, float(a.tab[-1]) + 0.108, 1.0); a.cY = Vector((float(a.tab[-1]), F.LANE, 0.040))
        Tq = M3 + 1.76; new = []                                       # he takes a new hold as far forward as he can; from then on the rope is as tight as a string
        for k in ("L", "R"): d = (F.hand(k, M3 + 2.10) - a.ring_of(float(np.interp(M3 + 2.10, t, a.tab)))).length; new.append((k, Tq, lg, int(math.floor(d / F.SEG))))
        a.grips = [(k, g0, min(g1, Tq) if g0 < Tq else g1, n) for k, g0, g1, n in a.grips] + new; _AN.append(a); at = a.at
        def shake(T_):
            m = at(T_); s = tremble(T_)
            if s: i = round(T_ * FPS * 2) / 2; m = T(0.0012 * s * noise(i, 11), 0, 0.0016 * s * noise(i, 12)) @ m
            return m
        a.at = shake; F._AN[:] = [a]
    return _AN[0]
F.the_anchor = AN


# ------------------------------------------------------------------ rope: the same floppy rope with this clock
class Rope3(F.Rope2):
    def __init__(s, floor):
        import hashlib
        h = hashlib.md5(b"".join(open(os.path.join(HERE, q), "rb").read() for q in ("film_moon.py", "film_moon2.py"))).hexdigest()[:12]; f = os.path.join(film.FR, "moon_rope2_%s.npy" % h); s.T0, s.fps = 7.6, FPS * 4
        if os.path.exists(f): s.P = np.load(f); return
        s.work(F.coil(), 7.6, M4 - 0.9, AN(), floor, 0.0052, 0.10, 0.75); os.makedirs(film.FR, exist_ok=True); t = f"{f}.{os.getpid()}.npy"; np.save(t, s.P); os.replace(t, f)


# ------------------------------------------------------------------ dust that leaves streaks
class Streak(Grit):
    """like anim.Grit, but every crumb is drawn as long as the way it goes while the shutter is open. ahead: extra speed for all"""
    def __init__(s, *a, push=(0, 0, 0), **k): f = k.pop("floor", None); Grit.__init__(s, *a, **k); s.v = s.v + np.array(push, float) * np.random.default_rng(k.get("seed", 1)).uniform(0.15, 1.0, len(s.v))[:, None]; s.land(f)
    def land(s, floor):
        if floor is None: return
        s.end[:] = 1e9
        for a in np.arange(1 / 48, 8, 1 / 48):
            x = s._free(np.full(len(s.v), a)); hit = (s.end > 1e8) & (a > 0.02) & (x[:, 2] < floor(x[:, 0], x[:, 1]) + s.z * 0.4); s.end[hit] = a
            if (s.end < 1e8).all(): break
    def draw(s, w0, w, w1, seen=None):
        drop(s.name); a = w - s.t; on = a >= 0
        if not on.any(): return
        g = lambda q: s._free(np.minimum(np.maximum(q - s.t, 0), s.end))[on]; x, d = g(w), (g(w1) - g(w0)) / 2; ro = s.rot[on]; rnd = np.stack([np.cos(ro[:, 0]) * np.sin(ro[:, 1]), np.sin(ro[:, 0]) * np.sin(ro[:, 1]), np.cos(ro[:, 1])], 1); z = s.z[on] * (1 if s.melt is None else np.clip(1 - (a[on] - s.melt[0]) / s.melt[1], 0, 1)) * (1 if seen is None else seen(x)); ok = z > 1e-6; x, d, z, rnd = x[ok], d[ok], z[ok], rnd[ok]; m = len(x)
        if not m: return
        l = np.linalg.norm(d, axis=1); w_ = np.clip(l / (2 * z), 0, 1)[:, None]; u = d / np.maximum(l, 1e-9)[:, None] * w_ + rnd * (1 - w_); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; h = np.where(np.abs(u[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]]); p = np.cross(u, h); p /= np.linalg.norm(p, axis=1)[:, None]; q = np.cross(u, p); thin = np.clip(1.25 - l / 0.05, 0.45, 1.0) * z; ln = l + 0.85 * z
        V = np.stack([x + u * ln[:, None], x - u * ln[:, None], x + p * thin[:, None], x - p * thin[:, None], x + q * thin[:, None], x - q * thin[:, None]], 1); T3 = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); k = K.Kit(s.name); k.add(V.reshape(-1, 3), (T3[None] + 6 * np.arange(m)[:, None, None]).reshape(-1, 3), s.m)


# ------------------------------------------------------------------ camera
HOME = ((0.16, -2.25, 0.66), (0.10, 0, 0.40), 30)                          # the empty picture at the end of mo3b
_c = [(1.60, (0.00, -1.72, 0.43), (0.02, 0, 0.34), 34), (2.10, (-0.02, -1.66, 0.42), (-0.02, 0, 0.34), 34), (REL - 0.05, (-0.06, -1.42, 0.42), (-0.08, 0, 0.34), 34), (REL + 0.95, (-0.24, -1.00, 0.50), (-0.33, 0, 0.47), 34), (SNAP, (-0.20, -0.96, 0.57), (-0.26, 0, 0.54), 34),
      (SNAP + 0.30, (0.16, -2.32, 0.70), (0.13, 0, 0.55), 27), (SNAP + 0.75, (0.16, -2.22, 0.66), (0.11, 0, 0.42), 30), (8.0, *HOME), (20.0, *HOME)]
_new = path([(M3 - 1, (0.0), *(-1.72, 0.43), *(0.02, 0, 0.34), 34)] + [(M3 + a, *p, *q, l) for a, p, q, l in _c]); _oldw = path([(k[0], *k[1], *k[2], k[3]) for k in F.CAM])
def CW2(T_): return _oldw(T_) * (1 - up(T_, M3 + 0.45, M3 + 1.6)) + _new(T_) * up(T_, M3 + 0.45, M3 + 1.6)
F.CW = CW2; F.camera = lambda T_: Vector(CW2(T_)[:3])


def jolt(T_):
    """shake of the camera: when it lets go, and hard when the time snaps back"""
    t = T_ - M3; o = np.zeros(3)
    for t0, size, sec in ((REL, 0.012, 0.30), (SNAP + 0.02, 0.060, 0.95)):
        a = (t - t0) / sec
        if 0 <= a < 1: o += size * min((t - t0) / 0.07, 1) * (1 - a) ** 2 * np.array([math.sin(t * 71 + 1), 0.6 * math.sin(t * 57 + 2), math.sin(t * 83)]) 
    return o


class Eye:
    """camera with a real blur of its own movement"""
    def __init__(s): a = CW2(M3); s.c = E.camera(tuple(a[:3]), tuple(a[3:6]), a[6], 9.0, (0, 0, 0.4)); s.c.data.clip_start = 0.003; s.c.data.clip_end = 1e6
    def at(s, T_):
        a = CW2(T_); o = jolt(T_); p = Vector(a[:3]) + Vector(o * 0.5); q = Vector(a[3:6]) + Vector(o * -1.0); r = (q - p).to_track_quat("-Z", "Y") @ Quat((0, 0, 1), float(o[0]) * 0.9); return p, r, a[6]
    def set(s, i, now, before, after, focus=None, f=9.0):
        import shots as SH
        (p, r, l), (p0, r0, _), (p1, r1, _) = now, before, after; c = s.c; c.data.lens = l
        if (p1 - p0).length > 1e-5 or r0.rotation_difference(r1).angle > 1e-5: SH.keyed(c, i + 10, T(*p0) @ r0.to_matrix().to_4x4(), T(*p1) @ r1.to_matrix().to_4x4())
        else: c.animation_data_clear(); c.rotation_mode = "QUATERNION"; c.location = p; c.rotation_quaternion = r
        c.data.dof.use_dof = f is not None
        if f is not None: c.data.dof.aperture_fstop = f; c.data.dof.focus_distance = max((Vector(focus) - p).length, 0.05)
from mathutils import Quaternion as Quat


def FOCUS(t):
    if t < 1.6: return (-0.35, -0.05, 0.40)
    return tuple(Vector((-0.35, -0.05, 0.40)).lerp(Vector((-0.28, -0.03, 0.52)), up(t, REL, REL + 0.9)).lerp(Vector((0.10, 0, 0.40)), up(t, SNAP, SNAP + 0.4)))


def flutter(k, T_):
    """the wind that is not there: beard, cheeks and mouth are pulled long and wobble"""
    q = W(T_) - Y; u = up(T_, Y + 0.05, Y + 0.45) if T_ > Y else 0.0
    if u <= 0: return
    names = {"toon_hair", "toon_skin"}; Hi = k.H.inverted(); t = T_ * 1.0
    for o in k.parts:
        if o.data.materials[0].name not in names: continue
        M = np.array(Hi @ o.matrix_basis); n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); w = v @ M[:3, :3].T + M[:3, 3]
        if w[:, 2].min() < -0.12 or w[:, 0].max() < 0.0: continue            # not the head
        low = np.clip((0.24 - w[:, 2]) / 0.26, 0, 1); s = np.sign(w[:, 1]) * np.clip(np.abs(w[:, 1]) / 0.12, 0, 1); w[:, 2] -= u * 0.050 * low; w[:, 1] += u * (0.022 * s * low + 0.017 * low * np.sin(t * 31 + w[:, 2] * 26 + 1.5 * s)); w[:, 2] += u * 0.013 * low * np.sin(t * 37 + w[:, 1] * 22); I = np.linalg.inv(M); o.data.vertices.foreach_set("co", (w @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()


def scream(T_):
    """0 = as before, 1 = he looks at us and screams: mouth big and dark, the visor no longer mirrors his white suit in front of it. Starts after picture 97"""
    return up(T_, M3 + 4.10, M3 + 5.20)


_glass = []
def clear_glass(T_):
    if not _glass: _glass.extend((n, i, n.inputs[i].default_value) for n in K._m["visor"].node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY_ADD" for i in (1, 2))
    u = scream(T_)
    for j, (n, i, v) in enumerate(_glass): n.inputs[i].default_value = v * (1 - u * (0.45 if j < 2 else 0.94))      # first pair: the gold film, second: the mirror


def tuck2(k, T_):
    """hair, beard, mouth stay inside the glass, the open mouth in front of the beard (film_moon.tuck puts both on the same ball). Until mo2 it is the old one"""
    u = up(T_, Y, Y + 0.12)
    if u <= 0: return F.tuck(k)
    far = dict(hair=0.350 - 0.012 * u, nose=0.350, mouth=0.350 + 0.002 * u, tongue=0.350 + 0.006 * u, teeth=0.350 + 0.008 * u, cheek=0.350, cheek_blue=0.350); C = T(0, 0, 0.265).inverted() @ k.H.inverted()
    for o in k.parts:
        n_ = o.data.materials[0].name[5:]
        if n_ not in far: continue
        M = np.array(C @ o.matrix_basis); n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); w = v @ M[:3, :3].T + M[:3, 3]
        if n_ == "mouth" and scream(T_) > 0:
            md = K.mat("mouth2", "#4a1214", 0.8, vary=0, bevel=0, spec=0.05); a_, b_ = K.srgb("#4a1214")[:3], K.srgb("#160304")[:3]; [setattr(q.inputs["Base Color"], "default_value", (*mix(tuple(a_), tuple(b_), scream(T_)), 1)) for q in md.node_tree.nodes if q.type == "BSDF_PRINCIPLED"]; o.data.materials[0] = md; g_ = scream(T_); c = w.mean(0); w = c + (w - c) * [1, 1 + 0.26 * g_, 1 + 0.30 * g_]
        if n_ == "mouth": c = w.mean(0); w = c + (w - c) * [1 + 1.2 * u, 1 + 0.25 * u, 1 + 0.30 * u] + [0.05 * u, 0, 0.042 * u]
        if n_ == "tongue": w = w + [0.01 * u, 0, 0.034 * u]
        if n_ == "teeth": w = w + [0.012 * u, 0, 0.075 * u]
        r = np.linalg.norm(w, axis=1); w *= np.minimum(1, far[n_] / np.maximum(r, 1e-9))[:, None]; I = np.linalg.inv(M); o.data.vertices.foreach_set("co", (w @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()


# ------------------------------------------------------------------ the scene
class Take:
    """everything that both shots share. set(i, T) puts it where it belongs in picture i"""
    def __init__(s):
        s.m, s.fl = WO.moon_day(); K.glass(tint=(1.0, 0.92, 0.70), film=0.03, refl=0.06); [setattr(q.inputs[0], "default_value", 0.16) for q in K.shine().node_tree.nodes if q.type == "MIX_SHADER"]; s.an = AN(); s.gr = F.Ground(); s.him = Actor("astronaut", "him"); s.ank = K.anchor(root=Matrix()); s.rope = Rope3(s.fl); s.rv = bpy.data.objects["rover"]; s.rv0 = s.rv.matrix_basis.copy(); s.sky = F.Skyline(s.m); fl, an = s.fl, s.an; x1 = float(an.end[1]); L = F.LANE; c = F.DUST
        s.D = [Grit("land", (an.x_land, L, 0.012), (0.15, 0, 0.9), 1.15, 0.66, 2600, F.G, F.LAND, 0.04, floor=fl, r=0.035, seed=2, size=(0.0010, 0.0036), col=c, melt=(2.2, 2.0)), Grit("land2", (an.x_land, L, 0.012), (-0.5, -0.2, 0.7), 0.60, 0.7, 900, F.G, F.LAND + 0.24, 0.05, floor=fl, r=0.035, seed=3, size=(0.0010, 0.0034), col=c, melt=(1.8, 1.6))]
        for k, (t, l, _) in enumerate(F.STROKES):
            for j in range(3): q = t + l * (0.12 + 0.24 * j); x = float(np.interp(q, an.tab_t, an.tab)) + 0.10; s.D.append(Grit(f"drag{k}{j}", (x, L, 0.016), (-0.5, 0, 0.8), 0.72, 0.58, 420, F.G, q, l * 0.24, floor=fl, r=0.030, seed=11 + 3 * k + j, size=(0.0010, 0.0034), col=c, melt=(1.8, 1.6)))
        s.S = [Streak("give", (x1 + 0.03, L, 0.014), (-0.4, 0, 0.9), 0.50, 0.6, 500, F.G, M3 + 2.70, 0.06, floor=fl, r=0.030, seed=31, size=(0.0010, 0.0032), col=c, melt=(1.6, 1.2)), Streak("creep", (x1 + 0.02, L, 0.014), (0, 0, 1), 0.30, 0.8, 500, F.G, M3 + 2.1, 1.2, floor=fl, r=0.030, seed=32, size=(0.0009, 0.0028), col=c, melt=(1.0, 0.8)),
               Streak("burst", (x1, L, 0.012), (-0.2, 0.05, 1.0), 1.7, 0.62, 5200, F.G, Y, 0.012, floor=fl, r=0.040, seed=5, size=(0.0008, 0.0025), col=c, push=(-1.2, 0.2, 0.2), melt=(2.2, 1.6)), Streak("torn", (x1 - 0.02, L, 0.014), (-0.8, 0, 0.45), 2.2, 0.35, 3600, F.G, Y, 0.03, floor=fl, r=0.030, seed=6, size=(0.0008, 0.0023), col=c, push=(-5.0, 0.4, 1.0), melt=(2.0, 1.4)),
               Streak("wake", (0.05, -0.10, 0.010), (0.9, -0.1, 0.35), 1.6, 0.45, 2600, F.G, Y + Q1 + 0.05, 0.30, floor=fl, r=0.24, seed=7, size=(0.0010, 0.0032), col=c, push=(2.0, -0.5, 0.35), melt=(1.8, 1.4))]
        s.eye = Eye()
    def set(s, i, T_, camera=True):
        t = T_ - M3; h = 0.25 / FPS if float(i).is_integer() else 1e-5; q = W(T_) - Y; gone = T_ > Y and q > Q1 + 1.15
        if gone: s.him.hide()
        else:
            s.him.set(F.pose(T_), root(T_)); flutter(s.him.k, T_); tuck2(s.him.k, T_); clear_glass(T_)
            if T_ > M3 + 1.9: r = s.him.k.root; move(r, i, root(T_ - h), root(T_ + h), root(T_)); r.scale = (G3,) * 3
        move(s.rv, i, rock(T_ - h) @ s.rv0, rock(T_ + h) @ s.rv0, rock(T_) @ s.rv0)
        if T_ > Y and q > Q1 + 1.0: s.ank.root.animation_data_clear(); s.ank.root.location = (0, 0, -9)
        else: move(s.ank.root, i, s.an.at(T_ - h), s.an.at(T_ + h), s.an.at(T_)); s.ank.root.scale = (F.A,) * 3
        if T_ > M4 - 1.0: drop("rope")
        else:
            P = s.rope.at; b, a0, a1 = P(T_), P(T_ - h), P(T_ + h); g = tremble(T_)
            if g > 0.05: n = np.arange(len(b)); hk = max(k for _, g0, g1, k in s.an.grips if g0 <= T_ < g1); w = (np.sin(np.pi * np.clip(n / hk, 0, 1)) * (n < hk) * 0.0065 * g)[:, None] * np.array([[0, 0.5, 1.0]]); a0, a1 = a0 - w, a1 + w
            F.cord2("rope", b, i, a0, a1)
        s.gr.set((s.an.x_land, float(s.an.at(min(T_, Y - 1e-4)).to_translation().x), 1.0) if T_ < Y else s.an.end)
        if camera: s.eye.set(i, s.eye.at(T_), s.eye.at(T_ - h), s.eye.at(T_ + h), FOCUS(t), 9.0 if t < REL else 11.0)
        for g in s.D: g.set(W(T_)) if T_ < Y + 0.2 else drop(g.name)
        c = tuple(s.eye.c.location); see = (lambda x: s.sky.low(c, x)) if t > REL + 0.3 else None
        for g in s.S: g.draw(W(T_ - h), W(T_), W(T_ + h), see)


# mo3b_yank itself is in film_moon3.py now (new timing); what stands here is what mo4b_orbit needs of it: the end of mo3b as it was


# ================================================================== mo4b: after the anchor, and once round the Moon
RB = 3000.0; C0 = 150.0 ** 2 / (2 * RB); CEN = Vector((0, 0, C0 - RB)); AZ = math.radians(172); DIR = Vector((math.cos(AZ), math.sin(AZ), 0)); SUN = Vector((math.cos(math.radians(-66)) * math.cos(math.radians(27)), math.sin(math.radians(-66)) * math.cos(math.radians(27)), math.sin(math.radians(27))))
_far = path([(0.0, math.log(9.0)), (0.80, math.log(13.0)), (1.55, math.log(33.0)), (2.40, math.log(92.0)), (3.2, math.log(230.0)), (4.2, math.log(700.0)), (5.2, math.log(2300.0)), (6.2, math.log(5200.0)), (10.0, math.log(RB * math.radians(278))), (10.4, math.log(RB * math.radians(290)))])
def along(t): return math.exp(float(_far(t)[0]))                         # metres over the ground


def hidden(x, y):
    """no stone of ours where the first picture looks: there mo3b shows none"""
    p = HOME[0]; a = np.degrees(np.arctan2(np.asarray(x) - p[0], np.asarray(y) - p[1])); return np.where(np.abs(a) < 37, 1e-4, 1.0)


class World2:
    """the ground of worlds.moon_day() goes on: hills behind the hills, craters of every size, the whole ball. One mesh round the axis through the rover, the finer the nearer"""
    def __init__(s, m):
        s.m = m; th = [118.0 / RB]
        while th[-1] < 0.9: th.append(th[-1] * 1.0125 + 0.0)
        st = th[-1] - th[-2]; th += list(np.arange(th[-1] + 0.0052, math.pi - 0.004, 0.0052)); th = np.array(th); na = 1200; az = np.linspace(0, 2 * math.pi, na, endpoint=False); A_, R_ = np.meshgrid(az, th); s.az, s.th = az, th
        n = np.stack([np.sin(R_) * np.cos(A_), np.sin(R_) * np.sin(A_), np.cos(R_)], -1); h, alb = s.height(n, th, az); d = RB * th; x, y = d[:, None] * np.cos(az), d[:, None] * np.sin(az); near = np.clip((345 - d) / 165, 0, 1)[:, None]; near = near * near * (3 - 2 * near); old = m.z(x, y, False) + (d ** 2 / (2 * RB) - C0)[:, None]; H = old * near + h * (1 - near) - 0.45 * np.clip((142 - d) / 18, 0, 1)[:, None]; alb = 1 * near + alb * (1 - near)
        p = n * (RB + H)[..., None] + np.array(CEN); N_ = len(th); i = np.arange(N_ - 1)[:, None] * na + np.arange(na)[None]; j = np.arange(N_ - 1)[:, None] * na + (np.arange(na)[None] + 1) % na; f = np.stack([i, i + na, j + na, j], -1).reshape(-1, 4); v = np.vstack([p.reshape(-1, 3), np.array(CEN) - [0, 0, RB]]); e = (N_ - 1) * na; mat_ = s.skin(bpy.data.objects["moon"].data.materials[0])
        me = E.mesh("ball", v, f, mat_, smooth=0); me.shade_smooth(); me.attributes.new("alb", "FLOAT", "POINT").data.foreach_set("value", np.r_[alb.ravel(), 1].astype(np.float32)); me.attributes.new("flat", "FLOAT", "POINT").data.foreach_set("value", np.r_[np.repeat(np.clip((d - 160) / 500, 0, 1), na), 1].astype(np.float32)); s.ob = E.obj("ball", me, "ENV")
        old_ = bpy.data.objects["moon"].data; co = np.empty(len(old_.vertices) * 3, np.float32); old_.vertices.foreach_get("co", co); co = co.reshape(-1, 3); r_ = np.hypot(co[:, 0], co[:, 1]); co[:, 2] -= 1.6 * np.clip((r_ - 122) / 36, 0, 1) + 60 * np.clip((r_ - 168) / 8, 0, 1); s.co = co; old_.vertices.foreach_set("co", co.ravel()); old_.update()
        g = np.random.default_rng(77); src = []; mr = Q.dust(False, True)                                   # stones along the way the anchor flies (nothing of them is in the pictures before)
        for i in range(6): q = E.ico(3, 160 + i, 0.16, 0.7); q = E.obj("rk2", E.mesh("rk2", *q, mr, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
        k = 2600; a, w = 5 + 150 * g.random(k) ** 0.8, g.normal(0, 1, k); w = w * (3.5 + 0.10 * a); x = a * DIR.x - w * DIR.y; y = a * DIR.y + w * DIR.x; sz = (0.03 ** -1.7 + g.random(k) * (0.55 ** -1.7 - 0.03 ** -1.7)) ** (-1 / 1.7); sz = sz * hidden(x, y); E.scatter("rocks2", src, np.c_[x, y, m.z(x, y, False) + sz * 0.12], g.uniform(0, 6.283, (k, 3)) * [0.2, 0.2, 1], sz, g.integers(0, 6, k))
        far = [E.obj("rk3", q.data, "ENV") for q in src]; ok = np.argwhere((d > 172) & (d < 1100)).ravel(); ja = np.argwhere(np.abs(np.degrees((az - AZ + math.pi) % (2 * math.pi) - math.pi)) < 48).ravel(); k = 1500; i_, j_ = g.choice(ok, k), g.choice(ja, k); sz = np.minimum((0.7 ** -1.9 + g.random(k) * (9.0 ** -1.9 - 0.7 ** -1.9)) ** (-1 / 1.9), 0.012 * d[i_] + 0.4); sz = sz * hidden(p[i_, j_, 0], p[i_, j_, 1]); E.scatter("rocks3", far, p[i_, j_] + np.c_[np.zeros((k, 2)), sz * 0.1], g.uniform(0, 6.283, (k, 3)) * [0.2, 0.2, 1], sz, g.integers(0, 6, k))      # boulders on the hills behind, never in the first picture
    def height(s, n, th, az):
        """metres above the ball, and how bright (1 = like the ground at the rover)"""
        from mathutils import noise as Z
        g = np.random.default_rng(20); H = np.zeros(n.shape[:2]); al = np.ones(n.shape[:2])
        def wave(q, seed, amp, oct_):                                    # sums of waves in random directions: cheap, smooth, the same on every machine
            r = np.random.default_rng(seed); o = np.zeros(n.shape[:2])
            for j in range(oct_):
                for _ in range(6): k = r.normal(size=3); k /= np.linalg.norm(k); o += amp ** j * np.sin(q * 1.9 ** j * (n @ k) + r.uniform(0, 6.283) + 0.8 * o)
            return o / 6
        sea = wave(2.6, 3, 0.70, 6); w = np.clip((sea + 0.02) / 0.62, 0, 1); w = w * w * (3 - 2 * w); here = np.clip((th[:, None] - 0.10) / 0.5, 0, 1); al *= 1 - 0.42 * w * here; al *= 1 + 0.10 * wave(9.0, 5, 0.6, 4); H += RB * 0.0016 * wave(14.0, 6, 0.6, 5) * (1 - 0.7 * w) * np.clip(th[:, None] / 0.4, 0.12, 1)
        def crater(c, r, depth, ray=0.0):
            t0 = math.acos(max(-1, min(1, c[2]))); a, b = np.searchsorted(th, [t0 - 2.4 * r, t0 + 2.4 * r])
            if b <= a: return
            q = np.arccos(np.clip(n[a:b] @ c, -1, 1)) / r; k = q < 2.4
            if not k.any(): return
            e = q[k]; h = np.where(e < 1, -depth * (1 - e ** 2) ** 0.75, 0) + 0.32 * depth * np.exp(-((e - 1.04) / 0.15) ** 2) + 0.05 * depth * np.exp(-((e - 1.4) / 0.45) ** 2)
            if r > 0.05: h += 0.35 * depth * np.exp(-(e / 0.16) ** 2)
            z = H[a:b]; z[k] = np.where(e < 1, z[k] * (0.35 + 0.65 * e ** 2), z[k]) + h; y = al[a:b]; y[k] *= 1 + 0.10 * np.exp(-((e - 1.02) / 0.2) ** 2) + ray * np.exp(-(e / 1.1) ** 2)
        L = []
        for _ in range(2600): v = g.normal(size=3); v /= np.linalg.norm(v); r = 0.0095 * (1 - g.random()) ** (-1 / 1.75); L.append((min(r, 0.15), v))
        for _ in range(620): a, d = g.uniform(0, 6.283), 0.055 * (1.4 / 0.055) ** g.random(); r = d * 0.010 * (1 - 0.985 * g.random()) ** (-1 / 1.7); L.append((r, np.array([math.sin(d) * math.cos(a), math.sin(d) * math.sin(a), math.cos(d)])))
        for _ in range(420): a, d = g.uniform(0, 6.283), 0.052 * (0.40 / 0.052) ** g.random(); r = min(d * 0.022 * (1 - 0.99 * g.random()) ** (-1 / 1.9), d * 0.16); L.append((r, np.array([math.sin(d) * math.cos(a), math.sin(d) * math.sin(a), math.cos(d)])))      # more of them where the camera climbs
        for r, c in sorted(L, key=lambda q: -q[0]):
            d = math.acos(max(-1, min(1, c[2])))
            if d - 1.3 * r < 0.045: continue                              # not on the old ground
            crater(c, r, RB * r * (0.17 if r < 0.03 else 0.10 if r < 0.08 else 0.055), 0.16 if g.random() < 0.10 else 0.0)
        for a, d, r in ((-2.0, 1.25, 0.05), (-1.25, 0.95, 0.035), (2.6, 0.8, 0.03)):       # three young ones with bright rays
            c = np.array([math.sin(d) * math.cos(a), math.sin(d) * math.sin(a), math.cos(d)]); crater(c, r, RB * r * 0.13, 0.35); q = np.arccos(np.clip(n @ c, -1, 1)); u = np.cross(c, [0, 0, 1.0]); u /= np.linalg.norm(u); w_ = np.cross(c, u); b = np.arctan2(n @ w_, n @ u); al *= 1 + 0.28 * np.exp(-q / (5 * r)) * np.clip(np.sin(b * 9 + 2 * np.sin(b * 4 + d)) * 1.4 - 0.3, 0, 1) * (q > r)
        return H, np.clip(al, 0.35, 1.7)
    def skin(s, src):
        """the same dust; far away without its finest grain (that would only flicker), times the big light and dark parts"""
        m = src.copy(); m.name = "balldust"; nt = m.node_tree; b = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"][0]; i = b.inputs["Base Color"]; was = i.links[0].from_socket; N = nt.nodes.new; L = nt.links.new; a = N("ShaderNodeAttribute"); a.attribute_name = "alb"; f = N("ShaderNodeAttribute"); f.attribute_name = "flat"; x = N("ShaderNodeMix"); x.data_type = "RGBA"; c = [q for q in x.inputs if q.type == "RGBA"]; c[1].default_value = (*GREY, 1); L(f.outputs["Fac"], x.inputs[0]); L(was, c[0]); g = N("ShaderNodeVectorMath"); g.operation = "SCALE"; L([q for q in x.outputs if q.type == "RGBA"][0], g.inputs[0]); L(a.outputs["Fac"], g.inputs["Scale"]); L(g.outputs[0], i); return m
GREY = (0.185, 0.182, 0.178)


def glow(name, col, k=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m


class Way:
    """where the anchor is, near the hills and round the ball"""
    def __init__(s, m):
        s.m = m; d = np.linspace(0, 520, 521); z = m.z(d * DIR.x, d * DIR.y, False); z = np.maximum.accumulate(np.convolve(np.pad(z, 12, "edge"), np.ones(25) / 25, "valid")); s.d, s.zg = d, np.where(d < 200, z, z[200]); s.last = z[200]
    def at(s, dist):
        a = dist / RB; g = float(np.interp(dist, s.d, s.zg)) + 1.5 + 2.2 * soft(dist / 60); n = lin((345 - dist) / 165); n = n * n * (3 - 2 * n); up_ = g + (dist ** 2 / (2 * RB) - C0) * n + 0.078 * RB * soft(a / 1.0); return CEN + (Vector((0, 0, 1)) * math.cos(a) + DIR * math.sin(a)) * (RB + up_)


class Chase:
    """the camera of mo4b: whips round to the anchor's side, races after it, climbs, and goes back until the whole Moon is in the picture"""
    def __init__(s, way):
        s.w = way; s.al = along; p, q, l = HOME; s.p0, s.q0, s.l0 = Vector(p), Vector(q), l; s.go = path([(0.0, 0.0), (0.86, 0.0), (1.60, 27.0), (2.45, 84.0), (3.0, 104.0), (3.4, 108.0)]); a, e = math.radians(-98), math.radians(2.5); s.end = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s.lh = path([(2.3, math.log(14.0)), (2.7, math.log(22.0)), (3.5, math.log(150.0)), (4.4, math.log(1100.0)), (5.3, math.log(5200.0)), (6.3, math.log(11600.0)), (7.2, math.log(12900.0)), (10.5, math.log(13600.0))])
    def at(s, t):
        A_ = s.w.at(s.al(max(t, 0.55))); l = s.l0 + (30 - s.l0) * up(t, 0.5, 2.0); q0 = (s.q0 - s.p0).to_track_quat("-Z", "Y")
        d = float(s.go(t)[0]); g = float(np.interp(d, s.w.d, s.w.zg)); P = s.p0 + DIR * d + Vector((0, 0, (g + 2.0) * soft(d / 14) + 0.6 * soft(d / 40))) - Vector((-DIR.y, DIR.x, 0)) * -5.0 * soft(d / 25)
        near = (A_ + Vector((0, 0, 0.0)) - P).to_track_quat("-Z", "Y"); u = up(t, 0.50, 0.92); over = 0.10 * math.sin(math.pi * up(t, 0.86, 1.25, lin)) * (1 - up(t, 0.86, 1.25, lin)); q = q0.slerp(near, u)
        if over: q = Quat((0, 0, 1), over) @ q
        if t > 2.3:                                                      # up and away
            h = math.exp(float(s.lh(t)[0])); v = soft((math.log(h) - math.log(90)) / (math.log(9000) - math.log(90))); a0 = 70.0 / RB; frm = (Vector((0, 0, 1)) * math.cos(a0) + DIR * math.sin(a0) + Vector((0, -7.0 / RB, 0))).normalized(); far = CEN + frm.slerp(s.end, v) * (RB + h); P = P.lerp(far, up(t, 2.35, 3.1))
            see = CEN + Vector((0, 0, 0.0)); k = soft((math.log(h) - math.log(500)) / (math.log(9000) - math.log(500))); aim = (A_ - P).to_track_quat("-Z", "Y").slerp((see - P).to_track_quat("-Z", "Y"), k); q = q.slerp(aim, up(t, 2.35, 2.9)); l = 30 + 4 * up(t, 4.5, 6.5)
            z = up(t, 97 / FPS, 117 / FPS) * (1 - up(t, 120 / FPS, 142 / FPS))                 # looks a little higher there, so that the dot keeps away from the upper edge
            if z: q = q @ Quat((1, 0, 0), 0.078 * z * 20.25 / l)
        return P, q, l


class Clock:
    """second of the shot -> second of the lap as it was planned for mo4b (u), and how far the anchor is then (al). film_moon4.py has a quicker one"""
    window = True; DOT, WARM, COL = 9.5, 3.0, (1.0, 0.45, 0.10)                                      # with window and orange line; the dot: how big, how bright
    def way(s, m): return Way(m)
    def path(s, ts, way, px): pass
    def u(s, t): return t
    def al(s, u): return along(u)


@shot("mo4b_orbit", spp=16, noise=0.05)
def mo4b_orbit(o, C=None, Ch=None):
    C = C or Clock(); along = C.al; k = Take(); m = k.m; way = C.way(m); ball = World2(m); k.gr.co[:, 2] = ball.co[:, 2]; k.gr.now = None; ch = (Ch or Chase)(way); eye = k.eye; c = eye.c; org = glow("wayline", (1.0, 0.22, 0.02), 2.2); dotm = glow("waydot", C.COL, C.WARM); earth = bpy.data.objects["earth"]; e0 = earth.location.copy(); ed = e0.normalized(); er = 1500.0
    ank2 = K.anchor(root=Matrix(), name="farank"); lens = K.anchor(root=Matrix(), name="lensank"); rim = K.Kit("rim"); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); rim.tube([(math.cos(q), math.sin(q), 0) for q in a], 0.030, glow("rimw", (1, 1, 1), 1.0), 6, True); rim.add([(math.cos(q), math.sin(q), -0.02) for q in a], [tuple(range(72))], glow("rimb", (0.010, 0.012, 0.016), 1.0)); lens.root.parent = rim.root
    light = dict(toon_iron=K.mat("iron_far", "#5d6772", 0.5, 0.15), toon_iron2=K.mat("iron2_far", "#828c97", 0.45, 0.15), toon_stock=K.mat("stock_far", "#b9793f"))      # real iron mirrors only the black sky up there: he would not see it
    for kk in (ank2, lens):
        for q in kk.parts: q.data.materials[0] = light.get(q.data.materials[0].name, q.data.materials[0])
    for q in list(rim.root.children_recursive):
        if q.type == "MESH": q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    def spin(t): return R("Z", 172) @ R("Y", 90 + 7 * math.sin(t * 2.1)) @ R("Z", 84 + 34 * math.sin(t * 2.6 - 3.0))
    def lamp(name, things, energy, col):
        l = bpy.data.lights.new(name, "SUN"); l.energy = energy; l.angle = 0.6; l.color = col; o_ = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o_); c_ = bpy.data.collections.new(name + "_on"); [c_.objects.link(q) for q in things]; o_.light_linking.receiver_collection = c_; o_.rotation_mode = "QUATERNION"; return o_
    win = lamp("winlight", lens.parts, 3.0, (0.86, 0.92, 1.0)); win2 = lamp("winlight2", lens.parts, 2.0, (1.0, 0.93, 0.85)); fill = lamp("ballfill", [ball.ob], 0.0, (0.80, 0.88, 1.0))
    marks = {}
    def fr(i):
        ts = i / FPS; t = C.u(ts); h = (0.25 / FPS if float(i).is_integer() else 1e-5) * ((1 - 0.6 * up(t, 1.75, 2.05) * (1 - up(t, 3.3, 3.6))) if C.window else 1); t0, t1 = C.u(ts - h), C.u(ts + h); T_ = M4 + ts; k.set(i, T_, camera=False); now = ch.at(t); eye.set(i, now, ch.at(t0), ch.at(t1), FOCUS(9.0), 11.0 if t < 0.5 else None)
        if t < 0.5: pass
        P, q, l = now; right, upw, fwd = [q @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1))]; s = along(t); X = way.at(s); D_ = (X - P).length; px = lambda p, n: n * max((Vector(p) - P).dot(fwd), 0.01) * 36 / l / 1920          # n points of a full HD picture as a length at p
        # the anchor itself, then a dot
        g = up(t, 2.9, 3.8); big = max(1.0, px(X, 345 - 275 * up(t, 2.6, 3.6)) / F.A)
        if t < 0.45 or g >= 1: ank2.root.animation_data_clear(); ank2.root.location = (0, 0, -99999)
        else: M = lambda u: T(*way.at(along(u))) @ spin(u) @ S(F.A * big * (1 - 0.6 * g)) @ T(0, 0, -0.35); move(ank2.root, i, M(t0), M(t1), M(t)); ank2.root.scale = (F.A * big * (1 - 0.6 * g),) * 3
        drop("dot"); drop("line"); drop("arope")
        if 0.45 < t < (3.8 if C.window else 3.44):
            r0 = X - DIR * 0.0; n = np.linspace(0, 1, 60); L = (0.95 - 0.30 * up(t, 1.7, 2.2)) * big; w = np.minimum(n * 4, 1); W_ = 9 * (t if C.window else 1.5 * ts); f = np.array(X) + np.outer(0.14 * big + 0 * n, DIR) - np.outer(L * n, DIR) * 0.82 + np.outer(w * (0.10 + 0.07 * n) * np.sin(11 * n - W_) * big * (1 - 0.35 * up(t, 1.7, 2.2)), (0, 0, 1)) + np.outer(w * 0.11 * np.sin(8 * n - 0.8 * W_ + 1) * big, (DIR.y, -DIR.x, 0))
            rad = max(0.0042 * big, px(X, 1.6)) * (1 - 0.6 * g); ds = f @ np.array(DIR); gz = np.interp(ds, way.d, way.zg) - np.clip(ds, 0, None) ** 2 * 0 + 0.16 * big + 2 * rad; k_ = 0.05 * big; f[:, 2] = gz + k_ * np.log1p(np.exp(np.clip((f[:, 2] - gz) / k_, -30, 30))) if s < 330 else f[:, 2]      # never into the ground, softly
            if not C.window: f = np.array(X) + (f - np.array(X)) * (1 - up(t, 2.7, 3.45))        # the rope shrinks into the dot
            ar = K.rope(f, rad, "#f5b400", 10, "arope", 3); e_ = ar.parts[0]; e_.data.shade_smooth(); [ar.ball(rad * 1.02, e_.data.materials[0], T(*f[q]), 2, 0) for q in (0, -1)]; rr_ = bpy.data.objects["arope"]; move(rr_, i, T(*(way.at(along(t0)) - X)), T(*(way.at(along(t1)) - X)), Matrix())
        if g > 0: kk = K.Kit("dot", T(*X)); kk.ball(px(X, C.DOT * g), dotm, None, 3, 0); move(kk.root, i, T(*way.at(along(t0))), T(*way.at(along(t1))), T(*X))
        w = up(t, 3.2, 4.4); C.path(ts, way, px)
        if w > 0 and C.window:
            n = np.linspace(math.log(6.0), math.log(s), 90); far = list(np.arange(math.log(6.0), math.log(min(s, 600)), 0.10)); dd = [math.exp(v) for v in far] + ([v for v in np.linspace(600, s, max(int((s - 600) / 55), 2))] if s > 600 else []) + [s]; pts = [way.at(v) for v in dd]; kk = K.Kit("line"); kk.tube(pts, [max(px(p, 2.1 * w) , 1e-4) if (p - P).dot(fwd) > 0 else 1e-4 for p in pts], org, 6)
        for n_ in ("line", "dot"):
            for q_ in (bpy.data.objects[n_].children if n_ in bpy.data.objects else ()): q_.visible_shadow = False
        for l_, v_ in ((win, (0.55, -0.35, -1.0)), (win2, (-0.8, 0.5, -0.8)), (fill, (0.95, -0.05, -0.55))): l_.rotation_quaternion = (q @ Vector(v_)).to_track_quat("-Z", "Y")
        fill.data.energy = 0.30 * up(t, 3.6, 5.6)
        # the Earth keeps its size; at the end it stands small beside the Moon
        v = up(t, 3.4, 5.6); want = (fwd + right * ((0.115 - 0.5) * 36 / l) + upw * ((0.5 - 0.205) * 20.25 / l)).normalized(); d = ed.slerp(want, v); r = 90000.0 if t > 0.55 else er; earth.location = (P if t > 0.55 else Vector((0, 0, 0))) + d * r; earth.scale = (r / er * (1 - 0.35 * v),) * 3
        # round window with the anchor in it, outside the ball beside the dot
        z = up(t, 6.3, 6.9, pop) if C.window else 0.0; rim.root.animation_data_clear(); rim.root.scale = (1e-6,) * 3; marks.clear();
        if z > 0.01:
            y = np.array([0.835, 0.29]); near = 1.5; wd = 36 / l * near; p = P + fwd * near + right * ((y[0] - 0.5) * wd) + upw * ((0.5 - y[1]) * wd * 9 / 16); rr = 0.088 * wd * z; WM = lambda w: (lambda P_, q_, l_: Matrix.LocRotScale(P_ + q_ @ Vector(((y[0] - 0.5) * wd, (0.5 - y[1]) * wd * 9 / 16, -near)), q_, Vector((rr,) * 3)))(*w); move(rim.root, i, WM(ch.at(t0)), WM(ch.at(t1)), WM(now)); rim.root.scale = (rr,) * 3; lens.root.matrix_basis = T(0, 0, 0.55) @ R("X", 78) @ R("Y", 24) @ R("Z", 40) @ R("Y", 0) @ R("Z", 60 * t) @ S(1.35) @ T(0, 0, -0.40); marks["win"] = p
        marks["dot"] = X; c.data.clip_start = 0.01
        for q_ in s_near: q_.hide_render = t > 5.0                          # stones that are smaller than a point of the picture only cost time
    s_near = [bpy.data.objects[n] for n in ("rocks", "rocks2", "rocks3") if n in bpy.data.objects]; fr.marks = lambda i: dict(marks); return fr


def A_seen(P, q, l, X):
    """place in the picture without asking the camera"""
    v = q.inverted() @ (Vector(X) - P); return 0.5 + v.x / -v.z * l / 36, 0.5 - v.y / -v.z * l / 20.25
