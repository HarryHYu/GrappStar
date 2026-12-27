"""mo6b_whack: he gets up, knows nothing, our dart takes him off his feet at full speed. Then he rages at where it came from. Cut in the middle of his rage.
Pictures 0 to 119 are those of mo6_whack (film_whack.py); the ground, the sun, the blow and the furrow come from there too. No slow motion, no soft visor, no flash."""
import math
from anim import *
from film import shot, FPS
import scenes as Q, visor
from toon import mat
from film_far import MARS, MOON, Sky, Stage, quick
from film_whack import Land, stones, blow, IX, SIZE, Furrow, dark_in_furrow, thin_rope, K_head

SAME = 120                                                            # up to here the finished pictures of mo6_whack
T_HIT = 6.0                                                           # WHACK
CLOCK = ([0, 0.62, 1.62, 7.62], [0, 0.735, 1.901, 7.90])              # second after the hit -> second of the sum: a little quicker than the Moon
REST = 8.14                                                           # he lies still
SIT, SEE, LOOK, UP_, POINT, FIST, JUMP = 8.26, 8.98, 9.22, 9.34, 9.58, 10.98, 12.02
VDART = 7.5                                                           # metres a second: it crosses his half of the picture in 5 pictures
DIN = Vector((0.90, 0.24, -0.30)).normalized()                        # the way it comes: from the upper left
SHOUTS = [(8.36, 1.02), (9.60, 1.40), (11.02, 0.96), (12.06, 0.94)]      # begin, length: his mouth, the bubble (over_hit.py) and the voice
STAMPS = [11.10, 11.42, 11.74]


def clock(t): a = t - T_HIT; return 0.0 if a <= 0 else float(np.interp(a, *CLOCK))


def finger(him, side, k_):
    """a glove that points: one long finger along the arm"""
    if k_ <= 0.02: return
    k = him.k; p = him.pose; sg = 1 if side == "L" else -1; h = Vector(p[side]); B = T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); sh = B @ Vector((0, sg * 0.225 * 1.12, 0.415)); d = (h - sh).normalized(); g = mat("suitgrey", "#9aa0a6", 0.6)
    a = h + d * 0.05; b = h + d * (0.07 + 0.125 * k_); k.limb(a, b, 0.036, 0.030, g, 9); k.ball(0.031, g, T(*b), 2, 0.0)


