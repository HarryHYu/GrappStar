"""Second drill visit, ten flat tries: with how many grams? 47 g = leg out, rope loose (what programs alone can give, so 50 g on the scale). 66 g = rope 1 N alone. 87 g = both, which needs something springy in the rope. Same soils as turning/start70.py. Run: python how_many_grams.py > how_many_grams.txt"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../turning"), os.path.join(HERE, "../timeline")]
import numpy as np, expect as E
from multiprocessing import Pool
def go(a): return a, np.array(E.hand(a)[1]["d40"])
if __name__ == "__main__":
    G = ("settled loam", "dug bed", "firm lawn"); W = (26, 47, 50, 70, 90, 150); J = [("hand", g, s, w, 20) for g in G for s in (0, 1) for w in W] + [("hand", g, s, 150, 45) for g in G for s in (0, 1)]
    with Pool() as p: r = dict(p.map(go, J))
    print("one drill flat (20 degrees), 40 turns, past 2 cm in x of 100 gardens. ALL = every garden, YES = only gardens with a yes on the first visit (150 g, leaning and flat)")
    for g in G:
        for s in (0, 1):
            q = lambda w, d=20: r["hand", g, s, w, d]; yes = (q(150, 45) >= 20) & (q(150) >= 20); f = yes & (q(50) < 20); P = lambda x: f"{100*x.mean():3.0f}"
            print(f"{g:13s} {'second' if s else 'first':7s} ALL " + "  ".join(f"{w} g {P(q(w)>=20)}" for w in W) + " | YES " + "  ".join(f"{w} g {P(q(w)[yes]>=20)}" for w in W[:-1]) + f" | where 50 g fails: 70 g passes {P(q(70)[f]>=20)}, 90 g {P(q(90)[f]>=20)} | depth with 50 g there, 10 / 50 / 90 %: " + " / ".join(f"{x:.0f}" for x in np.percentile(q(50)[yes], (10, 50, 90))) + " mm")
