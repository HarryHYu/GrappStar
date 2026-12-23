#!/usr/bin/env python3
"""What should each school anchor hold? The project's own soil method (kedge/soil/stick.py and SOIL_CHECK.md, section 7), only read, not copied.
Everything here is calculated, nothing was measured.

    cd <repo>; OMP_NUM_THREADS=1 nice -n 10 kedge/.venv/bin/python -B docs/classpack/sums/predict.py 40        -> predict.json, about 5 minutes

An anchor is a stiff bar. Slices of soil push square to it, up to a limit on each side; along it there is a little friction; the tip bears a little.
A linear program finds the largest level pull at the eye that the soil can still balance (forces and turning). Units inside: N, m.
How a range is made, the same as in stick.py:
  upright (stick, short stick, screw)   best = Brinch Hansen, middle soil (dry sand 1.5 times that); low = Broms, middle soil; high = 1.3 x Hansen, strong soil
  leaning (leaning stick, plough)       best = the smaller of Hansen and the wedge formula; low = the smaller of Broms and wedge; high = 1.3 x Hansen, strong soil"""
import json, math, os, sys
import numpy as np
from scipy.optimize import linprog
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "kedge", "soil"))
from soil import wedge, R                                # read only
from stick import CL, BEST, HIGH, press, stick as project_stick

W, EYE, EYE_X = .010, .0075, .0095                       # thickness, eye above the ground (along the stick), eye in front of the middle of the stick
FOOT = .040                                              # plough: eye in front of the blade, on a foot that lies on the ground
#                            length in the ground, width that pushes, lean (deg from upright, tip toward the puller), foot, share of the cohesion that is left
ANCHORS = {
    "short stick, 3 cm":     (.030, .010, 0, 0, (1, 1)),
    "stick, 5 cm":           (.050, .010, 0, 0, (1, 1)),
    "stick, 5 cm, leaning":  (.050, .010, 30, 0, (1, 1)),
    "screw, 5 cm":           (.050, .020, 0, 0, (.5, 1)),       # turning loosens the soil: the soil check halves the cohesion for that
    "plough, 5 cm":          (.050 / math.cos(R(30)), .030, 30, FOOT, (1, 1))}


def side(z, w, alpha, s, model):
    """limit of the soil push square to the bar, N per metre of bar, at depth z; alpha = rake on the loaded side (90 upright).
    model: hansen, broms, or the smaller of one of them and the wedge: wedge+hansen, wedge+broms"""
    if z <= 0:
        return 0.0
    c, ph, g, dl = s["c"], s["phi"], s["g"], s["d"]
    top = press(z, w, c, ph, g, model.split("+")[-1])
    if "wedge" not in model or alpha >= 90:              # the wedge formula has no answer for a bar that presses the soil down
        return top
    dz = .001
    f = lambda d: wedge(d, w, alpha, ph, dl, c, g)[0] / math.sin(R(alpha) + R(dl)) * math.cos(R(dl)) if d > 1e-6 else 0.0
    return min(top, (f(z + dz) - f(max(z - dz, 0))) / (dz + min(z, dz)) * math.sin(R(alpha)))


def pull(L, w, lean, s, model="hansen", n=20, foot=0.0, parts=False):
    """largest level pull (N). x toward the puller, z up. The bar goes from the ground (0, 0) down to the tip."""
    b = R(lean)
    ax = np.array([math.sin(b), -math.cos(b)])           # along the bar, downward: the tip points toward the puller, the top away
    nf = np.array([math.cos(b), math.sin(b)])            # square to it, toward the puller
    eye = np.array([foot, EYE]) if foot else -ax * EYE + nf * EYE_X
    ds, cols, ub, pairs, Au, bu = L / n, [], [], [], [], []

    def add(p, f, lim):
        cols.append([f[0], f[1], p[0] * f[1] - p[1] * f[0]]); ub.append(lim); return len(cols) - 1
    add(eye, (1, 0), None)
    per = 2 * (w + W)                                    # skin of the bar, m
    for i in range(n):
        p = ax * (i + .5) * ds; z = -p[1]
        qf, qb = side(z, w, 90 - lean, s, model) * ds, side(z, w, 90 + lean, s, model) * ds
        k = add(p, -nf, qf); add(p, nf, qb); add(p, ax, None); add(p, -ax, None)
        pairs.append((k, .5 * s["c"] * per * ds, math.tan(R(s["d"])), qf, qb))                                # half of the cohesion sticks to the skin
    ph = R(s["phi"]); Nq = math.exp(math.pi * math.tan(ph)) * math.tan(math.pi / 4 + ph / 2) ** 2; Nc = (Nq - 1) / math.tan(ph); Ng = 2 * (Nq + 1) * math.tan(ph)
    tip = add(ax * L, -ax, 1.3 * (s["c"] * Nc + s["g"] * L * math.cos(b) * Nq) * (W * W * .83 + (w - W) * .003))
    feet = []
    if foot:                                             # the foot (1 cm wide) presses on the ground and rubs a little
        for x in np.linspace(.004, foot + .006, 8):
            k = add((x, 0), (0, 1), (1.2 * s["c"] * Nc + .4 * s["g"] * W * Ng) * W * (foot + .006) / 8); add((x, 0), (-1, 0), None); feet.append((k, x))
    A, ncol = np.array(cols).T, len(cols)
    for k, _ in feet:
        r = np.zeros(ncol); r[k + 1] = 1; r[k] = -math.tan(R(s["d"])); Au.append(r); bu.append(0)
    for k, a, m, qf, qb in pairs:
        r = np.zeros(ncol); r[k + 2] = r[k + 3] = 1; r[k] = r[k + 1] = -m; Au.append(r); bu.append(a)       # friction along the bar
        r = np.zeros(ncol); r[k] = 1 / max(qf, 1e-9); r[k + 1] = 1 / max(qb, 1e-9); Au.append(r); bu.append(1)
    cc = np.zeros(ncol); cc[0] = -1
    o = linprog(cc, A_ub=np.array(Au), b_ub=bu, A_eq=A, b_eq=[0, 0, 0], bounds=[(0, u) for u in ub], method="highs")
    P = float(o.x[0]) if o.status == 0 else 0.0
    if not parts:
        return P
    q = np.array([o.x[k] - o.x[k + 1] for k, *_ in pairs]); d = (np.arange(n) + .5) * ds                  # + = soil pushes away from the puller
    X = np.linspace(0, L, 80)
    if foot:                                             # blade: held by the foot, the soil bends it from there down; foot: bent at 1 cm in front of the blade
        blade = max(abs(float((q[d > x] * (d[d > x] - x)).sum())) for x in X)
        fr = .010; ft = abs(sum(o.x[k] * (x - fr) for k, x in feet if x > fr))
        return P, blade, ft
    return P, max(abs(P * math.cos(b) * (EYE + x) + P * math.sin(b) * EYE_X - float((q[d < x] * (x - d[d < x])).sum())) for x in X), 0.0


