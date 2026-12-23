"""The fold-flat pivot anchor, the rival plough (rough), soils, shape search.
python design.py          table of the three sizes, all soils, and the pull-out
python design.py --search shape search (about 1 minute)"""
import numpy as np, sys, json
from dragsim import *
RHO=1200.  # kg/m3, PPA-CF or PLA solid (both 1.17 to 1.24)
SOILS={'dry sand, loose':soil(33,15.0e3),'dry sand, middle':soil(36,15.5e3),'dry sand, firm':soil(40,16.3e3),
       'damp sand':soil(35,17e3,1.0e3),'dug bed':soil(28,12.5e3,2e3),'settled loam':soil(30,16e3,5e3),'firm lawn':soil(31,16.5e3,12e3)}
# L fluke tip to rear, W over both flukes, hinge = distance from the rear as part of L, ang = largest opening,
# Ls hinge to eye, hs/ts shank height/thickness, t fluke thickness, palm = half height of the rear bar
BEST=dict(L=.130,W=.130,hinge=.25,ang=32,Ls=.15,hs=.012,ts=.007,t=.003,palm=.006,gap=.016)
def pivot(L,W,hinge,ang,Ls,hs,ts,t,palm,gap,rear=.45,tip=.12):
    B=W-gap; wid=lambda f: B*(1. if f<rear else 1+(tip-1)*(f-rear)/(1-rear))
    area=B*L*(rear+(1-rear)*(1+tip)/2)
    mf=RHO*(area*t*1.25+2*palm*.006*W); xc=L*.42-hinge*L            # 25 % for ribs, 6 mm thick rear bar
    ms=RHO*(Ls+hinge*L*.3)*hs*ts*.85+.001
    a=Anchor((Ls,0),ang,ms,Ls*.45,mf,xc,line_d=.001)
    a.plate(1,-hinge*L,(1-hinge)*L,0,wid,t,n=20,wref=B/2)
    a.edge(1,(1-hinge)*L*.75,0,B*(1-tip)*min(t,.0015),.02)          # sharpened front edges
    a.cross(1,-hinge*L,-palm,palm,W)
    a.bar(0,(0,0),(Ls,0),lambda f:hs*(1-.4*f),ts)
    a.mass=ms+mf; a.area=area
    return a
def fixed(L,W,ang,Ls,hs,ts,t,back=.25,rear=.05,tip=.12,ballast=.02,horn=.81,edge=.0015,mid=None):
    """one-sided rigid scoop, nose weight (kg), horn height as part of L: flat blade, arm joined at back*L from the rear, eye on a line ang above the blade"""
    xs=[0,rear,1] if mid is None else [0,rear,mid[0],1]; ws=[1,1,tip] if mid is None else [1,1,mid[1],tip]
    wid=lambda f: W*float(np.interp(f,xs,ws)); g=(np.arange(400)+.5)/400; prof=np.interp(g,xs,ws); area=W*L*prof.mean()
    mf=RHO*area*t*1.25; ms=RHO*Ls*hs*ts*.85+.001; c,s_=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    mh=RHO*horn*L*.009*ts; xc=(g*prof).sum()/prof.sum()
    a=Anchor((Ls*c,Ls*s_),0,ms+mh,Ls*.45*c*ms/(ms+mh),mf+ballast,(mf*(xc-back)*L+ballast*(.86-back)*L)/(mf+ballast),fixed=True,line_d=.001)
    a.plate(1,-back*L,(1-back)*L,0,wid,t,n=20,wref=W); 
    for k in range(10):                                    # slanting front edges
        u,v=rear+(1-rear)*k/10,rear+(1-rear)*(k+1)/10; a.edge(1,((u+v)/2-back)*L,0,(wid(u)-wid(v))*min(t,edge),.02)
    a.edge(1,(1-back)*L,0,W*tip*min(t,edge),.02)
    a.bar(0,(0,0),a.eye,lambda f:hs*(1-.4*f),ts); 
    if horn: a.bar(0,(-.06*L,.01),(-.06*L,horn*L),.009,ts)
    a.horntop=horn*L; a.mass=ms+mf+ballast+mh; a.area=area; a.ang=ang
    return a
