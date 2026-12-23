"""When to give up: 1 N, then 2 N at 5 degrees, 90 s. If the program stops after WAIT s without the tail sinking one more degree, how many of the holes that would have passed 20 mm are lost, and how long do the hopeless ones run? Run: python giveup.py > giveup.txt"""
import numpy as np, life
from multiprocessing import Pool
life.CASES = {"plan": (90., True, 2., 5.)}
def stop(o, wait):
    t0, best = 4., life.TILT[0]
    for t, L, *_ in o["tr"]:
        a = np.interp(L, life.LG, life.TILT)
        if a <= best - 1: best, t0 = a, t
        if t - max(t0, 4.) >= wait: return t, L
    return o["tr"][-1][:2]
if __name__ == "__main__":
    with Pool() as p: res = dict(p.map(life.job, [(g, w) for g in life.GR for w in life.GAIN], chunksize=1))
    for (g, w), r in res.items():
        r = r["plan"]; ok = [o for o in r if o["tr"][-1][1] >= 20]; no = [o for o in r if o["tr"][-1][1] < 20 and o["why"] != "turning force"]
        print(f"{g:13s}{w:8s} good holes {len(ok):3d} of {len(r)}, " + "; ".join(f"wait {x} s: lose {sum(stop(o, x)[1] < 20 for o in ok)}, mean end depth of the good {np.mean([stop(o, x)[1] for o in ok] or [0]):.0f} mm" for x in (10, 20, 30, 45, 90)) + f"; hopeless {len(no)}")
