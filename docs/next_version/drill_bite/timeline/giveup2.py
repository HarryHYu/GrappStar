"""giveup.py again with the measured turning gain: if the program stops after WAIT s without the tail sinking one more degree, how many holes that would pass 20 mm are lost? Run: python giveup2.py > giveup2.txt"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../turning"))
import turned as t, numpy as np
from multiprocessing import Pool
W = (10, 20, 30, 45, 60)
def stop(tr, wait):
    t0, best = 4., t.TILT[0]
    for s, L, _ in tr:
        a = np.interp(L, t.LG, t.TILT)
        if a <= best - 1: best, t0 = a, s
        if s - max(t0, 4.) >= wait: return s, L
    return tr[-1][:2]
if __name__ == "__main__":
    with Pool() as p: res = dict(p.map(t.job, [(g, w, None) for g in t.GROUND for w in ("first", "second")], chunksize=1))
    A = np.zeros(len(W)); n = 0
    for (g, w, _), r in res.items():
        r = [o[0] for o in r["90 s, rope"]]; ok = [o for o in r if o[-1][1] >= 20]; no = [o for o in r if o[-1][1] < 20]; lost = [sum(stop(o, x)[1] < 20 for o in ok) for x in W]; A += lost; n += len(ok)
        print(f"{g:13s}{w:7s} good {len(ok):3d} of {len(r)}; lost when waiting {W} s: {lost}; the bad ones then run {[round(float(np.mean([stop(o, x)[0] for o in no] or [0]))) for x in W]} s")
    print(f"all together: {n} good, lost {A.astype(int).tolist()}")
