"""How many strips? A power calculation by invented experiments (no soil in it, only luck). Writes power.json. Needs numpy, scipy. Under a minute.
One strip has two halves (dug, left), each half has 4 pairs peg / screw. In logarithms one pull = size + state + shape + luck.
Spread of single pulls: sd. The advantage of the screw itself also changes a bit from half to half (0.10) and from strip to strip (0.05). GUESSED;
the pilot measures sd. Test: mean log ratio of every strip, one sample t test over the strips (the honest unit), two sided 5 %."""
import json, os
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(1)
def sim(strips, sd, eff, n=20000, h=.10, s=.05, m=np.log(1.25)):
    d = eff + rng.normal(0, s, (n, strips)) + rng.normal(0, h, (n, strips, 2)).mean(2) + rng.normal(0, sd * 2 ** .5, (n, strips, 8)).mean(2)
    a, e = d.mean(1), d.std(1, ddof=1) / strips ** .5; t = stats.t.ppf(.975, strips - 1); t9 = stats.t.ppf(.95, strips - 1)
    return float((abs(a) > t * e).mean()), float(((a - t9 * e > -m) & (a + t9 * e < m)).mean())
def by_formula(strips, sd, eff, h=.10, s=.05):
    v = s * s + h * h / 2 + 2 * sd * sd / 8; nc = eff / (v / strips) ** .5; t = stats.t.ppf(.975, strips - 1); return float(stats.nct.sf(t, strips - 1, nc) + stats.nct.cdf(-t, strips - 1, nc))
if __name__ == "__main__":
    out = []
    print("strips pulls  sd    chance to see a real +20 % / +25 % / +30 %  (second way: formula)   chance to show 'practically the same' when it is the same   false alarm")
    for k in (4, 5, 6, 8, 10):
        for sd in (.15, .20, .25, .30, .40):
            p = [sim(k, sd, np.log(x))[0] for x in (1.2, 1.25, 1.3)]; f = [by_formula(k, sd, np.log(x)) for x in (1.2, 1.25, 1.3)]; fa, eq = sim(k, sd, 0)
            out.append(dict(strips=k, level_pulls=16 * k, sd=sd, power20=p[0], power25=p[1], power30=p[2], formula25=f[1], same=eq, false_alarm=fa))
            print(f"{k:4d} {16*k:6d}  {sd:.2f}   {p[0]:.2f} / {p[1]:.2f} / {p[2]:.2f}   ({f[0]:.2f} / {f[1]:.2f} / {f[2]:.2f})   {eq:.2f}   {fa:.3f}")
    json.dump(out, open(os.path.join(HERE, "power.json"), "w"), indent=0)
