"""Attack on our own number "a hole 1 cm deep under both points gives 62 / 72 of 100". How wide, crumbs in it, does the point find it, and what can the dart's own motors scratch there?
Whole dart, leg out, rope loose, 90 s, same soils as what_makes_a_yes.py. That sum had two faults: the thread still pulled on soil that was no longer there, and "1 cm" was measured along the lying drill: only 5 mm straight down.
Run: python first_hole.py > first_hole.txt (some minutes)"""
import os, sys, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../turning"), os.path.join(HERE, "../timeline")]
import numpy as np, leg_cases as Q, turned as t, life, expect as E, sit, more_push as M
from turned import *
from what_makes_a_yes import soft
from multiprocessing import Pool
C9, O9 = life.D9["c"], life.D9["o"]; CORE, TA = math.pi / 4 * C9 ** 2, thread_area(life.D9)
def parts(so, kind, sec, c, k, G, hole, w, crumb):
    """push needed, pull of the thread. hole = mm along the drill, w = its width in mm, crumb = what loose soil in it still resists, share of the firm soil"""
    F = np.zeros((len(LG), len(X))); G = G.copy(); inside = np.clip((np.minimum(w, O9) - C9) / np.maximum(O9 - C9, .1), 0, 1)
    for i, L in enumerate(LG):
        m = S <= L
        if not m.any(): continue
        z = (L - S[m]) / 1e3 * math.sin(R(t.ANG[i])); q = q_at(so, z) / 1e6; op = L - S[m] < hole; dA = np.diff(np.concatenate([[0], np.maximum.accumulate(CORE[m])])); dE = np.diff(np.concatenate([[0], np.maximum.accumulate(TA[m])]))
        if kind and not sec: dA = np.where(np.maximum.accumulate(CORE[m]) <= 12.6, dA, 0)
        fc = np.where(op & (C9[m] < w), crumb, 1.); ft = np.where(op, 1 - (1 - crumb) * inside[m], 1.)
        F[i] = ((q * dA * fc)[:, None] * Rl(np.outer(C9[m], X), c, k)).sum(0)
        if not sec: F[i] += ((q * dE * ft)[:, None] * Rl(np.outer(np.maximum(O9[m], 1), X), c, k)).sum(0)
        tau = so["rem"] * .8 * so["c"] + so["g"] * z * math.tan(R(so["phi"])) * .6; a = tau * O9[m]; G[i] *= (a * ft).sum() / max(a.sum(), 1e-9)
    return F, G
def run(a):
    hole, w, crumb, mode, g, sec = a; e = []
    if mode == "dart": T = Q.legtable(); t.POSE[0.] = T
    else: life.ANG[:] = mode[1]; t.ANG[:] = mode[1]
    for so, kind, c, k, mu, rng in E.draws(g, sec):
        P5 = list(prep(so, kind, sec, rng)); F, P5[2] = parts(so, kind, sec, c, k, P5[2], hole, w, crumb)
        if mode == "dart": e.append(t.one((F, P5, mu, (90., False)))[0][-1][1])
        else:                                                              # one drill in the hand, 40 turns; mode = (grams, lean)
            L = 0.
            for n in range(400): i = min(int(L), len(LG) - 2); y = L - i; ok = np.nonzero(F[i] * (1 - y) + F[i + 1] * y <= mode[0] * .00981 + np.interp(L, LG, P5[2]))[0]; L = min(60.7, L + (.1 * math.pi / X[ok[0]] if len(ok) else 0))
            e.append(L)
    return a, np.array(e)
def pressed(a):
    """mm along the drill that a point goes in by push alone, not turning"""
    gram, g, sec = a; T = Q.legtable(); o = []
    for so, kind, c, k, mu, rng in E.draws(g, sec): F = parts(so, kind, sec, 1., 1., np.zeros(len(LG)), 0, 1, 1.)[0][:, 0]; bad = np.nonzero(F > gram * .00981)[0]; j = bad[0] if len(bad) else len(LG) - 1; o.append(0 if j == 0 else j - 1 + (gram * .00981 - F[j - 1]) / (F[j] - F[j - 1]))
    return a, np.percentile(o, (10, 50, 90)).round(1).tolist()
