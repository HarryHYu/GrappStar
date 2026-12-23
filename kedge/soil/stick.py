"""10. The stick test: an upright round stick pulled level at the ground. One method for sticks 10 to 20 mm thick and 50 to 300 mm deep, with checks on
published pulls (sources in SOIL_CHECK.md, section 7). A stiff free stick: the soil presses in front above the turning point and behind below it.
Three soil pressures: hansen (Brinch Hansen 1961), wedge (slope of the narrow blade wedge, capped by hansen), broms (3 Kp and 3 + z/2w, capped at 9).
What the published pulls say: broms is too low in every ground with friction (2.6 to 5 times), right only for smooth glass beads and pure clay. wedge and
hansen are the same for a stick. Measured / hansen: 0.7 to 2.6 in ground with cohesion, 0.9 to 3.4 in crushed stone, 1.6 in glass beads.
DECISION: best = 0.85 x hansen, middle soil (0.85 is the factor of a road research report for real piles); dry sand 1.5 x hansen.
Low end = broms, middle soil. High end = 1.3 x hansen, strong soil (90 %). So the range holds both formulas and the strongest tent peg.
Needs numpy only:  python3 stick.py [quick]"""
import json, math, sys, numpy as np
from soil import R, wedge, hansen_K
KN = 4448.2
_B = np.radians(np.arange(8, 80, .25))
def fast(d, w, ph, de, c, g):
    """soil.wedge() for an upright stick, all slip angles at once"""
    p = R(ph); b = _B[_B + p < math.pi / 2 - .02]; cb, k = 1 / np.tan(b), 1 / np.tan(b + p); r = d * cb
    H = (g * d * r / 2 * (w + 2 * r / 3) + c * d * (1 + cb * k) * (w + r)) / (1 / math.tan(R(90 + de)) + k)
    return float(H[H > 0].min())
def press(z, w, c, ph, g, f, de=0.):
    if f == "broms": kp = math.tan(R(45 + ph / 2)) ** 2; return (3 * kp * g * z * (ph > 1) + min(3 + .5 * z / w, 9) * c) * w
    k = hansen_K(ph, z / w); h = (k[0] * g * z + k[1] * c) * w
    if f == "hansen": return h
    d = .03 * w; a = max(z - d, 1e-5); return min(h, (fast(z + d, w, ph, de, c, g) - fast(a, w, ph, de, c, g)) / (z + d - a))
def stick(L, w, c, ph, g, f="wedge", e=0., n=40, de=0.):
    """largest level pull (N) from the balance of forces and turning moments; the pull acts e above the ground; c may be a function of the depth"""
    z = (np.arange(n) + .5) * L / n; p = np.array([press(x, w, c(x) if callable(c) else c, ph, g, f, de) for x in z]) * L / n
    P = np.r_[0, np.cumsum(p)]; M = np.r_[0, np.cumsum(p * (z + e))]; y = M - M[-1] / 2; i = int(np.searchsorted(y, 0)); t = -y[i - 1] / (y[i] - y[i - 1])
    return float(2 * (P[i - 1] + t * (P[i] - P[i - 1])) - P[-1])
F3 = ("hansen", "wedge", "broms")
# cohesion kPa, friction deg, weight kN/m3: the classes of ranges.py. Dry sand = its loose and its firm class together
CL = {"sand_dry": [((0, 0), (30, 34), (14.5, 15.8)), ((0, .3), (35, 40), (15.8, 17))], "sand_damp": [((.5, 2), (32, 38), (16, 18))], "bed_dug": [((1, 3), (25, 31), (11, 14))],
      "loam_settled": [((3, 8), (27, 33), (14, 18))], "lawn_hard": [((8, 18), (28, 35), (15, 18))]}
def soils(k, n, seed=11):
    rng = np.random.default_rng(seed); u = lambda r: float(rng.uniform(*r)); o = []
    for i in range(n): c, p, g = CL[k][i % len(CL[k])]; ph = u(p); o.append((u(c) * 1e3, ph, u(g) * 1e3, ph * u((0, .67))))
    return o
