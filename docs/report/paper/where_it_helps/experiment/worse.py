"""What if the day goes worse than planned? 8 tries for each case. SIMULATED.  python worse.py -> worse.txt"""
import os; from sizes import *
plans = []; r = np.random.default_rng(5); X = 1500; f = lambda v, i, w: f"{100*np.mean([q[i] == w for q in v]):4.0f}"
o = ["SIMULATED, chance in % that the experiment says 'holds' (height / wheels)", f"  {'':44s}"+"".join(f"{t:>26s}" for t in ("as planned (30 %)", "spread 50 %", "2 of 8 tries lost", "10 tries, spread 50 %"))]
for s, need in NEED.items():
    c = [[judge(play(need, n, r, spread=q), r) for _ in range(X)] for n, q in ((8, .3), (8, .5), (6, .3), (10, .5))]; o.append(f"  {s:44s}"+"".join(f"{f(v, 0, 'holds')+' /'+f(v, 1, 'holds'):>26s}" for v in c))
o.append("\nTHE FULL PLAN (15 tries each with the low line, 10 with the high one) and THE AFTERNOON (8, 8, 10): height / wheels, in %")
def plan(need, n, flat=False): a, b = play(need, n, r, flat=flat), play(need, 10, r, flat=flat); a["high", "turning"] = b["high", "turning"]; return judge(a, r)
for s, need, flat, w in [(s, q, False, "holds") for s, q in NEED.items()]+[("paper wrong in both: says WRONG", (1., 1.), True, "WRONG"), ("paper wrong in both: says holds", (1., 1.), True, "holds")]: v, u = ([plan(need, n, flat) for _ in range(X)] for n in (15, 8)); o.append(f"  {s:44s}{f(v, 0, w)} /{f(v, 1, w)}   {f(u, 0, w)} /{f(u, 1, w)}")
o.append("\nHeight does not matter, but every try has the same chance to tip by accident: says 'WRONG' / 'open' / wrongly 'holds', in %")
for p in (0, .05, .1, .2):
    v = [(verdict_height(int(a), 15, int(b), 10),) for a, b in np.c_[r.binomial(15, 1-p, 4000), r.binomial(10, 1-p, 4000)]]; u = [(verdict_height(int(a), 8, int(b), 10),) for a, b in np.c_[r.binomial(8, 1-p, 4000), r.binomial(10, 1-p, 4000)]]; plans.append(f"  tips by accident {100*p:3.0f} of 100:   full plan "+" /".join(f(v, 0, w) for w in ("WRONG", "open", "holds"))+"     afternoon "+" /".join(f(u, 0, w) for w in ("WRONG", "open", "holds")))
    row = []
    for n in (8, 12, 20): v = [(verdict_height(int(a), n, int(b), n),) for a, b in r.binomial(n, 1-p, (4000, 2))]; row.append(f"{n} tries "+" /".join(f(v, 0, w) for w in ("WRONG", "open", "holds")))
    o.append(f"  tips by accident {100*p:3.0f} of 100:   "+"     ".join(row))
o += [""]+plans; o = "\n".join(o); print(o); open(os.path.dirname(os.path.abspath(__file__))+"/worse.txt", "w").write(o+"\n")
