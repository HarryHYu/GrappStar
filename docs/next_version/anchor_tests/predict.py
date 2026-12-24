"""The prediction, made BEFORE any pull. Every number here is calculated, nothing was measured.
    python -B -W ignore docs/next_version/anchor_tests/predict.py        prints everything, writes prediction.json (under a minute)
Soils and formulas are the project's own (kedge/soil: stick.py, soil.py; sources and checks in SOIL_CHECK.md). New here: a width that changes with
the depth (points, tapered drill), the cord 5 mm above the ground, the buried plate, the ploughs, and the strength of the pieces.
Upright pieces  method 1 = Brinch Hansen, method 2 = Broms. Best = method 1 in the middle soil (dry sand x 1.5), low = method 2, high = 1.3 x method 1 in strong soil:
                the project's rule for sticks. Screws: the soil sits between the threads, so the front is the outer width. Low end: only the core counts.
Plate           method 1 = soil wedge from the plate's lower edge up to the ground, a little less because the plate ends 35 mm down (Ovesen's rule), method 2 = Broms on its area.
Ploughs         after 60 cm of dragging (the highest pull between 60 and 120 cm of way). Method 1 = soil wedge on the blade at the depth it reaches. That depth is a GUESS: 20 to 60 mm for the point.
                method 2, dry sand only = the measured 75 N (average of five level pulls, 58 to 90) of a 250 g plough of others, made smaller with the mass."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", ".."); sys.path[:0] = [HERE, os.path.join(ROOT, "kedge", "soil"), os.path.join(HERE, "..", "src")]
import stick as ST; from soil import wedge
import pieces as Q
E, G = (Q.GROUND - Q.CORD) / 1e3, 9.81
SOILS = dict(sand_dry="dry sand", sand_damp="damp sand", bed_dug="dug bed", loam_settled="settled soil", lawn_hard="firm lawn")
N = 150


def balance(L, width, soil, f, n=40, e=E):
    """largest level pull on a stiff upright piece (N), and its largest bending moment (N m) with the depth of it. width(z) in m"""
    c, ph, g = soil; z = (np.arange(n) + .5) * L / n; p = np.array([ST.press(x, width(x), c, ph, g, f) for x in z]) * L / n
    P, m = np.r_[0, np.cumsum(p)], np.r_[0, np.cumsum(p * (z + e))]; y = m - m[-1] / 2; i = int(np.searchsorted(y, 0)); t = -y[i - 1] / (y[i] - y[i - 1]); T = 2 * (P[i - 1] + t * (P[i] - P[i - 1])) - P[-1]
    s = np.r_[np.ones(i - 1), 2 * t - 1, -np.ones(n - i)]; q = s * p; d = np.linspace(0, L, n + 1); b = np.array([T * (x + e) - (q * np.clip(x - z, 0, None)).sum() for x in d]); k = int(np.argmax(np.abs(b)))
    return float(T), float(abs(b[k])), float(d[k]), b
def pct(v): return [float(x) for x in np.percentile(v, (10, 50, 90))]


def upright(n, k, deep=None, seed=11):
    o = Q.outline(n); r = Q.core(n); L = (deep or Q.UP[n]["deep"]) / 1e3
    w, wc = (lambda z: 2e-3 * o(z * 1e3)), (lambda z: 2e-3 * r(z * 1e3)); S = ST.soils(k, N, seed)
    if deep: L0 = Q.UP[n]["deep"]; a = Q.UP[n]["point"]; w = wc = lambda z: 2e-3 * (Q.UP[n]["w"] / 2 if z * 1e3 <= deep - a else o(z * 1e3 + L0 - deep))
    h, b = pct([balance(L, w, s, "hansen", 24)[0] for s in S]), pct([balance(L, wc, s, "broms", 24)[0] for s in S]); b2 = b if wc is w else pct([balance(L, w, s, "broms", 24)[0] for s in S])
    return dict(best=ST.BEST.get(k, 1) * h[1], low=min(b[1], h[0]), high=ST.HIGH * h[2], method1=h[1], method2=b2[1])


def tent_peg(k):
    """a steel peg or nail from the house, 4 to 8 mm thick, 8 cm deep, cord 3 mm above the ground. Best: 6 mm, method 1. Low: 4 mm, method 2. High: 8 mm, strong soil"""
    S = ST.soils(k, N); f = lambda d, m: pct([balance(.08, lambda z: d / 1e3, s, m, 24, .003)[0] for s in S]); h, b = f(6, "hansen"), f(6, "broms"); F = ST.BEST.get(k, 1); return dict(best=F * h[1], low=min(f(4, "broms")[1], F * h[1]), high=ST.HIGH * f(8, "hansen")[2], method1=h[1], method2=b[1])
def peg_stop():
    """pull in kg at which 4 mm of soft steel (235 MPa) bends for good"""
    s = (5000, 30, 16000); arm = max(balance(.08, lambda z: .004, s, m, 40, .003)[1] / balance(.08, lambda z: .004, s, m, 40, .003)[0] for m in ("hansen", "broms")); return 235e6 * math.pi * .004 ** 3 / 32 / arm / G
def in_hole(k):
    """thick stick in a hole that the long screw has made: nobody knows how much a turned screw loosens. High = as good as hammered. Best = half the cohesion (the assumption of SOIL_CHECK.md for turning). Low = the same with method 2"""
    o = Q.outline("thick_stick"); w = lambda z: 2e-3 * o(z * 1e3); S = [(c / 2, p, g) for c, p, g in ST.soils(k, N)]; F = ST.BEST.get(k, 1)
    h, b = (pct([balance(Q.DEEP / 1e3, w, s, m, 24)[0] for s in S]) for m in ("hansen", "broms")); return dict(best=F * h[1], low=min(b[1], h[0]), high=upright("thick_stick", k)["high"], method1=h[1], method2=b[1])


def plate(k):
    a = Q.PLATE["side"] / 1e3; H = Q.DEEP / 1e3; cov = 16.5; f = (cov + 1) / (cov + H / a); z = np.linspace(H - a, H, 21); z = (z[1:] + z[:-1]) / 2; one, two = [], []
    for c, ph, g in ST.soils(k, N): one.append(f * wedge(H, a, 90, ph, 0, c, g)[0]); two.append(float(np.mean([ST.press(x, a, c, ph, g, "broms") for x in z]) * a))
    h, b = pct(one), pct(two); lo, hi = sorted((h[1], b[1])); return dict(best=h[1], low=min(.6 * lo, h[0], b[0]), high=1.3 * max(h[2], b[2]), method1=h[1], method2=b[1])


def plough(k, grams):
    """blade 40 wide, leaning 25 to 45 degrees, point 20 to 60 mm deep (the rope pulls it down, how far nobody knows)"""
    rng = np.random.default_rng(5); v = []
    for c, ph, g in ST.soils(k, N): d = rng.uniform(.02, .06); al = rng.uniform(25, 45); v.append(wedge(d, .04, al, ph, .5 * ph, c, g)[0])
    h = pct(v); m2 = 75 * grams / 250 if k == "sand_dry" else None; best = math.sqrt(h[1] * m2) if m2 else h[1]
    return dict(best=best, low=0. if k in ("lawn_hard", "loam_settled") else min(h[0], m2 or 1e9) * .5, high=1.3 * h[2], method1=h[1], method2=m2)


def leaning(k, f):
    """the dart's drill at 50 degrees, as it stands in the ground under the dart, head leaning away from the puller"""
    from stake import stake; o = Q.outline("dart_drill"); L = Q.DRILL_DEEP / 1e3
    return pct([stake(dict(c=c, phi=ph, g=g), L, .013, 50, 0, 0, model=f, n=16, wfun=lambda s: 2e-3 * o(s * 1e3)) for c, ph, g in ST.soils(k, 50)])


