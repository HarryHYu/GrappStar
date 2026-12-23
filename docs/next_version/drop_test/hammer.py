"""The landing as a hammer: how deep a spike goes, what it then holds, what the plastic feels. CALCULATED, nothing tested. SI units.
    python hammer.py        all tables, writes hammer.json (about half a minute; numpy, scipy, the soil formulas of kedge/soil)
Depth: energy = sum of (hardness x speed effect x front area + rubbing on the sides) x way. Hardness table: team B, soil_hardness/HARDNESS.md."""
import json, math, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", ".."); sys.path[:0] = [os.path.join(ROOT, "kedge", "soil"), os.path.join(ROOT, "docs", "next_version", "src")]
import numpy as np
from scipy.optimize import linprog
from ranges import draw
from stake import cap
R = math.radians; G = 9.81
M, V, H = .255, 7.2, 2.65                                        # dart, landing speed, fall height with the same speed
LEN = .085                                                       # spike in front of the body: deeper it cannot go
# ground: hardness MPa best (low, high), sand grows evenly with depth and the number is that at 100 mm; class of kedge/soil/ranges.py
GROUND = {"dry sand": (.24, .05, 2.0, "dry firm sand"), "damp sand": (.37, .12, 1.6, "damp sand"), "dug bed, 0.4 MPa": (.4, .2, .8, "dug loose bed"),
          "settled soil, 1.0 MPa": (1.0, .6, 1.6, "settled moist loam"), "under grass, 1.7 MPa": (1.7, 1.1, 2.6, "firm or rooted lawn")}
OCT = 2 * (math.sqrt(2) - 1)
def oct_(d, tip): return dict(w=lambda s: d * min(1, .1 + .9 * s / tip), a=lambda s: OCT * d * d * min(1, .1 + .9 * s / tip), p=lambda s: 3.31 * d, W=OCT * d ** 3 * .1325, tip=tip, rub=.4)
def step(f, g, at): return lambda s: g(s) if s >= at else f(s)
def shapes():
    S = {"spike 8 mm": oct_(.008, .014), "spike 10 mm": oct_(.010, .017), "spike 14 mm": oct_(.014, .024)}
    b = oct_(.010, .017); S["spike 10 mm, small barbs"] = dict(b, w=step(b["w"], lambda s: .016, .022), a=step(b["a"], lambda s: OCT * 1e-4 + .006 * .004, .022), p=lambda s: .038, rub=.9)
    S["blade 26 x 4.4 mm"] = dict(w=lambda s: .026 * min(1, .07 + .93 * s / .024), a=lambda s: .026 * .0044 * min(1, .07 + .93 * s / .024), p=lambda s: 2 * .026 * min(1, .07 + .93 * s / .024) + .0088, W=.026 * .0044 ** 2 / 6, tip=.024, rub=.4)
    S["spike 10 mm, plate 40 x 3 behind"] = dict(b, w=step(b["w"], lambda s: .040, .035), a=step(b["a"], lambda s: OCT * 1e-4 + .030 * .003, .035), p=step(b["p"], lambda s: .093, .035))
    S["spike 10 mm, two flukes"] = dict(b, a=step(b["a"], lambda s: OCT * 1e-4 + 2 * .0025 * .008, .017), fluke=.022)
    return S
def hard(gr, q, z): return q * 1e6 * (z / .1 if "sand" in gr else min(1, .5 + 10 * z))          # Pa; soft top: half at the surface, full from 50 mm (team B's guess)
def depth(gr, q, sh, E, m, sl=1., rate=.12, side=.025, full=False):
    """metres along the spike. rate: extra strength for each factor 10 in speed over a slow push of 2 cm/s. side: rubbing / hardness"""
    ds = 5e-4; s = np.arange(int(LEN / ds) + 1) * ds + ds / 2; A = np.array([sh["a"](x) for x in s]); P = np.array([sh["p"](x) for x in s]); Wd = np.array([sh["w"](x) for x in s]); L = 0.; e = E; peak = 0.; Fs = []
    for k in range(1, len(s)):
        v = math.sqrt(max(2 * e / m, 1e-6)); f = 1 + rate * max(0, math.log10(v / .02)); z = (L + ds - s[:k]) * sl; dA = np.diff(np.concatenate([[0], A[:k]])).clip(0)
        qz = np.array([hard(gr, q, x) for x in z]); F = f * float((qz * dA).sum()) + f * side * float((qz * P[:k]).sum()) * ds + .5 * 1600 * v * v * A[k - 1]; e -= (F - m * G * sl) * ds; Fs.append(F)
        if e <= 0: break
        L += ds; peak = max(peak, F)
    return (L, max(Fs), Fs) if full else L
