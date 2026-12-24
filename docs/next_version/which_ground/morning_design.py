"""Which pulls on sand morning 1? Four designs, the same guesses for all.   python morning_design.py > morning_design.txt   (a few seconds, fixed seed)
One pull = true kg x e^(scatter x normal random number). A round holds one pull of every kind. True kg, our guesses: locked 5.0, free 2.8, turned 1.7 with the helper's push in it. Wrong yes: the two kinds are really equal.
Turned: the scale shows the pull without the helper's push. We add the push of the dry run, and that is wrong by 0.25 kg (guess), the same all morning.
Rule: over 1 in at least so many rounds, and the middle one 1.5 or more. Times: 45 minutes before, 10 break, 20 after, 7 for each pull; 60 to 90 litres of sand for each pull (SAND_DAY.md, all guessed)."""
import numpy as np
LOCKED, FREE, TURNED, PUSH, OFF, TRIES = 5., 2.8, 1.7, .7, .25, 200000
def yes(a, b, n, need, sd, turned=False, mark=1.5, seed=5):
    r = np.random.default_rng(seed); z = lambda: np.exp(sd * r.standard_normal((TRIES, n))); A, B = a * z(), b * z()
    if turned: B = np.maximum(B - PUSH - OFF * r.standard_normal((TRIES, 1)), 0) + PUSH
    q = A / B; w = (q > 1).sum(1); return 100 * float(((w >= need) & (np.median(q, 1) >= mark)).mean()), 100 * float((w <= 2).mean())
def minutes(pulls): return 75 + 7 * pulls
DESIGNS = (("A  5 rounds x 4 kinds, all 5 (the sheet until now)", 5, 4, 5), ("A' 5 rounds x 4 kinds, 4 of 5", 5, 4, 4), ("C  6 rounds x 3 kinds, all 6", 6, 3, 6), ("C' 6 rounds x 3 kinds, 5 of 6   <- chosen", 6, 3, 5), ("B  7 rounds x 3 kinds, all 7", 7, 3, 7), ("B' 7 rounds x 3 kinds, 6 of 7", 7, 3, 6), ("D  10 rounds x 2 kinds, all 10", 10, 2, 10), ("D' 10 rounds x 2 kinds, 8 of 10", 10, 2, 8))
def line(n, kinds, need, sd=.3):
    """locked/free: wrong yes, no yes although it is true, says no although it is true; the same for free/turned"""
    a, b = yes(FREE, FREE, n, need, sd), yes(LOCKED, FREE, n, need, sd); o = [a[0], 100 - b[0], b[1]]
    if kinds > 2: a, b = yes(FREE, FREE, n, need, sd, True), yes(FREE, TURNED, n, need, sd, True); o += [a[0], 100 - b[0], b[1]]
    return o
if __name__ == "__main__":
    for sd in (.2, .3, .4):
        print(f"\nScatter of one pull {100 * sd:.0f} %. Of 100 mornings: wrong yes / yes is missed (of these: it even says no)\n{'':52s} locked / free        free / turned        pulls  hours  litres")
        for name, n, k, need in DESIGNS:
            v = line(n, k, need, sd); p = n * k; print(f"{name:52s} {v[0]:3.0f} / {v[1]:3.0f} ({v[2]:.0f})" + (f"         {v[3]:3.0f} / {v[4]:3.0f} ({v[5]:.0f})" if k > 2 else "         another day  ") + f"       {p:3d}   {minutes(p) / 60:.1f}   {60 * p} to {90 * p}")
