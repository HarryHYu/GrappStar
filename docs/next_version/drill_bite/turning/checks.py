"""Three questions with the measured turning gain: the hand test (150 g, upright), the rope in dry sand, softer (wetter) ground, a smaller floor. Run: python checks.py > checks.txt (about a minute)"""
import sys, turned as t, life, numpy as np, math
from turned import *
def hand(a):
    """one drill, upright, constant push, turned by hand: depth after 40 and 90 turns"""
    g, sec, W_ = a; old = life.ANG.copy(); life.ANG[:] = 90.; t.ANG[:] = 90.; rng = np.random.default_rng(3); o = []
    for kind, tie in (((0, True), (0, False)) if sec else ((0, True), (0, False), (1, True), (1, False))):
        for so, _ in soils(g, rng_q=BOOKS[g], tie=tie, N=80 if sec else 40, seed=5):
            if sec: 
                so = dict(so)
                if tie: so["c"] = so["q"] / rng.uniform(25, 50)
                else: ph = R(so["phi"]); Nq = math.exp(math.pi * math.tan(ph)) * math.tan(math.pi / 4 + ph / 2) ** 2; q0 = so["c"] * (Nq - 1) / math.tan(ph) * rng.uniform(1.3, 2); so["zs"], so["qs"] = np.array([0., .1]), np.array([q0, q0 + so["g"] * .1 * Nq * 1.5])
            lu = lambda b: math.exp(rng.uniform(math.log(b[0]), math.log(b[1]))); F = tab(so, kind, sec, lu(C[g]), lu(K[g])); G = prep(so, kind, sec, rng)[2]; L = 0.; r = []
            for k in range(900):
                i = min(int(L), len(LG) - 2); w = L - i; ok = np.nonzero(F[i] * (1 - w) + F[i + 1] * w <= W_ + np.interp(L, LG, G))[0]; L = min(60.7, L + (.1 * math.pi / X[ok[0]] if len(ok) else 0)); r.append(L)
            o.append((r[399], r[899]))
    life.ANG[:] = old; return a, np.array(o)
def more(a):
    n, g, w, scale, floor, plan = a; s0 = t.soils
    def s1(*x, **k):
        for so, y in s0(*x, **k): so = dict(so); so["qs"] = np.array(so["qs"]) * scale; so["q"] *= scale; so["c"] *= scale; yield so, y
    t.soils = s1; c0 = t.C[g]; t.C[g] = floor or c0; t.CASE = {"x": plan}; O = t.job((g, w, None))[1]["x"]; t.soils = s0; t.C[g] = c0; e = np.array([o[0][-1][1] for o in O]); return a, np.median(e), 100 * (e >= 20).mean(), 100 * np.mean([o[2] for o in O])
if __name__ == "__main__":
    R90 = (90., True); J = [("softer soil, half as hard (wet)", g, w, .5, None, R90) for g in ("dug bed", "settled loam", "firm lawn") for w in ("first", "second")] + [("floor as in stiff clay, 0.11", g, w, 1., (.10, .12), R90) for g in ("dug bed", "settled loam") for w in ("first", "second")]
    with Pool() as p: a, b = p.map_async(hand, [(g, s, .150 * 9.81) for g in ("dug bed", "settled loam") for s in (False, True)], chunksize=1), p.map(more, J, chunksize=1)
    for (g, s, _), o in a.get(): print(f"hand test, 150 g upright, {g:13s} {'second' if s else 'first '} team: past 20 mm {100*(o[:,0]>=20).mean():.0f} % after 40 turns, {100*(o[:,1]>=20).mean():.0f} % after 90; middle depth {np.median(o[:,0]):.0f} and {np.median(o[:,1]):.0f} mm; 5 mm or more between them in {100*((o[:,1]-o[:,0])>=5).mean():.0f} %")
    for x, m, s, sl in b: print(f"{x[0]:34s} {x[1]:13s} {x[2]:7s} middle {m:3.0f} mm, past 20 mm {s:3.0f} %, slides {sl:.0f} %")
    # rope limited to 1 N in dry sand
    import types; src = open(t.__file__).read().replace("p = 2. if f(TILT, 0) - f(TILT, L) >= 5. else 1.", "p = 1."); m = types.ModuleType("m"); m.__file__ = t.__file__; exec(compile(src, t.__file__, "exec"), m.__dict__)
    for w in ("first", "second"): O = m.job(("dry sand", w, None))[1]["90 s, rope"]; e = np.array([o[0][-1][1] for o in O]); print(f"rope never over 1 N, dry sand {w}: middle {np.median(e):.0f} mm, past 20 mm {100*(e>=20).mean():.0f} %, slides {100*np.mean([o[2] for o in O]):.0f} %")
    # 2 N only when the tail has sunk 5 degrees AND then stood still (under 1 degree) for 5 s
    src = open(t.__file__).read().replace("p = 2. if f(TILT, 0) - f(TILT, L) >= 5. else 1.", "p = 2. if p == 2. or (f(TILT, 0) - f(TILT, L) >= 5. and len(tr) > 20 and f(TILT, tr[-20][1]) - f(TILT, L) < 1.) else 1."); m = types.ModuleType("m"); m.__file__ = t.__file__; exec(compile(src, t.__file__, "exec"), m.__dict__)
    for g in GROUND:
        for w in ("first", "second"): O = m.job((g, w, None))[1]["90 s, rope"]; e = np.array([o[0][-1][1] for o in O]); print(f"2 N only after 5 degrees and a 5 s stop, {g} {w}: middle {np.median(e):.0f} mm, past 20 mm {100*(e>=20).mean():.0f} %, fully in {100*(e>=55).mean():.0f} %, slides {100*np.mean([o[2] for o in O]):.0f} %")
