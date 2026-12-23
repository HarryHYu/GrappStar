#!/usr/bin/env python3
"""Is one 5 kg spring scale fine enough for all three anchors? A game of chance with the best guesses from predict.json. Nothing here was measured.

    python3 docs/classpack/sums/scale.py

Every pull = best guess x a chance factor for the soil (ASSUMED: 25 % spread from spot to spot), read to the nearest half mark.
Then the middle one of 5 pulls, for the stick and for the other anchor. How often does the anchor that really holds more also win on paper?
The same with a perfect scale shows what the soil alone does. Marks: a 5 kg tube scale has one every 100 g, a 2 kg one every 40 g
(one maker's list, seen in a search result), a 10 kg one every 200 g (assumed, twice the 5 kg one)."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(H, "predict.json"))); g = np.random.default_rng(1); N, SPREAD = 200000, .25
SCALES = {"perfect scale": (99, 0), "2 kg, marks 40 g": (2, .04), "5 kg, marks 100 g": (5, .1), "10 kg, marks 200 g": (10, .2)}


def middle(best, top, mark):
    x = best * np.exp(g.normal(0, SPREAD, (N, 5)))
    if mark: x = np.round(x / (mark / 2)) * mark / 2
    return np.median(np.minimum(x, top), 1)


for soil in ("dug bed", "damp sand"):
    kg = {k: P[soil][k]["best"] / 9.81 for k in ("stick, 5 cm", "screw, 5 cm", "plough, 5 cm")}; hi = P[soil]["plough, 5 cm"]["high"] / 9.81
    print(f"{soil}: " + ", ".join(f"{k.split(',')[0]} {v:.2f} kg" for k, v in kg.items()) + f", plough at most {hi:.1f} kg")
    for n, (top, mark) in SCALES.items():
        s = middle(kg["stick, 5 cm"], top, mark); o = [f"half a mark is {100 * mark / 2 / kg['stick, 5 cm']:2.0f} % of the stick"]
        for k in ("screw, 5 cm", "plough, 5 cm"):
            v = middle(kg[k], top, mark); o.append(f"{k.split(',')[0]} wins {100 * (v > s).mean():3.0f} %, draw {100 * (v == s).mean():2.0f} %")
        print(f"   {n:20s}" + "   ".join(o) + ("" if top >= hi else "   the best plough goes over its end"))
