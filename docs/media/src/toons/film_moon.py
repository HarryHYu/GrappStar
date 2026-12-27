"""The Moon, one take without a cut: no air (mo1), the throw (mo2), the big yank (mo3), the empty rover (mo4).
All four shots run the same function; T = seconds since the beginning of mo1. Two clocks: T is the time of the film, W(T) the time of the things: in the slow motion W runs slower, so everything that flies (man, anchor, rope, dust) stays one and the same free flight.
For the helper of act 5: `traces(m)` puts the furrow and the footprints into the ground of worlds.moon_day(), so that bu1 goes on where mo4 ended."""
import math
from anim import *
from film import shot
import timeline as TL, scenes as Q, worlds as WO
from scenes import G3
from mathutils import Quaternion

# ------------------------------------------------------------------ the clock
START, _t = {}, 0.0
for _k in ("mo1_noair", "mo2_throw", "mo3_yank", "mo4_empty"): START[_k] = _t; _t += TL.SEC[_k]
END = _t; M2, M3, M4 = START["mo2_throw"], START["mo3_yank"], START["mo4_empty"]
PLOP = 6.30; REL = 12.0; YANK = M3 + 2.60; SLOW = 0.056; SLOW_END = YANK + 4.75                    # helmet on, anchor leaves his hand, the yank, how slow, until when
_x = np.arange(0, END + 1, 1 / 960); _r = np.ones(len(_x)); _d = _x - YANK
_r = np.where(_d > 0.02, 1 - (1 - SLOW) * np.array([soft((q - 0.02) / 0.07) for q in _d]), _r); _r = np.where(_x > SLOW_END, SLOW + (1 - SLOW) * np.array([soft((q - SLOW_END) / 0.30) for q in _x]), _r); _w = np.r_[0, np.cumsum((_r[1:] + _r[:-1]) / 2 / 960)]
def W(T): return float(np.interp(T, _x, _w)) if T > YANK else T

# ------------------------------------------------------------------ places and masses
DECK = 0.132; EDGE = -0.502; G = 1.62                                   # top of the rover, its front edge
A = 0.315; ARM = 0.50 * A                                            # size of the anchor, middle of its mass to the top of its ring
STAND = (-0.640, 0.035); FRONT = (-0.548, 0.030)                         # where he stands without helmet / at the front edge
LANE = -0.155                                                        # the anchor flies and slides along this y
LIFT = 2.75; U = 1.6; M_MAN, M_ANCHOR = 3.0, 1.0; V_ANCHOR = U * M_MAN / M_ANCHOR              # after the yank: he 1.6 m/s one way, so the anchor 4.8 m/s the other way (same momentum)
LAND = REL + 1.70                                                    # the anchor touches the ground
DUST = "#77746f"
STROKES = [(13.93, 0.46, "R"), (14.39, 0.46, "L"), (14.85, 0.38, "R"), (15.23, 0.32, "L"), (15.55, 0.30, "R"), (15.85, 0.32, "L")]; HAUL_END = 16.17      # (second, how long, which hand)
LET_GO = YANK + 0.72                                                 # his fingers open (film time)
NODES, LENGTH = 104, 2.06; SEG = LENGTH / (NODES - 1); TAIL = NODES - 9       # rope: node 0 = ring; his left hand holds TAIL


def unit(v): return Vector(v).normalized()
def lerpM(a, b, u): p = a.to_translation().lerp(b.to_translation(), u); q = a.to_quaternion().slerp(b.to_quaternion(), u); return Matrix.LocRotScale(p, q, a.to_scale())


# ------------------------------------------------------------------ camera: one way over all four shots
CAM = [(0.0, (-0.23, -1.30, 0.45), (-0.60, 0, 0.375), 40), (1.8, (-0.23, -1.30, 0.45), (-0.60, 0, 0.375), 40), (5.0, (-0.27, -1.24, 0.46), (-0.575, 0, 0.385), 40), (6.05, (-0.27, -1.20, 0.47), (-0.585, 0, 0.415), 40), (7.6, (-0.28, -1.16, 0.46), (-0.59, 0, 0.400), 40), (8.6, (-0.26, -1.22, 0.45), (-0.57, 0, 0.375), 40),
       (M2 + 1.2, (0.16, -2.20, 0.52), (0.26, 0, 0.40), 31), (M2 + 3.7, (0.20, -2.22, 0.52), (0.32, 0, 0.36), 31), (M2 + 5.6, (0.02, -1.85, 0.46), (0.10, 0, 0.36), 34), (YANK - 0.7, (0.02, -1.74, 0.44), (0.07, 0, 0.36), 34), (YANK + 0.05, (0.02, -1.70, 0.44), (0.05, 0, 0.38), 34),
       (YANK + 1.15, (-0.05, -1.17, 0.50), (-0.17, 0, 0.45), 35), (SLOW_END, (0.09, -1.14, 0.55), (0.00, 0, 0.53), 35), (M4 - 0.35, (0.34, -2.02, 0.92), (0.16, 0, 0.20), 34), (M4 + 1.0, (0.36, -2.08, 0.84), (0.13, 0, 0.235), 34), (END - 0.6, *WO.HAND), (END, *WO.HAND)]


# ------------------------------------------------------------------ ground: footprints (always there) and furrow (grows while the anchor is dragged)
PRINTS = [(0.34, -0.80, 152), (0.23, -0.665, 146), (0.105, -0.70, 158), (-0.02, -0.55, 150), (-0.15, -0.575, 160), (-0.275, -0.435, 152), (-0.40, -0.445, 150), (-0.455, -0.335, 118)]


def prints(x, y):
    h = np.zeros_like(x)
    for k, (a, b, d) in enumerate(PRINTS):
        c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); u, v = (x - a) * c + (y - b) * s, -(x - a) * s + (y - b) * c; w = 0.024 - 0.0040 * np.exp(-((u + 0.012) / 0.014) ** 2); q = np.maximum((np.abs(u) / 0.047) ** 4 + (np.abs(v) / w) ** 4, 0) ** 0.25
        h += -0.0150 * np.clip((1.10 - q) / 0.18, 0, 1) * (0.84 + 0.16 * np.sign(np.sin(u * 2 * math.pi / 0.015))) + 0.0060 * np.exp(-((q - 1.28) / 0.16) ** 2)
    return h


def dug(x, y, x0, x1):
    """how dark the fresh, dug up ground is (0..1)"""
    e = np.abs(y - LANE - 0.0035 * np.sin(x * 41) - 0.002 * np.sin(x * 97 + 1)); on = np.clip((x - x1 + 0.03) / 0.03, 0, 1) * np.clip((x0 + 0.05 - x) / 0.05, 0, 1); r = np.hypot((x - x0) / 1.25, y - LANE); return np.clip(np.maximum(np.clip(1.5 - e / 0.036, 0, 1) * on, np.clip(1.5 - r / 0.08, 0, 1)), 0, 1)


def furrow(x, y, x0, x1, dent=1.0):
    """track of the fluke from x0 (where it came down) to x1 (where it is now)"""
    q = 0.0035 * np.sin(x * 41) + 0.002 * np.sin(x * 97 + 1); e = np.abs(y - LANE - q); on = np.clip((x - x1) / 0.022, 0, 1) * np.clip((x0 + 0.03 - x) / 0.03, 0, 1); h = -0.036 * np.clip(1 - e / 0.036, 0, 1) ** 0.8 * on * (0.88 + 0.12 * np.sin(x * 130)) + 0.015 * np.exp(-((e - 0.048) / 0.013) ** 2) * on * (0.75 + 0.25 * np.sin(x * 73 + 3 * np.sign(y - LANE)))
    r = np.hypot((x - x0) / 1.25, y - LANE); h += dent * (-0.026 * np.clip(1 - (r / 0.075) ** 2, 0, 1) + 0.014 * np.exp(-((r - 0.088) / 0.016) ** 2))                          # where it landed
    return h + 0.024 * np.exp(-((x - x1 + 0.012) / 0.024) ** 2 - ((y - LANE) / 0.042) ** 2) * min(abs(x0 - x1) / 0.12, 1)                                   # the heap it pushes along


