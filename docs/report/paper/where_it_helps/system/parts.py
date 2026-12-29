"""What each part gives, and which unknown moves the answer.  python parts.py -> parts.csv, unknowns.csv, parts.txt. Hours and grams: hours.json (guesses, see there)."""
import csv, json, os, sys, numpy as np
from chain import *
B = dict(M["light launcher, cocks itself"]); T0 = dict(M["today"]); HEAVY = (6.5, 6.5)
# name: what changes in today's machine alone; what is taken out of the best machine
PARTS = {"alarm": (dict(alarm=True), dict(alarm=False)), "back straight out": (dict(back=True), dict(back=False)), "alarm and back out": (dict(alarm=True, back=True), dict(alarm=False, back=False)), "wheels turn slowly in the pull": (dict(), dict(wheels=False)),
         "pull test and new tries": (dict(test=True), dict(test=False)), "blade with a heavy nose, not the dart": (dict(way="B2", mass=HEAVY), dict(way="dart")), "rope 3 cm over the deck, not 55 cm up": (dict(rope=3), dict(rope=.55)), "rope at a third of the wheelbase": (dict(rope="third"), dict(rope="third")),
         "launcher 0.85 kg, not 6 (weight only)": (dict(mass=LIGHT), dict(mass=HEAVY)), "winch 80 N, not 40": (dict(winch=80.), dict(winch=40.))}
LOWHIGH = {"alarm": (.35, .9, "how often the alarm comes in time"), "stop": ((.2, 1.), (0., .6), "how deep it is when it stops after the alarm"), "back": ((.7, 1.3), (.4, .9), "drag of the own track going back"), "hold": (.6, 1.5, "what the blade holds (30 or 75 N, not 50)"), "drag_turning": (1.5, 2/3, "drag of a dug in rover with turning wheels"), "push": (.5, 1.3, "own push of the wheels"),
           "tipping": (.5, 1., "how much of the tipping pull may be used"), "dead": (.3, .05, "motors dead"), "line": (.7, 1., "line runs free"), "whole": (.7, 1.1, "blade stays whole"), "again": (0., 1., "2nd and 3rd throw work"), "throw": (2.4, 4.6, "throw, 2.4 or 4.6 m"), "arm": (.6, 1., "arm works"), "there": (.35/.9, 1.1, "anchor was set before this place"), "down": (0., 1., "all uphill / all downhill"), "sits": (None, None, "how often one try sits: nose 0.35 to 0.80, arm 0.30 to 0.85")}
KITS = {"light launcher that cocks itself, with all": "light launcher, cocks itself", "light launcher cocked by hand, one throw, no test": "light launcher, cocked by hand", "bought arm, sets every 4 m, with all": "arm, sets every 4 m", "bought arm, camera chooses where, with all": "arm, camera chooses where", "lever, sets every 4 m, with all": "lever, sets every 4 m"}


