"""How the dart stands up on its drill tips and screws itself down: only geometry, no Blender. Millimetres, degrees, seen from the side.
u runs from the nose to the tail (towards the rover, where the rope pulls), z upwards, the ground is z = 0. Everything comes from the drawing (kedge/out37), nothing is guessed:
the arm axle is 50 mm behind the nose tip and 32 mm above the ground, the folded drill points to the TAIL and its tip is 102.6 mm from the axle. So the tips meet the ground 97 mm behind
the axle, behind the middle of the weight (about 80 mm from the nose), and what they lift is the TAIL. The nose stays on the ground and slides.
    python drill_pose.py          prints the table"""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../../../../kedge/out37")
LONG, FULL, PITCH, WEIGHT = 102.63, 49.75, 12.0, 80.0                      # axle to tip, stop of the arms, one turn of the thread, middle of the weight behind the nose
_J = {p["name"]: p for p in json.load(open(os.path.join(OUT, "parts.json")))["parts"]}; AX = np.array(_J["drill_leg_L"]["pos"], float)[[0, 2]]
_v = lambda n: np.load(os.path.join(OUT, n + ".npz"))["v"].astype(float)


def _low(P):
    """the lower outline: only these points can ever touch the ground"""
    P = P[np.lexsort((P[:, 1], P[:, 0]))]; h = []
    for p in P:
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
        h.append(p)
    return np.array(h)


HULL = _low(np.vstack([_v(n)[:, [0, 2]] for n in ("frame", "tail_plate", "cover_belly", "nose", "leg_carrier", "screws", "cap_L", "jst_plug", "tow_line")] + [_v("righting_leg")[:, [0, 2]] + np.array(_J["righting_leg"]["pos"], float)[[0, 2]]]))
ARM = _low(_v("drill_leg_L")[:, [0, 2]] @ np.array([[1, 0], [0, 1.0]]))               # the arm itself (motor cup), folded
_a = _v("drill_leg_L_auger"); _d, _r = LONG - _a[:, 0], np.hypot(_a[:, 1], _a[:, 2]); PROF = np.array([(q, _r[(_d >= q - 0.6) & (_d < q + 0.6)].max(initial=0)) for q in np.arange(0, 94, 0.5)]); PROF[0, 1] = 0.4; PROF[:, 1] = np.where(PROF[:, 1] < 0.1, np.interp(PROF[:, 0], PROF[PROF[:, 1] > 0.1, 0], PROF[PROF[:, 1] > 0.1, 1]), PROF[:, 1])
CREST = lambda d: np.interp(d, PROF[:, 0], PROF[:, 1])                     # radius of the thread, d mm behind the tip


def turned(P, tilt): c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c], -1)          # tilt > 0: tail up
def tip(arm): a = math.radians(arm); return AX + LONG * np.array([math.cos(a), -math.sin(a)])          # in the dart
def under(phi):
    """how far the tip is above the ground when a drill that slopes by phi lies on it with its thread: at a flat slope the first full turn touches before the point does"""
    p = math.radians(phi); return max(0.0, float((PROF[:, 1] * math.cos(p) - PROF[:, 0] * math.sin(p)).max()))


def stand(tilt, arm):
    """the nose (or, lying flat, the belly) on the ground: height of the dart's own zero, depth of the tip, place of the point that touches"""
    q = turned(HULL, tilt); k = int(q[:, 1].argmin()); z = -q[k, 1]; t = turned(tip(arm), tilt); return z, -(t[1] + z), HULL[k], t[0]


def solve(arm, depth):
    """tilt at which the tips are this deep"""
    if stand(0.0, arm)[1] <= depth: return 0.0
    a, b = 0.0, 45.0
    for _ in range(50): m = (a + b) / 2; a, b = (m, b) if stand(m, arm)[1] > depth else (a, m)
    return (a + b) / 2


def lie(arm):
    """tilt when the drills only rest on the ground"""
    if 32.0 - LONG * math.sin(math.radians(arm)) - under(arm) >= 0 and -stand(0.0, arm)[1] >= under(arm): return 0.0
    a, b = 0.0, 45.0
    for _ in range(50):
        m = (a + b) / 2; a, b = (m, b) if -stand(m, arm)[1] < under(arm - m) else (a, m)
    return (a + b) / 2


