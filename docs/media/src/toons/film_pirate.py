"""The pirate at sea and the same man on a cart: pi1b_stuck, pi2_throw, pi3_pull, ca1_cart.
The sea is one function of place and time (Sea.h), the boat rides on that same function. Everything that follows late (hat, coat, sail) is a small damped spring, worked out once for the whole shot."""
import math
from anim import *
from film import shot
import scenes as Q

TAU = 2 * math.pi
gauss = lambda x: np.exp(-np.asarray(x, float) ** 2)


# ================================================================== the sea
class Sea:
    """waves = sum of many small ones; h(x, y, t) is the height. extra(x, y, t) -> (height, foam) for rings, bow wave ...
    fine = (x0, x1, y0, y1): where the net is close (step), outside it gets wider up to the horizon"""
    def __init__(s, fine=(-3, 3, -2.6, 2.6), step=0.045, amp=0.020, seed=3, n=64, wind=205, extra=None, hull=None):
        r = np.random.default_rng(seed); L = 0.45 * (11 / 0.45) ** (np.arange(n) / (n - 1)) * r.uniform(0.94, 1.06, n); a = np.radians(wind) + r.normal(0, 0.55, n); k = TAU / L; s.kx, s.ky = (k * np.cos(a)).astype(np.float32), (k * np.sin(a)).astype(np.float32); s.w = np.sqrt(9.81 * k); s.ph = r.uniform(0, TAU, n); A = L ** 0.95 * np.exp(-(L / 7.0) ** 2); s.a = (amp * A / math.sqrt((A ** 2).sum() / 2)).astype(np.float32); s.L = L; s.ex, s.hull = extra, hull
        def ax(a, b):
            q = list(np.arange(a, b + step, step)); st = step; hi = []; x = q[-1]
            while x < 1500: st *= 1.065; x += st; hi.append(x)
            st = step; x = q[0]; lo = []
            while x > -1500: st *= 1.065; x -= st; lo.append(x)
            return np.array(lo[::-1] + q + hi)
        X, Y = ax(*fine[:2]), ax(*fine[2:]); gx, gy = np.meshgrid(X, Y); dx, dy = np.meshgrid(np.gradient(X), np.gradient(Y)); s.x, s.y = gx.ravel().astype(np.float32), gy.ravel().astype(np.float32); st = np.maximum(dx, dy).ravel(); s.wt = np.clip(L[None] / st[:, None] / 2.5 - 1.0, 0, 1).astype(np.float32) * s.a; s.live = [np.nonzero(s.wt[:, j] > 0)[0] for j in range(n)]
        nx, ny = len(X), len(Y); i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]; f = np.stack([i, i + 1, i + nx + 1, i + nx], -1).reshape(-1, 4); s.me = E.mesh("sea", np.c_[s.x, s.y, 0 * s.x], f, water(), smooth=0); s.me.shade_smooth(); s.at = s.me.attributes.new("foam", "FLOAT", "POINT"); s.ob = E.obj("sea", s.me, "ENV"); s.w_node = [q for q in s.me.materials[0].node_tree.nodes if q.type == "VALUE"][0]
        print("sea", len(s.x), "points")
    def h(s, x, y, t, short=0.0):
        """height of the waves; short: leaves out waves shorter than this"""
        x, y = np.asarray(x, float), np.asarray(y, float); on = s.L >= short; return (s.a[on] * np.cos(x[..., None] * s.kx[on] + y[..., None] * s.ky[on] - s.w[on] * t + s.ph[on])).sum(-1)
    def ride(s, x, y, t, k=0.8):
        """how a boat at x, y lies on the water: height, pitch and roll in degrees"""
        X, Y = np.meshgrid((-0.8, 0, 0.8), (-0.4, 0, 0.4)); z = s.h(x + X, y + Y, t, 0.9); return z.mean(), -k * math.degrees(math.atan((z * X).sum() / (X * X).sum())), k * math.degrees(math.atan((z * Y).sum() / (Y * Y).sum()))
    def set(s, t, cx=0.0, B=None):
        """builds the water of the second t round x = cx; B: the boat (the water inside it is pushed down)"""
        z = np.zeros(len(s.x), np.float32); mx, my = z.copy(), z.copy()
        for j in range(len(s.L)):
            q = s.live[j]; p = s.x[q] * s.kx[j] + s.y[q] * s.ky[j] + np.float32((cx * s.kx[j] - s.w[j] * t + s.ph[j]) % TAU); c = s.wt[q, j] * np.cos(p); d = -0.8 * s.wt[q, j] * np.sin(p) * s.L[j] ** 0 ; k = TAU / s.L[j]; z[q] += c; mx[q] += d * s.kx[j] / k; my[q] += d * s.ky[j] / k
        x, y = s.x + cx, s.y; fo = np.zeros(len(x), np.float32); near = np.abs(s.x) < 14
        if s.ex: a, b = s.ex(x[near], y[near], t); z[near] += a; fo[near] = b
        if B is not None:
            I = np.array(B.inverted()); q = np.nonzero((np.abs(x - B.translation.x) < 1.3) & (np.abs(y - B.translation.y) < 0.8))[0]; P = np.c_[x[q] + mx[q], y[q] + my[q], z[q], np.ones(len(q))] @ I.T; w = half(P[:, 0]); inn = np.clip((w - 0.03 - np.abs(P[:, 1])) / 0.08, 0, 1) * np.clip((0.99 - np.abs(P[:, 0])) / 0.10, 0, 1); z[q] -= 0.30 * inn
        s.me.vertices.foreach_set("co", np.c_[s.x + cx + mx, s.y + my, z].astype(np.float32).ravel()); s.at = s.me.attributes["foam"]; s.at.data.foreach_set("value", np.clip(fo, 0, 1.5).astype(np.float32)); s.me.update(); s.w_node.outputs[0].default_value = t


def half(x):
    """half width of the boat a little above the water, own x"""
    t = np.clip(np.asarray(x, float) / 2.1, -0.5, 0.5); return np.where(np.abs(x) < 1.05, 0.90 * 0.50 * np.maximum(0, 1 - np.maximum(0, (t + 0.08) / 0.58) ** 2.3) * (0.80 + 0.20 * np.minimum(1, (t + 0.5) / 0.3)), 0)


def water():
    m = bpy.data.materials.new("water"); m.use_nodes = True; nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; N = nt.nodes.new; L = nt.links.new
    def ma(op, *a, clamp=False):
        n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, q in enumerate(a): L(q, n.inputs[i]) if hasattr(q, "links") else setattr(n.inputs[i], "default_value", q)
        return n.outputs[0]
    def noise(sc, det, speed, drift=0.0):                                   # speed counts in own time of the noise (Blender multiplies it by the scale); drift: the ripples run with the wind (m/s), so that neighbouring pictures fit together and nothing shimmers
        n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; L(ma("MULTIPLY", t, speed / sc), n.inputs["W"]); c = N("ShaderNodeCombineXYZ"); L(ma("MULTIPLY", t, 0.9 * drift), c.inputs[0]); L(ma("MULTIPLY", t, 0.42 * drift), c.inputs[1]); v = N("ShaderNodeVectorMath"); L(pos, v.inputs[0]); L(c.outputs[0], v.inputs[1]); L(v.outputs[0], n.inputs["Vector"]); return n.outputs[0]
    t = N("ShaderNodeValue").outputs[0]; pos = N("ShaderNodeNewGeometry").outputs["Position"]; sp = N("ShaderNodeSeparateXYZ"); L(pos, sp.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.09; mr.inputs["From Max"].default_value = 0.14; L(sp.outputs["Z"], mr.inputs["Value"])
    def mix_(f, a, c):
        x = N("ShaderNodeMix"); x.data_type = "RGBA"; i = [q for q in x.inputs if q.type == "RGBA"]; L(f, x.inputs[0]); [L(q, j) if hasattr(q, "links") else setattr(j, "default_value", (*q, 1)) for q, j in ((a, i[0]), (c, i[1]))]; return [q for q in x.outputs if q.type == "RGBA"][0]
    col = mix_(mr.outputs[0], (0.004, 0.045, 0.075), (0.03, 0.26, 0.30)); a = N("ShaderNodeAttribute"); a.attribute_name = "foam"; fo = a.outputs["Fac"]; br = noise(7.0, 3.0, 0.5); fm = ma("MULTIPLY", ma("SUBTRACT", ma("ADD", fo, br), 0.86), 6.0, clamp=True)
    L(mix_(fm, col, (0.86, 0.93, 0.95)), b.inputs["Base Color"]); L(ma("ADD", 0.06, ma("MULTIPLY", fm, 0.6)), b.inputs["Roughness"]); b.inputs["IOR"].default_value = 1.33
    hgt = ma("ADD", ma("MULTIPLY", noise(8.0, 3.0, 0.20, 0.07), 1.0), ma("MULTIPLY", noise(1.3, 3.0, 0.20, 0.12), 3.2)); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.24; bp.inputs["Distance"].default_value = 0.05; L(hgt, bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); return m


# ================================================================== the boat with a living sail
class Boat:
    """K.boat without its stiff sail and flag; these are made anew for every picture"""
    def __init__(s):
        s.k = K.boat(Matrix()); s.root = s.k.root; keep = []
        for o in s.k.parts:
            if any(m.name in ("toon_sail", "toon_patch", "toon_felt", "toon_bone") for m in o.data.materials): bpy.data.objects.remove(o)
            else: keep.append(o)
        s.k.parts = keep; fe = K.mat("iron", "#3b4148", 0.45, 0.75); s.k.tube([(1.0, -0.06 + 0.052 * math.sin(a), 0.500 + 0.07 * (1 - math.cos(a)) * 0.62) for a in np.radians(np.linspace(-150, 150, 11))], 0.011, fe, 6)
    def set(s, B, t, belly=0.0, gust=0.0, sway=0.0, flap=0.0, wind=0.0):
        """belly: whole sail filled 0..1; gust: a dent blown in at the height of his mouth; sway: lower edge swings; flap: small quick waves; wind: how far the flag stands out"""
        s.root.matrix_basis = B; drop("cloth"); k = K.Kit("cloth", B.copy(), 5); sail = K.mat("sail", "#efe3c4", 0.9); n, m = 11, 10
        def at(u, v):                                                      # u 0..1 across, v 0..1 downwards
            free = v ** 1.3; full = min(belly + 0.6 * gust, 1); lim = 1 - full; y = (-0.40 + 0.80 * u) * (0.93 + (0.12 * full - 0.13 * lim) * v); x = 0.565 + full * 0.12 * math.sin(math.pi * v) + lim * free * 0.034 * math.sin(u * 15.0 + 0.7) + gust * 0.21 * math.exp(-((u - 0.5) / 0.26) ** 2 - ((v - 0.42) / 0.28) ** 2) + sway * free * (1 + 0.25 * math.sin(u * 5)) + flap * 0.022 * free * math.sin(u * 9 - t * 31) + 0.004 * free * math.sin(t * 1.7 + u * 4)
            z = 1.40 - 0.72 * v * (1 - 0.05 * full) + (0.035 * (round(u * (n - 1)) % 2) if v > 0.99 else 0); return Vector((x, y, z))
        v = [at(i / (n - 1), j / (m - 1)) for j in range(m) for i in range(n)]; o = k.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m - 1) for i in range(n - 1)], sail); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = 0.008
        c = at(0.68, 0.50); du, dv = at(0.74, 0.50) - at(0.62, 0.50), at(0.68, 0.44) - at(0.68, 0.56); nn = du.cross(dv).normalized(); ex = du.normalized(); ez = nn.cross(ex); M = Matrix((ex, ez, nn)).transposed().to_4x4(); M.translation = c + nn * 0.012; k.box(0.17, 0.15, 0.012, K.mat("patch", "#b8322c"), M @ R("Z", 12))
        # flag: hangs down when there is no wind
        fl = K.mat("felt", "#1b1a20", 0.85); a = 1.13 - 0.95 * wind; d = Vector((-math.cos(a), 0, -math.sin(a))); e = Vector((-math.sin(a) * 0.45, 0, math.cos(a) * 0.55 + 0.45)).normalized() * 0.19; f0 = Vector((0.50, 0, 1.53))
        def fa(u, w): p = f0 + d * 0.34 * u + e * w; p.y += 0.030 * math.sin(u * 5.5 + t * (1.4 + 7 * wind)) * (0.25 + u) + 0.05 * u * math.sin(t * 0.9) * (1 - wind); return p
        v = [fa(i / 7, w) for w in (1, 0) for i in range(8)]; o = k.add(v, [(i, i + 1, 9 + i, 8 + i) for i in range(7)], fl); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = 0.008; bone = K.mat("bone", "#f2eee2", 0.6); c = fa(0.5, 0.5); ex = (fa(0.42, 0.5) - fa(0.58, 0.5)).normalized(); ez = (fa(0.5, 0.7) - fa(0.5, 0.3)).normalized(); ny = ez.cross(ex).normalized(); ez = ex.cross(ny); M = Matrix((ex, ny, ez)).transposed().to_4x4(); M.translation = c
        for sg in (1, -1): X = M @ T(0, sg * 0.010, 0.012); k.ball((0.066, 0.012, 0.056), bone, X, 2, 0); k.box(0.066, 0.018, 0.036, bone, X @ T(0, 0, -0.058)); [k.ball((0.018, 0.006, 0.019), fl, X @ T(q, sg * 0.011, 0.0), 1, 0) for q in (-0.026, 0.026)]; k.ball((0.007, 0.006, 0.011), fl, X @ T(0, sg * 0.011, -0.026), 1, 0)


