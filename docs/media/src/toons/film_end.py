"""Act 9, the end: en1_size (how small the dart is, how big it would have to be), en3_card (credits), en4_anchor (the last joke: his anchor has gone round the whole Moon)"""
import math
import visor                                                       # keeps his face inside the helmet
from anim import *
from film import shot
import scenes as Q

SHARE = 0.34                                                         # the man on the Moon, as in the sample bonk


# ------------------------------------------------------------------ en1: the studio
def wave(t, a, b, w): return math.sin((t - a) * 6.283 * w) if a < t < b else 0.0


def hand_kit(name, root, curl=(0.15, 0.15, 0.15, 0.15), lift=(0, 0, 0, 0)):
    """low poly right hand of a grown man, 18 cm, palm down on z = 0, fingers along +x, sleeve and cuff of the pirate"""
    k = K.Kit(name, root, 3); sk, nv, go = K.mat("handskin", K.SKIN, 0.6, bevel=0.002), K.mat("handnavy", "#1f2a44", bevel=0.003), K.mat("handgold", "#e0a526", 0.35, 0.9, bevel=0.002)
    k.box(0.088, 0.080, 0.030, sk, T(0.040, 0, 0.020), 0.86, 0.22); k.limb((0.012, 0, 0.022), (-0.045, 0, 0.026), 0.029, 0.027, sk, 8)
    for j, (y, L) in enumerate(((0.030, 0.072), (0.010, 0.082), (-0.011, 0.076), (-0.031, 0.058))):
        a = Vector((0.080, y, 0.020)); q = math.radians(18 * lift[j]); d = Vector((math.cos(q), y * 1.6, math.sin(q))).normalized(); b = a + d * L * 0.52; c = q - math.radians(20 + 60 * curl[j]); e = b + Vector((math.cos(c), y * 1.6, math.sin(c))).normalized() * L * 0.48; e.z = max(e.z, 0.0085) if not lift[j] else e.z
        k.limb(a, b, 0.0098, 0.0090, sk, 7); k.ball(0.0094, sk, T(*b), 1, 0.02); k.limb(b, e, 0.0090, 0.0072, sk, 7); k.ball(0.0076, sk, T(*e), 1, 0.02)
    a, b, e = Vector((0.018, 0.036, 0.018)), Vector((0.046, 0.062, 0.014)), Vector((0.076, 0.070, 0.0105)); k.limb(a, b, 0.0130, 0.0105, sk, 7); k.ball(0.0108, sk, T(*b), 1, 0.02); k.limb(b, e, 0.0105, 0.0080, sk, 7); k.ball(0.0084, sk, T(*e), 1, 0.02)
    k.limb((-0.030, 0, 0.034), (-0.075, 0, 0.038), 0.043, 0.045, go, 9); k.limb((-0.066, 0, 0.038), (-0.52, 0, 0.075), 0.041, 0.060, nv, 9); return k