@shot("mo6b_whack", ev=0.15, noise=0.05, spp=12, quick=[(124, 134, 3), (138, 143, 16), (144, 149, 28), (150, 154, 18), (155, 160, 10), (161, 169, 10), (170, 188, 6), (199, 215, 6), (221, 232, 8), (233, 262, 4), (263, 288, 8), (289, 311, 6)])
def mo6b_whack(o):
    quick(); G = SIZE
    land = Land(MOON, seed=9, tracks=(), near=(6.6, 1.9), step=0.011, craters=[(1.5, 5.2, 1.1, 0.20), (-2.6, 3.4, 0.7, 0.13), (-1.1, -1.55, 0.22, 0.035), (7.5, 4.6, 1.3, 0.24), (-7.0, 9.0, 2.2, 0.36), (3.0, 16.0, 3.0, 0.5)])
    ground_ob = Q.Moon.build(land); mg = Q.dust(False, True); stones("rocks2", land, mg, 900, (-4, 9, -3.2, 5), 0.004, 0.06, 8, 0.8, 0.0); stones("rocks2far", land, mg, 320, (-16, 22, 4, 34), 0.04, 0.5, 32)
    early = [q for q in bpy.data.objects if q.name == ground_ob.name or q.name.startswith(("rocks2_", "rocks2far_")) or q.name in ("rocks2", "rocks2far")]
    with Stage() as later:                                             # from the hit on: the ground goes on further to the right, with craters and rocks that rush past
        land2 = Land(MOON, seed=9, tracks=(), near=(12.5, 3.0), step=0.012, craters=land.cr + [(3.3, 2.5, 0.75, 0.13), (5.6, -1.75, 0.55, 0.085), (7.3, 4.0, 1.2, 0.22), (2.2, -2.4, 0.45, 0.07), (10.4, 2.6, 0.8, 0.14)])
        ground2 = Q.Moon.build(land2); ground2.name = "moon_later"; dark_in_furrow(ground2)
        stones("rocks2b", land2, mg, 900, (-4, 9, -3.2, 5), 0.004, 0.06, 8, 0.8, 0.0); stones("rocks2farb", land2, mg, 320, (-16, 22, 4, 34), 0.04, 0.5, 32); stones("rocks3b", land2, mg, 420, (9, 15, -3.2, 5), 0.004, 0.06, 18, 0.8, 0.0)
        stone = Q.dust(False, True)
        for j, (x, y, r_) in enumerate(ROCKS := ((1.55, -1.95, 0.24), (3.7, -2.35, 0.19), (2.7, 1.9, 0.30), (4.4, 3.4, 0.48), (8.9, 3.9, 0.42), (10.6, 1.9, 0.30))):
            v_, f_ = E.ico(5, 90 + j, 0.14, 0.85); q_ = E.obj("big%d" % j, E.mesh("big%d" % j, v_ * r_, f_, stone, smooth=0), "ENV"); q_.data.shade_smooth(); q_.location = (x, y, float(land2.z(x, y)) + r_ * 0.25); q_.rotation_euler = (0, 0, 1.7 * j)
    fl = ground(land, -5.0, 11.0, -4.0, 5.0, 0.012); fl2 = ground(land2, -5.0, 16.0, -4.5, 5.5, 0.012); zf = lambda x, y: float(fl(x, y)); zf2 = lambda x, y: float(fl2(x, y))
    Sky(MARS, MOON).set(1.0, -58.0)
    cam = E.camera((-0.25, -4.1, 0.85), (-0.1, 0, 0.45), 46, 9.0); cam.data.clip_start = 0.02; cam.data.dof.use_dof = True
    him = Actor("astronaut", "him"); base = zf(0.0, 0.0) - 0.006
    yaw = path([(0.0, 250.0), (5.08, 250.0), (5.20, 246.0), (5.52, 209.0), (5.66, 205.0), (13, 205.0)]); root = lambda t: T(0, 0, base) @ R("Z", yaw(t)[0]) @ S(G)

    # ---- before the hit: he ends his little speech, turns to go, looks at his glove, wipes it, content
    STAND = dict(hip=(0, 0, 0.50), lean=(0, 0, 0), head=(0, 0, 10), gaze=(1, 0, 0), kL=(1, 0.15, 0), kR=(1, -0.15, 0), L=(0.20, 0.50, 0.66), R=(0.30, -0.52, 0.66), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1), brow=-6, lid=0.25)
    keys = Keys([
        (4.40, dict(STAND, lean=(0, -2, 0), R=(0.40, -0.40, 0.80), head=(6, 0, 10), brow=10)), (4.68, dict(R=(0.30, -0.52, 0.66), L=(0.40, 0.42, 0.82), head=(-7, 2, 8), brow=-6)), (4.92, dict(L=(0.20, 0.50, 0.66), head=(0, 0, 10))),
        (5.12, dict(head=(0, 0, 2), brow=0, lid=0.35)), (5.34, dict(head=(0, 6, -26), gaze=(1, 0.1, -0.2), L=(0.24, 0.36, 0.70), R=(0.24, -0.36, 0.70))),
        (5.60, dict(lean=(0, 5, 0), head=(0, 16, 6), gaze=(1, 0.15, -0.40), L=(0.36, 0.16, 0.80), R=(0.37, -0.10, 0.84), eL=(-0.4, 1, -0.3), eR=(-0.4, -1, -0.3), brow=4, lid=0.42, mouth=0.0)), (6.2, dict(head=(0, 17, 8)))], dict(helmet=True))
    def standing(t):
        p = dict(keys(t)); b = math.sin(t * 2.6)
        if t < 5.0: p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] + 0.004 * b); p["lean"] = (p["lean"][0] + 0.6 * math.sin(t * 1.7), p["lean"][1] + 0.6 * b, p["lean"][2])
        if 4.05 < t < 5.05: p["mouth"] = max(0.0, math.sin((t - 4.05) * 2 * math.pi * 4.3)) * (0.55 if int((t - 4.05) * 4.3) % 3 else 0.3)
        w = up(t, 5.58, 5.68); a = math.sin((t - 5.6) * 2 * math.pi * 3.6); p["R"] = (p["R"][0] + 0.03 * w * a, p["R"][1] + 0.05 * w * a, p["R"][2])      # one glove wipes the other
        for n_, a_ in (("fL", 5.12), ("fR", 5.32)):
            u = (t - a_) / 0.20
            if 0 < u < 1: f = p[n_]; p[n_] = (f[0], f[1], f[2] + 0.09 * math.sin(math.pi * u))
        return blink(p, t, (5.22,))

    # ---- the blow
    way = Vector((1.0, 0.30, 0)).normalized(); at = blow(root(T_HIT), (way.x, way.y), fl2, speed=4.6, rise_=0.85, spin=0.75, roll=0.85, bounce=0.75, trail=0.45, plough=3.2); hold = standing(T_HIT); r_hold = root(T_HIT)
    H = r_hold @ K_head(hold); Cw = H @ Vector((0, 0, 0.265)); n_w = (H.to_3x3() @ Vector((0.93, -0.10, 0.36))).normalized(); SKIN_AT = Cw + n_w * 0.385 * G; print("hit at", SKIN_AT[:], "down", at.landed, at.second)
    tb = np.arange(0, 5.0, 1 / 48); trunk = np.array([(at.P(q)[IX["neck"]] + at.P(q)[IX["hip"]]) / 2 for q in tb]); t2 = at.second or 2.4; way_pts = [trunk[0][:2]]
    for q, p in zip(tb, trunk):
        if t2 - 0.02 <= q <= t2 + 2.3 and (len(way_pts) == 1 or np.linalg.norm(p[:2] - way_pts[-1]) > 0.02): way_pts.append(p[:2])
    way_pts = way_pts[1:]; d0 = np.array(way_pts[1]) - np.array(way_pts[0]); way_pts.insert(0, np.array(way_pts[0]) - d0 / max(np.linalg.norm(d0), 1e-6) * 0.30)
    fur = Furrow(ground2, way_pts, 0.055, 0.25); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(way_pts), axis=0), axis=1))]
    far_of = lambda q: 0.0 if q < t2 else float(np.interp(np.dot(trunk[int(min(q * 48, len(trunk) - 1))][:2] - way_pts[0], way.to_2d()), [np.dot(p - way_pts[0], way.to_2d()) for p in way_pts], arc)) + 0.20
    flight_t = lambda q: T_HIT + float(np.interp(q, CLOCK[1], CLOCK[0]))
    end_p, end_R = at.state(5.0); xf, yf = (end_p[IX["neck"]][:2] + end_p[IX["hip"]][:2]) / 2; hd = end_p[IX["neck"]] - end_p[IX["hip"]]; hyaw = math.degrees(math.atan2(-hd[1], -hd[0])) % 360
    fur.set(far_of(5.0)); bpy.context.view_layer.update()
    def surface(x, y): hit, q, _, _ = ground2.ray_cast((x, y, 3.0), (0, 0, -1)); return float(q.z) if hit else zf2(x, y)
    O = T(xf, yf, 0) @ R("Z", hyaw) @ S(G) @ T(0.72, 0, 0); xr, yr = O.translation.x, O.translation.y; zr = np.mean([surface(xr + a, yr + b) for a in (-0.1, 0, 0.1) for b in (-0.1, 0, 0.1)]); O = T(0, 0, zr) @ O; print("comes to rest at", xf, yf, "turned", hyaw, "stands at", xr, yr, zr)

    # ---- after: on his back, sits up, shakes his head, sees the dart, looks where it came from, and explodes
    LIE = dict(hip=(-0.40, 0, 0.36), lean=(0, -84, 0), head=(0, 10, 20), gaze=(1, 0, 0), fL=(0, 0.17, 0), fR=(0.04, -0.17, 0), kL=(0.3, 0.2, 1), kR=(0.3, -0.2, 1), L=(-0.62, 0.62, 0.12), R=(-0.62, -0.62, 0.12), eL=(0, 1, 0), eR=(0, -1, 0), helmet=True, lid=0.55, brow=6, mouth=0.35, cross=0.22, wide=0.0, browz=0.0)
    MAD = dict(cross=0.0, brow=-24, browz=-0.016, lid=0.20, wide=0.4)
    rage = Keys([
        (REST, LIE), (SIT, dict(lean=(0, -78, 0))), (8.50, dict(hip=(-0.40, 0, 0.17), lean=(0, 6, 0), head=(0, 6, 0), L=(-0.42, 0.44, 0.16), R=(-0.42, -0.44, 0.16)), pop), (8.92, dict(cross=0.10, lid=0.45)),
        (SEE, dict(head=(0, 24, 4), gaze=(1, 0.05, -0.45), cross=0.0, lid=0.0, wide=1.0, brow=16, browz=0.03, lean=(0, 12, 0)), pop), (9.12, dict()),
        (LOOK, dict(head=(0, -10, 0), gaze=(1, 0, 0.12), lean=(0, 6, 0), **MAD), pop), (UP_, dict(hip=(-0.36, 0, 0.18), lean=(0, 24, 0), head=(0, -20, 0), L=(-0.18, 0.40, 0.26), R=(-0.18, -0.40, 0.26))),
        (9.46, dict(hip=(-0.10, 0, 0.34), lean=(0, 34, 0), head=(0, -26, 0), L=(0.24, 0.40, 0.40), R=(0.24, -0.40, 0.40))),
        (POINT, dict(hip=(0.02, 0, 0.53), lean=(0, 8, 0), head=(0, -4, 0), fL=(0.17, 0.15, 0), fR=(-0.15, -0.16, 0), kL=(1, 0.2, 0), kR=(1, -0.2, 0), L=(0.34, 0.26, 1.20), R=(-0.16, -0.46, 0.62), eL=(-0.3, 1, -0.5), eR=(-0.8, -0.6, 0.1)), pop),
        (9.72, dict(hip=(0.06, 0, 0.47), lean=(0, 20, 0), head=(0, -14, 0), L=(0.86, 0.24, 0.97))), (9.98, dict(hip=(0.02, 0, 0.49), lean=(0, 10, 0), L=(0.56, 0.28, 1.06))), (10.10, dict(hip=(0.08, 0, 0.46), lean=(0, 23, 0), head=(4, -16, 4), L=(0.90, 0.22, 0.99))),
        (10.36, dict(hip=(0.03, 0, 0.49), lean=(0, 12, 0), L=(0.56, 0.28, 1.08))), (10.48, dict(hip=(0.09, 0, 0.46), lean=(0, 25, 0), head=(-4, -18, -4), L=(0.94, 0.20, 0.98))), (10.78, dict()),
        (FIST, dict(hip=(0.0, 0, 0.51), lean=(0, -6, 0), head=(0, -2, 14), fL=(0.05, 0.16, 0), fR=(-0.04, -0.17, 0), L=(0.10, 0.56, 1.42), R=(0.14, -0.46, 0.56), eL=(-0.2, 1, -0.4), eR=(-0.6, -1, 0)), pop), (11.90, dict(lean=(0, 4, 0), head=(0, -6, 10))),
        (JUMP, dict(hip=(0.02, 0, 0.36), lean=(0, 26, 0), head=(0, -22, 0), L=(0.16, 0.46, 0.50), R=(0.16, -0.46, 0.50)), brake), (12.16, dict(hip=(0.0, 0, 0.52), lean=(0, 4, 0), head=(0, -10, 0), L=(0.20, 0.48, 1.30), R=(0.18, -0.48, 1.30), eL=(-0.3, 1, -0.3), eR=(-0.3, -1, -0.3)), rush), (13.2, dict())], dict(helmet=True))
    H0 = 12.17; VJ, GJ = 1.02, 2.9                                     # the jump: off the ground from here on, metres a second, a little quicker than the Moon
    hop = lambda t: max(0.0, VJ * (t - H0) - GJ * (t - H0) ** 2 / 2) if t > H0 else 0.0
    turn = path([(REST, 0.0), (9.40, 0.0), (POINT, 16.0), (10.85, 18.0), (FIST, 34.0), (11.95, 34.0), (12.16, 26.0), (13.2, 26.0)])

    def shout(t):
        for a, l in SHOUTS:
            u = (t - a) / l
            if 0 < u < 1: return (0.42 + 0.58 * abs(math.sin((t - a) * 2 * math.pi * 2.6))) * min(1, u / 0.06, (1 - u) / 0.08)
        return 0.0

    def raging(t):
        p = dict(rage(t)); m = shout(t)
        if m > 0: p["mouth"] = max(p["mouth"] if t < 8.4 else 0.0, m)
        elif t > 8.4: p["mouth"] = 0.0 if t < 9.2 else 0.16
        e = up(t, 8.50, 8.56) * (1 - up(t, 8.84, 8.96)); h = p["head"]; p["head"] = (h[0] + 8 * e * math.sin((t - 8.5) * 2 * math.pi * 5.5 + 1), h[1], h[2] + 34 * e * math.sin((t - 8.5) * 2 * math.pi * 5.5))      # shakes the stars out of his helmet
        if t > 9.5: q = 1.6 * math.sin(t * 57) * (m > 0); p["head"] = (p["head"][0] + q, p["head"][1] + 0.8 * q, p["head"][2]); p["lean"] = (p["lean"][0] + 0.5 * q, p["lean"][1], p["lean"][2])      # he trembles with rage
        s = up(t, FIST, FIST + 0.06) * (1 - up(t, 11.86, 11.96)); w = math.sin((t - FIST) * 2 * math.pi * 4.6); p["L"] = (p["L"][0] + 0.10 * s * w, p["L"][1] + 0.10 * s * w, p["L"][2] + 0.04 * s * w)      # the fist
        for j, a in enumerate(STAMPS):                                 # stamps: up slowly, down hard
            u = (t - (a - 0.20)) / 0.20
            if 0 < u < 1: n_ = "fL" if j % 2 == 0 else "fR"; f = p[n_]; z = 0.24 * math.sin(math.pi / 2 * min(u / 0.68, 1)) * (1 - max(0, (u - 0.68) / 0.32) ** 2); p[n_] = (f[0] + 0.10 * z / 0.24, f[1], f[2] + z)
            if 0 < t - a < 0.16: p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] - 0.035 * math.sin(math.pi * (t - a) / 0.16))
        if t > H0:                                                     # both feet off the ground, legs kick
            k_ = up(t, H0, H0 + 0.10); w = math.sin((t - H0) * 2 * math.pi * 3.1); p["fL"] = (0.05 + 0.20 * k_ * w, 0.17, 0.05 * k_ + 0.10 * k_ * abs(w)); p["fR"] = (-0.04 - 0.20 * k_ * w, -0.17, 0.05 * k_ + 0.10 * k_ * abs(w)); v = math.sin((t - H0) * 2 * math.pi * 4.6)
            for n_, sg in (("L", 1), ("R", -1)): a = p[n_]; p[n_] = (a[0] + 0.13 * k_ * v * sg, a[1], a[2] + 0.05 * k_ * v * sg)
        return blink(p, t, (8.70, 9.17), 0.12)

    def man(t):
        """root matrix, pose"""
        if t <= T_HIT: return root(t), standing(t)
        if t >= REST + 0.10: p = raging(t); return T(0, 0, hop(t)) @ O @ R("Z", turn(t)[0]), p
        q = clock(t); r, p = at(q); go = lin(q / 0.08); w_ = up(t, REST - 0.30, REST + 0.10)
        face = dict(wide=1.0, lid=0.0, brow=24, browz=0.03, mouth=0.75 + 0.25 * math.sin(t * 23), cross=0.10, gaze=(1, 0.3 * math.sin(t * 9), 0.2 * math.sin(t * 7)))
        if at.landed and q > at.landed: face = dict(wide=0.0, lid=0.85 if t < 7.1 else 0.3, brow=-8, mouth=0.45, gaze=(1, 0, 0), cross=0.15)
        p.update(face)
        if go < 1: p = {k_: mix(hold.get(k_, v), v, go) if k_ in hold else v for k_, v in p.items()}
        if w_ > 0:
            a = raging(REST); q0, q1 = r.to_quaternion(), O.to_quaternion(); c = (r @ Vector((0, 0, 0.75))).lerp(O @ Vector((-0.55, 0, 0.42)), w_); local = Vector((0, 0, 0.75)).lerp(Vector((-0.55, 0, 0.42)), w_); r = T(*c) @ q0.slerp(q1, w_).to_matrix().to_4x4() @ S(G) @ T(*(-local))
            p = {k_: mix(p[k_], a[k_], w_) if k_ in a and k_ in p else a.get(k_, p.get(k_)) for k_ in set(p) | set(a)}
        return r, p

    # ---- the dart: a speck far away as before, gone from the picture, then there: five pictures from the edge to his helmet
    far = path([(2.6, 102.0, 7.6, math.log(150)), (4.6, 103.5, 8.6, math.log(70)), (5.0, 104.2, 8.9, math.log(50)), (5.4, 108.0, 17.0, math.log(40))]); C0 = Vector((-0.25, -4.1, 0.85))
    aim = Vector((xr - 0.66, yr - 0.26, 0)); aim.z = surface(aim.x, aim.y) + 0.022; LAND_D = 8.20; TD = LAND_D - T_HIT; v0 = (aim - SKIN_AT + Vector((0, 0, 0.5 * 1.62 * TD * TD))) / TD; q0 = (-DIN).to_track_quat("X", "Z"); flat = Vector((-0.96, -0.22, 0.02)).normalized().to_track_quat("X", "Z")
    def dart_at(t):
        if t < 5.45: a, b, c = far(t); a, b, c = math.radians(a), math.radians(b), math.exp(c); return T(*(C0 + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * c)) @ q0.to_matrix().to_4x4()
        if t < T_HIT: return T(*(SKIN_AT - DIN * VDART * (T_HIT - t))) @ q0.to_matrix().to_4x4()
        b = t - T_HIT
        if b < TD: u = b / TD; p = SKIN_AT + v0 * b - Vector((0, 0, 0.81 * b * b)); q = (q0 @ R("Y", 1440 * brake(u)).to_quaternion()).slerp(flat, soft((u - 0.55) / 0.45)); return T(*p) @ q.to_matrix().to_4x4() @ T(-0.08 * soft(b / 0.1), 0, 0)
        b -= TD; h = 0.06 * math.sin(math.pi * min(b / 0.36, 1)) * (b < 0.36); return T(aim.x + 0.10 * brake(b / 0.5) - 0.10, aim.y, aim.z + h) @ flat.to_matrix().to_4x4() @ R("X", 40 * math.sin(14 * b) * math.exp(-5 * b)) @ T(-0.08, 0, 0)
    d2 = Q.dart_free(Matrix()); tail = lambda t: np.array(dart_at(t) @ Vector((0.160, 0, 0))); BACK = Vector((-4.0, 2.2, zf2(-4.0, 2.2) + 0.02))
    def rope(t):
        e = tail(t)
        u = np.linspace(0, 1, 110); far_end = (np.array(e) if t <= T_HIT else tail(T_HIT - 1e-4)) - np.array(DIN) * 6.0; s_ = np.array(e) + (far_end - e) * u[:, None]; s_[:, 2] -= 0.14 * np.sin(math.pi * u) ** 2
        if t <= T_HIT: return s_
        k_ = up(t, T_HIT, T_HIT + 1.6); p = np.array(hang(e, np.array(BACK), float(np.linalg.norm(e - np.array(BACK))) * (1.01 + 0.10 * k_), 110)); p[:, 1] += 0.06 * np.sin(u * 14 - t * 5) * u * (1 - u) * 4 * (1 - up(t, LAND_D, LAND_D + 0.8)); w_ = up(t, T_HIT, T_HIT + 0.75); p = s_ * (1 - w_) + p * w_; p[:, 2] = np.maximum(p[:, 2], fl2(p[:, 0], p[:, 1]) + 0.004)      # it sinks from the sky to the ground
        k_ = up(t, LAND_D - 0.25, LAND_D + 0.45)
        if k_ <= 0: return p
        a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; w = np.linspace(0, a[-1], 420); q = np.stack([np.interp(w, a, p[:, c]) for c in range(3)], 1); q[:, 1] += 0.05 * np.sin(q[:, 0] * 2.7) * np.clip(w / 0.8, 0, 1) * k_
        for x_, y_, r_ in ROCKS:
            d = q[:, :2] - (x_, y_); m = np.linalg.norm(d, axis=1) < r_ * 1.35
            if m.any(): side = np.where(q[m, 1] >= y_, 1.0, -1.0); dx = q[m, 0] - x_; q[m, 1] += k_ * (y_ + side * np.sqrt(np.maximum((r_ * 1.35) ** 2 - dx ** 2, 0)) - q[m, 1])
        z = np.array([surface(x, y) for x, y in q[:, :2]]); z = np.maximum.reduce([z, np.r_[z[1:], z[-1]], np.r_[z[0], z[:-1]]]) + 0.011; u = k_ * np.clip(w / 0.45, 0, 1); q[:, 2] = np.maximum(q[:, 2] * (1 - u) + z * u, z - (1 - k_)); return q

    # ---- dust
    feet = [r_hold @ Vector((0.03, s_ * 0.15, 0.02)) for s_ in (1, -1)]; grit = [Grit("off%d" % j, tuple(f), (way.x * 0.6, way.y * 0.6, 0.8), 1.5, 0.55, 420, 1.62, flight_t(0.12), 0.05, "#a8a49d", (0.0025, 0.012), 30 + j, fl2, 0.06) for j, f in enumerate(feet)]
    for j, (q, p) in enumerate(at.hits):
        big = j == 0; c_ = (p[0], p[1], zf2(p[0], p[1]) + 0.01); grit.append(Grit("down%d" % j, c_, (way.x * (0.85 if big else 0.3), way.y * (0.85 if big else 0.3), 1.0), 2.5 if big else 1.4, 0.55 if big else 0.75, 2400 if big else 800, 1.62, flight_t(q), 0.12, "#c2beb6" if big else "#a8a49d", (0.005, 0.019) if big else (0.004, 0.019), 40 + j, fl2, 0.16))
        if big: grit.append(Grit("ring", c_, (0, 0, 0.25), 1.5, 1.0, 700, 1.62, flight_t(q), 0.05, "#a8a49d", (0.004, 0.016), 44, fl2, 0.12))
    across = np.array((-way.y, way.x))
    for j in range(8):
        q = t2 + 0.02 + 0.09 * j; p = trunk[int(min(q * 48, len(trunk) - 1))]; v_ = np.linalg.norm(trunk[int(min(q * 48 + 2, len(trunk) - 1))] - p) * 24
        if v_ < 0.12: continue
        for sg in (1, -1): c_ = p[:2] + across * sg * 0.20 + way.to_2d() * 0.12; grit.append(Grit("plough%d_%d" % (j, sg), (c_[0], c_[1], zf2(*c_) + 0.02), (across[0] * sg + way.x * 0.35, across[1] * sg + way.y * 0.35, 1.1), min(0.95, 0.3 + 0.5 * v_), 0.45, 150, 1.62, flight_t(q), 0.09, "#9d9992", (0.005, 0.024), 50 + 2 * j + (sg > 0), fl2, 0.05))
    grit.append(Grit("dartdown", tuple(aim), (0, 0, 1), 0.45, 0.9, 160, 1.62, LAND_D, 0.03, "#8f8b85", (0.0015, 0.006), 66, fl2, 0.05))
    for j, a in enumerate(STAMPS): f = man(a)[0] @ Vector(raging(a)["fL" if j % 2 == 0 else "fR"]); grit.append(Grit("stamp%d" % j, (f.x, f.y, zr + 0.01), (0, 0, 1), 0.85, 0.9, 260, 1.62, a, 0.03, "#a8a49d", (0.003, 0.013), 80 + j, fl2, 0.07))
    grit.append(Grit("jump", (xr, yr, zr + 0.01), (0, 0, 1), 0.7, 0.9, 260, 1.62, H0, 0.04, "#a8a49d", (0.003, 0.012), 86, fl2, 0.10)); grit.append(Grit("sit", (xf, yf, zr + 0.01), (0, 0, 1), 0.6, 0.9, 160, 1.62, 8.34, 0.06, "#a8a49d", (0.003, 0.010), 87, fl2, 0.14))

    # ---- camera: stands still until it hits, only shakes, then goes after him
    trk_t = np.arange(T_HIT, 13.2, 1 / 96); trk = np.array([(p_[IX["neck"]] + p_[IX["hip"]]) / 2 for p_ in (at.P(clock(q)) for q in trk_t)]); g_ = np.exp(-(np.arange(-3, 3, 1 / 96) / 0.16) ** 2 / 2); g_ /= g_.sum(); lead = np.c_[[np.interp(trk_t + 0.10, trk_t, trk[:, c]) for c in range(3)]].T
    smo = np.array([np.convolve(np.pad(lead[:, c], len(g_) // 2, mode="edge"), g_, "same")[len(g_) // 2:-(len(g_) // 2)][:len(trk_t)] for c in range(3)]).T; follow_ = lambda t: Vector([float(np.interp(t, trk_t, smo[:, c])) for c in range(3)])
    cam1 = path([(3.3, -0.25, -4.1, 0.85, -0.04, 0, 0.66, 47), (5.1, -0.25, -4.1, 0.85, -0.04, 0, 0.70, 47), (5.45, -0.25, -4.1, 0.85, -0.055, 0, 0.71, 47), (13.2, -0.25, -4.1, 0.85, -0.055, 0, 0.71, 47)])
    END_L, END_T, END_LENS = Vector((xr - 0.62, yr - 4.05, zr + 1.05)), Vector((xr - 0.46, yr, zr + 0.735)), 40.5
    def camera(t):
        a = cam1(t); loc, tgt, lens = Vector(a[:3]), Vector(a[3:6]), float(a[6])
        if t > T_HIT:
            f = follow_(t); u = up(t, T_HIT + 4 / 24, T_HIT + 17 / 24); z_ = up(t, 7.35, 8.45); tgt1 = Vector((f.x, f.y, max(0.42, f.z * 0.7 + 0.22))).lerp(END_T, z_); loc1 = Vector((f.x * 0.93 - 0.25, -4.4 + f.y * 0.5, 1.1)).lerp(END_L, z_); loc, tgt, lens = loc.lerp(loc1, u), tgt.lerp(tgt1, u), lens + (44 + (END_LENS - 44) * z_ - lens) * u
            k_ = 0.10 * up(t, 9.3, 12.9); loc = loc.lerp(tgt, k_)                                      # comes slowly nearer while he rages
        sh = np.array(quake(t, T_HIT, 0.060, 0.42)) + np.array(quake(t, flight_t(at.landed), 0.070, 0.36, 2)) + np.array(quake(t, flight_t(t2), 0.030, 0.28, 4))
        for j, a in enumerate(STAMPS): sh = sh + np.array(quake(t, a, 0.022, 0.24, 5 + j))
        s_ = Vector(sh); put(cam, loc + s_, tgt + s_ * 1.6, lens, 9.0)

    def fr(i):
        t = i / FPS
        for q in grit: drop(q.name)
        r, p = man(t); him.set(p, r); after_ = i > T_HIT * FPS - 0.5
        for q in later.ob:
            o_ = bpy.data.objects.get(q)
            if o_ is not None: o_.hide_render = not after_
        for q in early: q.hide_render = after_
        finger(him, "L", up(t, POINT, 9.70) * (1 - up(t, 10.82, 10.94)))
        fur.set(far_of(clock(t)) if t > T_HIT else 0.0); visor.fit(him.k, visor.ramp(t * FPS, [(-9, 400)]), 0.0, shell=1.0)
        for q in grit:
            if t >= q.t.min(): q.set(t)
        camera(t); see = t < 5.45 or t > T_HIT - 0.45
        for q in d2.root.children_recursive: q.hide_render = not see
        m = d2.root.parent; moving(m, i, dart_at) if abs(t - T_HIT) > 0.03 and abs(t - 5.45) > 0.03 else move(m, i, dart_at(t), dart_at(t)); k_ = max(1.0, 22.0 / (0.24 * cam.data.lens / 36.0 * 1920 / (dart_at(t).translation - cam.location).length)) if t < 5.45 else 1.0; m.scale = (k_, k_, k_)
        if t > T_HIT - 0.45: thin_rope("rope", rope(t), cam)
        else: drop("rope")
    fr.marks = lambda i: (lambda r, p: dict(head=tuple(r @ K_head(p) @ Vector((0, 0, 0.265))), mouth=tuple(r @ K_head(p) @ Vector((0.34, 0, 0.12)))))(*man(i / FPS)); return fr