# ================================================================== the man, with hat and coat that follow late
def head_of(p): B = T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); return B, B @ T(0, 0, 0.52) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])


class Lag:
    """a weight on a spring that runs after f(t) (a row of numbers); at(t) = how far it is behind"""
    def __init__(s, f, sec, hz=2.2, damp=0.35, rate=120):
        w = TAU * hz; dt = 1 / rate; x = np.array(f(0), float); v = 0 * x; s.r, s.d = rate, []
        for i in range(int(sec * rate) + 2):
            q = np.array(f(i * dt), float); s.d.append(x - q); v += (w * w * (q - x) - 2 * damp * w * v) * dt; x = x + v * dt
        s.d = np.array(s.d)
    def at(s, t): x = min(max(t * s.r, 0), len(s.d) - 1.001); i = int(x); return s.d[i] * (1 - x + i) + s.d[i + 1] * (x - i)


EXTRA = dict(bl=0.0, br=0.0, smile=0.0, hx=0.0, hy=0.0, hz=0.0, hl=0.0)      # left / right eyebrow raised (0..1), smile (moustache tips up), hat turned by hand (degrees), hat lifted


class Man(Actor):
    """lag: follows his head and hips in the world (made with .late()), so hat and coat come after him"""
    lag = None
    def late(s, keys, root, sec, k=1.0):
        s.sc = k
        def f(t): p = keys(t); M = root(t); B, H = head_of(p); a = (M @ H).translation / k; b = (M @ B).translation / k; e = (M.to_3x3() @ H.to_3x3() @ Vector((1, 0, 0))); return (*a, *b, 0.25 * math.atan2(e.y, e.x), 0.25 * e.normalized().z)
        s.lag = Lag(f, sec, 2.3, 0.30); return s
    def set(s, p, root, t=0.0, hat=None):
        d = s.lag.at(t) if s.lag else np.zeros(8); B, H = head_of(p); I = (root @ H).to_3x3().normalized().inverted(); q = I @ Vector(d[:3]); cl = lambda v, m: m * math.tanh(v / m); tilt = cl(-q.x * 190 - d[7] * 90, 22); tilt = cl(tilt, 6 if p.get("fit") else p["hatmax"]) if (p.get("fit") or p.get("hatmax")) and tilt > 0 else tilt; lift = cl(max(q.z, 0) * 0.5, 0.10) + p.get("hl", 0)
        if p.get("clear"): lift = max(lift, 0.341 + 0.0892 * (1 + 0.16 * p["wide"]) - 0.405 - 0.186 * math.tan(math.radians(5 - tilt - p.get("hy", 0))))      # the hat never sits lower than on his eyelids
        hm = T(0, 0, lift) @ R("Z", cl(d[6] * 160, 24) + p.get("hz", 0)) @ R("Y", tilt + p.get("hy", 0)) @ R("X", cl(q.y * 190, 20) + p.get("hx", 0)); o1, o2 = K.tricorn, K.strawhat; pv = T(0, 0, 0.02)
        wrap = lambda f: (lambda k, M: f(k, M @ pv @ hm @ pv.inverted()))
        K.tricorn, K.strawhat = wrap(o1), wrap(o2)
        p = {**p, "brim": (tilt + p.get("hy", 0), lift)}
        try: Actor.set(s, p, root)
        finally: K.tricorn, K.strawhat = o1, o2
        k = s.k; hair = K.colours()["hair"]; mine = [o for o in k.parts if o.data.materials and o.data.materials[0] == hair]
        for o, sg, up_ in zip([o for o in mine if len(o.data.vertices) == 16], (1, -1), (p.get("bl", 0), p.get("br", 0))):
            if up_: o.matrix_basis = H @ T(0, 0, 0.055 * up_) @ H.inverted() @ o.matrix_basis @ R("X", sg * -9 * up_)
        sm = p.get("smile", 0); tips = [o for o in mine if len(o.data.vertices) == 30]
        for o, sg, out in zip(tips, (1, 1, -1, -1), (0, 1, 0, 1)):
            if sm: c = T(0.262, sg * 0.05, 0.17); o.matrix_basis = H @ c @ R("X", sg * (13 + 9 * out) * sm) @ c.inverted() @ H.inverted() @ o.matrix_basis
        if s.outfit == "pirate":                                           # the tails of the coat swing
            w = (root @ B).to_3x3().normalized().inverted() @ Vector(d[3:6]); w = Vector((cl(w.x * 1.1, 0.10), cl(w.y * 1.1, 0.10), 0)); IB = B.inverted()
            for o in k.parts[1:5]:
                M = IB @ o.matrix_basis; Mi = M.inverted()
                for v in o.data.vertices:
                    q = M @ v.co
                    if q.z < 0.02: u = (0.02 - q.z) / 0.22; q += w * u * u + Vector((q.x, q.y, 0)) * 0.10 * u * u; v.co = Mi @ q
        if s.outfit == "farmer" or p.get("fit"):                                           # his hair is an open shell: close it towards the face, or one looks into the dark inside
            v, f = [], []
            for sg in (1, -1):
                o = len(v)
                for r, z in ((0.247, 0.150), (0.252, 0.32), (0.236, 0.42), (0.165, 0.505), (0.05, 0.545)): y = 0.225 * math.sqrt(max(1 - (0.050 / 0.232) ** 2 - ((z - 0.265) / 0.262) ** 2, 0)); v += [(r * math.cos(math.radians(78)), sg * r * math.sin(math.radians(78)) * 0.97, z), (0.050, sg * y * 0.88, min(z, 0.52))]
                f += [(o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2) for j in range(4)]
            k.add(v, f, hair, H)
        return s


def bezier(a, b, c, d, n):
    u = np.linspace(0, 1, n)[:, None]; a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); return a * (1 - u) ** 3 + 3 * b * u * (1 - u) ** 2 + 3 * c * u * u * (1 - u) + d * u ** 3


def coil(c, r, turns, h=0.012, n=14, seed=1):
    """rope lying in rings"""
    a = np.linspace(0, TAU * turns, max(int(turns * n), 4)); g = np.random.default_rng(seed); q = r * (1 + 0.16 * np.sin(a * 0.37 + seed) + 0.10 * np.sin(a * 1.13)); return np.c_[c[0] + q * np.cos(a), c[1] + 0.8 * q * np.sin(a), c[2] + h * a / TAU]


def fly_out(i): return lin((i - 4) / 35)                                  # pictures 0 to 4: u = 0, picture 39: u = 1
def fly_in(i, n): return 1 - lin((i - (n - 40)) / 35)                     # the last 5 pictures: u = 0
def flight(cam, him, u, t):
    a = cam.w(t); eye_flight(cam.c, him, u, a[:3], a[3:6], a[6])


FAR = (6.90, -15.20, 1.95), (1.00, 0.44, 0.55)                          # first camera of pi1b: place, looks at (sp7_still ends with the same picture)
def light(): Q.blue_sky(-52, 40, 4.6, 0.95); bpy.context.scene.cycles.adaptive_min_samples = 5
DROP = "#e4f3f7"


def look(p, H, tgt):
    """gaze (own space of the head) towards a point"""
    return tuple((H.inverted() @ Vector(tgt) - Vector((0.19, 0, 0.33))).normalized())


