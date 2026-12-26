"""mo3b_yank with its last timing: he pulls, it lets go, long slow motion with the scream, both shoot away (pictures 0 to 90 are the same as in film_moon2.py, which had the first timing and still holds mo4b_orbit).
Everything until the end of mo2 comes from film_moon.py: this file loads its own private copy of it (F) and gives that copy a new clock, new poses and a new flight from T = M3 on; the shots of film_moon.py stay as they are.
T = seconds since the beginning of mo1 as in film_moon.py; t = seconds since the beginning of mo3b."""
import math, importlib.util
from anim import *
import film
from film import shot
import timeline as TL, scenes as Q, worlds as WO
from scenes import G3

_keep = dict(film.SHOTS); _s = importlib.util.spec_from_file_location("film_moon_copy3", os.path.join(HERE, "film_moon.py")); F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F); film.SHOTS.clear(); film.SHOTS.update(_keep)
M3 = F.M3; REL = 3.80; Y = M3 + REL                                      # the fluke lets go
SNAP = 160 / 24; M4 = M3 + TL.SEC["mo3b_yank"]                                # the time snaps back
FAST = 1.35

# ------------------------------------------------------------------ the clock of the things
_x = np.arange(0, M4 + 14, 1 / 960); _d = _x - Y; _e = _x - M3 - SNAP
_k = path([(-1.0, 1.0), (-0.0001, 1.0), (0.0, 0.24), (0.17, 0.24), (0.36, 0.060), (1.24, 0.060), (1.66, 0.014), (99.0, 0.014)]); _r = np.array([_k(q)[0] for q in _d])      # at once almost still, so that one sees the rope go slack; slower still while he looks at us
_r = np.where(_e > 0, np.array([0.014 + (FAST - 0.014) * rush(q / 0.13) for q in _e]), _r); _r = np.where(_e > 0.75, np.array([FAST + (1 - FAST) * soft((q - 0.75) / 0.4) for q in _e]), _r)
F._x, F._w, F.YANK, F.SLOW_END = _x, np.r_[0, np.cumsum((_r[1:] + _r[:-1]) / 2 / 960)], Y, M3 + SNAP; W = F.W; Q1 = W(M3 + SNAP) - Y
U = 2.4; F.U, F.V_ANCHOR, F.LIFT, F.LET_GO = U, 3 * U, 3.55, Y + 0.74; RISE = 1.10        # he 2.4 m/s one way, the three times lighter anchor 7.2 m/s the other way


def noise(i, k): return math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1.0 * 2 - 1                      # chance that depends on the picture only
def strain(T_): t = T_ - M3; return up(t, 1.95, 2.5) * (0.55 + 0.45 * up(t, 2.5, 3.4)) if t < REL else 0.0
def tremble(T_): t = T_ - M3; return strain(T_) * (1 - up(t, REL - 0.34, REL - 0.27))                  # a quarter of a second of nothing before it lets go


# ------------------------------------------------------------------ the rover tips forward while he pulls and rocks when he is gone
AXF, AXR = -0.568, -0.928                                             # where the front and the back wheels touch the ground
def tilt(T_):
    """degrees, + = nose down"""
    if T_ <= Y: return 3.4 * strain(T_) ** 1.5 * (1 + 0.10 * math.sin(T_ * 47) * (tremble(T_) > 0.01))
    q = W(T_) - Y; a = 3.4 * (1 - q / 0.10) if q < 0.10 else -7.5 * math.exp(-1.5 * (q - 0.10)) * math.sin(2 * math.pi * (q - 0.10) / 1.15); u = up(T_, M3 + 7.0, M3 + 7.75); return a * (1 - u) + REST(T_) * u
def REST(T_): q = 2.2739 + T_ - M4; return -7.5 * math.exp(-1.5 * (q - 0.10)) * math.sin(2 * math.pi * (q - 0.10) / 1.15)      # how film_moon2.py lets it rock at that time
def rock(T_): a = tilt(T_); x = AXF if a > 0 else AXR; return T(x, 0, 0) @ R("Y", a) @ T(-x, 0, 0)


