"""Everything that moves in the project film: poses over time, people that are built anew for every picture, floppy rope, dust, camera, eye flight.
Lengths in metres, times in seconds from the beginning of the shot. Every picture depends only on its time, never on the picture before: any picture can be rendered alone, on any machine."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import numpy as np, bpy
from mathutils import Matrix, Vector
import gs_env as E, toon as K
from toon import T, R, S
FPS = 24


# ------------------------------------------------------------------ time curves, all from 0 to 1
def lin(u): return min(max(u, 0.0), 1.0)
def soft(u): u = lin(u); return u * u * (3 - 2 * u)                                    # slow, fast, slow
def rush(u): u = lin(u); return u * u                                                  # gets faster: a fall, a throw
def brake(u): u = lin(u); return 1 - (1 - u) ** 2                                      # gets slower
def pop(u): u = lin(u); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2                 # goes a bit too far and comes back: eyes, eyebrows, surprise
def boing(u): u = lin(u); return 1 - math.exp(-5.0 * u) * math.cos(15.0 * u) * (1 - u)      # swings a few times: a hit, a hat
def snap(u): return 0.0 if u < 1 else 1.0
def up(t, a, b, f=soft): return f((t - a) / max(b - a, 1e-6))                          # 0 before a, 1 after b


def mix(a, b, u):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str): return a if u < 0.5 else b
    if isinstance(a, (tuple, list)): return tuple(mix(p, q, u) for p, q in zip(a, b))
    return a + (b - a) * u


class Keys:
    """key poses. Keys([(0.0, dict(hip=...)), (0.8, dict(...), brake), ...]): a key names only what changes; the third entry is the curve on the way TO this key (soft if left out).
    keys(t) gives the whole pose"""
    def __init__(s, keys, base=None):
        full = dict(K.REST); full.update(base or {}); s.k = []
        for q in keys: full = {**full, **q[1]}; s.k.append((q[0], full, q[2] if len(q) > 2 else soft))
    def __call__(s, t):
        k = s.k
        if t <= k[0][0]: return dict(k[0][1])
        for (a, p, _), (b, q, f) in zip(k, k[1:]):
            if t <= b: u = f((t - a) / max(b - a, 1e-6)); return {n: mix(p[n], q[n], u) for n in q}
        return dict(k[-1][1])


def blink(p, t, when, long=0.16):
    """shuts his eyes at the times `when`"""
    for w in when:
        if abs(t - w) < long / 2: p = dict(p, lid=max(p["lid"], 1 - abs(t - w) / (long / 2) * 0.6))
    return p


def path(pts):
    """smooth way through (second, x, y, z ...) without swinging out: way(t) -> array"""
    P = np.array(pts, float); t, X = P[:, 0], P[:, 1:]; h = np.diff(t); d = np.diff(X, axis=0) / h[:, None]; g = np.zeros_like(X)
    for j in range(1, len(t) - 1): g[j] = np.where(d[j - 1] * d[j] > 0, 2 * d[j - 1] * d[j] / np.where(np.abs(d[j - 1] + d[j]) > 1e-12, d[j - 1] + d[j], 1), 0)
    def at(q):
        q = min(max(q, t[0]), t[-1]); j = int(np.clip(np.searchsorted(t, q, "right") - 1, 0, len(h) - 1)); u = (q - t[j]) / h[j]; return X[j] * (2 * u ** 3 - 3 * u * u + 1) + X[j + 1] * (3 * u * u - 2 * u ** 3) + h[j] * (g[j] * (u ** 3 - 2 * u * u + u) + g[j + 1] * (u ** 3 - u * u))
    return at


# ------------------------------------------------------------------ people and things
def drop(name):
    """takes away everything that hangs on the empty `name`, and the empty"""
    r = bpy.data.objects.get(name)
    if r is None: return
    for o in list(r.children_recursive) + [r]:
        me = o.data if o.type == "MESH" else None; bpy.data.objects.remove(o)
        if me is not None and me.users == 0: bpy.data.meshes.remove(me)


class Actor:
    """the man (or the alien). set(pose, root) builds him anew for this picture"""
    def __init__(s, outfit, name=None): s.outfit, s.name, s.k = outfit, name or outfit, None
    def set(s, pose, root):
        drop(s.name); s.root = root; s.pose = pose; s.k = K.alien(pose, root) if s.outfit == "alien" else K.guy(s.outfit, pose, root, s.name)
        if s.outfit == "alien": s.k.root.name = s.name
        s.eye = root @ s.k.H @ Vector((0.186, 0.088, 0.332)); s.hand = lambda side: root @ Vector(pose[side]); s.mouth = root @ s.k.H @ Vector((0.28, 0, 0.10)); return s
    def hide(s): drop(s.name)


def move(root, i, m0, m1, m=None):
    """puts an object that does not change its shape where it belongs and lets it blur: m0, m1 = its place half a picture before and after"""
    import shots as SH
    if max(abs(m0[r][c] - m1[r][c]) for r in range(3) for c in range(4)) > 2e-5: SH.keyed(root, i + 10, m0, m1)
    else: root.animation_data_clear(); root.matrix_basis = m or m0


def moving(root, i, at, h=0.5):
    """the same from a function of time: at(second) -> 4x4"""
    t = i / FPS; d = h / FPS; move(root, i, at(t - d / 2), at(t + d / 2), at(t))


def cord(name, pts, r=0.0052, col="#f5b400", smooth_=0, n=6):
    """a rope for this picture"""
    drop(name); return K.rope(pts, r, col, n, name, smooth_)


def ground(f, x0, x1, y0, y1, step=0.01):
    """height of the ground as a quick table: floor(x, y) for single numbers and whole rows of them. f = Field or Moon of the shot"""
    X, Y = np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step); Z = np.array([np.asarray(f.z(X, np.full(len(X), y)), float) for y in Y])
    def floor(x, y):
        u, v = np.clip((np.asarray(x, float) - x0) / step, 0, len(X) - 1.001), np.clip((np.asarray(y, float) - y0) / step, 0, len(Y) - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; q = Z[j, i] * (1 - a) * (1 - b) + Z[j, i + 1] * a * (1 - b) + Z[j + 1, i] * (1 - a) * b + Z[j + 1, i + 1] * a * b; return q if np.ndim(x) else float(q)
    return floor


def hang(a, b, length, n=40, floor=None):
    """a rope of this length at rest between two points (a hanging bow); floor(x, y): it lies on the ground"""
    a, b = np.array(a, float), np.array(b, float); d = np.linalg.norm(b - a); u = np.linspace(0, 1, n)[:, None]; p = a + (b - a) * u
    if length > d * 1.0005:
        lo, hi = 0.0, length
        for _ in range(40):
            s = (lo + hi) / 2; q = p - np.array([0, 0, 1.0]) * 4 * u * (1 - u) * s; L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); lo, hi = (s, hi) if L < length else (lo, s)
        p = p - np.array([0, 0, 1.0]) * 4 * u * (1 - u) * lo
    if floor is not None: p[:, 2] = np.maximum(p[:, 2], floor(p[:, 0], p[:, 1]))
    return p


class Rope:
    """floppy rope, worked out once for the whole shot (little masses on short strings), then read for any time.
    ends(t) -> (point or None, point or None) or a dict {number: point}; g = gravity; floor(x, y); drag 0 in empty space, about 1.5 in air, 6 in water"""
    def __init__(s, start, length, ends, sec, g=1.62, floor=None, drag=0.0, r=0.0052, n=60, stiff=0.12, sub=12, grip=0.7, seed=1):
        p = np.array(start, float)
        if len(p) != n: q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.linspace(0, q[-1], n); p = np.stack([np.interp(w, q, p[:, c]) for c in range(3)], 1)
        L = length / (n - 1); dt = 1 / FPS / sub; v = np.zeros_like(p); s.P = [p.copy()]; G = np.array([0, 0, -g])
        for i in range(int(math.ceil(sec * FPS)) * sub):
            t = (i + 1) * dt; e = ends(t); pin = e if isinstance(e, dict) else {k: q for k, q in ((0, e[0]), (n - 1, e[1])) if q is not None}; v += (G - drag * v) * dt; o = p; p = p + v * dt; w = np.ones(n)
            for k, q in pin.items(): p[k] = q; w[k] = 0
            for it in range(24):
                for a in (0, 1):
                    d = p[a + 1::2] - p[a:-1:2]; m = len(d); wa, wb = w[a:-1:2][:m], w[a + 1::2][:m]; l = np.linalg.norm(d, axis=1); c = np.where(l > L, (l - L) / np.maximum(l, 1e-9) / np.maximum(wa + wb, 1e-9), 0)[:, None] * d; p[a:-1:2][:m] += c * wa[:, None]; p[a + 1::2][:m] -= c * wb[:, None]
            b = (p[:-2] + p[2:]) / 2 - p[1:-1]; p[1:-1] += stiff * b * w[1:-1, None]
            if floor is not None:
                z = floor(p[:, 0], p[:, 1]) + r; low = p[:, 2] < z; p[low, 2] = z[low]; o = o.copy(); o[low, :2] += grip * (p[low, :2] - o[low, :2])
            v = (p - o) / dt; m = np.linalg.norm(v, axis=1); v *= np.minimum(1, 40 / np.maximum(m, 1e-9))[:, None]
            if (i + 1) % sub == 0: s.P.append(p.copy())
        s.P = np.array(s.P)
    def at(s, t): x = min(max(t * FPS, 0), len(s.P) - 1); i = int(x); j = min(i + 1, len(s.P) - 1); return s.P[i] * (1 - x + i) + s.P[j] * (x - i)


class Grit:
    """dust, drops, crumbs: every one flies on its own free path (no air: the arcs of the Moon) and stays where it lands.
    at = place, dir = main direction, v = speed (m/s), spread 0..1, g = gravity, t0 = when, long = all within this time, col, size in metres; air: slows down"""
    def __init__(s, name, at, dir=(0, 0, 1), v=0.8, spread=0.6, n=300, g=1.62, t0=0.0, long=0.1, col="#8b8781", size=(0.0015, 0.005), seed=1, floor=None, r=0.02, air=0.0, melt=None, rough=0.95):
        q = np.random.default_rng(seed); s.name, s.g, s.air, s.melt = name, g, air, melt; d = np.array(dir, float); d /= np.linalg.norm(d); w = q.normal(size=(n, 3)); w /= np.linalg.norm(w, axis=1)[:, None]; w = d * (1 - spread) + w * spread; w[:, 2] = np.where(d[2] >= 0, np.abs(w[:, 2]), w[:, 2]); w /= np.linalg.norm(w, axis=1)[:, None]
        s.v = w * (v * q.uniform(0.25, 1.0, n) ** 1.0)[:, None]; s.p = np.array(at, float) + np.c_[q.normal(0, r, (n, 2)), np.zeros(n)]; s.t = t0 + q.uniform(0, max(long, 1e-6), n); s.z = q.uniform(*size, n); s.end = np.full(n, 1e9); s.rot = q.uniform(0, 6.283, (n, 3)); s.m = K.mat(name + "_mat", col, rough, vary=0.35, bevel=0)
        if floor is not None:                                         # when does each one land
            for a in np.arange(0, 12, 1 / 48):
                x = s._free(np.full(n, a)); hit = (s.end > 1e8) & (a > 0.02) & (x[:, 2] < floor(x[:, 0], x[:, 1]) + s.z * 0.4) if a > 0 else np.zeros(n, bool); s.end[hit] = a
                if (s.end < 1e8).all(): break
    def _free(s, a):
        a = a[:, None]; k = s.air; G = np.array([0, 0, -s.g])
        if k: e = (1 - np.exp(-k * a)) / k; return s.p + s.v * e + G / k * (a - e)
        return s.p + s.v * a + G * a * a / 2
    def set(s, t):
        """builds the crumbs of the second t"""
        drop(s.name); a = t - s.t; on = a >= 0
        if not on.any(): return
        x = s._free(np.minimum(np.maximum(a, 0), s.end))[on]; z = s.z[on] * (1 if s.melt is None else np.clip(1 - (a[on] - s.melt[0]) / s.melt[1], 0, 1)); ro = s.rot[on] + np.minimum(a[on], s.end[on])[:, None] * (s.rot[on] - 3) * 3
        o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 0.8), (0, 0, -0.8)], float); F = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); c, q = np.cos(ro), np.sin(ro); m = len(x); V = np.empty((m, 6, 3))
        X = o[None] * z[:, None, None]; y = X.copy(); V[..., 0] = c[:, :1] * X[..., 0] - q[:, :1] * X[..., 1]; V[..., 1] = q[:, :1] * X[..., 0] + c[:, :1] * X[..., 1]; V[..., 2] = X[..., 2]; y = V.copy(); V[..., 0] = c[:, 1:2] * y[..., 0] - q[:, 1:2] * y[..., 2]; V[..., 2] = q[:, 1:2] * y[..., 0] + c[:, 1:2] * y[..., 2]; V += x[:, None]
        k = K.Kit(s.name); k.add(V.reshape(-1, 3), (F[None] + 6 * np.arange(m)[:, None, None]).reshape(-1, 3).tolist(), s.m); return k


# ------------------------------------------------------------------ camera
class Cam:
    """keys (second, place, looks at, lens mm[, f-number, focus point]). Between the keys it goes a smooth way"""
    def __init__(s, keys, shake=None):
        s.n = [len(k) for k in keys]; s.w = path([(k[0], *k[1], *k[2], k[3], *(k[4:5] or (9.0,)), *(k[5] if len(k) > 5 else k[2])) for k in keys]); s.shake = shake; a = s.w(keys[0][0]); s.c = E.camera(tuple(a[:3]), tuple(a[3:6]), a[6], a[7], tuple(a[8:11])); s.c.data.clip_start = 0.0005
    def set(s, t):
        a = s.w(t); p, q = Vector(a[:3]), Vector(a[3:6])
        if s.shake: d = np.array(s.shake(t)); p += Vector(d[:3]); q += Vector(d[:3])
        put(s.c, p, q, a[6], a[7], Vector(a[8:11])); return s.c


def put(cam, loc, tgt, lens=None, f=None, focus=None):
    cam.location = loc; E.look_at(cam, tgt)
    if lens: cam.data.lens = lens
    if f: cam.data.dof.aperture_fstop = f; cam.data.dof.focus_distance = max((Vector(focus if focus is not None else tgt) - Vector(loc)).length, 1e-3)


def quake(t, t0, size=0.006, sec=0.5, seed=0):
    """shake of the camera after a hit at t0, for Cam(shake=...)"""
    a = t - t0
    return (0, 0, 0) if a < 0 or a > sec else tuple(size * (1 - a / sec) ** 2 * math.sin(6.283 * w * a + seed + p) for w, p in ((13, 0), (17, 1), (21, 2)))


def eye_flight(cam, actor, u, far=None, tgt=None, lens=None):
    """the flight between his pupil (u = 0) and the whole scene (u = 1), always the same one, so that two scenes can be joined in the black of the eye.
    far, tgt, lens: the camera of the whole scene. He has to look roughly at the camera: gaze about (1, -0.02, 0.02), head turned to it"""
    k = actor.root.to_scale()[0]; W = actor.root @ actor.k.H; G = Vector(actor.pose["gaze"]).normalized(); g = (W.to_3x3() @ (G + Vector((0, -0.05 - actor.pose.get("cross", 0), 0))).normalized()).normalized(); e = actor.eye; far, tgt = Vector(far), Vector(tgt); d0 = 0.104 * k; d1 = (far - e).length; d = d0 * (d1 / d0) ** u; v = soft((u - 0.35) / 0.65)
    p = (e + g * d) * (1 - v) + (e + (far - e).normalized() * d) * v; q0 = (e - p).to_track_quat("-Z", "Y"); q1 = (tgt - far).to_track_quat("-Z", "Y"); cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q0.slerp(q1, v); cam.data.lens = 38 * (1 - v) + lens * v; cam.data.dof.use_dof = u > 0.97


EYE = 40 / FPS                                                     # seconds of one eye flight


def seen(cam, p):
    """where a point is in the picture: x, y from 0 to 1 (0, 0 = top left), and how far away"""
    from bpy_extras.object_utils import world_to_camera_view as W
    q = W(bpy.context.scene, cam, Vector(p)); return q.x, 1 - q.y, q.z
