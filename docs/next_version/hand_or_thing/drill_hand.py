"""Page 4 and 6: does the test measure the drill or the hand?   python drill_hand.py > drill_hand.txt      CALCULATED with ../drill_bite/turning (both sums, settled garden soil), the hands are GUESSED
Every garden is played twice on the same spots: by a perfect hand and by a student. Flip = the student gets another answer than the perfect hand would.
A student (1 standard deviation): the push he or she has learned is off by 25 % at 150 g, 15 % at 1 kg, 35 % at 50 g, the whole test long; 10 % more from try to try; 20 % up and down within a try (new every quarter turn); leaning off by 6 degrees for good and 4 from try to try; ruler 2 mm.
Who only presses pushes differently from who turns: 20 % more or less, the whole test long.
Spots of one garden differ by 20 % in hardness, for both hands alike."""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../drill_bite/turning")); sys.dont_write_bytecode = True
import numpy as np, math, expect as E, turned as t, life
from expect import draws, tab, prep, X, LG
from multiprocessing import Pool
DEG = (8, 20, 32, 45, 60); SIG = {50: .35, 150: .25, 1000: .15}; N = 100
def soil(a):
    g, sec, k = a; o = {}
    for d in DEG:
        life.ANG[:] = d; t.ANG[:] = d
        for i, (so, kind, c, kk, mu, rng) in enumerate(draws(g, sec)):
            if i == k: o[d] = (tab(so, kind, sec, c, kk), prep(so, kind, sec, rng)[2]); break
    return np.array([o[d][0] for d in DEG]), np.array([o[d][1] for d in DEG])
def depth(S, gram, deg, spot, wob, way=1, turns=40, press=False):
    """mm along the drill after `turns`, and 5 turns earlier. wob: push of every quarter turn as a factor"""
    F, G = S; j = int(np.clip(np.searchsorted(DEG, deg) - 1, 0, len(DEG) - 2)); w = float(np.clip((deg - DEG[j]) / (DEG[j + 1] - DEG[j]), 0, 1)); F = (F[j] * (1 - w) + F[j + 1] * w) * spot; G = G[j] * (1 - w) + G[j + 1] * w; L = old = 0.
    for n in range(turns * 10):
        i = min(int(L), len(LG) - 2); u = L - i; P = gram * .00981 * wob[int(n / 2.5)]; row = F[i] * (1 - u) + F[i + 1] * u
        if press: L = min(60.7, L + 1.) if row[0] <= P else L
        else: ok = np.nonzero(row <= P + way * np.interp(L, LG, G))[0]; L = min(60.7, L + (.1 * math.pi / X[ok[0]] if len(ok) else 0))
        if n == turns * 10 - 51: old = L
    return L, old
class Hand:
    def __init__(s, r, size=1., check=0, wobble=True, before=False): s.r, s.z, s.check, s.w, s.before = r, size, check, wobble, before; s.b = {g: r.normal(0, v * size) for g, v in SIG.items()}; s.a = r.normal(0, 6 * size); s.p = r.normal(0, .20 * size); s.tries = s.again = 0
    def go(s, S, gram, deg, spot, **k):
        if s.z == 0: L, old = depth(S, gram, deg, spot, np.ones(200), **k); return round(L), L - old
        for n in range(4):
            m = s.b[gram] + s.p * bool(k.get('press')) + s.r.normal(0, .10 * s.z); s.tries += 1
            if s.before: m = .4 * m + s.r.normal(0, .10)              # pressed the scale again just before: 60 % of the error is gone, 10 % new
            if not s.check: break
            e = m + s.r.normal(0, .12)                      # right after the try he presses the scale again without looking
            if abs(math.exp(e) - 1) <= s.check: break
            s.b[gram] -= .7 * (e - s.p * bool(k.get('press'))); s.p -= .7 * s.p * bool(k.get('press')); s.again += 1               # he sees the number and learns
        wob = np.exp(s.r.normal(0, .20 * s.z * s.w, 200)); L, old = depth(S, gram, max(9, deg + s.a * (.6 if deg < 30 else 1) + s.r.normal(0, 4 * s.z)), spot, math.exp(m) * wob, **k); return round(max(0, L + s.r.normal(0, 2 * s.z))), L - old