# ------------------------------------------------------------------ the man
_root = F.root
def root(T_):
    if T_ <= Y: return rock(T_) @ _root(T_) if T_ > M3 else _root(T_)
    q = W(T_) - Y; b = max(q - Q1, 0.0); c = Vector((F.FRONT[0], F.FRONT[1], F.DECK + 0.75 * G3)) + Vector((U * q, 0.10 * q - 13.0 * b * b, RISE * q - F.G * q * q / 2))
    v = up(T_, M3 + 5.1, M3 + SNAP); g = math.sin(2 * math.pi * 0.55 * (T_ - M3 - 5.1)) * up(T_, M3 + 5.1, M3 + 5.7) * (1 - min(b / 0.05, 1)); return T(*c) @ R("Z", 5 * v + 3 * g) @ R("X", 9 * v) @ R("Z", -8 - 40 * soft(q / 0.13) - 72 * soft(b / 0.26)) @ R("Y", (26 * (1 - math.exp(-q / 0.05)) + 60 * q) * (1 - 0.8 * soft(b / 0.2))) @ T(0, 0, 0) @ R("X", -14 * soft(q / 0.15) - 620 * b) @ S(G3) @ T(0, 0, -0.75)
F.root = root
_b = F.BODY(M3 + 0.3); _a = F.ARMS(M3 + 0.3); _f = F.FACE(M3 + 0.3); k_ = lambda t: M3 + t
_old = lambda tr: [(a, p, f) for a, p, f in tr.k if a <= M3 + 0.01]
BODY = Keys([(k_(0.45), {}), (k_(0.66), dict(lean=(0, 2, 0), hip=(0, 0, 0.46))), (k_(0.80), dict(fR=(0.02, -0.16, 0.07), hip=(0, 0.02, 0.47))), (k_(0.98), dict(fR=(0.12, -0.16, -0.015), toe=(0, 12), hip=(0, 0, 0.44)), rush), (k_(1.14), dict(fL=(0.10, 0.15, 0.07), hip=(0.02, -0.01, 0.45))), (k_(1.28), dict(fL=(0.13, 0.16, -0.015), toe=(12, 12), hip=(0.01, 0, 0.42)), rush),
             (k_(1.40), {}), (k_(1.74), dict(lean=(0, 30, 0), hip=(-0.03, 0, 0.38), kL=(1, 0.45, 0), kR=(1, -0.45, 0))), (k_(1.84), {}), (k_(2.10), dict(lean=(0, -14, 0), hip=(-0.13, 0, 0.42)), pop), (k_(2.62), dict(lean=(0, -22, 5), hip=(-0.16, 0.01, 0.40))), (k_(2.80), dict(lean=(0, -18, -4), hip=(-0.16, 0, 0.42))), (k_(3.20), dict(lean=(0, -28, 3), hip=(-0.19, 0, 0.37))), (k_(REL), dict(lean=(0, -33, 0), hip=(-0.22, 0, 0.35)), rush),
             (k_(REL + 0.30), dict(lean=(0, 16, 0), hip=(0, 0, 0.50), fL=(-0.06, 0.18, 0.06), fR=(0.04, -0.17, 0.02), toe=(40, 30)), brake), (k_(4.7), dict(lean=(0, 8, 0), fL=(-0.22, 0.25, 0.05), fR=(0.14, -0.21, 0.15), toe=(35, 20))), (k_(SNAP), dict(lean=(6, -10, 0), fL=(0.12, 0.26, 0.18), fR=(-0.20, -0.26, 0.05), toe=(15, 40)))], _b)
ARMS = Keys([(k_(1.40), {}), (k_(1.74), dict(L=(0.44, 0.07, 0.60), R=(0.53, -0.07, 0.62), eL=(-0.2, 1, -0.2), eR=(-0.2, -1, -0.2))), (k_(1.84), {}), (k_(2.10), dict(L=(0.17, 0.09, 0.80), R=(0.27, -0.09, 0.82), eL=(-0.6, 1, 0), eR=(-0.6, -1, 0)), pop), (k_(2.62), dict(L=(0.12, 0.09, 0.80), R=(0.22, -0.09, 0.82))), (k_(2.76), dict(L=(0.02, 0.09, 0.80), R=(0.12, -0.09, 0.82)), rush), (k_(REL), dict(L=(-0.07, 0.10, 0.78), R=(0.03, -0.10, 0.80)), rush),
             (k_(REL + 0.22), dict(L=(0.47, 0.12, 0.98), R=(0.51, -0.12, 0.98)), brake), (F.LET_GO, dict(L=(0.45, 0.17, 1.02), R=(0.43, -0.19, 1.02))), (F.LET_GO + 0.28, dict(L=(0.30, 0.54, 1.16), R=(0.14, -0.57, 1.14), eL=(0, 1, -0.3), eR=(0, -1, -0.3)), pop), (k_(5.08), {}), (k_(5.40), dict(L=(0.18, 0.60, 1.10), R=(-0.10, -0.52, 0.60))), (k_(SNAP), dict(L=(0.12, 0.62, 1.12), R=(-0.04, -0.60, 0.62)))], _a)