PAIRS = (("long_screw", "wide_screw"), ("long_screw", "thick_stick"), ("dart_drill", "thin_stick"), ("thick_stick", "thin_stick"), ("long_screw", "middle_stick"), ("thick_stick", "middle_stick"))
def ratios():
    """piece A / piece B in the SAME soil: much sharper than the newtons. Best = method 1. Range = 10 to 90 % of both methods, and 15 % on top both ways"""
    out = {}
    for a, b in PAIRS:
        oa, ob = Q.outline(a), Q.outline(b); La, Lb = Q.UP[a]["deep"] / 1e3, Q.UP[b]["deep"] / 1e3; out[f"{a}/{b}"] = {}
        for k in SOILS:
            v = {f: pct([balance(La, lambda z: 2e-3 * oa(z * 1e3), s, f, 24)[0] / balance(Lb, lambda z: 2e-3 * ob(z * 1e3), s, f, 24)[0] for s in ST.soils(k, 60)]) for f in ("hansen", "broms")}
            thin = np.mean([Q.core(a)(z) / oa(z) for z in np.linspace(0, .8 * Q.UP[a]['deep'], 30)]) if 'c0' in Q.UP[a] and 'c0' not in Q.UP[b] else 1.      # screw against stick: in the worst case only the core counts
            out[f"{a}/{b}"][k] = dict(best=round(v["hansen"][1], 2), low=round(min(v["hansen"][0], v["broms"][0]) / 1.15 * thin, 2), high=round(max(v["hansen"][2], v["broms"][2]) * 1.15, 2), method1=round(v["hansen"][1], 2), method2=round(v["broms"][1], 2))
    return out