TOUCH = next(a for a in np.arange(5, 40, 0.01) if lie(a) > 0)                 # arm angle at which the thread touches
TOP = lie(FULL)                                                              # the steepest stand
# standing up on the drills: they hold their place on the ground, the nose is drawn towards them.
# going in (as the student explained it): a drill cannot cut a bow. It goes in slanted and STRAIGHT; when the tips hold, the rope stands the whole dart up a little (it turns about a point of
# the buried drill, the nose leaves the ground), and it goes on straight at that angle; deep enough not to slip, the rope stands it up nearly all the way, straight again until the nose is down;
# the pull of the towing presses the soil together a little and brings the body level: the arms are at their stop, steeper than FULL the drills of this drawing cannot stand.
_A = np.linspace(TOUCH, FULL, 400); _T = np.array([lie(a) for a in _A]); _U = np.array([-stand(t, a)[3] for a, t in zip(_A, _T)]); _U -= _U[0]          # place of the dart's zero
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * u * (10 - 15 * u + 6 * u * u)          # starts and stops without a jerk
TIP = 17.0                                            # coming out: with less than this in the soil it cannot stand any more
P1, P2, DEEP1, HOLD = 35.0, 45.0, 25.0, 0.70          # the two angles at which it goes in; mm of drill in the soil when the rope lifts it for the second time; the drill turns about the point this far down its buried part
BITE_T = 23.0                                         # tilt at which the tips hold and the rope lifts for the first time


def _where(phi, L, x):
    """slope, mm of drill below the ground, place where it goes through the ground -> tilt, u, z of the dart's zero, depth"""
    r = math.radians(phi); tx, h = x + L * math.cos(r), L * math.sin(r); a = turned(AX, FULL - phi); return FULL - phi, tx - LONG * math.cos(r) - a[0], -h + LONG * math.sin(r) - a[1], h


def _lift(phi, L):
    """how far the lowest point of the body is above the ground"""
    t, _, z, _ = _where(phi, L, 0.0); return float(turned(HULL, t)[:, 1].min() + z)
def _touch(phi):
    """mm of drill in the soil when the nose touches the ground at this slope"""
    a, b = -15.0, 80.0
    for _ in range(60): m = (a + b) / 2; a, b = (m, b) if _lift(phi, m) > 0 else (a, m)
    return (a + b) / 2


def _in():
    """rows: way (mm along the drill, and while it only turns the mm that it moves at the ground), slope, mm in the soil, place where it goes through the ground; and the ways at which the parts end"""
    t0, r0 = TOP, math.radians(FULL - TOP); _, h0, _, x0 = stand(TOP, FULL); X = x0 + _U[-1]; x = X - h0 / math.tan(r0); rows = []; ends = []; w = 0.0
    for t in np.linspace(TOP, BITE_T, 300):                                    # the tips bite, the nose still lies on the ground: four degrees
        L = _touch(FULL - t); w += abs(L - rows[-1][2]) if rows else 0.0; rows.append((w, FULL - t, L, x))
    ends.append(w)
    def turn(p1, w, L1=None):
        _, p0, L, x = rows[-1]; L1 = L if L1 is None else L1
        for k in np.linspace(0, 1, 300)[1:]:
            p = p0 + (p1 - p0) * k; _, q, l, x = rows[-1]; d = HOLD * l; r, r1 = math.radians(q), math.radians(p); px, pz = x + d * math.cos(r), -d * math.sin(r); n = px + pz / math.tan(r1); l1 = L + (L1 - L) * k; w += max(abs(n - x) * math.sin(r1), abs(l1 - l)); rows.append((w, p, l1, n))
        ends.append(w); return w
    def straight(L1, w):
        _, p, L, x = rows[-1]; [rows.append((w + (L1 - L) * k, p, L + (L1 - L) * k, x)) for k in np.linspace(0, 1, 200)[1:]]; ends.append(w + L1 - L); return ends[-1]
    w = turn(P1, w); w = straight(DEEP1, w); w = turn(P2, w); w = straight(_touch(P2), w)
    for p in np.linspace(P2, FULL, 200)[1:]:                                   # the towing: nose on the ground, the soil gives way, the drills make their last half turn
        _, q, l, x = rows[-1]; d = HOLD * l; r, r1 = math.radians(q), math.radians(p); px, pz = x + d * math.cos(r), -d * math.sin(r); n = px + pz / math.tan(r1); l1 = _touch(p) if p < FULL - 1e-9 else LONG - 32.0 / math.sin(math.radians(FULL)); w += max(abs(n - x) * math.sin(r1), abs(l1 - l)); rows.append((w, p, l1, n))
    ends.append(w); return np.array(rows), ends


_R, ENDS = _in(); WAY = float(_R[-1, 0]); W1, W2, W3, W4, W5, _ = ENDS          # ends of: biting, first lift, straight, second lift, straight, towing
def _out(n=900):
    """coming out: straight along the hole, the body stays level and rises; when only the points are left in the soil it tips over onto its nose. way = mm of drill in the soil"""
    L1, x = _R[-1, 2], _R[-1, 3]; rows = [(L1 * k, FULL, L1 * k, x) for k in np.linspace(1, 0, n) if L1 * k > TIP]; L0, x0 = _touch(FULL - TOP), x
    for k in np.linspace(0, 1, 300): q = ease(k); p = FULL - TOP * q; rows.append((TIP * (1 - k), p, min(TIP + (L0 - TIP) * k, _touch(p)), x0))
    return np.array(rows)[::-1]


