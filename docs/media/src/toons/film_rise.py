"""bu0c_rise: before the build. One eye flight without a cut from the lonely rover (worlds.HAND, at rest) to the first close-up of the build, while the song winds up. The empty black body of the dart comes out of the sky: a dot like a star that flashes on the song's
first three hits, always shows the side it lands with (it only rocks a little), comes nearer, in every second bigger by the same factor, round a bow in front of the eye, and stands dead still on the drop. No other part is there. The clock is that of film_build.py (DROP); film_build.take() builds the scene and draws it.
  python film_rise.py        a table of the way: place and size of the body in the picture, eye, speed (no Blender picture)"""
from film_build import *
import film_base as B, film_build
DROP = B.DROP; T0 = DROP - TL.SEC["bu0c_rise"]; SONG = DROP - 4.405; HITS = tuple(SONG + a for a in (0.40, 0.99, 1.71))      # the song begins 4.405 s before its drop; its first three hits
plan_launcher, body_off, height, bounce, LABELS, DOWN, DART_IN, FALL, HIT = (getattr(B, k) for k in "plan_launcher body_off height bounce LABELS DOWN DART_IN FALL HIT".split())
LONG = 0.165                                                               # m, the body is about so long (own metres)


# ------------------------------------------------------------------ the eye
_x = np.linspace(0, 1, 2001)
def _ease(a, b): q = _x ** a * (1 - _x) ** b; q = np.r_[0, np.cumsum((q[1:] + q[:-1]) / 2)]; return q / q[-1]
_go, _zoom, _look = _ease(1.8, 1.3), _ease(3.2, 1.3), _ease(5.0, 1.55)          # 0 .. 1: starts slowly, gets faster, comes softly to rest at the drop: the place of the eye, its lens, and last of all the look down
def upward(t): a = (t - T0 - 0.55) / (DROP - 0.75 - T0 - 0.55); return math.radians(7.5) * math.sin(math.pi * a) ** 2 if 0 < a < 1 else 0.0      # the star draws the eye up a little: black sky behind the body as long as it is far away
def ease(t, q=None): return float(np.interp((t - T0) / (DROP - T0), _x, _go if q is None else q))
_e = None
def camera_at(t):
    """place, target, lens, f-number, sharp at (own metres), as film_build.camera_at"""
    global _e
    if t >= DROP: return B.camera_at(t)
    if _e is None:
        h, g, l = W.HAND; a = B.camera_at(DROP); p0, p1 = V3(*h), world(a[:3]); f0, f1 = V3(*g) - p0, world(a[3:6]) - p1
        az = lambda f: math.atan2(f[1], f[0]); el = lambda f: math.atan2(f[2], math.hypot(f[0], f[1])); _e = p0, p1, (az(f0), el(f0)), (az(f1), el(f1)), np.linalg.norm(f0), np.linalg.norm(f1), l, a[6], 9.0 * SZ, a[7]
    p0, p1, a0, a1, d0, d1, l0, l1, n0, n1 = _e; u = ease(t); w = ease(t, _look); z = ease(t, _zoom)
    p = p0 + (p1 - p0) * u; p = p + V3(0, 0, 0.05 * math.sin(math.pi * u)); y, e = a0[0] + (a1[0] - a0[0]) * (0.5 * u + 0.5 * w), a0[1] + (a1[1] - a0[1]) * w + upward(t); d = d0 * (d1 / d0) ** u; f = V3(math.cos(e) * math.cos(y), math.cos(e) * math.sin(y), math.sin(e))
    c = p + f * d; s = max(min(np.linalg.norm(body(t, (p, f, l0 * (l1 / l0) ** z))[0] - p), 40.0), 0.05)       # sharp: the rover at first, then the body
    k = soft((t - DROP + 2.6) / 1.6); s = math.exp(math.log(d) * (1 - k) + math.log(s) * k); return np.r_[own(p), own(c), l0 * (l1 / l0) ** z, n0 * (n1 / n0) ** z, own(p + f * s)]


# ------------------------------------------------------------------ the body: where it stands in the picture and how big it is there
SMALL = 0.0045                                                              # its length at the beginning, as a part of the width of the picture (9 pixels)
_way = None
def body(t, eye=None):
    """-> middle of the body (m, among ground and rover), its length as a part of the width of the picture, x, y in the picture (0..1, y down)"""
    global _way
    if eye is None: a = camera_at(t); p = world(a[:3]); f = world(a[3:6]) - p; eye = p, f / np.linalg.norm(f), a[6]
    if _way is None:
        a = B.camera_at(DROP); p = world(a[:3]); f = world(a[3:6]) - p; f /= np.linalg.norm(f); m = world(np.array(B.dart_pose(DROP, SEAT0) @ MID)); r, u = axes(f); q = m - p; z = q @ f; _x1, _y1 = 0.5 + q @ r / z * a[6] / 36, 0.5 - q @ u / z * a[6] / 36 * 16 / 9; big = LONG * SZ * a[6] / 36 / z
        D = DROP; way = path([(T0 - 1, 0.625, 0.165), (T0, 0.625, 0.165), (D - 2.9, 0.625, 0.20), (D - 2.0, 0.61, 0.25), (D - 1.3, 0.53, 0.30), (D - 0.7, 0.39, 0.40), (D - 0.3, 0.40, 0.51), (D, _x1, _y1), (D + 1, _x1, _y1)]); _way = way, big
    way, big = _way; a = max(DROP - t, 0); g = lambda a: 0.70 * (1 - math.exp(-a / 0.22)); s = big * math.exp(-g(a) - (math.log(big / SMALL) - g(DROP - T0)) * a / (DROP - T0)); x, y = way(t); p, f, l = eye; r, u = axes(f); z = LONG * SZ * l / 36 / s
    return p + z * (f + r * (x - 0.5) * 36 / l - u * (y - 0.5) * 36 / l * 9 / 16), s, x, y