def soils(k, n, seed=11):
    """n soils of a class of stick.py, spread evenly over its limits (each value once in each of n equal steps, in random order), so that few soils give a steady
    middle; dry sand: its loose and its firm class in turn. d = friction on the plastic"""
    rng = np.random.default_rng(seed); m = len(CL[k]); q = -(-n // m)
    U = [[(rng.permutation(q) + .5) / q for _ in range(4)] for _ in range(m)]
    for i in range(n):
        (c0, c1), (p0, p1), (g0, g1) = CL[k][i % m]; a, b, c, d = (u[i // m] for u in U[i % m]); ph = p0 + b * (p1 - p0)
        yield dict(c=(c0 + a * (c1 - c0)) * 1e3, phi=ph, g=(g0 + c * (g1 - g0)) * 1e3, d=ph * .67 * d)


GROUND = {"dry sand": "sand_dry", "damp sand": "sand_damp", "dug bed": "bed_dug", "settled garden soil": "loam_settled", "firm lawn": "lawn_hard"}


def many(k, a, model, n):
    L, w, lean, foot, loose = ANCHORS[a]
    rng = np.random.default_rng(3)
    return np.array([pull(L, w, lean, dict(s, c=s["c"] * rng.uniform(*loose)), model, foot=foot) for s in soils(k, n)])


def expect(k, a, n):
    lean = ANCHORS[a][2]; P = lambda m: [float(x) for x in np.percentile(many(k, a, m, n), (10, 50, 90))]
    h, lo = P("hansen"), P("wedge+broms" if lean else "broms")
    b = P("wedge+hansen") if lean else h
    return dict(best=round(BEST.get(k, 1) * b[1], 1), low=round(min(lo[1], b[0]), 1), high=round(HIGH * h[2], 1), hansen=[round(x, 1) for x in h], leaning_formula=[round(x, 1) for x in b])


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    s = next(soils("bed_dug", 1))
    for e, nm in ((0, "at the ground"), (EYE, "at the eye")):
        print(f"one dug bed soil, stick 1 x 5 cm, pulled {nm}: the project's stick.py gives {project_stick(.05, .01, s['c'], s['phi'], s['g'], 'hansen', e):.2f} N")
    print(f"   the linear program here, at the eye: {pull(.05, .01, 0, s):.2f} N\n\nbest (low to high), N, {n} random soils a class")
    print("check of the soils: 1 x 5 cm stick pulled exactly at the ground, middle value, against 0.9 / 8 / 7.5 / 22 / 58 N of the common table:",
          " / ".join(f"{BEST.get(k, 1) * float(np.median([project_stick(.05, .01, s['c'], s['phi'], s['g'], 'hansen', 0) for s in soils(k, n)])):.1f}" for k in GROUND.values()), flush=True)
    out = {}
    for g, k in GROUND.items():
        out[g] = {}
        for a in ANCHORS:
            out[g][a] = r = expect(k, a, n)
            print(f"{g:20s} {a:22s} {r['best']:6.1f} ({r['low']} to {r['high']})    hansen {r['hansen']}  with wedge {r['leaning_formula']}", flush=True)
    json.dump(out, open(os.path.join(HERE, "predict.json"), "w"), indent=1)
