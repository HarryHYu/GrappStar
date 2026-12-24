"""What the film u_turned_pull needs: one pull of the sand morning with TURNED wheels, as docs/next_version/which_ground/SAND_DAY.pdf, page 3, says it.
The printed test cart with three bottles is dug in to its axles in dry sand; a stick on each wheel, a cross stick over each pair; the helper kneels behind and holds both cross sticks; the one who pulls
takes the four pins out; then the sticks go from ten o'clock to two in four seconds, top end forward, while the cord draws the cart 4 cm; then hands off.
Millimetres in here, x = the way of the pull, hard ground at z = 0, axles at 47.5. True: the cart, wheels, pins (docs/next_version/test_cart), lengths of the sticks, the turn and the 4 cm: the rim runs 10 cm, so it slips 6.
DRAWN, NOT CALCULATED and not tried: gloves, sand, cord (it is 2 m long in the test and shorter here). At 2.5 cm a second no sand flies: the wheels carry it up behind and it slides off."""
import math, os, types
import numpy as np, bpy
from mathutils import Matrix
import gs_env as E, gs_mats as G, gs_models as D, scoopcut as K, finger as FG, shots as S, shot_sandcart as SC, film_q as Q
from shot_mornings import wood_mat

FPS = 24; R, XA, FACE, YW = 47.5, 98.0, 104.8, 96.8; MOVE = 40.0; DX = 655.0                    # DX: the board stands this much further away than in the still cart_sand, just beyond the trench
TRENCH = (-200.0, 1000.0, 250.0); HEAP = (640.0, 820.0, 210.0, 95.0)          # dug 12 cm deep and filled level with dry sand: x from, to, half its width; the heap of damp sand that came out: x, y, radius, height
T = dict(a=0.0, b=3.0, pin1=3.55, out1=4.35, pin2=4.45, out2=5.25, c=5.6, tight=6.2, go=6.6, stop=10.6, near=8.5, d=11.4, end=13.0); HOLD = -200.0     # HOLD: where the helper's hands are on the cross stick, from the middle of the cart


def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def between(s, a, b): return ease((s - a) / (b - a))
_u = np.linspace(0, 1, 400); _v = np.cumsum(np.minimum(1, np.minimum(_u, 1 - _u) / 0.10)); RAMP = (_u, (_v - _v[0]) / (_v[-1] - _v[0]))
def turn(s): """0 before the pull, 1 at its end: even, with a soft beginning and end"""; return float(np.interp((s - T["go"]) / (T["stop"] - T["go"]), RAMP[0], RAMP[1]))
def angle(u): return math.radians(-60.0 + 120.0 * u)
def mat(m): return Matrix(np.asarray(m, float).tolist())


def move(x=0.0, y=0.0, z=0.0): m = np.eye(4); m[:3, 3] = np.array([x, y, z]) / 1000; return m


def roll(a, x0):
    """turned forward by a round the axle at x0 (mm)"""
    c, q = math.cos(a), math.sin(a); m = np.eye(4); m[:3, :3] = [[c, 0, q], [0, 1, 0], [-q, 0, c]]; p = np.array([x0, 0, R]) / 1000; m[:3, 3] = p - m[:3, :3] @ p; return m


def new(f, *a, **k):
    """-> the objects that f makes"""
    old = set(bpy.data.objects); f(*a, **k); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in old]