# ================================================================== pi1b
@shot("pi1b_stuck", spp=16, noise=0.05, quick=[(19, 38, 4), (49, 54, 4), (50, 52, 8), (77, 80, 4), (92, 97, 4), (105, 108, 4)])      # camera rushes in, he blows, arms fall, turns to us, hat goes back
def pi1b(o):
    """alone on a flat sea, no wind: stuck like Spirit. He blows into his own sail. Nothing. Hm? Ha!"""
    sea = Sea(amp=0.011); boat = Boat(); him = Man("pirate", "him"); sec = 5.5; light()
    base = dict(EXTRA, fit=True, L=(-0.06, 0.40, 0.60), R=(-0.06, -0.40, 0.60), fL=(0.03, 0.15, 0), fR=(-0.05, -0.15, 0))
    keys = Keys([(0.0, dict(hip=(-0.03, 0, 0.485), lean=(0, 3, 0), head=(0, -10, 0), brow=14, lid=0.30, gaze=(1, 0, 0.12), L=(0.02, 0.38, 0.56), R=(0.02, -0.38, 0.56))),
        (1.10, dict(hip=(-0.03, 0, 0.480), lean=(0, 5, 0), head=(0, -14, 0))),
        (1.30, dict(hip=(-0.02, 0, 0.475), lean=(0, 5, 0), head=(0, -4, 0), brow=2, lid=0.22, gaze=(1, 0, -0.02))),
        (1.86, dict(hip=(-0.05, 0, 0.51), lean=(0, -17, 0), head=(0, -6, 0), puff=1.0, browz=0.010, brow=12, lid=0.04, wide=0.5, L=(-0.20, 0.44, 0.74), R=(-0.20, -0.44, 0.74))),
        (2.02, dict(lean=(0, -19, 0), puff=1.08)),
        (2.18, dict(hip=(0.01, 0, 0.46), lean=(0, 13, 0), head=(0, -8, 0), puff=0.95, brow=-22, browz=-0.008, lid=0.42, low=0.18, wide=0.0, L=(-0.16, 0.40, 0.66), R=(-0.16, -0.40, 0.66)), rush),
        (2.84, dict(hip=(0.02, 0, 0.455), lean=(0, 17, 0), head=(0, -11, 0), puff=0.40, brow=-24, lid=0.48), lin),
        (3.02, dict(puff=0.0, brow=2, lid=0.34, low=0.0), lin),
        (3.16, dict(mouth=0.50, brow=10, lid=0.28)),
        (3.32, dict(hip=(0.02, 0, 0.45), lean=(0, 8, 0), head=(0, 6, 0), mouth=0.24, brow=20, gaze=(1, 0, 0.0), L=(0.16, 0.30, 0.46), R=(0.16, -0.30, 0.46))),
        (3.48, dict(mouth=0.46)), (3.62, dict(hip=(0.0, 0, 0.47), lean=(0, 4, 0), head=(0, 7, 0), mouth=0.20, brow=22, lid=0.40)),
        (3.74, dict(mouth=0.24, gaze=(1, -1.2, 0.05), lid=0.30)),
        (4.04, dict(hip=(-0.02, 0, 0.50), lean=(0, -3, -26), head=(0, 1, -42), gaze=(1, -0.05, 0.03), mouth=0.0, brow=0, lid=0.24, L=(0.02, 0.38, 0.62), R=(0.05, -0.40, 0.62))),
        (4.20, dict(lid=0.36, brow=-8, head=(5, 1, -42))), (4.36, {}),
        (4.60, dict(br=0.9, bl=-0.5, smile=0.7, head=(-7, -3, -42), lid=0.28, hy=-24.0, hl=0.040), pop), (4.70, dict(hip=(-0.02, 0, 0.490))),
        (4.88, dict(hip=(-0.03, 0, 0.525), lean=(0, -8, -26), head=(-8, -7, -42), mouth=0.62, smile=1.0, lid=0.10, wide=0.25)), (5.04, dict(mouth=0.52)), (5.28, dict(hip=(-0.02, 0, 0.50), lean=(0, -4, -26), mouth=0.0, lid=0.26, wide=0.0)), (5.5, dict(head=(-8, -5, -41)))], base)
    def pose(t): p = keys(t); w = math.sin(TAU * t / 0.33 + 1.2) * (0.012 * up(t, 3.0, 3.15) * (1 - up(t, 3.55, 3.8))) + 0.004 * math.sin(TAU * t / 2.4); p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] + w); return blink(p, t, (0.55, 3.90))
    rock = lambda t: -1.6 * up(t, 1.9, 2.2) * (1 - up(t, 2.8, 3.5)) + 1.2 * up(t, 2.9, 3.2) * math.exp(-max(t - 3.2, 0) * 1.5) * math.cos((t - 3.2) * 4)
    def B(t): z, a, b = sea.ride(0, 0, t); return T(0, 0, 0.09 + z) @ R("Y", a + rock(t)) @ R("X", b + 1.2 * math.sin(t * 1.9))
    root = lambda t: B(t) @ T(-0.385, 0, 0.115); him.late(pose, root, sec); K.anchor(name="an", root=Matrix()); an = bpy.data.objects["an"]; put_an = T(-0.86, 0, 0.17) @ R("Y", -17) @ R("Z", 28)      # stands behind him, clear of his coat
    fo = (0, -0.1, 1.2); cam = Cam([(0, *FAR, 40, 8, fo), (3.4, (1.95, -4.30, 1.38), (0.12, 0, 0.98), 40.5, 8, fo), (4.5, (1.70, -3.80, 1.42), (0.05, -0.02, 1.10), 43, 8, fo), (5.5, (1.66, -3.72, 1.42), (0.05, -0.02, 1.11), 43, 8, fo)]); near = cam.w
    def way(t):                                                            # from far away: nearly still at first (sp7 blends into it), then quickly up to him; the distance shrinks by the same factor in every picture
        if t >= 3.4: return near(t)
        u = 0.020 * lin(t / 0.7) + 0.980 * soft((t - 0.55) / 1.05); a = near(0); b = np.array(near(3.4)) + 0.0; b[0] -= 0.0; b[1] -= 0.10 * (1 - lin(t / 3.4)); r = [math.dist(q[:3], q[3:6]) for q in (a, b)]; w = (r[0] - r[0] * (r[1] / r[0]) ** u) / (r[0] - r[1]); return np.array(a) * (1 - w) + b * w
    cam.w = way
    puff = [(2.24 + 0.075 * j, g) for j, g in enumerate(np.random.default_rng(4).normal(0, 1, (6, 3)))]; wh = K.mat("breath", "#ffffff", 0.95, vary=0.05, spec=0.1, emit=0.8)
    def fr(i):
        t = i / FPS; b = B(t); sea.set(t, 0, b); him.set(pose(t), root(t), t); an.matrix_basis = b @ put_an; g = up(t, 2.24, 2.42, brake) * (1 - up(t, 2.76, 2.96)) * (0.80 + 0.20 * math.sin(t * 38)); a = max(t - 2.86, 0); sw = -0.11 * math.exp(-3.4 * a) * math.sin(a * 9.5) * (a > 0); boat.set(b, t, 0.10 * g, 0.62 * g, sw, 0.9 * g, 0.0)
        drop("puffs"); k = None; lips = root(t) @ him.k.H @ Vector((0.335, 0, 0.126))
        for t0, r_ in puff:                                                # his breath, as small clouds
            u = (t - t0) / 0.34
            if 0 < u < 1: k = k or K.Kit("puffs"); m = lips + (b.to_3x3() @ Vector((0.02 + 0.27 * brake(u), 0.045 * r_[1] * u, 0.03 * r_[2] * u + 0.02 * u))); k.ball((0.012 + 0.050 * math.sin(math.pi * u ** 0.6)), wh, T(*m), 1, 0.06)
        cam.set(t)
    fr.marks = lambda i: dict(stern=(-1.05, 0, 0.0), bow=(1.05, 0, 0.0), mast=(0.52, 0, 1.84), middle=(0, 0, 0), sea=(FAR[0][0] * -3e3, FAR[0][1] * -3e3, 0))
    return fr


# ================================================================== pi2
def anchor_at(ring, out, roll=0.0):
    """anchor with its ring at `ring`, its heavy end in the direction `out`, the wooden bar level"""
    z = -Vector(out).normalized(); x = Vector((0, 1, 0)); x = (x - x.dot(z) * z).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4() @ R("Z", roll); M.translation = Vector(ring) - z * 0.85; return M


