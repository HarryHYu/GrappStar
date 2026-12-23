"""8. A spade, the worm when the arms stop short, and what the garden tests should show"""
import json, numpy as np
from ranges import *
from drill_in import angle_for
from check_published import free_head
loam, sand, bed = S(5, 28, 18, .55, d=10), S(0, 34, 16, .55, d=12), S(2, 28, 13, .55, d=10)
print("fixed tooth 10 mm deep, 37 wide (cap: loam 8 N, bed 3.5, sand 0.2 N)")
for nm, so, cap in (("loam", loam, 8), ("bed", bed, 3.5), ("sand", sand, .2)):
    b = hold(so, pitch=5)["T"]; print(f"  {nm}: none {b:.1f}; under the tail {hold(so, pitch=5, spade=((.15, -.005), (-1, 0), cap))['T']:.1f}; on the leg, 80 mm ahead of the nose {hold(so, pitch=5, spade=((-.08, -.005), (-1, 0), cap))['T']:.1f} N")
print("arms stopped short (guard): turning moment of the soil on both arms, which the one deploy motor's worm then has to hold")
for L in (30, 41, 52):
    th = angle_for(L / 1e3)
    for nm, so in (("c 5", loam), ("c 8", S(8, 30, 17, .55, d=10)), ("c 12", S(12, 32, 17, .55, d=10))):
        r = hold(so, dict(DART, theta=th), 5, 6, full=True); arm = .10263 - L / 1e3 * .45
        F = r["front"] ; print(f"  {L} mm in ({th:.0f} deg), {nm}: pull {r['T']:.0f} N, moment {F*arm:.2f} N m = {F*arm/max(r['T'],.1)*1000:.0f} N mm per N of pull")
# only the spread of the soils with one formula. The prediction for the stick, with the doubt about the formula, is in stick.py
print("stick test: round stick 20 mm thick, 100 mm deep, pulled sideways at the ground; and the dart in the same soil")
rng = np.random.default_rng(5); q = {}
for cl in CL:
    a, b = [], []
    for _ in range(60):
        so, kw = draw(rng, cl); a.append(free_head(.1, .02, so["phi"], so["c"], so["g"], "hansen")); b.append(force(so, kw, DART, rng.uniform(0, 8)))
    a, b = np.array(a), np.array(b); P = lambda x: "/".join(f"{v:.0f}" for v in np.percentile(x, (10, 50, 90)))
    q[cl] = [P(a), P(b), P(100 * b / a)]; print(f"  {cl:22s} stick {P(a)} N, dart {P(b)} N, dart / stick {P(100*b/a)} %", flush=True)
json.dump(q, open("tests.json", "w"), indent=0)
