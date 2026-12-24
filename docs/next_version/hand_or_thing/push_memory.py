"""Page 4: the push of 150 g is learned on a scale and done from memory. How often does the hand choose the door?   python push_memory.py > push_memory.txt
CALCULATED with drill_hand.py (both sums, settled garden soil, ordinary ground; same spots for the perfect hand and the student). Nothing was tried.
Part 1: a hand that is off by the same factor in every try with 150 g, otherwise perfect.
Part 2: hands. "Published" = Li 2022 (fnhum.2022.990431), pinch at 10 % of the strength (4 to 5 N), 3 s after seeing it, eyes shut: 39 % off on average, too strong. Here: x 1.3, person 15 %, try 25 %. That it is the same at 1.5 N is GUESSED.
How much each trick helps is GUESSED; for the mark on a spring we take away two thirds, as dentists' probes with a mark did against plain ones (PMC4229682)."""
import sys; sys.dont_write_bytecode = True
import numpy as np, math
from multiprocessing import Pool
import drill_hand as D
N = 160
class H(D.Hand):
    """shift: factor of the push at 150 g; person, trial, wobble: 1 standard deviation; at 1 kg half of all"""
    def __init__(s, r, shift=1., person=0, trial=0, wobble=0, lean=0, ruler=0, after=0, clever=0, noise=.12, learn=.6): s.c, s.no, s.le = clever, noise, learn; s.r, s.sh, s.t, s.w, s.l, s.u, s.after = r, math.log(shift), trial, wobble, lean, ruler, after; s.b = r.normal(0, 1) * person; s.a = r.normal(0, 1) * lean * 6; s.tries = s.again = 0
    def go(s, S, gram, deg, spot, **k):
        q = .5 if gram == 1000 else 1.
        for n in range(4):
            m = q * (s.sh + s.b + s.r.normal(0, 1) * s.t); s.tries += 1; e = math.exp(m + s.r.normal(0, s.no)) - 1; bad = s.after and abs(e) > s.after and gram < 1000
            if bad and not s.c and n < 3: s.again += 1; s.sh *= s.le; s.b *= s.le; continue
            z = np.exp(s.r.normal(0, 1, 200) * s.w); L, old = D.depth(S, gram, max(9, deg + s.a * (.6 if deg < 30 else 1) + s.r.normal(0, 1) * 4 * s.l), spot, math.exp(m) * z, **k); d = round(max(0, L + s.r.normal(0, 1) * s.u)), L - old
            if bad and s.c and n < 3 and k.get("way", 1) == 1 and D.yes(d) == (e > 0): s.again += 1; s.sh *= s.le; s.b *= s.le; continue      # a yes with too much, or no yes with too little: once more
            return d
B = dict(wobble=.2, lean=1, ruler=2)
HANDS = {
 "old guess, scale once": dict(B, person=.25, trial=.10), "old guess, scale before every try": dict(B, person=.10, trial=.11),
 "PUBLISHED hand, scale before every try (the page now)": dict(B, shift=1.3, person=.15, trial=.25), "half of that error": dict(B, shift=1.15, person=.08, trial=.13),
 "published, aims at 115 instead of 150": dict(B, shift=1.0, person=.15, trial=.25),
 "published, presses again AFTER the try, counts 120 to 180": dict(B, shift=1.3, person=.15, trial=.25, after=.2),
 "published, AFTER: again only a yes over 180, a no under 120": dict(B, shift=1.3, person=.15, trial=.25, after=.2, clever=1),
 "  the same, and he learns nothing from it": dict(B, shift=1.3, person=.15, trial=.25, after=.2, clever=1, learn=1.),
 "  the same, and the pressing after is off by 25 %": dict(B, shift=1.3, person=.15, trial=.25, after=.2, clever=1, noise=.25),
 "published, a mark on something springy": dict(B, shift=1.09, person=.05, trial=.08, wobble=.12), "soil box on the scale, looks while turning": dict(B, shift=1.03, person=.03, trial=.05, wobble=.12),
 "a bottle or weight presses, no memory": dict(B, shift=1.0, person=.05, trial=.0, wobble=.05)}
FIX = (75, 100, 125, 150, 175, 200, 250, 300)
def play(a):
    sec, k = a; S, bed = D.soil(("settled loam", sec, k)), D.soil(("dug bed", sec, k)); r = np.random.default_rng([k, sec]); sp = np.exp(r.normal(0, .2, (5, 10))); I = D.Hand(r, 0); p = D.door(S, bed, I, sp); fx, o, c, w = {}, {}, {}, {}; s2 = np.exp(r.normal(0, .2, (5, 10)))
    class F(D.Hand):
        def go(s, S, g, d, spot, **kk): return D.Hand.go(s, S, g * s.f if g == 150 else g, d, spot, **kk)
    for g in FIX: h = F(r, 0); h.f = g / 150; fx[g] = D.door(S, bed, h, sp)
    for n, q in HANDS.items():
        h = [H(np.random.default_rng([k, sec, 7, j]), **q) for j in range(4)]; o[n] = [D.door(S, bed, x, sp) for x in h]; w[n] = [all(D.ten(S, x, s2)) if y == "YES" else None for x, y in zip(h, o[n])]; c[n] = sum(x.again for x in h) / sum(x.tries for x in h)
    return sec, p, fx, o, c, w
if __name__ == "__main__":
    with Pool(4) as P: R = P.map(play, [(s, k) for s in (0, 1) for k in range(N)], chunksize=4)
    for s in (0, 1):
        q = [x for x in R if x[0] == s]; T = {d: [x for x in q if x[1] == d] for d in ("YES", "HALF", "NO")}; print(f"\nSUM {'AB'[s]}, {N} gardens. True doors:", {d: len(v) for d, v in T.items()})
        f = lambda rows, get, d: 100 * np.mean([y == d for x in rows for y in get(x)]) if rows else float('nan')
        print("  the hand really pushes, g        " + "".join(f"{g:6d}" for g in FIX))
        print("  true HALF looks like YES, of 100 " + "".join(f"{f(T['HALF'], lambda x: [x[2][g]], 'YES'):6.0f}" for g in FIX))
        print("  true YES looks like HALF, of 100 " + "".join(f"{f(T['YES'], lambda x: [x[2][g]], 'HALF'):6.0f}" for g in FIX))
        print("  door YES, of 100 gardens         " + "".join(f"{f(q, lambda x: [x[2][g]], 'YES'):6.0f}" for g in FIX))
        for n in HANDS: g = lambda x: x[3][n]; print(f"  {n:62s} true HALF looks YES {f(T['HALF'], g, 'YES'):3.0f} | true YES looks HALF {f(T['YES'], g, 'HALF'):3.0f} | wrong door, all {100 * np.mean([y != x[1] for x in q for y in g(x)]):3.0f} | a wrong YES still YES after page 6: {100 * np.mean([v for x in T['HALF'] for v in x[5][n] if v is not None] or [0]):3.0f}" + (f" | tries again {100 * np.mean([x[4][n] for x in q]):.0f} %" if HANDS[n].get('after') else ""))
