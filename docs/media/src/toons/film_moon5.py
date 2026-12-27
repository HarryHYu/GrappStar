"""mo3c_yank (fourth version, SHOTLIST4.md): he pulls and the anchor only slides, he pulls harder and it slides again, he is annoyed, leans far forward, charges up and yanks; then the two fly apart, the anchor to the left, he to the right, everything exactly from the side.
First picture = first picture of mo3b_yank, last picture = last picture of mo3b_yank. As film_moon3.py it loads its own private copy of film_moon.py (F) and gives it a new clock, new poses and new flights from T = M3 on.
T = seconds since the beginning of mo1 as in film_moon.py; t = T - M3 = seconds of this shot; q = W(T) - Y = seconds since the anchor is out, as the things feel it (slow motion)."""
import math, importlib.util
from anim import *
import film
from film import shot
import timeline as TL, scenes as Q, worlds as WO
from scenes import G3
import film_moon3 as N
from mathutils import Quaternion as Quat

_keep = dict(film.SHOTS); _s = importlib.util.spec_from_file_location("film_moon_copy5", os.path.join(HERE, "film_moon.py")); F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F); film.SHOTS.clear(); film.SHOTS.update(_keep)
M3 = F.M3; SEC = TL.SEC["mo3c_yank"]; M4 = M3 + SEC; k_ = lambda t: M3 + t
S1, S2 = (1.05, 0.62), (1.70, 0.66); S3, S4 = (2.84, 0.52), (3.40, 0.62)      # the four strokes: (second, how long)
CHARGE, GO, REL = 5.0, 7.20, 7.46; Y = M3 + REL                                # he begins to charge up, throws himself back, the anchor is out of the ground
OPEN = 0.108                                                         # q at which his fingers open

# ------------------------------------------------------------------ the clock of the things: one short slow motion while they pass each other
_x = np.arange(0, M4 + 2, 1 / 960); _rate = path([(-1.0, 1.0), (0.0, 1.0), (0.028, 0.9), (0.075, 0.098), (0.96, 0.098), (1.09, 1.15), (1.9, 1.0), (99.0, 1.0)]); _r = np.array([_rate(q)[0] for q in _x - Y])
F._x, F._w, F.YANK, F.SLOW_END = _x, np.r_[0, np.cumsum((_r[1:] + _r[:-1]) / 2 / 960)], Y, M3 + 8.4; W = F.W; F.LET_GO = float(_x[np.searchsorted(F._w, W(Y) + OPEN)])
def qq(T_): return W(T_) - Y if T_ > Y else 0.0
noise = N.noise


def strain(T_): t = T_ - M3; return up(t, 5.55, 7.0) * (1 - up(t, REL, REL + 0.05))
def tremble(T_): t = T_ - M3; return up(t, 5.6, 6.95) ** 1.3 * (1 - up(t, 7.02, 7.08))      # an eighth of a second of nothing before it goes off


# ------------------------------------------------------------------ the rover: trembles with him, is kicked, rocks and comes to rest as in mo3b
def tilt(T_):
    """degrees, + = nose down"""
    t = T_ - M3; pull = 0.5 * sum(math.sin(math.pi * lin((t - a) / (l * 1.25))) for a, l in (S1, S2)) + 0.9 * sum(math.sin(math.pi * lin((t - a) / (l * 1.25))) for a, l in (S3, S4)); a = pull + 2.2 * strain(T_) + 0.38 * tremble(T_) * math.sin(T_ * 61)
    if t < REL: return a + 2.6 * up(t, GO, REL, rush)
    b = t - REL; u = up(t, 9.5, 10.7); return ((4.8 * math.exp(-1.15 * b) * math.cos(2 * math.pi * b / 1.15)) if b > 0 else 0) * (1 - u) + N.REST(T_ - SEC + 8.0) * u
def rock(T_): a = tilt(T_); x = N.AXF if a > 0 else N.AXR; return T(x, 0, 0) @ R("Y", a) @ T(-x, 0, 0)


# ------------------------------------------------------------------ the man: his place
_root = F.root; U, RISE = 2.1, 1.0; BACK, HOP_ = -0.055, 0.105                # his speed to the right and upwards; the jump backwards with which he throws himself into the rope
def root(T_):
    if T_ <= M3: return _root(T_)
    t = T_ - M3; u = up(t, GO + 0.03, REL, rush); prof = up(t, 5.0, 5.5)                 # in the end he stands exactly in profile
    if T_ <= Y: return rock(T_) @ T(F.FRONT[0] + BACK * u, F.FRONT[1], F.DECK + HOP_ * u) @ R("Z", -8 * (1 - prof)) @ S(G3)
    q = qq(T_); c = Vector((F.FRONT[0] + BACK + U * q, F.FRONT[1], F.DECK + 0.75 * G3 + HOP_ + RISE * q - F.G * q * q / 2)); b = max(q - 0.125, 0.0); turn = 78 * (1 - math.exp(-q / 0.040)) + 60 * q + 560 * b * b / (b + 0.06); return T(*c) @ R("Y", turn) @ S(G3) @ T(0, 0, -0.75)
F.root = root