class Ground:
    def __init__(s):
        s.me = bpy.data.objects["moon"].data; n = len(s.me.vertices); co = np.empty(n * 3, np.float32); s.me.vertices.foreach_get("co", co); s.co = co.reshape(-1, 3); x, y = s.co[:, 0], s.co[:, 1]; k = (x > -0.6) & (x < 0.5) & (y > -0.9) & (y < -0.24); s.co[k, 2] += prints(x[k].astype(float), y[k].astype(float)); s.k = np.where((x > 0.2) & (x < 1.45) & (np.abs(y - LANE) < 0.16))[0]; s.x, s.y, s.z = x[s.k].astype(float), y[s.k].astype(float), s.co[s.k, 2].copy(); s.now = None; s.dark = np.zeros(n, np.float32); s.dark[k] = np.clip(-prints(x[k].astype(float), y[k].astype(float)) / 0.010, 0, 1); s.at_ = s.me.attributes.new("dug", "FLOAT", "POINT"); mt = s.me.materials[0]; nt = mt.node_tree
        for b in [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"]:       # fresh ground is darker
            i = b.inputs["Base Color"]; a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "dug"; v = nt.nodes.new("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"; v.inputs[1].default_value = -0.80; v.inputs[2].default_value = 1; g = nt.nodes.new("ShaderNodeVectorMath"); g.operation = "SCALE"; src = i.links[0].from_socket; nt.links.new(a.outputs["Fac"], v.inputs[0]); nt.links.new(src, g.inputs[0]); nt.links.new(v.outputs[0], g.inputs["Scale"]); nt.links.new(g.outputs[0], i)
        s.set(None)
    def set(s, f):
        if f == s.now and s.now is not None: return
        s.co[s.k, 2] = s.z if f is None else s.z + furrow(s.x, s.y, *f); s.dark[s.k] = 0 if f is None else dug(s.x, s.y, *f[:2]); s.me.attributes["dug"].data.foreach_set("value", s.dark); s.me.vertices.foreach_set("co", s.co.ravel()); s.me.update(); s.now = f


def traces(m=None):
    """for others: the ground as mo4 leaves it"""
    g = Ground(); g.set(Anchor().end); return g


# ------------------------------------------------------------------ the anchor
def place(com, phi, roll): return T(*com) @ R("Y", -phi) @ R("Z", roll) @ S(A) @ T(0, 0, -0.35)
def out(phi): a = math.radians(phi); return Vector((math.sin(a), 0, -math.cos(a)))                    # from the ring to the crown


class Anchor:
    """where it is at every second: lies on the deck, is swung, flies, lies, is dragged, comes at him"""
    def __init__(s):
        s.lie = (Vector((-0.865, -0.045, DECK + 0.063)), -66.0)
        # flight of the throw: from the place of his hand at REL to the landing
        s.c1 = Vector((1.27, LANE, 0.046)); d = LAND - REL; h = s.hand0 = hand_swing(REL)
        for _ in range(30):                                              # the direction of the throw and the angle of the rope belong together
            f = getattr(s, "f0", 55.0); c = h + out(f) * ARM; v = Vector(((s.c1.x - c.x) / d, (s.c1.y - c.y) / d, (s.c1.z - c.z) / d + G * d / 2)); s.f0 = math.degrees(math.atan2(v.z, v.x))
        s.c0, s.v0 = c, v; s.w0 = math.degrees(v.length / (ARM + 0.022 / G3 * G3 + 0.02)); s.fL = 101 + 720
        s.back = -52.0; up_ = 0.55; full = 360 + s.f0 - s.back; s.t_up = REL - (full / s.w0 + up_ / 2); s.up_ = up_
        s.phi_a = path([(8.0, s.lie[1]), (9.15, s.lie[1]), (9.75, -12), (10.12, 34), (s.t_up, s.back)])
        # the dragging: the ring follows the hand that pulls, the rope does not get longer
        s.grips = []; x = s.c1.x + 0.035; s.tab_t = np.arange(LAND, YANK + 1 / 240, 1 / 240); s.tab = np.empty(len(s.tab_t)); st = [(t, t + (l if k < len(STROKES) - 1 else 99), q) for k, (t, l, q) in enumerate(STROKES)] + [(HAUL_END + 0.02, 99, "R")]; j = 0
        for i, t in enumerate(s.tab_t):
            while j < len(st) and t >= st[j][0]: a, b, q = st[j]; h = hand(q, a); r = s.ring_of(x); d_ = (h - r).length; s.grips.append((q, a, min(b, LET_GO), int(math.ceil(d_ / SEG)), d_)); j += 1
            for q, a, b, n, L in s.grips:
                if a <= t <= b:
                    h = hand(q, t); r = s.ring_of(x); dz = math.hypot(h.y - r.y, h.z - r.z)
                    if (h - r).length > L: x = min(x, h.x + math.sqrt(max(L * L - dz * dz, 0)) + (x - r.x))
            s.tab[i] = x
        s.x_land = s.c1.x + 0.108 + 0.01; s.end = (s.x_land, float(s.tab[-1]) + 0.108, 1.0); s.cY = Vector((float(s.tab[-1]), LANE, 0.040))
        s.grips = [("L", 9.12, STROKES[1][0] - 0.05, TAIL)] + [g[:4] for g in s.grips]
    def ring_of(s, x): return Vector((x, LANE, 0.040)) - out(101) * ARM
    def at(s, T_):
        if T_ <= 9.15: return place(*s.lie, 0)
        if T_ <= REL:
            if T_ <= s.t_up: f = float(s.phi_a(T_)[0])
            else: a = T_ - s.t_up; f = s.back + (s.w0 * a * a / 2 / s.up_ if a < s.up_ else s.w0 * (a - s.up_ / 2))
            c = hand("R", T_) + out(f) * ARM; c.y -= 0.006; u = up(T_, 9.15, 9.35); p = s.lie[0] - out(s.lie[1]) * ARM
            c0 = hand("R", T_) + out(f) * ARM; low = DECK + 0.016 - (c0 + out(f) * 0.35 * A).z if c0.x < -0.60 else 0; return place(c0 + Vector((0, 0, max(low, 0))), f, 0)
        if T_ <= LAND: a = T_ - REL; c = s.c0 + s.v0 * a - Vector((0, 0, G * a * a / 2)); d = LAND - REL; k = s.fL - 360 - s.f0; f = s.f0 + s.w0 * 0.75 * a + (k - s.w0 * 0.75 * d) * (a / d) ** 2; return place(c, f, 90 * soft((a / d - 0.1) / 0.8))
        if T_ <= YANK:
            a = T_ - LAND; x = float(np.interp(T_, s.tab_t, s.tab)) - 0.035 * (1 - brake(a / 0.35)); b = 0.24; hop = 0.040 * 0.25 * max(0, 1 - ((a - b / 2) / (b / 2)) ** 2) if a < b else 0; v = float(np.interp(T_ + 0.02, s.tab_t, s.tab) - np.interp(T_ - 0.02, s.tab_t, s.tab)) / 0.04 if a > 0.3 else 0; f = 101 - min(-v * 14, 8) + 6 * math.exp(-a * 9) * math.sin(a * 26); return place((x, LANE, 0.040 + hop + 0.003 * math.sin(x * 60) * min(-v * 4, 1)), f, 90)
        q = W(T_) - YANK; c = s.cY + Vector((-V_ANCHOR * q, 0.03 * q, LIFT * q - G * q * q / 2)); return place(c, 101 - 175 * q, 90 - 200 * q)
    def ring(s, T_): return s.at(T_) @ Vector((0, 0, 0.85))


# ------------------------------------------------------------------ the man
def _hop(t, a, b, h): u = (t - a) / (b - a); return h * 4 * u * (1 - u) if 0 < u < 1 else 0.0
HOP = (9.72, 10.02); RISE = 0.62                                       # he hops round to face forward


def root(T_):
    """where he stands. After the yank: free flight and a slow roll over"""
    u = up(T_, *HOP); yaw = -66 + 58 * u; x, y = mix(STAND, FRONT, u); z = DECK + _hop(T_, *HOP, 0.024)
    if T_ <= YANK: return T(x, y, z) @ R("Z", yaw) @ S(G3)
    q = W(T_) - YANK; c = Vector((x, y, z + 0.75 * G3)) + Vector((U * q, 0.12 * q, RISE * q - G * q * q / 2)); return T(*c) @ R("Z", yaw - 42 * soft(q / 0.22)) @ R("Y", 24 * (1 - math.exp(-q / 0.08)) + 70 * q) @ R("X", -20 * soft(q / 0.4)) @ S(G3) @ T(0, 0, -0.75)


ST = dict(hip=(0, 0, 0.50), lean=(0, 0, 0), fL=(0, 0.14, 0), fR=(0, -0.14, 0), kL=(1, 0.15, 0), kR=(1, -0.15, 0), toe=(0, 0))
BODY = Keys([(0.0, dict(lean=(0, -7, 0), hip=(0, 0, 0.49))), (1.9, {}), (2.15, dict(lean=(0, 6, 0), hip=(0, 0, 0.45))), (2.85, dict(lean=(0, 4, 0), hip=(0, 0, 0.46))),
             (3.05, dict(lean=(0, 5, -10), hip=(0, 0, 0.44))), (3.32, dict(lean=(4, 2, 34), hip=(0.02, 0.02, 0.49)), pop), (3.92, {}), (4.06, dict(lean=(0, 5, 26), hip=(0, 0, 0.44))), (4.36, dict(lean=(-4, 2, -24), hip=(0.02, -0.02, 0.49)), pop), (4.90, {}), (5.15, dict(lean=(0, 8, 0), hip=(0, 0, 0.45))), (5.42, {}),
             (5.55, dict(lean=(0, 0, 6), hip=(-0.02, 0, 0.45))), (5.72, dict(lean=(0, 5, 0), hip=(-0.01, 0, 0.47))), (6.03, dict(lean=(0, 2, 0), hip=(-0.02, 0, 0.52))), (6.14, dict(lean=(0, 9, 0), hip=(-0.02, 0, 0.45))), (PLOP, dict(lean=(0, 4, 0), hip=(0, 0, 0.40)), rush), (6.55, dict(lean=(0, -2, 0), hip=(0, 0, 0.50)), pop),
             (6.95, dict(lean=(0, -9, 0), hip=(0, 0, 0.52))), (7.75, dict(lean=(0, 13, 0), hip=(0, 0, 0.44))), (8.15, {}), (8.50, dict(lean=(0, -7, 0), hip=(0, 0, 0.51))), (8.72, {}),
             (9.12, dict(lean=(0, 52, -4), hip=(-0.10, 0, 0.35), kL=(1, 0.6, 0), kR=(1, -0.6, 0))), (9.28, dict(lean=(0, 54, -4), hip=(-0.10, 0, 0.345))), (9.62, dict(lean=(0, 0, 0), hip=(0, 0, 0.42), kL=(1, 0.2, 0), kR=(1, -0.2, 0))), (9.86, dict(hip=(0, 0, 0.54), toe=(14, 14), fL=(0, 0.14, 0), fR=(0, -0.14, 0))), (10.06, dict(hip=(0, 0, 0.43), lean=(-7, 5, 8), toe=(0, 0), fL=(0.06, 0.15, 0), fR=(-0.10, -0.15, 0))),
             (10.30, dict(lean=(-8, 6, 10), hip=(0.02, 0.04, 0.47))), (10.75, dict(lean=(-6, -8, -26), hip=(-0.05, 0.03, 0.46))), (11.20, dict(lean=(-10, 6, 4), hip=(0.02, 0.05, 0.48))), (11.62, dict(lean=(-10, -11, -14), hip=(-0.04, 0.05, 0.46))), (REL, dict(lean=(-4, 10, 20), hip=(0.05, 0.04, 0.53))), (12.28, dict(lean=(0, 22, 26), hip=(0.07, 0.02, 0.50)), brake), (12.95, dict(lean=(0, -8, 4), hip=(-0.01, 0, 0.50))),
             (LAND, dict(lean=(0, -4, 0))), *[k for n, (t, l, q) in enumerate(STROKES) for sg in ((1 if q == "L" else -1),) for k in ((t, dict(lean=(0, 11, 10 * sg), hip=(0.04, 0, 0.46))), (t + 0.72 * l, dict(lean=(0, -13 - n, -12 * sg), hip=(-0.06, 0, 0.44 - 0.005 * n))))],
             (16.42, dict(lean=(0, -2, -14), hip=(0, 0, 0.47))),
             (M3 + 0.45, {}), (M3 + 0.66, dict(lean=(0, 2, 0), hip=(0, 0, 0.46))), (M3 + 0.80, dict(fR=(0.02, -0.16, 0.07), hip=(0, 0.02, 0.47))), (M3 + 0.98, dict(fR=(0.12, -0.16, -0.015), toe=(0, 12), hip=(0.0, 0, 0.44)), rush), (M3 + 1.22, dict(fL=(0.10, 0.15, 0.07), hip=(0.02, -0.01, 0.45))), (M3 + 1.38, dict(fL=(0.13, 0.16, -0.015), toe=(12, 12), hip=(0.01, 0, 0.42)), rush),
             (M3 + 1.60, {}), (M3 + 2.12, dict(lean=(0, 32, 0), hip=(-0.04, 0, 0.335), kL=(1, 0.45, 0), kR=(1, -0.45, 0))), (M3 + 2.42, dict(lean=(0, 36, 0), hip=(-0.05, 0, 0.325))), (YANK, dict(lean=(0, -24, 0), hip=(-0.13, 0, 0.46), kL=(1, 0.2, 0), kR=(1, -0.2, 0)), rush),
             (YANK + 0.35, dict(lean=(0, 12, 0), hip=(0, 0, 0.50), fL=(-0.10, 0.18, 0.06), fR=(0.02, -0.17, 0.02), toe=(40, 30)), brake), (YANK + 1.6, dict(lean=(0, 4, 0), fL=(-0.20, 0.24, 0.04), fR=(0.12, -0.20, 0.14), toe=(35, 20))), (YANK + 3.2, dict(lean=(6, -6, 0), fL=(0.14, 0.22, 0.16), fR=(-0.18, -0.24, 0.04), toe=(20, 40))), (SLOW_END, dict(lean=(0, -4, 0), fL=(-0.10, 0.26, 0.05), fR=(0.10, -0.24, 0.12)))], ST)

ARMS = Keys([(0.0, dict(L=(0.10, 0.46, 0.60), R=(0.10, -0.46, 0.60), eL=(-0.6, 0.6, -0.5), eR=(-0.6, -0.6, -0.5))), (2.95, {}), (3.3, dict(L=(0.18, 0.50, 0.72), R=(0.20, -0.46, 0.74))), (4.0, {}), (4.36, dict(L=(0.22, 0.44, 0.76), R=(0.16, -0.50, 0.70))), (4.9, {}), (5.12, dict(L=(0.30, 0.13, 0.86), R=(0.30, -0.13, 0.86))), (5.42, {}), (5.54, dict(L=(0.30, 0.47, 0.42), R=(0.30, -0.47, 0.42))),
             (PLOP + 0.25, dict(L=(0.12, 0.50, 0.86), R=(0.12, -0.50, 0.86))), (6.95, dict(L=(0.10, 0.50, 0.66), R=(0.10, -0.50, 0.66))), (7.75, dict(L=(0.16, 0.42, 0.50), R=(0.16, -0.42, 0.50))), (8.15, {}), (8.50, dict(L=(-0.02, 0.37, 0.52), R=(-0.02, -0.37, 0.52), eL=(-0.3, 1, 0.1), eR=(-0.3, -1, 0.1))), (8.72, {}),
             (9.12, dict(L=(0.45, 0.06, 0.12), R=(0.25, -0.46, 0.45), eL=(-0.2, 1, 0.2), eR=(-0.4, -1, 0.2))), (9.30, {}), (9.62, dict(L=(0.26, 0.28, 0.66), R=(0.22, -0.56, 0.94))), (10.06, dict(L=(0.28, 0.24, 0.72), R=(0.27, -0.60, 0.98), eR=(-0.2, -1, -0.3))), (10.30, {}), (10.75, dict(R=(0.10, -0.64, 1.00), L=(0.36, 0.22, 0.80))), (11.05, dict(R=(0.26, -0.64, 1.02))), (11.50, dict(R=(0.17, -0.63, 1.07))), (11.72, dict(R=(0.14, -0.63, 0.98))), (REL, dict(R=(0.34, -0.60, 1.02), L=(0.30, 0.28, 0.72))),
             (12.25, dict(R=(0.46, -0.40, 1.16)), brake), (12.7, dict(L=(0.32, 0.24, 0.74))), (12.95, dict(R=(0.10, -0.42, 0.68))), (13.7, dict(R=(0.12, -0.42, 0.70))), (13.93, dict(R=(0.52, -0.055, 0.66), L=(0.26, 0.12, 0.70))),
             (HAUL_END, dict(L=(0.24, 0.08, 0.72), R=(0.34, -0.08, 0.76))), (M3 + 1.60, {}), (M3 + 2.12, dict(L=(0.40, 0.07, 0.50), R=(0.50, -0.07, 0.52), eL=(-0.2, 1, -0.2), eR=(-0.2, -1, -0.2))), (M3 + 2.42, {}), (YANK, dict(L=(0.10, 0.11, 0.80), R=(0.20, -0.11, 0.84), eL=(-0.7, 1, 0.1), eR=(-0.7, -1, 0.1)), rush),
             (YANK + 0.30, dict(L=(0.46, 0.13, 0.98), R=(0.50, -0.12, 0.98)), brake), (LET_GO, dict(L=(0.44, 0.18, 1.02), R=(0.42, -0.20, 1.02))), (LET_GO + 0.30, dict(L=(0.34, 0.50, 1.16), R=(0.18, -0.54, 1.14), eL=(0, 1, -0.3), eR=(0, -1, -0.3)), pop), (YANK + 2.9, dict(L=(0.26, 0.58, 1.10), R=(0.10, -0.60, 0.98))), (YANK + 3.9, dict(L=(0.30, 0.52, 0.88), R=(0.22, -0.52, 0.86))), (SLOW_END, dict(L=(0.34, 0.48, 0.80), R=(0.30, -0.48, 0.78)))], ST)

FACE = Keys([(0.0, dict(puff=1.0, wide=0.75, lid=0.0, brow=14, browz=0.02, mouth=0.0, low=0.0)), (1.75, {}), (1.9, dict(wide=1.0, brow=26, browz=0.045), pop), (2.9, {}), (3.0, dict(wide=0.6, brow=10)), (3.3, dict(wide=1.0, brow=24)), (4.9, {}), (5.05, dict(brow=34, browz=0.03, low=0.25, lid=0.10)), (5.38, {}), (5.48, dict(wide=1.0, brow=10, browz=0.065, low=0.0, lid=0.0), pop), (6.1, dict(brow=-10, browz=0.02)), (PLOP, dict(lid=0.95, low=0.35, wide=0.2, puff=0.0, brow=0, browz=0)), (6.62, {}), (6.95, dict(lid=0.55, low=0.1, mouth=0.30, browz=0.02, brow=16)), (7.05, dict(mouth=0.75)), (7.75, dict(mouth=0.12, lid=0.62, brow=20)), (8.10, dict(mouth=0.0)), (8.32, dict(lid=0.20, low=0.0, brow=-4)), (8.50, dict(lid=0.36, brow=-15, wide=0.0)), (9.4, {}), (10.0, dict(lid=0.18, brow=-18)), (11.6, {}), (REL, dict(mouth=0.85, brow=-24, lid=0.05)), (12.3, dict(mouth=0.3, brow=4, wide=0.3, browz=0.02)), (13.0, dict(mouth=0.35, brow=-8, lid=0.25)), (13.85, dict(mouth=0.0, brow=-16)),
             (14.3, dict(mouth=0.35, brow=-24, lid=0.1)), (14.55, dict(brow=2, wide=0.3)), (15.0, dict(brow=14, browz=0.02, mouth=0.1, wide=0.6)), (15.55, dict(brow=-24, mouth=0.7, wide=0.2)), (16.1, {}), (16.25, dict(brow=0, mouth=0.0, lid=0.22, browz=0.0)), (16.45, dict(lid=0.42, low=0.18, brow=4)), (M3 + 0.40, {}), (M3 + 0.60, dict(lid=0.30, low=0.20, brow=-26)), (M3 + 1.7, {}), (M3 + 2.12, dict(lid=0.45, low=0.35, brow=-30, puff=0.0)), (M3 + 2.44, {}), (YANK, dict(lid=0.0, low=0.0, mouth=1.0, brow=-30, wide=0.3)), (YANK + 0.28, dict(wide=1.0, brow=26, browz=0.05, mouth=0.7), pop), (YANK + 1.5, dict(mouth=1.0)), (YANK + 2.6, dict(mouth=0.55)), (YANK + 3.15, dict(mouth=0.15, brow=20)), (YANK + 3.5, dict(wide=0.75, lid=0.06, brow=34, browz=0.04, mouth=0.24)), (SLOW_END, {})], ST)
BLINKS = (2.62, 3.58, 4.62, 8.92, 10.45, 12.9, 13.55, 16.62, M3 + 0.56, M3 + 1.5, YANK + 3.62, YANK + 4.1)

_pt = lambda *q: (lambda T_: Vector(q))
CW = path([(k[0], *k[1]) for k in CAM])
camera = lambda T_: Vector(CW(T_)[:3])
LOOK = []                                                           # (from second, what he looks at): filled below


def _angles(T_, target, B, H0):
    d = B.to_3x3().inverted() @ (Vector(target) - B @ H0); return math.degrees(math.atan2(d.y, d.x)), -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


def looks(T_, B, lag, dur):
    """angles (sideways, down) from the body to what he looks at; goes to the next thing in `dur` seconds, `lag` seconds late"""
    H0 = Vector((0.0, 0, 0.54 + 0.30)); a = None
    for t, f in LOOK:
        if t + lag > T_ and a is not None: break
        b = _angles(T_, f(T_), B, H0); u = 1.0 if a is None else soft((T_ - t - lag) / dur); a = b if a is None else mix(a, b, u)
    return a


def pose(T_, arms=True, quick=False):
    """quick: only body and arms (the places of the hands do not depend on where he looks)"""
    p = {**BODY(T_)}; q = ARMS(T_); f = FACE(T_)
    for k in ("L", "R", "eL", "eR"): p[k] = q[k]
    for k in ("puff", "wide", "lid", "brow", "browz", "mouth", "low"): p[k] = f[k]
    b = math.sin(2 * math.pi * T_ / 2.6); flying = T_ > YANK; still = 0.0 if flying else 1.0; p["hip"] = tuple(Vector(p["hip"]) + Vector((0.004 * math.sin(T_ * 1.1), 0.006 * math.sin(T_ * 0.83), 0.005 * b)) * still); p["lean"] = tuple(Vector(p["lean"]) + Vector((0.6 * math.sin(T_ * 0.9), 0.9 * b, 0)) * still)
    p["blue"] = 1.0 if T_ < PLOP + 0.17 else 0.0; p["puff"] = (1.0 + 0.10 * math.sin(T_ * 5)) * (1 - 0.5 * up(T_, 5.88, PLOP - 0.10)) * (1 - up(T_, PLOP + 0.02, PLOP + 0.19)); p["hat"] = False; p["helmet"] = T_ >= PLOP; p["mouth"] = max(p["mouth"], 0.0)
    r = root(T_); B = r @ T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); h = (0, 0) if quick else looks(T_, B, 0.07, 0.30); e = (0, 0) if quick else looks(T_, B, 0.0, 0.10); most = 62 if flying else 56 if T_ < PLOP else 68
    # bending for the anchor (8.8 to 9.7) he keeps his head up, or the helmet goes into his chest; only his eyes look down
    head = (max(min(h[0], most), -most), max(min(h[1], 34 - 26 * up(T_, 8.82, 9.02) * (1 - up(T_, 9.45, 9.70))), -40)); sh = SHAKE(T_); p["head"] = (sh[0], head[1] + sh[1], head[0] + sh[2]); m = (R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])).to_3x3(); d = R("Z", e[0]).to_3x3() @ R("Y", e[1]).to_3x3() @ Vector((1, 0, 0)); g = m.inverted() @ d; y, z = math.degrees(math.atan2(g.y, g.x)), math.degrees(math.asin(max(-1, min(1, g.z)))); lim = 24 if flying else 38; y, z = max(min(y, lim), -lim), max(min(z, 24), -20); p["gaze"] = (math.cos(math.radians(z)) * math.cos(math.radians(y)), math.cos(math.radians(z)) * math.sin(math.radians(y)), math.sin(math.radians(z)))
    if T_ < 1.95: u = up(T_, 1.72, 1.95); p["gaze"] = tuple(unit(mix((1, -0.02, 0.02), tuple(p["gaze"]), u)))
    p = blink(p, T_, BLINKS)
    if not arms: return p
    # hands on something: his own head, the helmet, the rope
    H = T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]) @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])
    w = up(T_, 2.10, 2.32) * (1 - up(T_, 2.88, 3.12))
    if w: o_ = 0.05 * abs(math.sin(math.pi * (T_ - 2.32) / 0.19)) if 2.32 < T_ < 2.89 else 0; [p.__setitem__(k, mix(p[k], tuple(H @ Vector((0.03, sg * (0.292 + o_), 0.36 + 0.3 * o_))), w)) for k, sg in (("L", 1), ("R", -1))]
    w = up(T_, GRAB - 0.17, GRAB) * (1 - up(T_, PLOP + 0.10, PLOP + 0.28))
    if w: M = r.inverted() @ helmet_at(T_, r @ H); [p.__setitem__(k, mix(p[k], tuple(M @ (Vector((HOLD[0], sg * HOLD[1], HOLD[2])) * (1 + 0.35 * (1 - up(T_, GRAB - 0.10, GRAB))))), w)) for k, sg in (("L", 1), ("R", -1))]
    for k, sg in (("L", 1), ("R", -1)):
        if STROKES[0][0] <= T_ < HAUL_END + 0.35: p[k] = mix(haul(k, T_, sg), p[k], up(T_, HAUL_END, HAUL_END + 0.35))
    return p


