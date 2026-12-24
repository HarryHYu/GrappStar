"""The control for the second drill day: the same push WITHOUT turning.   python press_only.py > press_only.txt   (about 10 seconds)
Same soils as expect.py. Not turned: the core and the thread's edge must be pushed in with the full resistance, the thread pulls nothing. Rule tested: turning helps if the turned drill is at least D mm deeper in 5 of 5 pairs."""
import sys; sys.dont_write_bytecode = True
import expect as E, numpy as np, turned as t
from multiprocessing import Pool
def both(a):
    g, sec, gram, deg = a; E.life.ANG[:] = deg; t.ANG[:] = deg; o = []; push = gram * .00981
    for so, kind, c, k, mu, rng in E.draws(g, sec):
        F = t.tab(so, kind, sec, c, k); Gp = t.prep(so, kind, sec, rng)[2]; F0 = t.tab(so, kind, sec, 1., 0.)[:, 0]         # c = 1: nothing is taken off
        bad = np.nonzero(np.maximum.accumulate(F0) > push)[0]; P0 = float(t.LG[bad[0]]) if len(bad) else 60.7; L = 0.
        for n in range(400):
            i = min(int(L), len(t.LG) - 2); w = L - i; ok = np.nonzero(F[i] * (1 - w) + F[i + 1] * w <= push + np.interp(L, t.LG, Gp))[0]; L = min(60.7, L + (.1 * np.pi / t.X[ok[0]] if len(ok) else 0))
        o.append((max(L, P0), P0))
    return a, np.array(o)
if __name__ == "__main__":
    J = [(g, s, w, d) for g in ("settled loam", "dug bed") for w, d in ((150, 45), (150, 20), (300, 45), (1000, 45)) for s in (0, 1)]
    with Pool() as p: R = dict(p.imap_unordered(both, J))
    print("depth in mm, middle (8 of 10): turned 40 times | only pressed | turned is deeper by | at least 5 / 10 / 15 mm deeper in, of 100 soils")
    for a in J: o = R[a]; q = lambda v: "%2.0f (%.0f to %.0f)" % tuple(np.percentile(v, (50, 10, 90))); d = o[:, 0] - o[:, 1]; print(f"{a[0]:13s}{'AB'[a[1]]} {a[2]:4d} g {a[3]} deg | {q(o[:,0]):15s} | {q(o[:,1]):13s} | {q(d):15s} | "+" / ".join(f"{100*np.mean(d >= x):.0f}" for x in (5, 10, 15)))
    rng = np.random.default_rng(1); print("\nRULE, 5 pairs, ordinary ground, 150 g, 45 degrees. Each reading scatters by 25 % and 1.5 mm (a guess)")
    noise = lambda x: np.clip(x[:, None] * np.exp(.25 * rng.standard_normal((len(x), 5))) + 1.5 * rng.standard_normal((len(x), 5)), 0, 60.7)
    for s in (0, 1):
        o = np.repeat(R["settled loam", s, 150, 45], 200, 0); T, P0 = noise(o[:, 0]), noise(o[:, 1]); N0 = noise(o[:, 1]); 
        for D in (3, 5, 10):
            for k in (4, 5): print(f"  sum {'AB'[s]}: at least {D:2d} mm deeper in {k} of 5: says yes {100*np.mean(((T - P0) >= D).sum(1) >= k):3.0f} of 100 | if turning did NOTHING: {100*np.mean(((N0 - P0) >= D).sum(1) >= k):4.1f} | turning really brings under {D} mm: {100*np.mean(((T - P0) >= D).sum(1)[o[:,0]-o[:,1] < D] >= k) if (o[:,0]-o[:,1] < D).any() else 0:4.1f}")
