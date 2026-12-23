"""11. The dart against the stick in the same random soils, with each formula for both. Needs scipy, about 40 s. The dart: low = wedge capped by hansen (the method of SOIL_CHECK.md)."""
import numpy as np
from ranges import *
from stick import stick
MAP={"sand_dry":["dry loose sand","dry firm sand"],"sand_damp":["damp sand"],"bed_dug":["dug loose bed"],"loam_settled":["settled moist loam"],"lawn_hard":["firm or rooted lawn"]}
P=lambda x:"/".join(f"{v:.2f}" if v<3 else f"{v:.0f}" for v in np.percentile(x,(10,50,90)))
rng=np.random.default_rng(5)
for k,cl in MAP.items():
    a=[]
    for i in range(40):
        so,kw=draw(rng,cl[i%len(cl)]); D=dict(DART); D["tip"]-=rng.uniform(0,8)
        h,b=(stick(.1,.02,so["c"],so["phi"],so["g"],f,0,24) for f in("hansen","broms"))
        t=[hold(so,D,kw["pitch"],kw["rope_up"],m)["T"] for m in ("low","hansen","broms")]; bl=block(so,D,kw["pitch"],kw["rope_up"]) or 1e9
        a.append([h,b]+[min(x,bl) for x in t])
    a=np.array(a); f=1.5 if k=="sand_dry" else .85
    print(f"{k:13s} stick h {P(a[:,0])} b {P(a[:,1])} | dart low {P(a[:,2])} hansen {P(a[:,3])} broms {P(a[:,4])} | low/best {P(a[:,2]/a[:,0]/f)} broms/broms {P(a[:,4]/a[:,1])} hansen/hansen {P(a[:,3]/a[:,0])} ",flush=True)