class Cart:
    def __init__(s):
        Z = np.load(SC.DATA); mats = dict(deck=G.pla("cartdeck", "#3f6f9a", 0.46), wheel=G.pla("cartwheel", "#3a3e45", 0.42), axle=G.pla("cartaxle", "#d8a020", 0.42)); s.fix, s.wheel, s.cross, s.pin = [], [], [], []
        for n in sorted({k.split("|")[0] for k in Z.files}):
            v, f = Z[n + "|v"].astype(float), Z[n + "|f"].astype(np.int64); x0 = XA if n[-2:-1] == "F" else -XA
            if n.startswith("wheel"): a = math.radians(30.0); x, z = v[:, 0] - x0, v[:, 2] - R; v = np.c_[x0 + x * math.cos(a) + z * math.sin(a), v[:, 1], R - x * math.sin(a) + z * math.cos(a)]          # as it stands when the stick is upright: two thin spokes along the stick
            o = D.obj(n, D.mesh(n, v * D.MM, f, mats[n.split("_")[0]], smooth=30), "CART"); (s.wheel.append((o, x0)) if n.startswith("wheel") else s.fix.append(o))
        wood = wood_mat("stick", 1.05); twine = G.plain("jute", "#b08a55", 0.85, 0.2, tex=6.0, bev=0.0)
        for sy in (-1, 1):
            for x0 in (-XA, XA):
                def stick(): b = D.Build(); b.cyl((x0 + 15.5, sy * (FACE + 5.3), R - 40.0), (x0 + 15.5, sy * (FACE + 5.3), R + 280.0), 5.0, wood, seg=32); b.make("stick", "CART")
                def ties():
                    for h in (42.0, -39.0):
                        pts = []
                        for k in range(5): z = R + h + k * 1.7 - 3.4; pts += [(x0 + 15.5 + d, sy * y, z) for d, y in ((-5.9, FACE - 14.8), (-5.9, FACE + 9.5), (-3, FACE + 11), (3, FACE + 11), (5.9, FACE + 9.5), (5.9, FACE - 14.8), (3, FACE - 15.4))]
                        SC.loop_(pts, 0.8, twine)
                s.wheel += [(o, x0) for o in new(stick) + new(ties)]
            def cross():
                y = sy * (FACE + 14.6); b = D.Build(); b.cyl((-XA - 180, y, 0), (XA + 40, y, 0), 5.0, wood, seg=32); b.make("cross", "CART"); t = np.linspace(0, 8 * math.pi, 200)          # longer behind, there the helper holds it
                for x in (-XA, XA): SC.loop_(np.c_[x + (t / (8 * math.pi) - 0.5) * 9, sy * (FACE + 10.0) + 10.4 * np.cos(t), 6.4 * np.sin(t)], 0.8, twine)
            s.cross += new(cross)
        s.fix += new(s.load); p, f = S.stl("pin"); p = p + [-9.0, -4.9, -4.0]; pm = G.pla("cartpin", "#c9481f", 0.42)
        for sx in (1, -1):
            for sy in (-1, 1):
                X = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float) @ np.array([[0, 1, 0], [-sy, 0, 0], [0, 0, sy]], float); v = p @ X.T + [sx * (XA - 28.0), sy * (88.0 + 0.8 + 16.0), R]; s.pin.append((D.obj("pin", D.mesh("pin", v * D.MM, f, pm, smooth=35), "CART"), sx, sy))

    def load(s):
        water = S.clear_mat("water", 1.22, (0.93, 0.98, 0.985, 1), 0.008, (0.86, 0.91, 0.93, 1)); water.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22; pet = S.pet_mat(); cap = G.plain("cap", "#2a66b8", 0.35, coat=0.1)
        zc = 60.0 + 44.2; C = [(-44.3, zc), (44.3, zc), (0.0, zc + math.sqrt(88.6 ** 2 - 44.3 ** 2))]
        for i, ((cy, cz), dx) in enumerate(zip(C, (2.0, -5.0, -1.0))): S.bottle(np.array([dx - 6.0, cy, cz]), i * 1.9, water, cap, pet)
        string = G.rope("twine", "#e3d6b4"); [S.tie(t, 60.0, C, string, -1) for t in S.TIES]; line = G.rope("pullcord", "#e8641a")
        S.braid("eye", [(122.0, 0, 50.0), (115.0, -7.0, 50.0), (106.0, -6.2, 50.0), (106.0, 0, 50.0), (106.0, 6.2, 50.0), (115.0, 7.0, 50.0), (122.0, 0, 50.0)], 1.25, line)
        t = np.linspace(0, 6 * math.pi, 90); S.braid("knot", np.array([125.0, 0, 50.0]) + np.stack([(t / (6 * math.pi) - 0.5) * 7, 2.5 * np.cos(t), 2.5 * np.sin(t)], 1), 1.25, line)

    def set(s, th, d, pins):
        """th: turn of the sticks; d: way of the cart (mm); pins: how far out each is (mm), None = not there"""
        for o in s.fix: o.matrix_world = mat(move(d))
        for o, x0 in s.wheel: o.matrix_world = mat(move(d) @ roll(th, x0))
        for o in s.cross: o.matrix_world = mat(move(*s.top(th, d)))
        for (o, sx, sy), q in zip(s.pin, pins): o.hide_render = q is None; o.matrix_world = mat(move(d, sy * (q or 0.0), 0.0))

    def top(s, th, d):
        """middle of the cross stick (x, 0, z)"""
        return d + 15.5 * math.cos(th) + 270.0 * math.sin(th), 0.0, R - 15.5 * math.sin(th) + 270.0 * math.cos(th)


