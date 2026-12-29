"""The fair experiment on paper: anchors, calculated grams, and the chance to see a difference.
    python design.py      -> design.txt        (needs numpy)
Everything here is CALCULATED (Broms' sum for a short pile in table salt) with ASSUMED spreads of one person's hands."""
import os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# name: width of each row of 5 mm squares, from the salt line down
ANCHORS = {"A wide": [12] * 4, "B middle": [8] * 6, "C deep": [6] * 8, "D waist": [2, 2, 2, 12, 12, 12, 2, 2, 2], "H handle": [3] * 4}
PER_ANCHOR, PER_HANDLE, E = 12, 6, 34.0

def grams(rows, law=None):
    """H (e + L) = integral of 3 g Kp z B(z) (L - z) dz"""
    g, phi = 12.5, 33.0; kp = (1 + math.sin(math.radians(phi))) / (1 - math.sin(math.radians(phi)))
    L = 5.0 * len(rows); tot = 0.0
    for r, n in enumerate(rows):
        z = 5.0 * r + (np.arange(50) + 0.5) / 10.0; tot += float((z * (L - z)).sum() / 10.0) * 5.0 * n
    return 3 * g * 1000 * kp * tot * 1e-12 / ((E + L) / 1000) / 9.81 * 1000

def pulls(F, L, n, rng, k=1.0, evening=None):
    """n simulated pulls of an anchor of true force F and depth L, hands k times the assumed spread"""
    x = F * ((L + rng.normal(0, 2.0 * k, n)) / L) ** 3 * np.exp(rng.normal(0, 0.12 * k, n) + rng.normal(0, 0.09 * k, n))
    x = x * (1 - np.abs(rng.normal(0, 0.03 * k, n))) * np.clip(1 - 0.8 * np.tan(np.radians(rng.normal(0, 4.0 * k, n))), 0.5, 1.5)
    if evening is not None: x = x * evening
    return np.round(x + rng.normal(0, 1.0, n))

def share(x, y):
    """of all pairs (one pull of x, one of y): in how many is x larger; a tie counts half"""
    return float(((x[:, None] > y[:, None].T) + 0.5 * (x[:, None] == y[:, None].T)).mean())

def chance(ratio, k=1.0, n=PER_ANCHOR, trials=4000, F=37.0, L=30.0, seed=1):
    """the chance that the rule says 'x holds more' (share >= 0.8) or 'y holds more' (<= 0.2) when truly x = ratio * y"""
    rng = np.random.default_rng(seed); a = b = 0
    for _ in range(trials):
        ev = np.repeat(np.exp(rng.normal(0, 0.10, 2)), n // 2)                 # damp or dry salt on the two evenings: the same for both anchors
        s = share(pulls(F * ratio, L, n, rng, k, ev), pulls(F, L, n, rng, k, ev)); a += s >= 0.8; b += s <= 0.2
    return a / trials, b / trials

def main():
    out = []
    def say(t): out.append(t); print(t)
    say("CALCULATED grams (table salt, thread 34 mm over the salt):")
    for n, r in ANCHORS.items(): say(f"  {n:9s} {max(r) * 5:2d} mm wide, {len(r) * 5:2d} mm deep, {sum(r):2d} squares: {grams(r):5.1f} g")
    say(f"\npulls: {PER_ANCHOR} for each of A to D, {PER_HANDLE} with the handle alone = {4 * PER_ANCHOR + PER_HANDLE}; two evenings")
    say("\nchance that the rule names the stronger one (and the chance that it names the wrong one), 12 pulls each:")
    say("  truly stronger by | hands as assumed | hands 1.5 x worse | hands 2 x worse")
    for ratio in (3.0, 1.5, 1.3, 1.2, 1.0):
        cells = []
        for k in (1.0, 1.5, 2.0):
            a, b = chance(ratio, k); cells.append(f"{100 * a:3.0f} % ({100 * b:.1f} %)")
        say(f"  {ratio:4.1f} x            | " + " | ".join(cells))
    say("  (at 1.0 x both are wrong answers: that row is the chance to be fooled)")
    for n, a, b in (("C deep against A wide (same area)", "C deep", "A wide"), ("D waist against C deep", "D waist", "C deep"), ("C deep against B middle", "C deep", "B middle")):
        rng = np.random.default_rng(2); hits = 0
        for _ in range(3000):
            ev = np.repeat(np.exp(rng.normal(0, 0.10, 2)), PER_ANCHOR // 2)
            hits += share(pulls(grams(ANCHORS[a]), 5 * len(ANCHORS[a]), PER_ANCHOR, rng, 1.5, ev), pulls(grams(ANCHORS[b]), 5 * len(ANCHORS[b]), PER_ANCHOR, rng, 1.5, ev)) >= 0.8
        say(f"{n}: by the sum {grams(ANCHORS[a]) / grams(ANCHORS[b]):.1f} x, seen with 1.5 x worse hands in {100 * hits / 3000:.0f} % of experiments")
    open(os.path.join(HERE, "design.txt"), "w").write("\n".join(out) + "\n")

if __name__ == "__main__": main()