# ------------------------------------------------------------------ his body
_b, _a, _f = F.BODY(M3 + 0.3), F.ARMS(M3 + 0.3), F.FACE(M3 + 0.3)
def stroke(s, side, n): t, l = s; return [(k_(t), dict(lean=(0, 10 + 5 * n, 10 * side), hip=(0.04, 0, 0.46 - 0.01 * n))), (k_(t + 0.80 * l), dict(lean=(0, -11 - 6 * n, -11 * side), hip=(-0.06 - 0.02 * n, 0, 0.44 - 0.015 * n)))]
BODY = Keys([(k_(0.35), {}), (k_(0.75), dict(lean=(0, 3, 0), hip=(0, 0, 0.47))), *stroke(S1, -1, 0), *stroke(S2, 1, 0), (k_(2.45), dict(lean=(0, 6, 0), hip=(0, 0, 0.485))), (k_(2.62), {}), *stroke(S3, -1, 1.6), *stroke(S4, 1, 2.0),
             (k_(4.22), dict(lean=(0, 5, 0), hip=(0, 0, 0.485))), (k_(4.42), dict(lean=(0, -3, 0), hip=(0, 0, 0.500))), (k_(4.62), dict(lean=(0, 8, 0), hip=(0, 0, 0.465))), (k_(CHARGE), {}),
             (k_(5.12), dict(fR=(-0.18, -0.17, 0.07), hip=(-0.03, 0.03, 0.47))), (k_(5.26), dict(fR=(-0.25, -0.18, 0.0), toe=(0, 0), hip=(-0.06, 0, 0.44), lean=(0, 12, 0)), rush), (k_(5.40), dict(fL=(0.09, 0.17, 0.07))), (k_(5.54), dict(fL=(0.12, 0.18, 0.0), hip=(-0.07, 0, 0.42), lean=(0, 20, 0)), rush),
             (k_(5.95), dict(lean=(0, 56, 0), hip=(-0.17, 0, 0.375), kL=(1, 0.40, 0), kR=(1, -0.40, 0)), pop), (k_(6.22), dict(lean=(0, 50, 0), hip=(-0.16, 0, 0.392))), (k_(6.40), dict(lean=(0, 62, 0), hip=(-0.18, 0, 0.350)), rush), (k_(6.62), dict(lean=(0, 56, 0), hip=(-0.17, 0, 0.368))), (k_(6.80), dict(lean=(0, 68, 0), hip=(-0.19, 0, 0.322)), rush), (k_(7.05), dict(lean=(0, 71, 0), hip=(-0.20, 0, 0.308))), (k_(GO), dict(lean=(0, 73, 0), hip=(-0.20, 0, 0.300))),
             (k_(7.35), dict(lean=(0, -8, 0), hip=(-0.26, 0, 0.47)), rush), (k_(REL), dict(lean=(0, -46, 0), hip=(-0.34, 0, 0.50), fL=(0.16, 0.16, 0.07), fR=(-0.20, -0.16, 0.0), toe=(-24, 10))), (Y + 0.10, dict(lean=(0, -4, 0), hip=(0, 0, 0.52), fL=(-0.05, 0.15, 0.02), fR=(-0.10, -0.15, 0.0), toe=(35, 40), kL=(1, 0.15, 0), kR=(1, -0.15, 0)), brake),
             (Y + 0.55, dict(lean=(0, 4, 0), fL=(-0.20, 0.17, 0.07), fR=(0.03, -0.17, 0.03), toe=(40, 30))), (Y + 0.95, dict(lean=(0, -3, 0), fL=(0.02, 0.18, 0.05), fR=(-0.20, -0.18, 0.09)))], _b)
ARMS = Keys([(k_(0.35), {}), (k_(0.95), dict(L=(0.30, 0.10, 0.70), R=(0.46, -0.07, 0.68), eL=(-0.3, 1, -0.2), eR=(-0.3, -1, -0.2))), (k_(4.10), {}), (k_(4.35), dict(L=(0.30, 0.14, 0.66), R=(0.38, -0.12, 0.62))), (k_(5.50), {}), (k_(5.92), dict(L=(0.40, 0.09, 0.27), R=(0.49, -0.09, 0.26), eL=(-0.2, 1, 0.5), eR=(-0.2, -1, 0.5))), (k_(6.40), dict(L=(0.40, 0.09, 0.25), R=(0.49, -0.09, 0.24))), (k_(6.80), dict(L=(0.41, 0.09, 0.22), R=(0.50, -0.09, 0.21))), (k_(GO), dict(L=(0.42, 0.09, 0.20), R=(0.51, -0.09, 0.19))),
             (k_(7.35), dict(L=(0.12, 0.10, 0.78), R=(0.22, -0.10, 0.78)), rush), (k_(REL), dict(L=(-0.34, 0.12, 0.98), R=(-0.24, -0.12, 1.02), eL=(-0.6, 1, 0), eR=(-0.6, -1, 0))), (Y + 0.08, dict(L=(0.50, 0.12, 1.06), R=(0.56, -0.12, 1.00)), brake), (F.LET_GO, dict(L=(0.52, 0.14, 1.04), R=(0.57, -0.14, 0.98))), (F.LET_GO + 0.20, dict(L=(0.46, 0.38, 1.10), R=(0.44, -0.44, 0.92), eL=(0, 1, -0.3), eR=(0, -1, -0.3)), pop)], _a)
