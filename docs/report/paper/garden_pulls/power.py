"""What can 12 rounds of three pieces say?  python3 power.py > power.txt   (invented experiments, a few seconds)
Rule of docs/next_version/anchor_tests/first_numbers/from_phone.py: two ratios, screw / thick stick and screw / middle stick, each with a 95 % range from the logarithms of the rounds.
yes = clearly more than the middle stick. no = clearly less than the thick one, and not clearly more than the middle one. between = both. muddle = the rest.
The true ratio thick / middle is the calculated one, 1.21. "In between" = half way on the logarithm. Scatter = of one single pull, on the logarithm."""
import numpy as np
from scipy import stats
THICK, N = 1.21, 12
def run(screw, sd, n=N, tries=40000, seed=5):
    r = np.random.default_rng(seed); g = np.log(np.array([THICK, screw, 1.0])); x = r.normal(g, sd, (tries, n, 3)); t = stats.t.ppf(.975, n - 1); out = []
    for other in (0, 2): d = x[:, :, 1] - x[:, :, other]; m, h = d.mean(1), t * d.std(1, ddof=1) / n ** .5; out.append((m - h > 0, m + h < 0))
    (more_thick, less_thick), (more_mid, less_mid) = out; between = less_thick & more_mid; yes = more_mid & ~between; no = less_thick & ~between
    return [100 * v.mean() for v in (yes, no, between, ~(yes | no | between))]
def width(sd, n=N): return np.exp(stats.t.ppf(.975, n - 1) * sd * 2 ** .5 / n ** .5)
if __name__ == "__main__":
    print(f"{N} rounds, of 100 invented gardens: yes / no / between / muddle\nscatter of one pull | range: found ratio times and divided by | full thread counts | half way | only the core counts | screw 1.5 times the thick stick")
    for sd in (.15, .20, .28, .40): print(f"{100*sd:.0f} % | {width(sd):.2f} | " + " | ".join(" / ".join(f"{v:.0f}" for v in run(s, sd)) for s in (THICK, THICK ** .5, 1.0, 1.5 * THICK)))
    print("rounds needed so that the right answer comes in 80 of 100 gardens (full thread counts):")
    for sd in (.15, .20, .28, .40): print(f"   scatter {100*sd:.0f} %:", next(n for n in range(4, 400) if 1 - stats.nct.cdf(stats.t.ppf(.975, n - 1), n - 1, np.log(THICK) / (sd * 2 ** .5) * n ** .5) >= .8))