def ruler_kit(root):
    """20 cm, true marks: 0 at the end of the scale, a line every millimetre; x = along, marks at the edge y = 0"""
    k = K.Kit("ruler", root, 4); wd, bk = K.mat("rulerwood", "#e8c15a", 0.55, vary=0, bevel=0.0008), K.mat("rulerink", "#17130c", 0.8, vary=0, bevel=0); k.box(0.212, 0.030, 0.0030, wd, T(0.100, -0.015, 0.0015), 1, 0.06); v, f = [], []
    for i in range(201):
        L = 0.0105 if i % 10 == 0 else 0.0078 if i % 5 == 0 else 0.0048; w = 0.00034 if i % 10 == 0 else 0.00018; x = i / 1000; n = len(v); v += [(x - w, -0.0002, 0.00312), (x - w, -L, 0.00312), (x + w, -L, 0.00312), (x + w, -0.0002, 0.00312)]; f.append((n, n + 1, n + 2, n + 3))
    k.add(v, f, bk); F = bpy.data.fonts.load("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
    for c in range(0, 21, 1):
        q = bpy.data.curves.new("num", "FONT"); q.body = str(c); q.font = F; q.size = 0.0092; q.align_x = "CENTER"; q.materials.append(bk); o = bpy.data.objects.new("num", q); bpy.context.scene.collection.objects.link(o); o.parent = k.root; o.matrix_basis = T(c / 100, -0.0190, 0.00314)
    return k


def big_rover(root):
    """a rover of the size of Spirit out of its true measures: 1.6 m long, 2.3 m wide over the wings, 1.5 m high, wheels 26 cm. Front = +x. Own simple model, no signs on it"""
    k = K.Kit("bigrover", root, 5); wh, gy, dk, fo, ce, li = K.mat("rv_white", "#dfe2e4", 0.5), K.mat("rv_grey", "#8d959c", 0.45, 0.35), K.mat("rv_dark", "#33383e", 0.6), K.mat("rv_foil", "#c98f3a", 0.35, 0.75, vary=0.3), K.mat("rv_cell", "#17264f", 0.55, 0.0, vary=0.25, spec=0.25, bevel=0), K.mat("rv_panel", "#c9ccd0", 0.5)
    k.box(0.80, 0.56, 0.24, fo, T(-0.02, 0, 0.50), 1.0, 0.10); k.box(0.86, 0.62, 0.05, wh, T(-0.02, 0, 0.635), 1.0, 0.10)
    out = [(0.50, 0.34), (0.30, 0.62), (0.12, 1.15), (-0.34, 1.15), (-0.48, 0.66), (-0.92, 0.40)]; poly = out + [(x, -y) for x, y in out[::-1]]; k.prism(poly, 0.022, li, T(0, 0, 0.675)); v, f = [], []
    def inside(x, y):
        c = False; n = len(poly)
        for i in range(n):
            (a, b), (p, q) = poly[i], poly[(i + 1) % n]
            if (b > y) != (q > y) and x < (p - a) * (y - b) / (q - b) + a: c = not c
        return c
    for i in range(-10, 7):
        for j in range(-13, 13):
            x, y = i * 0.088, j * 0.088 + 0.044; h = 0.040; q = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
            if all(inside(a * 1.03, b * 1.02) for a, b in q) and not (x > 0.16 and abs(y) < 0.20): n = len(v); v += [(a, b, 0.6885) for a, b in q]; f.append((n, n + 1, n + 2, n + 3))
    k.add(v, f, ce)
    for sg in (1, -1):                                              # legs: a rocker with the front wheel, a bogie with the two others
        y = sg * 0.42; pv, bo, W = (0.02, y, 0.47), (-0.36, y, 0.34), sg * 0.51; k.limb((0.02, sg * 0.26, 0.47), (0.02, sg * 0.45, 0.47), 0.045, 0.040, gy, 8); k.limb(pv, (0.44, y, 0.42), 0.030, 0.026, gy, 6); k.limb((0.44, y, 0.42), (0.56, y, 0.22), 0.027, 0.024, gy, 6); k.limb(pv, bo, 0.030, 0.028, gy, 6); k.ball(0.045, dk, T(*bo), 1, 0); k.limb(bo, (-0.10, y, 0.20), 0.024, 0.022, gy, 6); k.limb(bo, (-0.62, y, 0.20), 0.024, 0.022, gy, 6)
        for x in (0.56, -0.08, -0.64):
            k.limb((x, y - sg * 0.01, 0.20), (x, y + sg * 0.005, 0.13), 0.022, 0.022, gy, 6); k.limb((x, y - sg * 0.02, 0.13), (x, W, 0.13), 0.024, 0.024, dk, 7); M = T(x, W, 0.13) @ R("X", 90); k.lathe([(0.118, -0.080), (0.130, -0.066), (0.130, 0.066), (0.118, 0.080)], dk, M, 18); k.lathe([(0.075, 0.0805), (0.072, 0.086), (0.03, 0.090)], gy, M @ (R("X", 180) if sg > 0 else Matrix()), 12)
            for a in range(18): k.box(0.012, 0.012, 0.130, gy, M @ R("Z", 20 * a) @ T(0.130, 0, 0))
    k.box(0.10, 0.10, 0.05, gy, T(0.36, 0, 0.700)); k.limb((0.36, 0, 0.70), (0.36, 0, 1.33), 0.040, 0.030, wh, 8); k.lathe([(0.052, 0), (0.052, 0.04)], gy, T(0.36, 0, 1.02), 9); k.limb((-0.52, 0.24, 0.68), (-0.52, 0.24, 0.90), 0.016, 0.016, gy, 6); k.lathe([(0.03, -0.012), (0.14, 0.0), (0.14, 0.012)], wh, T(-0.52, 0.24, 0.92) @ R("Y", 24) @ R("X", 12), 12); k.limb((-0.60, -0.22, 0.68), (-0.60, -0.22, 1.10), 0.012, 0.008, wh, 6)
    k.limb((0.40, -0.16, 0.44), (0.58, -0.16, 0.50), 0.028, 0.026, gy, 6); k.limb((0.58, -0.16, 0.50), (0.60, 0.12, 0.46), 0.024, 0.022, gy, 6); k.lathe([(0.05, -0.04), (0.055, 0.04)], dk, T(0.61, 0.13, 0.46) @ R("Y", 90), 9); return k


def rover_head():
    """two round glass eyes on a bar; middle of the neck at 0, looks along +x, top 0.17 higher"""
    k = K.Kit("roverhead", None, 6); wh, gy, dk = K.mat("rv_white", "#dfe2e4", 0.5), K.mat("rv_grey", "#8d959c", 0.45, 0.35), K.mat("rv_lens", "#07090d", 0.06, vary=0, spec=0.9, bevel=0); C = K.colours(); k.limb((0, 0, -0.02), (0, 0, 0.07), 0.034, 0.034, gy, 8); k.box(0.10, 0.36, 0.075, K.mat("rv_bar", "#6f7a85", 0.5), T(0, 0, 0.095))
    for sg in (1, -1):
        M = T(0.02, sg * 0.125, 0.095) @ R("Y", 90); k.lathe([(0.066, -0.075), (0.074, -0.06), (0.074, 0.055), (0.066, 0.070)], K.mat("rv_eye", "#f1f1ee", 0.5), M, 12); k.lathe([(0.060, 0.066), (0.060, 0.0725)], K.mat("rv_dark", "#33383e", 0.6), M, 20); k.lathe([(0.047, 0.070), (0.044, 0.078), (0.028, 0.085), (0.004, 0.088)], dk, M, 20); k.ball((0.004, 0.0105, 0.0105), C["glint"], T(0.104, sg * 0.125 + 0.015, 0.114), 2, 0)
    k.box(0.05, 0.05, 0.04, gy, T(0.05, 0, 0.095)); return k


def stepper(path_len, stride=0.62, rise=0.075):
    """feet of a walk: gives (x left, z left, x right, z right) in the figure's space when he has gone the way s and has the speed v (0..1). At the end both feet are together"""
    off = 0.25 - path_len / stride
    def foot(p):
        p %= 1.0
        if p < 0.5: return stride / 4 - stride * p, 0.0
        u = (p - 0.5) / 0.5; return -stride / 4 + stride / 2 * soft(u), math.sin(math.pi * u) ** 0.8 * rise
    def at(s, v): p = s / stride + off; (a, b), (c, d) = foot(p), foot(p + 0.5); return a, b * v, c, d * v, p
    return at


DART1 = (0.90, 0.35)                                                 # where the dart lies (its middle)
GROW = (8.15, 9.05)
BIG = 2.5                                                            # 0.255 kg x 2.5^3 = 4.0 kg, the middle of 3 to 6 kg: 16 cm -> 40 cm


def hair_shut(k, on=True):
    """the pirate's hair is an open shell: closes it towards the face (the astronaut's: toon.py, the farmer's: film_pirate.py)"""
    if not on: return
    v, f = [], []
    for sg in (1, -1):
        o = len(v)
        for r, z in ((0.247, 0.150), (0.252, 0.32), (0.236, 0.42), (0.165, 0.505), (0.05, 0.545)): y = 0.225 * math.sqrt(max(1 - (0.050 / 0.232) ** 2 - ((z - 0.265) / 0.262) ** 2, 0)); v += [(r * math.cos(math.radians(78)), sg * r * math.sin(math.radians(78)) * 0.97, z), (0.050, sg * y * 0.88, min(z, 0.52))]
        f += [(o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2) for j in range(4)]
    k.add(v, f, K.colours()["hair"], k.H)


@shot("en1_size", spp=12, noise=0.06)
def en1_size(o):
    Q.backdrop("#d9d3c7"); Q.soft(1.0, 0.45); E.area("near", (1.6, -0.9, 1.5), (0.9, 0.35, 0), 0.7, 5, (1, 0.95, 0.88))
    d = Q.dart_free(Matrix()); d.root.parent = None; car = bpy.data.objects.new("size", None); bpy.context.scene.collection.objects.link(car); d.root.parent = car; dx, dy = DART1; base = d.root.matrix_basis.copy()
    RV = T(-0.85, -0.60, 0) @ R("Z", 24); big_rover(RV); hd = rover_head(); ru = ruler_kit(Matrix()); him = Actor("pirate", "him")
    def size(t):
        u = lin((t - GROW[0]) / (GROW[1] - GROW[0])); return 1 + (BIG - 1) * (0 if u <= 0 else 1 if u >= 1 else 1 - math.exp(-6.5 * u) * math.cos(8.2 * u) * (1 - u) ** 0.6)
    def dart(t): return T(dx, dy, 0) @ S(size(t)) @ T(0, -0.080, 0.0211) @ R("Z", 90)
    # the hand pushes the ruler in from the right, taps with a finger, takes the ruler away again
    hw = path([(0, 0.62, 0.082, 0.0), (0.35, 0.62, 0.082, 0.0), (1.25, 0.205, 0.082, 0.0), (1.42, 0.213, 0.082, 0.0), (1.75, 0.27, 0.050, 0.035), (2.10, 0.275, 0.000, 0.0), (3.30, 0.275, 0.000, 0.0), (3.55, 0.235, 0.040, 0.030), (3.72, 0.215, 0.082, 0.0), (4.35, 0.95, 0.10, 0.0)])
    def hand(t): y, x, z = hw(t); return T(dx + x, dy + y, z + 0.0032 * (abs(x - 0.082) < 0.03)) @ R("Z", -90 + 5 * soft((0.05 - x) / 0.05))
    y0 = -0.080
    def ruler(t): y = y0 + (hw(t)[0] - 0.213 if t < 1.42 or t > 3.72 else 0); return T(dx + 0.050, dy + y, 0) @ R("Z", 90) if t < 3.72 else T(dx + 0.050 + (hw(t)[1] - 0.082), dy + y0 + hw(t)[0] - 0.215, 0) @ R("Z", 90)
    look = path([(0, 0, 0, 0), (5.7, 0, 0, 0), (6.35, 27, 27, 0), (6.6, 24, 24, 0), (7.15, 24, 24, 0), (7.45, 25, 23, 15), (8.2, 25, 23, 15), (8.42, 25, 2, -4), (8.7, 25, 14, 0), (9.5, 25, 13, 0), (9.95, 58, -2, 0), (10.9, 34, -1, 0), (12.0, 34, -1, 0), (12.45, 5, 3, 0), (12.9, 5, 3, 0), (13.25, 14, 0, 12), (14, 14, 0, 12)])          # to the side, down, tilt
    def head(t): a, b, c = look(t); s = 0.6 * math.sin(t * 1.3); return RV @ T(0.36, 0, 1.33) @ R("Z", a - 24 + s) @ R("Y", b) @ R("X", c)
    # the man
    W0, W1, y_in, y_to = 8.95, 11.0, 3.45, 1.42; way = y_in - y_to; feet = stepper(way)
    def gone(t): u = lin((t - W0) / (W1 - W0)); a = 0.80; return way * ((u / a) if u < a else 1 + (u - a) / a * (1 - (u - a) / (1 - a) / 2) - 0.0) / (1 + (1 - a) / a / 2)
    speed = lambda t: lin((gone(t + 0.02) - gone(t - 0.02)) / 0.04 / (way / (W1 - W0)))
    face = lambda t: -90 + 88 * up(t, 10.95, 11.45)
    man = lambda t: T(-0.55, y_in - gone(t), 0) @ R("Z", face(t))
    proud = Keys([(0, dict(gaze=(1, 0.1, 0.05), lid=0.40, brow=-8, mouth=0.0, head=(0, -10, 0), L=(0.1, 0.42, 0.62), R=(0.1, -0.42, 0.62))), (10.6, dict()), (10.95, dict(gaze=(1, 0.5, -0.25))), (11.25, dict(gaze=(1, -0.55, -0.62), head=(0, 10, -24), brow=6, lid=0.16)), (11.5, dict()), (11.85, dict(L=(-0.02, 0.37, 0.60), R=(-0.02, -0.37, 0.60), eL=(-0.3, 1, 0.1), eR=(-0.3, -1, 0.1))), (12.0, dict(gaze=(1, -0.04, 0.0), brow=4, browz=0.026)), (12.25, dict(head=(0, -11, -4), lean=(0, -5, 0), lid=0.42, mouth=0.0)), (12.42, dict()), (12.60, dict(head=(0, 13, -4))), (12.80, dict(head=(0, -8, -4))), (12.98, dict(head=(0, 13, -4))), (13.20, dict(head=(0, -12, -4), hip=(0, 0, 0.515))), (13.5, dict(lid=0.60, brow=7, browz=0.040)), (14, dict(head=(0, -14, -4)))], dict(hip=(0, 0, 0.50)))
    # close with a long lens (so that the ruler measures truly), then one pull back: the dart gets small evenly and stays in the picture
    DP = Vector((dx, dy, 0.02)); PA, PB, TA, TB = Vector((2.55, 0.368, 0.98)), Vector((6.30, 0.42, 2.05)), Vector((0.912, 0.384, 0.012)), Vector((-0.3, 0.28, 0.41)); WA, WB = (PA - DP).length / 140, (PB - DP).length / 46.5; ks = [(0, (2.60, 0.372, 1.01), (0.918, 0.390, 0.010), 140, 11.0, tuple(DP))]
    for n in range(17):
        q = n / 16; u = soft(q); W = WA * (WB / WA) ** u; P = PA.lerp(PB, u); h = (W - WA) / (WB - WA); ks.append((3.75 + 2.1 * q, tuple(P), tuple((TA.lerp(DP, h)).lerp(TB, h) if h < 1 else TB), (P - DP).length / W, 11.0 + 5 * u, tuple(DP.lerp(Vector((0.2, 0.2, 0.5)), u))))
    cam = Cam(ks + [(14, (5.95, 0.40, 1.95), (-0.3, 0.30, 0.41), 46.5, 16.0, (0.2, 0.2, 0.5))])
    def fr(i):
        t = i / FPS; car.matrix_basis = dart(t); car["s"] = size(t); moving(hd.root, i, head)
        if t < 4.4:
            tap = [max(0, wave(t, 2.45, 3.05, 1 / 0.6 * 1.5)) if j == 0 else 0 for j in range(4)]; lf = [1.5 * tap[0], 0, 0, 0]; drop("hand"); h = hand_kit("hand", hand(t), (0.15, 0.12, 0.14, 0.2), lf); move(h.root, i, hand(t - 0.25 / FPS), hand(t + 0.25 / FPS), hand(t)); moving(ru.root, i, ruler)
        else: drop("hand"); ru.root.matrix_basis = T(0, 60, 0); ru.root.animation_data_clear()
        if t > W0 - 0.05:
            p = proud(t); v = speed(t)
            if v > 0.001:
                a, b, c, e, ph = feet(gone(t), v); sw = math.sin(2 * math.pi * (ph + 0.0)); p.update(fL=(a, 0.13, b), fR=(c, -0.13, e), toe=(b * -160 + 0, e * -160), hip=(0.02, 0, 0.475 + 0.022 * abs(sw) * 1.0), L=(0.06 - 0.24 * math.cos(2 * math.pi * ph) * v, 0.42, 0.63), R=(0.06 + 0.24 * math.cos(2 * math.pi * ph) * v, -0.42, 0.63), lean=(2.5 * sw * v, 3, 0))
            else:
                q = lin((t - 10.98) / 0.45); p["fL"] = (0, 0.13, 0.05 * max(0, math.sin(q * 2 * math.pi))); p["fR"] = (0, -0.13, 0.05 * max(0, -math.sin(q * 2 * math.pi))); r = up(t, W1, W1 + 0.3); p["hip"] = (0.02 * (1 - r), 0, 0.475 + (p["hip"][2] - 0.475) * r + 0.003 * math.sin(t * 3)); 
            p["fit"] = up(t, 11.88, 12.17)          # head comes up, one sees below the brim: the brows slide onto the forehead
            p = blink(p, t, (9.8, 11.62)); him.set(p, man(t)); hair_shut(him.k, t > 12.09); move(him.k.root, i, man(t - 0.25 / FPS), man(t + 0.25 / FPS), man(t))
        else: him.hide()
        cam.set(t)
    fr.marks = lambda i: dict(nose=dart(i / FPS) @ Vector((0, 0, 0)), tail=dart(i / FPS) @ Vector((0.16, 0, 0)), top=dart(i / FPS) @ Vector((0.08, 0, 0.025)), r0=ruler(i / FPS) @ Vector((0, 0, 0.003)), r16=ruler(i / FPS) @ Vector((0.16, 0, 0.003))); return fr


# ------------------------------------------------------------------ en3: the card. The picture is black, all the writing stands in over_end.py
@shot("en3_card", blur=False)
def en3_card(o):
    from PIL import Image
    return lambda i: Image.new("RGB", (o["w"], o["h"]), (0, 0, 0))


# ------------------------------------------------------------------ en4: one lap of the Moon
class Prints(Q.Moon):
    """the same Moon with two boot prints under his feet"""
    boots, sole = (), 0.0                                            # (x, y, direction), height of the sole
    def z(s, x, y, micro=True):
        h = np.nan_to_num(Q.Moon.z(s, x, y, micro)); x, y = np.asarray(x, float), np.asarray(y, float)
        for a, b, w in s.boots:
            c, n = math.cos(w), math.sin(w); u, v = (x - a) * c + (y - b) * n, -(x - a) * n + (y - b) * c; e = np.hypot(np.maximum(np.abs(u) - 0.024, 0) / 0.034, v / 0.033); k = np.clip((1.12 - e) * 6, 0, 1); h = h * (1 - k) + k * (s.sole + 0.0035 * (np.sin(u * 2 * math.pi / 0.020) > 0.2)) + 0.0055 * np.exp(-((e - 1.32) / 0.14) ** 2)
        return h


def fog_mat():
    m = bpy.data.materials.new("fog"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o, t, d, x, a, p = N("ShaderNodeOutputMaterial"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfDiffuse"), N("ShaderNodeMixShader"), N("ShaderNodeAttribute"), N("ShaderNodeMath"); a.attribute_name = "thick"; d.inputs[0].default_value = (0.9, 0.93, 0.95, 1); p.operation = "MULTIPLY"; p.inputs[1].default_value = 0; L = nt.links.new; L(a.outputs["Fac"], p.inputs[0]); L(p.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(d.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m, p


HIT = 154 / FPS                                                      # whack
GONE = 7.0


@shot("en4_anchor", spp=12, noise=0.06)
def en4_anchor(o):
    G = SHARE; YAW = -66; at0 = (-0.13, 0.0); m = Prints(9, craters=((1.4, 2.0, 0.6, 0.12), (-0.5, 1.5, 0.35, 0.07), (0.05, -0.75, 0.2, 0.035))); z0 = float(m.z(*at0)) - 0.009; m.sole = z0 - 0.0045; root0 = T(*at0, z0) @ R("Z", YAW) @ S(G); fl_, fr_ = (0.03, 0.155, 0.0), (0.03, -0.155, 0.0)
    m.boots = [(*(root0 @ Vector((f[0] + 0.045, f[1] + sg * 0.007, 0)))[:2], math.radians(YAW + sg * 9)) for f, sg in ((fl_, 1), (fr_, -1))]; m.build(); m.rocks(seed=8); fl = ground(m, -1.6, 1.6, -1.6, 1.6)
    Q.space(-122, 26, 5.6, (95.0, 7.6, 2.0)); C0 = Vector((0.46, -1.60, 0.40)); cam = Cam([(0, tuple(C0 + Vector((0.02, -0.10, 0.0))), (0.09, 0, 0.325), 38), (HIT, tuple(C0), (0.09, 0, 0.335), 38), (10, tuple(C0), (0.09, 0, 0.335), 38)], shake=lambda t: tuple(a + b for a, b in zip(quake(t, HIT, 0.010, 0.30), quake(t, HIT + 0.37, 0.022, 0.55, 2))))
    him = Actor("astronaut", "him"); K.mat("iron", "#79838d", 0.42, 0.25); K.mat("iron2", "#939da6", 0.40, 0.25); lit = [[n for n in K._m[q].node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs for q in ("iron", "iron2")]; [setattr(q["Emission Color"], "default_value", (0.62, 0.66, 0.70, 1)) for q in lit]; an = K.anchor(root=Matrix()); fogm, fogp = fog_mat()
    A = dict(fL=fl_, fR=fr_, helmet=True, kL=(1, 0.35, 0), kR=(1, -0.35, 0))
    keys = Keys([(0.0, dict(hip=(-0.20, 0, 0.275), lean=(0, 44, 0), head=(0, -22, 0), gaze=(1, 0, -0.25), L=(0.30, 0.25, 0.42), R=(0.30, -0.25, 0.42), eL=(0, 1, 0.3), eR=(0, -1, 0.3), brow=10, lid=0.30, mouth=0.0)),
        (0.28, dict(hip=(-0.21, 0, 0.245), lean=(0, 50, 0), head=(0, -10, 0), lid=0.75)), (0.80, dict(hip=(0.02, 0, 0.515), lean=(0, 6, 0), head=(0, 2, 0), L=(0.22, 0.52, 0.72), R=(0.22, -0.52, 0.72), toe=(26, 26), lid=0.1, brow=18, gaze=(1, 0, -0.3)), rush), (1.05, dict(toe=(14, 14), L=(0.10, 0.62, 0.86), R=(0.10, -0.62, 0.86))), (1.40, dict(toe=(0, 0), hip=(0, 0, 0.50))), (1.56, dict(hip=(-0.05, 0, 0.42), lean=(0, 14, 0), L=(0.16, 0.54, 0.60), R=(0.16, -0.54, 0.60), brow=4, lid=0.3)), (1.80, dict(hip=(0, 0, 0.492), lean=(0, 3, 0), gaze=(1, 0, -0.55), head=(0, 16, 0))),
        (1.98, dict(R=(0.46, 0.05, 0.86), eR=(0.3, -1, -0.2), L=(0.10, 0.48, 0.60), eL=(-0.6, 0.6, -0.5))), (2.12, dict(R=(0.50, -0.20, 0.60), lean=(0, 6, 5)), rush), (2.26, dict(R=(0.46, 0.05, 0.82), lean=(0, 4, 0))), (2.40, dict(R=(0.50, -0.20, 0.56), lean=(0, 7, 5)), rush), (2.62, dict(R=(0.12, -0.50, 0.62), eR=(-0.6, -0.6, -0.5), L=(0.20, 0.43, 0.56), lean=(7, 12, -6), head=(6, 20, 26), gaze=(1, 0.3, -0.6))), (2.75, dict(L=(0.16, 0.45, 0.36)), rush), (2.90, dict(L=(0.20, 0.43, 0.54))), (3.03, dict(L=(0.14, 0.46, 0.34)), rush),
        (3.35, dict(lean=(0, 0, 0), head=(0, -2, 0), gaze=(1, 0, 0), L=(0.08, 0.50, 0.60), R=(0.08, -0.50, 0.60), eL=(-0.6, 0.6, -0.5), eR=(-0.6, -0.6, -0.5), brow=8, lid=0.5)), (3.95, dict(hip=(0, 0, 0.512), lean=(0, -8, 0), head=(0, -10, 0), L=(0.02, 0.55, 0.68), R=(0.02, -0.55, 0.68), lid=1.0, brow=14, browz=0.02)), (4.08, dict()), (4.62, dict(hip=(-0.02, 0, 0.462), lean=(0, 9, 0), head=(0, 7, 0), L=(0.14, 0.47, 0.54), R=(0.14, -0.47, 0.54), lid=0.92, mouth=0.42, brow=6, browz=0.0)), (4.80, dict()),
        (5.02, dict(hip=(0, 0, 0.494), lean=(0, -2, 0), head=(0, -4, -3), gaze=(1, -0.02, 0.02), lid=0.30, mouth=0.30, brow=2, L=(0.10, 0.49, 0.60), R=(0.10, -0.49, 0.60))), (5.30, dict(head=(5, -5, -3), brow=-3)), (5.40, dict(gaze=(1, 0.95, 0.06), lid=0.18)), (5.54, dict(mouth=0.06, brow=8)), (6.12, dict(head=(0, -4, 38), lean=(0, -2, 8), gaze=(1, 0.75, 0.05))), (6.22, dict(wide=1.0, lid=0.0, brow=26, browz=0.035, mouth=0.55)), (HIT, dict(mouth=1.0, L=(0.16, 0.60, 0.80), R=(0.16, -0.60, 0.80))),
        (HIT + 2 / FPS, dict(hip=(0.10, 0, 0.50), lean=(0, -24, 0), head=(0, -30, 26), gaze=(1, 0, 0), L=(-0.22, 0.52, 0.88), R=(-0.22, -0.52, 0.92), eL=(0, 1, -0.2), eR=(0, -1, -0.2), toe=(20, 20)), brake), (HIT + 6 / FPS, dict(lean=(0, -30, 0), head=(0, -52, 4), L=(-0.30, 0.55, 1.0), R=(-0.26, -0.58, 0.96), fL=(-0.32, 0.22, 0.20), fR=(-0.20, -0.24, 0.12), toe=(45, 40)))], A)
    hop = lambda t: 0.036 * max(0.0, 1 - ((t - 1.10) / 0.30) ** 2)     # he pushes too hard for this little weight and floats for a moment
    out = C0 + Vector((-0.18, 0.0, -0.08)); START = HIT + 2 / FPS; hip = Vector((0, 0, 0.55)); P0 = root0 @ hip; V = (out - P0) / 0.32
    def fly(t): return max(0.0, t - START)
    def man(t):
        s = fly(t); j = lin((t - HIT) / (START - HIT)) if t > HIT else 0
        return T(*(P0 + V * s + V.normalized() * 0.022 * j)) @ R("Z", YAW - 6 * soft(s / 0.25)) @ R("Y", 72 * soft(s / 0.24)) @ R("X", -12 * soft(s / 0.24)) @ S(G) @ T(*(-hip)) @ T(0, 0, hop(t) / G)
    # the anchor: direction and distance as seen from the camera, then along with him
    crown = root0 @ Vector((-0.47, 0.05, 0.60)); e = crown - C0; azh, elh, dh = math.degrees(math.atan2(e.y, e.x)), math.degrees(math.asin(e.z / e.length)), e.length
    w = path([(3.0, 92.0, 0.6, math.log(170)), (3.75, 93.3, 2.2, math.log(140)), (4.75, 95.0, 4.7, math.log(62)), (5.35, 96.6, 5.0, math.log(22)), (5.95, 98.6, 4.0, math.log(9.0)), (HIT - 0.12, azh - 5.5, elh + 2.0, math.log(4.0)), (HIT, azh, elh, math.log(dh))])
    def low(t):                                                    # the front end of the anchor
        if t >= HIT: return crown + V.normalized() * 0.022 * lin((t - HIT) / (START - HIT)) + V * fly(t)
        a, b, c = w(t); a, b, c = math.radians(a), math.radians(b), math.exp(c); return C0 + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * c
    def big(t): return G * max(1.0, (low(t) - C0).length / 15.0) ** 0.82          # far away it is drawn a little too large, or nobody would see it
    tab = np.arange(3.0, 10.0, 1 / 240); PT = np.array([low(t) for t in tab]); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PT, axis=0), axis=1))]
    def back(t):
        d = low(t - 0.02) - low(t + 0.02) if abs(t - HIT) > 0.02 and t < HIT else (low(HIT - 0.06) - low(HIT - 0.01) if t < START else -V); return d.normalized()
    def anc(t): q = back(t).to_track_quat("Z", "Y").to_matrix().to_4x4(); return T(*low(t)) @ q @ R("Z", 40 + 150 * (min(t, HIT) - HIT)) @ S(big(t))
    def rope(t):
        k = big(t) / G; L = 3.4; s0 = float(np.interp(t, tab, arc)); r0 = anc(t) @ Vector((0, 0, 0.85)); off = (r0 - low(t)).length; s = np.linspace(0, L * k, 90); q = np.stack([np.interp(s0 - off - s, arc, PT[:, c]) for c in range(3)], 1); q += (np.array(r0) - q[0]) * np.exp(-s / (0.25 * k))[:, None]; u = s / (L * k); sw = up(t, HIT, HIT + 0.35); amp = k * (0.035 + 0.12 * sw * u) * np.minimum(1, u * 6); side = np.array([1.0, 0.1, 0]); q += (amp * np.sin(u * 15 - t * 21))[:, None] * side + (amp * 0.8 * np.sin(u * 11 - t * 17 + 1))[:, None] * np.array([0, 0, 1.0])
        if (low(t) - C0).length < 6: q[:, 2] = np.maximum(q[:, 2], fl(q[:, 0], q[:, 1]) + 0.004)
        return q
    st = K.Kit("glint4"); st.add([(q * math.cos(a), q * math.sin(a), 0) for a, q in ((math.pi / 4 * j, 1.0 if j % 4 == 0 else 0.62 if j % 4 == 2 else 0.085) for j in range(8))], [(0, 1, 7), (1, 2, 3), (3, 4, 5), (5, 6, 7), (1, 3, 5, 7)], K.mat("glintstar", "#fff6dc", 0.5, vary=0, bevel=0, emit=14)); st.parts[0].visible_shadow = False
    side = (R("Z", YAW)).to_3x3(); dirt = [Grit("brush%d" % j, root0 @ Vector(p), side @ Vector(q), 0.42, 0.55, 110, 1.62, a, 0.07, "#b3aea6", (0.0012, 0.0042), 20 + j, fl, 0.012) for j, (a, p, q) in enumerate(((2.05, (0.46, -0.10, 0.70), (1, -0.8, 0.1)), (2.34, (0.46, -0.10, 0.66), (1, -0.8, 0.1)), (2.70, (0.18, 0.44, 0.44), (0.7, 1, 0)), (2.98, (0.16, 0.44, 0.42), (0.7, 1, 0))))]
    dirt += [Grit("land", root0 @ Vector((0.05, 0, 0.02)), (0, 0, 1), 0.42, 0.95, 260, 1.62, 1.40, 0.05, "#a8a49d", (0.0012, 0.0045), 31, fl, 0.045), Grit("whack", root0 @ Vector((0.05, 0, 0.02)), (0.25, -0.7, 0.75), 1.15, 0.60, 700, 1.62, START, 0.10, "#a8a49d", (0.0012, 0.0045), 32, fl, 0.060), Grit("off", root0 @ Vector((0, 0, 0.9)), (0.2, -0.6, 0.5), 0.8, 0.8, 160, 1.62, START, 0.05, "#a19d97", (0.0010, 0.003), 33, fl, 0.07)]
    def fr(i):
        t = i / FPS
        if t < GONE:
            p = keys(t); p["hip"] = tuple(np.array(p["hip"]) + (0, 0, 0.003 * math.sin(t * 2.6))); p = blink(p, t, (1.75, 5.10)); him.set(p, man(t)); a = up(t, 4.12, 4.5) * (1 - up(t, 4.6, 5.1))
            if a > 0.01:                                             # his breath on the glass
                n, q = 24, 8; X = Vector((1, 0, -0.42)).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4(); v = [(0.362 * math.sin(r) * math.cos(b), 0.362 * math.sin(r) * math.sin(b), 0.362 * math.cos(r)) for r in np.radians(np.linspace(0.5, 42, q)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)]; ob = him.k.add(v, [(j * n + b, (j + 1) * n + b, (j + 1) * n + (b + 1) % n, j * n + (b + 1) % n) for j in range(q - 1) for b in range(n)], fogm, him.k.H @ T(0, 0, 0.265) @ X, smooth=True); at = ob.data.attributes.new("thick", "FLOAT", "POINT"); at.data.foreach_set("value", np.repeat(1 - np.linspace(0, 1, q) ** 1.5, n).astype(np.float32)); fogp.inputs[1].default_value = 0.42 * a
            move(him.k.root, i, man(t - 0.25 / FPS), man(t + 0.25 / FPS), man(t))
        else: him.hide()
        for q in lit: q["Emission Strength"].default_value = 0.55 * soft(((low(t) - C0).length - 7) / 20)          # far away it catches the sun, else black on black
        if 3.3 < t < GONE: moving(an.root, i, anc)
        else: an.root.animation_data_clear(); an.root.matrix_basis = T(0, 0, -50)
        if 3.3 < t < HIT + 1.1: cord("rope", rope(t), 0.0046 * big(t) / G, n=6 if t > 5.9 else 4)
        else: drop("rope")
        g = max(0.0, 0.8 - abs(t - 4.20) / 0.20, 1 - abs(t - 5.30) / 0.17); c = low(t); D = (c - C0).length
        st.root.matrix_basis = T(*(C0 + (c - C0) * 0.97)) @ (C0 - c).to_track_quat("Z", "Y").to_matrix().to_4x4() @ R("Z", 12 + 60 * (t - 5.3)) @ S(max(g, 1e-4) * D * 0.034)
        st.parts[0].hide_render = g <= 0
        for q in dirt: q.set(t)
        cam.set(t)
    fr.marks = lambda i: dict(anchor=low(min(i / FPS, HIT))); return fr


