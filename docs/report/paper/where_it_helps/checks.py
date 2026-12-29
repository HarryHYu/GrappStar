"""Checks around helps.py. python checks.py [csv of second_program.py]  -> checks.txt. Calculated from guesses."""
import csv, math, os, sys, numpy as np; import helps as K
H = os.path.dirname(os.path.abspath(__file__)); o = []
if len(sys.argv) > 1:
    a = {(q["ground"], q["kg"], q["anchor_N"]): q for q in K.table(20000, 5)}; b = {(q["ground"], int(q["kg"]), int(q["anchor_N"])): q for q in csv.DictReader(open(sys.argv[1]))}; assert set(a) == set(b) and len(a) == 250
    o.append("TWO PROGRAMS, all 250 boxes, difference in points of 100: mean / largest"); [o.append(f"  {k:24s} {d.mean():+.2f} / {abs(d).max():.1f}") for k in ("wheels_only", "rope_only", "rope_and_wheels", "only_because_of_anchor") for d in [np.array([a[i][k]-float(b[i][k]) for i in a])]]
o.append("\nWHAT HAPPENS TO 100 STUCK ROVERS (rope and turning wheels), asked in this order: backs out alone | anchor set too heavy to carry | anchor does not sit | it would tip | anchor holds too little | FREE because of the anchor")
for g, kg, s in (("dry sand", 5, 40), ("dry sand", 5, 75), ("dry sand", 7, 75), ("dry sand", 10, 75), ("dry sand", 10, 200), ("dry sand", 15, 200), ("dry sand", 45, 1000), ("mud", 5, 40), ("mud", 10, 75), ("Moon dust", 10, 40), ("Moon dust", 10, 75), ("dry sand", 5, 6), ("dry sand", 30, 40)):
    r = np.random.default_rng([9, kg, s]); w = K.stuck(kg, g, 40000, r); _, t, F, B = K.pull(w, s); hold, tip, m, W = w["parts"]; left = ~w["own"]; row = [100*w["own"].mean()]; p = .85 if g == "dry sand" else .7
    for why in (F < 0, (w["usit"] >= p) & ~t, (tip < B), ~t): k = left & why; row.append(100*k.mean()); left &= ~k
    row.append(100*left.mean()); o.append(f"  {g:10s} {kg:3d} kg, {s:4d} N: "+" | ".join(f"{x:3.0f}" for x in row))
o.append("\nHOW FAR THE BEST BOXES MOVE when one guess is changed (all looks of helps.py but 'carries anything'): lowest, as written, highest")
for g, kg, s in (("dry sand", 5, 40), ("dry sand", 5, 75), ("dry sand", 7, 75), ("dry sand", 10, 75), ("dry sand", 15, 200), ("dry sand", 45, 1000), ("Moon dust", 10, 75)):
    v = {n: [q for q in K.box(kg, g, 8000, 3, **k) if q["anchor_N"] == s][0]["only_because_of_anchor"] for n, k in K.LOOKS if n != "carries anything"}; lo, hi = min(v, key=v.get), max(v, key=v.get); o.append(f"  {g:10s} {kg:3d} kg, {s:4d} N: {v[lo]:3.0f} ({lo}), {v['as written in INPUTS.md']:.0f}, {v[hi]:.0f} ({hi})")
o.append("\nTHE ONE REAL MACHINE: a 75 N set of a university team; its rover climbed 15 degrees alone and 17 with the anchor, then the ground at the anchor gave way (measured by others). Our sum says for such a rover, steepest slope with 75 N:")
for M in (5, 10, 20):
    x = -math.tan(math.radians(15)); f = lambda b: M*9.81*(math.sin(b)+x*math.cos(b))-75*(1-math.tan(b)/math.tan(math.radians(35))); lo, hi = math.radians(15), math.radians(34.9)
    for _ in range(60): mid = (lo+hi)/2; lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    o.append(f"  {M} kg: {math.degrees(lo):.0f} degrees")
o.append("\nNEEDED PULL as share of the weight, wheels turning, level part of the cases only, middle (5 to 95 of 100), motors alive")
for g in K.GROUND: w = K.stuck(10, g, 40000, np.random.default_rng(4), slope=0, dead=0.); o.append(f"  {g:12s} %.2f (%.2f to %.2f)" % (np.median(w["x"]), *np.percentile(w["x"], (5, 95))))
open(H+"/checks.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
