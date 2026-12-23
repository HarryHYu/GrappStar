"""The sums of the table test. Plain Python, nothing to install. All predictions are CALCULATED, nothing was tested.
    python table_test.py powder COLUMN_HEIGHT_mm COLUMN_g LOAD_g CUP_ml CUP_g       which plough to take, what I predict
    python table_test.py pulls my_pulls.csv                                          the verdict
Idea: soil is described by one length, cohesion / (density x gravity). If model and Moon have the same  length / size of the anchor, they behave
alike (same friction angle assumed). The kitchen column measures that length, without knowing the cohesion."""
import csv, math, sys
R = math.radians
MOON = dict(c=520., phi=42., rho=1500., g=1.62)          # top 15 cm, Lunar Sourcebook table 9.12
LMOON = MOON["c"] / (MOON["rho"] * MOON["g"])            # 0.214 m
G = 9.81; PHI = 40.                                       # friction angle of the powder: GUESS, 34 to 50 (food powders, published)
WIDE = 100.8                                              # mm, the 500 g plough of the Moon concept
SIZES = (4, 6, 8)                                         # printed ploughs: Moon plough divided by this
D0 = None

def factor(phi=PHI): return 2 * math.tan(R(45 + phi / 2))
def column(h_mm, col_g, load_g, phi=PHI):
    """a free column fails at the pressure 2 c tan(45 + phi/2); pressure = load + half of its own weight. Gives c / (density x g) in metres"""
    return h_mm / 1e3 * (load_g + col_g / 2) / (col_g * factor(phi))
def scale(length): return LMOON / length
def cot(x): return 1 / math.tan(x)
def wedge(d, w, c, phi, gam, a=45.):
    """soil wedge in front of a leaning blade (kedge/soil/soil.py, smooth blade)"""
    a, p, best = R(a), R(phi), 1e9
    for i in range(288):
        b = R(8 + i / 4)
        if b + p >= math.pi / 2 - .02: break
        s = d * math.sqrt(cot(b) ** 2 + 2 * cot(a) * cot(b)); r = d * (cot(a) + cot(b))
        best = min(best, (gam * d * r / 2 * (w + 2 * s / 3) + c * d * (1 + cot(b) * cot(b + p)) * (w + s)) / (cot(a) + cot(b + p)))
    return best
def _d0():
    lo, hi = .02, .3
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if wedge(m, .08, 0, 34, 1580 * G) < 75 else (lo, m)
    return m
D0 = _d0()                                                # depth at which the measured 250 g plough holds its 75 N
def from_measured(d, w, c, phi, gam):
    """scaled from the 75 N others measured in dry sand (see ../src/hold.py)"""
    return 75 * (d / D0) ** 2 * (w + .7 * d) / (.08 + .7 * D0) * gam / (1580 * G) * (1 + 2 * c / math.tan(R(phi)) / (gam * d))
def plough(d, w, c, phi, gam): return wedge(d, w, c, phi, gam), from_measured(d, w, c, phi, gam)
def broms(d, w, c, phi, gam, n=200):
    k = math.tan(R(45 + phi / 2)) ** 2; return sum((3 * k * gam * z + min(3 + .5 * z / w, 9) * c) * w * d / n for z in ((i + .5) * d / n for i in range(n)))
def hansen(d, w, c, phi, gam, n=200):
    p = R(phi); t = math.tan(p); u, v = math.tan(math.pi / 4 + p / 2), math.tan(math.pi / 4 - p / 2); e1 = math.exp((math.pi / 2 + p) * t) * math.cos(p) * u
    q0 = e1 - math.exp(-(math.pi / 2 - p) * t) * math.cos(p) * v; c0 = (e1 - 1) / t; ci = (math.exp(math.pi * t) * u * u - 1) / t * (1.58 + 4.09 * t ** 4); k0 = 1 - math.sin(p); qi = ci * k0 * t; s = math.sin(math.pi / 4 + p / 2)
    aq, ac = q0 / (qi - q0) * k0 * math.sin(p) / s, c0 / (ci - c0) * 2 * s
    return sum(((q0 + qi * aq * z / w) / (1 + aq * z / w) * gam * z + (c0 + ci * ac * z / w) / (1 + ac * z / w) * c) * w * d / n for z in ((i + .5) * d / n for i in range(n)))
def screw(c, phi, gam, k=6): return tuple(.33 * f(.3 / k, .045 / k, c, phi, gam) for f in (broms, hansen))
def dart(c, phi, gam, k=6, weight=None):
    """hand balance about the tail edge, as in ../src/hold.py dart2, every length divided by k. weight in N"""
    th = R(49.75); w, gap, L = .016 / k, .046 / k, .0607 / k; d = L * math.sin(th); one = min(2 * broms(d, w, c, phi, gam), broms(d, w + gap, c, phi, gam)); W = weight if weight is not None else .252 / k ** 3 * gam / 1500
    x = (.156 - .077) / k - .6 * L * math.cos(th); z = .62 * d; lx, lz = math.cos(R(6)), math.sin(R(6)); best = 0
    for i in range(401):
        N = one / math.sin(th) * i / 400; V, H = N * math.cos(th), N * math.sin(th)
        for fr in (0, .5):
            T = (H + fr * (W + V)) / (lx + fr * lz)
            if T * lx * .018 / k + H * z <= V * x + W * .076 / k: best = max(best, T)
    return best