_Q = _out(); OFF = _where(*_Q[0, 1:])[1] - float(_U[-1])          # so far the dart lies from its first place when it has come out (mm)
CROSS = lambda w: float(np.interp(w, _R[:, 0], _R[:, 3]))                    # where the drills go through the ground, at every way


def pose(arm, way=0.0, out=False):
    """arm angle and millimetres screwed in -> dict: tilt, u, z of the dart's own zero (u = 0: where it lay before), depth of the tips, slope of the drills, tip = its place. out: on its way out of the soil"""
    if way <= 0: t = lie(arm) if arm > TOUCH else 0.0; u = (float(np.interp(arm, _A, _U)) if arm > TOUCH else 0.0) + (OFF if out else 0.0); z = stand(t, arm)[0]
    else: R = _Q if out else _R; t, u, z, _ = _where(*[float(np.interp(way, R[:, 0], R[:, k])) for k in (1, 2, 3)])
    q = turned(tip(arm), t); return dict(tilt=t, u=u, z=z, arm=arm, way=way, slope=arm - t, tip=(q[0] + u, q[1] + z), depth=-(q[1] + z))


def lowest(p): return float((turned(HULL, p["tilt"])[:, 1] + p["z"]).min())
def nose(p): t = p["tilt"]; k = stand(t, p["arm"])[2]; return float(turned(k, t)[0] + p["u"])


# ------------------------------------------------------------------ the clock of the two shots
def part(t, a, b): return ease((t - a) / (b - a))


class Clock:
    """arm(t) degrees, way(t) mm screwed in, turn(t) turns of the left drill (going in = more), shake(t) mm towards the rover, rope(t) 0 loose .. 1 tight, tugs = seconds of the tugs"""
    OUT = False
    def pose(s, t): p = pose(s.arm(t), s.way(t), s.OUT); q = s.shake(t); p["u"] += q; p["tip"] = (p["tip"][0] + q, p["tip"][1]); p["turn"] = s.turn(t); return p
    def _hum(s, t, t0, a, f, long): q = t - t0; return 0.0 if q <= 0 else a * (1 - math.exp(-q * 40)) * math.exp(-q / long) * math.sin(6.2832 * f * q)
    def even(s, t, a, b, r=0.35): """0 to 1 between a and b at an even speed, only the ends are soft"""; k = (t - a) / (b - a); return min(max(k, 0.0), 1.0) if r <= 0 else float(np.interp(t, *s._even(a, b, r)))
    def _even(s, a, b, r):
        c = s.__dict__.setdefault("_E", {}); q = (a, b, r)
        if q not in c: T = np.linspace(a, b, 400); v = np.array([part(t, a, a + r) * (1 - part(t, b - r, b)) for t in T]); v = np.cumsum(v); c[q] = (T, (v - v[0]) / (v[-1] - v[0]))
        return c[q]


class In(Clock):
    """ea6_drill, 20 s"""
    SWING, TOUCHED, PUSH, UP, SPIN, BITE, END = 1.70, 2.75, 3.00, 5.05, 5.35, 6.10, 20.0; RATE = 1.05          # turns a second
    IN1, LIFT1, UP1, IN2, LIFT2, UP2, IN3, TOW, LEVEL, STOP = 8.35, 8.75, 9.70, 11.85, 12.20, 13.35, 16.75, 17.20, 18.10, 18.45      # it bites; the rope lifts, it is up; straight in; the rope lifts, it is up; straight in; the towing begins, it is level; the drills stop
    TUGS = [LIFT1, LIFT2]; HARD = TOW
    def __init__(s): s.T = np.arange(0, s.END + 0.5, 1 / 480); s.R = np.cumsum([s.RATE * part(t, s.SPIN, s.SPIN + 0.6) * (1 - part(t, s.STOP - 0.35, s.STOP)) for t in s.T]) / 480; s.turns = float(s.R[-1])
    def arm(s, t): return TOUCH * part(t, s.SWING, s.TOUCHED) + (FULL - TOUCH) * part(t, s.PUSH, s.UP)
    def way(s, t): return sum((b - a) * s.even(t, p, q, r) for a, b, p, q, r in ((0, W1, s.BITE, s.IN1, 0.35), (W1, W2, s.LIFT1, s.UP1, 0.42), (W2, W3, s.UP1 - 0.10, s.IN2, 0.35), (W3, W4, s.LIFT2, s.UP2, 0.50), (W4, W5, s.UP2 - 0.10, s.IN3, 0.35), (W5, WAY, s.TOW, s.LEVEL, 0.30)))
    def turn(s, t): return float(np.interp(t, s.T, s.R))
    def rope(s, t): return 0.40 * part(t, 5.7, 6.3) + 0.42 * part(t, s.LIFT1 - 0.30, s.LIFT1 + 0.25) + 0.16 * part(t, s.LIFT2 - 0.25, s.LIFT2 + 0.25) + 0.20 * part(t, s.TOW - 0.15, s.TOW + 0.20)
    def trace(s, t):
        """how far the nose has drawn its trace on the ground (mm, like u): while it is in the air the trace stays as it was"""
        at = lambda q: float(turned(np.array([19.5, -20.7]), (p := pose(s.arm(q), s.way(q)))["tilt"])[0] + p["u"]); k = part(t, s.IN3 - 0.15, s.IN3 + 0.25); return at(t) if t <= s.LIFT1 else at(s.LIFT1) * (1 - k) + at(t) * k
    def shake(s, t):
        on = part(t, s.SPIN, s.SPIN + 0.3) * (1 - part(t, s.BITE, s.BITE + 0.5)); q = 0.28 * on * math.sin(6.2832 * 5.3 * t) * (0.6 + 0.4 * math.sin(6.2832 * 1.7 * t)); q += s._hum(t, s.UP - 0.10, 0.35, 5.5, 0.16)
        on = part(t, s.BITE + 0.4, s.BITE + 0.9) * (1 - part(t, s.STOP - 0.3, s.STOP)); q += 0.05 * on * math.sin(6.2832 * 6.1 * t) * (0.6 + 0.4 * math.sin(6.2832 * 1.3 * t))
        for k in (s.LIFT1, s.LIFT2, s.TOW): q += s._hum(t, k + 0.02, 0.32, 6.0, 0.20)
        return q