def haul(k, T_, sg):
    """hand over hand: one hand pulls back while the other one goes forward above it"""
    F, Bk = Vector((0.52, sg * 0.055, 0.66)), Vector((0.15, sg * 0.115, 0.74)); n = max(k_ for k_, q in enumerate(STROKES) if T_ >= q[0]); t, l, who = STROKES[n]; u = lin((T_ - t) / l)
    if who == k: return tuple(F.lerp(Bk, soft(u / 0.85)))
    a = Vector((0.26, 0.12, 0.70)) if n == 0 else Bk; w = lin((u - 0.12) / 0.80); return tuple(a.lerp(F, soft(w)) + Vector((0, sg * 0.03, 0.07)) * math.sin(math.pi * w))


def DUCK(T_):
    """he puts his head back and looks up into the helmet while it is above him"""
    return LOOKUP * up(T_, 5.68, 5.95) * (1 - up(T_, 6.05, 6.20))


def SHAKE(T_):
    """extra movement of the head: a jolt when the helmet plops on, a shiver of effort before the yank"""
    a = T_ - PLOP; j = 9 * math.exp(-a * 7) * math.sin(a * 24) if a > 0 else 0; b = 1.3 * math.sin(T_ * 52) * up(T_, M3 + 1.9, M3 + 2.4) if T_ < YANK else 0; c = 5 * math.sin((T_ - 5.15) * 26) if 5.15 < T_ < 5.38 else 0; return (b, j + DUCK(T_), c)