# ------------------------------------------------------------------ en4b: the same joke, second version: now before the credits, and the blow is much harder
B_HIT, B_FLASH, B_GO, B_OUT = 192 / FPS, 194 / FPS, 205 / FPS, 210 / FPS      # touch (2 pictures stand still), white picture, end of the slow motion, both past the camera
WIDE = ((0.50, -1.78, 0.115), (0.10, 0.0, 0.415), 38)                 # camera from 7 s on: low, so that his head and the anchor stand before the black sky, wide, with room on the right. Everything of the blow happens in the plane of its picture
HITS = dict(size=0.44, slant=28, side=22, gap=0.1500, spin=136)         # the anchor beside the helmet: its size, how its shaft slants up to the right, from how far above it comes, from the middle of the helmet to the crown at the touch (m), how fast it turns on the way in (degrees a second)
B_CUT = 10.4                                                          # black


def clock(t):
    """the time of the world: stands at the touch, creeps while he is bent, then full speed"""
    if t < B_HIT: return t
    if t < B_FLASH: return B_HIT
    if t < B_GO: return B_HIT + 0.22 * (t - B_FLASH)
    return B_HIT + 0.22 * (B_GO - B_FLASH) + (t - B_GO)


def flag_kit(root, tilt, wave, t, name="flag"):
    """a little orange flag with a white anchor, on a stick; tilt = degrees (two directions) round its foot, wave = how much the cloth moves"""
    k = K.Kit(name, root @ R("X", tilt[0]) @ R("Y", tilt[1]), 9); st, og, wh = K.mat("flagstick", "#d8dade", 0.35, 0.6, vary=0.05, bevel=0.002), K.mat("flagcloth", "#e4500a", 0.75, vary=0.06, bevel=0), K.mat("flagwhite", "#fbfaf5", 0.7, vary=0, bevel=0); k.limb((0, 0, -0.10), (0, 0, 1.22), 0.016, 0.014, st, 7); k.ball(0.030, st, T(0, 0, 1.235), 1, 0); k.limb((0, 0, 1.195), (0, -0.47, 1.195), 0.009, 0.008, st, 6); n, m = 15, 9
    def P(u, v, d=0.0): return Vector((0.030 * math.sin(5.2 * u + 0.6 + 9 * t * (wave > 0.01)) * (0.35 + 0.65 * v) + wave * 0.075 * u * math.sin(8 * u - 13 * t) * (0.3 + 0.7 * v) + d, -0.012 - 0.452 * u, 1.187 - 0.300 * v))
    v = [P(i / (n - 1), j / (m - 1)) for j in range(m) for i in range(n)]; o = k.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m - 1) for i in range(n - 1)], og, smooth=True); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = 0.008; q.offset = 0
    for d in (0.012, -0.012):                                       # the anchor on it, on both sides
        k.tube([P(0.5, w, d) for w in np.linspace(0.26, 0.84, 7)], 0.0075, wh, 5); k.tube([P(0.5 + 0.17 * math.sin(a), 0.60 + 0.24 * math.cos(a), d) for a in np.linspace(-1.35, 1.35, 11)], 0.0075, wh, 5); k.tube([P(0.5 + x, 0.36, d) for x in (-0.10, 0, 0.10)], 0.007, wh, 5); k.tube([P(0.5 + 0.045 * math.cos(a), 0.20 + 0.066 * math.sin(a), d) for a in np.linspace(0, 2 * math.pi, 9)], 0.006, wh, 5)
    return k