# ---- level pull. lean 90 = upright, 135 = tail leans 45 degrees toward the rover. Two ways, as in anchor_b/sums/hold.py, but with SMOOTH sides (rub)
def way_a(so, L, wf, lean, rub, up=5., n=14, model="low"):
    a = np.array([math.cos(R(lean)), -math.sin(R(lean))]); nf = np.array([-math.sin(R(lean)), -math.cos(R(lean))]); de = R(so.get("d", 0)) * min(1, rub); cols, ub, Au, bu = [], [], [], []
    def add(pt, f, hi): cols.append([f[0], f[1], pt[0] * f[1] - pt[1] * f[0]]); ub.append(hi)
    add(a * 0, (math.cos(R(up)), math.sin(R(up))), None); ds = L / n
    for i in range(n):
        s = L - (i + .5) * ds; w = wf(s); pt = a * (i + .5) * ds; z = -pt[1]; h = max(cap(z, lean, so, w, model) * ds, 1e-9); ax = max(rub * (.8 * so["c"] + so["g"] * z * math.tan(R(so["phi"]))) * 2.4 * w * ds, 1e-9); k = len(cols)
        add(pt, nf - a * math.tan(de), h); add(pt, -nf, h); add(pt, -a, ax); add(pt, a, ax); r = np.zeros(1 + 4 * n); r[k:k + 2] = 1 / h; r[k + 2:k + 4] = 1 / ax; Au.append(r); bu.append(1)
    c = np.zeros(len(cols)); c[0] = -1; r = linprog(c, A_ub=np.array(Au), b_ub=bu, A_eq=np.array(cols).T, b_eq=[0, 0, 0], bounds=[(0, u) for u in ub], method="highs"); return 0. if r.status else float(r.x[0])
def way_b(so, L, wf, lean, rub, up=5., n=50):
    s = (np.arange(n) + .5) * L / n; ds = L / n; sl = math.sin(R(lean)); z = s * sl; w = np.array([wf(L - q) for q in s]); K = math.tan(R(45 + so["phi"] / 2)) ** 2
    p = (3 * K * so["g"] * z + np.minimum(3 + .5 * z / w, 9) * so["c"]) * w * ds; ax = rub * float(((.8 * so["c"] + so["g"] * z * math.tan(R(so["phi"]))) * 2.4 * w * ds).sum()); mu = rub * math.tan(R(so["phi"])); a = R(lean - 90)
    side, out = abs(math.cos(R(up) - a)), max(0., math.sin(R(up) + a)); best = min([float(p.sum())] + [float((p * np.abs(s - x)).sum() / abs(x)) for x in np.concatenate([np.linspace(-2 * L, -.1 * L, 12), np.linspace(.04 * L, 3 * L, 60)])])
    T1 = best / max(side, .05); net = out - .5 * mu * side; T2 = ax / net if net > 1e-3 else 1e9; return 1 / math.sqrt(1 / T1 ** 2 + 1 / T2 ** 2)
def hold(so, sh, L, lean, which=None):
    """leaning: middle of wedge (way_a) and Broms (way_b). Upright: the project's stick method (kedge/soil/stick.py): best = Brinch Hansen pressure, dry sand x 1.5, low = Broms"""
    if L < .012: return 0.
    L2 = L - sh["fluke"] if "fluke" in sh else L                  # flukes open only after the spike has slid back about their own length
    wf = sh["w"] if "fluke" not in sh else (lambda s: .034 if .017 < s < .035 else .010)
    if L2 < .012: return 0.
    if which == "low": return way_b(so, L2, wf, lean, sh["rub"])
    if lean == 90: return way_a(so, L2, wf, lean, sh["rub"], model="hansen") * (1.5 if so["c"] < 400 else 1)
    return math.sqrt(max(way_a(so, L2, wf, lean, sh["rub"]), 1e-3) * max(way_b(so, L2, wf, lean, sh["rub"]), 1e-3))
def soils(gr, N=24, seed=3):
    q0, lo, hi, cl = GROUND[gr]; r = np.random.default_rng(seed); o = []
    for _ in range(N):
        so, _k = draw(r, cl); u = r.beta(2.2, 2.2); q = q0 * ((hi / q0) ** (2 * u - 1) if u > .5 else (lo / q0) ** (1 - 2 * u))
        if so["c"] > 400: so["c"] *= max(1., q * 1e6 / 48 / so["c"]) ** r.uniform()       # hard soil is also stickier (team B)
        o.append((q, so, dict(rate=r.uniform(.05, .2), side=r.uniform(.01, .05))))
    return o
