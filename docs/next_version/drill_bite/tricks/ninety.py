"""Second drill visit: would ten more flat tries with 90 g (leg out and 1 N of rope) say anything that the ten with 70 g do not? Same soils as turning/start70.py. Run: python ninety.py > ninety.txt"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../turning"), os.path.join(HERE, "../timeline")]
import numpy as np, expect as E
from multiprocessing import Pool
def go(a): return a, np.array(E.hand(a)[1]["d40"])
if __name__ == "__main__":
    G = ("settled loam", "dug bed", "firm lawn"); J = [("hand", g, s, w, d) for g in G for s in (0, 1) for w, d in ((150, 45), (150, 20), (70, 20), (90, 20))]
    with Pool() as p: r = dict(p.map(go, J))
    print("only gardens with a YES on the first visit; one drill flat, 40 turns, past 2 cm in x of 100")
    for g in G:
        for s in (0, 1):
            q = lambda w, d: r["hand", g, s, w, d]; yes = (q(150, 45) >= 20) & (q(150, 20) >= 20); a, b = q(70, 20)[yes] >= 20, q(90, 20)[yes] >= 20
            print(f"{g:13s} {'second' if s else 'first':7s} 70 g {100*a.mean():3.0f}  90 g {100*b.mean():3.0f} | 70 no but 90 yes {100*(~a & b).mean():3.0f} | of the gardens where 70 g fails, 90 g passes in {100*(b[~a]).mean() if (~a).any() else 0:3.0f} | middle depth 70 g {np.median(q(70,20)[yes]):.0f}, 90 g {np.median(q(90,20)[yes]):.0f} mm")
