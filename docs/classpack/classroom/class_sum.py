"""Counting rule for the class, and how often a class sees a clear answer.  python class_sum.py -> class_sum.txt
CALCULATED, the spread is GUESSED (one pull 30 %, boxes 20 %). Pairs count as independent, which they are only roughly: the same hands, the same box."""
import numpy as np; from math import comb; g = np.random.default_rng(1); o = []; N = 20000
def limit(n):                                           # smallest k with chance under 5 % for "k or more of n the same", both directions together
    for k in range(n//2+1, n+1):
        if 2*sum(comb(n, i) for i in range(k, n+1))/2**n < .05: return k
    return None
LIM = {n: limit(n) for n in range(1, 22)}; o.append("pairs with a winner: needed for a clear answer (chance alone under 5 of 100): "+", ".join(f"{n}: {k}" for n, k in LIM.items() if k))
def run(ratio, rounds, groups=7, step=.05, spread=.3, box=.2, same=.1):
    b = np.exp(g.normal(0, box, (N, groups, 1))); v = lambda m: np.minimum(5, np.round(m*b*np.exp(g.normal(0, spread, (N, groups, rounds)))/step)*step); a, p = v(.6), v(.6*ratio)
    w = (p-a >= same-1e-9).sum((1, 2)); q = (a-p >= same-1e-9).sum((1, 2)); L = np.array([99 if n == 0 or LIM[n] is None else LIM[n] for n in range(22)]); return (w >= L[w+q]).mean(), (q >= L[w+q]).mean(), (groups*rounds-w-q).mean()
for sp in (.3, .5):
    for rounds in (2, 3):
        for ratio in (1., 1.2, 1.5, 1.8, 2.5): w, q, t = run(ratio, rounds, spread=sp); o.append(f"spread {sp:.0%}, 7 groups, {rounds} rounds, plough holds {ratio} times the stick: clear 'plough' {100*w:.0f} of 100, clear 'stick' {100*q:.0f}, on average {t:.1f} pairs the same")
w = [np.mean(((a := .6*(b := np.exp(g.normal(0, .2, (N, 1))))*np.exp(g.normal(0, .3, (N, 2)))) is not None) & ((1.08*b*np.exp(g.normal(0, .3, (N, 2)))-a) >= .1).all(1))]; o.append(f"one group, 2 pairs, 1.8 times: plough wins both in {100*w[0]:.0f} of 100. With no difference at all, two pairs still name the same winner in up to 50 of 100")
print("\n".join(o)); open("class_sum.txt", "w").write("\n".join(o)+"\n")