def axes(f): r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); return r, np.cross(r, f)      # right and up in the picture
SEAT0 = Matrix()                                                            # dart_pose needs the seat only after bu1
def look(t):
    """how the eye is turned (3x3: right, up, ahead)"""
    a = camera_at(t); f = V3(*a[3:6]) - V3(*a[:3]); f /= np.linalg.norm(f); r, u = axes(f); return Matrix(np.c_[r, u, f].tolist())
def with_eye(t): return look(t) @ look(DROP).transposed()                    # what stands still in the picture: a direction at the drop -> the same direction in the picture at t
ROCK = ((V3(0, 0, 1), 11, 2.9, 0.4), (V3(1, 0, 0), 8, 2.3, 1.7), (V3(0, 1, 0), 5, 3.4, 0.9))      # axis in the picture (right, up, ahead), degrees, how fast (radians a second), beginning
def dart_pose(t, seat):
    """from the first dot to the drop it shows the eye the same side it lands with (front end to the right, the open trough towards us); it only rocks a little, dying out at the slam"""
    if t >= DROP: return B.dart_pose(t, seat)
    e = B.dart_pose(DROP, seat).to_quaternion().to_matrix(); a = DROP - t; k = soft(a / 1.1); L_ = look(t); rock = Matrix.Identity(3)
    for x, deg, w, b in ROCK: rock = rock @ Matrix.Rotation(math.radians(deg * k * math.sin(w * a + b)), 3, L_ @ Vector(x))
    return Matrix.Translation(Vector(own(body(t)[0]))) @ (rock @ with_eye(t) @ e).to_4x4() @ Matrix.Translation(-MID)


# ------------------------------------------------------------------ only the body, and the light
class Alone:
    """for take(): the frame is there from the first picture (dart_pose carries it), every other part only from the drop on"""
    end = DROP
    def __init__(s, there): s.there = there
    def __call__(s, t): return s.there, np.zeros(3), 0.0


def plan_dart():
    P = film_build.plan_dart()
    for q in P: q.cloud = Alone(q.name == "frame")
    return P


def aura(t, dim, ob, rim, key, base=None):
    """called by take() after it has set its own light. The two lamps of the build (the big soft one from the front, the edge light from behind) go with the eye, so that the black walls look as solid all the way as after the drop; the ground gets darker while the song
    rises, but not black, and runs into the light take() has just set, whatever that is"""
    if t >= DROP: return
    if base is None: base = dim.__closure__[[c.cell_contents.__class__ for c in dim.__closure__].index(list)].cell_contents[0][0].default_value[0]      # how bright take() has just made the ground
    w = soft((t - DROP + 0.55) / 0.55); a = soft((t - T0 - 0.3) / 2.9); hit = max([math.exp(-(t - h) / 0.16) if t >= h else 0.0 for h in HITS]); far = 1 - soft((t - T0 - 1.4) / 1.6)
    dim((1 - (1 - DARK) * a) * (1 - w) + base * w); mix = lambda mine, his: mine * (1 - w) + his * w; m = Vector(own(body(t)[0])); T_ = with_eye(t)
    for lamp, d, mine in ((rim, (-0.10, 0.42, 0.34), 15.0 * (0.7 + 2.4 * hit + 1.6 * far)), (key, (-0.34, -0.50, 0.44), 5.5 * (2.6 + 3.0 * far))):      # places as in take()
        lamp.location = m + T_ @ Vector(d); E.look_at(lamp, m); lamp.data.energy = mix(SZ ** 2 * mine, lamp.data.energy)
    for v in ob.values():
        for o in v: look_of(o, ghost=mix(0.0, o.get("ghost", 0.0)), glow=0.0)
DARK = 0.11                                                                # so bright stays the ground behind the body


@shot("bu0c_rise", spp=8, noise=0.1)                                       # no quick=: body and eye are keyed, the renderer blurs them itself
def bu0c_rise(o):
    fr = take(T0, sys.modules[__name__]); old = fr.marks; fr.marks = lambda i: {**old(i), "star": tuple(body(T0 + i / FPS)[0])}; return fr


if __name__ == "__main__":
    print(" t-DROP   size     x      y   | pixels long, eye turns (parts of the width per picture), eye m/s, body m from the eye"); l = None
    for i in range(0, 109, 3):
        t = T0 + i / FPS; m, s, x, y = body(t); a = camera_at(t); p = world(a[:3]); v = np.linalg.norm(world(camera_at(t + 0.01)[:3]) - p) / 0.01 if t < DROP else 0
        print(f"{t - DROP:7.3f} {s:7.4f} {x:6.3f} {y:6.3f} | {s * 1920:6.0f} {turning(camera_at, t):6.3f} {v:6.2f} {np.linalg.norm(m - p):7.2f}   lens {a[6]:5.1f}  body at", np.round(m, 2), "eye", np.round(p, 2))
