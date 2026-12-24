"""Two questions around the leg in front of the nose. 1. It stands on a stone or over a hole: what do the drills still get? 2. The whole dart, leg out, rope loose, on 5 grounds: how many of 100 reach 2 cm, how many go all the way in? Same sums as turning/expect.py. Run: python leg_cases.py > leg_cases.txt (about two minutes)"""
import os, sys, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../turning"), os.path.join(HERE, "../timeline")]
import numpy as np, more_push as M, sit, expect as E, turned as t, life, re, types
from scipy.spatial import ConvexHull
from multiprocessing import Pool
def on(step):
    """leg end stands on a stone (step > 0, mm) or over a hole (step < 0)"""
    M.reset(); M.leg_out(); far = sit.H2[:, 0] < -60; q = sit.H2.copy(); q[far, 1] -= step; sit.H2 = np.vstack([q, M.H0]); sit.H2 = sit.H2[ConvexHull(sit.H2).vertices]; r = sit.levers(sit.STOP, False); g = r["nose_up"]; h = sit.rot(sit.H2, g); k = sit.H2[h[:, 1].argmin()]
    N = sit.W - 2 * r["down"]; return r["along"] / .00981, -g, "leg" if k[0] < -60 else "nose", N * abs(33 - k[0]) / 1e3 * math.cos(math.radians(g)) if k[0] < -60 else 0
def legtable():
    M.reset(); M.leg_out(); T = life.table(0.); M.reset(); return T
def dart(a):
    g, sec, leg, sec_on = a; p = .001 if leg else 0; src = re.sub(r"p = 2\. if p == 2.*? else 1\.", f"p = {p}", open(t.__file__).read(), count=1); m = types.ModuleType("m"); m.__file__ = t.__file__; m.SL = False
    exec(compile(src, "m", "exec"), m.__dict__); m.POSE[p] = legtable() if leg else m.POSE[0.]; e = []
    for so, kind, c, k, mu, rng in E.draws(g, sec): P5 = E.prep(so, kind, sec, rng); e.append(m.one((E.tab(so, kind, sec, c, k), P5, mu, (float(sec_on), bool(leg))))[0][-1][1])
    e = np.array(e); return a, 100 * (e >= 20).mean(), 100 * (e >= 55).mean(), np.percentile(e, (10, 50, 90)).round()
if __name__ == "__main__":
    print("leg end on a stone (+) or over a hole (-), mm: push on each drill, tilt, what stands on the ground, leg motor N m")
    for s in (-30, -20, -10, -5, 0, 5, 10, 20, 30, 40): a, g, w, n = on(s); print(f"{s:4d} mm: {a:3.0f} g, tilt {g:5.1f}, {w}, {n:.2f}")
    M.reset(); J = [(g, s, l, d) for g in E.GROUND for s in (0, 1) for l in (0, 1) for d in (25, 90)]
    with Pool(maxtasksperchild=1) as p: R = {a[0]: a[1:] for a in p.map(dart, J, chunksize=1)}
    print("whole dart, rope loose: past 2 cm / all the way in, of 100 grounds; middle depth (10 to 90 %)")
    for a in J: r = R[a]; print(f"{a[0]:13s} {'second' if a[1] else 'first':7s} leg {'OUT ' if a[2] else 'back'} {a[3]} s: {r[0]:3.0f} / {r[1]:3.0f}   {r[2][1]:.0f} ({r[2][0]:.0f} to {r[2][2]:.0f}) mm")