FACE = Keys([(k_(0.40), {}), (k_(0.65), dict(lid=0.22, low=0.05, brow=-8)), (k_(1.10), dict(mouth=0.0)), (k_(1.60), dict(brow=-14, mouth=0.10)), (k_(2.25), {}), (k_(2.42), dict(lid=0.06, low=0.0, brow=16, browz=0.03, wide=0.4, mouth=0.06), pop), (k_(2.70), {}), (k_(2.86), dict(lid=0.25, low=0.15, brow=-24, browz=0.0, wide=0.0)), (k_(3.45), dict(lid=0.45, low=0.30, brow=-30, mouth=0.30)), (k_(4.00), {}),
             (k_(4.15), dict(lid=0.05, low=0.0, brow=8, browz=0.02, mouth=0.05, wide=0.3), pop), (k_(4.32), {}), (k_(4.52), dict(lid=0.48, low=0.34, brow=-34, browz=-0.012, mouth=0.0, wide=0.0)), (k_(5.4), {}), (k_(5.95), dict(lid=0.55, low=0.40, brow=-36, mouth=0.06)), (k_(6.45), dict(lid=0.78, low=0.52, mouth=0.16)), (k_(6.90), dict(lid=0.94, low=0.60, brow=-40, mouth=0.24)), (k_(7.03), {}), (k_(7.12), dict(lid=0.06, low=0.10, brow=-30, mouth=0.02, wide=0.5), pop), (k_(GO), {}),
             (k_(REL), dict(lid=0.10, low=0.2, brow=-38, mouth=1.0, wide=0.2)), (Y + 0.12, dict(lid=0.0, low=0.0, brow=26, browz=0.055, mouth=0.85, wide=1.35), pop), (Y + 0.60, dict(mouth=0.95)), (Y + 0.92, dict(mouth=1.0)), (Y + 1.08, dict(mouth=1.0, brow=34))], _f)
F.BODY, F.ARMS, F.FACE = (N.Joined(a, b) for a, b in ((F.BODY, BODY), (F.ARMS, ARMS), (F.FACE, FACE)))
def _LANE(T_): v = AN().at(T_).to_translation(); return Vector((v.x, -0.56, v.z))      # the anchor, but a little to our side of it: so that one can read his face
F.BLINKS = tuple(q for q in F.BLINKS if q < M3) + (k_(0.50), k_(2.60), k_(4.30)); F.LOOK[:] = [q for q in F.LOOK if q[0] <= M3] + [(k_(0.42), _LANE), (k_(4.46), lambda T_: Vector((-0.10, -1.30, 0.44))), (k_(5.14), _LANE)]
_shake = F.SHAKE


def shiver(T_):
    if T_ <= M3: return _shake(T_)
    s = tremble(T_); i = round(T_ * FPS * 2) / 2; t = T_ - M3; no = 19 * math.sin(2 * math.pi * lin((t - 4.58) / 0.52)) * math.sin(math.pi * lin((t - 4.58) / 0.52)) ** 0.5 if 4.58 < t < 5.10 else 0.0; return (3.2 * s * noise(i, 1), 2.4 * s * noise(i, 2), no + 2.2 * s * noise(i, 3))
F.SHAKE = shiver; _pose = F.pose


def keep_out(p):
    """a hand never sinks into his belly"""
    M = R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); B = T(*p["hip"]) @ M; I = B.inverted(); r0, k0 = 0.37, 0.06
    for k in ("L", "R"):
        c = I @ Vector(p[k]); r = math.hypot(c.x, c.y)
        if r < r0 + k0 and c.z < 0.50: r1 = max(r, r0) + max(k0 - abs(r - r0), 0) ** 2 / (4 * k0); u = Vector((c.x + 0.10 * lin((r0 + k0 - r) / 0.2), c.y, 0)).normalized() * r1; p[k] = tuple(B @ Vector((u.x, u.y, c.z)))


HAULS = ((S1, "R"), (S2, "L"), (S3, "R"), (S4, "L"))
def haul(k, t):
    """hand over hand: one hand pulls back, the other one goes forward above it. Gives the place and how much it counts"""
    sg = 1 if k == "L" else -1; f, bk = Vector((0.53, sg * 0.06, 0.66)), Vector((0.24, sg * 0.24, 0.72)); n = max([j for j, (s, _) in enumerate(HAULS) if t >= s[0]] or [0]); (a, l), who = HAULS[n]; u = lin((t - a) / l)
    if who == k: return f.lerp(bk, soft(u / 0.88))
    w = lin((u - 0.10) / 0.80); first = n in (0, 2); return (Vector((0.30, sg * 0.12, 0.70)) if first else bk).lerp(f, soft(w)) + Vector((0, sg * 0.03, 0.07)) * math.sin(math.pi * w)


def gaze(p, T_):
    """he looks at the anchor, and a little towards us, so that one sees the pupils from the side; in the flight more so"""
    a = up(T_, Y + 0.02, Y + 0.10) if T_ > Y else 0.0; t = T_ - M3; w = max(a, 0.85 * up(t, 0.55, 0.85) * (1 - up(t, 4.40, 4.50)), 0.85 * up(t, 5.16, 5.34))
    if not w: return
    H = root(T_) @ T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]) @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0]); I = H.inverted(); e = Vector((0.186, 0, 0.332)); us, an = ((I @ Vector(q) - e).normalized() for q in (tuple(CW2(T_)[:3]), AN().at(T_).to_translation())); p["gaze"] = tuple(Vector(p["gaze"]).lerp((us * (0.36 + 0.14 * a) + an * (0.62 - 0.30 * a) + Vector((0.30 * a, 0, 0))).normalized(), w).normalized())


