"""One free hour in the garden, one adult: what is worth pulling?   python3 one_hour.py > one_hour.txt   (about a minute, fixed seeds)
CALCULATED from guesses, INVENTED gardens. Nobody has pulled a piece yet.
Clock: everything else is done the day before, pulls begin at minute 10 to 13, no new pull after minute 50. One pull takes 4.5 to 8 minutes and half to one more until the next (two readers who played this page with a clock, three who played the garden mornings), one in 10 is spoiled. All guessed.
The first page had a practice pull and the scale check in the hour: the quick reader got 5 good pulls, the slow one, helper ten minutes late, only 3. So both went out of the hour.
One pull = true value x e^(scatter x normal random number)."""
import math
import numpy as np
from garden_analyse import T975, T985
import predict as A
PLAN, LEAST, G = 7, 5, 9.81                                     # seven pulls are planned, the clock ends the hour, fewer than five good ones: no answer
def side(kg, limit):
    """the rule for a pencil: all pulls on one side of the limit"""
    n = len(kg); up = sum(x > limit for x in kg); return "few" if n < LEAST else "high" if up == n else "low" if not up else "open"
def clock(N=100000, seed=2, late=0., slow=0., first=11.5):
    """of 100 hours: at least so many good pulls are done"""
    r = np.random.default_rng(seed); got = np.zeros(N, int); t = r.uniform(first - 1.5, first + 1.5, N) + late
    for _ in range(PLAN): d = r.uniform(4.5 + slow, 8, N); go = t <= 50; t = np.where(go, t + d + r.uniform(.5, 1, N), 99.); got += go & (r.random(N) > 1 / 10)
    return {k: 100 * float((got >= k).mean()) for k in (4, 5, 6, 7)}, got
def sums(soil, wide=1., n=400, seed=5, piece="thick_stick"):
    """kg by our two sums, in the grounds that we call by this name. wide = 2: the strength of the ground may also be half or double"""
    r = np.random.default_rng(seed); o = A.Q.outline(piece); w = lambda z: 2e-3 * o(z * 1e3); L = A.Q.UP[piece]["deep"] / 1e3; S = [(c * math.exp(r.uniform(-1, 1) * math.log(wide)), p, g) for c, p, g in A.ST.soils(soil, n, seed)]
    return [np.array([A.balance(L, w, s, m, 24)[0] for s in S]) / G * (A.ST.BEST.get(soil, 1) if m == "hansen" else 1) for m in ("hansen", "broms")]
def limit(soil):
    """the kilos in the gap between our two sums, half way as a factor: over the largest of the low sum, under the smallest of the high one"""
    a, b = sums(soil); return math.sqrt(a.min() * b.max())
def level(true, lim, sd, got, seed=7):
    """verdicts for gardens with these true kilos: of 100 high, low, open, too few"""
    r = np.random.default_rng(seed); o = dict(high=0, low=0, open=0, few=0); N = 6000
    for i in range(N): o[side(np.minimum(true[i % len(true)] * np.exp(sd * r.standard_normal(got[i])), 15), lim)] += 1
    return {k: 100 * v / N for k, v in o.items()}
def ratio(true, sd, n, two=False, N=40000, seed=9):
    """a pair of pieces, n whole rounds, one look: of 100 clear and right, clear and wrong"""
    r = np.random.default_rng(seed); d = math.log(true) + sd * 2 ** .5 * r.standard_normal((N, n)); m, s = d.mean(1), d.std(1, ddof=1); w = (T985 if two else T975)[n - 1] * s / n ** .5; up, dn = m - w > 0, m + w < 0
    return (100 * float(up.mean()), 100 * float(dn.mean())) if true > 1 else (0., 100 * float((up | dn).mean()))
if __name__ == "__main__":
    print("CALCULATED, invented gardens. Nothing was measured.\n"); C, got = clock(); print("1. HOW MANY PULLS FIT. Of 100 hours, at least so many good pulls: " + ", ".join(f"{k}: {v:.0f}" for k, v in C.items()))
    for n_, a_ in (("a slow pair, 6 to 8 minutes a pull", dict(slow=1.5)), ("the adult 10 minutes late, everything laid out", dict(late=3.)), ("the adult 10 minutes late and slow", dict(late=3., slow=1.5)), ("the adult 20 minutes late", dict(late=13.)), ("nothing done the day before", dict(late=20.))): print(f"   {n_:50s}" + ", ".join(f"{k}: {v:.0f}" for k, v in clock(**a_)[0].items()))
    print("\n2. COMPARING TWO PIECES. Half of the pulls for each. Of 100 gardens: clear and right / clear and wrong. One pull scatters by 20, 28, 40 %")
    for t, w in ((1.21, "our own guess, thick against middle stick, screw against middle stick"), (1.4, ""), (1.7, "screw against middle stick straight up, guess"), (1., "no difference")):
        for n, two, name in ((3, 0, "one hour, 3 pairs"), (4, 0, "one hour, 4 pairs"), (6, 1, "one morning, 6 rounds"), (12, 1, "two mornings, 12 rounds, first look")): print(f"   true {t:.2f}, {name:36s}" + "   ".join("%3.0f / %3.1f" % ratio(t, sd, n, two) for sd in (.2, .28, .4)) + (f"   {w}" if n == 3 else ""))
    print(f"\n3. ONE PIECE, THE THICK STICK, {PLAN} PULLS: WHICH OF OUR TWO SUMS IS NEARER? Middle kg of each sum, all grounds of that name, and the limit between them")
    for s, name in (("bed_dug", "dug bed"), ("loam_settled", "settled soil"), ("lawn_hard", "firm lawn")): a, b = sums(s); print(f"   {name:13s} high sum {np.median(a):5.1f} ({a.min():.1f} to {a.max():.1f})   low sum {np.median(b):5.1f} ({b.min():.1f} to {b.max():.1f})   limit {limit(s):.1f}")
    lim = limit("loam_settled"); print(f"\n   Settled soil, limit {lim:.1f} kg. Of 100 hours: right / wrong / open / too few pulls")
    for wide, tx in ((1., "the ground is as strong as we assume"), (2., "the ground may be half or twice as strong")):
        H, L = sums("loam_settled", wide)
        for sd in (.2, .28, .4): h, l = level(H, lim, sd, got), level(L, lim, sd, got); print(f"   {tx:43s} scatter {100 * sd:.0f} %: high sum true {h['high']:3.0f} / {h['low']:4.1f} / {h['open']:3.0f} / {h['few']:3.0f}   low sum true {l['low']:3.0f} / {l['high']:4.1f} / {l['open']:3.0f} / {l['few']:3.0f}")
    for f in (.8, 1., 1.25): v = level([lim * f], lim, .28, got); print(f"   the truth is {lim * f:.1f} kg, {'on' if f == 1 else 'near'} the limit, 28 %: high {v['high']:.0f}, low {v['low']:.0f}, open {v['open']:.0f}, too few {v['few']:.0f}")
    print("\n4. HOW WELL IS THE HOLD OF ONE PIECE KNOWN (95 % range, divided and multiplied by), 20 / 28 / 40 %"); [print(f"   {n} pulls: " + " / ".join(f"{math.exp(T975[n - 1] * sd / n ** .5):.2f}" for sd in (.2, .28, .4))) for n in (5, 6, 7, 8, 12)]