def hand(k, T_): return root(T_) @ Vector(pose(T_, quick=T_ > 8.8)[k])
def hand_swing(T_): return hand("R", T_)


# ------------------------------------------------------------------ the helmet that floats by
GRAB = 5.45; RAISE = 5.62; TOP = 6.00; DOWN = 6.08; SAG = 0.07              # he has it in both hands, lets it sag, lifts; it is above his head, stops there, comes down
CATCH = (0.85, 0.14, 0.87); TURN = 19.0; OVER_ = (0.93, 0.41, 2.18)          # where he catches it (his own frame, a little to his left), how it is turned there, the bow up
FWD = 0.068; TILT = 2.5; HIGH = 0.567; SOFT = 1.33; HOLD = (-0.135, 0.40, -0.233); LOOKUP = -10.0             # on the way down: a little forward past the nose, the soft collar opens this far, his hands on the sides, his head back
_g = root(GRAB) @ Vector(CATCH)
HP = path([(0.0, -1.95, 0.32, 0.43), (2.2, -1.32, 0.31, 0.47), (3.1, -1.00, 0.30, 0.52), (4.0, -0.62, 0.27, 0.54), (4.7, -0.34, 0.13, 0.54), (5.15, -0.31, -0.08, 0.47), (GRAB, *_g)])
HR = path([(0.0, 160, -40, 30), (2.2, 70, -28, 34), (4.0, -8, -16, 22), (4.8, -40, 14, 8), (GRAB, -66 + TURN, 0, 0)])


