"""What makes the thick stick and the long screw hold more surely, with things that are there already?   python free_tricks.py > free_tricks.txt      (writes free_tricks.json, under a minute)   CALCULATED, nothing of ours has been pulled
Holds: the project's own rule (kedge/soil/stick.py, predict.py). New here: two pieces one behind the other on one cord, with group factors measured by others on slender piles; the chance to hold a planned number.
MEASURED BY OTHERS
  PAIR   two 18 mm tubes one behind the other in dense dry sand, France 1998, in a Utah road report (UT-03.03, 2003, printed pages 2-20 and 2-22): the back one gets 0.52 / 0.82 / 0.93 of a lone one at 2 / 4 / 6 thicknesses, the front one is like a lone one
  ROWS   the design curves of the same report, from its own full-size groups in clay, said there to fit sand too: front 0.26 ln(s/d) + 0.5, second 0.52 ln(s/d), never over 1
  LEAN   hold against upright, stick 14 or 15 degrees out of upright, read off Fig. 12 of a Korean paper (2017) with the values of a 1999 centrifuge paper beside it, slender piles in sand
  ANGLE  steel stakes 1 m long, straight in, seven sites, cord 60 degrees up against 45 degrees up, in pounds (tent rental association, 2025)
GUESSED: SHARE (the two never pull at their best at the same moment), FORM (error of the formula, from the 20 shafts in stick.py: 0.8 to 1.4)"""
import json, math, os, numpy as np, predict as P, howmany as H
from soil import wedge
ST, Q, G = P.ST, P.Q, 9.81; D = .025; KINDS = list(P.SOILS); PIECES = dict(thick_stick="thick stick", long_screw="long screw")
LEAN = dict(to_the_pull=(1.38, 1.13, 1.52, 1.22), away=(.86, .95, .70, .86)); ANGLE = [(1992, 2514), (448, 692), (1476, 2396), (332, 698), (576, 1056), (1014, 1356), (134, 688)]
SHARE, FORM, OWN = .85, .17, H.scatter()


def rows(s): x = math.log(s / D); return min(1, .26 * x + .5), min(1, max(0, .52 * x))
def pair(s): return 1., float(np.interp(s / D, (0, 2, 4, 6, 8), (0, .52, .82, .93, 1)))
def group(s): return min(sum(rows(s)), sum(pair(s)))                            # the worse of the two sources


def mid(k, n="thick_stick", L=.08, e=P.E, dead=0., m=80):
    """hold in kg in the middle soil, project's best rule. dead: so many metres at the top hold nothing"""
    o = Q.outline(n); w = lambda z: 1e-9 if z < dead else 2e-3 * o(z * 1e3 + 80 - L * 1e3); return ST.BEST.get(k, 1) * float(np.median([P.balance(L, w, s, "hansen", 40, e)[0] for s in ST.soils(k, m)])) / G


def many(k, n, s=None, N=4000, seed=5):
    """N holds in kg: other soil, other formula error (the same for both pieces), other luck (each piece its own). s: distance of a second piece"""
    r = np.random.default_rng(seed); o = Q.outline("thick_stick"); w = lambda z: 2e-3 * o(z * 1e3); base = np.array([P.balance(.08, w, q, "hansen", 24)[0] for q in ST.soils(k, 200)]) * ST.BEST.get(k, 1) / G
    a = r.choice(base, N) * np.exp(FORM * r.standard_normal(N)); core = mid(k, "middle_stick") / mid(k); a = a * r.uniform(core, 1, N) if n == "long_screw" else a
    one, two = (a * np.exp(OWN * r.standard_normal(N)) for _ in (1, 2))
    if s is None: return one
    f, b = min((rows(s), pair(s)), key=sum); return SHARE * (f * one + b * two)


