"""Twelve rounds, and eight more only if the first twelve do not decide. What are the two marks, and what does the rule find?   python3 two_steps.py > two_steps.txt   (about 20 seconds, fixed seeds)

THE RULE, fixed before the first pull
  Step 1, 12 rounds: for each stick, the range in which the true ratio lies with 97 %. A ratio is clear when 1 is not in its range. The answer is yes, no or between: finished.
  Half way: step 1 is "not decided" and came less than half way: stop. The answer is: no clear difference in this ground. See goes_on().
  Step 2, only if step 1 says "not decided" and came at least half way: 8 more rounds on another day. The same 97 % range once more, from all 20. That is the last answer, also if it is "not decided".

Why 97 and not 95: whoever looks twice is fooled by luck more often. With 95 % at both looks two equal pieces look clearly different in 8 of 100 gardens, with 97 % in just under 5.
One pull = true value x e^(scatter x normal random number). Three pieces in each round, so both ratios share the screw. The true ratio thick / middle is the calculated 1.21."""
import math
import numpy as np
from scipy import integrate, stats
N1, N2, LEVEL, THICK, HALF = 12, 20, .97, 1.21, .5
def t_mark(n, level=LEVEL): return float(stats.t.ppf(.5 + level / 2, n - 1))
def ratio_range(rounds, level=LEVEL):
    """rounds = list of (screw kg, stick kg), usable rounds only -> ratio, low, high"""
    d = [math.log(a / b) for a, b in rounds]; n = len(d); m = sum(d) / n; s = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)); w = t_mark(n, level) * s / math.sqrt(n); return math.exp(m), math.exp(m - w), math.exp(m + w)
def answer(thick, middle):
    """(low, high) against the thick stick, (low, high) against the middle stick -> yes, no, between, not decided"""
    less, more = thick[1] < 1, middle[0] > 1; return "between" if less and more else "yes" if more else "no" if less else "not decided"
def nearness(thick, middle):
    """how near an undecided step 1 came: (ratio, low, high) against both sticks -> 0 not at all, 1 the range just touches 1. The better one of "less than thick" and "more than middle" """
    way = lambda r, sign: sign * math.log(r[0]) / (math.log(r[2] / r[1]) / 2); return max(0., way(thick, -1), way(middle, 1))
def goes_on(thick, middle):
    """the student's way to the same thing, without logarithms. (ratio, low, high) against both sticks.
    Middle stick: ratio x low end of its range is 1 or more, or thick stick: ratio x high end is 1 or less -> at least half way, pull rounds 41 to 48. Else stop."""
    return bool(middle and middle[0] * middle[1] >= 1 or thick and thick[0] * thick[2] <= 1)
def play(screw, sd, level=LEVEL, tries=100000, seed=7, thick=THICK, second=True, half=HALF):
    """shares of 100 gardens: yes, no, between, not decided, and how many pull step 2. half: how near step 1 must come before step 2 is pulled, 0 = always"""
    r = np.random.default_rng(seed); x = r.standard_normal((tries, N2, 3)) * sd + np.log([thick, screw, 1.]); D = x[:, :, 1:2] - x[:, :, [0, 2]]
    def look(n): d = D[:, :n]; m = d.mean(1); w = t_mark(n, level) * d.std(1, ddof=1) / n ** .5; less, more = -m[:, 0] / w[:, 0], m[:, 1] / w[:, 1]; return np.where((less > 1) & (more > 1), 2, np.where(more > 1, 0, np.where(less > 1, 1, 3))), np.maximum(less, more)
    a, near = look(N1); go = (a == 3) & (near >= (half or -99)); b = np.where(go, look(N2)[0], a) if second else a; return [100 * float((b == k).mean()) for k in range(4)] + [100 * float(go.mean())]
def clear_at_either(delta, level=LEVEL, tries=400000, seed=11, looks=(N1, N2), half=0.):
    """one ratio alone, step 2 always pulled (half = 0) or only when step 1 came so near. The half way rule can only make this smaller: how often does its range miss 1 at step 1 or at step 2. delta = ln(true ratio) / scatter of one round (= scatter of one pull x root 2)"""
    r = np.random.default_rng(seed); a, b = looks; za, zb = r.standard_normal((2, tries)); ca, cb = r.chisquare(a - 1, tries), r.chisquare(b - a - 1, tries); ma, mb = delta + za / a ** .5, delta + zb / (b - a) ** .5
    m = (a * ma + (b - a) * mb) / b; ss = ca + cb + a * (b - a) / b * (ma - mb) ** 2; mark = t_mark(a, level) * np.sqrt(ca / (a - 1) / a); hit = (abs(ma) > mark) | (abs(ma) >= half * mark) & (abs(m) > t_mark(b, level) * np.sqrt(ss / (b - 1) / b)); return 100 * float(hit.mean())
