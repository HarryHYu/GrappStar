"""Reviewer's own power sums. Scatter = sd of ln(pull) between pulls of the same piece. python power.py"""
import numpy as np, math
from scipy import stats
rng = np.random.default_rng(11)
def nct(n, sd, eff, a=.05):                       # paired or one sample t, two sided
    nc = eff/(sd/math.sqrt(n)); t = stats.t.ppf(1-a/2, n-1); return stats.nct.sf(t, n-1, nc)+stats.nct.cdf(-t, n-1, nc)
def mw(n, sd, ratio, N=2000):
    a, b = rng.normal(0, sd, (N, n)), rng.normal(math.log(ratio), sd, (N, n)); return (stats.mannwhitneyu(a, b, axis=1, alternative='two-sided', method='asymptotic' if n > 12 else 'exact').pvalue < .05).mean()
def need(f, target=.8, lo=3):
    for n in range(lo, 400):
        if f(n) >= target: return n
    return None
if __name__ == '__main__':
    S = (.2, .3, .4); Rr = (1.25, 1.5, 2., 3.)
    print('A 10 pulls a shape, places drawn freely (rank test, report 11.2 and T2): chance to find a true ratio'); print('  scatter', *['x%.2f' % r for r in Rr])
    for s in S: print('  %.0f %%   ' % (100*s), *['%4.0f %%' % (100*mw(10, s, r)) for r in Rr])
    print('B 10 rounds in pairs (t test on ln ratio, sd x sqrt 2)')
    for s in S: print('  %.0f %%   ' % (100*s), *['%4.0f %%' % (100*nct(10, s*2**.5, math.log(r))) for r in Rr], ' 95 %% range: x/ %.2f' % math.exp(stats.t.ppf(.975, 9)*s*2**.5/10**.5))
    print('C pulls a shape for 80 % (pairs)', {(int(s*100), r): need(lambda n: nct(n, s*2**.5, math.log(r))) for s in S for r in Rr})
    print('D the big plan: 6 strips x 8 pairs. Shape effect changes from strip to strip by tau (they guess 0.05) and half to half (0.10); chance to see x1.25 | to see 0.81')
    for s in (.25, .3, .4):
        r = []
        for tau in (.05, .15, .25): v = tau**2+.1**2/2+2*s*s/8; r.append('tau %.2f: %2.0f | %2.0f %%' % (tau, 100*nct(6, v**.5, math.log(1.25)), 100*nct(6, v**.5, -math.log(.81))))
        print('  scatter %.0f %% ' % (100*s), '  '.join(r))
    print('E number of strips for 80 % at x1.25 with tau 0.15:', {int(100*s): need(lambda n: nct(n, (.15**2+.005+s*s/4)**.5, math.log(1.25))) for s in (.25, .3, .4)})
    print('F yes / no tests: drills in 0 of 10 -> true rate up to %.0f %%; tell 30 %% from 85 %% (Fisher) with n each:' % (100*stats.beta.ppf(.975, 1, 10)), end=' ')
    for n in (5, 8, 10, 15):
        a, b = rng.binomial(n, .3, 3000), rng.binomial(n, .85, 3000); d = {}; print(n, '%.0f %%' % (100*np.mean([d.setdefault((x, y), stats.fisher_exact([[x, n-x], [y, n-y]])[1]) < .05 for x, y in zip(a, b)])), end='; ')
    print()