FACE = Keys([(k_(0.40), {}), (k_(0.60), dict(lid=0.30, low=0.20, brow=-26)), (k_(1.50), {}), (k_(1.74), dict(mouth=0.35, lid=0.15)), (k_(2.10), dict(lid=0.42, low=0.38, brow=-32, mouth=0.10)), (k_(2.62), dict(lid=0.62, low=0.45)), (k_(3.20), dict(lid=0.80, low=0.50, mouth=0.28)), (k_(REL - 0.34), dict(lid=0.92, low=0.55, mouth=0.42)), (k_(REL - 0.20), dict(lid=0.12, low=0.15, mouth=0.05, brow=16, browz=0.03, wide=0.5), pop), (k_(REL), {}), (k_(REL + 0.14), dict(lid=0.0, low=0.0, mouth=0.35, wide=1.5, brow=28, browz=0.06), pop), (k_(REL + 0.9), dict(mouth=0.22)), (k_(4.96), {}), (k_(5.30), dict(mouth=1.0, wide=1.3, brow=34)), (k_(SNAP), {})], _f)
class Joined:
    """the old track until M3, then the new one"""
    def __init__(s, old, new): s.old, s.new, s.k = old, new, old.k
    def __call__(s, T_): return s.old(T_) if T_ <= M3 + 0.3 else s.new(T_)
F.BODY, F.ARMS, F.FACE = Joined(F.BODY, BODY), Joined(F.ARMS, ARMS), Joined(F.FACE, FACE)
F.BLINKS = tuple(q for q in F.BLINKS if q < M3) + (k_(0.56), k_(1.45)); F.LOOK[:] = [q for q in F.LOOK if q[0] <= M3] + [(k_(0.62), F._pt(0.9, F.LANE, 0.10)), (k_(0.82), F._pt(-0.40, -0.05, 0.10)), (k_(1.32), lambda T_: AN().at(T_).to_translation()), (k_(4.97), lambda T_: Vector(CW2(T_)[:3]))]


def shiver(T_):
    """he trembles with effort; before that the head as in film_moon.py"""
    s = tremble(T_); i = round(T_ * FPS * 2) / 2; j = _shake(T_) if T_ <= M3 else (0, 0, 0); return (j[0] + 3.4 * s * noise(i, 1), j[1] + 2.6 * s * noise(i, 2) - 10 * strain(T_), j[2] + 2.4 * s * noise(i, 3))
_shake = F.SHAKE; F.SHAKE = shiver; _pose = F.pose


def sees(T_, back=4.60):
    """1 = in the slow motion he looks with both pupils half at us, half at the anchor, and no bright strip of the visor lies over his eyes. Until the anchor lets go and from picture 119 on 0"""
    return up(T_, Y + 0.01, Y + 0.13) * (1 - up(T_, M3 + back, M3 + 4.95)) if T_ > Y else 0.0


def gaze(p, T_):
    w = sees(T_)
    if not w: return
    H = root(T_) @ T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]) @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0]); I = H.inverted(); e = Vector((0.186, 0, 0.332))
    us, an = ((I @ Vector(q) - e).normalized() for q in (tuple(CW2(T_)[:3]), AN().at(T_).to_translation())); p["gaze"] = tuple(Vector(p["gaze"]).lerp((us * US + an * (1 - US)).normalized(), w).normalized())
US = 0.55                                                             # share of the direction to the camera, the rest to the anchor: so the nose does not cover the far pupil