def pose(T_, arms=True, quick=False):
    p = _pose(T_, arms, quick); t = T_ - M3
    if T_ <= M3: return p
    w = up(t, 0.95, 1.05) * (1 - up(t, 4.02, 4.40))
    if w:
        for k in ("L", "R"): p[k] = tuple(Vector(p[k]).lerp(haul(k, t), w))
    if t < REL: keep_out(p)
    s = tremble(T_)
    if s: i = round(T_ * FPS * 2) / 2; p["hip"] = tuple(Vector(p["hip"]) + Vector((0.006, 0.005, 0.007)) * s * noise(i, 5)); p["mouth"] = max(0.0, p["mouth"] + 0.08 * s * noise(i, 9)); p["L"], p["R"] = (tuple(Vector(p[k]) + Vector((0.004, 0.004, 0.006)) * s * noise(i, 6 + j)) for j, k in enumerate(("L", "R")))
    if T_ > Y:                                                            # flight: exactly in profile, the head only up and down
        a = up(T_, Y, Y + 0.08); p["head"] = (p["head"][0] * (1 - a), p["head"][1] * (1 - a) - 42 * a, p["head"][2] * (1 - a) - 25 * a); p["sockets"] = a; b = max(qq(T_) - 0.125, 0)
        if b > 0:                                                         # arms and legs fly about
            w = min(b / 0.08, 1); g = lambda n, c: c * w * math.sin(b * (17 + 4 * n) + n * 2.1)
            for n, k in enumerate(("L", "R")): sg = 1 if k == "L" else -1; p[k] = tuple(Vector(p[k]).lerp(Vector((0.16 + g(n, 0.34), sg * 0.46, 1.02 + g(n + 4, 0.30))), w))
            for n, k in enumerate(("fL", "fR")): sg = 1 if k == "fL" else -1; p[k] = tuple(Vector(p[k]).lerp(Vector((g(n + 1, 0.32), sg * 0.20, 0.08 + abs(g(n + 3, 0.14)))), w))
        if not quick: gaze(p, T_)
    return p
F.pose = pose; F.hand.__globals__["pose"] = pose


# ------------------------------------------------------------------ the anchor: slides, slides and tips over, is ripped out, flies to the left
X0 = N.AN().x0; D1, D2 = 0.175, 0.185; VX, VZ, VY = 6.0, 3.2, 0.45                 # where it lies at the beginning; how far the two pulls bring it; its speed to the left, upwards, towards his plane
def slid(t):
    """how far it has slid: goes with the hand that pulls, without any hold"""
    w = lambda s: soft((t - s[0] - 0.05) / (s[1] * 0.92)); return D1 * (0.45 * w(S1) + 0.55 * w(S2)) + D2 * (0.42 * w(S3) + 0.58 * w(S4))
TIP = (3.62, 4.02)


class Anchor(F.Anchor):
    def __init__(s):
        super().__init__(); s.old = N.AN(); s.x_land, s.end = s.old.x_land, s.old.end; c = lambda k, t: F.hand(k, k_(t)); n = lambda k, a, b, more=0: int(math.ceil(max((c(k, t) - s.ring(k_(t))).length for t in np.linspace(a, b, 12)) / F.SEG)) + more
        g = [q for q in s.old.grips if q[1] < M3 - 0.01]; g = [(k, a, min(b, k_(1.0)), m) for k, a, b, m in g]; s.grips = g
        e = lambda s_: s_[0] + s_[1]; s.grips = g + [("R", k_(S1[0]), k_(S2[0]), n("R", S1[0], S2[0])), ("L", k_(S2[0]), k_(S3[0]), n("L", *S2_())), ("R", k_(S3[0]), k_(S4[0]), n("R", S3[0], S4[0])), ("L", k_(S4[0]), k_(5.62), n("L", S4[0], 4.1, 1)), ("R", k_(4.25), k_(5.62), n("L", S4[0], 4.1, -4))]
        s.m = int(round((c("L", REL - 0.050) - s.ring(k_(7.0))).length / F.SEG)); s.grips += [("L", k_(5.62), F.LET_GO, s.m), ("R", k_(5.62), F.LET_GO, s.m - 4)]
    def x(s, T_):
        t = T_ - M3; x = X0 - slid(t)
        if t > GO + 0.1:                                                   # the rope is tight: it comes with his hands, already moving, before it is free
            a = lin((t - REL + 0.055) / 0.055); x -= 0.5 * VX * 0.055 * a * a * 0.8
        return x
    def at(s, T_):
        if T_ <= M3: return s.old.at(T_)
        t = T_ - M3; u = up(t, *TIP); z = 0.0
        if T_ <= Y:
            v = (slid(t + 0.02) - slid(t - 0.02)) / 0.04; hop = 0.075 * 4 * lin((t - TIP[0]) / (TIP[1] - TIP[0])) * (1 - lin((t - TIP[0]) / (TIP[1] - TIP[0]))); a = lin((t - REL + 0.055) / 0.055) if t > GO + 0.1 else 0.0; s_ = tremble(T_); i = round(T_ * FPS * 2) / 2
            return F.place((s.x(T_), F.LANE, 0.040 + hop + 0.004 * abs(math.sin(s.x(T_) * 75)) * min(v * 5, 1) + 0.030 * a * a + 0.0012 * s_ * noise(i, 11)), 101 - min(v * 14, 6) - 14 * a * a, 90 + 180 * u)
        q = qq(T_); b = max(q - 0.13, 0); c = Vector((s.x(Y) - VX * q, F.LANE + VY * min(q, 0.13), 0.070 + VZ * q - F.G * q * q / 2)); return F.place(c, 87 - 24 * soft(q / 0.05) - 620 * b, 270 - 60 * soft(q / 0.10) * 0 + 240 * b)
    def ring(s, T_): return s.at(T_) @ Vector((0, 0, 0.85))