def helmet_at(T_, H):
    """loose helmet; H = his head (world). It drifts and tumbles until it is upright beside him; both hands on its sides, up in a bow over his head, then down: a little forward so that the rim passes nose and beard in clear air. At PLOP exactly where the pose switch helmet=True builds it"""
    on = H @ T(0, 0, 0.265)
    def free(t): a, b = HP(t), HR(t); return T(*a) @ R("Z", b[0]) @ R("Y", b[1]) @ R("X", b[2]) @ S(G3)
    if T_ <= GRAB: return free(T_)
    if T_ < RAISE: m = free(GRAB); m.translation.z -= SAG * G3 * soft((T_ - GRAB) / (RAISE - GRAB)); return m
    if T_ < TOP: u = soft((T_ - RAISE) / (TOP - RAISE)); f = free(GRAB); f.translation.z -= SAG * G3; pre = on @ T(FWD, 0, HIGH) @ R("Y", TILT); m = lerpM(f, pre, u); a, b, c = f.to_translation(), root(T_) @ Vector(OVER_), pre.to_translation(); m.translation = a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u; return m
    h = HIGH * (1 - up(T_, DOWN, PLOP - 0.02, lambda u: soft(u) * 0.7 + rush(u) * 0.3)); return on @ T(FWD * soft(h / 0.10), 0, h) @ R("Y", TILT * soft(h / 0.20))


def loose_at(q):
    pp = pose(q, False); return helmet_at(q, root(q) @ T(*pp["hip"]) @ R("Z", pp["lean"][2]) @ R("Y", pp["lean"][1]) @ R("X", pp["lean"][0]) @ T(0, 0, 0.54) @ R("Z", pp["head"][2]) @ R("Y", pp["head"][1]) @ R("X", pp["head"][0]))


OPEN = (RAISE, 5.88)                                                   # the underside opens between these seconds
def open_neck(k, T_):
    """the loose helmet on its way over the head: open below, the soft collar gives way. It opens little by little during the quick lift (OPEN), where one does not see it happen"""
    if T_ <= OPEN[0]: return
    import bmesh
    low = -0.386 + 0.206 * up(T_, *OPEN); w = 1 + (SOFT - 1) * up(T_, *OPEN) * (1 - up(T_, PLOP - 0.07, PLOP)); parts = []
    for o in k.parts:
        n = o.data.materials[0].name; v = np.array([q.co[:] for q in o.data.vertices]); lo, hi = v.min(0), v.max(0)
        if abs(lo[2] + 0.385) < 0.002 and hi[2] < -0.25 and "suitgrey" in n: v[:, :2] *= w; o.data.vertices.foreach_set("co", v.ravel()); o.data.update(); continue
        if hi[2] - lo[2] > 0.6 and (n == "visor" or n == "toon_suit"):          # glass ball and shell: no bottom
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, low), plane_no=(0, 0, -1), clear_outer=True); b.to_mesh(o.data); b.free(); o.data.update()