def one(two, n, hrs, o):
    w = rovers(n, 1, P, two=two); g = lambda m, q=P, ww=None: pc(play(w if ww is None else ww, q, **m)); A = M["arm, sets every 4 m"]; b, t = g(B), g(T0); none = good(pc(play(w, P, "B2", (0, 0), 80., 3, True, anchor=False))); nm2 = f"SET {1+two}"; rows = []
    o.append(f"\n===== {nm2}. Out of 100: light launcher that cocks itself {good(b):.1f} (anchor {b['anchor']:.1f}), arm {good(g(A)):.1f}, today {good(t):.1f}, no anchor at all but alarm and back out {none:.1f}\n{'part':64s}{'into today':>12s}{'out of best':>12s}{'per 100 g':>11s}{'per hour (range)':>22s}")
    for nm, (a, r) in [(k, v) for k, v in PARTS.items()]+[(k, (None, None)) for k in KITS]:
        if nm in KITS: x, y = None, good(g(M[KITS[nm]]))-none
        else:
            x = good(g(dict(T0, **a)))-good(t); y = good(b)-good(g(dict(B, **r))); y = -y if nm.startswith("rope at") else y
        l, m, h, gr, pr = hrs[nm]; e100 = 100*y/gr if gr > 0 else None; rows.append([1+two, nm, None if x is None else round(x, 1), round(y, 1), gr, None if e100 is None else round(e100, 1), m, round(y/m, 2), round(y/h, 2), round(y/l, 2)])
        o.append(f"{nm:64s}{'' if x is None else format(x, '.1f'):>12s}{y:12.1f}{('no weight' if gr == 0 else 'saves weight') if e100 is None else format(e100, '.1f'):>11s}{y/m:9.2f} ({y/h:.2f} to {y/l:.2f})")
    lo = dict(B, rope="third"); o.append(f"rope at a third of the wheelbase: light launcher {good(g(lo)):.1f}, arm {good(g(dict(A, rope="third"))):.1f}, person {good(g(dict(M['person lays it'], rope="third"))):.1f}. Today's launcher with alarm, back out, heavy nose, low rope, test: {good(g(dict(T0, way='B2', mass=HEAVY, alarm=True, back=True, rope=3, test=True))):.1f}")
    for nm, m in (("light launcher", B), ("arm", A)):
        x = play(w, P, **dict(m, test=False)); y = play(w, P, **m); z = play(w, P, **dict(m, test="hard")); bad = lambda t: 100*(t["pull too weak"].mean()+t["anchor does not sit"].mean())/max(1e-9, t["pull too weak"].mean()+t["anchor does not sit"].mean()+t["anchor"].mean()); o.append(f"  {nm}: pulls that fail because the anchor gives way, of 100 pulls that neither tip nor break: no test {bad(x):.0f}, 5 N per kg {bad(y):.0f}, hard test {bad(z):.0f}")
    U = []; base = (good(b), good(g(A)))
    for k, (l, h, txt) in LOWHIGH.items():
        v = []
        for x in (l, h):
            if k == "sits":
                old = dict(SITS); SITS.update(dict(B2=.35, C=.30) if not v else dict(B2=.80, C=.85)); v.append((good(g(B)), good(g(A)))); SITS.update(old); continue
            q = dict(P, **{k: x}); ww = rovers(n, 1, q, two=two); v.append((good(g(B, q, ww)), good(g(A, q, ww))))
        U.append([1+two, txt, *[round(z, 1) for z in (v[0][0], base[0], v[1][0], v[0][1], base[1], v[1][1])]])
    U.sort(key=lambda u: -abs(u[4]-u[2])-abs(u[7]-u[5])); o.append("UNKNOWNS, low / as written / high: light launcher | arm"); [o.append(f"  {u[1]:64s}{u[2]:5.0f} /{u[3]:4.0f} /{u[4]:4.0f}  |{u[5]:5.0f} /{u[6]:4.0f} /{u[7]:4.0f}") for u in U]
    o.append("BY WEIGHT, out in all / by the anchor: "); w1 = {kg: np.flatnonzero(w["kg"] == kg) for kg in (5., 7., 10.)}
    for nm, m in M.items(): o.append(f"  {nm:36s}"+"   ".join(f"{int(kg)} kg {good(x):.0f}/{x['anchor']:.0f}" for kg, i in w1.items() for x in [pc(play({a: v[i] for a, v in w.items()}, P, **m))]))
    return rows, U


if __name__ == "__main__":
    hrs = json.load(open(H+"/hours.json")); o = ["CALCULATED FROM GUESSES (set 1) OR FROM A ROUGH GRAIN SIMULATION (set 2). Hours and grams are guesses too (hours.json). 'Per 100 g' and 'per hour' use the column 'out of best'."]; rows, U = [], []
    for two in (False, True): a, b_ = one(two, 40000, hrs, o); rows += a; U += b_
    f = open(H+"/parts.csv", "w", newline=""); c = csv.writer(f); c.writerow("set,part,added_to_today,taken_out_of_best,grams,per_100_g,hours,per_hour,per_hour_low,per_hour_high".split(",")); c.writerows(rows); f.close()
    f = open(H+"/unknowns.csv", "w", newline=""); c = csv.writer(f); c.writerow("set,unknown,launcher_low,launcher,launcher_high,arm_low,arm,arm_high".split(",")); c.writerows(U); f.close()
    open(H+"/parts.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