def by_integral(level=LEVEL):
    """the false alarm of two equal pieces without any random numbers: over the sums of squares of both parts and the mean of step 1"""
    a, b, k = N1, N2, N2 - N1; ta, tb = t_mark(a, level), t_mark(b, level); q, w = np.polynomial.legendre.leggauss(80); u = (q + 1) / 2; w = w / 2; ca, cb = stats.chi2.ppf(u, a - 1), stats.chi2.ppf(u, k - 1); total = 0
    for x, wx in zip(ca, w):
        lim = ta * math.sqrt(x / (a - 1) / a); g = lim * q; pg = stats.norm.pdf(g * a ** .5) * a ** .5 * lim * w * 2                       # mean of step 1 inside its range
        for y, wy in zip(cb, w):                                                                                                            # step 2 misses 1 when m^2 > tb^2 (x + y + a k / b (g - h)^2) / (b (b - 1)), a square in h
            K = tb ** 2 / (b * (b - 1)); A = (k / b) ** 2 - K * a * k / b; B = 2 * a * k / b ** 2 * g + 2 * K * a * k / b * g; C = (a / b * g) ** 2 - K * (x + y + a * k / b * g ** 2); D = np.sqrt(B * B - 4 * A * C)
            lo, hi = (-B - D) / 2 / A, (-B + D) / 2 / A; s = k ** .5; total += wx * wy * float(((1 - stats.norm.cdf(hi * s) + stats.norm.cdf(lo * s)) * pg).sum())
    return 100 * (1 - level + total)
def smallest(sd, chance=80, level=LEVEL):
    """the smallest true ratio that is found clear, at step 1 or 2, in so many of 100 gardens"""
    lo, hi = 0., 3.
    for _ in range(24): mid = (lo + hi) / 2; lo, hi = (lo, mid) if clear_at_either(mid, level, 200000, half=HALF) >= chance else (mid, hi)
    return math.exp(hi * sd * 2 ** .5)
if __name__ == "__main__":
    print("Two equal pieces look clearly different, of 100 gardens, at step 1 or step 2 (the scatter does not matter):")
    for l in (.95, .96, .97, .975): print(f"   {100*l:g} % range at both steps: {clear_at_either(0., l, 2000000):.2f} by dice, {by_integral(l):.2f} by integral" + ("   <- the rule" if l == LEVEL else ""))
    print(f"With the half way rule at the 97 % range: {clear_at_either(0., tries=2000000, half=HALF):.2f}. Stopping early never adds a wrong answer.")
    print(f"Marks: t = {t_mark(N1):.3f} for {N1} rounds, {t_mark(N2):.3f} for {N2} rounds. Fewer usable rounds: " + ", ".join(f"{n}: {t_mark(n):.3f}" for n in (8, 9, 10, 11, 16, 17, 18, 19)))
    for h, t in ((HALF, "THE RULE: step 2 only if step 1 came at least half way"), (0, "Before that rule: step 2 always, when step 1 did not decide")):
      print(f"\n{t}. Of 100 gardens: yes / no / between / not decided at the end | gardens that pull step 2")
      for sd in (.20, .28, .40):
        for w, s in (("whole width counts", THICK), ("half way", THICK ** .5), ("only the core counts", 1.), ("screw 1.5 x thick stick", 1.5 * THICK)): v = play(s, sd, half=h); print(f"   scatter {100*sd:.0f} %, {w:24s}: " + " / ".join(f"{q:.0f}" for q in v[:4]) + f" | {v[4]:.0f}")
    print("\nSmallest difference that the rule finds in 80 of 100 gardens (one ratio, step 1 or 2):"); [print(f"   scatter {100*sd:.0f} %: {smallest(sd):.2f} times as much, or {1/smallest(sd):.2f} times") for sd in (.20, .28, .40)]
    print("Ratio known to a factor of, after 12 / 20 rounds:"); [print(f"   scatter {100*sd:.0f} %: {math.exp(t_mark(N1)*sd*2**.5/N1**.5):.2f} / {math.exp(t_mark(N2)*sd*2**.5/N2**.5):.2f}") for sd in (.20, .28, .40)]
    print("\nWithout step 2, 95 % range, as the sheets said until 24 December, not decided:", " / ".join(f"{play(THICK, sd, .95, second=False)[3]:.0f}" for sd in (.20, .28, .40)))
