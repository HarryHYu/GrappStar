"""THEIR depth model, settled soil, sorted by the stickiness (cohesion) of each drawn soil. Seven Danish fields: 9.7 to 16.8 kPa measured.  python3 sticky.py > sticky.txt"""
import sys,pathlib,numpy as np
sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/"machine"))
import holds as h
S0=h.mo.soils; ALL=[(s,x) for s,x in S0("settled loam",rng_q=h.mo.BOOKS["settled loam"],N=600)]
c=np.array([s["c"]/1e3 for s,_ in ALL]); print("stickiness the depth model draws for settled soil, kPa: middle %.1f, 10 to 90 of 100: %.1f to %.1f, all %.1f to %.1f"%(np.median(c),*np.percentile(c,(10,90)),c.min(),c.max()))
for lo,hi in ((0,9.7),(9.7,16.8),(16.8,99)):
    sub=[a for a,k in zip(ALL,c) if lo<=k<hi][:60]; h.mo.soils=lambda *a,**q:iter(sub)
    for m in (3,):
        for T in (.13,.25):
            d=sum((h.go(("settled loam",68,round(h.lift(m)*2/3,2),T,.01145,.3,w))[1] for w in (0,1)),[]); w=[q[1] for q in d]
            print(f"{lo} to {hi} kPa ({len(sub)} soils), {m} kg, motor {T}: in / lifts / motor stands {[round(100*w.count(n)/len(w)) for n in ('in','rover lifts','motor')]}, middle depth {np.median([q[0] for q in d]):.0f} mm")
