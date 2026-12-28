"""en3b_card, the end: on the song's drop the camera cuts from letter to letter, on the fourth beat the whole steel word stands there, a planet's edge lights up behind it and sparks fly; then over_card.py writes the name and the year.
The letters are those of the title (film_title.py). No name stands in here or in the raw pictures."""
import math
import numpy as np
from anim import *
from film import shot
import film_title as TI, beat
B = beat.BEAT; LOGO, NAME_, YEAR, OUT = 4, 6, 7, 11.5                      # beats
ORANGE, COLD = (1.0, 0.36, 0.08), (0.80, 0.90, 1.0)


def _floor():
    """black wet metal: a mirror with scratches and dull patches"""
    m = bpy.data.materials.new("card_floor"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"][0]; tc = N("ShaderNodeTexCoord")
    def noise(s, d, dis=0.0): n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; n.inputs["Distortion"].default_value = dis; L(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]
    def rng(x, a, b_, c, d): r = N("ShaderNodeMapRange"); [setattr(r.inputs[k], "default_value", v) for k, v in ((1, a), (2, b_), (3, c), (4, d))]; L(x, r.inputs[0]); return r.outputs[0]
    b.inputs["Base Color"].default_value = (0.012, 0.013, 0.015, 1); b.inputs["Metallic"].default_value = 0.0; b.inputs["Specular IOR Level"].default_value = 0.8; L(rng(noise(0.9, 6, 0.6), 0.42, 0.62, 0.05, 0.42), b.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.012; L(noise(7.0, 7), bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    me = bpy.data.meshes.new("card_floor"); me.from_pydata([(-60, -14, 0), (60, -14, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new("card_floor", me); bpy.context.scene.collection.objects.link(o); return o


def _emit(name, col, power):
    """light by itself; the vertex colour says how strong"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "c"; o = nt.nodes.new("ShaderNodeOutputMaterial"); e.inputs["Strength"].default_value = power; nt.links.new(a.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m, e


RIM = dict(r=30.0, y=24.0, top=7.6)                                     # the planet behind: radius, how far behind, height of its edge over the floor
def _planet():
    """the thin bright edge of a dark planet, brightest behind the middle of the word; a dark ball in front of it needs no picture, the world is black"""
    n = 720; P, F, C = [], [], []
    for lay, (d0, d1) in enumerate(((0.0, 0.075), (0.075, 0.95))):
        k0 = len(P)
        for i in range(n + 1):
            a = math.radians(-62 + 124 * i / n); g = math.exp(-(a / 0.17) ** 2) + 0.30 * math.exp(-(a / 0.42) ** 2)
            for d, s in ((d0, 1.0 if lay == 0 else 0.055), (d1, 0.9 if lay == 0 else 0.0)):
                r = RIM["r"] + d; P.append((r * math.sin(a), RIM["y"], RIM["top"] - RIM["r"] + r * math.cos(a))); w = min(1.0, g * 1.1); C.append(tuple(s * g * q for q in ((1.0, 0.30 + 0.45 * w, 0.05 + 0.55 * w * w) if lay == 0 else (1.0, 0.33, 0.07))))
        F += [(k0 + 2 * i, k0 + 2 * i + 2, k0 + 2 * i + 3, k0 + 2 * i + 1) for i in range(n)]
    me = bpy.data.meshes.new("card_rim"); me.from_pydata(P, [], F); c = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.array([(*q, 1) for q in C], np.float32).ravel()); m, e = _emit("card_rim", None, 1.0); me.materials.append(m); o = bpy.data.objects.new("card_rim", me); bpy.context.scene.collection.objects.link(o); return o, e


class Sparks:
    """glowing bits: born at t0, thrown, they fall, bounce once and go out. Every one is a thin streak as long as its way in half a picture"""
    def __init__(s, name, t0, at, spread, n, v, up_, life, seed, size=0.006, long=0.030):
        g = np.random.default_rng(seed); s.t0 = t0 + g.uniform(0, 0.05, n); s.p = np.array(at)[g.integers(0, len(at), n)] + g.normal(0, 1, (n, 3)) * np.array(spread); a = g.uniform(0, 2 * math.pi, n); q = v * g.random(n) ** 0.7; s.v = np.stack([q * np.cos(a), q * np.sin(a) * 0.6 - 0.25 * v, up_ * g.uniform(0.25, 1.0, n)], 1); s.life = life * g.uniform(0.35, 1.0, n); s.w = size * g.uniform(0.5, 1.3, n); s.n = n; s.long = long
        F = [f for i in range(n) for f in ((6 * i, 6 * i + 1, 6 * i + 4, 6 * i + 3), (6 * i + 1, 6 * i + 2, 6 * i + 5, 6 * i + 4), (6 * i + 2, 6 * i, 6 * i + 3, 6 * i + 5))]; me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, -9)] * (6 * n), [], F); me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); m, _ = _emit(name, None, 14.0); me.materials.append(m); s.o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o)
    def way(s, t):
        a = np.maximum(t - s.t0, 0)[:, None]; G = 5.2; vz = s.v[:, 2:3]; T = (vz + np.sqrt(vz * vz + 2 * G * np.maximum(s.p[:, 2:3], 0.0))) / G; b = np.maximum(a - T, 0); u = np.minimum(a, T); drag = 1 - 0.25 * np.minimum(a, 1)
        x = s.p + s.v * a * drag; z = s.p[:, 2:3] + vz * u - G * u * u / 2; h = 0.32 * np.abs(vz - G * T); z = np.where(a > T, np.maximum(h * b - G * b * b / 2, 0.004), z); x[:, 2:3] = np.maximum(z, 0.004); return x
    def set(s, t):
        a = t - s.t0; on = (a > 0) & (a < s.life); s.o.hide_render = not on.any()
        if s.o.hide_render: return
        p0, p1 = s.way(t - s.long), s.way(t); d = p1 - p0; L_ = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; d /= L_; e = np.cross(d, [0.13, 1.0, 0.21]); e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; f = np.cross(d, e); w = (s.w * np.clip(1.25 - a / s.life, 0, 1))[:, None] * on[:, None]
        V = np.empty((s.n, 6, 3), np.float32)
        for k in range(3): q = 2.094 * k; o = e * math.cos(q) + f * math.sin(q); V[:, k] = p0 + o * w * 0.25; V[:, 3 + k] = p1 + o * w
        V[~on] = (0, 0, -9); u = np.clip(a / s.life, 0, 1)[:, None]; c = np.concatenate([np.ones((s.n, 1)), 0.62 - 0.45 * u, 0.26 - 0.24 * u, np.ones((s.n, 1))], 1) * np.concatenate([np.repeat(1 - 0.75 * u, 3, 1), np.ones((s.n, 1))], 1); me = s.o.data; me.vertices.foreach_set("co", V.ravel()); me.color_attributes["c"].data.foreach_set("color", np.repeat(c.astype(np.float32), 6, 0).ravel()); me.update()


def after(t, t0, tau): return math.exp(-(t - t0) / tau) if t >= t0 - 1e-6 else 0.0


@shot("en3b_card", spp=20, noise=0.035, ev=0.0, blur=False)
def en3b_card(o):
    sc = bpy.context.scene; E.world((0.0, 0.0, 0.0), 0.0); q = TI.LOOKS["graze"]
    mats = [TI.steel("card_face", q["face"], 0.30), TI.steel("card_edge", q["edge"], 0.20, bump=0.4), TI.steel("card_side", tuple(c * 0.8 for c in q["face"]), 0.34)]; L_ = [TI.letter(c, mats) for c in TI.NAME]
    x = -TI.WIDE / 2; X = []
    for c in TI.NAME: w = TI.LET[c][2] * TI.THIN; X.append(x + w / 2); x += w + TI.GAP
    for ob, a in zip(L_, X): ob.location = (a, 0, 0)
    _floor(); rim, glow = _planet(); feet = [(a, y, 0.02) for a in X for y in (-0.2, 0.2)]
    back = E.area("card_back", (0, 5.0, 2.6), (0, 0, 0.55), (9.0, 1.2), 1.0, ORANGE); side = [E.area("card_l", (-5.2, 1.6, 0.9), (-1.2, 0, 0.5), (0.5, 2.2), 1.0, ORANGE), E.area("card_r", (5.2, 1.6, 0.9), (1.2, 0, 0.5), (0.5, 2.2), 1.0, ORANGE)]
    import film_build as BU
    [BU.FI.only(l, L_) for l in [back] + side]                         # the orange lamps light the steel only: in the wet floor one sees them as big patches
    top = E.area("card_top", (0, -0.9, 3.6), (0, 0, 0.5), (7.0, 0.5), 1.0, COLD); front = E.area("card_front", (0, -6.5, 2.4), (0, 0, 0.5), (6.0, 0.8), 1.0, COLD); sweep = E.area("card_sweep", (0, -2.6, 1.3), (0, 0, 0.5), (0.22, 2.4), 1.0, (1, 1, 1))
    sp = [Sparks("card_s0", 0.0, [(X[0], -0.1, 0.9), (X[1], -0.1, 0.9)], (0.2, 0.08, 0.05), 420, 2.2, 1.8, 0.8, 1), Sparks("card_s1", B, [(X[3], -0.1, 0.8)], (0.3, 0.08, 0.05), 300, 2.0, 1.6, 0.7, 2), Sparks("card_s2", 2 * B, [(X[6], -0.1, 0.8)], (0.3, 0.08, 0.05), 300, 2.0, 1.6, 0.7, 3), Sparks("card_s3", LOGO * B, feet, (0.12, 0.05, 0.02), 1100, 4.6, 4.4, 1.7, 4, 0.0036, 0.036), Sparks("card_s4", NAME_ * B, feet, (0.12, 0.05, 0.02), 420, 2.0, 2.0, 0.9, 5), Sparks("card_s5", YEAR * B, feet, (0.12, 0.05, 0.02), 420, 2.0, 2.0, 0.9, 6)]
    g = np.random.default_rng(9); ember = [Sparks("card_e%d" % k, (LOGO + 0.4 + 0.5 * k) * B, [(a, 1.2, 0.05) for a in np.linspace(-4, 4, 17)], (0.5, 1.2, 0.02), 26, 0.35, 3.4, 2.4, 20 + k, 0.0045, 0.02) for k in range(14)]
    cam = sc.camera or E.camera((0, -7, 0.5), (0, 0, 0.5), 35); cam.data.dof.use_dof = False
    # close looks: from where, to where, lens; they glide while the beat lasts
    near = [((X[0] - 0.75, -0.95, 0.10), (X[1] + 0.05, 0, 0.62), 26, (0.10, 0.02, 0.02)), ((X[5] + 0.35, -0.80, 0.86), (X[2], 0, 0.50), 24, (-0.12, 0.0, -0.03)), ((X[8] + 0.75, -0.92, 0.12), (X[7] - 0.10, 0, 0.60), 26, (-0.10, 0.02, 0.02)), ((X[4], -1.50, 0.06), (X[4], 0, 0.60), 22, (0.0, 0.16, 0.0))]
    def fr(i):
        t = i / FPS; n = min(int(t / B + 1e-6), LOGO); a = t - n * B
        if n < LOGO: p, g_, lens, d = near[n]; u = a / B; v = 0.35 * u + 0.65 * (1 - (1 - u) ** 3); put(cam, tuple(p[k] + d[k] * 2.2 * v for k in range(3)), tuple(g_[k] + d[k] * 1.2 * v for k in range(3)), lens)
        else: u = (t - LOGO * B) / ((OUT - LOGO) * B); put(cam, (0.0, -6.35 + 0.75 * u + 0.45 * after(t, LOGO * B, 0.12), 0.30), (0.0, 0, 0.50), 36)
        hit = after(t, n * B, 0.16) if n < LOGO else after(t, LOGO * B, 0.22) + 0.35 * after(t, NAME_ * B, 0.18) + 0.35 * after(t, YEAR * B, 0.18); far = n >= LOGO
        back.data.energy = (420 if far else 260) * (1 + 1.8 * hit); [setattr(l.data, "energy", (130 if far else 90) * (1 + 2.0 * hit)) for l in side]; top.data.energy = (60 if far else 34) * (1 + 1.2 * hit); front.data.energy = (60 if far else 14) * (1 + 0.8 * hit)
        k = (a / B) if not far else ((t - (LOGO + 0.6) * B) / (2.6 * B)) % 1.9; mid = near[n][1][0] if not far else 0.0; w = 1.6 if not far else 4.4; sx = mid + w * (2 * k - 1); sweep.location = (sx, -1.7 if not far else -2.6, 1.2); E.look_at(sweep, (sx * 0.9, 0, 0.5)); sweep.data.energy = (26 if not far else 60) * (1 if k < 1.05 else 0) + 1e-4
        glow.inputs["Strength"].default_value = (9.0 * (0.55 + 0.45 * soft((t - LOGO * B) / (3 * B))) * (1 + 2.2 * after(t, LOGO * B, 0.25) + 0.5 * after(t, NAME_ * B, 0.2) + 0.5 * after(t, YEAR * B, 0.2))) if far else 0.0; rim.hide_render = not far
        [s.set(t) for s in sp + ember]
    fr.marks = lambda i: {}; return fr
