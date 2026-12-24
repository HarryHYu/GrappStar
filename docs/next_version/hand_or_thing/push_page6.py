"""Does page 6 still catch a wrong YES if the hand is much worse at 50 g than at 150 g?   python push_page6.py > push_page6.txt     CALCULATED, hands GUESSED, see push_memory.py"""
import sys; sys.dont_write_bytecode = True
import numpy as np, math
from multiprocessing import Pool
import drill_hand as D, push_memory as M
CASE = {"50 g like 150 g": 1.3, "50 g becomes 100 g": 2.0, "50 g becomes 150 g": 3.0}
def play(a):
    sec, k = a; S, bed = D.soil(("settled loam", sec, k)), D.soil(("dug bed", sec, k)); r = np.random.default_rng([k, sec]); sp = np.exp(r.normal(0, .2, (5, 10))); s2 = np.exp(r.normal(0, .2, (5, 10))); p = D.door(S, bed, D.Hand(r, 0), sp); o = {c: [] for c in CASE}
    if p != "HALF": return sec, o
    for j in range(4):
        for c, f in CASE.items():
            class G(M.H):
                def go(s, S, g, d, spot, **kk): return M.H.go(s, S, g * f / 1.3 if g == 50 else g, d, spot, **kk)
            h = G(np.random.default_rng([k, sec, 7, j]), **M.HANDS["PUBLISHED hand, scale before every try (the page now)"])
            if D.door(S, bed, h, sp) == "YES": o[c].append(all(D.ten(S, h, s2)))
    return sec, o
if __name__ == "__main__":
    with Pool(4) as P: R = P.map(play, [(s, k) for s in (0, 1) for k in range(M.N)], chunksize=4)
    for s in (0, 1):
        for c in CASE: v = [x for q, o in R if q == s for x in o[c]]; print(f"SUM {'AB'[s]}: {c:22s} of {len(v):3d} wrong YES, page 6 (5 of 10 leaning AND 5 of 10 flat) leaves {100 * np.mean(v):3.0f} of 100 as YES")
