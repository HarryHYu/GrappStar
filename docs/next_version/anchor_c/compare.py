"""Same five soils, same soil ranges and the same guessed hardness as anchor B (anchor_b/sums/start.py, SOIL_CHECK.md 3.4).
Middle and 10 to 90 % of 120 random soils, times a random model error of 1.35 (from validate.py). Run: python compare.py"""
from design import *; from cad import SIZES
from multiprocessing import Pool
# cohesion kPa, friction angle, weight kN/m3, hardness MPa
R5={'dry sand':[((0,0),(30,34),(14.5,15.8),(.05,.25)),((0,.3),(35,40),(15.8,17),(.05,.25))],'damp sand':[((.5,2),(32,38),(16,18),(.1,.5))],
    'dug bed':[((1,3),(25,31),(11,14),(.1,.3))],'settled loam':[((3,8),(27,33),(14,18),(.3,1.))],'firm lawn':[((8,18),(28,35),(15,18),(.7,2.))]}
def draw(nm,k,hard):
    rng=np.random.default_rng([k,3]); C=R5[nm]; c,ph,g,q=C[k%len(C)]; uc=rng.uniform(); u=.5*uc+.5*rng.uniform()
    return soil(rng.uniform(*ph),1e3*rng.uniform(*g),1e3*(c[0]+(c[1]-c[0])*uc),qc=hard*1e6*q[0]*(q[1]/q[0])**u),np.exp(rng.normal()*np.log(1.35))
STOP=160.   # N, the winch stops here, so 160 in the table means '160 or more'
def job(x):
    who,nm,k,hard,lie=x; a=rival() if who=='rival' else ours(SIZES[who]); S,err=draw(nm,k,hard)
    st=on_ground(a) if lie=='eye' else (.002,0.,0.)
    r=pull(a,S,1.2,start=st,stop=STOP/err); T=r['T']*err; p=r['pull']; far=np.nonzero(T>=38)[0]
    f30=release(a,S,'eye',30,stop=STOP/err)[0]*err if who!='rival' and T[400]>1 else np.nan
    T=np.minimum(T,STOP); f30=min(f30,STOP) if f30==f30 else f30
    return T[p<=.05].max(),T[(p>.57)&(p<=.6)].mean(),T[p>=.6].max(),(100*p[far[0]] if len(far) else 999.),f30,r['bad']
def table(who,hard=1.,lie='eye',N=120):
    out={}
    with Pool(4) as p:
        for nm in R5: out[nm]=np.array(p.map(job,[(who,nm,k,hard,lie) for k in range(N)],chunksize=4))
    print(f'\n{who}, hardness x{hard}, start: {lie}'); print(f"{'':14s}first 5 cm      at 60 cm        peak 60-120 cm   cm to 38 N       30 deg line   reaches 38 N  skates (<15 N at 60 cm)")
    for nm,o in out.items():
        f=lambda j: '%4.0f (%.0f to %.0f)'%tuple(np.nanpercentile(o[:,j],(50,10,90))) if np.isfinite(o[:,j]).any() else '-'
        print(f"{nm:14s}",*[f"{f(j):16s}" for j in range(5)],f"{100*np.mean(o[:,3]<900):4.0f} % {100*np.mean(o[:,1]<15):8.0f} %  unsolved steps {int(o[:,5].sum())}")
if __name__=='__main__':
    ALL=(('large',0,'eye'),('large',1,'eye'),('large',1,'flat'),('large',2,'eye'),('middle',1,'eye'),('rival',0,'eye'),('rival',1,'eye'))
    for who,h,l in ([ALL[int(q)] for q in sys.argv[1:]] or ALL): table(who,h,l,100)
