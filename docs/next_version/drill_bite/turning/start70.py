"""The second drill visit behind door YES: ten flat tries with 70 g. Two questions, both with the sums that are here already (turned.py, expect.py; the soils are the same draws):
1. How hard does the rope press each drill, at which depth and at which lean?   2. In how many gardens with a YES on the first visit does a flat drill with 70 g pass 2 cm?
Run: python start70.py > start70.txt   (about half a minute)"""
import numpy as np, expect as E, turned as t, life
from multiprocessing import Pool
def go(a): return a, np.array(E.hand(a)[1]["d40"])
if __name__ == "__main__":
    print("1. The dart: push on each drill in grams, along the drill. Arms on their stops")
    print("depth along the drill mm   lean of the drill deg   " + "   ".join(f"rope {p} N" for p in (0, 1, 2, 3)))
    if 3. not in life.POSE: life.POSE[3.] = life.table(3.)
    for d in (0, 5, 10, 15, 20, 30, 40, 50): print(f"{d:10d} {np.interp(d, life.LG, life.ANG):25.0f}            " + "   ".join(f"{np.interp(d, life.LG, life.POSE[float(p)][0]) / .00981:8.0f}" for p in (0, 1, 2, 3)))
    J = [("hand", g, s, w, d) for g in ("settled loam", "dug bed", "firm lawn") for s in (0, 1) for w, d in ((150, 45), (150, 20), (70, 20), (20, 20), (300, 45))]
    with Pool() as p: r = dict(p.map(go, J))
    print("\n2. One drill in the hand, 40 turns. Past 2 cm in x of 100 gardens. Last columns: only gardens with a YES on the first visit (150 g, past 2 cm at 45 and at 20 degrees)")
    for g in ("settled loam", "dug bed", "firm lawn"):
        for s in (0, 1):
            q = lambda w, d: r["hand", g, s, w, d]; yes = (q(150, 45) >= 20) & (q(150, 20) >= 20); y = q(70, 20)
            print(f"{g:13s} {'second' if s else 'first':7s} 150 g 45 deg {100*(q(150,45)>=20).mean():3.0f} | 150 g flat {100*(q(150,20)>=20).mean():3.0f} | 70 g flat {100*(y>=20).mean():3.0f} | 20 g flat {100*(q(20,20)>=20).mean():3.0f} || YES {100*yes.mean():3.0f}, of these 70 g flat passes {100*(y[yes]>=20).mean():3.0f}, depth there {np.percentile(y[yes],(10,50,90)).round()} mm; 150 g flat passes but 70 g not: {100*((q(150,20)>=20)&(y<20)).mean():.0f}")