@shot("en4b_anchor", spp=12, noise=0.06, quick=[(169, 171, 8), (172, 191, 20), (195, 204, 8), (205, 211, 48), (212, 212, 16), (213, 226, 8)])
def en4b_anchor(o):
    G = SHARE; YAW = -66; at0 = (-0.13, 0.0); m = Prints(9, craters=((1.4, 2.0, 0.6, 0.12), (-0.5, 1.5, 0.35, 0.07), (0.05, -0.75, 0.2, 0.035))); z0 = float(m.z(*at0)) - 0.009; m.sole = z0 - 0.0045; root0 = T(*at0, z0) @ R("Z", YAW) @ S(G); fl_, fr_ = (0.03, 0.155, 0.0), (0.03, -0.155, 0.0)
    m.boots = [(*(root0 @ Vector((f[0] + 0.045, f[1] + sg * 0.007, 0)))[:2], math.radians(YAW + sg * 9)) for f, sg in ((fl_, 1), (fr_, -1))]; m.build(); m.rocks(seed=8); fl = ground(m, -1.6, 1.6, -1.6, 1.6); SUN = (-122, 26)
    Q.space(*SUN, 5.6, (95.0, 7.6, 2.0)); C0 = Vector((0.46, -1.60, 0.40)); cam = Cam([(0, tuple(C0 + Vector((0.03, -0.12, 0.0))), (0.08, 0, 0.325), 38), (7.05, tuple(C0 + Vector((0, 0.03, 0))), (0.075, 0, 0.335), 38)], shake=lambda t: tuple(a + b + c for a, b, c in zip(quake(t, B_FLASH, 0.009, 0.35), quake(t, B_GO, 0.005, 0.25, 1), quake(t, B_GO + 3 / FPS, 0.008, 0.45, 2))))
    first = cam.w; wide = np.array([*WIDE[0], *WIDE[1], WIDE[2], 9.0, -0.10, 0.0, 0.42]); after = np.array([*(C0 + Vector((0.02, -0.06, 0))), 0.09, 0, 0.345, 38, 9.0, 0.09, 0, 0.345])
    def view(t): u = up(t, 6.05, 7.0); q = first(t) * (1 - u) + wide * u; v = up(t, 8.95, 10.3); return q * (1 - v) + after * v           # sinks while he looks up; rises again over the empty place, so that one sees his prints
    cam.w = view; W0, W1 = Vector(WIDE[0]), Vector(WIDE[1]); pf = (W1 - W0).normalized(); pr = pf.cross(Vector((0, 0, 1))).normalized(); pu = pr.cross(pf); turn2 = lambda deg: Matrix.Rotation(math.radians(deg), 4, -pf)      # right, up, into the picture; turn2 = against the clock in the picture
    him = Actor("astronaut", "him"); K.mat("iron", "#79838d", 0.42, 0.25); K.mat("iron2", "#939da6", 0.40, 0.25); lit = [[n for n in K._m[q].node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs for q in ("iron", "iron2")]; [setattr(q["Emission Color"], "default_value", (0.62, 0.66, 0.70, 1)) for q in lit]; an = K.anchor(root=Matrix()); sh = K.anchor(root=Matrix(), name="shade"); GA = G * 1.12; [setattr(q, "matrix_basis", R("Z", 68) @ q.matrix_basis) for q in an.parts[2:5]]; ink = K.mat("shadeonly", "#000000", 1, vary=0, bevel=0); sh.box(0.07, 0.52, 0.075, ink, T(0, 0, 0.62)); sh.limb((0, 0, 0), (0, 0, 0.72), 0.050, 0.042, ink)      # the shadow has to read as an anchor: cross bar in the same plane as the arms
    for q in sh.parts: q.visible_camera = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
    FO = Vector((0.24, -0.66, 0)); fz = (float(fl(*(root0 @ FO)[:2])) - root0.translation.z) / G; FO.z = fz; down = path([(-1, 0.32), (0.08, 0.32), (0.28, 0.18), (0.60, 0.22), (0.78, 0.075), (1.08, 0.115), (1.25, 0.0), (12, 0.0)])       # how far the stick still has to go in
    A = dict(fL=fl_, fR=fr_, helmet=True, kL=(1, 0.35, 0), kR=(1, -0.35, 0)); hipL, hipR = (0.03, 0.40, 0.56), (0.03, -0.40, 0.56); akim = dict(L=hipL, R=hipR, eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1))
    keys = Keys([(0.0, dict(hip=(0.0, 0, 0.47), lean=(0, 14, -26), head=(0, 10, -22), gaze=(1, -0.25, -0.15), L=(0.10, 0.46, 0.60), R=(0.24, -0.66, 0.9), brow=-16, lid=0.25, mouth=0.0, eR=(-0.2, -1, -0.4))), (1.27, dict(hip=(0.0, 0, 0.44), lean=(0, 18, -26))), (1.45, dict()), (1.75, dict(hip=(0, 0, 0.495), lean=(0, -3, -14), head=(0, 4, -30), brow=6, lid=0.30, mouth=0.25)), (2.05, akim), (2.30, dict(lean=(0, -6, 0), head=(0, -10, 0), gaze=(1, -0.02, 0.0), lid=0.46, mouth=0.0, brow=8, browz=0.015)), (5.95, dict()),
        (6.05, dict(gaze=(1, 0.62, -0.30), lid=0.30)), (6.30, dict(head=(0, 6, 11), lean=(0, 2, 2), brow=2)), (6.42, dict(brow=20, browz=0.03, lid=0.12, mouth=0.12)), (6.72, dict()), (6.80, dict(gaze=(1, 0.56, 0.18))), (7.00, dict(head=(0, -8, 14), lean=(0, -2, 3), gaze=(1, 0.50, 0.18))), (7.10, dict(wide=1.0, lid=0.0, brow=26, browz=0.04, mouth=0.35)), (7.28, dict()),
        (7.44, dict(head=(0, -4, 12), lean=(5, 2, 2), gaze=(1, 0.36, 0.12), mouth=1.0, L=(0.36, 0.50, 0.66), R=(0.14, -0.50, 1.20), eL=(0, 1, -0.6), eR=(0.3, -1, -0.9), hip=(0.0, -0.02, 0.46)), pop), (B_HIT, dict(head=(6, -5, 10), lean=(9, 0, 0), gaze=(1, 0.42, 0.10), hip=(0.0, -0.05, 0.45))),
        # the blow, all in the plane of the picture: the head snaps to the left first, then the body, the feet leave the ground, arms and legs follow like rope
        (B_FLASH, dict()), (B_FLASH + 2 / FPS, dict(head=(40, -6, 4), brow=30, cross=0.10, L=(0.30, 0.56, 0.74)), brake), (B_FLASH + 6 / FPS, dict(head=(30, -4, -4), lean=(22, 0, 0), hip=(0.0, -0.06, 0.50), cross=0.16, L=(0.24, 0.62, 0.80), R=(0.10, -0.40, 1.24), fL=(0.03, 0.22, 0.09), fR=(0.03, -0.12, 0.05), toe=(20, 25))), (B_GO, dict(head=(20, 0, 0), lean=(30, 0, 0), hip=(0.0, -0.05, 0.54), cross=0.20, L=(0.16, 0.66, 0.72), R=(0.06, -0.30, 1.30), fL=(0.05, 0.42, 0.20), fR=(0.02, 0.08, 0.14), toe=(45, 40))), (B_GO + 4 / FPS, dict(head=(8, 0, 0), L=(0.10, 0.66, 0.62), R=(0.06, -0.52, 1.10), fL=(0.06, 0.52, 0.24), fR=(-0.04, 0.10, 0.06)))], A)
    hum = lambda t: up(t, 2.45, 2.75) * (1 - up(t, 5.85, 6.0)); BEAT = 0.46                 # he rocks his head to the shanty he hums
    # the way of the two after the touch: slowly to the left and off the ground, then away
    hipv = Vector((0, 0, 0.55)); P0 = root0 @ hipv
    def slow(t): return lin((t - B_FLASH) / (B_GO - B_FLASH))
    def off(t): n = max(0.0, (t - B_GO) * FPS); a = slow(t); return pr * (-0.055 * brake(a) - (0.060 * n + 0.014 * n * n)) + pu * (0.055 * soft(a) + 0.045 * n) + pf * (0.03 * a + 0.012 * n)
    def roll(t): return 7 * soft(slow(t)) + 60 * soft(max(0.0, t - B_GO) * FPS / 6)
    def man(t): trem = 0.0025 * math.sin(t * 90) * (7.44 < t < B_HIT); return T(*(P0 + off(t) + pr * trem)) @ turn2(roll(t)) @ R("Z", YAW) @ S(G) @ T(*(-hipv))
    def helm(t): p = keys(t); return man(t) @ T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]) @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0]) @ Vector((0, 0, 0.265))
    # way of the anchor: far away in the sky on the right, nearer, out to the right edge, then across the picture to the side of his helmet; from the touch on it stays at the helmet
    side = pr * math.cos(math.radians(HITS["side"])) + pu * math.sin(math.radians(HITS["side"])); hit = helm(B_HIT) + side * HITS["gap"] - pr * 0.0
    far = path([(2.6, 88.8, 1.0, math.log(170)), (3.25, 88.6, 2.8, math.log(140)), (4.4, 88.2, 5.0, math.log(70)), (5.5, 87.8, 7.0, math.log(34)), (6.4, 86.8, 9.0, math.log(15)), (7.05, 84.0, 11.5, math.log(6.5)), (7.42, 80.0, 14.0, math.log(2.6)), (7.8, 78.0, 14.5, math.log(1.9))])
    def low(t):
        if t >= B_HIT: return helm(t) + (turn2(0.8 * (roll(t) - 7) * (t > B_GO)) @ side) * (HITS["gap"] + 0.02 * max(0.0, (t - B_GO) * FPS))
        a, b, c = far(t); a, b, c = math.radians(a), math.radians(b), math.exp(c); q = W0 + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * c; d = B_HIT - t; u = up(t, 7.05, 7.48)
        return q.lerp(hit + pr * 1.50 * d + pu * (0.62 * d - 0.62 * d * d), u) if u > 0 else q
    seen = path([(2.6, math.log(0.003)), (4.4, math.log(0.0135)), (5.5, math.log(0.029)), (6.4, math.log(0.060)), (7.05, math.log(0.115)), (7.42, math.log(HITS["size"] / 2.0)), (7.5, math.log(HITS["size"] / 1.8))])      # how big it looks: size over distance
    def big(t): u = up(t, 7.2, 7.5); return HITS["size"] if u >= 1 else (math.exp(float(seen(t)[0])) * (low(t) - W0).length) * (1 - u) + HITS["size"] * u
    tab = np.arange(2.6, 12.0, 1 / 240); PT = np.array([low(t) for t in tab]); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PT, axis=0), axis=1))]
    def anc(t):                                                      # flat before us: shaft and arms in the picture, the bar almost
        a = HITS["slant"] - HITS["spin"] * max(0.0, B_HIT - max(t, 7.2)) - 50 * max(0.0, 7.2 - t) + 6 * slow(t) + 70 * max(0.0, t - B_GO) * FPS / 6
        z = pr * math.cos(math.radians(a)) + pu * math.sin(math.radians(a)); y = -pr * math.sin(math.radians(a)) + pu * math.cos(math.radians(a)); x = y.cross(z); return T(*low(t)) @ Matrix((x, y, z)).transposed().to_4x4() @ S(big(t))
    def rope(t):
        k = min(big(t), 1.0) / G; c = clock(t); L = 3.6; s0 = float(np.interp(t, tab, arc)); r0 = anc(t) @ Vector((0, 0, 0.85)); off_ = (r0 - low(t)).length; s = np.linspace(0, L * k, 110); q = np.stack([np.interp(s0 - off_ - s, arc, PT[:, j]) for j in range(3)], 1); q += (np.array(r0) - q[0]) * np.exp(-s / (0.25 * k))[:, None]; u = s / (L * k); sw = up(t, B_FLASH, B_GO + 0.25); amp = k * (0.035 + 0.10 * sw * u) * np.minimum(1, u * 6); q += (amp * np.sin(u * 15 - c * 24))[:, None] * np.array(pu) + (amp * 0.8 * np.sin(u * 11 - c * 19 + 1))[:, None] * np.array(pf)
        if sw > 0:                                                   # it is a rope, no wire: round off the corner of its way
            n = 21; ker = np.hanning(n + 2)[1:-1]; ker /= ker.sum(); z = np.stack([np.convolve(np.r_[2 * q[0, j] - q[n - 1:0:-1, j], q[:, j], 2 * q[-1, j] - q[-2:-n - 1:-1, j]], ker, "same")[n - 1:-(n - 1)] for j in range(3)], 1); q = q * (1 - sw) + z * sw
        if (low(t) - C0).length < 6: q[:, 2] = np.maximum(q[:, 2], fl(np.clip(q[:, 0], -1.6, 1.6), np.clip(q[:, 1], -1.6, 1.6)) + 0.004)
        return q
    # its shadow comes before it: a second anchor that only throws a shadow slides in from the right along his own shadow
    az_, el_ = (math.radians(q) for q in SUN); sd = Vector((math.cos(az_) * math.cos(el_), math.sin(az_) * math.cos(el_), math.sin(el_))); slide = path([(5.0, 2.7, 0.30), (5.55, 2.0, 0.20), (6.02, 0.68, 0.02), (6.20, 0.54, 0.0), (7.2, 0.42, 0.0), (7.5, 0.34, -0.03), (7.95, 0.12, 0.02), (9, 0.12, 0.02)])
    zx = Vector((math.cos(math.radians(-22)), math.sin(math.radians(-22)), 0)); zx = (zx - sd * zx.dot(sd)).normalized(); yx = zx.cross(sd); face_on = Matrix(((sd.x, yx.x, zx.x, 0), (sd.y, yx.y, zx.y, 0), (sd.z, yx.z, zx.z, 0), (0, 0, 0, 1)))
    def shade(t): x, y = slide(t); return T(x, y, z0) @ T(*(sd * 1.6)) @ R("Z", 9 * math.sin(t * 1.7)) @ face_on @ S(GA, GA * 0.50, GA * 0.92) @ T(0, 0, -0.35)
    st = K.Kit("glint4"); st.add([(q * math.cos(a), q * math.sin(a), 0) for a, q in ((math.pi / 4 * j, 1.0 if j % 4 == 0 else 0.62 if j % 4 == 2 else 0.085) for j in range(8))], [(0, 1, 7), (1, 2, 3), (3, 4, 5), (5, 6, 7), (1, 3, 5, 7)], K.mat("glintstar", "#fff6dc", 0.5, vary=0, bevel=0, emit=14)); st.parts[0].visible_shadow = False
    pop_ = [(80, 0.17, 0.040), (38, 0.21, 0.030), (118, 0.20, 0.028), (-8, 0.17, 0.034), (-42, 0.20, 0.040), (-78, 0.17, 0.026), (150, 0.15, 0.022)]          # small stars that jump off the touch: direction in the picture, how far, how big
    def stars(t):
        drop("stars"); a = (t - B_FLASH) * FPS
        if not -0.3 <= a < 9: return
        k = K.Kit("stars"); c = hit + off(t) * 0.5 - pf * 0.05; F_ = Matrix((pr, pu, -pf)).transposed().to_4x4()
        for g, d, z in pop_: q = 0.055 + d * brake((a + 0.6) / 8); z = z * (1 - lin((a - 2) / 7) ** 2); w = math.radians(g); k.add([(z * e * math.cos(j * math.pi / 4), z * e * math.sin(j * math.pi / 4), 0) for j, e in enumerate((1.0, 0.22, 1.0, 0.22, 1.0, 0.22, 1.0, 0.22))], [(0, 1, 7), (1, 2, 3), (3, 4, 5), (5, 6, 7), (1, 3, 5, 7)], K.mat("glintstar", "#fff6dc"), T(*(c + pr * q * math.cos(w) + pu * q * math.sin(w))) @ F_ @ R("Z", g + 8 * a)).visible_shadow = False
    fw = root0 @ FO; dirt = [Grit("plant%d" % j, fw, (0, 0, 1), 0.30, 0.95, 90, 1.62, a, 0.06, "#a8a49d", (0.0010, 0.0034), 50 + j, fl, 0.010) for j, a in enumerate((0.27, 0.76, 1.22))]; H0 = B_HIT + 0.02; foot = root0 @ Vector((0.05, 0, 0.02))
    L_ = tuple(-pr * 0.6 + pu * 0.7); dirt += [Grit("burst", foot, L_, 1.3, 0.65, 600, 1.62, H0, 0.05, "#a8a49d", (0.0012, 0.0045), 32, fl, 0.055), Grit("ring", foot, (0, 0, 1), 0.9, 0.97, 500, 1.62, H0, 0.03, "#98948e", (0.0010, 0.0036), 34, fl, 0.05), Grit("off", helm(B_HIT) - Vector((0, 0, 0.12)), L_, 0.9, 0.80, 420, 1.62, H0, 0.02, "#c4bfb6", (0.0010, 0.0034), 33, fl, 0.07), Grit("drag", foot, L_, 1.5, 0.6, 500, 1.62, clock(B_GO) + 0.03, 0.10, "#a8a49d", (0.0010, 0.0045), 35, fl, 0.08)]
    def fr(i):
        t = i / FPS; c = clock(t); d = 0.25 / FPS
        if t < B_OUT + 3 / FPS:
            p = keys(t); h = hum(t); b = math.sin(math.pi * (t - 2.5) / BEAT); p["hip"] = tuple(np.array(p["hip"]) + (0, 0.012 * h * b, 0.003 * math.sin(t * 2.6) - 0.010 * h * abs(math.cos(math.pi * (t - 2.5) / BEAT)))); p["lean"] = tuple(np.array(p["lean"]) + (4 * h * b, 0, 0)); p["head"] = tuple(np.array(p["head"]) + (9 * h * b, 2.5 * h * abs(b), 3 * h * b)); p["toe"] = p["toe"] if t > 6 else (0, -16 * h * max(0, b))
            if h > 0: p["mouth"] = p["mouth"] + 0.16 * h * max(0, math.sin(2 * math.pi * (t - 2.5) / BEAT)); p["lid"] = p["lid"] + 0.30 * h * up(t, 2.9, 3.2) * (1 - up(t, 4.9, 5.1))
            if 7.44 < t < B_HIT: p["mouth"] = 1.0 + 0.10 * math.sin(t * 40)
            if t < 1.62: g = FO + Vector((0, 0, float(down(t)[0]) + 0.92)); u = 1 - up(t, 1.42, 1.62); p["R"] = tuple(Vector(p["R"]).lerp(g, u)) if u < 1 else tuple(g)
            p = blink(p, t, (1.62, 5.4, 6.58)); him.set(p, man(t)); visor.fit(him.k, visor.ramp(t * FPS, [(36, 212)])); move(him.k.root, i, man(t - d), man(t + d), man(t))
        else: him.hide()
        tl = max(0.0, t - (B_GO + 2 / FPS)); q = 34 * soft((t - B_FLASH) * FPS / 7) * math.exp(-0.95 * tl); drop("flag"); j = float(down(t)[0]) if t < 2 else 0; tw = 5 * math.sin(t * 11) * (t < 1.3); flag_kit(root0 @ T(FO.x, FO.y, FO.z + j) @ R("Z", -24 + tw), (q * math.cos(2 * math.pi * 1.7 * tl), 0.4 * q * math.sin(2 * math.pi * 2.1 * tl)), min(1.0, q / 16) if q > 0 else (0.25 * (1 - up(t, 1.3, 2.4))), t)
        for k in lit: k["Emission Strength"].default_value = 0.55 * soft(((low(t) - C0).length - 7) / 20) + 0.16 * up(t, 6.6, 7.4)
        on = 2.9 < t < B_OUT + 6 / FPS
        if on: moving(an.root, i, anc); an.root.scale = (big(t),) * 3         # moving() keys place and turn only, never the size
        else: an.root.animation_data_clear(); an.root.matrix_basis = T(0, 0, -50)
        for k in an.parts: k.visible_shadow = i >= round(B_FLASH * FPS)
        sh.root.matrix_basis = shade(t) if 5.0 <= t and i < round(B_FLASH * FPS) else T(0, 0, -50)
        if 2.9 < t < B_OUT + 1.0: cord("rope", rope(t), 0.0046 * min(big(t), 1.0) / G, n=6 if t > 6.5 else 4)
        else: drop("rope")
        g = max(0.0, 0.8 - abs(t - 3.65) / 0.20, 1 - abs(t - 5.25) / 0.17); c_ = low(t); D = (c_ - C0).length; st.root.matrix_basis = T(*(C0 + (c_ - C0) * 0.97)) @ (C0 - c_).to_track_quat("Z", "Y").to_matrix().to_4x4() @ R("Z", 12 + 60 * (t - 5.3)) @ S(max(g, 1e-4) * D * 0.034); st.parts[0].hide_render = g <= 0
        for q in dirt: q.set(c)
        stars(t); cam.set(t)
    fr.marks = lambda i: dict(anchor=low(min(i / FPS, B_HIT))); return fr
