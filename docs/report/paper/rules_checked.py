"""How often does each yes / no rule of the first weeks fool us?   python3 rules_checked.py > rules_checked.txt   (a few seconds, fixed seed)
Counted tests (it holds, it goes in, it goes up): exact, every try independent with the same true share. In one garden tries are more alike than that, so the real numbers are worse.
Divided tests (one pull through another): invented rounds, one pull = true value x e^(scatter x normal random number), scatter 20, 30 and 40 %."""
from math import comb, exp, log
import numpy as np
SEED, TRIES = 9, 200000
def atleast(n, k, p): return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
# ---- counted: chance that the rule says YES when a single try works with the share p
def first_hour(p): return atleast(3, 2, p) * atleast(10, 8, p)
def first_hour_three_ways(p): f = atleast(3, 2, p); return f * atleast(10, 8, p) * (1 + (1 - f) + (1 - f) ** 2)          # 3 kg rover, else 2 kg rover, else with a hole first
def test_sheet(p): f = atleast(3, 2, p); return (f + (1 - f) * p ** 3) * atleast(10, 8, p)
def drill(p): return (atleast(3, 2, p) * atleast(10, 5, p)) ** 2                                                              # upright and flat, first 3, then 10 more each
def motor(p): return p ** 3
def motor_two(p): return 1 - (1 - motor_mended(p)) ** 2                                                                                # it fails: the other motor gets its three tries
def motor_mended(p): return p ** 3 + 3 * p ** 2 * (1 - p) * p ** 3                                                            # one failure of three: three more, all must go
def drops(p): return atleast(10, 7, p)
def drops_mended(p): return atleast(10, 8, p) + sum(comb(10, k) * p ** k * (1 - p) ** (10 - k) * atleast(10, 15 - k, p) for k in (6, 7))    # 8 passes; 6 or 7: ten more, 15 of 20
def winch(p): return atleast(5, 4, p)
COUNTED = [("Small screw, first hour: 2 of 3, then 8 of 10", first_hour), ("  the same with its three ways to pass (0.9 kg, 0.6 kg, hole)", first_hour_three_ways), ("Small screw, test sheet: 2 of 3 or long point 3 of 3, then 8 of 10", test_sheet), ("Drill: 2 of 3 twice (45 degrees, flat), then 5 of 10 twice", drill),
           ("One motor: 3 of 3, or one failure and then 3 of 3 more", motor_mended), ("  the same, two motors get a chance", motor_two), ("  until 24 December: 3 of 3 only", motor), ("Scoop dropped: 8 of 10; 6 or 7, then ten more, 15 of 20", drops_mended), ("  until 24 December: 7 of 10", drops), ("Hand winch: 4 of 5", winch)]
# ---- divided: (yes, in between, no) of 100
def rounds(ratio, sd, n=5, mark=1.5, yes=5, no=2):
    r = np.random.default_rng(SEED); q = ratio * np.exp(sd * 2 ** .5 * r.standard_normal((TRIES, n))); w, m = (q > 1).sum(1), np.median(q, 1); y = (w >= yes) & (m >= mark); o = (w <= no) & ~y; return [100 * float(v.mean()) for v in (y, ~y & ~o, o)]
CART = dict(n=6, mark=1.5, yes=5, no=2)                                                                                         # sand morning 1 since 24 December: 6 rounds, one may go the other way
def table_wheels(ratio, sd): return rounds(ratio, sd, 8, 1.2, 7, 6)                                                              # 7 of 8 and a middle of 1.2 or more, else "not shown"
def door(true, sd, low=2.1, high=2.9, n=6):
    """turned wheels, middle of six, the helper's push guessed with 0.25 kg of error: under 2.1 open, over 2.9 closed"""
    r = np.random.default_rng(SEED); m = np.median(true * np.exp(sd * r.standard_normal((TRIES, n))), 1) + .25 * r.standard_normal(TRIES); return [100 * float(v.mean()) for v in (m < low, (m >= low) & (m <= high), m > high)]
def scoop_average(true, sd, mark=4.3, n=5): r = np.random.default_rng(SEED); return 100 * float((np.minimum(true * np.exp(sd * r.standard_normal((TRIES, n))), 7).mean(1) >= mark).mean())
if __name__ == "__main__":
    print("COUNTED TESTS. Of 100 times: the rule says yes, when one try works with the share of"); print(f"{'':72s} 3 in 10  5 in 10  7 in 10  8 in 10  9 in 10")
    for n, f in COUNTED: print(f"{n:72s} " + "  ".join(f"{100*f(p):7.0f}" for p in (.3, .5, .7, .8, .9)))
    S = (.2, .3, .4); show = lambda f: " | ".join(" / ".join(f"{v:.0f}" for v in f(s)) for s in S)
    print("\nDIVIDED TESTS. Of 100 times: yes / in between / no, at a scatter of 20 | 30 | 40 %")
    for n, k in (("Sand morning 1, cart: 5 of 6 rounds over 1 and the middle one 1.5 or more", CART), ("Sand morning 2, scoop: all 5 rounds over 1 and the middle one 1.5 or more", dict(mark=1.5)), ("Until 24 December, locked / free: all 5 and the middle one 2 or more", dict(mark=2.))):
        print(n); [print(f"   true ratio {q:3.1f}{w:36s} {show(lambda s: rounds(q, s, **k))}") for q, w in ((1., " (no difference)"), (1.1, " (our guess, scoop / locked)"), (1.5, ""), (1.6, " (our guess, free / turned)"), (1.8, " (our guess, locked / free)"), (2., ""), (2.9, " (our guess, locked / turned)"))]
    print("Wheel test, 7 of 8 rounds and the middle one 1.2 or more. No = not shown"); [print(f"   true ratio {q:3.1f}{'':36s} {show(lambda s: (lambda v: (v[0], v[1] + v[2]))(table_wheels(q, s)))}") for q in (1., 1.3, 1.6, 1.8, 2.)]
    print("Turned wheels, door at 2.5 kg: open (under 2.1) / too close / closed (over 2.9)"); [print(f"   true {t:.1f} kg{w:34s} {show(lambda s: door(t, s))}") for t, w in ((1.7, " (our guess)"), (2.5, " (exactly the door)"), (3.3, ""), (4., ""))]
    print("Big scoop, average of 5 pulls 4.3 kg or more"); [print(f"   true {t:.1f} kg{w:34s} " + " | ".join(f"{scoop_average(t, s):.0f}" for s in S)) for t, w in ((2.5, ""), (3.4, " (the older scoop)"), (4.3, " (exactly the mark)"), (5.5, " (our guess)"))]
