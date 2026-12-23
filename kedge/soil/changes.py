"""5. What each change is worth: the same 60 random soils for every design, middle value of the pull (N) and the gain over today's dart."""
import json, sys, numpy as np
from ranges import *
import ranges
def D(**k): d = dict(DART); d.update(k); return d
L = [("today", D(), {}),
 ("drill angle 55 deg (now 49.75)", D(theta=55), {}), ("drill angle 60 deg", D(theta=60), {}), ("drill angle 70 deg", D(theta=70), {}),
 ("drills 10 mm longer", D(tip=112.63), {}), ("drills 20 mm longer", D(tip=122.63), {}), ("drills 7 mm longer (all that fits folded)", D(tip=109.63), {}),
 ("thread 20 wide (now 16)", D(w=.020), {}), ("thread 24 wide", D(w=.024), {}),
 ("rope 8 mm above ground (now 18)", D(rope=(160, 8)), {}), ("rope 3 mm above ground", D(rope=(160, 3)), {}),
 ("tail edge 20 mm further back", D(tail=176), {}), ("tail edge 40 mm further back", D(tail=196), {}),
 ("dart 100 g heavier (at its middle)", D(m=.3551), {}), ("drills 80 mm apart (now 46)", D(gap=.080), {}),
 ("60 deg and rope at 8", D(theta=60, rope=(160, 8)), {}), ("60 deg, 20 wide, rope at 8", D(theta=60, w=.02, rope=(160, 8)), {}),
 ("rope pulls 15 deg up (rover 1 m away)", D(), dict(rope_up=15)), ("rope pulls 2 deg up (long line)", D(), dict(rope_up=2))]
def med(cl, d, over, n=40, seed=3):
    rng = np.random.default_rng(seed); o = []
    for _ in range(n):
        so, kw = draw(rng, cl); kw.update(over); o.append(force(so, kw, d, rng.uniform(0, 8)))
    return float(np.median(o))
if __name__ == "__main__":
    out = {}; base = {}
    for nm, d, ov in L:
        r = {cl: med(cl, d, ov) for cl in ("dry firm sand", "dug loose bed", "settled moist loam")}
        if nm == "today": base = r
        out[nm] = {k: [round(v, 1), round(100 * (v / base[k] - 1))] for k, v in r.items()}; print(f"{nm:44s}", "  ".join(f"{v[0]:5.1f} N {v[1]:+4d} %" for v in out[nm].values()), flush=True)
    json.dump(out, open("changes.json", "w"), indent=0)
