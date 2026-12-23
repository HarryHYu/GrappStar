"""Holding force of a straight anchor (stick, screw) with the line tied anywhere along it. TWO independent ways:
 A  largest pull by linear programming, soil pressure = soil wedge capped by Brinch Hansen (docs/next_version/src/stake.py, the way of SOIL_CHECK.md)
 B  own code: the stiff anchor turns about a point; every turning point is tried, the smallest pull wins; soil pressure = Broms. No program part shared with A.
Lean: 90 = upright, 120 = top leans 30 degrees TOWARD the rover (what a thrown dart does), 60 = top leans away (what today's drills do).
Run: python hold.py   (about a minute, uses all cores). Units: m, N."""
import sys, os, math, json; sys.dont_write_bytecode = True
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path[:0] = [os.path.join(ROOT, "kedge/soil"), os.path.join(ROOT, "docs/next_version/src")]
import numpy as np
from ranges import draw
from stake import stake
R = math.radians
CLS = ("dry loose sand", "dry firm sand", "damp sand", "dug loose bed", "settled moist loam", "firm or rooted lawn")
SOILS = ("dry sand", "damp sand", "dug bed", "settled loam", "firm lawn")

def line_angle(so, T, zp, up, dia=.001):
    """the line must cut through the soil between the tie point and the surface; it leaves the tie point steeper than it leaves the ground.
    Chain formula for a buried anchor line: (a^2 - a0^2)/2 x T = work of the soil's cutting force. Result at most 60 deg."""
    if zp <= 0 or T <= 0: return up
    ph = R(so["phi"]); Nq = math.exp(math.pi * math.tan(ph)) * math.tan(math.pi / 4 + ph / 2) ** 2; Nc = (Nq - 1) / math.tan(ph)
    q = dia * (min(Nc, 30) * so["c"] * zp + Nq * so["g"] * zp * zp / 2)
    return min(60., math.degrees(math.sqrt(R(up) ** 2 + 2 * q / T)))

def way_a(so, L, wf, lean, zp, up):
    T = 1e9; psi = up
    for _ in range(4):
        T = stake(so, L, .016, lean, zp, psi, model="low", n=16, wfun=wf); psi = line_angle(so, T, zp, up)
    return T

def way_b(so, L, wf, lean, zp, up, n=60):
    s = (np.arange(n) + .5) * L / n; ds = L / n; sl = math.sin(R(lean)); z = s * sl; w = np.array([wf(q) for q in s])
    Kp = math.tan(R(45 + so["phi"] / 2)) ** 2; p = (3 * Kp * so["g"] * z + np.minimum(3 + .5 * z / w, 9) * so["c"]) * w * ds
    ax = float(((.8 * so["c"] + so["g"] * z * math.tan(R(so["phi"]))) * math.pi * w * ds).sum()); mu = math.tan(R(so["phi"])); s0 = zp / sl; T = 1e9; psi = up
    for _ in range(5):
        a = R(lean) - R(90); side = abs(math.cos(R(psi) - a)); out = max(0., math.sin(R(psi) + a))     # share of the pull across / along the anchor (a > 0: top toward the rover)
        best = float(p.sum())                                                                        # slides sideways without turning
        for x0 in np.concatenate([np.linspace(-2 * L, 0, 12), np.linspace(.02 * L, .98 * L, 49), np.linspace(L, 3 * L, 14)]):
            arm = abs(x0 - s0)
            if arm < .02 * L: continue
            best = min(best, float((p * np.abs(s - x0)).sum() / arm))
        T1 = best / max(side, .05)
        # along: thread friction must carry what rubbing (side force x friction angle of the soil, taken half) does not
        net = out - .5 * mu * side; T2 = ax / net if net > 1e-3 else 1e9
        T = 1 / math.sqrt(1 / T1 ** 2 + 1 / T2 ** 2); psi = line_angle(so, T, zp, up)                    # both at once: circle rule
    return T

def bands(w_thread, s_from, s_to, w_core, s_len=None):
    return lambda s: w_thread if s_from <= s <= s_to else w_core

# name: (length in the ground, width function, lean, depth of tie point, how many)
def variants():
    V = {}
    L = .13
    full = lambda s: .016
    V["one screw, 60 mm, tied at the top"] = (.06, full, 90, 0, 1)
    V["one screw, 130 mm, tied at the top"] = (L, full, 90, 0, 1)
    V["  same, leans to the rover 30 deg"] = (L, full, 120, 0, 1)
    V["  same, leans away 30 deg"] = (L, full, 60, 0, 1)
    V["two screws 130 mm, each alone"] = (L, full, 90, 0, 2)
    V["wide 32 mm plate near the tip, 7 mm rod"] = (L, bands(.032, .095, .110, .007), 90, 0, 1)
    V["  same, tied at half depth"] = (L, bands(.032, .095, .110, .007), 90, .06, 1)
    for f in (.2, .35, .5, .65, .8): V[f"one screw, 130 mm, tied at {f:.2f} of its depth"] = (L, full, 90, f * L, 1)
    return V

def draws(cl, N, seed=1):
    rng = np.random.default_rng(seed); return [draw(rng, cl) for _ in range(N)]

def summary(v, N=40):
    """best and range per soil. best = geometric mean of the middle values of both ways. low/high = 10 % of the lower, 90 % of the higher way"""
    L, wf, lean, zp, k = v; out = {}
    q = {}
    for cl in CLS:
        D = draws(cl, N); a = [k * way_a(so, L, wf, lean, zp, kw["rope_up"]) for so, kw in D]; b = [k * way_b(so, L, wf, lean, zp, kw["rope_up"]) for so, kw in D]
        q[cl] = (np.percentile(a, (10, 50, 90)), np.percentile(b, (10, 50, 90)))
    dry = [(q[CLS[0]][i] + q[CLS[1]][i]) / 2 for i in (0, 1)]
    for nm, (a, b) in zip(SOILS, [dry] + [q[c] for c in CLS[2:]]):
        if nm == "dry sand": lo = min(q[CLS[0]][0][0], q[CLS[0]][1][0]); hi = max(q[CLS[1]][0][2], q[CLS[1]][1][2])
        else: lo = min(a[0], b[0]); hi = max(a[2], b[2])
        out[nm] = dict(A=round(float(a[1]), 1), B=round(float(b[1]), 1), best=round(math.sqrt(a[1] * b[1]), 1), low=round(float(lo), 1), high=round(float(hi), 1))
    return out

def _job(nm): return nm, summary(variants()[nm])
if __name__ == "__main__":
    # check of way B against the closed Broms formula: sand, tied at the top: 0.5 Kp g D L^2
    so = dict(c=0., phi=30., g=16e3); L = .13; print("check B, sand, tied at top: %.1f N, Broms' own formula %.1f N" % (way_b(so, L, lambda s: .016, 90, 0, 0, 400), .5 * 3 * 16e3 * .016 * L * L))
    from multiprocessing import Pool
    with Pool() as p: res = dict(p.imap(_job, list(variants()), chunksize=1))
    json.dump(res, open(os.path.join(HERE, "hold.json"), "w"), indent=1)
    print(f"{'N: best (way A / way B)':44s}" + "".join(f"{s:>20s}" for s in SOILS))
    for nm, r in res.items(): print(f"{nm:44s}" + "".join(f"{r[s]['best']:7.0f} ({r[s]['A']:.0f}/{r[s]['B']:.0f})".rjust(20) for s in SOILS))
