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
# standing up: the drills hold their place on the ground, the nose is drawn towards them.
# going in: the drill gets steeper while the tail comes down. Three rules leave exactly one way: arms at their stop, nose on the ground, and where the drill goes through the ground it moves
# only along itself. So the hole keeps its place and its width there, and further down the tip cuts a little to the side. (If the tip went only where it points, the dart would slide 26 mm more
# and tear the hole open at the top.)
_A = np.linspace(TOUCH, FULL, 400); _T = np.array([lie(a) for a in _A]); _U = np.array([-stand(t, a)[3] for a, t in zip(_A, _T)]); _U -= _U[0]          # place of the dart's zero


def _down(n=4000):
    B = np.linspace(TOP, 0, n); H, V, S = np.zeros(n), np.zeros(n), np.zeros(n); old = None; u, w = _U[-1], 0.0
    for i, t in enumerate(B):
        _, h, _, x = stand(t, FULL); p = math.radians(FULL - t); d, k = np.array([math.cos(p), -math.sin(p)]), np.array([math.sin(p), math.cos(p)]); L = max(h, 0.0) / math.sin(p); T = np.array([x, -h])
        if old is not None: q = (T - old[1] * d) - old[0]; du = -(q @ k) / k[0]; u += du; w += float((q + [du, 0]) @ d)
        old = T - L * d, L; H[i], V[i], S[i] = h, u, w
    return B, H, V, S


_B, _H, _V, _S = _down(); WAY = float(_S[-1]); SLIDE = float(_V[-1])          # mm screwed in along the drill, mm the dart has moved towards the rover in all


def pose(arm, way=0.0):
    """arm angle and millimetres screwed in -> dict: tilt, u, z of the dart's own zero (u = 0: where it lay before), depth of the tips, slope of the drills, tip = its place"""
    if way <= 0: t = lie(arm) if arm > TOUCH else 0.0; u = float(np.interp(arm, _A, _U)) if arm > TOUCH else 0.0
    else: t = float(np.interp(way, _S, _B)); u = float(np.interp(way, _S, _V))
    z = stand(t, arm)[0]; q = turned(tip(arm), t); return dict(tilt=t, u=u, z=z, arm=arm, way=way, slope=arm - t, tip=(q[0] + u, q[1] + z), depth=-(q[1] + z))


def lowest(p): return float((turned(HULL, p["tilt"])[:, 1] + p["z"]).min())
def nose(p): t = p["tilt"]; k = stand(t, p["arm"])[2]; return float(turned(k, t)[0] + p["u"])


# ------------------------------------------------------------------ the clock of the two shots
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * u * (10 - 15 * u + 6 * u * u)          # starts and stops without a jerk
def part(t, a, b): return ease((t - a) / (b - a))


class Clock:
    """arm(t) degrees, way(t) mm screwed in, turn(t) turns of the left drill (going in = more), shake(t) mm towards the rover, rope(t) 0 loose .. 1 tight, tugs = seconds of the tugs"""
    def pose(s, t): p = pose(s.arm(t), s.way(t)); q = s.shake(t); p["u"] += q; p["tip"] = (p["tip"][0] + q, p["tip"][1]); p["turn"] = s.turn(t); return p
    def _hum(s, t, t0, a, f, long): q = t - t0; return 0.0 if q <= 0 else a * (1 - math.exp(-q * 40)) * math.exp(-q / long) * math.sin(6.2832 * f * q)