# ------------------------------------------------------------------ floppy rope with the clock W and changing grips (copy of anim.Rope, changed)
class Rope2:
    """grips: (hand, from, to, node). Worked out once for the whole take, one place for every picture and three between (for the blur)"""
    def __init__(s, start, T0, T1, anchor, floor, r=0.0052, stiff=0.10, grip=0.75):
        import hashlib
        f = os.path.join(os.environ.get("GS_FRAMES") or os.path.join(os.path.expanduser("~"), "gs_render", "frames"), "toons", "moon_rope_" + hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:12] + "_%d.npy" % round(T1 * 1000)); s.T0, s.fps = T0, FPS * 4
        if os.path.exists(f): s.P = np.load(f); return                         # worked out already with exactly this file
        s.work(start, T0, T1, anchor, floor, r, stiff, grip); os.makedirs(os.path.dirname(f), exist_ok=True); t = f"{f}.{os.getpid()}.npy"; np.save(t, s.P); os.replace(t, f)
    def work(s, start, T0, T1, anchor, floor, r, stiff, grip):
        p = np.array(start, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.linspace(0, q[-1], NODES); p = np.stack([np.interp(w, q, p[:, c]) for c in range(3)], 1); s.T0, s.fps = T0, FPS * 4; s.P = [p.copy()]; n = NODES; v = np.zeros_like(p); L = SEG; G_ = np.array([0, 0, -G]); off = {}; kicked = loose = False; rng = np.random.default_rng(4); fr = np.arange(n) / (n - 1)
        for i in range(int(round((T1 - T0) * s.fps))):
            a, b = T0 + i / s.fps, T0 + (i + 1) / s.fps; wa, wb = W(a), W(b); sub = max(2, int(math.ceil((wb - wa) * 420)))
            for j in range(sub):
                t = a + (b - a) * (j + 1) / sub; dt = (wb - wa) / sub
                pin = {0: np.array(anchor.ring(t))}
                for g, (k, g0, g1, m) in enumerate(anchor.grips):
                    if g0 <= t < g1:
                        h = np.array(hand(k, t))
                        if g not in off: off[g] = p[m] - h
                        pin[m] = h + off[g] * (1 - soft((t - g0) / 0.12))
                if t > YANK and not kicked:                            # the jerk goes through the whole rope: every bit gets the speed of its place between the two, and a bit of disorder
                    kicked = True; h0 = max(m for k, g0, g1, m in anchor.grips if g0 <= t < g1); u = np.clip(np.arange(n) / h0, 0, 1)[:, None]; wob = sum(np.outer(np.sin(2 * math.pi * c * fr + rng.uniform(0, 6.28)), rng.normal(0, 1, 3) * [0.25, 0.5, 0.9]) for c in (2.0, 3.1, 4.7, 6.3)); v = np.array([-V_ANCHOR, -0.1, LIFT]) * (1 - u) + np.array([-0.70 * V_ANCHOR, -0.55, 0.75]) * u + 0.45 * wob; v[h0 + 1:] += np.array([0.3, 0, 0.55]) * np.linspace(0, 1, n - h0 - 1)[:, None]; free = v.copy()
                if t >= LET_GO and not loose: loose = True; k = slice(max(h0 - 30, 0), n); v[k] = 0.25 * v[k] + 0.75 * free[k]           # his fingers open, the rope goes on after the anchor
                v += G_ * dt; o = p; p = p + v * dt; w = np.ones(n)
                for k, q in pin.items(): p[k] = q; w[k] = 0
                for it in range(30):
                    for c in (0, 1):
                        d = p[c + 1::2] - p[c:-1:2]; m = len(d); x, y = w[c:-1:2][:m], w[c + 1::2][:m]; l = np.linalg.norm(d, axis=1); e = (np.where(l > L, 1.0, 0.5 * (1 - up(t, REL - 0.3, REL + 0.2))) * (l - L) / np.maximum(l, 1e-9) / np.maximum(x + y, 1e-9))[:, None] * d; p[c:-1:2][:m] += e * x[:, None]; p[c + 1::2][:m] -= e * y[:, None]
                bd = (p[:-2] + p[2:]) / 2 - p[1:-1]; p[1:-1] += stiff * min((dt * 288) ** 2, 1.5) * bd * w[1:-1, None]
                if t > YANK:                                           # it goes round him, not through him
                    M = root(t)
                    for z_, r_ in ((0.16, 0.075), (0.42, 0.105), (0.72, 0.118), (1.05, 0.095), (1.30, 0.128)): c = np.array(M @ Vector((0.0, 0, z_))); d = p - c; l = np.linalg.norm(d, axis=1); q = (l < r_) & (w > 0); d[q, 1] -= 0.02; l = np.linalg.norm(d, axis=1); p[q] = c + d[q] / l[q, None] * r_
                deck = (p[:, 0] > -1.004) & (p[:, 0] < EDGE + 0.004) & (np.abs(p[:, 1]) < 0.158) & (np.maximum(p[:, 2], o[:, 2]) > DECK - 0.012); z = np.where(deck, DECK, floor(p[:, 0], p[:, 1])) + r; low = p[:, 2] < z; p[low, 2] = z[low]; o = o.copy(); o[low, :2] += grip * (p[low, :2] - o[low, :2]); v = (p - o) / dt; m = np.linalg.norm(v, axis=1); v *= np.minimum(1, 14 / np.maximum(m, 1e-9))[:, None]
                if t < YANK: v *= max(0, 1 - (1.6 if REL < t < STROKES[0][0] else 5.0) * dt)
            s.P.append(p.copy())
        s.P = np.array(s.P)
    def at(s, t): x = min(max((t - s.T0) * s.fps, 0), len(s.P) - 1); i = int(x); j = min(i + 1, len(s.P) - 1); return s.P[i] * (1 - x + i) + s.P[j] * (x - i)


def coil():
    """the rope lies in rings on the deck at his feet; its beginning is at the ring of the anchor"""
    c = Vector((-0.585, -0.098)); a = np.linspace(0, 1, 420); th = 2 * math.pi * 5.3 * a + 2.2; r = 0.047 + 0.010 * np.sin(th * 0.31 + 1) ; p = np.c_[c.x + r * np.cos(th), c.y + 0.90 * r * np.sin(th), DECK + 0.0055 + 0.0085 * a * 3.2][::-1]; g = np.array(the_anchor().ring(0)); way = path([(0, *g), (0.5, g[0] + 0.012, g[1] - 0.03, DECK + 0.012), (0.75, g[0] + 0.05, g[1] - 0.075, DECK + 0.006), (1, *p[0])]); return np.r_[np.array([way(q) for q in np.linspace(0, 1, 40)[:-1]]), p]


def round_(p, k=3):
    """takes the corners off the row of little masses and puts k points on each piece"""
    for _ in range(3): p = np.r_[p[:1], (p[:-2] + 2 * p[1:-1] + p[2:]) / 4, p[-1:]]
    q = np.r_[p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]]; a, b, c, d = q[:-3, None], q[1:-2, None], q[2:-1, None], q[3:, None]; t = (np.arange(k) / k)[None, :, None]; return np.r_[(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)).reshape(-1, 3), p[-1:]]


def tuck(k, C=None):
    """hair, beard and tongue stay inside the glass. C: from the figure to the middle of a helmet that is still on its way down (it presses his hair flat)"""
    loose = C is not None; names = {"toon_" + n for n in ("hair", "mouth", "tongue", "teeth", "nose", "cheek", "cheek_blue")}; C = T(0, 0, 0.265).inverted() @ k.H.inverted() if C is None else C
    for o in k.parts:
        if o.data.materials[0].name not in names: continue
        M = np.array(C @ o.matrix_basis); n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); w = v @ M[:3, :3].T + M[:3, 3]; r = np.linalg.norm(w, axis=1)
        far = (r > 0.350) & (True if loose is False else w[:, 2] > -0.12)                  # on the way down only what is already up inside it
        if far.any(): w[far] *= (0.350 / r[far])[:, None]; I = np.linalg.inv(M); o.data.vertices.foreach_set("co", (w @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()


def dodge(P, q):
    """as he bends for the anchor the rope he pulls up goes round the helmet, not through it and his face. Only what is drawn: the rope itself, and so mo2 and mo3, stay as they were"""
    u = up(q, 9.13, 9.20) * (1 - up(q, 9.55, 9.70))
    if not u: return P
    pp = pose(q, False); c = np.array(root(q) @ T(*pp["hip"]) @ R("Z", pp["lean"][2]) @ R("Y", pp["lean"][1]) @ R("X", pp["lean"][0]) @ T(0, 0, 0.54) @ R("Z", pp["head"][2]) @ R("Y", pp["head"][1]) @ R("X", pp["head"][0]) @ Vector((0, 0, 0.265)))
    d = P - c; l = np.maximum(np.linalg.norm(d, axis=1), 1e-9); Q = P.copy(); k = l < 0.37 * G3 + 0.020; Q[k] = c + d[k] / l[k, None] * (0.37 * G3 + 0.020); return P + (Q - P) * u


def clear(p, T_):
    """hand over hand: the hand that has pulled back would sink into his belly, and the rope would come out of the belly. Only what is drawn: the hand stays in front of the belly. How far each hand is moved (in the measure of the body)"""
    w = up(T_, 14.0, 14.08) * (1 - up(T_, 15.98, 16.04)); d = {"L": Vector((0, 0, 0)), "R": Vector((0, 0, 0))}
    if not w: return d
    M = R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); B = T(*p["hip"]) @ M; I = B.inverted(); r0, k0 = 0.36, 0.06
    for k in d:
        c = I @ Vector(p[k]); r = math.hypot(c.x, c.y)
        if r < r0 + k0: r1 = max(r, r0) + max(k0 - abs(r - r0), 0) ** 2 / (4 * k0); u = Vector((c.x + 0.10 * lin((r0 + k0 - r) / 0.2), c.y, 0)).normalized() * r1; d[k] = M.to_3x3() @ (Vector((u.x, u.y, c.z)) - c) * w
    return d


NOSE = ((-1.0, -0.502), (0.070, -0.502), (0.086, -0.464), (0.116, -0.464), (0.126, -0.490), (0.132, -0.502))      # front of the rover as it is drawn: (height, how far it reaches)
def beside(P, q):
    """the drawn rope: goes with the drawn hands (clear), and its loose end hangs over the front of the rover, not through it"""
    if not 14.0 < q < 16.25: return P
    P = P.copy(); p = pose(q); d = clear(p, q); A = root(q).to_3x3(); n = np.arange(len(P)); G_ = [g for g in the_anchor().grips if g[1] <= q < g[2] + 0.12]
    for k, a, b, m in G_:
        v = np.array(A @ d[k]) * (1 - up(q, b, b + 0.12)); P += np.where(n <= m, n / m, np.exp(-((n - m) / 7.0) ** 2))[:, None] * v
    B = np.array(root(q) @ T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0])); I = np.linalg.inv(B); c = P @ I[:3, :3].T + I[:3, 3]; f = np.stack([c[:, 0] / 0.92, c[:, 1]], 1); r = np.linalg.norm(f, axis=1); w = 0.338 * np.clip((c[:, 2] + 0.16) / 0.10, 0, 1) * np.clip((0.55 - c[:, 2]) / 0.10, 0, 1) * up(q, 14.0, 14.08) * (1 - up(q, 15.98, 16.10)); k = r < w      # round the belly, not through it
    f[k] += [0.06, 0]; f[k] *= (w[k] / np.maximum(np.linalg.norm(f[k], axis=1), 1e-6))[:, None]; c[:, 0], c[:, 1] = f[:, 0] * 0.92, f[:, 1]; Q = c @ B[:3, :3].T + B[:3, 3]; P[k] = Q[k]
    m = max(g[3] for g in G_); u = up(q, 14.9, 15.0) * (1 - up(q, 16.10, 16.25)); k = (n > m + 3) & (np.abs(P[:, 1]) < 0.165) & (P[:, 2] < 0.132); x = np.maximum(P[:, 0], np.interp(P[:, 2], *zip(*NOSE)) + 0.009); P[k, 0] += u * (x - P[:, 0])[k]; return P


