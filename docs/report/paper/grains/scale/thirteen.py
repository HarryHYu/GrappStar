"""The sums behind SOIL_CHECK.md and SCALE.md again, with the old drill (0: 16 mm) and the new one (1: 13 mm, 65 mm in the soil). Needs numpy, scipy."""
import sys, os; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),*[".."]*5)); sys.path[:0]=[R+"/docs/next_version/anchor_b/sums",R+"/kedge/soil"]
import hold as H, ranges as RG, dart_hold as DH, numpy as np
from multiprocessing import Pool
def j(a):
    if a[0]=="soil":
        D=dict(DH.DART)
        if a[2]: D.update(w=.013,tip=106.8)      # 65 mm in the soil: 4.1 mm longer than 60.7
        f=RG.dist(a[1],D=D,n=200); return a,[round(float(np.percentile(f,p)),1) for p in (10,50,90)]
    _,f,new=a; L,w=(.065,.013) if new else (.063,.016); r=H.summary((L*f,lambda s:w*f,50,0,2)); return a,{k:[round(v[q]/9.81,2) for q in ("best","low","high")] for k,v in r.items()}
J=[("soil",c,n) for c in RG.CL for n in (0,1)]+[("scale",f,n) for f in (1,2,2.5,3,4) for n in (0,1)]
with Pool() as p:
    for r in p.imap(j,J): print(*r,flush=True)