def pose(T_, arms=True, quick=False):
    p = _pose(T_, arms, quick); s = tremble(T_)
    if not quick: gaze(p, T_)
    p["sockets"] = up(T_, Y, Y + 0.13) if T_ > Y else 0.0             # wide open eyes stay whole and round (toon.sockets): comes with the jerk (picture 92 to 94) and stays until he is out of the picture
    w = up(T_, M3 + 5.0, M3 + 5.6)
    if w:                                                             # paddles slowly as if there were water
        a = 2 * math.pi * 0.85 * (T_ - M3 - 5.0); g = lambda k, x, y, z, ph: p.__setitem__(k, tuple(Vector(p[k]) + w * Vector((x * math.cos(a + ph), y * math.sin(a + ph), z * math.sin(a + ph))))); g("L", 0.10, 0.02, 0.13, 0.0); g("R", 0.09, 0.02, 0.10, math.pi); g("fL", 0.13, 0.0, 0.05, 2.0); g("fR", 0.13, 0.0, 0.05, 2.0 + math.pi); p["mouth"] = p["mouth"] - w * 0.05 * (0.5 + 0.5 * math.sin(T_ * 23))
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
        h = hashlib.md5(b"".join(open(os.path.join(HERE, q), "rb").read() for q in ("film_moon.py", "film_moon3.py"))).hexdigest()[:12]; f = os.path.join(film.FR, "moon_rope3_%s.npy" % h); s.T0, s.fps = 7.6, FPS * 4
        if os.path.exists(f): s.P = np.load(f); return
        s.work(F.coil(), 7.6, M4 - 0.9, AN(), floor, 0.0052, 0.10, 0.75); os.makedirs(film.FR, exist_ok=True); t = f"{f}.{os.getpid()}.npy"; np.save(t, s.P); os.replace(t, f)
    def work(s, start, T0, T1, anchor, floor, r, stiff, grip):
        p = np.array(start, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.linspace(0, q[-1], F.NODES); p = np.stack([np.interp(w, q, p[:, c]) for c in range(3)], 1); s.T0, s.fps = T0, FPS * 4; s.P = [p.copy()]; n = F.NODES; v = np.zeros_like(p); L = F.SEG; G_ = np.array([0, 0, -F.G]); off = {}; kicked = loose = False; rng = np.random.default_rng(4); fr = np.arange(n) / (n - 1)
        for i in range(int(round((T1 - T0) * s.fps))):
            a, b = T0 + i / s.fps, T0 + (i + 1) / s.fps; wa, wb = W(a), W(b); sub = max(2, int(math.ceil((wb - wa) * 420)))
            for j in range(sub):
                t = a + (b - a) * (j + 1) / sub; dt = (wb - wa) / sub
                pin = {0: np.array(anchor.ring(t))}
                for g, (k, g0, g1, m) in enumerate(anchor.grips):
                    if g0 <= t < g1:
                        h = np.array(F.hand(k, t))
                        if g not in off: off[g] = p[m] - h
                        pin[m] = h + off[g] * (1 - soft((t - g0) / 0.12))
                if t > F.YANK and not kicked:                            # the jerk goes through the whole rope: every bit gets the speed of its place between the two, and a bit of disorder
                    kicked = True; h0 = max(m for k, g0, g1, m in anchor.grips if g0 <= t < g1); u = np.clip(np.arange(n) / h0, 0, 1)[:, None]; wob = sum(np.outer(np.sin(2 * math.pi * c * fr + rng.uniform(0, 6.28)), rng.normal(0, 1, 3) * [0.25, 0.5, 0.9]) for c in (2.0, 3.1, 4.7, 6.3)); free = np.array([-F.V_ANCHOR, -0.1, F.LIFT]) * (1 - u) + np.array([-0.70 * F.V_ANCHOR, -0.55, 0.75]) * u + 0.45 * wob; free[h0 + 1:] += np.array([-0.6, -0.1, 0.55]) * np.linspace(0, 1, n - h0 - 1)[:, None]; near = np.minimum(np.arange(n), np.abs(h0 - np.arange(n))) / (h0 / 2); near[h0 + 1:] = 0.9 + 1.7 * np.linspace(0, 1, n - h0 - 1); got = np.zeros(n, bool)
                if kicked and not got.all():                                 # the slack begins at his hand and at the ring and runs to the middle
                    new = ~got & (near <= (W(t) - Y) / 0.022); v[new] = free[new]; got |= new
                if t >= F.LET_GO and not loose: loose = True; k = slice(max(h0 - 30, 0), n); e_ = np.arange(n)[k] <= h0; v[k][e_] = 0.25 * v[k][e_] + 0.75 * free[k][e_]           # his fingers open, the rope goes on after the anchor
                v += G_ * dt; o = p; p = p + v * dt; w = np.ones(n)
                for k, q in pin.items(): p[k] = q; w[k] = 0
                for it in range(30):
                    for c in (0, 1):
                        d = p[c + 1::2] - p[c:-1:2]; m = len(d); x, y = w[c:-1:2][:m], w[c + 1::2][:m]; l = np.linalg.norm(d, axis=1); e = (np.where(l > L, 1.0, 0.5 * (1 - up(t, F.REL - 0.3, F.REL + 0.2))) * (l - L) / np.maximum(l, 1e-9) / np.maximum(x + y, 1e-9))[:, None] * d; p[c:-1:2][:m] += e * x[:, None]; p[c + 1::2][:m] -= e * y[:, None]
                bd = (p[:-2] + p[2:]) / 2 - p[1:-1]; p[1:-1] += stiff * min((dt * 288) ** 2, 1.5) * bd * w[1:-1, None]
                if t > F.YANK:                                           # it goes round him, not through him
                    M = root(t)
                    for z_, r_ in ((0.16, 0.075), (0.42, 0.105), (0.72, 0.118), (1.05, 0.095), (1.30, 0.128)): c = np.array(M @ Vector((0.0, 0, z_))); d = p - c; l = np.linalg.norm(d, axis=1); q = (l < r_) & (w > 0); d[q, 1] -= 0.02; l = np.linalg.norm(d, axis=1); p[q] = c + d[q] / l[q, None] * r_
                deck = (p[:, 0] > -1.004) & (p[:, 0] < F.EDGE + 0.004) & (np.abs(p[:, 1]) < 0.158) & (np.maximum(p[:, 2], o[:, 2]) > F.DECK - 0.012); z = np.where(deck, F.DECK, floor(p[:, 0], p[:, 1])) + r; low = p[:, 2] < z; p[low, 2] = z[low]; o = o.copy(); o[low, :2] += grip * (p[low, :2] - o[low, :2]); v = (p - o) / dt; m = np.linalg.norm(v, axis=1); v *= np.minimum(1, 14 / np.maximum(m, 1e-9))[:, None]
                if t < F.YANK: v *= max(0, 1 - (1.6 if F.REL < t < F.STROKES[0][0] else 5.0) * dt)
            s.P.append(p.copy())
        s.P = np.array(s.P)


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
    def draw(s, w0, w, w1, seen=None, most=None):
        drop(s.name); a = w - s.t; on = a >= 0
        if not on.any(): return
        g = lambda q: s._free(np.minimum(np.maximum(q - s.t, 0), s.end))[on]; x, d = g(w), (g(w1) - g(w0)) / 2; ro = s.rot[on]; rnd = np.stack([np.cos(ro[:, 0]) * np.sin(ro[:, 1]), np.sin(ro[:, 0]) * np.sin(ro[:, 1]), np.cos(ro[:, 1])], 1); z = s.z[on] * (1 if s.melt is None else np.clip(1 - (a[on] - s.melt[0]) / s.melt[1], 0, 1)) * (1 if seen is None else seen(x)); ok = z > 1e-6; x, d, z, rnd = x[ok], d[ok], z[ok], rnd[ok]; m = len(x)
        if not m: return
        if most: q_ = np.linalg.norm(d, axis=1); d = d * np.minimum(1, most / np.maximum(q_, 1e-9))[:, None]
        l = np.linalg.norm(d, axis=1); w_ = np.clip(l / (2 * z), 0, 1)[:, None]; u = d / np.maximum(l, 1e-9)[:, None] * w_ + rnd * (1 - w_); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; h = np.where(np.abs(u[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]]); p = np.cross(u, h); p /= np.linalg.norm(p, axis=1)[:, None]; q = np.cross(u, p); thin = np.clip(1.25 - l / 0.05, 0.45, 1.0) * z; ln = l + 0.85 * z
        V = np.stack([x + u * ln[:, None], x - u * ln[:, None], x + p * thin[:, None], x - p * thin[:, None], x + q * thin[:, None], x - q * thin[:, None]], 1); T3 = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); k = K.Kit(s.name); k.add(V.reshape(-1, 3), (T3[None] + 6 * np.arange(m)[:, None, None]).reshape(-1, 3), s.m)