class Out(Clock):
    """ea8_up, 5 s: the rope goes loose, the drills turn the other way, it comes straight out and rises level, tips over onto its nose when only the points hold, the arms fold in, the rope takes it away"""
    OUT = True; LOOSE, SPIN, TIPS, FREE, FOLD, DOWN, IN, PULL, END = 0.05, 0.25, 2.55, 3.10, 3.20, 3.80, 4.10, 4.22, 5.0; TUGS = []; GO = 0.055; LONGEST = float(_Q[-1, 0])
    def __init__(s):
        s.T = np.arange(0, s.END + 0.5, 1 / 480); w = np.array([part(t, s.SPIN, s.SPIN + 0.45) * (1 - part(t, s.FREE - 0.35, s.FREE + 0.05)) for t in s.T]); s.full = (s.LONGEST - TIP) / PITCH * 1.42 + 0.35; s.R = np.cumsum(w) / w.sum() * s.full; s.turns = -s.full
    def arm(s, t): return FULL - (FULL - TOUCH) * part(t, s.FOLD, s.DOWN) - TOUCH * part(t, s.DOWN, s.IN + 0.10)
    def way(s, t): return s.LONGEST - (s.LONGEST - TIP) * s.even(t, s.SPIN + 0.15, s.TIPS, 0.45) - TIP * min(max((t - s.TIPS + 0.05) / (s.FREE - s.TIPS + 0.05), 0.0), 1.0) ** 1.6
    def turn(s, t): return -float(np.interp(t, s.T, s.R))
    def rope(s, t): return 0.75 * (1 - part(t, s.LOOSE, 0.55)) + 0.80 * part(t, s.PULL, s.PULL + 0.25)
    def drag(s, t): q = max(t - s.PULL - 0.16, 0.0) / (s.END - s.PULL - 0.16); return 1000 * s.GO * q ** 2.2
    def shake(s, t): return s._hum(t, s.SPIN + 0.1, 0.5, 6.0, 0.3) + s._hum(t, s.FREE - 0.02, 0.6, 6.0, 0.12) + s._hum(t, s.DOWN, 0.5, 6.0, 0.10) + s.drag(t)


if __name__ == "__main__":
    print(f"arms touch at {TOUCH:.1f} deg; stands with the tail up by {TOP:.1f} deg; way {WAY:.1f} mm, parts end at {[round(e, 1) for e in ENDS]}; through the ground at {[round(CROSS(e), 1) for e in [0] + ENDS]}")
    c, o = In(), Out()
    for c in (c, o):
        print(f"{c.turns:.2f} turns")
        for t in np.arange(0, c.END + 0.01, 0.5 if c.END > 9 else 0.25): p = c.pose(t); print("%5.2f s arm %5.1f way %5.1f tilt %5.2f slope %5.2f depth %6.2f in the soil %5.1f u %6.1f above ground %5.2f turns %5.2f rope %.2f" % (t, p["arm"], p["way"], p["tilt"], p["slope"], p["depth"], p["depth"] / math.sin(math.radians(max(p["slope"], 1))), p["u"], lowest(p), p["turn"], c.rope(t)))
