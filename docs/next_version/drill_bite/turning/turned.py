"""How deep in 90 s, with the turning gain that others MEASURED instead of our three guesses. Uses the clockwork of ../timeline/life.py (pose, motors, 25 or 90 s, rope plan).
Force left over when a tip turns:  R(u) = c + (1 - c) / (1 + k u),  u = speed of the core's own surface / speed downwards (as in the tests; life.py used the outer edge of the thread, 2 to 4 times more).
c, k: bands read from measurements.py. Drawn at random for each soil, even on a log scale. Run: python turned.py > turned.txt (about a minute)"""
import sys, os, json, math; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../timeline"))
import numpy as np, life
from life import *
HERE = os.path.dirname(os.path.abspath(__file__))
GROUND = ("dry sand", "damp sand", "dug bed", "settled loam", "firm lawn")
C = {"dry sand": (.08, .23), "damp sand": (.08, .35), "dug bed": (.13, .5), "settled loam": (.13, .5), "firm lawn": (.13, .7)}      # floor; damp and hard dry soil: nobody measured, so wider upwards: GUESSED
K = {"dry sand": (.17, .63), "damp sand": (.17, .63), "dug bed": (.3, 1.1), "settled loam": (.3, 1.1), "firm lawn": (.3, 1.1)}
X = np.geomspace(math.pi / 12, 3e3, 90)                                          # pi x turns per mm; times the diameter in mm = u
def Rl(u, c, k): return c + (1 - c) / (1 + k * u)
def tab(so, kind, sec, c, k):
    """push that core and thread edge need, for each depth (row) and each X (column)"""
    core = math.pi / 4 * D9["c"] ** 2; ta = thread_area(D9); F = np.zeros((len(LG), len(X)))
    for i, L in enumerate(LG):
        m = S <= L
        if not m.any(): continue
        z = (L - S[m]) / 1e3 * math.sin(R(ANG[i])); q = q_at(so, z) / 1e6; cm = np.maximum.accumulate(core[m]); dA = np.diff(np.concatenate([[0], cm])); dE = np.diff(np.concatenate([[0], np.maximum.accumulate(ta[m])]))
        if kind and not sec: dA = np.where(cm <= 12.6, dA, 0)
        F[i] = ((q * dA)[:, None] * Rl(np.outer(D9["c"][m], X), c, k)).sum(0)
        if not sec: F[i] += ((q * dE)[:, None] * Rl(np.outer(np.maximum(D9["o"][m], 1), X), c, k)).sum(0)
    return F
def one(a):
    F, (Fc, Fe, G, T, H), mu, (tend, rope) = a; f = lambda A, x: float(np.interp(x, LG, A)); L = 0.; t = T_TOUCH; p = 0.; low = 0; slid = False; tr = [(0., 0., IFREE)]; why = "time is up"; E = 0.; hold = None
    while t < T_DOWN + tend:
        if rope and t >= 4.: p = 2. if p == 2. or (f(TILT, 0) - f(TILT, L) >= 5. and len(tr) > 20 and f(TILT, tr[-20][1]) - f(TILT, L) < 1.) else 1.      # 1 N; 2 N when the tail has sunk 5 degrees and then stood still for 5 s
        slid = slid or p > (mu * W + 2 * f(H, L)) / (math.cos(R(8)) + mu * math.sin(R(8))); pe = 0. if slid else p
        have = f(POSE[pe][0], L) + f(G, L); i = min(int(L), len(LG) - 2); w = L - i; row = F[i] * (1 - w) + F[i + 1] * w; tq = f(T, L); n = N0 * max(0, 1 - tq / TS); ok = np.nonzero(row <= have)[0]
        v = 0. if not len(ok) else math.pi * n / X[ok[0]]; push = row[ok[0]] if len(ok) else have; tt = tq + max(0, push) * PITCH / 2 / math.pi
        I = (IFREE + (ISTALL - IFREE) * min(1, tt / TS)) * VOLT / 8; E += I / 1e3 * VOLT * DT / 3600
        if tt > GUARD * TS: why = "turning force"; break
        L = min(LEND, L + v * DT * 1e3 / 1e3 * 1); t += DT; tr.append((t, L, I)); low = low + DT if f(TILT, L) < 5 else 0
        if (low >= .5 and t >= T_DOWN + 5) or L >= LEND: why = "in"; break
    return tr, why, slid, E
