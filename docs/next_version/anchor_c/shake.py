import sys
from design import *
from cad import SIZES
from multiprocessing import Pool
def g(x):
    s,par=x;a=ours(SIZES[s]);st=(0.,-np.radians(29),-np.radians(29));return [hold(pull(a,SOILS[n],.61,start=st,par=par)) for n in TEST]
def h(ang): 
    a=ours({**SIZES['large'],'ang':ang});return ang,np.round(rate(a,.6)).astype(int)
if __name__=='__main__':
    rng=np.random.default_rng(0);P=[tuple(np.array(PAR)*np.exp(rng.normal(size=5)*.4)) for _ in range(150)]
    with Pool(4) as p:
        for s in SIZES: print(s,'10/50/90 %',np.round(np.percentile(np.array(p.map(g,[(s,q) for q in P],chunksize=4)),[10,50,90],axis=0)).tolist())
        for r in p.map(h,(20,24,27,29,31,33,36,40)): print(*r)