if __name__ == "__main__":
    J = {"own_scatter": OWN}
    print("1. TWO ONE BEHIND THE OTHER, both 25 mm thick, 8 cm deep. Together against one, before the loss for uneven sharing (x %.2f, guessed)" % SHARE)
    for s in (.05, .10, .15, .20, .25): J[f"group_{s*100:.0f}cm"] = dict(rows=sum(rows(s)), pair=sum(pair(s)), counts=SHARE * group(s)); print(f"   {s*100:2.0f} cm apart = {s/D:4.1f} thicknesses: Utah curves {sum(rows(s)):.2f}, French pair {sum(pair(s)):.2f}, we count {SHARE*group(s):.2f}")
    r = [wedge(.08, D, 90, p, p / 2, c, g)[2] * 100 for k in KINDS for c, p, g in ST.soils(k, 30)]; J["wedge_cm"] = [min(r), float(np.median(r)), max(r)]; print(f"   the soil that one piece 8 cm deep lifts in front of it reaches {min(r):.0f} to {max(r):.0f} cm, middle {np.median(r):.0f} (wedge sum)")
    print("\n2. HOW SURE, in kg. 'planned' = the best guess for one. 90 = the number that is held in 90 of 100 grounds of that kind. 25 cm apart")
    for n, a in PIECES.items():
        for k in KINDS:
            one, two = many(k, n), many(k, n, .25); plan = float(np.median(many(k, "thick_stick"))); q = lambda v: float(np.percentile(v, 10)); J[f"{n}_{k}"] = dict(one=q(one), two=q(two), plan=plan, one_holds=100 * float(np.mean(one >= plan)), two_holds=100 * float(np.mean(two >= plan)))
            print(f"   {a:12s} {P.SOILS[k]:13s} one: 90 = {q(one):5.2f}, holds the planned {plan:5.2f} in {100*np.mean(one >= plan):3.0f} of 100 | two: 90 = {q(two):5.2f}, holds it in {100*np.mean(two >= plan):3.0f}")
    print("\n   a steel tent peg 6 mm thick behind the thick stick adds (its own best guess / the stick's)"); J["peg"] = {k: P.tent_peg(k)["best"] / G / mid(k) for k in KINDS}; print("   " + ", ".join(f"{P.SOILS[k]} {100*v:.0f} %" for k, v in J["peg"].items()))
    print("\n3. DEPTH AND CORD, thick stick, hold against the plan (8 cm deep, cord 5 mm up)"); J["set"] = {}
    for a, q in (("1 cm not driven home (7 cm deep, cord 15 mm up)", dict(L=.07, e=.015)), ("2 cm not driven home (6 cm deep, cord 25 mm up)", dict(L=.06, e=.025)), ("cord slipped 2 cm up", dict(e=.025)), ("cord right at the ground", dict(e=0.)), ("top 2 cm are loose crumbs that hold nothing", dict(dead=.02))):
        v = [100 * mid(k, **q) / mid(k) for k in KINDS]; J["set"][a] = [min(v), max(v)]; print(f"   {a:50s} {min(v):3.0f} to {max(v):3.0f} %")
    print("\n4. LEANING, 15 degrees, measured by others: head to the pull %.2f to %.2f, head away from it %.2f to %.2f" % (min(LEAN["to_the_pull"]), max(LEAN["to_the_pull"]), min(LEAN["away"]), max(LEAN["away"])))
    f = lambda a, q: wedge(.056, D, a, q[1], q[1] / 2, q[0], q[2])[0]; s = [x for k in KINDS for x in ST.soils(k, 30)]; J["lean_sum"] = {str(b): float(np.median([f(90 + b, q) / f(90, q) for q in s])) for b in (-15, -5, 5, 15)}; print("   our wedge sum has the same direction, and more: " + ", ".join(f"{b} deg {v:.2f}" for b, v in J["lean_sum"].items()) + "   (+ = head to the pull)")
    v = [100 * (1 - a / b) for a, b in ANGLE]; J["angle_loss"] = [min(v), float(np.median(v)), max(v)]; print(f"\n5. CORD STEEPER, 60 instead of 45 degrees up, measured by others: {min(v):.0f} to {max(v):.0f} % lost, middle {np.median(v):.0f}")
    print("\n6. GROUND, thick stick, best guess in kg: " + ", ".join(f"{P.SOILS[k]} {mid(k):.1f}" for k in KINDS)); J["ground"] = {k: mid(k) for k in KINDS}
    json.dump(J, open(os.path.join(P.HERE, "free_tricks.json"), "w"), indent=1)
