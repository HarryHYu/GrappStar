"""Check dragsim against published drag tests. Run: python validate.py"""
import numpy as np, json, sys
from dragsim import *
def tri(rear,tip,p=.45):           # width: constant rear, narrowing over the front part
    return lambda f: rear if f<p else rear+(tip-rear)*(f-p)/(1-p)

def ac14(steel_kg=0.63):
    # Sharif et al. 2024: fluke 71.5 long, 90 wide, shank 137.8, model 8700 kg / 24^3 = 0.63 kg, opening 35 max
    a=Anchor((.1378,0),35,.3*steel_kg,.06,.7*steel_kg,.018,line_d=.0015)
    a.plate(1,-.012,.0715-.012,0,tri(.075,.02,.35),.008,wref=.09)     # two flukes with a gap: GUESS from the picture
    a.edge(1,.055,0,.03*.004,.015); a.cross(1,-.012,-.012,.012,.075)
    a.bar(0,(0,0),(.1378,0),.012,.010)
    return a
def stev(L,W,scale,plates,mass,thick,line_d):
    # Stevpris type from the dimensioned side view in Ruinen et al. 2025 (260 long, eye 164 ahead of the tip, 255 high)
    a=Anchor((.427*scale,.235*scale),0,.4*mass,.2*scale,.6*mass,.09*scale,fixed=True,line_d=line_d)
    a.plate(1,0,L,0,tri(W,.15*W,.3),.02*scale,wref=.7*W); a.edge(1,.9*L,0,.4*W*.006*scale,.02*scale)
    a.bar(0,(.06*scale,.03*scale),(.427*scale,.235*scale),lambda f:(.12-.08*f)*scale,thick,count=plates)
    return a
def cases():
    st=lambda fl:(0.0,0.0,0.0)
    return [
     ('AC-14 fluke 71 mm, loose Dr25', ac14(), soil(33,15.2e3), .60,None, dict(F=26,depth=175,open=31)),
     ('AC-14 fluke 71 mm, Dr38',       ac14(), soil(36,15.6e3), .60,None, dict(F=27,open=23)),
     ('AC-14 fluke 71 mm, Dr55',       ac14(), soil(40,16.1e3), .60,None, dict(F=27,open=18)),
     ('AC-14 fluke 71 mm, dense Dr83', ac14(), soil(45,17.0e3), .60,None, dict(F=22,depth=29,open=11)),
     ('4.5 kg MA5P, fluke 260 mm',     stev(.26,.40,1.,2,4.5,.005,.015), soil(37,15.5e3),1.98,'f',dict(F=1200)),
     ('Stevpris 337 mm, two plates, Dr33', stev(.337,.541,1.296,2,7.4,.006,.02), soil(35,14.57e3),1.5,'f',dict(F=2400,depth=245)),
     ('Stevpris 337 mm, two plates, Dr66', stev(.337,.541,1.296,2,7.4,.006,.02), soil(41,15.69e3),1.8,'f',dict(F=1500,depth=120)),
     ('Stevpris 337 mm, one plate, Dr33', stev(.337,.541,1.296,1,7.4,.006,.02), soil(35,14.57e3),3.3,'f',dict(F=5500,depth=455)),
     ('Stevpris 337 mm, one plate, Dr66', stev(.337,.541,1.296,1,7.4,.006,.02), soil(41,15.69e3),3.0,'f',dict(F=3000,depth=275)),
    ]
def one(a_):
    j,par=a_; name,a,S,drag,st,m=cases()[j]; big=drag>1
    start=None if st is None else (0.0,np.radians(-20),np.radians(-20))       # rests on tip and eye
    r=simulate(a,S,drag,start=start,step=.003 if big else .001,par=par,k=2e4 if big else 4e3,ks=3e4 if big else 2e3)
    i=int(.93*len(r['T'])); F=r['T'][i:].mean(); tip=max(e[1] for e in a.e if e[0]==1)
    zt=(r['depth'][-1]-tip*np.sin(np.radians(r['fluke'][-1])))*1000
    return dict(name=name,m=m,F=F,depth=zt,open=r['shank'][-1]-r['fluke'][-1],fluke=r['fluke'][-1],shank=r['shank'][-1],line=r['line'][-1],bad=r['bad'],pull=r['pull'][::20].tolist(),T=r['T'][::20].tolist())
def score(o):
    s=0
    for x in o:
        s+=np.log(max(x['F'],.1)/x['m']['F'])**2
        if x['m'].get('depth'): s+=.5*np.log(max(x['depth'],1)/x['m']['depth'])**2
    return s
def show(o):
    for x in o:
        m=x['m']; print(f"{x['name']:36s} N meas {m['F']:5.0f} sim {x['F']:5.0f} x{x['F']/m['F']:.2f} | depth mm meas {str(m.get('depth')):>4s} sim {x['depth']:4.0f} | opening meas {str(m.get('open')):>4s} sim {x['open']:3.0f} | fluke {x['fluke']:4.0f} shank {x['shank']:4.0f} line {x['line']:3.0f} bad {x['bad']}")
    q=np.log([x['F']/x['m']['F'] for x in o]); print('force: mean ratio %.2f, typical error factor %.2f'%(np.exp(q.mean()),np.exp(np.sqrt((q**2).mean()))))
def fit(seconds=45,seed=1):
    """random search, then smaller and smaller steps round the best; stops after the given time"""
    from multiprocessing import Pool
    import time
    rng=np.random.default_rng(seed); N=len(cases()); t0=time.time()
    lo=np.log([.2,1.5,1,.05,.2]);hi=np.log([1.5,6,2,.4,1.5]); best=[]; P=[np.log(PAR)]+[rng.uniform(lo,hi) for _ in range(79)]; w=.3; n=0
    with Pool(4) as p:
        while time.time()-t0<seconds:
            R=p.map(one,[(j,tuple(np.exp(q))) for q in P for j in range(N)],chunksize=3); n+=len(P)
            best+=[(score(R[i*N:(i+1)*N]),i+n,P[i],R[i*N:(i+1)*N]) for i in range(len(P))]
            best=sorted(best,key=lambda b:b[:2])[:8]
            P=[np.clip(best[rng.integers(len(best))][2]+rng.normal(size=5)*w*(hi-lo),lo,hi) for _ in range(40)]; w=max(w*.8,.02)
    print(n,'tries'); 
    for b in best[:5]: print(round(b[0],2),np.round(np.exp(b[2]),3))
    show(best[0][3])
if __name__=='__main__':
    if '--fit' in sys.argv: fit(int(sys.argv[-1]))
    else:
        from multiprocessing import Pool
        with Pool(4) as p: o=p.map(one,[(j,PAR) for j in range(len(cases()))],chunksize=1)
        show(o); json.dump(o,open('validation.json','w'))