# ------------------------------------------------------------------ camera
HOME = ((0.16, -2.25, 0.66), (0.10, 0, 0.40), 30)                          # the empty picture at the end of mo3b
_c = [(1.60, (0.00, -1.72, 0.43), (0.02, 0, 0.34), 34), (2.10, (-0.02, -1.66, 0.42), (-0.02, 0, 0.34), 34), (REL - 0.05, (-0.06, -1.42, 0.42), (-0.08, 0, 0.34), 34), (REL + 0.80, (-0.24, -1.00, 0.50), (-0.33, 0, 0.47), 34), (5.25, (-0.21, -0.96, 0.56), (-0.28, 0, 0.54), 34), (SNAP, (-0.17, -0.74, 0.59), (-0.215, 0, 0.565), 34),
      (SNAP + 0.30, (0.16, -2.32, 0.70), (0.13, 0, 0.55), 27), (SNAP + 0.75, (0.16, -2.22, 0.66), (0.11, 0, 0.42), 30), (7.86, *HOME), (20.0, *HOME)]
_new = path([(M3 - 1, (0.0), *(-1.72, 0.43), *(0.02, 0, 0.34), 34)] + [(M3 + a, *p, *q, l) for a, p, q, l in _c]); _oldw = path([(k[0], *k[1], *k[2], k[3]) for k in F.CAM])
_before = path([(M3 - 1, 0.0, -1.72, 0.43, 0.02, 0, 0.34, 34)] + [(M3 + a, *p, *q, l) for a, p, q, l in [*_c[:3], (4.75, (-0.24, -1.00, 0.50), (-0.33, 0, 0.47), 34), (9.0, (-0.24, -1.00, 0.50), (-0.33, 0, 0.47), 34)]])      # exactly the way of the finished pictures 0 to 90
_after = _new
def _new(T_): u = up(T_, M3 + 3.77, M3 + 4.35); return _before(T_) * (1 - u) + _after(T_) * u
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
    return up(T_, M3 + 4.05, M3 + 5.0)


