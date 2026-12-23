"""4. Ranges: 400 random soils per class (values from the sources listed in SOIL_CHECK.md), nose-up angle 0 to 10 deg, rope 3 to 8 deg up,
drill smooth to rough, depth 30 to 46 mm (46.3 = fully in). Prints 10 / 50 / 90 percent values, and the same for the changed designs (same soils)."""
import json, sys, numpy as np
from dart_hold import *
CL = {  # cohesion kPa, friction deg, unit weight kN/m3
 "dry loose sand": ((0, 0), (30, 34), (14.5, 15.8)), "dry firm sand": ((0, .3), (35, 40), (15.8, 17)), "damp sand": ((.5, 2), (32, 38), (16, 18)),
 "dug loose bed": ((1, 3), (25, 31), (11, 14)), "settled moist loam": ((3, 8), (27, 33), (14, 18)), "firm or rooted lawn": ((8, 18), (28, 35), (15, 18))}
def draw(rng, cl):
    c, p, g = CL[cl]; u = lambda r: rng.uniform(*r); ph = u(p)
    return S(u(c), ph, u(g), u((.4, .65)), d=ph * u((0, .67))), dict(pitch=u((0, 10)), rope_up=u((3, 8)))
def force(so, kw, D, depth_loss=0.0, W=None):
    d = dict(D)
    if depth_loss: d["tip"] = D["tip"] - depth_loss
    a = hold(so, d, kw["pitch"], kw["rope_up"], "low")["T"]; b = block(so, d, kw["pitch"], kw["rope_up"])
    return max(0, min(a, b)) if b else 0
def dist(cl, D=DART, n=120, seed=1, loss=(0, 8)):
    rng = np.random.default_rng(seed); o = []
    for _ in range(n): so, kw = draw(rng, cl); o.append(force(so, kw, D, rng.uniform(*loss)))
    return np.array(o)
if __name__ == "__main__":
    out = {}
    for cl in CL:
        f = dist(cl, n=200); out[cl] = [round(float(np.percentile(f, p)), 1) for p in (10, 50, 90)]; print(f"{cl:22s} 10/50/90 %: {out[cl]}", flush=True)
    json.dump(out, open("ranges.json", "w"), indent=0)