def mid(v): return math.sqrt(v[0] * v[1])
def to_moon(force, k, rho):
    """force on the Moon for the same anchor k times bigger"""
    return force * k ** 3 * MOON["rho"] * MOON["g"] / (rho * G)
def predict(length, rho, k):
    """grams on the kitchen scale: plough of size k if it digs 2 widths deep, 1 width deep, half a width; screw and dart (always size 6)"""
    gam = rho * G; c = length * gam; w = WIDE / k / 1e3; g = 1e3 / G
    o = {n: mid(plough(w * f, w, c, PHI, gam)) * g for n, f in (("deep, 2 widths", 2), ("half, 1 width", 1), ("skates, half a width", .5))}
    s = screw(c, PHI, gam); o["screw, low"], o["screw, high"] = s[0] * g, s[1] * g; o["dart"] = dart(c, PHI, gam) * g; return o

def low_bound(hits, n, sure=.9):
    """worst true rate that still gives this many hits or more in 1 of 10 series"""
    if hits == 0: return 0.
    lo, hi = 0., 1.
    for _ in range(50):
        p = (lo + hi) / 2; tail = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(hits, n + 1)); lo, hi = (p, hi) if tail < 1 - sure else (lo, p)
    return lo
def read(fn):
    rows = []
    for i, r in enumerate(csv.DictReader(l for l in open(fn, encoding="utf-8-sig") if l.strip() and not l.startswith("#")), 1):
        if not (r.get("before_g") or "").strip(): continue
        try: q = dict(piece=r["piece"].strip().lower(), size=float(r["size"]), before=float(r["before_g"]), lowest=float(r["lowest_g"]), depth=float(r["depth_mm"] or "nan"), rho=float(r["cup_g"]) / float(r["cup_ml"]) * 1e3, h=float(r["column_mm"]), col=float(r["column_g"]), load=float(r["load_g"]))
        except (ValueError, KeyError, TypeError) as e: raise SystemExit(f"line {i} of the table: {e}. Use plain numbers with a point")
        if q["lowest"] > q["before"]: raise SystemExit(f"line {i}: the scale must go DOWN while you pull (before {q['before']:g}, lowest {q['lowest']:g})")
        if not .2 < q["rho"] / 1e3 < 2.5: raise SystemExit(f"line {i}: {q['rho']:.0f} g per litre cannot be right, check the cup")
        q["pull"] = q["before"] - q["lowest"]; q["length"] = column(q["h"], q["col"], q["load"]); q["scale"] = scale(q["length"]); rows.append(q)
    return rows
def verdict(rows):
    P = [r for r in rows if r["piece"] == "plough" and r["depth"] == r["depth"]]; fit = [r for r in P if .75 <= r["scale"] / r["size"] <= 1.33]; out = []
    if len(fit) < len(P): out.append(f"{len(P) - len(fit)} pulls left out: the powder did not fit the size of the plough")
    n = len(fit); dug = sum(r["depth"] >= WIDE / r["size"] for r in fit)
    if n: out.append(f"dug at least one width deep: {dug} of {n}. True rate probably over {100 * low_bound(dug, n):.0f} %"); F = sorted(to_moon(r["pull"] * G / 1e3, r["size"], r["rho"]) for r in fit); out.append(f"the 500 g plough on the Moon would then hold {F[0]:.0f} to {F[-1]:.0f} N, middle {F[n // 2] if n % 2 else (F[n // 2 - 1] + F[n // 2]) / 2:.0f} N. A 20 kg rover needs 20 to 32 N")
    if n < 10: out.append(f"only {n} fitting plough pulls: no verdict before 10")
    else: out.append("GO ON with the thrown plough" if dug >= .7 * n else "STOP: drop the thrown plough, take the screw that the rover sets first")
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 6 and a[0] == "powder":
        h, col, load, ml, cup = map(float, a[1:]); L = column(h, col, load); k = scale(L); rho = cup / ml * 1e3; s = min(SIZES, key=lambda q: abs(math.log(q / k)))
        print(f"density {rho / 1e3:.2f} g/ml, stickiness about {L * rho * G:.0f} Pa. One size fits: Moon divided by {k:.1f}")
        if not .75 <= k / s <= 1.33: print("No printed plough fits. Under 3: tap less. Over 10.6: tap more, or damp the sand a little more"); sys.exit()
        print(f"take plough {s} ({WIDE / s:.0f} mm wide). Prediction in g on the scale:"); [print(f"  {n:22s}{v:6.0f}") for n, v in predict(L, rho, s).items()]
    elif len(a) == 2 and a[0] == "pulls":
        r = read(a[1]); print(f"{len(r)} pulls"); [print("  " + x) for x in verdict(r)]
    else: print(__doc__)