def cord2(name, pts, i, before, after, r=0.0052, col="#f5b400"):
    """rope for this picture, with blur: shape half a picture before and after"""
    pts, before, after = round_(pts), round_(before), round_(after); drop(name); k = K.rope(pts, r, col, 8, name, 0); o = k.parts[0]; o.data.shade_smooth()
    if max(np.abs(after - before).max(), 0) > 4e-4:
        n = len(pts); base = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", base); base = base.reshape(-1, 3); m = len(base) // n; o.shape_key_add(name="b")
        for nm, q in (("p", before), ("q", after)): s = o.shape_key_add(name=nm); s.data.foreach_set("co", (base + np.repeat(q - pts, m, 0)).ravel()); s.value = 0
        for nm, f0, f1 in (("p", 1, 0), ("q", 0, 1)): s = o.data.shape_keys.key_blocks[nm]; [(setattr(s, "value", x), s.keyframe_insert("value", frame=i + 10 + d)) for x, d in ((f0, -0.5), (f1, 0.5))]
        act = o.data.shape_keys.animation_data.action
        for c in (act.fcurves if hasattr(act, "fcurves") else act.layers[0].strips[0].channelbags[0].fcurves):
            for q in c.keyframe_points: q.interpolation = "LINEAR"
    return k


class Skyline:
    """how high the hills stand, seen from the camera (tangent of the angle), for every direction"""
    def __init__(s, m): s.m = m; s.r = np.geomspace(3, 165, 130); s.a = np.radians(np.linspace(20, 160, 141))
    def low(s, c, x):
        """1 = the point x stands before the ground, 0 = before the black sky"""
        X, Y = c[0] + np.outer(np.cos(s.a), s.r), c[1] + np.outer(np.sin(s.a), s.r); h = ((s.m.z(X.ravel(), Y.ravel(), False).reshape(X.shape) - c[2]) / s.r).max(1); d = x - np.asarray(c); return np.clip((np.interp(np.arctan2(d[:, 1], d[:, 0]), s.a, h) - 0.012 - d[:, 2] / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-3)) / 0.030, 0, 1)