def tube(d, t=1.8):
    """what bends: the 4 printed walls (1.8 mm); the 15 % filling is not counted. Section modulus mm3"""
    i = max(0., d - 2 * t); return math.pi / 32 * (d ** 4 - i ** 4) / d
def strength(n):
    """pull at the cord that brings the plastic to 15 MPa across the layers (the project's careful breaking value for PLA), worst of all five soils and both formulas"""
    o, r = Q.outline(n), Q.core(n); L = Q.UP[n]["deep"] / 1e3; worst = None
    for k in SOILS:
        c = ST.CL[k][0]; s = (np.mean(c[0]) * 1e3, np.mean(c[1]), np.mean(c[2]) * 1e3)
        for f in ("hansen", "broms"):
            T, _, _, b = balance(L, lambda z: 2e-3 * o(z * 1e3), s, f)
            for x, m in zip(np.linspace(0, L, 41), b):
                if x > .9 * L: continue                       # the last tenth of the point: nearly no moment there
                F = 15 * tube(2 * r(x * 1e3)) / (abs(m) / T * 1e3 + 1e-9)
                if worst is None or F < worst[0]: worst = (F, k, f, x * 1e3)
    return dict(reaches_15_MPa_at_N=round(worst[0]), soil=worst[1], formula=worst[2], depth_mm=round(worst[3]), marked_kg=Q.UP[n]["kg"], marked_N=round(Q.UP[n]["kg"] * G))


def blades(F=15 * G):
    """plate and ploughs at the marked 15 kg, soil pressure spread evenly: bending stress in MPa. The layers of the lying pieces carry 40, across them 15"""
    A, p = Q.AREA, F / Q.AREA; a, t, h = Q.PLATE["side"], Q.PLATE["t"], Q.PLATE["hole"]; tf = Q.even_folded(); u = Q.PL["width"] / 2; H = Q.PL["tow"][1]
    return dict(plate_at_the_holes=round(F * a / 8 / ((a - 2 * h) * t * t / 6), 1), flat_plough_blade=round(p * u * u / 2 / (Q.PL["t"] ** 2 / 6), 1), folded_plough_blade=round(p * u * u / 2 / (tf ** 2 / 6), 1), plough_arm_pulled_sideways_to_itself=round(F * (H - 20) / (Q.PL["fin"] * 34 ** 2 / 6), 1))


