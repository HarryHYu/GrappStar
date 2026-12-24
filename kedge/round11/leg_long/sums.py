"""Side push on the leg, foot in soft ground, leg out in front while the drills push.  Reads runs/*.json (leg_sim.mjs).  All CALCULATED or simulated on hard flat ground, nothing tried.  python sums.py -> sums.txt"""
import json, os, math, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); o = []; say = lambda t="": (print(t), o.append(t)); L = lambda n: json.load(open(f"{H}/runs/{n}.json"))["res"]
FOOT = (("bar", "straight bar, as in all runs so far"), ("barlong", "the same, twice as long"), ("arch", "real curved foot"), ("archlong", "real curved foot, twice as long")); RING, PIECE = 13.9/.305, .38; LEV = .123
say("1  GETTING UP: 60 landings on loam and 60 on dry sand each, same throws for all four feet"); SIDE = 0
for f, t in FOOT:
    a, b = L(f"land_{f}_loam"), L(f"land_{f}_sand"); q = [x["ff"]["righting"] for x in a+b if "righting" in x["ff"]]; SIDE = max(SIDE, max(e["S"] for e in q))
    say(f"  {t:38s} up {sum(x['up'] for x in a)} of {len(a)} and {sum(x['up'] for x in b)} of {len(b)}; time, middle {np.median([x['t'] for x in a+b]):.1f} s, longest {max(x['t'] for x in a+b):.0f} s; leg used in {sum(e['N'] > .3 for e in q)}; most at the foot: down {max(e['N'] for e in q):.1f} N, sideways {max(e['S'] for e in q):.1f} N; leg motor {max(e['M'] for e in q):.2f} N m")
F = SIDE; pr = F*123/19; m = .16*pr*4.3; ring = m/(3.4*2.55**2/6); blade = F*110/31; tq = .105*RING
say(f"\n2  SIDE PUSH while it gets up, {F:.1f} N at the foot (the rubbing taken fully sideways, so rather too much), hand sums:")
say(f"  the two rings share it as a pair, one pulled and one pushed along the leg with {pr:.0f} N: {ring:.1f} MPa between the layers (leg on its back). The motor's full push adds {tq:.1f}: together {ring+tq:.1f} of 12")
say(f"  the long thin part, 8.5 wide, bends sideways: about {blade:.0f} MPa ALONG the layers, 80 allowed. It feels it most, {80/blade:.0f} times safe, whichever way the leg is printed")
say(f"  the small six-sided piece feels nothing of it (it only carries turning); the side plate rubs on the body with {F:.1f} N")
say("\n3  FOOT IN SOFT GROUND: how deep the round foot sinks under 0.66 N (rope slack), length 4.35 / 8.7")
for n, q in (("settled soil, lawn 100 kPa", 100), ("dug bed 20 kPa", 20), ("very loose 5 kPa", 5)):
    r = []
    for l in (4.35, 8.7): c = .66/(q*1e-3)/l; r.append(f"{c*c/8/21:.2f} mm" if c < 34 else "sinks in fully")
    say(f"  {n:28s}{r[0]} / {r[1]}")
say("  the end of the foot stays 92 mm in front of the nose either way, so the push on the drills does not change (47 g alone, 87 g with 1 N)")
say("\n4  LEG OUT IN FRONT, ARMS DOWN: turning force at the leg, both sides together, N m (the piece lets go at 0.76 with even sides, 0.54 with 70 % on one)")
for f, t in FOOT[2:]:
    for pin, g in (("false", "points slide on the ground"), ("true", "points hold in the ground")):
        for k, nm in (("reel_{}_{}_1", "winch 6.5 cm/s, 1 s"), ("reel_{}_{}_4", "winch 6.5 cm/s, 4 s"), ("front_{}_{}", "pull never eases (worst)")):
            R = L(k.format(f, pin)); say(f"  {t:32s}{g:28s}{nm:26s}"+"  ".join(f"{x['T']} N: {max(x['ff'][s]['M'] for s in ('legout', 'rope1', 'mistake', 'slack')):.2f}{' nose '+str(round(x['x']['mistake']['top'])) if x['x']['mistake']['top'] > 5 else ''}" for x in R if x["T"] < 8))
x1 = max(x["ff"][s]["M"] for f in ("arch", "archlong", "bar", "barlong") for p in ("false", "true") for x in L(f"front_{f}_{p}") for s in ("legout", "rope1"))
say(f"  at 1 N: most {x1:.2f} N m (while the leg swings out). With 70 % on one side the piece is {PIECE/(.7*x1):.0f} times safe, the ring sees {.7*x1*RING:.1f} MPa of 12: {12/(.7*x1*RING):.1f} times safe")
say(f"  at 5 N, winch at its real speed, nose lifted and dropped: 0.60 N m, 70 % on one side: piece {PIECE/(.7*.6):.1f} times, ring {.7*.6*RING:.0f} MPa: over 12, bad layers would break")
xt, xl, xe = 50+106.6*math.cos(math.radians(49.75)), -92., 160.; sh = (xe-xt)/(xe-xl)
say(f"\n5  LEG STILL OUT WHEN THE TAIL TOUCHES DOWN: then the drills screw the dart onto the foot and the tail. The foot carries {100*sh:.0f} % of the drills' pull.")
for nm, lim in (("ring, bad layers of 12 MPa", 12/RING), ("small piece", PIECE)): say(f"  {nm}: reached (70 % on one side) at {lim/.7/LEV:.1f} N on the foot = {lim/.7/LEV/sh/2:.0f} N of pull at each drill; a drill can pull about 34 N (calculated in calc37)")
say("  before the tail touches, only the dart's weight loads the leg. So the leg must be folded back before the tail is down.")
open(H+"/sums.txt", "w").write("\n".join(o)+"\n")