BEST = dict(sand_dry=1.5)                                            # factor on hansen for the best value, 0.85 for all other grounds
def spread(k, L, w, n=200, e=0.):
    v = {f: np.array([stick(L, w, c, p, g, f, e, 24) for c, p, g, _ in soils(k, n)]) for f in ("hansen", "broms")}; q = lambda f, x: float(np.percentile(v[f], x))
    return dict(best=BEST.get(k, .85) * q("hansen", 50), low=min(q("broms", 50), .7 * q("hansen", 10)), high=1.3 * q("hansen", 90), hansen=[q("hansen", x) for x in (10, 50, 90)], broms=[q("broms", x) for x in (10, 50, 90)])
def published():
    r = []; inch, psf, pcf = .0254, 47.88, 157.09
    def add(src, L, w, e, meas, c, ph, g): r.append((src, L / w, meas, [stick(L, w, c, ph, g, f, e) for f in F3]))
    prof = lambda z: [3.0, 2.5, 1.5, 1.6, 1.9, 1.9, 1.9][min(6, int(z / inch / 6))] * 1000 * psf
    add("post 178 thick, 965 deep, stiff clay, c 72 to 144 kPa, phi 0 (mean of wood and steel)", 38 * inch, 7 * inch, 21 * inch, 3.5 * KN, prof, 0, 123 * pcf)
    for L, a, b in ((18, 1.32, 1.28), (24, 2.24, 1.46), (30, 2.74, 2.17), (38, 4.08, 5.54)):
        add(f"post 178 thick, {L*25.4:.0f} deep, clay, c 24 kPa, phi 15 by slow shear test (mean of 2)", L * inch, 7 * inch, 21 * inch, (a + b) / 2 * KN, 504 * psf, 14.7, 126.9 * pcf)
    for ph in (48, 55):
        for L, a, b in ((18, 1.20, .86), (24, 2.71, 1.10), (30, 2.92, 2.51), (38, 5.47, 4.81)):
            add(f"post 178 thick, {L*25.4:.0f} deep, crushed stone, phi {ph} (mean of 2)", L * inch, 7 * inch, 21 * inch, (a + b) / 2 * KN, 0, ph, 140 * pcf)
    return r
if __name__ == "__main__":
    print("upright wedge check, new against soil.py: %.1f %.1f N" % (fast(.1, .02, 30, 10, 5e3, 16e3), wedge(.1, .02, 90, 30, 10, 5e3, 16e3)[0]))
    print("\nmeasured / formula (over 1: the formula is too low)      depth/thickness, measured, hansen, wedge, broms")
    for s, q, m, v in published(): print(f"  {s:88s} {q:4.1f} {m:7.0f} N  " + " ".join(f"{m/x:6.2f}" for x in v))
    print("\ntent pegs, measured mean of 6, and each formula for the soil class (10 / 50 / 90 %), thickness 6.4 and 10 mm (not stated by the author)")
    for k, L, m in (("loam_settled", .152, 83), ("loam_settled", .229, 243), ("sand_damp", .152, 32), ("sand_damp", .229, 108), ("sand_dry", .152, 32)):
        for w in (.0064, .010): s = spread(k, L, w, 60); print(f"  {k:13s} {L*1e3:.0f} x {w*1e3:4.1f}: measured {m:4d} N; " + "; ".join(f"{f} " + "/".join(f"{x:.0f}" for x in s[f]) for f in ("hansen", "broms")), flush=True)
    if "quick" in sys.argv: sys.exit()
    out = {}; print("\nTHE PREDICTION, N: best (low to high)")
    for k in CL:
        for w, L, e in ((.02, .1, 0), (.01, .05, 0), (.01, .05, .007), (.01, .1, 0), (.02, .05, 0), (.015, .1, 0), (.02, .2, 0), (.02, .3, 0)):
            s = spread(k, L, w, e=e); key = f"{k}_{w*1e3:.0f}x{L*1e3:.0f}" + ("_eye7" if e else ""); out[key] = {a: ([round(x, 1) for x in b] if isinstance(b, list) else round(b, 1)) for a, b in s.items()}
            print(f"  {key:26s} {s['best']:6.1f} ({s['low']:.1f} to {s['high']:.1f})   hansen {s['hansen'][1]:.0f}, broms {s['broms'][1]:.0f}", flush=True)
    json.dump(out, open("stick.json", "w"), indent=0)