def S2_(): return S2[0], 2.6
_AN = []
def AN():
    if not _AN: _AN.append(None); F._AN[:] = [N.AN()]; _AN[0] = N.AN(); a = Anchor.__new__(Anchor); _AN[0] = a; a.old = N.AN(); a.__init__(); F._AN[:] = [a]
    return _AN[0]
F.the_anchor = AN


# ------------------------------------------------------------------ the rope
class Rope(N.Rope3):
    def __init__(s, floor):
        import hashlib
        h = hashlib.md5(b"".join(open(os.path.join(HERE, q), "rb").read() for q in ("film_moon.py", "film_moon3.py", "film_moon5.py"))).hexdigest()[:12]; f = os.path.join(film.FR, "moon_rope5_%s.npy" % h); s.T0, s.fps = M3, FPS * 4
        if os.path.exists(f): s.P = np.load(f); return
        old = N.Rope3(floor); p = np.array(old.at(M3)); v = (p - np.array(old.at(M3 - 1 / 96))) * 96; s.run(p, v, M3, M4 - 0.4, AN(), floor); os.makedirs(film.FR, exist_ok=True); t = f"{f}.{os.getpid()}.npy"; np.save(t, s.P); os.replace(t, f)
    def at(s, t):
        """the loose end below his hands: between 2.1 and 3.7 s it glides over the ground instead of being whipped up into the air (only pictures 51 to 87 differ from the worked-out rope)"""
        p = super().at(t); a, b = M3 + 51 / FPS, M3 + 88 / FPS
        if not a < t < b: return p
        if not hasattr(s, "ab"): s.ab = super().at(a), super().at(b)
        q = s.ab[0] + (s.ab[1] - s.ab[0]) * soft((t - a) / (28 / FPS)); g = soft((t - a) / 0.12) * soft((b - t) / 0.25); n = np.arange(len(p)); z0 = q[:, 2].copy()
        for _ in range(14): q[42:-1] = 0.25 * q[41:-2] + 0.5 * q[42:-1] + 0.25 * q[43:]
        q[:, 2] = np.where(z0 < 0.03, np.minimum(q[:, 2], np.maximum(z0, q[:, 2] * 0.6)), q[:, 2]); u = np.clip((n - 41) / 15.0, 0, 1); return p + (q - p) * (u * u * (3 - 2 * u))[:, None] * g
    def run(s, p, v, T0, T1, anchor, floor, r=0.0052, stiff=0.10, grip=0.75):
        s.T0, s.fps = T0, FPS * 4; s.P = [p.copy()]; n = F.NODES; L = F.SEG; G_ = np.array([0, 0, -F.G]); off = {}; kicked = loose = False; rng = np.random.default_rng(4); fr = np.arange(n) / (n - 1); top = lambda x: np.interp(x, [-1.0, -0.504, -0.488, -0.462, -0.458], [F.DECK, F.DECK, 0.126, 0.114, 0.112])
        for i in range(int(round((T1 - T0) * s.fps))):
            a, b = T0 + i / s.fps, T0 + (i + 1) / s.fps; wa, wb = W(a), W(b); sub = max(2, int(math.ceil((wb - wa) * 420)))
            for j in range(sub):
                t = a + (b - a) * (j + 1) / sub; dt = (wb - wa) / sub; pin = {0: np.array(anchor.ring(t))}
                for g, (k, g0, g1, m) in enumerate(anchor.grips):
                    if g0 <= t < g1:
                        h = np.array(F.hand(k, t))
                        if g not in off: off[g] = p[m] - h
                        pin[m] = h + off[g] * (1 - soft((t - g0) / 0.14))
                if t > Y and not kicked:                                   # the jerk goes through the whole rope: slack from both ends, waves
                    kicked = True; h0 = anchor.m; u = np.clip(np.arange(n) / h0, 0, 1)[:, None]; wob = sum(np.outer(np.sin(2 * math.pi * c * fr + rng.uniform(0, 6.28)), rng.normal(0, 1, 3) * [0.3, 0.35, 0.5]) for c in (2.0, 3.1, 4.7, 6.3)); v = v * 0.2 + np.array([-VX * 0.9, 0.1, VZ * 0.30]) * (1 - u) + np.array([0.4 * U, 0.0, 0.5 * RISE]) * u * np.where(np.arange(n) > h0, np.exp(-(np.arange(n) - h0) / 6.0), 1)[:, None] + 0.40 * wob * np.clip(1 - np.abs(np.arange(n) - h0 / 2) / h0, 0, 1)[:, None]
                if t >= F.LET_GO and not loose: loose = True
                v = v + G_ * dt; o = p; p = p + v * dt; w = np.ones(n)
                for k, q in pin.items(): p[k] = q; w[k] = 0
                for it in range(30):
                    for c in (0, 1):
                        d = p[c + 1::2] - p[c:-1:2]; m = len(d); x, y = w[c:-1:2][:m], w[c + 1::2][:m]; l = np.linalg.norm(d, axis=1); e = (np.where(l > L, 1.0, 0.0) * (l - L) / np.maximum(l, 1e-9) / np.maximum(x + y, 1e-9))[:, None] * d; p[c:-1:2][:m] += e * x[:, None]; p[c + 1::2][:m] -= e * y[:, None]
                bd = (p[:-2] + p[2:]) / 2 - p[1:-1]; p[1:-1] += stiff * min((dt * 288) ** 2, 1.5) * bd * w[1:-1, None]
                M = root(t) @ T(*F.BODY(t)["hip"]) @ R("Y", F.BODY(t)["lean"][1])                       # it goes round him, not through him
                soft_in = up(t, M3 + 0.10, M3 + 1.0)
                for z_, r_ in ((-0.02, 0.098), (0.14, 0.102), (0.30, 0.098), (0.80, 0.122)):
                    c = np.array(M @ Vector((0.0, 0, z_))); d = p - c; l = np.linalg.norm(d, axis=1); q = (l < r_) & (w > 0)
                    if t > M3 + GO: q &= np.abs(np.arange(n) - anchor.m + 2) > 5; p[q, 2] = c[2] - np.sqrt(np.maximum(r_ ** 2 - d[q, 0] ** 2 - d[q, 1] ** 2, 0)); continue        # in the flight it hangs below him, never over his back or face
                    d[q, 1] -= 0.02 * soft_in; l = np.linalg.norm(d, axis=1); p[q] = c + d[q] / l[q, None] * (l[q] + (r_ - l[q]) * soft_in)[:, None]
                z = floor(p[:, 0], p[:, 1]) + r; low = p[:, 2] < z; side = (np.abs(p[:, 1]) < 0.163) & (p[:, 0] > -1.004) & (p[:, 0] < -0.456); tz = top(p[:, 0]) + r; on = side & (np.maximum(p[:, 2], o[:, 2]) > tz - 0.014) & (p[:, 2] < tz); front = side & ~on & (p[:, 2] < tz) & (p[:, 2] > 0.075) & (p[:, 0] > -0.56); p[front, 0] += (-0.4555 - p[front, 0]) * soft_in
                p[on, 2] = np.where(p[on, 0] < -0.505, tz[on], p[on, 2] + (tz[on] - p[on, 2]) * soft_in); p[low & ~on, 2] = z[low & ~on]; low = on | low; o = o.copy(); o[low, :2] += grip * (p[low, :2] - o[low, :2]); v = (p - o) / dt; m = np.linalg.norm(v, axis=1); v *= np.minimum(1, (14 if t < Y else 8.5) / np.maximum(m, 1e-9))[:, None]
                if t < Y: v *= max(0, 1 - 5.0 * dt)
            s.P.append(p.copy())
        s.P = np.array(s.P)


