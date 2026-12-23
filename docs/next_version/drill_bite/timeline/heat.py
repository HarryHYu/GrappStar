"""Can two small gear motors in plastic turn slowly for 90 s? Two lumps for each motor: turning part and case. ALL HEAT NUMBERS GUESSED, nobody has opened or measured a motor. Run: python heat.py > heat.txt"""
import json, math, os
import numpy as np
TS, N0, IS = .156 * 7.4 / 8, 1., 700 * 7.4 / 8      # turning force at standstill N m, turns a second, mA the pair, all at 7.4 V
def run(plan, m=1.):
    """plan: list of (seconds, mA of the pair or a function of time); m: weight of the parts against my guess. Turning part 1.1 J/K, case with gears 3.2 J/K, 35 K/W between, 60 K/W to plastic and air"""
    a = b = A = B = 0.
    for secs, cur in plan:
        for k in range(int(secs / .1)):
            i = cur(k * .1) if callable(cur) else cur; x = min(1., i / IS); q = i / 2e3 * 7.4 - x * TS * 2 * math.pi * N0 * (1 - x) if i else 0.
            fl = (a - b) / 35; a += (q - fl) * .1 / 1.1 / m; b += (fl - b / 60) * .1 / 3.2 / m; A, B = max(A, a), max(B, b)
    return A, B
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "life.json")))["data"]; hot = max((d["hot"] for d in D.values()), key=lambda h: sum(x[1] ** 2 for x in h)); T, I = np.array(hot).T; f = lambda x: float(np.interp(x, T, I))
print("hottest K above the air, turning part / case;   in brackets: parts half as heavy as guessed")
def row(n, p): a, b = run(p); c, d = run(p, .5); print(f"  {n:58s} {a:4.0f} / {b:3.0f}   ({c:.0f} / {d:.0f})")
for n, i in (("turning free, 65 mA the pair", 65), ("a hard hole, 200 mA", 200), ("just under the program's stop, 435 mA", 435), ("standing still, 650 mA", 648)):
    for s in (25, 90): row(f"{n}, {s} s", [(s, i)])
row(f"hottest hole of the simulation, {T[-1]:.0f} s, mean {I.mean():.0f} mA", [(T[-1], f)])
row("just under the stop, 3 tries of 90 s, 60 s rest", [(90, 435), (60, 0)] * 3)
row("just under the stop, 3 tries of 45 s, 60 s rest", [(45, 435), (60, 0)] * 3)
row("standing still, 3 tries of 90 s, 60 s rest", [(90, 648), (60, 0)] * 3)