class Splash:
    """something heavy falls into the water at `at` at the second t0: a ring of tongues, a jet, drops, rings on the water"""
    def __init__(s, at, t0, k=1.0, seed=2):
        r = np.random.default_rng(seed); s.p, s.t0, s.k = at, t0, k; s.g = r.uniform(0.45, 1.0, 18); s.g[::2] *= 0.72; s.m = K.mat("splash", "#d3eef5", 0.18, vary=0.10, spec=0.6, bevel=0, emit=0.05); q = (at[0], at[1], 0.02)
        s.d = [Grit("drops%d" % seed, q, (0, 0, 1), 5.6 * k ** 0.5, 0.42, 260, 9.81, t0 + 0.02, 0.10, DROP, (0.012 * k, 0.042 * k), seed, r=0.16 * k, air=0.5, melt=(0.5, 0.9), rough=0.12), Grit("drops%db" % seed, q, (0, 0, 1), 5.2 * k ** 0.5, 0.10, 90, 9.81, t0 + 0.30, 0.12, DROP, (0.012 * k, 0.050 * k), seed + 1, r=0.05 * k, air=0.4, melt=(0.5, 0.9), rough=0.12)]
    def set(s, t):
        a = t - s.t0; drop("crown%g" % s.t0); [g.set(t) for g in s.d]
        if not 0 < a < 1.25: return
        k = K.Kit("crown%g" % s.t0, T(s.p[0], s.p[1], 0)); n = 36; c = s.k
        if a < 0.72:
            r = c * (0.16 + 0.42 * brake(a / 0.6)); h = c * 0.95 * math.sin(math.pi * lin(a / 0.72) ** 0.72); v = []
            for w, z, th in ((1.0, -0.15, 0.05), (1.03, 0.30, 0.035), (1.12, 0.68, 0.02), (1.30, 1.0, 0.0), (1.10, 0.66, -0.02), (1.0, 0.30, -0.03), (0.97, -0.15, -0.05)):
                for i in range(n): b = TAU * i / n; tip = (s.g[(i // 2) % 18] if i % 2 == 0 else 0.30); q = z * h * (tip if z > 0.9 else (0.55 + 0.45 * tip) if z > 0.5 else 1); q = max(q, -0.15) if z > 0 else -0.15; rr = r * (w if z < 0.9 else 1.06 + 0.28 * tip) + th * c * 0.6; v.append((rr * math.cos(b), rr * math.sin(b), q))
            k.add(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(6) for i in range(n)], s.m)
        b = (a - 0.30) / 0.90
        if 0 < b < 1: h = c * 1.15 * math.sin(math.pi * b); k.lathe([(0.17 * c, -0.2), (0.11 * c, 0.12 * h), (0.055 * c, 0.45 * h), (0.040 * c, 0.80 * h), (0.075 * c, 0.92 * h), (0.045 * c, h), (0.005, h * 1.04)], s.m, None, 9, jit=0.05)
    def water(s, x, y, t):
        a = t - s.t0
        if a <= 0: return 0 * x, 0 * x
        r = np.hypot(x - s.p[0], y - s.p[1]) / s.k; front = 0.15 + 1.45 * a; A = 0.11 * s.k * min(a / 0.12, 1) / (1 + 1.5 * a); w = 0.24 + 0.10 * a; z = A * np.cos((r - front) * 11.0) * gauss((r - front) / w); z = z - 0.20 * s.k * gauss(r / 0.35) * math.exp(-a / 0.22)
        f = 0.75 * gauss((r - front) / 0.13) * math.exp(-a / 0.8) + 1.1 * gauss(r / (0.40 + 0.35 * brake(a))) * min(a / 0.1, 1) * math.exp(-a / 1.6); return z.astype(np.float32), f.astype(np.float32)


@shot("pi2_throw", spp=16, noise=0.05, quick=[(9, 23, 4), (24, 55, 8), (10, 27, 16), (28, 46, 24), (56, 88, 4)])
def pi2(o):
    """round and round goes the anchor, off it flies, splash; the rope runs out over the bow"""
    light(); sec = 4.5; REL, HIT = 1.75, 3.05; E0 = (6.7, 0.35, 0.0); sp = Splash(E0, HIT); sea = Sea(fine=(-3, 9.5, -2.8, 2.8), step=0.055, amp=0.016, extra=sp.water); boat = Boat(); him = Man("pirate", "him"); an = K.anchor(name="an", root=Matrix()).root
    th = lambda t: -0.55 * soft(t / 0.22) + (0.55 + 3 * TAU + 0.80) * (lin((t - 0.16) / (REL - 0.16)) ** 1.75 if t > 0.16 else 0)      # how far round, from hanging down
    W0 = (0.5 + 3 * TAU + 0.80) * 1.75 / (REL - 0.16)
    grip = lambda t: Vector((0.05 + 0.07 * math.sin(th(t) + 0.9), -0.56, 1.06 - 0.06 * math.cos(th(t) + 0.9)))
    base = dict(EXTRA, fit=True, clear=True, L=(0.20, 0.24, 0.68), eL=(-0.4, 1, -0.5), fL=(0.10, 0.17, 0), fR=(-0.13, -0.17, 0), eR=(-0.5, -0.8, -0.2))
    keys = Keys([(0.0, dict(hip=(0, 0, 0.48), lean=(-6, 0, -10), head=(4, 0, -14), brow=-14, lid=0.12, gaze=(1, -0.2, 0.0), smile=0.8)),
        (0.5, dict(lean=(-9, -3, -8))), (REL - 0.20, dict(hip=(-0.05, 0.02, 0.46), lean=(-10, -10, -10), head=(4, 6, 4), brow=-24, mouth=0.35, smile=0.5, gaze=(1, 0, 0.05))),
        (REL + 0.10, dict(hip=(0.09, 0, 0.50), lean=(0, 20, 16), head=(0, -22, -10), mouth=0.9, brow=-6, lid=0.0, wide=0.4, fR=(-0.20, -0.16, 0.07), toe=(0, 38)), rush),
        (REL + 0.50, dict(hip=(0.07, 0, 0.50), lean=(0, 12, 8), head=(0, -14, -8), mouth=0.55, brow=10, fR=(-0.15, -0.17, 0.0), toe=(0, 12), smile=0.4), brake),
        (HIT - 0.05, dict(hip=(0.05, 0, 0.49), lean=(0, 14, 0), head=(0, -8, -6), mouth=0.25, brow=14, browz=0.01)),
        (HIT + 0.14, dict(hip=(-0.02, 0, 0.45), lean=(0, -4, 0), head=(0, 3, -4), wide=0.8, mouth=0.75, brow=20), brake),
        (HIT + 0.55, dict(hip=(0.0, 0, 0.50), lean=(0, -3, -10), head=(0, -4, -10), wide=0.1, mouth=0.0, brow=0, browz=0, lid=0.2, smile=0.9, fR=(-0.05, -0.17, 0), toe=(0, 0))),
        (4.02, dict(hip=(0, 0, 0.515), lean=(0, -9, -22), head=(-3, -7, -34), lid=0.42, brow=-8, smile=1.0)), (4.5, dict(lean=(0, -10, -22), head=(-3, -9, -36)))], base)
    hands = Keys([(REL, dict(R=(0.10, -0.56, 1.06))), (REL + 0.12, dict(R=(0.56, -0.34, 1.12)), lin), (REL + 0.42, dict(R=(0.52, -0.20, 0.98))), (HIT, dict(R=(0.42, -0.24, 0.92))), (HIT + 0.16, dict(R=(0.24, -0.46, 1.02)), brake), (HIT + 0.60, dict(R=(-0.02, -0.40, 0.56))), (sec, dict(R=(-0.02, -0.41, 0.56)))])
    left = Keys([(REL, dict(L=(0.20, 0.24, 0.68))), (REL + 0.25, dict(L=(0.24, 0.32, 0.72))), (HIT + 0.5, dict(L=(0.24, 0.27, 0.60)))])
    def fl(t):                                                              # way of the ring in the air
        s = (t - REL) / (HIT - REL); D_ = HIT - REL; p0 = ring_s(REL); g = 9.81; e = Vector((E0[0] - 0.25, E0[1], 0.62)); v = Vector(((e.x - p0.x) / D_, 0, (e.z - p0.z) / D_ + g * D_ / 2)); a = t - REL; u = max(a / D_, 0); p = p0 + v * a - Vector((0, 0, g * a * a / 2)); p.y = p0.y + (e.y - p0.y) * u ** 2.2 - 0.24 * math.sin(math.pi * min(u / 0.3, 1.0)) ** 0.7; v.y = (e.y - p0.y) * 2.2 * u ** 1.2 / D_; return p, v - Vector((0, 0, g * a))      # y late: at first it stays clear of the sail
    def B(t):
        z, a, b = sea.ride(0, 0, t); on = lin(t / 0.5) * (1 - lin((t - REL) / 0.15)); d = max(t - REL, 0); e = min(t, REL)
        pitch = 3.0 * on * math.sin(th(e)) + (d > 0) * (4.5 * math.exp(-2.0 * d) * math.sin(6.0 * d + 0.4)); roll = 3.2 * on * (-1 + 0.35 * math.cos(th(e))) - (d > 0) * 3.2 * math.exp(-1.7 * d) * math.cos(5.2 * d); x = -0.05 * on * math.sin(th(e)) - 0.13 * brake(d / 0.9); return T(x, 0, 0.09 + z) @ R("Y", a + pitch) @ R("X", b - roll * 0.9)
    back = lambda t: up(t, REL, REL + 0.14) * (1 - up(t, 3.35, 4.0))
    root = lambda t: B(t) @ T(-0.26 - 0.09 * back(t), 0.02, 0.115)
    def out_s(t): a = th(t); return Vector((math.sin(a), -0.10, -math.cos(a)))
    def ring_s(t): return root(t) @ grip(t) + out_s(t).normalized() * 0.24
    def anc(t):
        if t < REL: return anchor_at(ring_s(t), out_s(t))
        a = min(t, HIT) - REL; p, v = fl(min(t, HIT)); u = soft(a / 0.35); d = out_s(REL).normalized() * (1 - u) + v.normalized() * u; d += Vector((0, 0.12 * math.sin(9 * a), 0))
        if t > HIT: s = t - HIT; p = p + v * ((1 - math.exp(-5 * s)) / 5) + Vector((0, 0, -2.0 * max(s - 0.08, 0)))      # the water brakes it, then it sinks
        return anchor_at(p, d, 70 * u * a)
    def pose(t):
        p = keys(t); p["L"] = left(t)["L"]
        p["R"] = tuple(grip(t)) if t < REL else hands(t)["R"]; a = th(min(t, REL)); f = lin(t / 0.6) * (1 - up(t, REL - 0.04, REL + 0.28)); p["lean"] = (p["lean"][0], p["lean"][1] - 7 * f * math.sin(a), p["lean"][2]); p["hip"] = (p["hip"][0] - 0.035 * f * math.sin(a), p["hip"][1], p["hip"][2] - 0.012 * f * math.cos(a)); p["head"] = (p["head"][0], p["head"][1] + 4 * f * math.sin(a - 0.8), p["head"][2])      # his sway with the anchor dies away, it does not stop in one instant
        r = root(t); H = r @ head_of(p)[1]; tg = anc(t).translation if t < HIT else Vector(E0); w = up(t, REL - 0.1, REL + 0.15) * (1 - up(t, HIT + 0.45, HIT + 0.62)); g = look(p, H, tg); g = (max(g[0], 0.35), max(min(g[1], 0.6), -0.6), max(min(g[2], 0.5), -0.4)); g2 = (1, -0.12, 0.03) if t > HIT else p["gaze"]; p["gaze"] = mix(g2, g, w); p["hip"] = (*p["hip"][:2], p["hip"][2] + 0.004 * math.sin(t * 2.6)); return blink(p, t, (HIT + 0.50,))
    him.late(pose, root, sec)
    cam = Cam([(0, (1.25, -4.35, 1.34), (0.08, 0, 1.02), 34, 9, (0, 0, 1.2)), (0.62, (1.38, -5.0, 1.40), (0.10, 0, 1.18), 34, 9, (0, 0, 1.2)), (1.40, (1.45, -5.2, 1.42), (0.16, 0, 1.22), 34, 9, (0, 0, 1.2)), (2.10, (2.0, -6.7, 1.55), (1.45, 0, 1.55), 32, 11, (1, 0, 1.0)), (2.95, (3.15, -7.7, 1.70), (3.18, 0, 1.10), 31.0, 11, (2, 0, 1.0)), (3.60, (3.15, -7.7, 1.70), (3.18, 0, 0.98), 31.0, 11, (2, 0, 1)), (4.5, (1.75, -4.75, 1.45), (0.85, 0, 1.02), 32, 11, (0, 0, 1))], lambda t: quake(t, HIT, 0.012, 0.4))
    def fr(i):
        t = i / FPS; b = B(t); r = root(t); sea.set(t, 0, b); p = pose(t); him.set(p, r, t); moving(an, i, anc); d = max(t - REL, 0); boat.set(b, t, 0.0, 0, 0.05 * math.exp(-1.5 * d) * math.sin(5 * d) + 0.02 * math.sin(th(min(t, REL))) * lin(t), 0.3 * math.exp(-2 * d) * (d > 0), 0.0); sp.set(t)
        hR, hL = r @ Vector(p["R"]), r @ Vector(p["L"]); floor = b @ Vector((-0.12, 0.24, 0.13)); run = lin((t - REL) / 1.9); bow = b @ Vector((1.02, -0.06, 0.525)); cL = b.to_3x3() @ Vector((0, 0, 1))
        cl_ = coil((-0.14, 0.25, 0.125), 0.13, 7 * (1 - 0.72 * run) + 0.6); cl_ = [b @ Vector(q) for q in cl_]; feed = [q for q in bezier(cl_[-1], Vector(cl_[-1]) + cL * 0.25, hL - cL * 0.20, hL, 12)[1:]]
        if t < REL: ring = ring_s(t); cord("line", [*cl_, *feed, *bezier(hL, hL + (hR - hL) * 0.3 - cL * 0.22, hL + (hR - hL) * 0.7 - cL * 0.22, hR, 14)[1:], tuple(hR + (ring - hR) * 0.5), tuple(ring)], 0.015)
        else:
            u = soft(d / 0.42); g = hR.lerp(bow, u) + Vector((0, -0.55, -0.18)) * math.sin(math.pi * u) ** 0.7 if u < 1 else bow; shake = run < 1 and 0.030 * math.exp(-0.3 * d); n = 14; a = np.linspace(0, 1, n); inn = np.array(hL)[None] * (1 - a[:, None]) + np.array(g)[None] * a[:, None]; inn[:, 2] += 0.06 * (1 - u) * np.sin(math.pi * a) + shake * np.sin(math.pi * a) * np.sin(11 * a - t * 47); inn[:, 1] += shake * np.sin(math.pi * a) * np.cos(9 * a - t * 41)
            def arc(t_): p1, v = fl(t_); D_ = (p1 - g).length; return bezier(g, g + Vector((0.28, 0, 0.30)) * D_, p1 - v.normalized() * 0.42 * D_, p1, 60)
            if t < HIT: air = arc(t)
            else:
                e = Vector((E0[0] - 0.12, E0[1], -0.35)); s = t - HIT; D_ = (e - g).length; pull = up(s, 0.1, 1.2); end = (anc(t) @ Vector((0, 0, 0.85))).lerp(e, up(s, 0.10, 0.40))
                air = hang(g, end, max(D_ * (1.045 - 0.043 * pull), (end - g).length), 60, lambda x, y: sea.h(x, y, t) + sp.water(x, y, t)[0] + 0.010)
                if s < 1.0:                                                 # every point of the rope falls from the arc until it lies where it belongs
                    A0 = arc(HIT); w = np.linspace(0, 1, 60) ** 6; k_ = soft(lin(s / 0.55)); f = air.copy()
                    f[:, :2] = A0[:, :2] + (air[:, :2] - A0[:, :2]) * k_; f[:, 2] = np.maximum(air[:, 2], A0[:, 2] - 0.8 * s - 4.9 * s * s)
                    f = f * (1 - w[:, None]) + air * w[:, None]; q_ = f.copy()
                    for _ in range(12): q_[1:-1] = (q_[:-2] + 2 * q_[1:-1] + q_[2:]) / 4      # no sharp bend where one part lies and the next still falls
                    air = f + (q_ - f) * (1 - up(s, 0.6, 1.0))
            q = np.linspace(0, 1, 60); air[:, 2] += 0.055 * np.sin(math.pi * q) * np.sin(19 * q - t * 21) * math.exp(-max(t - HIT, 0) * 2.2) * lin(d / 0.3); air[:, 1] += 0.05 * np.sin(math.pi * q) * np.cos(16 * q - t * 18) * math.exp(-max(t - HIT, 0) * 2.2) * lin(d / 0.3); cord("line", [*cl_, *feed, *inn[1:], *air[1:]], 0.015)
        cam.set(t)
    return fr


# ================================================================== pi3
def table(v, sec, rate=240):
    """way from a speed: at(t) = sum of v up to t"""
    q = np.cumsum([v(i / rate) / rate for i in range(int(sec * rate) + 2)]); return lambda t: float(np.interp(t * rate, np.arange(len(q)), q))


def wake(x, y, X, v):
    """bow wave of the boat at x = X with the speed v: two ridges that run away from the bow, a bulge in front, foam"""
    d = X + 0.98 - x; k = min(v / 0.8, 1.3); yc = 0.05 + np.where(d < 1.0, 0.42 * np.clip(d, 0, 1) ** 0.62, 0.42 + 0.30 * (d - 1.0)); a = np.abs(y); on = np.clip((d + 0.10) / 0.14, 0, 1); r = gauss((a - yc - 0.05) / (0.055 + 0.04 * np.clip(d, 0, 4))); z = 0.085 * k * on * r * np.exp(-np.clip(d, 0, 9) / 1.7) + 0.06 * k * gauss((d + 0.03) / 0.10) * gauss(a / 0.10)
    tr = np.clip((d - 2.0) / 0.3, 0, 1) * np.exp(-np.clip(d - 2.0, 0, 20) / 1.6); z = z + 0.022 * k * tr * gauss(a / 0.45) * np.sin(d * 7.0); f = k * (0.75 * on * r * np.exp(-np.clip(d, 0, 9) / 0.75) + 0.45 * gauss((d + 0.02) / 0.09) * gauss(a / 0.10) + 0.50 * tr * gauss(a / 0.36)); return z.astype(np.float32), f.astype(np.float32)


class Hands:
    """hand over hand: a hand holds one place of the rope and moves with it, then lets go, reaches forward over the rope and takes the next place. q = length of rope that has come in.
    at(q) -> for both hands (place on the way 0 = front .. 1 = back, how high above the rope 0..1)"""
    def __init__(s, stroke=0.36): s.L = stroke
    def one(s, f):
        f = f % 1.0; hold = 0.58
        if f < hold: return f / hold, 0.0
        u = (f - hold) / (1 - hold); return 1 - soft(u), math.sin(math.pi * u) ** 0.8
    def at(s, q): c = q / (s.L / 0.58); return s.one(c), s.one(c + 0.5)


@shot("pi3_pull", spp=16, noise=0.05, quick=[(15, 17, 16), (18, 26, 4)])
def pi3(o):
    """the rope goes tight, he nearly goes over the bow; then he pulls himself along and is very pleased with himself. Into his eye"""
    light(); sec = 6.0; n = 144; Y = 0.62; him = Man("pirate", "him"); boat = Boat(); H = Hands(0.34)
    def speed(t): a = t - Y - 0.10; j = 1.15 * lin(a / 0.12) * math.exp(-max(a - 0.12, 0) * 2.3) if a > 0 else 0; c = up(t, 1.85, 2.2); return j + c * (0.72 + 0.26 * math.sin(TAU * (t - 1.9) / 0.62)) * (1 - 0.35 * up(t, 4.4, 5.4))
    slack = lambda t: 1.0 * lin(t / 0.1) * (1 - lin((t - 0.50) / 0.10)) if t < 0.62 else 0.0
    XX = table(speed, sec); Qs = table(slack, sec); T1 = 1.85; q0 = XX(T1); X = lambda t: XX(t); inn = lambda t: Qs(t) + max(XX(t) - q0, 0) * 0.95
    sea = Sea(amp=0.017, extra=lambda x, y, t: wake(x, y, X(t), speed(t))); jerk = lambda t: max(t - Y, 0)
    def B(t):
        z, a, b = sea.ride(X(t), 0, t); d = jerk(t); p = (d > 0) * 6.5 * math.exp(-2.6 * d) * math.sin(7.5 * d) ; v = speed(t); return T(X(t), 0, 0.09 + z + 0.01 * v) @ R("Y", a + p - 2.2 * lin(v)) @ R("X", b + 1.0 * math.sin(t * 2.2))
    root = lambda t: B(t) @ T(-0.50, 0, 0.115)
    base = dict(EXTRA, fit=True, clear=True, fL=(0.50, 0.17, 0), fR=(0.46, -0.17, 0), kL=(0.2, 0.3, 1), kR=(0.2, -0.3, 1), toe=(-18, -18), eL=(0, 1, -0.4), eR=(0, -1, -0.4))
    keys = Keys([(0.0, dict(hip=(0, 0, 0.21), lean=(0, -15, -6), head=(-3, 0, -4), gaze=(1, -0.10, 0.02), lid=0.34, brow=-8, smile=0.8)),
        (Y - 0.10, dict(lean=(0, -19, -6), head=(-3, -2, -4))), (Y, dict(lean=(0, -20, -6))),
        (Y + 0.15, dict(hip=(0.12, 0, 0.27), lean=(0, 26, -14), head=(0, -20, -16), gaze=(1, 0, -0.05), wide=1.0, lid=0.0, mouth=1.0, brow=24, browz=0.02, smile=0.0, toe=(6, 6)), brake),
        (Y + 0.30, dict(hip=(0.15, 0, 0.29), lean=(0, 33, -16), head=(0, -27, -18))),
        (Y + 0.62, dict(hip=(0.14, 0, 0.28), lean=(0, 30, -15), head=(0, -24, -24), gaze=(1, 0, -0.45))),
        (Y + 0.98, dict(hip=(0.02, 0, 0.22), lean=(0, -8, -4), head=(0, 0, 0), wide=0.2, mouth=0.25, brow=10, gaze=(1, 0.5, 0.0), toe=(-18, -18))),
        (Y + 1.10, dict(gaze=(1, -1.0, 0.05), lid=0.1)),
        (Y + 1.32, dict(hip=(0, 0, 0.21), lean=(0, -15, -6), head=(-2, 0, -10), gaze=(1, -0.6, 0.05), wide=0, mouth=0, browz=0, brow=0, lid=0.25)),
        (2.35, dict(lean=(0, -17, -6), head=(-4, -6, -8), gaze=(1, -0.1, 0.0), lid=0.40, brow=-12, smile=1.0)),
        (3.70, dict(head=(-4, -9, -10), gaze=(1, -0.1, -0.04))), (3.82, dict(gaze=(1, -1.1, 0.0), lid=0.28)),
        (4.20, dict(lean=(0, -15, -12), head=(-3, -1, -44), gaze=(1, -0.02, 0.02), lid=0.34, brow=-14)), (4.40, dict(br=0.9, bl=-0.5, hy=-20, hl=0.034), pop), (sec, dict())], base)
    F, K0 = Vector((0.05, -0.085, 0.600)), Vector((-0.245, -0.115, 0.585)); BOW = Vector((1.02, -0.06, 0.525))      # the rope inside the boat (own space of the boat)
    def grips(t):
        (a, ha), (b, hb) = H.at(inn(t)); return [F.lerp(K0, a) + Vector((0, 0.02, 0.10)) * ha, F.lerp(K0, b) + Vector((0, -0.03, 0.10)) * hb], (ha, hb)
    def held(t):                                                       # during the jerk both hands stay on the rope and are torn forward
        a = up(t, Y, Y + 0.14, brake) * (1 - up(t, Y + 0.62, Y + 1.05)); g, h = grips(t); w = up(t, Y - 0.12, Y - 0.01) * (1 - up(t, Y + 1.05, Y + 1.22)); G = [F.lerp(K0, 0.10) + (BOW - F) * 0.42 * a, F.lerp(K0, 0.55) + (BOW - F) * 0.42 * a]; return [g[k].lerp(G[k], w) for k in (0, 1)], tuple(q * (1 - w) for q in h)
    def pose(t):
        p = keys(t); j = up(t, Y - 0.02, Y + 0.15) * (1 - up(t, 1.35, 1.80)); p["hip"] = (p["hip"][0] - 0.112 * j, *p["hip"][1:]); p["lean"] = (p["lean"][0], p["lean"][1] - 5 * j, p["lean"][2]); c = up(t, 1.95, 2.3) * (1 - 0.6 * up(t, 3.8, 4.3)); w = math.sin(TAU * inn(t) / (H.L / 0.58) * 2); p["lean"] = (p["lean"][0] + 1.5 * c * math.sin(TAU * inn(t) / (H.L / 0.58)), p["lean"][1] + 5.5 * c * w, p["lean"][2]); p["head"] = (p["head"][0], p["head"][1] - 4.4 * c * w, p["head"][2]); g, h = held(t); I = T(-0.50, 0, 0.115).inverted(); p["L"], p["R"] = tuple(I @ g[0]), tuple(I @ g[1]); return blink(p, t, (1.74, 2.9, 4.02))
    him.late(pose, root, sec); drip = Grit("drip", (0, 0, 0), (0, 0, 1), 1.1, 0.7, 170, 9.81, Y, 0.10, DROP, (0.006, 0.020), 3, r=0.01, air=0.6, melt=(0.45, 0.4), rough=0.12); g_ = np.random.default_rng(6); u_ = g_.uniform(0, 1, 170); XY = X(Y); drip.p = np.c_[XY + 1.1 + 3.4 * u_, -0.06 - 0.83 * u_, 0.50 - 0.50 * u_]
    spray = Grit("spray", (XY + 1.10, 0, 0.05), (0.5, 0, 0.8), 2.4, 0.55, 120, 9.81, Y + 0.10, 0.25, DROP, (0.008, 0.028), 8, r=0.09, air=0.6, melt=(0.35, 0.35), rough=0.12)
    off0 = Vector((3.50, -4.35, 1.06)); tg0 = Vector((0.36, -0.05, 0.78)); fol = lambda t: X(t) - 0.55 * math.exp(-1.4 * max(t - Y, 0)) * soft((t - Y) / 0.5) * 0.6
    cam = Cam([(0, off0, tg0, 44, 8, (-0.3, 0, 0.8)), (3.4, off0 + Vector((-0.10, 0.25, 0.02)), tg0 + Vector((-0.05, 0, 0.02)), 44, 8, (-0.3, 0, 0.8)), (sec, off0 + Vector((-0.10, 0.25, 0.02)), tg0 + Vector((-0.05, 0, 0.02)), 44, 8, (-0.3, 0, 0.8))])
    knots = K.mat("cord#f5b400", "#f5b400", 0.75, vary=0.22)
    def fr(i):
        t = i / FPS; b = B(t); r = root(t); x0 = X(t); sea.set(t, x0, b); p = pose(t); him.set(p, r, t); d = jerk(t); on = d > 0; boat.set(b, t, 0, 0, -0.05 * lin(speed(t)) + 0.10 * math.exp(-2.4 * d) * math.sin(6 * d) * on, 0.25 * lin(speed(t)), 0.62 * lin(speed(t) / 0.9)); g, h = held(t); bow = b @ BOW
        ten = lin(d / 0.05); e = Vector((x0 + 5.6, -0.93, -0.06)); D_ = (e - bow).length; out = hang(bow, e, D_ if on else D_ * (1.006 + 0.016 * (1 - soft(t / Y))), 40,          # it lies far out on the water, as at the end of pi2; he pulls in what is loose
                                                                        None if on else (lambda x, y: sea.h(x, y, t) - 0.02)); a = np.linspace(0, 1, 40); tw = math.exp(-3.5 * d) * on; out[:, 2] += -4 * a * (1 - a) * 0.0474 * D_ * (1 - ten) * on + 0.050 * tw * np.sin(math.pi * a) * math.sin(d * 75) + 0.030 * tw * np.sin(3 * math.pi * a) * math.sin(d * 130)
        a_, b_ = sorted([k for k in (0, 1) if h[k] < 0.02] or [0], key=lambda k: -g[k].x)[0], sorted([k for k in (0, 1) if h[k] < 0.02] or [0], key=lambda k: g[k].x)[0]; hf, hb = b @ g[a_], b @ g[b_]; mid = [] if a_ == b_ else [tuple(hf)]
        sg = 0.03 * (1 - ten); ins = [tuple(hf.lerp(bow, u) - Vector((0, 0, 4 * sg * u * (1 - u)))) for u in (0.2, 0.4, 0.6, 0.8)]; cl_ = [b @ Vector(q) for q in coil((-0.33, -0.265, 0.130), 0.085, 2.2 + 1.35 * inn(t))]; top = b.to_3x3() @ Vector((0, 0, 1)); bk = b.to_3x3() @ Vector((-1, 0, 0)); feed = bezier(cl_[-1], Vector(cl_[-1]) + top * 0.20, hb + bk * 0.10 - top * 0.10, hb, 14)[1:]; cord("line", [*cl_, *feed, *mid, *ins, tuple(bow), *out[1:]], 0.015)
        drop("knots"); kk = K.Kit("knots"); q = inn(t) + (X(t) if t < 0 else 0); L0 = (bow - hf).length                                # knots in the rope: one sees it run in
        for j in range(12):
            s = 0.45 + 0.62 * j - q; w = s + (F - BOW).length * 0
            if -0.02 < s < 4.4: u = s / max(D_, 1e-6); kk.ball(0.027, knots, T(*(np.array([np.interp(u, a, out[:, c]) for c in range(3)]))), 1, 0.05)
            elif -L0 + 0.05 < s <= -0.02: kk.ball(0.027, knots, T(*bow.lerp(hf, -s / L0)), 1, 0.05)
        drip.set(t); spray.set(t); w = cam.w(t); f = Vector((fol(t), 0, 0)); put(cam.c, Vector(w[:3]) + f + Vector(quake(t, Y, 0.010, 0.35)), Vector(w[3:6]) + f, w[6], w[7], Vector(w[8:11]) + f)
        if i >= n - 40: eye_flight(cam.c, him, fly_in(i, n), Vector(w[:3]) + f, Vector(w[3:6]) + f, w[6])
    return fr


# ================================================================== ca1
G4 = 0.36                                                                  # scale of cart and man


class Mud(E.Field):
    """the paddock with two ruts that the cart has sunk into; x1 = how far they reach"""
    x1 = 0.24
    def z(s, x, y, micro=True):
        h = E.Field.z(s, x, y, micro); x, y = np.asarray(x, float), np.asarray(y, float); a = np.abs(np.abs(y) - 0.49 * G4); m = np.clip((s.x1 - x) / 0.05, 0, 1) * np.clip((x + 2.6) / 0.8, 0, 1); return h - 0.024 * m * np.clip((0.034 - a) / 0.016, 0, 1) + 0.011 * m * gauss((a - 0.043) / 0.012)


def meadow_light(f, clear, dense):
    """shots.meadow2 with fewer tufts, and trees only where the camera looks: less than half the work"""
    import shots as SH, outside2 as O2
    k, g = E.horizon, E.far_grass; E.horizon, E.far_grass = (lambda **kw: None), (lambda a: g(a, 330.0))
    try: SH.meadow(f, clear=clear, dense=dense, film=True)
    finally: E.horizon, E.far_grass = k, g
    O2.field_haze(430.0); O2.woods(h=11.0, haze=430.0, arc=(112, 52))


def wet(name, k=0.66, rough=0.42):
    """makes the soil dark and shiny"""
    for m in bpy.data.materials:
        if m.name.startswith(name):
            nt = m.node_tree; b = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"][0]; l = b.inputs["Base Color"].links[0].from_socket; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1.0; c = [q for q in x.inputs if q.type == "RGBA"]; nt.links.new(l, c[0]); c[1].default_value = (k, k * 0.92, k * 0.86, 1); p = nt.nodes.new("ShaderNodeNewGeometry"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(p.outputs["Position"], ln.inputs[0]); far = nt.nodes.new("ShaderNodeMapRange"); far.inputs["From Min"].default_value = 0.9; far.inputs["From Max"].default_value = 1.9; far.inputs["To Min"].default_value = 1.0; far.inputs["To Max"].default_value = 0.0; nt.links.new(ln.outputs["Value"], far.inputs["Value"]); nt.links.new(far.outputs[0], x.inputs[0]); nt.links.new([q for q in x.outputs if q.type == "RGBA"][0], b.inputs["Base Color"]); [nt.links.remove(q) for q in list(b.inputs["Roughness"].links)]
            n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9.0; n.inputs["Detail"].default_value = 3; nt.links.new(p.outputs["Position"], n.inputs["Vector"]); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.40; r.inputs["From Max"].default_value = 0.62; r.inputs["To Min"].default_value = rough - 0.16; r.inputs["To Max"].default_value = 0.85; nt.links.new(n.outputs[0], r.inputs["Value"]); rr = nt.nodes.new("ShaderNodeMix"); rr.data_type = "FLOAT"; nt.links.new(far.outputs[0], rr.inputs[0]); rr.inputs[2].default_value = 0.95; nt.links.new(r.outputs[0], rr.inputs[3]); nt.links.new(rr.outputs[0], b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value = 0.35


class Furrow:
    """a strip of ground of its own along the way of the anchor; the groove grows with it. set(xc) = place of the anchor's heavy end"""
    def __init__(s, x0, x1, yc, land, half_=0.20, step=0.005, seed=5):
        g = bpy.data.objects["ground"]; v = np.empty(len(g.data.vertices) * 3, np.float32); g.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); n = int(np.nonzero(np.abs(v[:, 1] - v[0, 1]) > 1e-9)[0][0]); X = v[:n, 0]; Y = v[::n, 1]; Z = v[:, 2].reshape(-1, n)
        x, y = np.arange(x0, x1, step), np.arange(yc - half_, yc + half_ + step / 2, step); gx, gy = np.meshgrid(x, y); s.X, s.Y, s.Z = X, Y, Z.copy(); co = s.low(gx, gy); s.gx, s.gy, s.co, s.yc, s.land = gx, gy, co, yc, land; e = np.minimum(np.minimum(gx - x0, x1 - gx), np.minimum(gy - yc + half_, yc + half_ - gy)); s.e = np.clip(e / 0.03, 0, 1); q = np.random.default_rng(seed); s.wob = np.cumsum(q.normal(0, 1, len(x))); s.wob = 0.006 * np.sin(x * 21) + 0.004 * np.sin(x * 53 + 1); s.n1 = E.fft_noise(len(x) + len(x) % 2, len(y) + len(y) % 2, step, 2.4, 0.014, 0.12, seed)[:len(y), :len(x)]; s.x = x
        ix = (X > x0 + 0.03) & (X < x1 - 0.03); iy = (Y > yc - half_ + 0.03) & (Y < yc + half_ - 0.03); Z = Z.copy(); Z[np.ix_(iy, ix)] -= 0.09; v[:, 2] = Z.ravel(); g.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); g.data.update()
        m, k = len(x), len(y); i = np.arange(k - 1)[:, None] * m + np.arange(m - 1)[None]; s.me = E.mesh("furrow", np.c_[gx.ravel(), gy.ravel(), co.ravel()], np.stack([i, i + 1, i + m + 1, i + m], -1).reshape(-1, 4), g.data.materials[0], smooth=0); s.me.shade_smooth(); s.me.attributes.new("moist", "FLOAT", "POINT"); s.ob = E.obj("furrow", s.me, "ENV")
    def low(s, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); i = np.clip(np.searchsorted(s.X, x) - 1, 0, len(s.X) - 2); j = np.clip(np.searchsorted(s.Y, y) - 1, 0, len(s.Y) - 2); a, b = (x - s.X[i]) / (s.X[i + 1] - s.X[i]), (y - s.Y[j]) / (s.Y[j + 1] - s.Y[j]); return (s.Z[j, i] * (1 - a) + s.Z[j, i + 1] * a) * (1 - b) + (s.Z[j + 1, i] * (1 - a) + s.Z[j + 1, i + 1] * a) * b
    def set(s, xc, deep=1.0):
        gx, a = s.gx, np.abs(s.gy - s.yc - s.wob[None]); on = np.clip((gx - xc) / 0.025, 0, 1) * np.clip((s.land + 0.07 - gx) / 0.05, 0, 1); r = 1 + 0.24 * s.n1; got = lin((s.land - xc) / 0.35)
        z = -0.030 * deep * on * np.clip((0.036 - a) / 0.022, 0, 1) * (1 + 0.12 * s.n1) + 0.020 * on * gauss((a - 0.050) / 0.017) * np.maximum(r, 0.2); d = np.hypot((gx - xc + 0.020) / 0.050, (s.gy - s.yc) / 0.062); z = z + (0.012 + 0.034 * got) * deep * gauss(d) * np.maximum(r, 0.3)
        h = s.co - 0.006 * (1 - s.e) + z * s.e; s.me.vertices.foreach_set("co", np.c_[gx.ravel(), s.gy.ravel(), h.ravel()].astype(np.float32).ravel()); s.me.attributes["moist"].data.foreach_set("value", np.clip(0.9 * on * (a < 0.07) + gauss(d), 0, 1).ravel().astype(np.float32)); s.me.update()


@shot("ca1_cart", spp=7, noise=0.08, quick=[(4, 32, 4), (46, 59, 4), (60, 69, 8), (70, 76, 4), (145, 150, 4), (181, 206, 4), (249, 283, 4)])      # fly out of the eye, throw, snag, jerk, fly into the eye
def ca1(o):
    """the same trick on land. Mostly it works"""
    sec, n = 12.0, 288; c_ = bpy.context.scene.cycles; c_.adaptive_min_samples = 4; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transmission_bounces, c_.transparent_max_bounces = 4, 2, 2, 3, 6
    f = Mud(5, near=(0.55, 0.55), step=0.0025); f.build(); REL, HIT, T0, SNAG, J = 2.62, 3.08, 3.62, 6.02, 7.55; AY = -0.10; LAND, STOP = 1.92, 1.08; f.crumbs(24000, R=1.0, smax=0.010, stones=350, straws=350, clear=[(0.35, 3, AY - 0.085, AY + 0.085)]); meadow_light(f, 0.36, 1.35); wet("soil"); wet("crumb", 0.70); Q.blue_sky(-70, 30, 4.6, 1.1)
    fu = Furrow(0.62, 2.6, AY, LAND); zf = float(E.Field.z(f, 0.0, 0.0)); him = Man("farmer", "him"); H = Hands(0.42); an = K.anchor(name="an", root=Matrix()).root
    ct = K.cart(Matrix()); wheels = [(ct.parts[-40 + 10 * j:][:10], T(x, 0, 0.30)) for j, x in enumerate((-0.45, -0.45, 0.45, 0.45))]; wheels = [([(q, q.matrix_basis.copy()) for q in a], b) for a, b in wheels]
    CX0, DX = -0.125, 0.165
    def cx(t): a = t - J; return CX0 + 0.004 * up(t, 6.75, 7.5) * math.sin(t * 60) * (a < 0) + (DX * (soft(a / 0.17) if a < 0.17 else 1 + 0.10 * math.exp(-9 * (a - 0.17)) * math.sin(28 * (a - 0.17))) if a > 0 else 0)
    def cartM(t):
        a = t - J; strain = up(t, 6.75, 7.4) * (a < 0); d = max(a - 0.17, 0); h = max(t - REL, 0); w = lin((t - 1.95) / 0.3) * (t < REL); p = -2.6 * strain + (a > 0) * (-2.6 * (1 - lin(a / 0.1)) - 6.0 * math.sin(math.pi * lin(a / 0.17)) * 0.6 + 6.5 * math.exp(-4.2 * d) * math.sin(13 * d)) + (h > 0) * 1.5 * math.exp(-4 * h) * math.sin(11 * h) + 0.9 * w * math.sin(9 * t); return T(cx(t), 0, zf - 0.024 + 0.004 * lin(a / 0.2) + 0.022 * math.sin(math.pi * lin(a / 0.20))) @ S(G4) @ T(0, 0, 0.3) @ R("Y", p) @ R("X", 0.8 * strain * math.sin(t * 47)) @ T(0, 0, -0.3)
    root = lambda t: cartM(t) @ T(-0.18, 0, 0.5225)
    pulse = lambda t: 0.0 if t < T0 or t > SNAG else lin((t - T0) / 0.12) * (1 + 0.45 * math.sin(TAU * (t - T0) / 0.44 - 1.2)) * lin((SNAG - t) / 0.05); P0 = table(pulse, sec); PK = (LAND - STOP) / P0(sec); ax = lambda t: LAND - PK * P0(t); tug = lambda t: 0.10 * sum(math.sin(math.pi * lin((t - a) / 0.26)) for a in (6.42, 6.76))
    qin = lambda t: (PK * P0(t) + (cx(t) - CX0) * 0) / G4 + 0.05
    # ------------------------------------------------ acting
    CAMH = dict(lean=(0, 0, -14), head=(0, -3, -38), gaze=(1, -0.02, 0.02))
    base = dict(EXTRA, hatmax=5, L=(0.10, 0.40, 0.62), fL=(0.06, 0.16, 0), fR=(-0.08, -0.16, 0), eR=(-0.5, -0.8, -0.2), eL=(-0.4, 1, -0.4))      # hatmax: the brim never comes down over his eyebrows
    keys = Keys([(0.0, dict(CAMH, hip=(0, 0, 0.50), lid=0.34, brow=-12, smile=0.9, R=(0.12, -0.46, 0.90))), (1.52, dict(hip=(0, 0, 0.505))), (1.66, dict(gaze=(1, 0.9, 0.02), lid=0.2)),
        (1.95, dict(lean=(0, 3, 0), head=(0, -2, 4), gaze=(1, 0, 0.02), brow=-16, R=(0.10, -0.54, 1.04))),
        (2.28, dict(hip=(-0.08, 0, 0.45), lean=(-7, -12, -22), head=(4, 8, 20), brow=-24, smile=0.4, mouth=0.2, L=(0.36, 0.30, 0.86))),
        (2.36, dict(hip=(-0.09, 0, 0.445))),
        (REL + 0.02, dict(hip=(0.10, 0, 0.50), lean=(0, 20, 18), head=(0, -20, -12), mouth=0.85, brow=-6, lid=0.0, L=(-0.20, 0.44, 0.70), fR=(-0.18, -0.16, 0.06), toe=(0, 36)), rush),
        (HIT, dict(hip=(0.08, 0, 0.50), lean=(0, 14, 6), head=(0, -14, -4), mouth=0.4, brow=8, smile=0.5, fR=(-0.12, -0.17, 0.0), toe=(0, 6), gaze=(1, 0, -0.10))),
        (HIT + 0.12, dict(hip=(0.02, 0, 0.47), lean=(0, 6, 2), brow=16, lid=0.0), brake), (3.42, dict(hip=(0, 0, 0.49), lean=(0, 6, 0), head=(0, -4, -2), mouth=0.0, brow=-8, smile=0.8, lid=0.2, fL=(0.20, 0.17, 0), fR=(-0.16, -0.17, 0), toe=(0, 0))),
        (3.85, dict(hip=(-0.04, 0, 0.46), lean=(0, -8, 0), head=(0, 0, -2), brow=-14, gaze=(1, 0, -0.12))), (4.75, dict(head=(-2, -5, -4), lid=0.34, smile=1.0)),
        (4.90, dict(gaze=(1, -1.1, 0.05))), (5.25, dict(lean=(0, -9, -16), head=(-4, -7, -38), gaze=(1, -0.03, 0.02), lid=0.42, brow=-10)), (5.50, dict(br=0.7, bl=-0.3, hy=-6, hl=0.008), pop), (SNAG, dict()),
        (SNAG + 0.10, dict(hip=(0.03, 0, 0.465), lean=(0, 6, -6), head=(-2, -4, -34), lid=0.05, brow=10, br=0.0, bl=0.0, wide=0.4, smile=0.2, hy=0.0, hl=0.0), brake), (SNAG + 0.20, dict(gaze=(1, 1.0, -0.05))), (SNAG + 0.36, dict(lean=(0, 4, 0), head=(0, 0, 0), gaze=(1, 0, -0.22), brow=-4, lid=0.12, wide=0.1, smile=0.0)),
        (6.90, dict(lean=(0, 5, 0), brow=-18)), (7.12, dict(hip=(0.05, 0, 0.42), lean=(0, 22, 0), head=(0, -14, 0), brow=-24, lid=0.25)), (7.32, dict(hip=(-0.14, 0, 0.37), lean=(0, -21, 0), head=(0, 6, 0), low=0.45, lid=0.55, mouth=0.25, brow=-27, toe=(0, 0))),
        (J, dict(hip=(-0.17, 0, 0.36), lean=(0, -25, 0), head=(0, 4, 0), lid=0.62)),
        (J + 0.09, dict(lid=0.0, low=0.0, wide=1.0, brow=22, browz=0.03, mouth=0.8)),
        (J + 0.32, dict(hip=(0.17, 0, 0.49), lean=(0, 31, -4), head=(0, -24, -10), mouth=1.0, gaze=(1, 0, -0.10), fL=(0.30, 0.17, 0.0), fR=(-0.34, -0.22, 0.34), kR=(1, -0.1, -0.6), toe=(-4, 60)), brake),
        (J + 0.52, dict(hip=(0.20, 0, 0.48), lean=(3, 35, -6), head=(0, -27, -12), fR=(-0.38, -0.24, 0.38))), (J + 0.72, dict(hip=(0.17, 0, 0.49), lean=(-4, 28, -2), head=(0, -22, -10), fR=(-0.34, -0.21, 0.34))),
        (J + 1.02, dict(hip=(0.03, 0, 0.49), lean=(0, 2, 0), head=(0, -2, -4), mouth=0.4, wide=0.6, brow=4, browz=-0.012, fR=(-0.10, -0.17, 0.0), toe=(0, 0), kR=(1, -0.15, 0))),
        (J + 1.10, dict(hip=(0.02, 0, 0.455), lean=(0, 6, 0), head=(0, 6, -4), lid=1.0, mouth=0.1), rush), (J + 1.32, dict(hip=(0.02, 0, 0.485), lean=(0, 3, 0), head=(0, 0, -4), lid=0.05, wide=0.5, brow=12, browz=-0.008)),
        (9.12, dict(gaze=(1, 0, 0.0))), (9.24, dict(gaze=(1, -1.25, 0.0), wide=0.3)), (9.62, dict(lean=(0, 3, -12), head=(5, 5, -38), gaze=(1, -0.02, 0.02), lid=0.14, brow=17, browz=0.0, wide=0.0)), (9.86, dict(mouth=0.16, smile=0.9, hip=(0.02, 0, 0.465), head=(8, 6, -38))), (10.1, dict(hip=(0.02, 0, 0.48))), (sec, dict())], base)
    F, K0 = Vector((0.52, -0.075, 0.575)), Vector((0.17, -0.105, 0.700)); SWR = {}
    th = lambda t: math.radians(-84) * soft((t - 1.90) / 0.44) + math.radians(84 + 52) * (lin((t - 2.34) / (REL - 2.34)) ** 1.8 if t > 2.34 else 0)
    grab = lambda t: up(t, 3.12, 3.45)
    def pose(t):
        p = keys(t); g = grab(t); p["hip"] = (*p["hip"][:2], p["hip"][2] + 0.004 * math.sin(t * 2.7)); a = th(t)
        if t < REL: sw = lin((t - 1.9) / 0.2); p["R"] = tuple(Vector(p["R"]) + Vector((0.20 * math.sin(a), 0, 0.10 * (1 - math.cos(a)))) * sw)
        if t >= REL: R0 = Vector((0.10 + 0.20 * math.sin(th(REL)), -0.54, 1.04 + 0.10 * (1 - math.cos(th(REL))))); p["R"] = tuple(R0.lerp(Vector((0.56, -0.30, 0.96)), brake((t - REL) / 0.16)))
        if g > 0:
            q = qin(t); (u, hu), (v, hv) = H.at(q); w = up(t, SNAG - 0.02, SNAG + 0.12); A_, B_ = F.lerp(K0, u) + Vector((0, 0.03, 0.10)) * hu, F.lerp(K0, v) + Vector((0, -0.03, 0.10)) * hv; A2, B2 = F.lerp(K0, 0.70), F.lerp(K0, 0.18); A_, B_ = A_.lerp(A2, w), B_.lerp(B2, w)
            c = up(t, 3.7, 4.0) * (1 - w); s_ = math.sin(TAU * q / (H.L / 0.58) * 2); tu = tug(t); st = up(t, 7.12, 7.45) * (t < J); p["lean"] = (p["lean"][0], p["lean"][1] + 4 * c * s_ - 55 * tu + 1.2 * st * math.sin(t * 57), p["lean"][2]); p["head"] = (p["head"][0], p["head"][1] - 3 * c * s_ + 25 * tu, p["head"][2] + 1.5 * st * math.sin(t * 71)); p["hip"] = (p["hip"][0] - 0.35 * tu, p["hip"][1], p["hip"][2])
            pull = Vector((-0.55 * tu, 0, 0)); pre = up(t, 7.10, 7.40) * (t < J); jerkd = up(t, J + 0.05, J + 0.30, brake); back = up(t, J + 0.70, J + 1.05); d = pull + Vector((0.0, 0, -0.05)) * pre + Vector((0.20, 0, 0.06)) * jerkd * (1 - back) + Vector((-0.04, 0, -0.10)) * back
            p["L"] = tuple(Vector(p["L"]).lerp(A_ + d + Vector((0.02, 0.055, -0.045)) * up(t, 7.10, 7.40) * (1 - jerkd) + Vector((0.30, 0.02, 0.02)) * jerkd * (1 - back), g)); p["R"] = tuple(Vector(p["R"]).lerp(B_ + d + Vector((0.0, -0.05, 0.02)) * back, g)); fl = jerkd * (1 - up(t, J + 0.62, J + 0.92))
            if fl > 0: a2 = TAU * (t - J) / 0.34; p["R"] = tuple(Vector(p["R"]).lerp(Vector((0.12 + 0.25 * math.cos(a2), -0.62, 0.98 + 0.25 * math.sin(a2))), fl))      # one arm rows in the air
        if t > 7.3: p["hatmax"] = None                                                 # from here the hat gets loose
        w = up(t, 3.30, 3.42) * (1 - up(t, 3.58, 3.72)); p["R"] = tuple(Vector(p["R"]) + Vector((0.13, -0.03, 0.02)) * w)      # he bends forward: the hand waits before the belly, not in it
        return blink(p, t, (3.30, 4.62, 6.30, 9.02, 10.02))
    him.late(pose, root, sec, G4)
    # ------------------------------------------------ the anchor
    out = lambda t: Vector((math.sin(th(t)), -0.06, -math.cos(th(t)))).normalized()
    def ring_s(t): return root(t) @ Vector(pose(t)["R"])
    REST_ = lambda x: T(x, AY, fu_z(x) + 0.030) @ R("Z", 4) @ R("Y", -76) @ R("Z", 90) @ S(G4); fu_z = lambda x: float(fu.low(x, AY)); ringL = Vector((0, 0, 0.85))
    def scaled(ring, o_): M = anchor_at((0, 0, 0), o_).to_3x3().to_4x4() @ S(G4); M.translation = Vector(ring) - M.to_3x3() @ ringL; return M
    p0, v0 = ring_s(REL), None; D_ = HIT - REL; tgt = REST_(LAND) @ ringL + Vector((0.0, 0, 0.06)); g_ = 6.0; v0 = Vector(((tgt.x - p0.x) / D_, (tgt.y - p0.y) / D_, (tgt.z - p0.z) / D_ + g_ * D_ / 2))
    def anc(t):
        if t < REL: w = soft((t - 1.62) / 0.3); a = root(t) @ T(0.12, -0.475, 0.06) @ R("Z", 8 * (1 - w)); r_ = (a @ ringL).lerp(ring_s(t), w); return scaled(r_, out(t))
        if t < HIT: a = t - REL; v = v0 - Vector((0, 0, g_ * a)); u = soft(a / 0.3); return scaled(p0 + v0 * a - Vector((0, 0, g_ * a * a / 2)), out(REL).lerp(v.normalized(), u))
        a = t - HIT; M0, M1 = scaled(tgt, (v0 - Vector((0, 0, g_ * D_))).normalized()), REST_(ax(t)); u = brake(a / 0.10); wob = 3.5 * math.sin(t * 23) * lin(pulse(t)) - 5 * tug(t) * 10 * 0.3 + 5 * up(t, 7.1, 7.5) * (1 - up(t, J, J + 0.2)); q = M0.to_quaternion().slerp(M1.to_quaternion(), u); M = Matrix.LocRotScale(M0.translation.lerp(M1.translation + Vector((0, 0, 0.012 * math.sin(math.pi * lin(a / 0.22)))) - Vector((0, 0, 0.012 * up(t, SNAG, SNAG + 0.1))), u), q, Vector((G4,) * 3)); return M @ R("X", wob * 0.6)
    # ------------------------------------------------ the hat that stays in the air
    HO, HP, HF = J + 0.02, J + 0.66, J + 1.06
    def on_head(t, tilt=None):
        p = pose(t); M = root(t) @ head_of(p)[1] @ T(-0.01, 0, 0.415) @ R("Y", -7); return M @ tilt if tilt else M
    CROOK = T(-0.01, -0.02, 0.032) @ R("X", 13) @ R("Y", -13) @ R("Z", 40)
    H0 = on_head(HO); drop("x")
    def hat(t):
        a = t - HO; hov = Matrix.Translation(Vector((0.0, 0, 0.085 * pop(a / 0.24) - 0.006 * (1 + math.sin(a * 13)) * lin(a / 0.3) - 0.010 * up(t, HP - 0.06, HP)))) @ H0 @ R("Y", -9 * soft(a / 0.25) + 5 * math.sin(a * 11)) @ R("Z", 130 * a)
        if t < HP: return hov
        u = lin((t - HP) / (HF - HP)); E_ = on_head(HF, CROOK); w = soft(u); q = hov.to_quaternion().slerp(E_.to_quaternion(), w); l = hov.translation.lerp(E_.translation, w); l.z = hov.translation.z + (E_.translation.z - hov.translation.z) * u ** 2.6 + 0.045 * math.sin(math.pi * u); return Matrix.LocRotScale(l, q, Vector((G4,) * 3))
    mud = "#3a2618"; fl_ = lambda x, y: fu.low(x, y); gr = [Grit("m0", (LAND + 0.05, AY, 0.03), (0.1, 0, 1), 1.7, 0.6, 160, 9.81, HIT, 0.05, mud, (0.003, 0.011), 3, floor=fl_, r=0.03)]
    for j in range(6): t = T0 + 0.30 + 0.40 * j; gr.append(Grit("m%d" % (j + 1), (ax(t) - 0.02, AY, 0.035), (-0.5, 0, 0.9), 0.62, 0.6, 26, 9.81, t, 0.30, mud, (0.002, 0.008), 10 + j, floor=fl_, r=0.03))
    for j, (x, y) in enumerate(((-0.45, -0.49), (0.45, -0.49), (-0.45, 0.49), (0.45, 0.49))): gr.append(Grit("w%d" % j, (CX0 + (x - 0.24) * G4, y * G4, 0.02), (-0.7, 0, 0.8), 1.5, 0.5, 60, 9.81, J, 0.10, mud, (0.003, 0.010), 30 + j, floor=fl_, r=0.018))
    gr.append(Grit("sn", (STOP - 0.01, AY, 0.03), (-0.3, 0, 1), 0.9, 0.7, 50, 9.81, J, 0.05, mud, (0.002, 0.009), 41, floor=fl_, r=0.025))
    far, tg = Vector((1.36, -2.10, 0.62)), Vector((0.40, 0, 0.405)); cam = Cam([(0, far, tg, 42.5, 8, (-0.05, -0.1, 0.5)), (6.2, far, tg, 42.5, 8, (-0.05, -0.1, 0.5)), (7.5, far + Vector((-0.05, 0.16, 0)), tg + Vector((-0.01, 0, 0)), 43, 8, (0, -0.1, 0.5)), (9.2, far + Vector((-0.05, 0.16, 0)), tg + Vector((0.0, 0, 0)), 43, 8, (0, -0.1, 0.5)), (sec, far + Vector((-0.05, 0.16, 0)), tg + Vector((0.0, 0, 0)), 43, 8, (0, -0.1, 0.5))], lambda t: np.array(quake(t, HIT, 0.006, 0.35)) + np.array(quake(t, J + 0.15, 0.011, 0.45)) + np.array(quake(t, SNAG, 0.003, 0.25)))
    PILE = (-0.42, 0.10, 0.535)
    def fr(i):
        t = i / FPS; C = cartM(t); ct.root.matrix_basis = C; ang = (cx(t) - CX0) / (0.30 * G4)
        for a, b in wheels:
            for q, m in a: q.matrix_basis = b @ Matrix.Rotation(ang, 4, "Y") @ b.inverted() @ m
        p = pose(t); off = HO <= t < HF
        if off: p["hat"] = False
        if t >= HF: k = 1 + 0.6 * math.exp(-7 * (t - HF)) * math.sin(22 * (t - HF)); p["hx"], p["hy"], p["hz"] = 13 * k, -13 * k, 40; p["hl"] = 0.032
        r = root(t); him.set(p, r, t); drop("hat")
        if off: k = K.Kit("hat", hat(t)); K.strawhat(k, Matrix())
        an.animation_data_clear(); an.matrix_basis = anc(t)               # sets its size too: `moving` alone does not
        if 1.9 < t < HIT + 0.1: moving(an, i, anc)
        xa = ax(t); fu.set(xa if t >= HIT else 9.0, 1 + 0.25 * up(t, SNAG, J)); [g.set(t) for g in gr]; ring = anc(t) @ ringL; hL, hR = r @ Vector(p["L"]), r @ Vector(p["R"]); up_ = Vector((0, 0, G4)); pile = [C @ Vector(q) for q in coil(PILE, 0.15, 5.0 - 3.2 * up(t, REL, HIT) + 0.75 * qin(t) * (t > T0), 0.012)]; g = grab(t); gone = up(t, J + 0.05, J + 0.12) * (1 - up(t, J + 0.80, J + 0.95)); back_, front = hL, hR
        if t < REL + 1e-6: ln = [*pile, *bezier(pile[-1], pile[-1] + up_ * 0.35, hR + Vector((-0.12, 0.05, -0.10)), hR, 16)[1:], *([ring] if (ring - hR).length > 0.004 else [])]
        else:
            q = H.at(qin(t)); w = t > SNAG; front, back_ = (hR, hL) if gone < 0.5 else (hL, hL)
            if g >= 1 and not w: hold = [k for k in (0, 1) if q[k][1] < 0.02] or [0]; hh = (hL, hR); front = max((hh[k] for k in hold), key=lambda v: v.x); back_ = min((hh[k] for k in hold), key=lambda v: v.x)
            if t < 3.30: back_ = front
            dist = (ring - front).length; loose = 1.10 - 0.098 * up(t, 3.40, T0) if t < J else 1.0015 + (0.045 * lin((t - J) / 0.17)) * 1.0
            if t < HIT: a = (t - REL) / D_; seg = bezier(front, front + (ring - front) * 0.3 + Vector((0, 0, 0.10)), ring - (v0 - Vector((0, 0, g_ * (t - REL)))).normalized() * 0.3 * dist, ring, 40)
            else: seg = hang(front, ring, dist * loose, 40, lambda x, y: fu.low(x, y) + 0.006); tt = max(t - SNAG, 0) if t < 6.42 else (t - 6.55 if 6.55 < t < 6.89 else t - 6.89 if t < 7.2 else 9); a = np.linspace(0, 1, 40); seg[:, 1] -= 0.075 * np.sin(math.pi * a) * up(t, J + 0.02, J + 0.25); fall = 0.26 * math.exp(-((t - HIT) / 0.11) ** 1.5); seg[:, 2] += fall * np.sin(math.pi * a) ** 0.8; seg[:, 2] += (0.016 * math.exp(-6 * tt) * np.sin(math.pi * a) * math.sin(tt * 85)) * (t > SNAG and tt >= 0)
            s = t - HIT
            if 0 <= s < 0.295:                                             # the rope falls out of the air point by point, from its two ends to the middle; from picture 81 on it lies as before
                low = seg.copy(); low[:, 2] -= fall * np.sin(math.pi * a) ** 0.8; e = v0 - Vector((0, 0, g_ * D_)); D0 = (tgt - front).length; A0 = bezier(front, front + (tgt - front) * 0.3 + Vector((0, 0, 0.10)), tgt - e.normalized() * 0.3 * D0, tgt, 40)
                w = a[:, None] ** 6; k_ = soft(s / 0.27); f3 = low.copy(); f3[:, :2] = A0[:, :2] + (low[:, :2] - A0[:, :2]) * k_; f3[:, 2] = np.maximum(low[:, 2], A0[:, 2] - 0.35 * s - 4.4 * s * s); f3 = f3 + (np.array(ring) - f3[-1]) * w; f3[:, 2] = np.maximum(f3[:, 2], low[:, 2]); q_ = f3.copy()
                for _ in range(8): q_[1:-1] = (q_[:-2] + 2 * q_[1:-1] + q_[2:]) / 4
                f3 = f3 + (q_ - f3) * lin(s / 0.05); f3[:, 2] = np.maximum(f3[:, 2], low[:, 2]); seg = f3 + (seg - f3) * up(s, 0.22, 0.295)
            m = [] if (front - back_).length < 0.01 else [front]; ln = [*pile, *bezier(pile[-1], pile[-1] + up_ * 0.30, back_ + Vector((-0.07, 0.02, -0.07)), back_, 14)[1:], *m, *seg[1:]]
        cord("line", ln, 0.0052); cam.set(t); a = cam.w(t); fl = (a[:3], a[3:6], a[6])
        if i < 40: eye_flight(cam.c, him, fly_out(i), *fl)
        elif i >= n - 40: eye_flight(cam.c, him, fly_in(i, n), *fl)
    return fr
