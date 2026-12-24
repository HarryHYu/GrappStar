"""How hard and when to pull: the same simulation with other rope plans. Always 1 N from 4 s; then PULL when the tail has sunk by SINK degrees (2 = about 9 mm in, 5 = about 18, 8 = about 27). Run: python plan.py > plan.txt (about a minute)"""
import numpy as np, life
from multiprocessing import Pool
P = {"no rope": (90., False), "1 N only": (90., True, 1., 2.), "1.5 N at 2 deg": (90., True, 1.5, 2.), "1.5 N at 5 deg": (90., True, 1.5, 5.), "2 N at 2 deg": (90., True, 2., 2.), "2 N at 5 deg": (90., True, 2., 5.), "2 N at 8 deg": (90., True, 2., 8.)}
life.CASES = P
if __name__ == "__main__":
    with Pool() as p: res = dict(p.map(life.job, [(g, w) for g in life.GR for w in life.GAIN], chunksize=1))
    print("% of soils: past 20 mm / fully in / slides   (careful | kind | second team)")
    for g in life.GR:
        print("==", g)
        for c in P: print(f"  {c:16s}" + " | ".join("%3.0f /%3.0f /%3.0f" % tuple(100 * np.mean([f(o) for o in res[g, w][c]]) for f in (lambda o: o["tr"][-1][1] >= 20, lambda o: o["tr"][-1][1] >= 55, lambda o: o["slid"] is not None)) for w in life.GAIN))
