"""Twelve rounds were pulled, but some films were bad. From how many whole rounds on may there be an answer?   python3 eight_whole.py > eight_whole.txt   (about a minute, fixed seeds)

THE RULE, fixed on 24 December 2026 before any pull: no answer before all 12 planned rounds are pulled. Then an answer when at least NEED of them are whole for each stick, with the range that the whole ones give (few rounds = a wider range). Fewer: a third morning.

The question here: does the wrong answer come out more often with 8 to 11 whole rounds than with 12? One comparison, screw against one stick, invented gardens. One pull = true value x e^(scatter x normal random number).
Bad films in three ways: by chance; more often at the high pulls (above the middle of all pulls of the garden 7 times as often as below); only the high pulls of the screw.
The same two looks as the rule: 97 % range after round 12, from half way on once more with 8 more rounds, where films go bad in the same way."""
import math
import numpy as np
from two_steps import HALF, N1, N2, t_mark
NEED, RATIOS, SCATTER, WAYS = 8, (1.0, 1.2, 1.5), (.20, .28, .40), ("by chance", "more at high pulls", "only high pulls of the screw")
def gardens(ratio, sd, way, tries, seed, share=.12):
    """(logs of the pulls [garden, round, (screw, stick)], which films are good)"""
    r = np.random.default_rng(seed); x = r.standard_normal((tries, N2, 2)) * sd + [math.log(ratio), 0.]; high = x > np.median(x.reshape(tries, -1), 1)[:, None, None]
    p = np.full(x.shape, share) if way == WAYS[0] else np.where(high, 7, 1) * share / 4 if way == WAYS[1] else np.where(high, [4 * share, 0.], 0.)
    return x, r.random(x.shape) >= p
def look(d, good):
    """(whole rounds, low, middle, high) in logs, only from the whole rounds"""
    n = good.sum(1); k = np.maximum(n, 2); m = np.where(good, d, 0).sum(1) / k; s = np.sqrt(np.where(good, (d - m[:, None]) ** 2, 0).sum(1) / (k - 1)); w = np.array([t_mark(max(i, 2)) for i in range(N2 + 1)])[n] * s / np.sqrt(k); return n, m - w, m, m + w
def play(ratio, sd, way, tries=300000, seed=5, all_good=False):
    """for each number of whole rounds of the first 12: (gardens, clear and wrong, clear and right, true ratio outside the range), of 100. Equal pieces: every clear answer is wrong"""
    x, ok = gardens(ratio, sd, way, tries, seed); d = x[:, :, 0] - x[:, :, 1]; ok = np.ones_like(ok) if all_good else ok; g = ok.all(2); n, lo, m, hi = look(d[:, :N1], g[:, :N1]); clear = (lo > 0) | (hi < 0)
    go = ~clear & (abs(m) >= HALF * (hi - lo) / 2); _, lo2, m2, hi2 = look(d, g); lo, m, hi = (np.where(go, b, a) for a, b in ((lo, lo2), (m, m2), (hi, hi2))); clear = (lo > 0) | (hi < 0); t = math.log(ratio); wrong = clear & ((np.sign(m) != np.sign(t)) | (t == 0)); out = (lo > t) | (hi < t)
    return {k: (int(q.sum()), *(100 * float(v[q].mean()) for v in (wrong, clear & ~wrong, out))) for k in range(5, N1 + 1) for q in [n == k] if q.sum() >= 2000}
def band(v, a, b):
    """the numbers of whole rounds from a to b together, each garden counted once"""
    q = [v[k] for k in range(a, b + 1) if k in v]; n = sum(c[0] for c in q); return (n, *(sum(c[0] * c[i] for c in q) / n for i in (1, 2, 3))) if n else None
if __name__ == "__main__":
    print("INVENTED GARDENS, nothing was measured. Of 100 gardens. wrong = a clear answer that is not true (equal pieces: every clear answer). found = a clear answer that is true. outside = the true ratio is not in the range.\n")
    for ratio in RATIOS:
        print(f"TRUE RATIO {ratio}")
        for sd in SCATTER:
            f = play(ratio, sd, WAYS[0], all_good=True)[N1]; print(f"  scatter {100 * sd:.0f} %, all 12 whole, no bad film        : wrong {f[1]:.2f}, found {f[2]:.0f}, outside {f[3]:.1f}")
            for w in WAYS:
                v = play(ratio, sd, w); print(f"     bad films {w:28s}: " + " | ".join(f"{k}: wrong {v[k][1]:.2f}, found {v[k][2]:.0f}, outside {v[k][3]:.1f}" for k in range(6, N1) if k in v) + f" | 8 to 11 together: wrong {band(v, NEED, 11)[1]:.2f}")
        print()