def rival():
    # 250 g plough, 36 cm long in all, blade 22 deg to the rod (their paper); head 150 x 100 mm read off the photo: GUESS
    a=Anchor((.27*np.cos(np.radians(22)),.27*np.sin(np.radians(22))),0,.05,.13,.20,.07,fixed=True)
    a.plate(1,-.02,.13,0,lambda f:.10 if f<.5 else .10*(1-.9*(f-.5)/.5),.004); a.edge(1,.09,0,.09*.003,.02)
    a.bar(0,(0,0),a.eye,.0064,.0064); a.mass=.25; return a
def pull(a,S,drag=.6,start=None,**k):
    if start is None: start=(.004,0.,np.radians(-3)) if not a.fixed else on_ground(a)
    return simulate(a,S,drag,start=start,dist=3.,height=.12,step=.0015,**k)
def hold(r,x=.6): return r['T'][:int(x/.0015)][-30:].mean()
def tipdepth(a,r):
    t=max(e[1] for e in a.e if e[0]==1); return 1000*(r['depth']-t*np.sin(np.radians(r['fluke'])))

def ours(p,ballast=None,**kw):
    """the anchor of cad.py (dimensions in mm) as a simulation model"""
    kw={'edge':.0005,'tip':p['tip'],'mid':p['mid'],**kw}      # 0.4 mm as printed, 0.5 allows for wear
    return fixed(L=p['L']/1e3,W=p['W']/1e3,ang=p['ang'],Ls=p['Ls']/1e3,hs=p['hs']/1e3,ts=p['ta']/1e3,t=p['tp']/1e3,back=p['xb']/p['L'],
                 rear=p['rear'],ballast=.02*p['s']**3 if ballast is None else ballast,horn=p['horny']/p['L'],**kw)
def lawful(a,S,lo=2.2,hi=3.7):
    """no simulation: the measured model anchors held lo..hi times gamma*area^1.5 at 3.6 fluke lengths (Wu 2025), dry sand only"""
    return lo*S[0]*a.area**1.5,hi*S[0]*a.area**1.5
def release(a,S,where,angle,stop_at=None,**kw):
    """bury for 0.6 m (or until the line reads stop_at N), then pull at eye / horn / root
    under an angle (0 = level to the rover, 90 = straight up, 160 = up and backwards); biggest force on the way out"""
    import copy
    st=on_ground(a); r=pull(a,S,.61,start=st,**kw); b=copy.copy(a)
    if where=='horn': b.eye=(-.01,a.horntop)
    if where=='root': b.eye=(0.,.02)
    k=-1
    if stop_at and (r['T']>=stop_at).any(): k=int(np.argmax(r['T']>=stop_at))
    q=(-r['depth'][k],np.radians(r['shank'][k]),np.radians(r['fluke'][k]))
    b.line_d=0.
    x=simulate(b,S,.35,start=q,dist=-1.,height=np.radians(angle),step=.001,**kw); return x['T'].max(),x

TEST=['dry sand, loose','dry sand, middle','dry sand, firm','damp sand','dug bed','settled loam']
def rate(a,x=.6,lie='eye'):
    """lie: 'eye' = rests on nose and eye, 'flat' = blade flat on the ground, eye in the air"""
    ang=getattr(a,'ang',None); st=None if ang is None else (on_ground(a) if lie=='eye' else (.002,0.,0.))
    return [float(hold(pull(a,SOILS[n],x+.01,start=st),x)) for n in TEST]
