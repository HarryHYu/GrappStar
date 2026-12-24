"""10. The stick test: an upright round stick pulled level at the ground. One method for sticks 10 to 20 mm thick and 50 to 300 mm deep, checked on
published pulls (sources: SOIL_CHECK.md, section 7). A stiff free stick: the soil presses in front above the turning point and behind below it.
Two soil pressures: hansen (Brinch Hansen 1961, cohesion and friction help each other) and broms (3 Kp and 3 + z/2w, capped at 9, friction does not help
the cohesion). The smooth narrow blade wedge gives 8 to 14 % less than hansen for an upright stick in loam (argument "wedge").

DECISION
  best  = hansen, middle soil of the class. 20 test shafts in five soils with the same proportions as the stick: measured / hansen 0.8 to 1.4, average 1.0.
          Dry sand down to 10 cm: 1.5 x hansen, there hansen is low (glass beads 1.0 to 1.6, crushed stone about 1.4 at these proportions).
          Dry sand from 14 cm on: 1.05 x hansen, since 24 December 2026, before any pull of ours. 24 published lines, sticks and bars 16 and 50 mm, 14 to 50 cm
          deep, in dry sand (Christensen 1961, Jugdernamjil 2021, see docs/report/is_it_normal/pulls_of_others.csv) lie at 0.7 of the old best in the middle (0.35 to 1.9).
          Between 10 and 14 cm a straight line: that is our choice, there is no pull. The low end goes down with it, the high end stays.
          check_dry_sand() prints them.
  low   = broms, middle soil. The same shafts show broms 2.9 to 3.5 times too low, so the low end is unlikely. It is kept because the top 10 cm of a
          garden can be dry, cracked or loose, and because the older sums disagreed about exactly this.
  high  = 1.3 x hansen, strong soil of the class (90 %).
Needs numpy only:  python3 stick.py [quick]"""
import json, math, sys, numpy as np
from soil import R, wedge, hansen_K

def _slope(z, w, ph, de, c, g):                                       # push of the soil per metre of depth from the blade wedge
    d = .03 * w; a = max(z - d, 1e-5); return (wedge(z + d, w, 90, ph, de, c, g)[0] - wedge(a, w, 90, ph, de, c, g)[0]) / (z + d - a)
def press(z, w, c, ph, g, f, de=0.):
    if f == "broms": kp = math.tan(R(45 + ph / 2)) ** 2; return (3 * kp * g * z * (ph > 1) + min(3 + .5 * z / w, 9) * c) * w
    k = hansen_K(ph, z / w); h = (k[0] * g * z + k[1] * c) * w
    return h if f == "hansen" else min(h, _slope(z, w, ph, de, c, g))
def _p(L, w, c, ph, g, f, n, de=0.):
    z = (np.arange(n) + .5) * L / n; return z, np.array([press(x, w, c(x) if callable(c) else c, ph, g, f, de) for x in z]) * L / n
def stick(L, w, c, ph, g, f="hansen", e=0., n=40, de=0.):
    """largest level pull (N) from the balance of forces and turning moments. L deep, w thick (m), c in Pa (or a function of the depth), g in N/m3, the pull acts e above the ground"""
    z, p = _p(L, w, c, ph, g, f, n, de)
    P = np.r_[0, np.cumsum(p)]; M = np.r_[0, np.cumsum(p * (z + e))]; y = M - M[-1] / 2; i = int(np.searchsorted(y, 0)); t = -y[i - 1] / (y[i] - y[i - 1])
    return float(2 * (P[i - 1] + t * (P[i] - P[i - 1])) - P[-1])
def shove(L, w, c, ph, g, f): return float(_p(L, w, c, ph, g, f, 40)[1].sum())      # pushed along without turning

# cohesion kPa, friction deg, weight kN/m3: the classes of ranges.py. Dry sand = its loose and its firm class together
CL = {"sand_dry": [((0, 0), (30, 34), (14.5, 15.8)), ((0, .3), (35, 40), (15.8, 17))], "sand_damp": [((.5, 2), (32, 38), (16, 18))], "bed_dug": [((1, 3), (25, 31), (11, 14))],
      "loam_settled": [((3, 8), (27, 33), (14, 18))], "lawn_hard": [((8, 18), (28, 35), (15, 18))]}
