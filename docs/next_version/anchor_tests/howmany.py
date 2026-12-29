"""How many pulls are needed to see a difference of 30 %?  python howmany.py   (a few seconds)
Scatter, assumed: 8 pairs of one timber and one steel road post at the same depth in the same prepared soil, not repeated pulls (report 405-1; the pairs stand in kedge/soil/stick.py).
A garden may be better or worse, so the first ten pulls of your own replace this number."""
import math, numpy as np
from scipy import stats
PAIRS = [(1.32, 1.28), (2.24, 1.46), (2.74, 2.17), (4.08, 5.54), (1.20, .86), (2.71, 1.10), (2.92, 2.51), (5.47, 4.81)]
def scatter(): return math.sqrt(np.mean([math.log(a / b) ** 2 / 2 for a, b in PAIRS]))
def by_formula(ratio, sd, n):
    """chance to see it (two sided, 5 %), n rounds, both pieces in every round; sd = scatter of one pull on the log scale"""
    s = sd * math.sqrt(2); t = stats.t.ppf(.975, n - 1); nc = abs(math.log(ratio)) / s * math.sqrt(n); return 1 - stats.nct.cdf(t, n - 1, nc) + stats.nct.cdf(-t, n - 1, nc)
def by_dice(ratio, sd, n, tries=20000, seed=3):
    r = np.random.default_rng(seed); d = r.normal(math.log(ratio), sd * math.sqrt(2), (tries, n)); return float((abs(d.mean(1) / d.std(1, ddof=1) * math.sqrt(n)) > stats.t.ppf(.975, n - 1)).mean())
def need(ratio, sd, chance=.8): return next(n for n in range(3, 400) if by_formula(ratio, sd, n) >= chance)
if __name__ == "__main__":
    s = scatter(); print(f"scatter of one pull, from the pairs: {100 * s:.0f} %")
    for sd in (.15, .20, .25, round(s, 2)): print(f"scatter {100 * sd:.0f} %: rounds needed for 30 % difference {need(1.3, sd)}, for 50 % {need(1.5, sd)}, for double {need(2, sd)};  10 rounds see 30 % in {100 * by_formula(1.3, sd, 10):.0f} of 100 tries (dice: {100 * by_dice(1.3, sd, 10):.0f}), 5 rounds in {100 * by_formula(1.3, sd, 5):.0f}")