# ------------------------------------------------------------------ the scratch in the dust: shallow, for nothing holds; the falling dust fills it again until mo4c begins
class Ground(F.Ground):
    def __init__(s):
        super().__init__(); x, y = s.co[:, 0], s.co[:, 1]; s.k2 = np.where((x > 0.0) & (x < 0.80) & (np.abs(y - F.LANE) < 0.11))[0]; s.x2, s.y2 = x[s.k2].astype(float), y[s.k2].astype(float); s.last = None; s.out = np.setdiff1d(s.k2, s.k); s.zo = s.co[s.out, 2].copy()      # out: this strip is not put back by set()
    def scratch(s, x1, w, hole, old):
        key = (round(old, 5), round(x1, 4), round(w, 3), round(hole, 3))
        if key == s.last: return
        s.last = key; f = (AN().x_land, old, 1.0); s.now = None; s.set(f); s.co[s.out, 2] = s.zo; s.dark[s.out] = 0; x, y = s.x2, s.y2; q = 0.0035 * np.sin(x * 41) + 0.002 * np.sin(x * 97 + 1); e = np.abs(y - F.LANE - q); on = np.clip((x - x1) / 0.02, 0, 1) * np.clip((0.66 - x) / 0.05, 0, 1); h = -0.0125 * np.clip(1 - e / 0.024, 0, 1) ** 0.8 * on * (0.8 + 0.2 * np.sin(x * 130)) + 0.0065 * np.exp(-((e - 0.034) / 0.010) ** 2) * on * (0.7 + 0.3 * np.sin(x * 73)); h += 0.010 * np.exp(-((x - x1 + 0.008) / 0.018) ** 2 - ((y - F.LANE) / 0.032) ** 2) * min(abs(X0 - x1) / 0.08, 1) * (1 - hole)
        r = np.hypot((x - x1 - 0.02) / 1.3, y - F.LANE); h += hole * (-0.022 * np.clip(1 - (r / 0.060) ** 2, 0, 1) + 0.010 * np.exp(-((r - 0.072) / 0.014) ** 2)); s.co[s.k2, 2] += h * w; s.dark[s.k2] = np.maximum(s.dark[s.k2], w * 0.75 * np.clip(np.maximum(np.clip(1.4 - e / 0.024, 0, 1) * on, hole * np.clip(1.4 - r / 0.065, 0, 1)), 0, 1)); s.me.attributes["dug"].data.foreach_set("value", s.dark); s.me.vertices.foreach_set("co", s.co.ravel()); s.me.update()


# ------------------------------------------------------------------ camera: at the side, always the same distance
_oldw = path([(k[0], *k[1], *k[2], k[3]) for k in F.CAM]); A1, A2 = ((-0.10, -1.80, 0.46), (-0.085, 0, 0.375), 34), ((-0.13, -1.80, 0.50), (-0.115, 0, 0.435), 34)
_new = path([(M3 - 1, *A1[0], *A1[1], A1[2]), (k_(4.2), *A1[0], *A1[1], A1[2]), (k_(7.0), *A2[0], *A2[1], A2[2]), (k_(9.15), *A2[0], *A2[1], A2[2]), (k_(10.70), *N.HOME[0], *N.HOME[1], N.HOME[2]), (k_(30), *N.HOME[0], *N.HOME[1], N.HOME[2])])
def CW2(T_): u = up(T_, k_(0.3), k_(1.6)); return _oldw(min(T_, k_(1.6))) * (1 - u) + _new(T_) * u
F.CW = CW2; F.camera = lambda T_: Vector(CW2(T_)[:3])


