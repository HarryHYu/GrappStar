"""Does the fork pull itself in? 1. how deep the throw drives the two prongs (energy = hardness x area x way)  2. from which depth the thread's grip beats the push the core needs.
All hardness values are GUESSED ranges (SOIL_CHECK.md 4.3 for bed, lawn, hard ground; sands: mine). Random soils. Run: python start.py (seconds)"""
from size import *
QC = {"dry sand": (.05, .25), "damp sand": (.1, .5), "dug bed": (.1, .3), "settled loam": (.3, 1.0), "firm lawn": (.7, 2.0)}       # MPa
CL = {"dry sand": "dry firm sand", "damp sand": "damp sand", "dug bed": "dug loose bed", "settled loam": "settled moist loam", "firm lawn": "firm or rooted lawn"}
def soils(nm, N, seed=3):
    rng = np.random.default_rng(seed); o = []
    for _ in range(N):
        so, kw = draw(rng, CL[nm]); lo, hi = QC[nm]
        strong = (so["c"] / 1e3 - {"dry sand": 0, "damp sand": .5, "dug bed": 1, "settled loam": 3, "firm lawn": 8}[nm]) / {"dry sand": .3, "damp sand": 1.5, "dug bed": 2, "settled loam": 5, "firm lawn": 10}[nm]
        u = min(1, max(0, .5 * strong + .5 * rng.uniform())); so["qc"] = 1e6 * lo * (hi / lo) ** u; so["rem"] = rng.uniform(.5, 1); so["turn"] = rng.uniform(.4, .8); o.append((so, kw))   # turn: what is left of the point's need when it turns
    return o
def impact(so, E, D, core, spike, n=2, eff=.8):
    """depth in m; E joule in the dart; the thread hits like a full disc of its outside width; sand gets harder with depth (qc reached at 100 mm)"""
    e = eff * E / n; d = 0.
    while e > 0 and d < .22:
        q = so["qc"] * (min(1, d / .1) if so["c"] < 400 else 1); rod = math.pi * core ** 2 / 4 * min(1, d / .008) ; disc = math.pi * (D ** 2 - core ** 2) / 4 * min(1, max(0, d - spike) / .010)
        e -= (q * (rod + disc) + 1e-3) * .001; d += .001
    return d
def feeds_from(so, D, core, spike, Lt, W, sl, Lmax):
    """smallest depth from which grip + weight beats the push all the way down; None if never"""
    L = Lmax; ok = None
    while L > .005:
        q = so["qc"] * (min(1, L / .1) if so["c"] < 400 else 1)
        need = q * (math.pi * core ** 2 / 4 * so["turn"] + (D - core) / 2 * .0012)
        if grip(so, L, D, Lt, sl, so["rem"], spike) + W < need: break
        ok = L; L -= .002
    return ok
if __name__ == "__main__":
    N = 200
    print("share of random soils in which the fork goes on by itself after landing / median impact depth mm;  dart 125 g")
    for v in (7., 8., 10.):
        E = .5 * .125 * v * v
        for D, core, spike in ((.014, .007, .025), (.016, .007, .025), (.016, .007, .010), (.016, .005, .010), (.020, .007, .010), (.020, .005, .010), (.024, .006, .010)):
            r = []
            for nm in SOILS:
                S_ = soils(nm, N); im = [impact(so, E, D, core, spike) for so, _ in S_]; f = [feeds_from(so, D, core, spike, .10, .6, math.sin(R(70)), .19) for so, _ in S_]
                r.append(f"{nm} {100*np.mean([a is not None and a <= b for a, b in zip(f, im)]):3.0f}% / {1e3*np.median(im):3.0f} (feeds from {1e3*np.median([a if a else .25 for a in f]):.0f})")
            print(f"{v:.0f} m/s D {D*1e3:.0f} core {core*1e3:.0f} spike {spike*1e3:.0f}: " + "; ".join(r))
    f = [1e3 * (x or .25) for x in (feeds_from(so, .016, .006, .012, .095, .6, math.sin(R(68)), .17) for so, _ in soils("settled loam", 200))]; print("chosen fork, settled loam: feeds itself from (10/50/90 %)", np.round(np.percentile(f, (10, 50, 90))), "mm")