BEST, HIGH = dict(sand_dry=1.5), 1.3                                  # factors on hansen: best value (1 where nothing stands), high end. BEST is for up to 10 cm of depth
DEEP = dict(sand_dry=0.7)                                             # so much of BEST is left from 14 cm of depth on
def deep(k, L): return float(np.interp(L, (.10, .14), (1, DEEP.get(k, 1))))      # L = depth in m
def best(k, L): return BEST.get(k, 1) * deep(k, L)
def soils(k, n, seed=11):
    rng = np.random.default_rng(seed); u = lambda r: float(rng.uniform(*r)); o = []
    for i in range(n): c, p, g = CL[k][i % len(CL[k])]; o.append((u(c) * 1e3, u(p), u(g) * 1e3))
    return o
def spread(k, L, w, n=400, e=0.):
    v = {f: [stick(L, w, c, p, g, f, e, 24) for c, p, g in soils(k, n)] for f in ("hansen", "broms")}; h, b = ([float(x) for x in np.percentile(v[f], (10, 50, 90))] for f in ("hansen", "broms"))
    return dict(best=best(k, L) * h[1], low=deep(k, L) * min(b[1], h[0]), high=HIGH * h[2], hansen=h, broms=b)

def check_dry_sand():
    """the 24 pulls of others in dry sand, 14 to 50 cm deep: measured / best"""
    import csv, os; r = []
    for x in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../docs/report/is_it_normal/pulls_of_others.csv"), encoding="utf-8")):
        if x["who"].startswith(("Christensen", "Jugdernamjil")): L, w = float(x["depth_mm"]) / 1e3, float(x["width_mm"]) / 1e3; s = spread("sand_dry", L, w, 80, .05 if x["who"][0] == "C" else 0.); m = float(x["force_n"]); r.append((x["who"].split()[0], L, w, x["soil"], m, s))
    return r
def published():
    """name, measured N, hansen N, broms N"""
    r, inch, lb, psf, pcf = [], .0254, 4.4482, 47.88, 157.09
    def add(name, m, L, w, c, ph, g, e=0., fn=None): r.append((name, m, *((fn(L, w, c, ph, g, f) if fn else stick(L, w, c, ph, g, f, e, 60)) for f in ("hansen", "broms"))))
    for s, w, g, ph, c, m in (("elastic silt", 8, 110, 31, 400, 3900), ("sandy lean clay", 8, 127, 34, 350, 4600), ("sandy silt to clay", 8, 122, 31, 350, 4500), ("silt to fat clay", 9, 114, 30, 200, 3700), ("sandy silt", 9, 110, 40, 150, 4650)):
        add(f"shafts {w*25.4:.0f} x 1219 mm, pulled 1.2 m up, {s}, c {c*psf/1e3:.0f} phi {ph} (mean of about 4)", m * lb, 48 * inch, w * inch, c * psf, ph, g * pcf, 48 * inch)
    prof = lambda z: [3.0, 2.5, 1.5, 1.6, 1.9, 1.9, 1.9][min(6, int(z / inch / 6))] * 1000 * psf
    add("posts 178 x 965 mm, pulled 0.53 m up, stiff wet clay, strength 72 to 144 kPa (mean of 2)", 3500 * lb, 38 * inch, 7 * inch, prof, 0, 123 * pcf, 21 * inch)
    for L, a, b in ((18, 1.32, 1.28), (24, 2.24, 1.46), (30, 2.74, 2.17), (38, 4.08, 5.54)): add(f"posts 178 x {L*25.4:.0f} mm, stiff wet clay, strength 52 kPa (mean of 2)", (a + b) / 2e-3 * lb, L * inch, 7 * inch, 7.57 * 6895, 0, 126.9 * pcf, 21 * inch)
    for L, a, b in ((18, 1.20, .86), (24, 2.71, 1.10), (30, 2.92, 2.51), (38, 5.47, 4.81)): add(f"posts 178 x {L*25.4:.0f} mm, crushed stone, phi 48 to 55, middle (mean of 2)", (a + b) / 2e-3 * lb, L * inch, 7 * inch, 0, 51.5, 140 * pcf, 21 * inch)
    for w, d in ((.019, .051), (.016, .0465), (.0047, .095)): add(f"rod {w*1e3:.1f} x {d*1e3:.0f} mm dragged through glass beads, phi 26", 2.43 * 2500 * 9.81 * w * d * d, d, w, 0, 26, 15e3, fn=shove)
    add("blade 50 x 100 mm upright, c 10 phi 30, pushed along (their finite elements, not measured)", 660, .1, .05, 10e3, 30, 16e3, fn=shove)
    return r
