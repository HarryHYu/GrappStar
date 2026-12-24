"""The light rule: after every 150 g try press again and only WRITE the grams. Page 5 says YES? Then do the yes tries over 180 g again (at most three times each; the sheet: a third yes still over 180 g is no yes) and look at page 5 again.
python push_light.py > push_light.txt     CALCULATED, hands GUESSED, see push_memory.py"""
import sys; sys.dont_write_bytecode = True
import numpy as np, math
from multiprocessing import Pool
import drill_hand as D, push_memory as M
P = M.HANDS["PUBLISHED hand, scale before every try (the page now)"]
CASE = {"page 4 as it is": None, "light rule": (.12, .6), "light rule, learns nothing": (.12, 1.), "light rule, pressing after 25 % off": (.25, .6), "light rule, 3rd time still over 180: no yes": (.12, .6, 1), "the same, learns nothing": (.12, 1., 1), "the same, pressing after 25 % off": (.25, .6, 1), "yes over 180 g = not a yes, no repeats": "strike"}
def door(S, B, h, sp, c):
    X = {}; noise, learn = c[:2] if isinstance(c, tuple) else (.12, 1.); more = 0
    def one(l, i, g, d, w=1): z = h.r.normal(0, 1) * h.t; t = h.t; h.t = 0; s0 = h.sh; h.sh += z; r = h.go(S, g, d, sp[l, i], way=w); h.sh = s0; h.t = t; return r, 150 * math.exp(h.sh + z + h.b + h.r.normal(0, noise))
    a, w, f = [[one(l, i, 150, d, q) for i in range(3)] for l, d, q in ((0, 45, 1), (1, 45, -1), (3, 20, 1))]; k = [h.go(S, 1000, 45, sp[2, i]) for i in range(3)]; m = lambda v: sorted(x[0][0] for x in v)[1]
    bad = lambda x: D.yes(x[0]) and x[1] > 180
    def Y(): return sum(D.yes(x[0]) and not (c == "strike" and x[1] > 180) for x in a) >= 2 and sum(D.yes(x[0]) and not (c == "strike" and x[1] > 180) for x in f) >= 2 and m(a) - m(w) >= 10
    if Y():
        if isinstance(c, tuple):
            for l, v, d in ((0, a, 45), (3, f, 20)):
                for i in range(3):
                    for n in range(3):
                        if not bad(v[i]): break
                        h.sh *= learn; h.b *= learn; v[i] = one(l, i, 150, d); more += 1
                    if len(c) == 3 and bad(v[i]): v[i] = ((v[i][0][0], 0.), v[i][1]) if v[i][0][0] < 55 else ((54, 0.), v[i][1])
        if Y(): return "YES", more
    if max(x[0] for x in k) < 10 and max(h.go(B, 1000, 45, sp[4, i])[0] for i in range(3)) < 10: return "NO", more
    return "HALF", more
def play(a):
    sec, k = a; S, bed = D.soil(("settled loam", sec, k)), D.soil(("dug bed", sec, k)); r = np.random.default_rng([k, sec]); sp = np.exp(r.normal(0, .2, (5, 10))); p = D.door(S, bed, D.Hand(r, 0), sp)
    return sec, p, {n: [door(S, bed, M.H(np.random.default_rng([k, sec, 7, j]), **P), sp, c) for j in range(4)] for n, c in CASE.items()}
if __name__ == "__main__":
    with Pool(4) as Q: R = Q.map(play, [(s, k) for s in (0, 1) for k in range(M.N)], chunksize=4)
    for s in (0, 1):
        for n in CASE:
            v = [(x[1], y) for x in R if x[0] == s for y in x[2][n]]; f = lambda t, d: 100 * np.mean([y[0] == d for p, y in v if p == t]); e = [y[1] for p, y in v]
            print(f"SUM {'AB'[s]}  {n:44s} true HALF looks YES {f('HALF', 'YES'):3.0f} | true YES looks HALF {f('YES', 'HALF'):3.0f} | extra tries: none in {100 * np.mean(np.array(e) == 0):3.0f} of 100 gardens, else {np.mean([q for q in e if q] or [0]):.1f}")
