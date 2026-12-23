"""Low case = my sum (bite.py), high case = the sum of the second opinion (docs/review/attack_dart/evidence/bite_own.py and bite_compare.py on helper/attack-dart 82e16e2), rebuilt here for the new ends.
Judged at ONE place: does a TURNING drill get past 20 mm at a given push? No averaging. Run: python second.py (seconds)"""
from bite import *
G_ = (20, 150, 300, 500, 1000); N = 20000
def high(nm, soil, own):
    """push = hardness x core area x R - thread pull; R = what turning leaves: 0.1 to 0.5 in earth, 0.06 to 0.3 in damp sand (guessed there); thread pull 0.15 to 0.6 of 0.8 c.
    own: their hardness from the stickiness; else the measured book hardness, halved in the top 2 cm"""
    r = np.random.default_rng(3); U = lambda a, b: r.uniform(a, b, N); LU = lambda a, b: np.exp(r.uniform(math.log(a), math.log(b), N)); d = DES[nm]
    k = (S >= 1.5) & (S <= 20); core = np.maximum.accumulate(math.pi / 4 * d["c"] ** 2)[k]
    if d["cut"]: core = np.where(S[k] > 0, 4.9 ** 2 * math.pi / 4, 0)                         # their sum knows no cutting: the whole core pushes at once
    if d["wire"]: core = np.where(S[k] < d["wl"], d["wire"], core)
    out = np.where((S < d["wl"]) & (d["wire"] > 0), 2 * d["wr"] + (1 if d["wire"] < 2 else 3.2), d["o"]); cyl = np.cumsum(math.pi * out * .5)[k]
    lo, hi, p0, p1, rr = {"dug bed": (1, 3, 25, 31, (.1, .5)), "settled loam": (3, 8, 27, 33, (.1, .5)), "damp sand": (.5, 2, 32, 38, (.06, .3))}[soil]; R_ = LU(*rr); part = U(.15, .6)
    if own: c = U(lo, hi) * 1e3; ph = np.radians(U(p0, p1)); Nq = np.exp(math.pi * np.tan(ph)) * np.tan(math.pi / 4 + ph / 2) ** 2; q = (c * (Nq - 1) / np.tan(ph) * U(1.3, 2) + 16e3 * .004 * Nq * 1.5) * 1e-6; tau = .8 * c * 1e-6 + 64e-6 * np.tan(ph)
    else: q = LU(*{"dug bed": (.1, .5), "settled loam": (.3, 1.1), "damp sand": (.012, .16)}[soil]); tau = .8 * (q / U(25, 50))
    w = (q[:, None] * core[None] * R_[:, None] - (part * tau)[:, None] * cyl[None]).max(1); return [100 * float(np.mean(w <= g * .00981)) for g in G_], float(np.median(w))
if __name__ == "__main__":
    print("share of tries (%) in which one turning drill passes 20 mm, at 20 / 150 / 300 / 500 / 1000 g along the drill, 45 degrees")
    for soil in ("dug bed", "settled loam", "damp sand"):
        print("== " + soil)
        for n in DES:
            sh = [[share_in(*job((n, soil, k, t))[1:], g * .00981, 20) for g in G_] for k in (0, 1) for t in (True, False)]; a = np.array(sh); h1, w1 = high(n, soil, True); h2, w2 = high(n, soil, False)
            print(f"  {n:40s} LOW (mine) " + "  ".join(f"{x:.0f}-{y:.0f}" for x, y in zip(a.min(0), a.max(0))) + "   | HIGH (theirs), own hardness " + " ".join(f"{x:.0f}" for x in h1) + ", book hardness " + " ".join(f"{x:.0f}" for x in h2) + f" | push needed, middle: {w1:.2f} / {w2:.2f} N")
    print("check against their file, today's drill, 1.3 to 1.8 N = about 160 g: bed 99 and 76, loam 64 and 43")