if __name__ == "__main__":
    print("measured / formula. Over 1: the formula is too low".ljust(100) + "measured   hansen   broms")
    for s, m, h, b in published(): print(f"  {s:98s}{m:8.0f} N {m/h:7.2f} {m/b:7.2f}")
    r = check_dry_sand(); print("\nsticks and bars in dry sand, 14 to 50 cm deep (set in place or hammered in, Christensen pulled 5 cm up)")
    for a, L, w, q, m, s in r: print(f"  {a:13s}{w*1e3:3.0f} x {L*1e3:3.0f} mm, {q[:52]:52s} measured {m:5.0f} N, method {s['best']:.0f} ({s['low']:.0f} to {s['high']:.0f})  {m/s['best']:.2f}")
    v = [m / s["best"] for *_, m, s in r]; print(f"  measured / best: middle {np.median(v):.2f}, {min(v):.2f} to {max(v):.2f}; inside the range {sum(s['low'] <= m <= s['high'] for *_, m, s in r)} of {len(r)}")
    print("\ntent pegs, mean of 6 pulls each. Soil values and thickness not stated by the author: soil class taken from the word used, thickness 6.4 and 10 mm")
    for k, L, m in (("loam_settled", .152, 83), ("loam_settled", .229, 243), ("sand_damp", .152, 32), ("sand_damp", .229, 108), ("sand_dry", .152, 32)):
        for w in (.0064, .010): s = spread(k, L, w, 100); print(f"  {k:13s} {L*1e3:.0f} x {w*1e3:4.1f} mm: measured {m:4d} N, method {s['best']:.0f} ({s['low']:.0f} to {s['high']:.0f})   broms {s['broms'][1]:.0f}")
    s = [(c, p, g) for c, p, g in soils("loam_settled", 40)]; print("\nblade wedge / hansen for the 20 x 100 stick in 40 loams: %.2f to %.2f" % (lambda v: (min(v), max(v)))([stick(.1, .02, c, p, g, "wedge", 0, 24) / stick(.1, .02, c, p, g, "hansen", 0, 24) for c, p, g in s]))
    if "quick" in sys.argv: sys.exit()
    out = {}; print("\nTHE PREDICTION, N: best (low to high)")
    for k in CL:
        for w, L in ((10, 50), (10, 100), (15, 100), (20, 50), (20, 100), (20, 150), (20, 200), (20, 300)):
            s = spread(k, L / 1e3, w / 1e3); out[f"{k}_{w}x{L}"] = {a: ([round(x, 1) for x in b] if isinstance(b, list) else round(b, 1)) for a, b in s.items()}
            print(f"  {k:13s} {w} x {L:3d} mm: {s['best']:7.1f} ({s['low']:.1f} to {s['high']:.1f})", flush=True)
        t = lambda L, w: float(np.median([stick(L, w, c, p, g, "hansen", 0, 24) for c, p, g in soils(k, 100)])); print(f"     near 20 x 100 the pull grows with thickness ^ {math.log(t(.1, .028)/t(.1, .018))/math.log(28/18):.2f} and depth ^ {math.log(t(.13, .02)/t(.07, .02))/math.log(13/7):.2f}")
    json.dump(out, open("stick.json", "w"), indent=0)