yes = lambda d: d[0] > 20 and (d[1] > .5 or d[0] >= 55)
def door(S, B, h, sp):
    a, w, k, f = [[h.go(S, g, d, sp[l, i], way=q) for i in range(3)] for l, (g, d, q) in enumerate(((150, 45, 1), (150, 45, -1), (1000, 45, 1), (150, 20, 1)))]; m = lambda v: sorted(x[0] for x in v)[1]
    if sum(map(yes, a)) >= 2 and sum(map(yes, f)) >= 2 and m(a) - m(w) >= 10: return "YES"
    if max(x[0] for x in k) < 10 and max(h.go(B, 1000, 45, sp[4, i])[0] for i in range(3)) < 10: return "NO"
    return "HALF"
def ten(S, h, sp): return [sum(yes(h.go(S, g, d, sp[l, i])) for i in range(10)) >= 5 for l, (g, d) in enumerate(((150, 45), (50, 20)))]
# is the turned one 5 mm deeper in all 5, in 4, in 3 pairs
def pairs(S, h, sp): D = sorted(h.go(S, 150, 45, sp[0, i])[0] - h.go(S, 150, 45, sp[1, i], press=True)[0] for i in range(5)); return D[0] >= 5, D[1] >= 5, D[2] >= 5
HANDS = {"the student as guessed": dict(), "the same hand, but steady within a try": dict(wobble=False), "a careful student, half the errors": dict(size=.5), "a careless student, one and a half times": dict(size=1.5), "RULE: presses the scale again before every try": dict(before=True), "that rule with the careless student": dict(size=1.5, before=True), "other rule: checks blind after each try, 120 to 180 g counts": dict(check=.2), "other rule with the careless student": dict(size=1.5, check=.2)}
def play(a):
    sec, k = a; S, B = soil(("settled loam", sec, k)), soil(("dug bed", sec, k)); r = np.random.default_rng([k, sec]); sp = np.exp(r.normal(0, .2, (5, 10))); s2 = np.exp(r.normal(0, .2, (5, 10))); I = lambda: Hand(r, 0); T = lambda h, q: (door(S, B, h, q), *ten(S, h, q), *pairs(S, h, q)); o = {"perfect": T(I(), sp), "perfect hand, other spots of the same garden": T(I(), s2)}; c = {}
    for i, (n, q) in enumerate(HANDS.items()): h = Hand(np.random.default_rng([k, sec, 7]), **q); o[n] = T(h, sp); c[n] = h.again / h.tries
    return sec, o, c
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(play, [(s, k) for s in (0, 1) for k in np.linspace(0, 159, N).astype(int)], chunksize=2)
    for s in (0, 1):
        q = [r[1] for r in R if r[0] == s]; c = [r[2] for r in R if r[0] == s]; print(f"\nSUM {'AB'[s]}, {len(q)} gardens. Perfect hand: doors", {d: sum(x['perfect'][0] == d for x in q) for d in ("YES", "HALF", "NO")}, "| 5 of 10 leaning 150 g:", sum(x["perfect"][1] for x in q), "| 5 of 10 flat 50 g:", sum(x["perfect"][2] for x in q), "| turning 5 mm deeper in 5 / 4 / 3 of 5:", *[sum(x["perfect"][i] for x in q) for i in (3, 4, 5)])
        for n in ("perfect hand, other spots of the same garden", *HANDS):
            f = [100 * np.mean([x[n][i] != x["perfect"][i] for x in q]) for i in range(6)]; up = 100 * np.mean([x[n][0] == "YES" != x["perfect"][0] for x in q]); print(f"   {n:55s} other door {f[0]:3.0f} (wrongly YES {up:2.0f}) | 5 of 10, 150 g {f[1]:3.0f} | 5 of 10, 50 g {f[2]:3.0f} | turned against pressed, 5 mm in 5 of 5: {f[3]:3.0f}, in 4 of 5: {f[4]:3.0f}, in 3 of 5: {f[5]:3.0f}" + (f" | tries done again {100 * np.mean([x[n] for x in c]):.0f} %" if n in HANDS and HANDS[n].get("check") else ""))