class Hand:
    """a closed glove of finger.py round something, with a longer sleeve; at: the middle of the fist (mm)"""
    def __init__(s, fingers, back, left, name):
        def make():
            old = set(bpy.data.objects); FG.glove("grip", (88, 8, -22), (0, 0, 0), fingers, back, left=left); last = next(o for o in bpy.data.objects if o not in old and o.name.startswith("sleeve")); q = FG.capsules("sleeve_long", [[((-380, 0, 41), 49.5), ((-1000, 0, 150), 60)]], last.data.materials[0], 4.0, 4); q.matrix_world = last.matrix_world.copy()
        s.o = [(o, np.array(o.matrix_world)) for o in new(make)]

    def set(s, at, tip=0.0):
        """tip: the forearm raised or lowered (degrees, about y)"""
        c, q = math.cos(math.radians(tip)), math.sin(math.radians(tip)); X = np.eye(4); X[:3, :3] = [[c, 0, q], [0, 1, 0], [-q, 0, c]]
        for o, m in s.o:
            o.hide_render = at is None
            if at is not None: o.matrix_world = mat(move(*at) @ X @ m)


class Sand:
    """dry sand (mm): the ground of the still cart_sand, dug in round the wheels; the wheels push it, carry it up behind, and what is too steep slides"""
    D = 2.0
    def __init__(s, seed=5):
        s.S = S.Sand(seed); s.x = np.arange(-300.0, 300.1, s.D); s.y = np.arange(-190.0, 190.1, s.D); s.gx, s.gy = np.meshgrid(s.x, s.y); r = np.random.default_rng(17); s.h0 = s.dug(s.gx, s.gy)
        X = E.graded(420, 1.9, 960, 60000, 1.05); Y = E.graded(60, 1.9, 420, 60000, 1.04); s.mx, s.my = np.meshgrid(X, Y); s.b = s.plain(s.mx, s.my); n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]
        me = D.mesh("sandground", np.c_[s.mx.ravel(), s.my.ravel(), s.b.ravel()] * D.MM, np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4), S.sand_mat(), smooth=0); me.shade_smooth(); me.attributes.new("moist", "FLOAT", "POINT").data.foreach_set("value", (0.60 * s.moist(s.mx, s.my)).ravel().astype(np.float32)); s.top = D.obj("sand", me, "ENV")
        g = S.sand_mat("grain", True); s.sets = []
        for name, k, cx, sx_, sy_, lo, hi, p, sub, sink in (("fine", 330000, 330, 440, 230, 0.30, 1.0, 2.0, 1, (-0.2, 0.5)), ("near", 60000, 0, 130, 75, 0.35, 1.3, 2.5, 1, (-0.1, 0.8)), ("clumps", 700, 80, 380, 300, 1.0, 3.6, 5.0, 2, (-0.3, 0.4))):
            x, y = r.normal(cx, sx_, k), r.normal(0, sy_, k); keep = s.moist(x, y) < 0.5; x, y = x[keep], y[keep]; k = len(x); sz = lo + (hi - lo) * r.random(k) ** p; st = K.Stones(name, k, g, r, sub=sub); s.sets.append((st, x, y, sz, sz * r.uniform(*sink, k)))
        k = 90000; x, y = r.uniform(TRENCH[0] - 60, TRENCH[1] + 60, k), r.choice((-1, 1), k) * r.uniform(TRENCH[2] - 30, TRENCH[2] + 140, k); q = 26000; x[:q], y[:q] = HEAP[0] + r.normal(0, 130, q) * 1.25, HEAP[1] + r.normal(0, 110, q); keep = s.moist(x, y) > 0.5; x, y = x[keep], y[keep]; k = len(x)          # damp grains and little lumps
        sz = 0.35 + 3.0 * r.random(k) ** 12; st = K.Stones("damp", k, K.sand_mat("damp_grain", "grain"), r, sub=1); pal = np.array([K.rgb(c) for c in ("#9c8562", "#8b7452", "#ae9771", "#7a6445", "#bda682")]); st.tone(np.clip(pal[r.integers(0, 5, k)] * r.uniform(0.85, 1.12, k)[:, None], 0, 0.95)); s.sets.append((st, x, y, sz, sz * r.uniform(-0.3, 0.4, k)))
        # grains that ride up on the rim behind the wheel and fall off again
        k = 2400; s.rk = r.integers(0, 4, k); s.rt = r.random(k); s.ry = r.uniform(-7.0, 7.0, k); s.ra = np.radians(r.uniform(4, 34, k)) * r.random(k) ** 0.5; s.rs = 0.4 + 1.0 * r.random(k) ** 2.5; s.ride = K.Stones("riding", k, g, r, sub=1); s.reset()

    def board(s, x, y, h):
        """the board lies in the sand"""
        x0, x1, y0, y1 = S.BOARD; b = np.maximum(np.maximum(x0 + DX - x, x - x1 - DX), np.maximum(y0 - y, y - y1)); w = np.clip(1 - b / 45.0, 0, 1); w = w * w * (3 - 2 * w); return h * (1 - w) + np.where(b < 0, 28.0, 33.0) * w

    def zones(s, x, y):
        """how much a place belongs to the filled trench, to the border of damp sand along its long sides, to the heap"""
        n = 1.0 * s.S.noise(s.S.a, x * 0.9 + 300, y * 0.9, 0.004); m = s.S.noise(s.S.a, x * 2.1, y * 2.1 + 900, 0.004); ss = lambda a: (lambda q: q * q * (3 - 2 * q))(np.clip(a, 0, 1)); ay = np.abs(y)
        along = np.maximum(TRENCH[0] - x, x - TRENCH[1]); tr = ss(0.5 - np.maximum(along, ay - TRENCH[2]) / 14.0 - 0.35 * m); edge = ss(0.5 - (np.abs(ay - TRENCH[2] - 50.0) - 46.0 - 9.0 * n) / 14.0 - 0.4 * m) * ss(0.5 - (along - 10.0 * n) / 30.0) * (1 - tr)
        d = np.hypot((x - HEAP[0]) / 1.25, y - HEAP[1]) / HEAP[2]; return tr, edge, np.clip(1.0 - d - 0.10 * n, 0, 1), d

    def plain(s, x, y):
        """a thin dry layer with ripples of the wind; in it the trench, filled level; damp sand beside it and in a heap behind"""
        tr, edge, hp, _ = s.zones(x, y); a, b, c = s.S.noise(s.S.a, x * 1.5, y * 1.5 + 700, 0.004), s.S.noise(s.S.b, x * 0.6, y * 0.6, 0.0015), s.S.noise(s.S.b, x, y, 0.0015)
        level = S.SAND + 1.3 * a + 0.5 * b + 0.25 * c; damp = S.SAND + 3.0 + 2.2 * a + 1.0 * b + 0.4 * c; h = s.S.base(x, y); h = h * (1 - edge) + damp * edge; h = h * (1 - tr) + level * tr
        return s.board(x, y, h * (1 - 0.8 * np.clip(hp * 6, 0, 1)) + 0.8 * S.SAND * np.clip(hp * 6, 0, 1) + HEAP[3] * hp ** 0.85 + 4.0 * a * np.clip(hp * 4, 0, 1))

    def moist(s, x, y): _, edge, hp, d = s.zones(x, y); return np.maximum(edge, np.clip((1.05 - d) / 0.08, 0, 1))

    def dug(s, x, y):
        """what digging in changed: sand pushed up to the axles round each wheel, the belly free"""
        lump = s.S.noise(s.S.b, x * 1.7, y * 1.7, 0.0015); h = np.zeros_like(x)
        for sy in (-1, 1):
            for wx in (-XA, XA): d = np.hypot((x - wx) / 62.0, (y - sy * YW) / 34.0); h += 7.0 * np.exp(-(d ** 4)) * (1 + 0.25 * lump) + 2.5 * np.exp(-((d - 1.15) / 0.25) ** 2) * (1 + 0.5 * lump)
        return h

    def reset(s): s.i, s.h, s.u = 0, s.h0.copy(), 0.0

    def step(s, u0, u1):
        d0, d1 = MOVE * u0, MOVE * u1; slip = (R * math.radians(120.0) - MOVE) * (u1 - u0); h = s.h
        for wx in (-XA, XA):
            for sy in (-1, 1):
                x, y = s.gx - wx - d1, s.gy - sy * YW; w = np.exp(-(y / 11.0) ** 4); front = np.exp(-((x - 44.0) / 11.0) ** 2) * w; back = np.exp(-((x + 60.0) / 15.0) ** 2) * w; hole = np.exp(-((x + 40.0) / 12.0) ** 2) * w
                h += front * (d1 - d0) * 0.16 - np.exp(-((x - 22.0) / 14.0) ** 2) * w * slip * 0.10; h += back * slip * 0.30 - hole * (d1 - d0) * 0.10          # a little heap in front, a bigger one behind where the slipping rim brings the sand
        lim = s.D * math.tan(math.radians(33.0))
        for _ in range(10):
            for ax in (0, 1):
                a, b = (h[:-1], h[1:]) if ax == 0 else (h[:, :-1], h[:, 1:]); g = b - a; e = np.sign(g) * np.clip(np.abs(g) - lim, 0, None) * 0.24; a += e; b -= e

    def z(s, x, y):
        u, v = np.clip((x - s.x[0]) / s.D, 0, len(s.x) - 1.001), np.clip((y - s.y[0]) / s.D, 0, len(s.y) - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; h = s.h
        q = h[j, i] * (1 - a) * (1 - b) + h[j, i + 1] * a * (1 - b) + h[j + 1, i] * (1 - a) * b + h[j + 1, i + 1] * a * b; return q * ((x > s.x[0]) & (x < s.x[-1]) & (y > s.y[0]) & (y < s.y[-1]))

    def level(s, x, y): return s.plain(x, y) + s.z(x, y)

    def set(s, u, sec):
        if u < s.u: s.reset()
        while s.u < u - 1e-9: v = min(u, s.u + 0.01); s.step(s.u, v); s.u = v
        if not hasattr(s, "pb"): s.pb = [s.plain(q[1], q[2]) for q in s.sets]
        me = s.top.data; me.vertices.foreach_set("co", (np.c_[s.mx.ravel(), s.my.ravel(), (s.b + s.z(s.mx, s.my)).ravel()] * D.MM).astype(np.float32).ravel()); me.update()
        for (st, x, y, sz, dz), b in zip(s.sets, s.pb): st.set(np.c_[x, y, b + s.z(x, y) + dz] * D.MM, sz / 1000)
        # riding: born at the part rt of the turn, up along the rim by ra, then it falls
        d = MOVE * u; wx = np.where(s.rk < 2, XA, -XA) + d; y = np.where(s.rk % 2, 1, -1) * YW + s.ry; g0 = s.level(wx - R - 2.0, y); a0 = np.arcsin(np.clip((g0 - 2.0 - R) / R, -0.95, 0.95)); gone = (u - s.rt) * math.radians(120.0); a = a0 + np.clip(gone, 0, s.ra)
        x, z = wx - (R + 0.6) * np.cos(a), R + (R + 0.6) * np.sin(a); born = T["go"] + (T["stop"] - T["go"]) * (s.rt + s.ra / math.radians(120.0)); f = np.clip(sec - born, 0, 0.6); z = z - 0.5 * 9810.0 * f * f; x = x - 14.0 * np.minimum(f, 0.09) / 0.09; low = s.level(x, y) + 0.3 * s.rs; z = np.where(f > 0, np.maximum(z, low), z)
        s.ride.set(np.c_[x, y, z] * D.MM, np.where((u > s.rt) & (s.rt < 0.995), s.rs, 0.0) / 1000)


class Front:
    """board, scale with its dark display, towel, cord, and the hand that pulls"""
    def __init__(s, sand):
        o = new(S.board_scale, 50.0); s.still, s.go = [], []
        for q in o:
            n = q.name.split(".")[0]
            if n in ("stone", "screw"): q.hide_render = True; continue
            (s.still if n in ("board", "ruler", "tick", "peg") else s.go).append(q)
        for q in s.still: q.matrix_world = mat(move(DX))
        s.line = G.rope("pullcord", "#e8641a"); s.sand = sand; s.cx = 600.0
        cord = lambda x, y: np.maximum(sand.level((x + s.cx / 1000) * 1000, y * 1000), 53.0 * np.exp(-(y / 0.022) ** 2)) / 1000 + 0.0012; Q.cloth("towel", "#7f97a8", s.cx / 1000, 0.0, 0.15, 0.26, cord, 3)

    def set(s, d, tight):
        for q in s.go: q.matrix_world = mat(move(DX + d - 6.0 * (1 - tight)))
        for q in [q for q in bpy.data.objects if q.name.startswith("rope")]: me = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(me)
        a = np.array([123.0 + d, 0, 50.0]); b = np.array([440.0 - 25.0 + DX + d - 6.0 * (1 - tight), 14.0, 50.0]); u = np.linspace(0, 1, 260)[:, None]; p = a + (b - a) * u; sag = (1 - tight) * 5.5 * np.sin(math.pi * u[:, 0]); p[:, 2] = np.maximum(p[:, 2] - sag, s.sand.level(p[:, 0], p[:, 1]) + 1.4); D.line_obj("rope", p, "CART", 2.5, m=s.line)

    def strap(s, d, tight): return np.array([440.0 + 172.0 + DX + d - 6.0 * (1 - tight), 14.0, 50.0])


def scene(tall, cam_key, OPT):
    sand = Sand(); cart = Cart(); front = Front(sand)
    right, left = Hand((0.50, 0.10, -0.86), (0.0, -1.0, 0.1), False, "right"), Hand((0.50, -0.10, -0.86), (0.0, 1.0, 0.1), True, "left")
    puller = Hand((-0.15, -0.72, -0.68), (-0.1, 0.6, 0.8), True, "puller"); picker = Hand((-0.80, 0.30, -0.52), (-0.45, 0.25, 0.86), False, "picker")
    E.sun_sky(float(OPT.get("az", 318.0)), float(OPT.get("el", 17.0)), float(OPT.get("sun", 4.6)), 0.9, warm=(1.0, 0.80, 0.60)); c = bpy.context.scene.cycles; c.max_bounces, c.transmission_bounces, c.glossy_bounces = 12, 12, 6
    cam = E.camera((1, -1, 0.5), (0, 0, 0), 50, 7.1, (0, 0, 0))

    def fr(i):
        s = i / FPS; u = turn(s); th = angle(u); d = MOVE * u; tight = between(s, T["c"] + 0.1, T["tight"]); sand.set(u, s); near = [between(s, T["pin1"], T["out1"]) * 75.0, between(s, T["pin2"], T["out2"]) * 75.0]; later = None if s >= T["c"] else 0.0
        cart.set(th, d, [later if s >= T["c"] else near[0] if s < T["out1"] + 0.06 else None, later, later if s >= T["c"] else near[1], later]); front.set(d, tight)
        x, _, z = cart.top(th, d); hold = s < T["d"]
        for h, sy in ((right, -1), (left, 1)): h.set((x + HOLD, sy * (FACE + 14.6), z) if hold else None, -14.0 * u)
        puller.set(tuple(front.strap(d, tight)) if (T["c"] <= s < T["d"]) else None)
        if T["b"] <= s < T["c"]:                                     # the pins: the fist holds the lever and draws it straight out
            a = (XA - 28.0, near[0]) if s < T["out1"] + 0.06 else (-XA + 28.0, near[1]); picker.set((a[0], -(FACE + 9.0 + a[1]), R + 16.0))
        else: picker.set(None)
        k = lambda n, dflt: tuple(float(q) for q in OPT[n].split(",")) if n in OPT else dflt
        if s < T["b"]: v = s / T["b"]; pos, tgt, lens = ((1.96 - 0.06 * v, -0.80, 0.70), (0.50, 0.03, 0.10), 40) if not tall else ((1.98 - 0.06 * v, -0.62, 1.10), (0.56, 0.0, 0.10), 44)
        elif s < T["c"]: v = (s - T["b"]) / (T["c"] - T["b"]); pos, tgt, lens = ((-0.08 - 0.06 * v, -0.82, 0.30), (0.02 - 0.04 * v, -0.07, 0.10), 45) if not tall else ((-0.10 - 0.06 * v, -0.86, 0.46), (0.02 - 0.04 * v, -0.07, 0.13), 38)
        elif s < T["near"]: v = between(s, T["c"], T["near"]); pos, tgt, lens = ((0.00 + 0.03 * v, -1.68, 0.76), (0.385, 0.02, 0.11), 34) if not tall else ((2.04 - 0.05 * v, -0.92, 1.26), (0.57, 0.0, 0.13), 37)
        elif s < T["d"]: v = between(s, T["near"], T["stop"]); pos, tgt, lens = ((-0.30 + 0.03 * v, -0.56, 0.17), (-0.02 + 0.03 * v, -0.08, 0.075), 42) if not tall else ((-0.32 + 0.03 * v, -0.62, 0.27), (0.0 + 0.03 * v, -0.08, 0.13), 38)
        else: v = (s - T["d"]) / (T["end"] - T["d"]); pos, tgt, lens = ((-0.44 + 0.03 * v, -0.62, 0.30), (0.03, -0.04, 0.10), 42) if not tall else ((-0.50 + 0.03 * v, -0.66, 0.46), (0.04, -0.03, 0.15), 38)
        cam_key(cam, k("cam", pos), k("tgt", tgt), float(OPT.get("lens", lens)), k("focus", (tgt[0], -0.10, 0.08)))
    return fr


if __name__ == "__main__":                                         # python turnedpull.py: writes the times and the turn for the sound (sounds/tracks.py), after every change of T or turn()
    np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "turn_film.npz"), names=np.array(list(T)), times=np.array(list(T.values())), turn=np.array([turn(i / FPS) for i in range(int(T["end"] * FPS) + 1)], np.float32))
