"""How sure is it when much less is tested than planned?   python less.py > less.txt     CALCULATED, seconds. Numbers of LESS.md. Garden: t range on the logs of the pairs, as docs/report/paper/experiment/one_morning.py. Drill: exact 95 % range for a count (Clopper and Pearson)."""
import math
from scipy import stats
S = .28          # scatter of one pull, assumed: pairs of one timber and one steel road post of others (docs/next_version/anchor_tests/howmany.py)


def factor(n, s=S, pair=True): return math.exp(stats.t.ppf(.975, n - 1) * s * (2 ** .5 if pair else 1) / n ** .5)
def sees(r, n, s=S): t = stats.t.ppf(.975, n - 1); nc = abs(math.log(r)) / (s * 2 ** .5) * n ** .5; return 100 * float(1 - stats.nct.cdf(t, n - 1, nc) + stats.nct.cdf(-t, n - 1, nc))
def all_one_way(r, n, s=S): return 100 * stats.norm.cdf(math.log(r) / (s * 2 ** .5)) ** n
def count(k, n): return (0. if k == 0 else 100 * float(stats.beta.ppf(.025, k, n - k + 1)), 100. if k == n else 100 * float(stats.beta.ppf(.975, k + 1, n - k)))


if __name__ == "__main__":
    print("GARDEN, 95 % range of a ratio of two pieces: result divided and multiplied by. And how often the range shows a real difference, of 100")
    for n in (5, 6, 8, 12): print(f"   {n:2d} rounds: " + "   ".join(f"scatter {100*s:.0f} %: {factor(n, s):.2f}, sees 1.25 x in {sees(1.25, n, s):.0f}, 1.5 x in {sees(1.5, n, s):.0f}, 2 x in {sees(2, n, s):.0f}" for s in (.20, S, .35)))
    print(f"   one piece, 6 pulls: its typical hold in this garden on this day, divided and multiplied by {factor(6, pair=False):.2f}")
    print(f"   6 of 6 rounds the same way: by luck {100 * 2 / 64:.0f} of 100; if one really holds 1.5 x: {all_one_way(1.5, 6):.0f}, 2 x: {all_one_way(2, 6):.0f}")
    print("DRILL, so often it may really go in at that place, of 100 (95 % range)")
    for k, n in ((3, 3), (2, 3), (1, 3), (0, 3), (10, 10), (5, 10), (0, 10)): a, b = count(k, n); print(f"   {k:2d} of {n:2d}: {a:.0f} to {b:.0f}")
