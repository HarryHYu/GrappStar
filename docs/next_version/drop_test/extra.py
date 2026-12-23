"""Checks and side questions for hammer.py. python extra.py   (seconds)"""
import json, math, numpy as np, hammer as h
S = h.shapes(); out = {}
g = "settled soil, 1.0 MPa"; D = h.soils(g)
print("lean and hold, settled soil, 60 mm in the ground, N (middle of wedge and Broms). 0 = upright, + = tail leans to the rover")
for n in ("spike 10 mm", "spike 10 mm, small barbs", "blade 26 x 4.4 mm"):
    r = {a: float(np.median([math.sqrt(h.way_a(so, .06, S[n]["w"], 90 + a, S[n]["rub"]) * h.way_b(so, .06, S[n]["w"], 90 + a, S[n]["rub"])) for q, so, kw in D])) for a in (-30, -15, 0, 15, 30, 45)}; out[n] = r; print("  %-28s" % n, {k: round(v) for k, v in r.items()})
print("does it stay standing at 45 degrees? weight 2.5 N acts 70 mm above the ground on the spike's axis; push it can take there (Broms), middle soil")
for g in h.GROUND:
    so = [x[1] for x in h.soils(g)]; L = .064; v = []
    for s in so:
        z = (np.arange(40) + .5) / 40 * L; K = math.tan(h.R(45 + s["phi"] / 2)) ** 2; p = (3 * K * s["g"] * z * .707 + np.minimum(3 + .5 * z / .01, 9) * s["c"]) * .01 * L / 40; v.append(min(float((p * abs(z - x)).sum() / (.07 + x)) for x in np.linspace(.2 * L, L, 40)))
    out["stand " + g] = float(np.median(v)); print("  %-24s %.1f N against %.1f N" % (g, np.median(v), .255 * 9.81 * .707))
print("against tests by others")
h.LEN = .4; s = dict(S["spike 10 mm"]); a = [h.depth("dry sand", .5, s, .5 * 9.81 * x, .5) for x in (1.5, 2.5, 3.7)]
print("  printed dart with a wooden spike dropped into sand from 1.5 / 2.5 / 3.7 m: measured 110 to 160 mm at 1.5 m; 3.7 m gave about 1.3 to 1.8 times that. Our sum: %.2f times" % (a[2] / a[0])); out["ratio"] = a[2] / a[0]
print("  hammer probe in a pasture, same soil with 20 / 40 / 60 cm drops: measured 3.62 / 3.72 / 3.84 J a cm, so speed hardly counts. Our speed effect: 1 / %.3f / %.3f" % tuple((1 + .12 * math.log10(math.sqrt(2 * 9.81 * x) / .02)) / (1 + .12 * math.log10(math.sqrt(2 * 9.81 * .2) / .02)) for x in (.4, .6)))
print("  the same probe: 3.7 J a cm on a 20.3 mm cone = %.2f MPa of energy per volume, a normal hardness for grassland" % (372 / (math.pi * .01015 ** 2) / 1e6))
print("stone after 3 mm of way: %.0f N on average. PLA spike 10 mm squashes at about %.0f N (50 MPa)" % (6.63 / .003, 50 * 82.8))
json.dump(out, open(h.HERE + "/extra.json", "w"), indent=1)