def jolt(T_):
    a = (T_ - Y) / 0.34; t = T_ - M3; return 0.011 * min((T_ - Y) / 0.05, 1) * (1 - a) ** 2 * np.array([math.sin(t * 71 + 1), 0.0, math.sin(t * 83)]) if 0 <= a < 1 else np.zeros(3)


class Eye(N.Eye):
    def __init__(s): a = CW2(M3); s.c = E.camera(tuple(a[:3]), tuple(a[3:6]), a[6], 9.0, (0, 0, 0.4)); s.c.data.clip_start = 0.003; s.c.data.clip_end = 1e6
    def at(s, T_): a = CW2(T_); o = Vector(jolt(T_)); p, q = Vector(a[:3]) + o * 0.5, Vector(a[3:6]) - o; return p, (q - p).to_track_quat("-Z", "Y") @ Quat((0, 0, 1), o.x * 0.6), a[6]


def FOCUS(t): return tuple(Vector((-0.35, -0.05, 0.40)).lerp(Vector((-0.20, -0.03, 0.42)), up(t, 7.3, 8.0)).lerp(Vector((0.10, 0, 0.40)), up(t, 9.2, 10.4)))


# ------------------------------------------------------------------ small stones that hop while he charges up
class Pebbles:
    def __init__(s, fl):
        g = np.random.default_rng(12); s.fl = fl; s.p = [(x, y) for x, y in zip(g.uniform(-0.46, 0.02, 60), g.uniform(-0.42, -0.02, 60)) if not (abs(y - F.LANE) < 0.03)][:22]; s.r = g.uniform(0.0045, 0.0095, 22); s.ph = g.uniform(0, 1, 22); s.f = g.uniform(3.2, 4.6, 22); s.ax = g.uniform(0, 360, (22, 3)); s.k = None
    def draw(s, T_):
        drop("pebbles"); t = T_ - M3
        if not 5.6 < t < 10.6: return
        k = K.Kit("pebbles", None, 5); mt = K.mat("pebble", F.DUST, 0.9, vary=0.15, bevel=0); a = up(t, 5.7, 7.0) if t < REL else 0.0; out_ = up(t, 5.7, 6.3) * (1 - up(t, 9.3, 10.4)); w = W(T_) - W(k_(REL)) if t >= REL else 0
        for j, ((x, y), r) in enumerate(zip(s.p, s.r)):
            u = (t * s.f[j] + s.ph[j]) % 1.0; h = 0.030 * a * (0.4 + 0.6 * s.ph[j]) * 4 * u * (1 - u) if t < REL else max(0.0, (0.35 + 0.35 * s.ph[j]) * w - F.G * w * w / 2); z = float(s.fl(np.array([x]), np.array([y]))[0]); k.ball(r, mt, T(x, y, z - r * 1.2 + (r * 1.6) * out_ + h) @ R("X", s.ax[j][0] + 500 * h) @ R("Y", s.ax[j][1] + 900 * h * 10), 1, 0.18)