class In(Clock):
    """ea6_drill, 20 s"""
    SWING, TOUCHED, PUSH, UP, SPIN, BITE, FLAT, STOP, TAUT, HARD, END = 1.70, 2.75, 3.00, 5.05, 5.60, 7.42, 16.30, 16.75, 17.25, 17.75, 20.0
    TUGS = [6.35 + 1.07 * k for k in range(10)]; RATE = 0.98                            # turns a second; the first tug finds nothing to hold, with the second the thread bites
    def __init__(s):
        s.T = np.arange(0, s.END + 0.5, 1 / 480); s.w = np.array([s.RATE * part(t, s.SPIN, s.SPIN + 0.7) * (1 - part(t, s.FLAT - 0.25, s.STOP)) for t in s.T]); g = np.array([sum(s.pulse(t - q) for q in s.TUGS) for t in s.T])
        slip = np.array([0.05 + 0.10 * part(t, 6.35, 6.5) for t in s.T]); grip = np.array([part(t, s.BITE, s.BITE + 0.55) for t in s.T]); I = lambda e: float((s.w * e).sum() / 480 * PITCH); a = I(slip * (1 - grip) + grip * 0.40 * g); s.base = (WAY - a) / I(grip); s.eff = slip * (1 - grip) + grip * (s.base + 0.40 * g); s.W = np.cumsum(s.w * s.eff) / 480 * PITCH; s.R = np.cumsum(s.w) / 480; s.turns = float(s.R[-1])
    def pulse(s, q): return 0.0 if q < 0 else part(q, 0, 0.12) * (1 - part(q, 0.14, 0.62))
    def arm(s, t): return TOUCH * part(t, s.SWING, s.TOUCHED) + (FULL - TOUCH) * part(t, s.PUSH, s.UP)
    def way(s, t): return min(float(np.interp(t, s.T, s.W)), WAY)
    def turn(s, t): return float(np.interp(t, s.T, s.R))
    def tug(s, t): return sum(s.pulse(t - q) for q in s.TUGS)
    def rope(s, t): return 0.42 * part(t, 5.7, 6.3) * (1 - 0.35 * part(t, 16.3, 17.0)) + 0.34 * s.tug(t) + 0.73 * part(t, s.TAUT, s.HARD)
    def shake(s, t):
        on = part(t, s.SPIN, s.SPIN + 0.3) * (1 - part(t, s.BITE, s.BITE + 0.5)); q = 0.28 * on * math.sin(6.2832 * 5.3 * t) * (0.6 + 0.4 * math.sin(6.2832 * 1.7 * t)); q += s._hum(t, s.UP - 0.10, 0.35, 5.5, 0.16)
        for k in s.TUGS: q += 0.75 * s.pulse(t - k) + s._hum(t, k + 0.05, 0.38, 6.0, 0.16)
        return q + 1.6 * part(t, s.HARD - 0.16, s.HARD + 0.10) - 0.5 * part(t, s.HARD + 0.10, s.HARD + 0.45) + s._hum(t, s.HARD, 0.45, 6.0, 0.25)


class Out(Clock):
    """ea8_up, 5 s: not the first one backwards. The rope goes loose, the drills turn the other way without slip, the arms fold in, the rope takes it away"""
    LOOSE, SPIN, FREE, FOLD, DOWN, IN, PULL, END = 0.05, 0.30, 3.05, 3.12, 3.80, 4.10, 4.22, 5.0; TUGS = []; GO = 0.055
    def __init__(s):
        s.T = np.arange(0, s.END + 0.5, 1 / 480); w = np.array([part(t, s.SPIN, s.SPIN + 0.55) * (1 - part(t, s.FREE - 0.40, s.FREE)) for t in s.T]); s.full = WAY / PITCH + 0.35; s.R = np.cumsum(w) / w.sum() * s.full; lost = 0.35 * np.array([part(t, s.SPIN, s.SPIN + 0.7) for t in s.T]); s.W = WAY - np.maximum((s.R - lost), 0) / (s.full - 0.35) * WAY; s.W = np.minimum.accumulate(np.clip(s.W, 0, WAY)); s.turns = -s.full
    def arm(s, t): return FULL - (FULL - TOUCH) * part(t, s.FOLD, s.DOWN) - TOUCH * part(t, s.DOWN, s.IN + 0.10)
    def way(s, t): return float(np.interp(t, s.T, s.W))
    def turn(s, t): return -float(np.interp(t, s.T, s.R))
    def rope(s, t): return 0.75 * (1 - part(t, s.LOOSE, 0.55)) + 0.80 * part(t, s.PULL, s.PULL + 0.25)
    def drag(s, t): q = max(t - s.PULL - 0.16, 0.0) / (s.END - s.PULL - 0.16); return 1000 * s.GO * q ** 2.2
    def shake(s, t): return s._hum(t, s.SPIN + 0.1, 0.5, 6.0, 0.3) + s._hum(t, s.DOWN, 0.5, 6.0, 0.10) + s.drag(t)


if __name__ == "__main__":
    print(f"arms touch at {TOUCH:.1f} deg; stands with the tail up by {TOP:.1f} deg; screwed in {WAY:.1f} mm = {WAY / PITCH:.2f} turns without slip; hole at {_V[-1] + stand(0, FULL)[3] - _H[-1] / math.tan(math.radians(FULL)):.1f}; the dart moves {SLIDE:.1f} mm towards the rover, {_U[-1]:.1f} of it while standing up")
    for a, w in [(0, 0), (TOUCH, 0), (25, 0), (35, 0), (FULL, 0)] + [(FULL, WAY * k / 8) for k in range(1, 9)]: p = pose(a, w); print("arm %5.1f  way %5.1f  tilt %5.2f  slope %5.2f  depth %6.2f  u %6.1f  nose %6.1f  tip %6.1f  lowest %.4f  tail end %5.1f" % (a, w, p["tilt"], p["slope"], p["depth"], p["u"], nose(p), p["tip"][0], lowest(p), (turned(np.array([172.0, -1.1]), p["tilt"])[1] + p["z"])))
    c, o = In(), Out(); print(f"in: {c.turns:.2f} turns, grip {c.base:.2f}, with a tug {c.base + 0.40:.2f}; out: {o.turns:.2f} turns")
