"""How many strips? A power calculation by invented experiments (no soil in it, only luck). Writes power.json. Needs numpy, scipy. Under a minute.
In logarithms one pull = place + pin + luck. In one strip the screw is set against the full peg in 4 pairs (2 sizes, 2 halves), and against the thin peg in 4 pairs.
THREE GUESSES: sd, the luck of a single pull. tau, how much the advantage of the screw itself changes from strip to strip. 0.10 the same from half to half.
A trial with one kind of peg shows only sd. So the plan looks at the SPREAD of the strips after 5 strips, never at the ratio, and goes to 10 or 14 strips.
Tests: one sample t test over the strips (one strip = one observation), two sided 5 %."""
import json, os
import numpy as np
from scipy import stats
from design import *
HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(1); CO = json.load(open(os.path.join(HERE, "predictions.json")))["core_over_out"]
def strips_(n, k, sd, tau, screw, h=.10):
    """log ratios screw / full peg and screw / thin peg of k strips in n experiments. screw: true ratio to the full peg. The 16 mm peg is in both, as in the garden"""
    e = lambda: rng.normal(0, sd, (n, k, 2)); p12, p16, p24, s16, s24 = e(), e(), e(), e(), e(); t = rng.normal(0, tau, (n, k, 1)) + rng.normal(0, h, (n, k, 2)) + np.log(screw)
    return ((s16 - p16 + t) + (s24 - p24 + t)).mean(2) / 2, ((s16 - p12 + t) + (s24 - p16 + t)).mean(2) / 2 - np.log(CO)
def sig(d, k): a = d[:, :k]; m = a.mean(1); return m, abs(m) > stats.t.ppf(.975, k - 1) * a.std(1, ddof=1) / k ** .5
def trial(sd, tau, screw, n=20000):
    W, C = strips_(n, MORE, sd, tau, screw); s5 = ((W[:, :CHECK].var(1, ddof=1) + C[:, :CHECK].var(1, ddof=1)) / 2) ** .5; more = s5 > SPREAD; o = {}
    for q, d in (("full", W), ("thin", C)): a, b = sig(d, STRIPS), sig(d, MORE); o[q] = [float(a[1].mean()), float(b[1].mean()), float(np.where(more, b[1], a[1]).mean())]
    return o, float(more.mean())
def names(sd=.25, tau=.15, n=20000):
    """which name does the plan give when the true ratio screw / full peg is r"""
    for r in (1, .95, .9, .85, CO, .75):
        W, C = strips_(n, MORE, sd, tau, r); more = ((W[:, :CHECK].var(1, ddof=1) + C[:, :CHECK].var(1, ddof=1)) / 2) ** .5 > SPREAD; g = lambda d: [np.where(more, b, a) for a, b in zip(sig(d, STRIPS), sig(d, MORE))]
        (m, w), (q, c) = g(W), g(C); less, over = w & (m < 0), c & (q > 0); print(f"true ratio {r:.2f}: 'outside width' {100*np.mean(over & ~w):.0f} %, 'only the core' {100*np.mean(less & ~c):.0f} %, 'between' {100*np.mean(less & over):.0f} %, not decided {100*np.mean(~w & ~c):.0f} %")
def formula(k, sd, tau, e, h=.10): v = tau ** 2 + h * h / 2 + 2 * sd * sd / 4; nc = abs(e) / (v / k) ** .5; t = stats.t.ppf(.975, k - 1); return float(stats.nct.sf(t, k - 1, nc) + stats.nct.cdf(-t, k - 1, nc))
if __name__ == "__main__":
    out = []; print(f"Thin peg / full peg by the formula: {CO:.3f}. Chance with 10 strips | 14 strips | the plan (10 or 14)   (second way: formula for 10, 14)")
    for sd in (.20, .25, .30, .40):
        for tau in (.05, .15, .25):
            a, m = trial(sd, tau, CO); b, _ = trial(sd, tau, 1.); f = [formula(k, sd, tau, np.log(CO)) for k in (STRIPS, MORE)]
            out.append(dict(sd=sd, tau=tau, goes_to_14=m, core_true_sees_less_than_full_peg=a["full"], width_true_sees_more_than_thin_peg=b["thin"], false_alarm_full=b["full"], false_alarm_thin=a["thin"], formula=f))
            j = lambda x: " ".join(f"{100*q:3.0f} %" for q in x); print(f"sd {sd:.2f} tau {tau:.2f}: only the core counts, sees screw < full peg {j(a['full'])}   ({100*f[0]:.0f}, {100*f[1]:.0f})   outside counts, sees screw > thin peg {j(b['thin'])}   goes to 14: {100*m:.0f} %   false alarms {100*b['full'][2]:.1f} %, {100*a['thin'][2]:.1f} %")
    names(); json.dump(out, open(os.path.join(HERE, "power.json"), "w"), indent=0)