def places():
    """where the points stand on the ground while the arms go down; x = distance behind the place that the nose stands on"""
    M.reset(); r = []
    for th in (18, 20, 25, 30, 35, 40, 45, sit.STOP):
        q = sit.levers(th, False)
        if q: r.append((th, q["tip_from_support"], q["down"] / .00981))
    return r
if __name__ == "__main__":
    GR = ("settled loam", "firm lawn"); W = [(0, 1, 1.)] + [(h, w, c) for h in (5, 10, 20) for w, c in ((20, 0.), (7, 0.), (4, 0.))] + [(h, 7, c) for h in (10, 20) for c in (.1, .3, .6)]; HAND = ((150, 45), (150, 20), (50, 20)); HW = [(0, 1, 1.), (10, 7, 0.), (10, 7, .3), (20, 7, 0.)]
    J = [x + ("dart", g, s) for x in W for g in GR for s in (0, 1)] + [x + (m, "settled loam", s) for x in HW for m in HAND for s in (0, 1)]
    with Pool(maxtasksperchild=1) as p: res = dict(p.imap_unordered(run, J, chunksize=1)); pr = dict(p.map(pressed, [(m, g, s) for m in (26, 47, 150) for g in GR for s in (0, 1)]))
    f = lambda e: f"{100*(e>=20).mean():3.0f}"; first = {}
    print("1. The dart: past 2 cm of 100, first / second sum. Hole measured ALONG the drill, which lies at 29 degrees: 10 mm along = 5 mm straight down")
    for x in W: print(f"  hole {x[0]:2d} mm, {x[1]:2d} mm wide, crumbs resist {x[2]:.1f}: " + " | ".join(g + " " + " / ".join(f(res[x + ("dart", g, s)]) for s in (0, 1)) + "  in " + " / ".join(f"{100*(res[x+('dart',g,s)]>=55).mean():2.0f}" for s in (0, 1)) for g in GR))
    print("2. One drill in the hand, settled soil, 40 turns, pencil hole 7 mm made in the direction of the drill")
    for m in HAND:
        for x in HW: print(f"  {m[0]} g, {m[1]} deg, hole {x[0]:2d} mm crumbs {x[2]:.1f}: past 2 cm " + " / ".join(f(res[x + (m, 'settled loam', s)]) for s in (0, 1)) + "  middle depth " + " / ".join(f"{np.median(res[x+(m,'settled loam',s)]):.0f}" for s in (0, 1)) + " mm; deeper than without a hole by " + " / ".join("{:.0f} ({:.0f} to {:.0f})".format(*np.percentile(res[x + (m, 'settled loam', s)] - res[HW[0] + (m, 'settled loam', s)], (50, 10, 90))) for s in (0, 1)) + " mm; 5 mm or more deeper in " + " / ".join(f"{100*((res[x+(m,'settled loam',s)]-res[HW[0]+(m,'settled loam',s)])>=5).mean():.0f}" for s in (0, 1)))
    print("3. Points on the ground while the arms go down (nose stands still):"); P = places()
    for th, x, n in P: print(f"  arms {th:5.1f} deg: points {x:.0f} mm behind the nose's place, {n:.0f} g on each, straight down")
    print(f"  way of the points on the ground: {max(q[1] for q in P) - P[-1][1]:.0f} mm; between the two points 46 mm, each can be pushed 4 mm to the side by hand (rehearsal)")
    print("4. Pressed only, not turned: mm along the drill, middle (10 to 90 %)")
    for a, v in pr.items(): print(f"  {a[0]:3d} g {a[1]:12s} {'second' if a[2] else 'first'}: {v[1]} ({v[0]} to {v[2]})")
