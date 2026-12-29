"""What each part gives, and which unknown moves the answer.  python parts.py -> parts.csv, unknowns.csv, parts.txt. Hours and grams: hours.json (guesses, see there)."""
import csv, json, os, sys, numpy as np
from chain import *
B = dict(M["light launcher, heavy nose"]); T0 = dict(M["today"]); HEAVY = (6.3, 6.3)
# name: what changes in today's machine alone; what is taken out of the best machine
PARTS = {"alarm": (dict(alarm=True), dict(alarm=False)), "back straight out": (dict(back=True), dict(back=False)), "alarm and back out": (dict(alarm=True, back=True), dict(alarm=False, back=False)), "wheels turn slowly in the pull": (dict(), dict(wheels=False)),
         "pull test and new tries": (dict(test=True), dict(test=False)), "blade with a heavy nose, not the dart": (dict(way="B2", mass=HEAVY), dict(way="dart")), "rope 3 cm over the deck, not 55 cm up": (dict(rope=3), dict(rope=.55)), "rope 5 cm over the GROUND": (dict(rope=.05), dict(rope=.05)),
         "launcher 0.7 kg, not 6 (weight only)": (dict(mass=(.8, 1.2)), dict(mass=HEAVY)), "winch 80 N, not 40": (dict(winch=80.), dict(winch=40.))}
LOWHIGH = {"alarm": (.4, .94, "how often the alarm comes in time"), "stop": ((0., 1.), (0., .3), "how deep it is when it stops after the alarm"), "back": ((.7, 1.3), (.4, .9), "drag of the own track going back"), "hold": (30., 75., "what the blade holds"), "drag_turning": (1.5, 2/3, "drag of a dug in rover with turning wheels"), "push": (.5, 1.3, "own push of the wheels"),
           "tipping": (.5, 1., "how much of the tipping pull may be used"), "dead": (.3, .05, "motors dead"), "line": (.7, 1., "line runs free"), "whole": (.7, 1., "blade stays whole"), "arm": (.6, 1., "arm works"), "there": (.6, 1., "anchor was set before this place"), "sits": (None, None, "how often one try sits: nose 0.35 to 0.90, arm 0.40 to 0.95")}
if __name__ == "__main__":
    n = 40000; w = rovers(n, 1, P); g = lambda m, q=P, ww=None: pc(play(w if ww is None else ww, q, **m)); hrs = json.load(open(H+"/hours.json")) if os.path.exists(H+"/hours.json") else {}; b, t = g(B), g(T0); o = [f"light launcher with heavy nose: out {good(b):.1f}, by the anchor {b['anchor']:.1f}. Today: {good(t):.1f}", "", f"{'part':44s}{'+ into today':>13s}{'- out of best':>15s}"]; rows = []
    for nm, (a, r) in PARTS.items():
        T_, B_ = dict(T0, **a), dict(B, **r); x = good(g(T_))-good(t); y = good(b)-good(g(B_)); 
        if nm.startswith("rope 5"): y = -y; nm += " (added to the best)"
        rows.append([nm, round(x, 1), round(y, 1)]); o.append(f"{nm:44s}{x:13.1f}{y:15.1f}")
    lo = dict(B, rope=.05); o.append(f"\nbest machine with the rope 5 cm over the ground: {good(g(lo)):.1f}; arm the same {good(g(dict(M['arm'], rope=.05))):.1f}; today with alarm, back out, heavy nose, low rope, test: {good(g(dict(T0, way='B2', mass=HEAVY, alarm=True, back=True, rope=3, test=True))):.1f}"); o.append("\nNO ANCHOR AT ALL, alarm and back out: "+f"{good(pc(play(w, P, 'B2', (0, 0), 80., 3, True, anchor=False))):.1f}")
    f = open(H+"/parts.csv", "w", newline=""); c = csv.writer(f); c.writerow(["part", "added_to_today", "taken_out_of_best"]); c.writerows(rows); f.close()
    o.append("\nUNKNOWNS, low / as written / high: out in all with the light launcher | with the arm | ranking arm minus launcher"); U = []
    A = M["arm"]; base = (good(b), good(g(A)))
    for k, (l, h, txt) in LOWHIGH.items():
        v = []
        for x in (l, h):
            if k == "sits":
                old = dict(SITS); SITS.update(dict(B2=.35, C=.40) if not v else dict(B2=.90, C=.95)); v.append((good(g(B)), good(g(A)))); SITS.update(old); continue
            q = dict(P, **{k: x}); ww = rovers(n, 1, q); v.append((good(g(B, q, ww)), good(g(A, q, ww))))
        U.append([txt, *[round(z, 1) for z in (v[0][0], base[0], v[1][0], v[0][1], base[1], v[1][1])]])
    U.sort(key=lambda u: -abs(u[3]-u[1])); [o.append(f"  {u[0]:62s}{u[1]:5.0f} /{u[2]:4.0f} /{u[3]:4.0f}  |{u[4]:5.0f} /{u[5]:4.0f} /{u[6]:4.0f}  |{u[4]-u[1]:+5.0f} /{u[5]-u[2]:+4.0f} /{u[6]-u[3]:+4.0f}") for u in U]
    f = open(H+"/unknowns.csv", "w", newline=""); c = csv.writer(f); c.writerow("unknown,launcher_low,launcher,launcher_high,arm_low,arm,arm_high".split(",")); c.writerows(U); f.close()
    o.append("\nBY WEIGHT, out in all / by the anchor: "); w1 = {kg: np.flatnonzero(w["kg"] == kg) for kg in (5., 7., 10.)}
    for nm, m in M.items(): o.append(f"  {nm:36s}"+"   ".join(f"{int(kg)} kg {good(x):.0f}/{x['anchor']:.0f}" for kg, i in w1.items() for x in [pc(play({a: v[i] for a, v in w.items()}, P, **m))]))
    open(H+"/parts.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
