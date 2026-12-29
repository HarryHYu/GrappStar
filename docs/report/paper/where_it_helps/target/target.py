"""TARGET SHEET: how often must a thrown anchor sit, and what must it hold, to save 10, 20 or 30 of 100 rovers that need more than reversing? And: inching, held wheels, wheel speed.
CALCULATED FROM GUESSES with ../system/chain.py. Dry sand, alarm and reversing first, then ONE throw, rope 3 cm over the deck, wheels turning.  python target.py -> target.txt, target.csv"""
import os, sys, csv; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../system"); import chain; from chain import *
B1, B2 = "backs out, also without the alarm", "backs out because of the alarm"; HS = np.array([5, 8, 11, 14, 17, 20, 24, 28, 32, 36, 40, 45, 50, 55, 60, 70, 80, 100, 130, 170, 250, 400]); GOALS = ((10, .4), (10, .6), (10, .8), (20, .8), (20, .9), (30, .9), (30, .95))


def boost(w, add=0., mul=1.):
    """more push of the wheels: + a share of the weight, or x a factor"""
    v = dict(w)
    if "zg" in w: v["dT"] = w["dT"]+add; v["push"] = w["push"]*mul
    else: v["T"] = w["T"]*mul+add
    return v


def more(w): return ~play(w, P, "B2", (0, 0), 80., 3, False, anchor=False)[B1]
def save(w, k, kg, sits, hold, winch=200., q=P, **o):
    """of 100 that need more than reversing: (saved by the anchor, by the alarm and reversing)"""
    a = SITS["B2"], HOLD["B2"]; SITS["B2"], HOLD["B2"] = sits, hold; q = dict(q, corr=0.) if sits >= 1 else q; o = play(w, q, "B2", (kg, kg), winch, 3, False, **o); SITS["B2"], HOLD["B2"] = a; return 100*o["anchor"][k].mean(), 100*(o[B1] | o[B2])[k].mean()


def newton(w, k, kg, sits, goal, q=P):
    v = [save(w, k, kg, sits, h, q=q)[0] for h in HS]; i = next((i for i, x in enumerate(v) if x >= goal), None); return None if i is None else int(HS[0]) if i == 0 else int(round(HS[i-1]+(goal-v[i-1])*(HS[i]-HS[i-1])/(v[i]-v[i-1])))


def wheels(w, k, need):
    """anchor of today's guess (sits 60, 47 N, 1.1 kg, 80 N) on top of normal reversing, with another pull of the wheels: need(S, D, T)"""
    g0 = chain.ground; base = play(w, P, "B2", (1.1, 1.1), 80., 3, False); out = base[B1] | base[B2]; chain.ground = lambda a, d: (g0(a, d)[0], need(*g0(a, d)), 0*g0(a, d)[2]); z = play(w, P, "B2", (1.1, 1.1), 80., 3, False, back=False); chain.ground = g0; return 100*(z["anchor"] & ~out)[k].mean()


if __name__ == "__main__":
    n = 30000; o = [__doc__.split("\n")[1], "", "Newtons, middle value. Columns: "+", ".join(f"save {g} sits {100*p:.0f}" for g, p in GOALS)+" | most that a perfect anchor saves. '-' = no strength is enough"]; R = []; f = lambda x: "-" if x is None else str(x)
    for two in (False, True):
        for M_ in (5., 7., 10.):
            w = rovers(n, 3, P, (M_,), two); k = more(w)
            for kg in (.5, 1., 2.):
                if kg > M_/3: continue
                v = [newton(w, k, kg, p, g) for g, p in GOALS]; top = save(w, k, kg, 1., 1000)[0]; R.append([1+two, int(M_), kg]+[f(x) for x in v]+[round(top, 1)]); o.append(f"set {1+two}  {M_:3.0f} kg, kit {kg:3.1f} kg  "+"".join(f"{f(x):>6s}" for x in v)+f"  | {top:4.1f}")
    c = csv.writer(open(HERE+"/target.csv", "w", newline="")); c.writerow(["set", "rover_kg", "kit_kg"]+[f"save{g}_sits{100*p:.0f}_N" for g, p in GOALS]+["most_possible"]); c.writerows(R)
    o.append("\nONE GUESS CHANGED, 7 kg, kit 1 kg, save 20, sits 90, newtons: set 1 / set 2")
    for nm, ch in (("as written", {}), ("drag x 1.5", dict(drag_turning=1.5)), ("drag x 0.67", dict(drag_turning=2/3)), ("half of the tipping pull usable, not two thirds", dict(tipping=.5)), ("all of it", dict(tipping=1.)), ("blade whole 56 of 100, not 80", dict(whole=.63)), ("blade whole 88", dict(whole=.99)), ("all slopes up", dict(down=0.)), ("all down", dict(down=1.))):
        v = []
        for two in (False, True): q = dict(P, **ch); w = rovers(n, 3, q, (7.,), two); v.append(f(newton(w, ~play(w, q, "B2", (0, 0), 80., 3, False, anchor=False)[B1], 1., .9, 20, q)))
        o.append(f"  {nm:50s}{v[0]:>5s} / {v[1]}")
    o.append("\nINCHING (net pull + 0.08 or 0.10 of the weight, or push x 1.32 or 1.37; 400 kg vehicle, 2015). Of 100 that need more than reversing: alarm and reversing | anchor on top | both")
    for two in (False, True):
        w = rovers(40000, 1, P, two=two); k = more(w); a, r = save(w, k, 1.1, .6, 47, 80.); o.append(f"  set {1+two} rolling      {r:5.1f} | {a:5.1f} | {a+r:5.1f}")
        for nm, x in (("+ 0.10", (.10,)), ("+ 0.08", (.08,)), ("x 1.37", (0., 1.37)), ("x 1.32", (0., 1.32))): a, r = save(boost(w, *x), k, 1.1, .6, 47, 80.); o.append(f"  set {1+two} inch {nm}  {r:5.1f} | {a:5.1f} | {a+r:5.1f}")
        o.append(f"  set {1+two} the wheels WHILE the rope pulls, anchor adds: "+", ".join(f"{nm} {wheels(w, k, g):.1f}" for nm, g in (("all blocked", lambda S, D, T: S), ("hold 4 turn 2", lambda S, D, T: (D-T)/3+2*S/3), ("hold 2 turn 4", lambda S, D, T: 2*(D-T)/3+S/3), ("all rolling freely", lambda S, D, T: D), ("all turning slowly", lambda S, D, T: D-T))))
    open(HERE+"/target.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