def long_pair():
    """one of the two long test screws, all the way in: which pull AT THE HEAD brings the printed core to 15 MPa across the layers, alone and with a 4 mm steel rod inside (steel stress then).
    The pair shares the pull, so the pair bears twice this if both really pull. Smooth neck 8 wide, thread 16 wide lower down"""
    p = Q.LONG; L = p["deep"] / 1e3; top = p["deep"] - p["point"] - p["thread"]; w = lambda z: 1e-3 * (p["core"] if z * 1e3 < top else p["d"]); wide = lambda z: 1e-3 * p["d"]; d, h = p["core"], p["rod"]; W = math.pi / 32 * (d ** 4 - h ** 4) / d
    ip, ist = math.pi / 64 * (d ** 4 - h ** 4) * 2500, math.pi / 64 * 4 ** 4 * 200000; out = {}
    for k in SOILS:
        c = ST.CL[k][0]; s = (np.mean(c[0]) * 1e3, np.mean(c[1]), np.mean(c[2]) * 1e3); arm = max(balance(L, f, s, m)[1] / balance(L, f, s, m)[0] for f in (w, wide) for m in ("hansen", "broms"))
        F = 15 * W / (arm * 1e3); out[k] = dict(arm_mm=round(arm * 1e3), alone_one_N=round(F), alone_pair_kg=round(2 * F / G, 1), with_rod_pair_kg=round(2 * F * (ip + ist) / ip / G, 1), rod_MPa_at_4_kg=round(4 * G / 2 * arm * 1e3 * ist / (ip + ist) / (math.pi * 64 / 32)))
    return out


if __name__ == "__main__":
    mass = json.load(open(HERE + "/checks.json"))["pieces"] if os.path.exists(HERE + "/checks.json") else {}; g = lambda n: mass.get(n, {}).get("grams", 14.)
    out = dict(note="calculated before any pull, newtons", unit="N", pieces={}, extra={}, strength={n: strength(n) for n in Q.UP}); out["strength_blades_MPa"] = blades(); print(json.dumps(out["strength"], indent=0), out["strength_blades_MPa"]); rd = lambda d: {a: None if b is None else float(f"{b:.2g}") for a, b in d.items()}
    for n in list(Q.UP) + ["plate", "flat_plough", "folded_plough"]:
        out["pieces"][n] = {k: rd(upright(n, k) if n in Q.UP else plate(k) if n == "plate" else plough(k, g(n))) for k in SOILS}
        print(f"{n:14s}", "  ".join(f"{k}: {q['best']:g} ({q['low']:g} to {q['high']:g}) [{q['method1']:g} / {q['method2']}]" for k, q in out["pieces"][n].items()), flush=True)
    for n, f in (("tent_peg", tent_peg), ("stick_in_hole", in_hole)): out["pieces"][n] = {k: rd(f(k)) for k in SOILS}; print(n, {k: (q["best"], q["low"], q["high"]) for k, q in out["pieces"][n].items()})
    out["tent_peg_bends_at_kg"] = round(peg_stop(), 1); print("a 4 mm peg bends at", out["tent_peg_bends_at_kg"], "kg")
    out["extra"]["thick_stick_55_deep"] = {k: rd(upright("thick_stick", k, Q.SHORT)) for k in SOILS}
    out["extra"]["dart_drill_leaning_50"] = {k: dict(method1=round(leaning(k, "low")[1], 1), method2=round(leaning(k, "broms")[1], 1)) for k in SOILS}
    out["ratios"] = ratios(); print(json.dumps(out["ratios"], indent=0))
    out["long_screw_strength"] = long_pair(); print("LONG", json.dumps(out["long_screw_strength"]))
    out["check_against_project"] = {k: round(ST.BEST.get(k, 1) * pct([balance(.1, lambda z: .02, s, "hansen", 24, 0.)[0] for s in ST.soils(k, N)])[1], 1) for k in SOILS}
    print(json.dumps(out["extra"])); print("20 x 100 without a point, cord at the ground (the project says 7, 33, 31, 90, 230):", out["check_against_project"]); json.dump(out, open(HERE + "/prediction.json", "w"), indent=1)
