"""What would lift the chance that the dart's drills pass 2 cm in ordinary settled ground? Start: leg out in front, rope loose, 90 s (leg_cases.py, the first two sums: 9 and 21 in 100). Both teams' sums, the same soils in every line.
Changed one by one: end of the drill (shapes of ../bite.py), weight of the dart, hardness of the soil (water), a hole that is there already, steady push of a person along each drill.
Run: python what_makes_a_yes.py > what_makes_a_yes.txt (some minutes)"""
import os, sys, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../turning"), os.path.join(HERE, "../timeline")]
import numpy as np, leg_cases as Q, turned as t, life, expect as E
from turned import *
from bite import DES
from multiprocessing import Pool
END = {"printed": None, "TODAY": "a today", "THIN": "c thin core, thread from the tip", "LIPS": "d two cutting lips, open thread", "WIRE": "e steel wire, double corkscrew, 10 mm"}; D0 = life.D9
def shape(end, sec):
    if END[end] is None: return D0, math.pi / 4 * D0["c"] ** 2
    d = DES[END[end]]; core = math.pi / 4 * d["c"] ** 2
    if sec and d["cut"]: core = np.where(S > 0, 4.9 ** 2 * math.pi / 4, 0)
    if sec and d["wire"]: core = np.where(S < d["wl"], d["wire"], core)
    return d, core
def force(d, core, so, kind, sec, c, k, hole, printed):
    """push needed at each depth (row) and turning ratio (column); rules of turned.tab and turning/ends.py. hole = mm along the drill that are open already"""
    F = np.zeros((len(LG), len(X))); ta = thread_area(d)
    for i, L in enumerate(LG):
        m = S <= L
        if not m.any(): continue
        z = (L - S[m]) / 1e3 * math.sin(R(t.ANG[i])); q = np.where(L - S[m] < hole, 0, q_at(so, z) / 1e6); cm = np.maximum.accumulate(core[m]); dA = np.diff(np.concatenate([[0], cm]))
        if kind and not sec: dA = np.zeros_like(dA) if d["cut"] else np.where(cm <= 12.6, dA, 0)
        F[i] = ((q * dA)[:, None] * Rl(np.outer(d["c"][m] if printed else np.maximum(d["c"][m], 1), X), c, k)).sum(0)
        if not sec:
            F[i] += ((q * np.diff(np.concatenate([[0], np.maximum.accumulate(ta[m])])))[:, None] * Rl(np.outer(np.maximum(d["o"][m], 1), X), c, k)).sum(0)
            if d["cut"] and kind: F[i] += q[0] * (math.pi / 4 * d["cut"][0] ** 2 + d["cut"][1] * (4.9 - d["cut"][0]))
            if d["wire"]:
                lam = math.atan(PITCH * 1e3 / (2 * math.pi * d["wr"])); tau = so["rem"] * .8 * so["c"] + so["g"] * float(z.mean()) * math.tan(R(so["phi"])) * .6; F[i] += (q[0] * d["wire"] + tau * 6.3 * min(L, d["wl"]) / math.sin(lam) * 1e-6) * math.sin(lam)
    return F
def soft(so, h):
    so = dict(so)
    if h != 1:
        for k in ("c", "q", "qs"):
            if k in so: so[k] = np.asarray(so[k]) * h if k == "qs" else so[k] * h
    return so
def run(a):
    end, gram, hard, hole, hand, g, sec = a; d, core = shape(end, sec); life.D9 = d if END[end] is None else dict(d, o=np.where((S < d["wl"]) & (d["wire"] > 0), 2 * d["wr"] + 1, d["o"])); T = Q.legtable(); T[0] = T[0] * gram / 255 if not hand else np.full_like(T[0], hand * .00981); t.POSE[0.] = T; e = []
    for so, kind, c, k, mu, rng in E.draws(g, sec): so = soft(so, hard); P5 = prep(so, kind, sec, rng); e.append(t.one((force(d, core, so, kind, sec, c, k, hole, END[end] is None), P5, mu, (90., False)))[0][-1][1])
    e = np.array(e); return a, round(100 * (e >= 20).mean()), round(100 * (e >= 55).mean()), round(float(np.median(e)))
if __name__ == "__main__":
    B = ("printed", 255, 1., 0, 0); L = [("as it is, leg out", B)] + [(f"end {n}", (n, 255, 1., 0, 0)) for n in ("TODAY", "THIN", "LIPS", "WIRE")] + [(f"dart {w} g", ("printed", w, 1., 0, 0)) for w in (350, 500, 700, 1000, 1300, 1600, 2000, 2500)]
    L += [(f"soil {h} times as hard", ("printed", 255, h, 0, 0)) for h in (.7, .5, .35, .25)] + [(f"hole {h} mm deep at both points", ("printed", 255, 1., h, 0)) for h in (5, 10, 20)] + [(f"person, {p} g along each drill", ("printed", 255, 1., 0, p)) for p in (300, 500, 1000, 1500)]
    L += [("THIN, dart 500 g", ("THIN", 500, 1., 0, 0)), ("THIN, soil half as hard", ("THIN", 255, .5, 0, 0)), ("WIRE, soil half as hard", ("WIRE", 255, .5, 0, 0)), ("WIRE, dart 500 g", ("WIRE", 500, 1., 0, 0)), ("THIN, dart 500 g, soil half as hard", ("THIN", 500, .5, 0, 0))]
    J = [b + (g, s) for _, b in L for g in ("settled loam", "firm lawn") for s in (0, 1)]
    with Pool(maxtasksperchild=1) as p: res = {r[0]: r[1:] for r in p.imap_unordered(run, J, chunksize=1)}
    print("past 2 cm / all the way in, of 100 places, first and second sum (middle depth mm)")
    for n, b in L: print(f"{n:38s}" + " | ".join(f"{g}: " + "  ".join("{:3d} / {:3d} ({:2d})".format(*res[b + (g, s)]) for s in (0, 1)) for g in ("settled loam", "firm lawn")))
    print("\na hole made by the nose: energy of the landing against the hardness, body straight down, everything into the ground")
    import trimesh, sit; v = trimesh.load(sit.K + "nose.stl"); x0 = v.bounds[0][0]; Z = np.linspace(0, 40, 81); A = [0 if z == 0 else v.section([1, 0, 0], [x0 + z, 0, 0]).to_2D()[0].convex_hull.area if hasattr(v.section([1, 0, 0], [x0 + z, 0, 0]).to_2D()[0], "convex_hull") else np.nan for z in Z[:21]]; print("  nose area mm2 at 0 to 10 mm:", np.round(A[::2]))