# ------------------------------------------------------------------ breath on the glass, blue face
def fog_mat():
    """an even, milky, slightly bluish film (bluer here than one sees it: the glass before it is amber); how thick it is stands in the points of the cap (mist)"""
    m = bpy.data.materials.new("fog"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (0.50, 0.68, 1.0, 1); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (0.14, 0.42, 1.0, 1); e.inputs[1].default_value = 0.34; ad = N("ShaderNodeAddShader"); L(d.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1])
    c = N("ShaderNodeAttribute"); c.attribute_name = "mist"; x = N("ShaderNodeMixShader"); lp = N("ShaderNodeLightPath"); s = N("ShaderNodeMath"); s.operation = "MULTIPLY"; inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(lp.outputs["Is Shadow Ray"], inv.inputs[1]); L(c.outputs["Fac"], s.inputs[0]); L(inv.outputs[0], s.inputs[1]); L(s.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(ad.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m


MOUTH_ = np.array([0.28, 0.0, -0.165]) / math.hypot(0.28, 0.165)              # from the middle of the helmet to his mouth
def mist(T_, ang):
    """how thick his breath stands on the glass, ang = degrees away from the mouth: one big breath, then a small one. Each spreads from the mouth outwards within six pictures and goes evenly"""
    a = T_ - PLOP; ang = np.asarray(ang, float)
    if not 0 < a < 1.75: return np.zeros_like(ang)
    def spread(t0, t1): u = np.clip((8 + 142 * up(a, t0, t1, lin) - ang) / 45, 0, 1); return u * u * (3 - 2 * u)
    return np.maximum(0.90 * up(a, 0.0, 0.10) * (1 - 0.84 * up(a, 0.36, 0.86)) * (1 - up(a, 1.05, 1.75)) * spread(0.0, 0.32), 0.48 * up(a, 0.86, 1.02) * (1 - up(a, 1.10, 1.75)) * spread(0.86, 1.12))


def tint(T_):
    """he gets bluer and bluer"""
    u = up(T_, 1.6, 5.4, lin)
    for n, a, b in (("skin_blue", K.SKIN, "#8f97cf"), ("cheek_blue", "#d98a86", "#a07fc0")):
        c = tuple(mix(K.srgb(a)[:3], K.srgb(b)[:3], u)); [setattr(q.inputs["Color"], "default_value", (*c, 1)) for q in K._m[n].node_tree.nodes if q.type == "HUE_SAT"]


# ------------------------------------------------------------------ the whole take
_AN = []
def the_anchor():
    if not _AN: _AN.append(Anchor())
    return _AN[0]


LOOK += [(-1.0, camera), (1.80, lambda T_: root(T_) @ Vector((1, 1.3, 1.1))), (2.02, lambda T_: root(T_) @ Vector((1, -1.3, 1.1))), (2.26, lambda T_: root(T_) @ Vector((1, 0.0, 2.3))), (2.95, camera),
         (3.12, _pt(0.9, 0.25, 0.42)), (3.62, _pt(0.6, 0.5, 0.75)), (4.04, _pt(-1.9, -0.35, 0.45)), (4.58, _pt(-1.7, 0.2, 0.75)), (4.86, camera), (5.40, lambda T_: Vector(HP(min(T_, GRAB))[:3]) + Vector((0, 0, 0.0))), (5.82, lambda T_: root(T_) @ Vector((1, 0, 1.25))), (6.9, lambda T_: root(T_) @ Vector((1, 0, 1.4))), (7.25, lambda T_: root(T_) @ Vector((1, 0, 0.75))), (8.18, camera),
         (8.70, lambda T_: Vector((-0.66, -0.12, 0.13))), (9.40, lambda T_: the_anchor().at(T_).to_translation()), (9.75, _pt(1.2, -0.10, 0.25)), (REL + 0.05, lambda T_: the_anchor().at(T_).to_translation()), (16.20, camera), (M3 + 0.62, _pt(0.9, LANE, 0.10)), (M3 + 0.82, _pt(-0.40, -0.05, 0.10)), (M3 + 1.45, lambda T_: the_anchor().at(T_).to_translation()), (YANK + 2.95, camera)]


def take(name):
    def scene(o):
        m, fl = WO.moon_day(); K.glass(tint=(1.0, 0.92, 0.70), film=0.03, refl=0.06); [setattr(q.inputs[0], 'default_value', 0.16) for q in K.shine().node_tree.nodes if q.type == 'MIX_SHADER']; an = the_anchor(); gr = Ground(); T1 = START[name]; n = TL.pictures(name); him = Actor("astronaut", "him"); him.set(pose(0), root(0)); ank = K.anchor(root=Matrix()); fog = fog_mat()
        rope = Rope2(coil(), 7.6, SLOW_END + 1.7, an, fl)
        x1 = float(an.end[1]); hit = (an.x_land, LANE, 0.012)
        D = [Grit("land", hit, (0.15, 0, 0.9), 1.15, 0.66, 2600, G, LAND, 0.04, floor=fl, r=0.035, seed=2, size=(0.0010, 0.0036), col=DUST, melt=(2.2, 2.0)), Grit("land2", hit, (-0.5, -0.2, 0.7), 0.60, 0.7, 900, G, LAND + 0.24, 0.05, floor=fl, r=0.035, seed=3, size=(0.0010, 0.0034), col=DUST, melt=(1.8, 1.6))]
        for k, (t, l, _) in enumerate(STROKES):
            for j in range(3): q = t + l * (0.12 + 0.24 * j); x = float(np.interp(q, an.tab_t, an.tab)) + 0.10; D.append(Grit(f"drag{k}{j}", (x, LANE, 0.016), (-0.5, 0, 0.8), 0.72, 0.58, 420, G, q, l * 0.24, floor=fl, r=0.030, seed=11 + 3 * k + j, size=(0.0010, 0.0034), col=DUST, melt=(1.8, 1.6)))
        D += [Grit("yank", (x1, LANE, 0.012), (-0.30, 0.25, 1.0), 2.15, 0.55, 3600, G, YANK, 0.02, floor=fl, r=0.035, seed=5, size=(0.0010, 0.0034), col=DUST, melt=(1.8, 1.6)), Grit("yank2", (x1 - 0.02, LANE, 0.012), (-0.2, 0, 1), 0.85, 0.8, 1600, G, YANK, 0.03, floor=fl, r=0.05, seed=6, size=(0.0010, 0.0034), col=DUST, melt=(1.8, 1.6))]
        sky = Skyline(m); cam = Cam([(k[0], k[1], k[2], k[3], 9.0, FOCUS(k[0], k)) for k in CAM])
        def fr(i):
            t = T1 + i / FPS; h = 0.25 / FPS; gone = t > SLOW_END + 1.6
            p = pose(t)
            if gone: him.hide()
            else:
                for k_, v_ in clear(p, t).items(): p[k_] = tuple(Vector(p[k_]) + v_)
                him.set(p, root(t)); tint(t); tuck(him.k) if p["helmet"] else None
                if TOP < t < PLOP: tuck(him.k, loose_at(t).inverted() @ root(t))
                if t > YANK or HOP[0] < t < HOP[1]: q = him.k.root; m0, m1 = root(t - h), root(t + h); move(q, i, m0, m1, root(t)); q.scale = (G3,) * 3
            # helmet and breath
            drop("loose"); drop("breath")
            if t < PLOP and t > 1.0:
                k = K.Kit("loose"); K.helmet(k, Matrix()); open_neck(k, t); k.root.scale = (G3,) * 3; move(k.root, i, loose_at(t - h), loose_at(min(t + h, PLOP)), loose_at(t)); k.root.scale = (G3,) * 3
            if 0 < t - PLOP < 1.75:
                k = K.Kit("breath", root(t) @ him.k.H @ T(0, 0, 0.265)); o = k.cap(0.361, 76, fog, (0, 0, 0), (1, 0, -0.12), 64, 40); v = np.array([(o.matrix_basis @ q.co)[:] for q in o.data.vertices]); v /= np.linalg.norm(v, axis=1)[:, None]
                o.data.attributes.new("mist", "FLOAT", "POINT").data.foreach_set("value", mist(t, np.degrees(np.arccos(np.clip(v @ MOUTH_, -1, 1)))).astype(np.float32))
            # anchor, rope, ground, dust
            if t > SLOW_END + 1.6: ank.root.location = (0, 0, -9); ank.root.animation_data_clear(); drop("rope")
            else:
                ank.root.scale = (A,) * 3; move(ank.root, i, an.at(t - h), an.at(t + h), an.at(t)); ank.root.scale = (A,) * 3
                P = lambda q: beside(dodge(rope.at(max(q, 8.6)), q), q); cord2("rope", P(t), i, P(t - h), P(t + h))
            c = an.at(min(t, YANK)) @ Vector((0, 0, 0)); gr.set(None if t < LAND else (an.x_land, float(min(c.x + 0.0, an.x_land)), 1.0) if t < YANK else an.end)
            cam.set(t); c = cam.c
            for g in D:
                if name == "mo3_yank" and g.name.startswith("yank") and t > YANK:
                    if not hasattr(g, "full"): g.full = g.z.copy()
                    a = np.clip(W(t) - g.t, 0, g.end); g.z = g.full * sky.low(tuple(c.location), g._free(a)); g.z = np.maximum(g.z, 1e-7)
                g.set(W(t))
            if t < EYE + 1e-6 and i <= 40:
                u = lin((i - 4) / 36); a = cam.w(t); eye_flight(c, him, u, a[:3], a[3:6], a[6]); c.data.dof.use_dof = u > 0.6
                if u > 0.6: e = him.eye; far = Vector(a[:3]); c.data.dof.focus_distance = max((c.location - Vector(a[8:11])).length, 0.02); c.data.dof.aperture_fstop = 9.0 * (1 / max((u - 0.6) / 0.4, 0.02))
            else: c.data.dof.use_dof = True
        return fr
    scene.__name__ = name; return scene


def FOCUS(t, k):
    """on his face while he is there, in the end on the middle of the picture as HAND has it"""
    if t < M2: return (-0.58, -0.02, 0.45)
    if t < YANK: return (-0.35, -0.05, 0.40)
    if t <= SLOW_END: return (-0.05, -0.02, 0.50)
    return k[2]


QUICK = dict(mo1_noair=[(6, 40, 8), (135, 151, 16), (213, 222, 6), (223, 235, 4), (236, 251, 6)], mo2_throw=[(0, 13, 6), (14, 44, 10), (45, 56, 6)])          # real motion blur: out of the eye, the lift and pulling down of the helmet, the pick-up, the swing and the throw
for _k in START: shot(_k, spp=16, noise=0.05, quick=QUICK.get(_k, ()))(take(_k))


if __name__ == "__main__":
    # python film_moon.py seams OUT.jpg [w h]: last picture of a shot | first picture of the next, and the last one of mo4 | the empty world at worlds.HAND with the traces, as bu1 begins
    import sys, film, gs_render as Rr
    from PIL import Image, ImageChops
    w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (640, 360); S_ = list(START); D_ = os.path.join(film.FR, "seams"); film.load()
    for a in S_: film.pictures(a, [0, TL.pictures(a) - 1], w, h, 12, os.path.join(D_, a), os.cpu_count(), True)
    Rr.clean(); K._m.clear(); Rr.setup(w, h, 12, threads=os.cpu_count(), noise=0.05, look="AgX - Medium High Contrast"); m, _ = WO.moon_day(); traces(m); E.camera(*WO.HAND[:2], WO.HAND[2], 9.0); Rr.render(os.path.join(D_, "hand.png"))
    rows = [(os.path.join(D_, a, "%04d.png" % (TL.pictures(a) - 1)), os.path.join(D_, b, "0000.png") if b else os.path.join(D_, "hand.png")) for a, b in zip(S_, S_[1:] + [None])]; im = Image.new("RGB", (2 * w + 6, len(rows) * (h + 6)))
    for k, (a, b) in enumerate(rows): p, q = Image.open(a).convert("RGB"), Image.open(b).convert("RGB"); im.paste(p, (0, k * (h + 6))); im.paste(q, (w + 6, k * (h + 6))); print(S_[k], "mean difference to the next picture (0 to 255): %.2f" % np.asarray(ImageChops.difference(p, q), float).mean())
    im.save(sys.argv[2], quality=90)