CASE = {"25 s, slack": (25., False), "90 s, slack": (90., False), "90 s, rope": (90., True)}
def job(a):
    g, who, fix = a; rng = np.random.default_rng(11); out = {k: [] for k in CASE}; sec = who == "second"
    for kind, tie in (((0, True), (0, False)) if sec else ((0, True), (0, False), (1, True), (1, False))):
        for so, _ in soils(g, rng_q=BOOKS[g], tie=tie, N=80 if sec else 40, seed=5):
            if sec:
                so = dict(so)
                if tie: so["c"] = so["q"] / rng.uniform(25, 50) if "sand" not in g else so["c"]
                elif g != "firm lawn" and g != "dry sand": ph = R(so["phi"]); Nq = math.exp(math.pi * math.tan(ph)) * math.tan(math.pi / 4 + ph / 2) ** 2; k_ = rng.uniform(1.3, 2); q0 = so["c"] * (Nq - 1) / math.tan(ph) * k_; so["zs"], so["qs"] = np.array([0., .1]), np.array([q0, q0 + so["g"] * .1 * Nq * 1.5])
            lu = lambda b: math.exp(rng.uniform(math.log(b[0]), math.log(b[1]))); c, k = lu(C[g]), lu(K[g])
            if fix is not None: c = C[g][fix]; k = K[g][1 - fix]
            P5 = prep(so, kind, sec, rng); F = tab(so, kind, sec, c, k); mu = rng.uniform(.4, .8)
            for n, cs in CASE.items(): out[n].append(one((F, P5, mu, cs)))
    return a, out
if __name__ == "__main__":
    J = {}
    with Pool() as p: res = dict(p.imap_unordered(job, [(g, w, f) for g in GROUND for w in ("first", "second") for f in (None, 0, 1)], chunksize=1))
    print("depth in mm: middle (10 to 90 %) | past 20 mm | fully in | stopped by turning force | slides.   Turning gain drawn from the measured band; [middle depth with its best end / worst end]")
    for g in GROUND:
        print("==", g, "c", C[g], "k", K[g])
        for w in ("first", "second"):
            for n in CASE:
                O = res[g, w, None][n]; e = np.array([o[0][-1][1] for o in O]); q = np.percentile(e, (10, 50, 90)); b = [float(np.median([o[0][-1][1] for o in res[g, w, f][n]])) for f in (0, 1)]; d = dict(q=q.tolist(), ends=b, past20=float((e >= 20).mean()), full=float((e >= 55).mean()), guard=float(np.mean([o[1] == "turning force" for o in O])), slid=float(np.mean([o[2] for o in O]))); J[f"{g}|{w}|{n}"] = d
                print(f"  {w:7s}{n:12s} {q[1]:3.0f} ({q[0]:.0f} to {q[2]:.0f}) | {100*d['past20']:3.0f} % | {100*d['full']:3.0f} % | {100*d['guard']:3.0f} % | {100*d['slid']:3.0f} %   [{b[0]:.0f} / {b[1]:.0f}]")
    json.dump(J, open(os.path.join(HERE, "turned.json"), "w"))
    # the same runs second by second, for the picture of ../timeline (fig.py)
    old = json.load(open(os.path.join(HERE, "../timeline/life.json"))); tg = np.arange(0, 95, .5); M = dict(t=tg.tolist(), hold=old["hold"], data={})
    for g in ("dug bed", "settled loam", "damp sand"):
        Ls, v = old["hold"][g]; mid = [x[1] for x in v]
        for w in ("first", "second"):
            for n in CASE:
                O = res[g, w, None][n]; col = lambda k, **a: np.array([np.interp(tg, [x[0] for x in o[0]], [x[k] for x in o[0]], **a) for o in O]); D = col(1); on = np.array([o[0][-1][0] for o in O]); I = np.nanpercentile(np.where(tg[None] <= on[:, None], col(2), np.nan), (10, 50, 90), axis=0); q = np.percentile(D, (10, 50, 90), axis=0); e = D[:, -1]
                M["data"][f"{g}|{w}|{n}"] = dict(q=q.round(1).tolist(), I=np.nan_to_num(I).round().tolist(), on=float(np.median(on)), E=[1000 * float(np.median([o[3] for o in O])), 1000 * float(max(o[3] for o in O))], past20=float((e >= 20).mean()), full=float((e >= 55).mean()), slid=float(np.mean([o[2] for o in O])), guard=float(np.mean([o[1] == "turning force" for o in O])), hold=[float(np.mean(np.interp(e, Ls, mid, left=0) >= F)) for F in (10, 20, 38)])
    json.dump(M, open(os.path.join(HERE, "../timeline/measured.json"), "w"))
