"""bu0_rise: before the build. To the song's build-up the Moon goes dark, the black frame of the dart hangs in the edge light, its parts float in from all sides and slowly draw together; on the drop (DROP = the first click of bu1b) the frame slams into place,
the light comes back and the shock throws the loose parts out of the picture: from there on bu1b brings them back one by one. The clock is that of film_build.py; it starts at T0 = -3.0. bu1b_open: the first 46 pictures of bu1b_dart, they replace the old ones."""
from film_build import *
import film_build as B
T0, DROP = -3.0, 1.5; HITS = (T0 + 0.50, T0 + 1.09, T0 + 1.81)                              # the song's first three hits: the frame appears on the first
plan_launcher, body_off, height, bounce, LABELS, DOWN, DART_IN, FALL, HIT, dart_pose = (getattr(B, k) for k in "plan_launcher body_off height bounce LABELS DOWN DART_IN FALL HIT dart_pose".split())
VX, VY, VZ = None, None, None
def view_axes():
    """right, up, away from the eye, as directions in the dart (the eye of the first close-up: 103 degrees round, 32 up)"""
    a, e = math.radians(-103), math.radians(32); fw = -V3(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); rt = np.cross(fw, (0, 0, 1)); rt /= np.linalg.norm(rt); up_ = np.cross(rt, fw); M_ = np.array((R("Z", 165) @ R("X", -12)).to_3x3()).T; return M_ @ rt, M_ @ up_, M_ @ fw


# part -> place round the frame in the picture (mm: right, up, away), second at which it comes in (after T0), turns while it floats
RING = {"batteries": (-104, 60, 10, 0.95, 0.5), "nose": (134, -14, -20, 1.05, 0.7), "drill L": (-118, -54, -30, 1.25, -0.9), "arm motor": (16, -70, 0, 1.45, 0.6), "camera": (124, 50, -15, 1.65, 0.8), "leg motor": (56, 70, 20, 1.75, -0.6),
        "motor L": (-52, -72, 15, 1.95, 0.5), "brain": (-34, 72, -10, 2.05, 0.9), "drill R": (92, -66, 10, 2.20, 0.8), "leg": (-140, 6, 25, 1.55, -0.5), "driver 1": (100, 78, 40, 2.35, 0.7), "converter": (-78, 88, 50, 2.45, -0.8)}


class Cloud:
    end = DROP + 0.40
    def __init__(s, q, ring): s.q, s.ring = q, ring; s.x = None
    def __call__(s, t):
        if s.x is None: ax = view_axes(); r = s.ring; s.c = np.array(s.q.c) * 1000 - np.array(MID) * 1000; s.x = lambda k: ax[0] * r[0] * k + ax[1] * r[1] * k + ax[2] * r[2] - s.c
        a = t - T0 - s.ring[3]
        if a < 0: return False, s.x(3.4), 1.0
        u = min(a / 2.2, 1); k = 1 + 2.4 * (1 - u) ** 2.4 + 0.10 * (DROP - min(t, DROP)); k -= 0.16 * rush((t - DROP + 0.55) / 0.55) if t < DROP else 0.16               # drifts in, and is drawn towards the frame just before the drop
        if t > DROP: k += 5.0 * (t - DROP) / 0.40                                                 # thrown out by the shock
        return t < s.end - 0.02, s.x(k), 1.0 + s.ring[4] * (t - DROP) * (1 if t < DROP else 6)


class Main:
    """the frame itself: hangs a little too high and turned, sinks slowly, then slams home"""
    end = DROP
    def __call__(s, t):
        a = t - T0
        if t < HITS[0] - 0.01: return False, np.zeros(3), 1.0
        u = soft((t - HITS[0]) / (DROP - 0.16 - HITS[0])); h, w = 26 - 10 * u, 0.62 - 0.40 * u
        if t > DROP - 0.34: v = soft((t - DROP + 0.34) / 0.20); h += 9 * v; w += 0.05 * v                      # draws breath
        if t > DROP - 0.13: v = rush((t - DROP + 0.13) / 0.13); h *= 1 - v; w *= 1 - v
        return True, V3(0, 0, h), w


_plan = B.plan_dart
def plan():
    P = _plan()
    for q in P:
        if q.name == "frame": q.cloud = Main()
        elif q.name in RING: q.cloud = Cloud(q, RING[q.name])
    return P


_c = None
def camera_at(t):
    global _c
    if t >= DROP: return B.camera_at(t)
    if _c is None:
        h, g, l = W.HAND; h, g = own(h), own(g); K_ = [(T0, *h, *g, l, 9.0 * SZ, *g)]; p1 = B.camera_at(DROP)
        def k(t, p, az, el, wide, f, lens=98): a, e = math.radians(az), math.radians(el); c = V3(*at_dart(*p)); d = wide / 1000 * lens / 36; K_.append((t, *(c + d * V3(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))), *c, lens, f, *c))
        k(T0 + 0.52, (80, 0, 6), -122, 20, 470, 9); k(T0 + 2.6, (82, 0, 6), -113, 26, 390, 9); k(DROP - 0.30, (84, 0, 6), -106, 31, 335, 8); k(DROP - 0.12, (84, 0, 6), -105.5, 31, 340, 8); K_.append((DROP, *p1)); _c = path(K_)
    return _c(t)


def aura(t, dim, ob, rim, key):
    if t >= DROP + 0.4: return
    a = soft((t - T0) / 0.55); b = 1.0 if t < DROP else 1 - soft((t - DROP) / 0.4); hit = max([math.exp(-(t - h) / 0.28) if t >= h else 0 for h in HITS]); rise = soft((t - T0 - 2.4) / 2.1)
    k = 1 - 0.86 * a if t < DROP else 1 - 0.40 * soft((t - 0.5) / 2.2) * (1 - b) + 0.12 * b; dim(k)                                        # the ground: dark, back with the drop (a little too bright for a moment)
    if t < DROP:
        for v in ob.values():
            for o in v: look_of(o, dull=0.80 - 0.10 * rise, ghost=0.0, glow=0.0)
    c = Vector(C1); w = 0.9 * math.sin((t - T0) * 1.1 - 0.8); rim.location = c + Vector((-0.10 + 0.35 * w, 0.42, 0.34)); E.look_at(rim, c); rim.data.energy = SZ ** 2 * (15.0 * (0.10 + 2.6 * hit + 2.2 * rise) if t < DROP else 15.0 * (soft((t - 0.6) / 2.0) + 1.6 * b)); key.data.energy = 5.5 * SZ ** 2 * (0.02 if t < DROP else soft((t - 0.6) / 2.0) + 0.5 * b)


def opened(t0):
    B.plan_dart = plan
    try: return take(t0, sys.modules[__name__])
    finally: B.plan_dart = _plan


@shot("bu0_rise", spp=8, noise=0.1)
def bu0_rise(o): return opened(T0)


@shot("bu1b_open", sec=46 / 24, spp=8, noise=0.1)                       # the first 46 pictures of bu1b_dart
def bu1b_open(o): return opened(0.0)