RANGE={'pivot':dict(L=(.09,.17),W=(.09,.17),hinge=(.05,.5),ang=(18,45),Ls=(.09,.26),hs=(.009,.014),ts=(.004,.008),t=(.002,.0035),palm=(.004,.014),gap=(.012,.018)),
       'fixed':dict(L=(.09,.17),W=(.08,.17),ang=(18,45),Ls=(.09,.25),hs=(.012,.032),ts=(.004,.007),t=(.0025,.0035),back=(.05,.6))}
MAKE=dict(pivot=pivot,fixed=fixed)
SIG=30e6     # allowed bending stress in the arm at 150 N (PLA breaks near 50 to 60 MPa: GUESS from data sheets)
def stress(a,p,F=150.):
    """bending of the arm root when the line pulls with F, at the worst angle seen in middle sand"""
    r=pull(a,SOILS['dry sand, middle'],.61,start=on_ground(a))
    ok=r['T']>20
    if not ok.any(): return 1e9
    return float(np.max(np.abs(r['stop'][ok])/r['T'][ok])*F/(p['ts']*p['hs']**2/6))
def trial(a_):
    kind,p,mmax=a_; a=MAKE[kind](**p)
    if a.mass>mmax: return -9.,p,a.mass,[]
    f=rate(a)
    if kind=='fixed' and stress(a,p)>SIG: return -5.,p,a.mass,f
    return float(np.mean(np.log(np.clip(f,1,250)))),p,a.mass,f
def search(kind,mmax=.12,seconds=25,seed=0):
    from multiprocessing import Pool
    import time
    rng=np.random.default_rng(seed); R=RANGE[kind]; k=list(R); lo=np.array([R[i][0] for i in k]);hi=np.array([R[i][1] for i in k])
    P=[rng.uniform(lo,hi) for _ in range(300)]; best=[]; t0=time.time(); w=.25; n=0
    with Pool(4) as p:
        while time.time()-t0<seconds:
            best=sorted(best+p.map(trial,[(kind,dict(zip(k,map(float,q))),mmax) for q in P],chunksize=4),key=lambda b:-b[0])[:12]; n+=len(P)
            P=[np.clip(np.array([best[rng.integers(len(best))][1][i] for i in k])+rng.normal(size=len(k))*w*(hi-lo),lo,hi) for _ in range(80)]; w=max(.85*w,.03)
    print(kind,'max',mmax*1000,'g,',n,'shapes tried')
    for b in best[:4]: print(' geo mean %.0f N  %.0f g '%(np.exp(b[0]),b[2]*1000),np.round(b[3]).astype(int),{i:round(v,4) for i,v in b[1].items()})
    return best
if __name__=='__main__' and '--search' in sys.argv:
    print('order:',TEST)
    for kind,m in (('fixed',.105),('fixed',.07)): search(kind,m,25)

if __name__=='__main__' and '--search' not in sys.argv:
    from cad import SIZES
    print('order:',TEST); r=rival(); print(f"{'rival plough':8s} {r.mass*1000:4.0f} g  0.6 m",np.round([hold(pull(r,SOILS[n],.61)) for n in TEST]).astype(int))
    for n,p in SIZES.items():
        a=ours(p); print(f"{n:8s} {a.mass*1000:4.0f} g",*[f"{x} m {np.round(rate(a,x)).astype(int)}" for x in (.2,.4,.6,1.0)]); print('         blade flat at start, 0.6 m',np.round(rate(a,.6,'flat')).astype(int),' scaling law, middle dry sand: %.0f to %.0f N'%lawful(a,SOILS['dry sand, middle']))
        for s in ('dry sand, middle','dug bed','settled loam'):
            print(f"         out again from {s:17s} after 60 cm / after stopping at 50 N:",', '.join('%s %d deg %.0f / %.0f N'%(w,g,release(a,SOILS[s],w,g)[0],release(a,SOILS[s],w,g,50)[0]) for w,g in (('eye',15),('eye',30),('eye',45),('eye',90),('root',90),('root',160))))