def pct(v): return [float(x) for x in np.percentile(v, (10, 50, 90))]
def bend(sh, Fs, side=.3):
    """MPa while it goes in at 45 degrees: a sideways push of 0.3 x the force (GUESS) at the point, arm = the part still outside"""
    return max(side * F * max(LEN - (i + 1) * 5e-4, 0) for i, F in enumerate(Fs)) / sh["W"] / 1e6
def job(a):
    gr, nm, eff, bank = a; sh = shapes()[nm]; E = eff * .5 * M * V * V; o = {}
    for lean, sl in ((90, 1.), (135, math.sin(R(45)))):
        d = [min(depth(gr, q, sh, E, M, sl, **kw), bank if lean == 135 else LEN) for q, so, kw in soils(gr)]; o[f"depth {lean}"] = pct(d); D = list(zip(soils(gr), d)); h = pct([hold(so, sh, L, lean) for (q, so, kw), L in D]); lo = pct([hold(so, sh, L, lean, "low") for (q, so, kw), L in D])[0]
        o[f"hold {lean}"] = [min(h[0], lo), h[1], h[2] * (1.3 if lean == 90 else 1)]
    o["bend"] = bend(sh, depth(gr, GROUND[gr][0], sh, E, M, math.sin(R(45)), full=True)[2]); o["bend high"] = bend(sh, depth(gr, GROUND[gr][2], sh, E, M, math.sin(R(45)), full=True)[2])
    d, F, _ = depth(gr, GROUND[gr][0], sh, E, M, 1., full=True); o["best depth"], o["peak"] = d, F; return gr, nm, o
def energy_height(h, E=M * G * H): return E / G / h               # kg for the same energy
def table(eff=1., bank=LEN):
    """eff: share of the energy that arrives. bank: on a 45 degree bank the body touches the slope first, so the spike goes in at most 64 mm"""
    from multiprocessing import Pool
    J = [(g, n, eff, bank) for g in GROUND for n in shapes()]
    with Pool() as p: r = p.map(job, J, chunksize=1)
    T = {}; [T.setdefault(g, {}).__setitem__(n, o) for g, n, o in r]; return T

if __name__ == "__main__":
    T = table(); f = lambda v, k=1: "%.0f (%.0f-%.0f)" % (v[1] * k, v[0] * k, v[2] * k)
    for key, k in (("depth 90", 1e3), ("depth 135", 1e3), ("hold 90", 1), ("hold 135", 1)):
        print("\n" + {"depth 90": "depth in mm, upright", "depth 135": "depth ALONG the spike in mm, 45 degrees", "hold 90": "level pull in N, spike upright", "hold 135": "level pull in N, tail leans 45 degrees toward the rover"}[key]); print(" " * 34 + "".join("%24s" % g for g in T))
        for n in shapes(): print("%-34s" % n + "".join("%24s" % f(T[g][n][key], k) for g in T))
    print("\nbending while it enters at 45 degrees, MPa: middle ground / hardest ground of the class"); [print("%-34s" % n + "".join("%24s" % ("%.0f / %.0f" % (T[g][n]["bend"], T[g][n]["bend high"])) for g in T)) for n in shapes()]
    T2 = table(.85, .064); print("\nTHE DROP TEST: 85 % of the energy arrives (guess), bank: at most 64 mm")
    for key, k in (("depth 90", 1e3), ("hold 90", 1), ("depth 135", 1e3), ("hold 135", 1)): print("  " + key); [print("  %-32s" % n + "".join("%24s" % f(T2[g][n][key], k) for g in T2)) for n in shapes()]
    print("\npeak force, N, best guess"); [print("%-34s" % n + "".join("%24.0f" % T[g][n]["peak"] for g in T)) for n in shapes()]
    q = "settled soil, 1.0 MPa"; S = shapes()["spike 10 mm"]
    out = dict(T=T, test=T2, heights={}); print("\nsame energy, other height (10 mm spike, 1.0 MPa)")
    for h in (2.65, 2.0, 1.5, 1.0):
        m = energy_height(h); a = depth(q, 1., S, M * G * H, m); b = depth(q, 1., S, M * G * h, M); s1 = depth("dry sand", .24, S, M * G * H, m); out["heights"][h] = [m, math.sqrt(2 * G * h), a, M * G * h, b, s1]
        print("  %.2f m: %.1f m/s, %.0f g for the full %.1f J -> %.0f mm (dry sand %.0f). With 255 g only %.1f J -> %.0f mm" % (h, math.sqrt(2 * G * h), 1e3 * m, M * G * H, 1e3 * a, 1e3 * s1, M * G * h, 1e3 * b))
    json.dump(out, open(HERE + "/hammer.json", "w"), indent=1)
