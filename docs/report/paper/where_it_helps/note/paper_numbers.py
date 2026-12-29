"""Every calculated number of the paper, from the sum itself -> paper_numbers.json, .txt. CALCULATED FROM GUESSES.  python paper_numbers.py"""
import json, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+"/../target", HERE+"/../why_back"]; import third_set as Z; from target import *
HERE = os.path.dirname(os.path.abspath(__file__)); N = 40000; D = {}; SETS = (1, 2, 3); L = M["light launcher, cocked by hand"]; HIGH = (.55, .45, .35, .28, .22, .18, .14, .11, .08, .06)
def draw(c, kg=(5., 7., 10.), q=P, n=N): Z.use(c == 3); return Z.rovers(n, 1, q, kg) if c == 3 else rovers(n, 1, q, kg, c == 2)
def sat(w, k, sits, hold, rope, q=P, **o):
    """of 100 that need more than reversing: saved by a thrown anchor, 1 kg kit, winch 80 N"""
    a = SITS["B2"], HOLD["B2"]; SITS["B2"], HOLD["B2"] = sits, hold; x = play(w, q, "B2", (1., 1.), 80., rope, False, **o); SITS["B2"], HOLD["B2"] = a; return 100*x["anchor"][k].mean(), 100*(x[B1] | x[B2])[k].mean(), 100*x["would tip over"][k].mean()


for c in SETS:
    w = draw(c); k = more(w); x = play(w, P, **L); D[f"rev{c}"] = 100*x[B1].mean(); D[f"revalarm{c}"] = 100*(x[B1] | x[B2]).mean(); D[f"alarm{c}"] = 100*x[B2][k].mean(); D[f"dead{c}"] = 100*w["dead"].mean(); D[f"up{c}"] = 100*(w["b"] > 0).mean()
    for nm, m in (("today", "today"), ("hand", "light launcher, cocked by hand"), ("arm", "arm, sets every 4 m"), ("cam", "arm, camera chooses where"), ("person", "person lays it")): t = pc(play(w, P, **M[m])); D[f"{nm}{c}"] = good(t); D[f"{nm}_stay{c}"] = t.get("stays out, safe", 0.)
    for h in HIGH: a = sat(w, k, .9, 55., h); D[f"high{100*h:.0f}_{c}"] = a[0]; D[f"tip{100*h:.0f}_{c}"] = a[2]
    base = sat(w, k, .6, 55., .18)[0]; D[f"base{c}"] = base
    for nm, a in (("line55", (.6, 55., .55)), ("line8", (.6, 55., .08)), ("hold110", (.6, 110., .18)), ("hold27", (.6, 27.5, .18)), ("sits90", (.9, 55., .18)), ("sits15", (.15, 55., .18)), ("best", (.9, 55., .08)), ("strong55", (.6, 110., .55))): D[f"{nm}_{c}"] = sat(w, k, *a)[0]
    D[f"still_{c}"] = sat(w, k, .6, 55., .18, wheels=False)[0]; D[f"noalarm_{c}"] = sat(w, k, .6, 55., .18, alarm=False)[0]
    old = WHOLE["B2"], P["line"]; WHOLE["B2"], P["line"] = 1/.9, 1.; D[f"nobreak_{c}"] = sat(w, k, .6, 55., .18)[0]; WHOLE["B2"], P["line"] = old
    for kg in (5., 7., 10.):
        w1 = draw(c, (kg,)); k1 = more(w1)
        for h in (.55, .18, .08): D[f"kg{kg:.0f}_{100*h:.0f}_{c}"] = sat(w1, k1, .9, 55., h)[0]
    for u, d in (("up", 0.), ("down", 1.)): q = dict(P, down=d); w2 = draw(c, q=q); k2 = more(w2); D[f"line55{u}_{c}"] = sat(w2, k2, .9, 55., .55, q)[0]; D[f"line8{u}_{c}"] = sat(w2, k2, .9, 55., .08, q)[0]
    q = dict(P, tipping=1.); D[f"tipfull55_{c}"] = sat(w, k, .9, 55., .55, q)[0]; D[f"tipfull8_{c}"] = sat(w, k, .9, 55., .08, q)[0]
    for d in (.4, 1.):
        for kg in (5., 10.):
            v = draw(c, (kg,), n=20000); v["dead"][:] = False; S, F, T = chain.ground(v, np.full(20000, d)); D[f"roll{kg:.0f}_{d}_{c}"] = float(np.median(F)); D[f"turn{kg:.0f}_{d}_{c}"] = float(np.median(F-T)); D[f"block{kg:.0f}_{d}_{c}"] = float(np.median(S))
Z.use(False); D = {a: round(float(b), 3) for a, b in D.items()}; json.dump(D, open(HERE+"/paper_numbers.json", "w"), indent=0); open(HERE+"/paper_numbers.txt", "w").write("CALCULATED FROM GUESSES. _1 our guesses, _2 grain simulation, _3 third sum\n"+"\n".join(f"{a:18s} {b}" for a, b in D.items())+"\n")
for r in sorted({a[:-1] for a in D}): print(f"{r:14s}", *[D[r+str(c)] for c in SETS])
