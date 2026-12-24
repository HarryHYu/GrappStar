"""Everything the other papers quote, in one place: the dart with a fixed pull, and one drill in the hand. Both sums (first / second team), measured turning gain, 5 soils. Writes expect.json. Run: python expect.py > expect.txt (about a minute)"""
import sys, turned as t, life, numpy as np, math, json, os, types, re
from turned import *
HERE = os.path.dirname(os.path.abspath(t.__file__)); TURNS = (10, 20, 40, 90); PULLS = (0, 1, 2, 3)
def draws(g, sec, N1=40, N2=80):
    """the same soils as turned.py, with kind of core, stickiness, turning gain"""
    rng = np.random.default_rng(11)
    for kind, tie in (((0, True), (0, False)) if sec else ((0, True), (0, False), (1, True), (1, False))):
        for so, _ in soils(g, rng_q=BOOKS[g], tie=tie, N=N2 if sec else N1, seed=5):
            if sec:
                so = dict(so)
                if tie: so["c"] = so["q"] / rng.uniform(25, 50) if "sand" not in g else so["c"]
                elif g != "firm lawn" and g != "dry sand": ph = R(so["phi"]); Nq = math.exp(math.pi * math.tan(ph)) * math.tan(math.pi / 4 + ph / 2) ** 2; k_ = rng.uniform(1.3, 2); q0 = so["c"] * (Nq - 1) / math.tan(ph) * k_; so["zs"], so["qs"] = np.array([0., .1]), np.array([q0, q0 + so["g"] * .1 * Nq * 1.5])
            lu = lambda b: math.exp(rng.uniform(math.log(b[0]), math.log(b[1]))); yield so, kind, lu(C[g]), lu(K[g]), rng.uniform(.4, .8), rng
def hand(a):
    """one drill in the hand: deg to the ground, constant push in g along it. mm along the drill after 10, 20, 40, 90 turns"""
    _, g, sec, gram, deg, *way = a; sg = -1 if way else 1      # "wrong": turned the wrong way, the thread pushes out as hard as it would pull in
    life.ANG[:] = deg; t.ANG[:] = deg; o = []
    for so, kind, c, k, mu, rng in draws(g, sec):
        F = tab(so, kind, sec, c, k); G = prep(so, kind, sec, rng)[2]; L = 0.; r = []
        for n in range(900):
            i = min(int(L), len(LG) - 2); w = L - i; ok = np.nonzero(F[i] * (1 - w) + F[i + 1] * w <= gram * .00981 + sg * np.interp(L, LG, G))[0]; L = min(60.7, L + (.1 * math.pi / X[ok[0]] if len(ok) else 0)); r.append(L)
        o.append([r[n * 10 - 1] for n in TURNS])
    o = np.array(o); return a, dict(d40=o[:, 2].tolist(), q=np.percentile(o, (10, 50, 90), axis=0).round(1).tolist(), past20=(100 * (o >= 20).mean(0)).round().tolist(), under10=(100 * (o < 10).mean(0)).round().tolist(), more5=float(100 * (o[:, 3] - o[:, 2] >= 5).mean()))
def dart(a):
    _, g, sec, pull, slide = a; src = re.sub(r"p = 2\. if p == 2.*? else 1\.", f"p = {pull}.", open(t.__file__).read(), count=1).replace("slid = slid or p >", "slid = slid or SL and p >"); m = types.ModuleType("m"); m.__file__ = t.__file__; exec(compile(src, t.__file__, "exec"), m.__dict__); m.SL = slide
    if pull == 3: m.POSE[3.] = life.table(3.)
    e, s, need = [], [], []
    for so, kind, c, k, mu, rng in draws(g, sec):
        P5 = prep(so, kind, sec, rng); F = tab(so, kind, sec, c, k); tr, why, sl, _ = m.one((F, P5, mu, (90., pull > 0))); e.append(tr[-1][1]); s.append(sl); j = int(np.argmin(abs(X - math.pi * 4.5))); need.append(max(0, (F[1:21, j] - P5[2][1:21]).max()))
    e = np.array(e); return a, dict(past20=float(100 * (e >= 20).mean()), full=float(100 * (e >= 55).mean()), slid=float(100 * np.mean(s)), mm=np.percentile(e, (10, 50, 90)).round(1).tolist(), need=np.percentile(need, (10, 50, 90)).round(2).tolist())
def run(a): return (hand if a[0] == "hand" else dart)(a)
if __name__ == "__main__":
    J = [("dart", g, s, p, sl) for g in GROUND for s in (0, 1) for p in PULLS for sl in (True, False)] + [("hand", g, s, w, d) for g in GROUND for s in (0, 1) for w, d in ((150, 45), (300, 45), (1000, 45), (150, 20), (150, 90), (300, 90), (1000, 90))] + [("hand", g, s, 150, 45, "wrong") for g in GROUND for s in (0, 1)]
    with Pool(maxtasksperchild=1) as p: res = dict(p.imap_unordered(run, J, chunksize=1))
    deeper = {}      # of the gardens with a yes (past 20 mm in 40 turns): in how many the right way gets 10 mm deeper than the wrong way
    for g in GROUND:
        for s in (0, 1): x, y = np.array(res["hand", g, s, 150, 45].pop("d40")), np.array(res["hand", g, s, 150, 45, "wrong"].pop("d40")); yes = x >= 20; res["hand", g, s, 150, 45, "wrong"]["deeper"] = round(100 * float(((x - y)[yes] >= 10).mean())); print(g, "second" if s else "first", "right way 10 mm deeper than wrong way, of the gardens with a yes:", res["hand", g, s, 150, 45, "wrong"]["deeper"], "%")
    for v in res.values(): v.pop("d40", None)
    out = {"|".join(map(str, (a[0], a[1], "second" if a[2] else "first", *a[3:]))): v for a, v in res.items()}; json.dump(out, open(HERE + "/expect.json", "w"), sort_keys=True)
    for a in J:
        v = res[a]; w = "second" if a[2] else "first"
        if a[0] == "dart": print(f"dart {a[1]:13s}{w:7s} pull {a[3]} N {'may slide' if a[4] else 'no slide '} past 20 mm {v['past20']:3.0f} %, in {v['full']:3.0f} %, slides {v['slid']:3.0f} %, mm {v['mm']}, push needed for 20 mm in 90 s {v['need']} N")
        else: print(f"hand {a[1]:13s}{w:7s} {a[3]:4d} g {a[4]} deg{' WRONG WAY' if len(a) > 5 else ''} after {TURNS}: middle {v['q'][1]}, low {v['q'][0]}, high {v['q'][2]}, past 20 mm {v['past20']} %, under 10 mm {v['under10']} %, 5 mm more from 40 to 90: {v['more5']:.0f} %")