_glass = []; _strip = {}
def clear_glass(T_):
    if not _glass: _glass.extend((n, i, n.inputs[i].default_value) for n in K._m["visor"].node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY_ADD" for i in (1, 2))
    u = scream(T_); m = K._m.get("shine")
    if m:
        for n in m.node_tree.nodes:
            if n.type == "MIX_SHADER": n.inputs[0].default_value = _strip.setdefault(n.name, n.inputs[0].default_value) * (1 - sees(T_, 4.76))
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
def over_edge(P, T_, an):
    """the loose end of the drawn rope hangs over the front of the rover, not through it (as in film_moon.beside; the rover rocks here). The worked-out rope stays as it is"""
    u = up(T_, M3 + 2.02, M3 + 2.20) * (1 - up(T_, M3 + 3.86, M3 + 3.94)); m = max([g[3] for g in an.grips if g[1] <= T_ < g[2]] or [999])
    if not u: return P
    A = np.array(rock(T_)); I = np.linalg.inv(A); q = P @ I[:3, :3].T + I[:3, 3]; k = (np.arange(len(P)) > m + 3) & (np.abs(q[:, 1]) < 0.165) & (q[:, 2] < 0.132); x = np.maximum(q[:, 0], np.interp(q[:, 2], *zip(*F.NOSE)) + 0.009); q[:, 0] = np.where(k, q[:, 0] + u * (x - q[:, 0]), q[:, 0]); Q = P.copy(); Q[k] = (q @ A[:3, :3].T + A[:3, 3])[k]; return Q


def slides_up(P, T_, an):
    """right after over_edge (pictures 97 to 105): the worked-out end would come up through the deck. The drawn one goes from the last point that is clear of the rover back to its front edge, over the lip and down, and gets shorter until its end has slid up over the edge and lies on the deck"""
    i = (T_ - M3) * FPS
    if not 96.4 < i < 105.4: return P
    m = 47 + 4; A = np.array(rock(T_)); I = np.linalg.inv(A); q = P @ I[:3, :3].T + I[:3, 3]; low = np.where(q[m:, 2] < 0.1355)[0]
    if not len(low): return P
    f = m + low[0]; q[:, 0] += 0.045 * (1 - up(i, 97.0, 98.8)) * np.exp(-((np.arange(len(q)) - f) / 4.0) ** 2); P = q @ A[:3, :3].T + A[:3, 3]      # 97 and 98: it touches the edge first, no sudden corner on the deck
    a, b = q[f - 1], q[f]; c = a + (b - a) * np.clip((a[2] - 0.137) / max(a[2] - b[2], 1e-6), 0, 1); y = c[1]      # where it reaches the height of the deck
    way_ = [c] + ([np.array((-0.500, 0.5 * y + 0.034, 0.139))] if c[0] < -0.505 else []) + [np.array(v) for v in ((-0.456, 0.057, 0.119), (-0.455, 0.057, 0.090), (-0.470, 0.057, 0.050), (-0.459, 0.058, 0.011))]; way_ = np.array(way_)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way_, axis=0), axis=1))]; L = max(l[-1] * (1 - up(i, 97.6, 105.0, lin)), 0.006); g = np.linspace(0, L, len(q) - f + 1)[1:]
    q[f:] = np.stack([np.interp(g, l, way_[:, j]) for j in range(3)], 1); Q = P.copy(); Q[f:] = (q @ A[:3, :3].T + A[:3, 3])[f:]; return Q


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
        if i == 160: T_ -= 0.011                                   # one sharp moment just before the snap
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
            P = lambda q: slides_up(over_edge(s.rope.at(q), q, s.an), q, s.an); b, a0, a1 = P(T_), P(T_ - h), P(T_ + h); g = tremble(T_)
            if g > 0.05: n = np.arange(len(b)); hk = max(k for _, g0, g1, k in s.an.grips if g0 <= T_ < g1); w = (np.sin(np.pi * np.clip(n / hk, 0, 1)) * (n < hk) * 0.0065 * g)[:, None] * np.array([[0, 0.5, 1.0]]); a0, a1 = a0 - w, a1 + w
            if 107.5 < i < 110.5: b, a0, a1 = b[:102], a0[:102], a1[:102]        # the last two points would stand up at the lower edge; the rest lies flat and sinks out of the picture
            if 110.5 < i < 160.5:                                 # the loose end leaves the picture below: nothing of it may stand up into the picture again
                p_, q_, l_ = s.eye.at(T_); h0 = [k for _, g0, g1, k in s.an.grips if g1 == F.LET_GO][-1]; v_ = np.array([q_.inverted() @ (Vector(x) - p_) for x in b]); y_ = 0.5 - v_[:, 1] / np.minimum(v_[:, 2], -1e-3) * -1 * l_ / 20.25; out = np.where((np.arange(len(b)) > min(h0, len(b) - 5)) & (y_ > 1.03))[0]
                if len(out): b, a0, a1 = b[:out[0] + 1], a0[:out[0] + 1], a1[:out[0] + 1]
            F.cord2("rope", b, i, a0, a1)
        s.gr.set((s.an.x_land, float(s.an.at(min(T_, Y - 1e-4)).to_translation().x), 1.0) if T_ < Y else s.an.end)
        if camera: s.eye.set(i, s.eye.at(T_), s.eye.at(T_ - h), s.eye.at(T_ + h), FOCUS(t), 9.0 if t < REL else 11.0)
        for g in s.D: g.set(W(T_)) if T_ < Y + 0.2 else drop(g.name)
        c = tuple(s.eye.c.location); see = (lambda x: s.sky.low(c, x)) if t > REL + 0.3 else None
        fade = 1 - up(t, 7.1, 7.8)
        def seen(x):
            k = np.full(len(x), fade) if see is None else see(x) * fade
            return k if t < SNAP - 0.05 else k * np.clip((x[:, 0] + 0.36) / 0.20, 0, 1) * 0.72
        for g in s.S: g.draw(W(T_ - h), W(T_), W(T_ + h), seen, 0.004 if t > SNAP else None)


@shot("mo3b_yank", spp=16, noise=0.05, quick=[(91, 95, 12), (161, 163, 16), (164, 169, 24), (170, 174, 6)])
def mo3b_yank(o):
    k = Take(); return lambda i: k.set(i, M3 + i / FPS)
