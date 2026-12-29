"""What must the anchor and the winch do with the drag that others measured? Third set of ../why_back/third_set.py beside set 1 and 2. CALCULATED, NOT TESTED.  python target_now.py -> target_now.txt"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+"/../why_back"]; import third_set as Z; from target import *; from target import newton as _n
HERE = os.path.dirname(os.path.abspath(__file__)); n = 30000; o = ["CALCULATED FROM GUESSES. Newtons (middle hold) an anchor must have; one throw, kit 1 kg, rope 3 cm over the deck unless said; of 100 that need more than reversing", f"{'':34s}"+"".join(f"{f'save {g} sits {100*p:.0f}':>18s}" for g, p in ((10, .6), (10, .8), (20, .8), (20, .9)))+"   most possible | anchor of 55 N, sits 90, saves"]
CASE = [("set 1", 1, {}), ("set 2", 2, {}), ("third set", 3, {}), ("third, drag x 1.25", 3, dict(more=1.25)), ("third, drag x 0.8", 3, dict(more=.8)), ("third, push x 0.7", 3, dict(grip=.7)), ("third, push x 1.3", 3, dict(grip=1.3))]
def draw(c, kg, kw, m=n): Z.use(c == 3); return Z.rovers(m, 3, P, (kg,), **kw) if c == 3 else rovers(m, 3, P, (kg,), c == 2)
f = lambda x: "-" if x is None else str(x)
for kg in (5., 7., 10.):
    for nm, c, kw in CASE: w = draw(c, kg, kw); k = more(w); o.append(f"{kg:4.0f} kg {nm:26s}"+"".join(f"{f(newton(w, k, 1., p, g)):>18s}" for g, p in ((10, .6), (10, .8), (20, .8), (20, .9)))+f"   {save(w, k, 1., 1., 1000)[0]:5.1f} | {save(w, k, 1., .9, 55)[0]:5.1f}")
o.append("\nROPE, third set, 55 N, sits 90: the anchor saves with the rope at 55, 18, 8 cm over hard ground")
a = SITS["B2"], HOLD["B2"]; SITS["B2"], HOLD["B2"] = .9, 55.
for kg in (5., 7., 10.): w = draw(3, kg, {}); k = more(w); o.append(f"{kg:4.0f} kg  "+", ".join(f"{100*r:.0f} cm {100*play(w, P, 'B2', (1., 1.), 200., r, False)['anchor'][k].mean():.1f}" for r in (.55, .18, .08)))
o.append("\nWINCH: what the line must pull AT THE ROVER, rope at 8 cm. Saved by an anchor of 55 N, sits 90, if the winch gives at most 15, 20, 25, 30, 40, 55, 80, 120 N; and with an endless anchor")
for nm, c in (("set 1", 1), ("set 2", 2), ("third set", 3)):
    for kg in (5., 7., 10.):
        w = draw(c, kg, {}); k = more(w); r = []
        for h in (55., 1000.): HOLD["B2"] = h; r.append(" ".join(f"{100*play(w, P, 'B2', (1., 1.), x, .08, False)['anchor'][k].mean():5.1f}" for x in (15., 20., 25., 30., 40., 55., 80., 120.)))
        o.append(f"{kg:4.0f} kg {nm:10s} {r[0]}  | {r[1]}")
SITS["B2"], HOLD["B2"] = a; Z.use(True); o.append("\nALL SEVEN WAYS, third set, rovers out of 100"); w = Z.rovers(40000, 1, P); L = M["light launcher, cocked by hand"]; x = play(w, P, **L)
o.append(f"  just drive back {100*x[B1].mean():.1f}, alarm then back {100*(x[B1] | x[B2]).mean():.1f}, "+", ".join(f"{m} {good(pc(play(w, P, **M[m]))):.1f}" for m in ("today", "light launcher, cocked by hand", "arm, sets every 4 m", "person lays it")))
v = []
for g, add in ((1.32, 0), (1.37, 0), (1., .08), (1., .10)):
    y = dict(w); y["grip"] = w["grip"]*g+add/(.2+.25*(w["T"]-.09)/.26); z = play(y, P, **L); v.append(100*(x[B1] | z[B1] | z[B2]).mean())
o.append("  crawling wheels, push x 1.32, x 1.37, + 0.08, + 0.10: "+", ".join(f"{q:.1f}" for q in v)); Z.use(False)
open(HERE+"/target_now.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
