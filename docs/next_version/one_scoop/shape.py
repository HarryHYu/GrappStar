"""The joint scoop as a model in both sums, and the search for its angle.  python shape.py
Soils of sum C: c, phi, weight as in anchor_c/compare.py, published hardness of garden soils (soil_hardness/HARDNESS.md, table 1 and the ranges below it)."""
from swap import *
from multiprocessing import Pool
BOOK={'dry sand':(.05,2.0),'damp sand':(.12,1.6),'dug bed':(.2,1.0),'settled loam':(.6,2.2),'firm lawn':(.9,3.0)}      # MPa
B=dict(L=.1365,W=.1495,rear=.18,nose=.004,back=.0163,ang=28,Ls=.2153,hs=.0236,ts=.0105,t=.0020,edge=.0005,m=.1215,eye_g=.0097,nose_g=.0097)      # the drawn middle size (scoop_cad.py)
def modC(**k):
    p={**B,**k}; L,W=p['L'],p['W']; prof=lambda f:float(np.interp(f,[0,p['rear'],1],[W,W,p['nose']])); a_=np.radians(p['ang']); c,s=np.cos(a_),np.sin(a_); Ls=p['Ls']
    ma=.35*p['m']; a=simC.Anchor((Ls*c,Ls*s),0,ma+p['eye_g'],(ma*.4*Ls+p['eye_g']*Ls)*c/(ma+p['eye_g']),p['m']-ma+p['nose_g'],.4*L-p['back'],fixed=True,line_d=.001)
    a.plate(1,-p['back'],L-p['back'],0,prof,p['t'],n=20,wref=W)
    for j in range(10): u,v=[p['rear']+(1-p['rear'])*q/10 for q in (j,j+1)]; a.edge(1,L*(u+v)/2-p['back'],0,(prof(u)-prof(v))*p['edge'],.02)
    a.edge(1,L-p['back'],0,p['nose']*p['edge'],.02); a.bar(0,(0,0),a.eye,lambda f:p['hs']*(1-.5*f),p['ts']); k=L/.1365      # k: size against the middle one
    a.bar(0,(-.016*k,0),(.051*k,.107*k),.005*k,.005*k,count=2); a.cross(1,.080*k,0,.022*k,p['ts']*1.2); a.cross(1,-p['back'],0,.004*k,W); a.bar(0,(.02*k,.0107*k),(.14*k,.075*k),.0045*k,.0045*k); a.ang=p['ang']; a.mass=p['m']+p['eye_g']+p['nose_g']; return a
def modA(**k):
    p={**B,**k}; L,W=p['L'],p['W']; A_m=W*(p['rear']+(1-p['rear'])*(1+p['nose']/W)/2)
    return simA.Anchor('joint',L,A_m,p['t'],p['Ls'],p['hs']*.75,p['ts'],p['ang'],p['m']+p['eye_g'],.30,p['back']/L,1e-3,.05,p['edge']/p['t']*.35,0,0,p['nose_g'])
def soilC(nm,k,hard=1.):
    from compare import R5
    rng=np.random.default_rng([k,3]); C=R5[nm]; c,ph,g,_=C[k%len(C)]; u=rng.uniform(); q=BOOK[nm]; h=.5*u+.5*rng.uniform()
    return simC.soil(rng.uniform(*ph),1e3*rng.uniform(*g),1e3*(c[0]+(c[1]-c[0])*u),qc=hard*1e6*q[0]*(q[1]/q[0])**h,top=.5)      # surface half as hard, as in HARDNESS.md
def one(x):
    sim,k,nm,i=x
    if sim=='C': r=design.pull(modC(**k),soilC(nm,i),1.2,start=simC.on_ground(modC(**k)),stop=150.); return min(r['T'][r['pull']>=.6].max(),150)
    r=simA.run(modA(**k),SOILA[nm][i],1.2,.002,line0=3.5,start=.002); return min(r[300:,1].max(),150)
sys.path.insert(0,A); 
def _soilsA():
    sys.modules['dragsim']=simA; m=load('soilsA',A+'/soils.py'); sys.modules['dragsim']=simC; return m.soils()
SOILA=_soilsA(); NS=('dry sand','damp sand','dug bed')
def table(V,n=20):
    J=[]
    for q,k in enumerate(V):
        J+=[(q,('C',k,nm,i)) for nm in NS for i in range(n)]+[(q,('A',k,nm,i)) for nm in NS for i in range(min(9,len(SOILA[nm])))]
    with Pool(4) as p: R=p.map(one,[j[1] for j in J],chunksize=4)
    for q,k in enumerate(V):
        s=f'{str(k):44s}'
        for sim in 'CA':
            s+=f'  sum {sim}: '
            for nm in NS: v=[r for (qq,j),r in zip(J,R) if qq==q and j[0]==sim and j[2]==nm]; s+=f'{nm} {np.median(v):3.0f} N {100*np.mean(np.array(v)>15):3.0f} % | '
        print(s,flush=True)
if __name__=='__main__':
    print('highest pull 60 to 120 cm (150 = more), share over 15 N')
    table([dict(ang=a,Ls=l) for l in (.185,.215) for a in (25,28,30,32,35)]+[dict(ang=30,Ls=.215,**k) for k in (dict(edge=.001),dict(edge=.0002),dict(eye_g=0.,nose_g=0.),dict(eye_g=.02,nose_g=.012),dict(back=.035),dict(W=.17))])
