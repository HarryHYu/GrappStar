"""Numbers for WHEELS_WHILE_PULLING.md, fixed before any pull.  python wheels_while.py > wheels_while.txt
From the measured wheel (WHEELS_MEASURED.md, 31 cm, 80 N, ribs): pull / weight against rim speed / cart speed k.  The dug-in cart: my old guesses for locked (1.0) and fast (0.34) are the two ends, the measured curve gives the shape between."""
import math, numpy as np
def one(k):            # share of the measured wheel, minus = pushes.  below 1: skid 1-k.  above 1: slip 1-1/k
    if k < 1: s = 1-k; return min(2.34*s, .56*s+.26)
    s = 1-1/k; return -min(2.34*s, .13*s+.25)
L, F = 1.0, .34; lo, hi = one(2.5), one(0); cart = lambda k: F+(L-F)*(one(k)-lo)/(hi-lo)
R = .095/2; rim = lambda deg: math.radians(deg)*R*100
print(f'rim: 10 to 2 o\'clock {rim(120):.1f} cm, 11 to 1 o\'clock {rim(60):.1f} cm.  k = {rim(120)/4:.1f} (4 cm of cart) and {rim(60)/10:.2f} (10 cm of cart)')
for nm, k in (('locked', 0), ('slow', .5), ('20 % too slow', .8), ('free, rim force zero', .95), ('fast', 2.5)): print(f'  {nm:22s} k {k:4.2f}: one measured wheel {one(k):5.2f}, cart dug in {cart(k):.2f} = {5*cart(k):.1f} kg of 5')
print(f'slow: the sand turns the wheels on, the helper holds back: rim force about 0.4 of 5 kg x {R*100:.2f} / 28 cm = {.4*5*R/.28:.2f} kg too much on the scale')
r = np.random.default_rng(1); n = 200000
def rounds(q, s): x = q*np.exp(math.sqrt(2)*s*r.standard_normal((n, 5))); m = np.median(x, 1); a = (x > 1).sum(1); return 100*np.mean((a == 5) & (m >= 1.5)), 100*np.mean(a <= 2)
print('five rounds, chance of a yes (5 of 5 over 1, middle 1.5 or more) / of a no (2 or fewer over 1)')
for q, nm in ((1., 'no difference'), (1.5, 'factor 1.5'), (2., 'factor 2'), (cart(.5)/cart(2.5), 'slow / fast as we guess'), (L/F, 'locked / fast as we guess')): print(f'  {nm:26s} {q:.1f}: '+' | '.join('scatter %d %%: %.0f / %.0f' % (100*s, *rounds(q, s)) for s in (.2, .3, .4)))
from one_rule import rule
import today as t
from today import line
print('what a result would do to the 3 kg rover, screw / thrown / laid out / no machine; pull needed with turning wheels')
for nm, a in (('under 0.2 of the weight', (0., .2)), ('0.2 to 0.35', (.2, .35)), ('0.35 to 0.5', (.35, .5)), ('0.5 to 0.7', (.5, .7)), ('over 0.7', (.7, .97))):
    def f(w): u = np.random.default_rng(5); d = u.uniform(*a, len(w['driven'])); z = lambda: np.exp(.2*u.standard_normal(len(d)))*np.exp(.3/8**.5*u.standard_normal(len(d))); w['driven'][:] = d; w['o_turned'][:] = d*z()+.05*u.standard_normal(len(d)); w['o_cart'][:] = 9.
    print(f'  {nm:26s} {line(rule(3, f=f)[0])}')