# ------------------------------------------------------------------ glass and mouth as in film_moon3.py, with this clock
def in_air(T_): return up(T_, Y, Y + 0.10) if T_ > Y else 0.0
_glass, _strip = [], {}
def clear_glass(T_):
    if not _glass: _glass.extend((n, i, n.inputs[i].default_value) for n in K._m["visor"].node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY_ADD" for i in (1, 2))
    u = in_air(T_); m = K._m.get("shine"); a = up(T_, k_(0.45), k_(0.80))
    for n in (m.node_tree.nodes if m else ()):
        if n.type == "MIX_SHADER": n.inputs[0].default_value = _strip.setdefault(n.name, n.inputs[0].default_value) * (1 - a)
    for j, (n, i, v) in enumerate(_glass): n.inputs[i].default_value = v * (1 - u * (0.45 if j < 2 else 0.94))


def tuck(k, T_):
    """as film_moon3.tuck2: hair, beard and mouth stay inside the glass, in the flight the mouth is wide open and dark in front of the beard"""
    u = in_air(T_)
    if u <= 0: return F.tuck(k)
    far = dict(hair=0.350 - 0.012 * u, nose=0.350, mouth=0.350 + 0.002 * u, tongue=0.350 + 0.006 * u, teeth=0.350 + 0.008 * u, cheek=0.350, cheek_blue=0.350); C = T(0, 0, 0.265).inverted() @ k.H.inverted()
    for o in k.parts:
        n_ = o.data.materials[0].name[5:]
        if n_ not in far: continue
        M = np.array(C @ o.matrix_basis); n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); w = v @ M[:3, :3].T + M[:3, 3]
        if n_ == "mouth": o.data.materials[0] = K.mat("mouth5", "#240608", 0.8, vary=0, bevel=0, spec=0.05); c = w.mean(0); w = c + (w - c) * [1 + 1.2 * u, 1 + 0.55 * u, 1 + 0.65 * u] + [0.05 * u, 0, 0.042 * u]
        if n_ == "tongue": w = w + [0.01 * u, 0, 0.034 * u]
        if n_ == "teeth": w = w + [0.012 * u, 0, 0.075 * u]
        r = np.linalg.norm(w, axis=1); w *= np.minimum(1, far[n_] / np.maximum(r, 1e-9))[:, None]; I = np.linalg.inv(M); o.data.vertices.foreach_set("co", (w @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()


# ------------------------------------------------------------------ the scene
@shot("mo3c_yank", spp=16, noise=0.05)
def mo3c_yank(o):
    m, fl = WO.moon_day(); K.glass(tint=(1.0, 0.92, 0.70), film=0.03, refl=0.06); [setattr(q.inputs[0], "default_value", 0.16) for q in K.shine().node_tree.nodes if q.type == "MIX_SHADER"]; an = AN(); gr = Ground(); him = Actor("astronaut", "him"); ank = K.anchor(root=Matrix()); rope = Rope(fl); rv = bpy.data.objects["rover"]; rv0 = rv.matrix_basis.copy(); L = F.LANE; c = F.DUST; peb = Pebbles(fl); eye = Eye(); sky = F.Skyline(m); xe = an.x(Y)
    old = AN().old; D = [Grit("land", (old.x_land, L, 0.012), (0.15, 0, 0.9), 1.15, 0.66, 2600, F.G, F.LAND, 0.04, floor=fl, r=0.035, seed=2, size=(0.0010, 0.0036), col=c, melt=(2.2, 2.0)), Grit("land2", (old.x_land, L, 0.012), (-0.5, -0.2, 0.7), 0.60, 0.7, 900, F.G, F.LAND + 0.24, 0.05, floor=fl, r=0.035, seed=3, size=(0.0010, 0.0034), col=c, melt=(1.8, 1.6))]      # what still falls from mo2
    for k, (a, l, _) in enumerate(F.STROKES):
        for j in range(3): q = a + l * (0.12 + 0.24 * j); D.append(Grit(f"drag{k}{j}", (float(np.interp(q, old.tab_t, old.tab)) + 0.10, L, 0.016), (-0.5, 0, 0.8), 0.72, 0.58, 420, F.G, q, l * 0.24, floor=fl, r=0.030, seed=11 + 3 * k + j, size=(0.0010, 0.0034), col=c, melt=(1.8, 1.6)))
    for k, (a, l) in enumerate((S1, S2, S3, S4)):
        for j in range(4): q = k_(a + l * (0.14 + 0.17 * j)); D.append(Grit(f"slide{k}{j}", (an.x(q) + 0.09, L, 0.012), (-0.5, 0, 0.8), 0.55 + 0.12 * k, 0.6, 330 + 60 * k, F.G, q, l * 0.20, floor=fl, r=0.026, seed=111 + 4 * k + j, size=(0.0010, 0.0032), col=c, melt=(1.5, 1.2)))
    D.append(Grit("tipped", (an.x(k_(TIP[1])) + 0.08, L, 0.012), (0, 0, 0.9), 0.75, 0.6, 700, F.G, k_(TIP[1] - 0.03), 0.04, floor=fl, r=0.035, seed=140, size=(0.0010, 0.0034), col=c, melt=(1.5, 1.2)))
    ST_ = [N.Streak("burst", (xe + 0.05, L, 0.012), (-0.30, 0.05, 1.0), 2.0, 0.62, 9000, F.G, Y - 0.05, 0.05, floor=fl, r=0.050, seed=5, size=(0.0007, 0.0024), col=c, push=(-1.0, 0.1, 0.2), melt=(1.6, 1.4)), N.Streak("torn", (xe, L, 0.014), (-0.85, 0, 0.38), 1.5, 0.40, 1300, F.G, Y, 0.03, floor=fl, r=0.030, seed=6, size=(0.0005, 0.0016), col=c, push=(-1.3, 0.1, 0.5), melt=(1.6, 1.2))]
    def fr(i):
        T_ = M3 + i / FPS; t = T_ - M3; h = 0.25 / FPS if float(i).is_integer() else 1e-5; q = qq(T_); peb.draw(T_)
        if q > 1.05: him.hide()
        else:
            him.set(F.pose(T_), root(T_)); tuck(him.k, T_); clear_glass(T_); r = him.k.root; move(r, i, root(T_ - h), root(T_ + h), root(T_)); r.scale = (G3,) * 3
        move(rv, i, rock(T_ - h) @ rv0, rock(T_ + h) @ rv0, rock(T_) @ rv0)
        if q > 0.55: ank.root.animation_data_clear(); ank.root.location = (0, 0, -9)
        else: move(ank.root, i, an.at(T_ - h), an.at(T_ + h), an.at(T_)); ank.root.scale = (F.A,) * 3
        if q > 1.3: drop("rope")
        else:
            b, a0, a1 = rope.at(T_), rope.at(T_ - h), rope.at(T_ + h); F.cord2("rope", b, i, a0, a1)
        gr.scratch(an.x(min(T_, Y)) + 0.10, up(t, 0.9, 1.3) * (1 - up(t, 8.7, 10.5)), up(t, REL - 0.03, REL + 0.02), max(an.end[1], float(an.at(min(T_, Y)).to_translation().x)) if t < 3 else an.end[1]); eye.set(i, eye.at(T_), eye.at(T_ - h), eye.at(T_ + h), FOCUS(t), 9.0 + 2 * up(t, 7.2, 9))
        for g in D: g.set(W(T_)) if T_ < Y + 0.3 else drop(g.name)
        cc = tuple(eye.c.location); fade = 1 - up(t, 9.6, 10.6); seen = lambda x: sky.low(cc, x) * fade * np.clip((x[:, 0] + 0.47) / 0.10, 0, 1)      # none before the black rover
        for g in ST_: g.draw(W(T_ - h), W(T_), W(T_ + h), seen, 0.0032)
    return fr
