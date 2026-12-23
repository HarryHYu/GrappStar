"""Sums for the kitchen table test.  python table_sums.py
Scaling: in a dry grain material the pressure grows with depth x weight, so at the same RELATIVE depth force goes with density x length^3. A small piece is therefore calculated
at the full middle size and the result is divided by (full size / small size)^3. What does not shrink with the piece is made larger in that sum instead: the edge (0.5 mm), the cord."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../one_scoop',H+'/../anchor_c']; os.chdir(H)
from shape import *; import scoop_cad as SC
FULL=.8125; G=9.81
# material: bulk density kg/m3, friction angle, hardness at 10 cm in MPa (freshly poured, loose: GUESSED from 0.2 to 0.6 N/cm3 measured by others in loose grains), grain mm
MAT={'salt':((1150,1300),(32,39),(.02,.06),.4),'dry sand':((1400,1600),(31,37),(.02,.08),.4),'sugar':((800,920),(32,38),(.02,.05),.6),'rice':((780,860),(30,37),(.02,.08),4.)}
def mat(n,k):
    r=np.random.default_rng([k,17]); d,p,q,_=MAT[n]; rho=r.uniform(*d); return simC.soil(r.uniform(*p),rho*G,r.uniform(0,30.)*3.25,qc=r.uniform(*q)*1e6),rho      # c: 0 to 30 Pa of clumping, counted 3.25 x in the full size sum
def scoop(s,edge,**k): f=FULL/s; q=SC.par(s,**k); g=SC.masses(q)[1]/1e3*f**3; return modC(edge=edge*f,m=g,eye_g=1e-5,nose_g=1e-5,**{a:b for a,b in k.items() if a=='ang'}),f
def curve(x):
    kind,s,edge,n,k,press,way=x; S_,rho=mat(n,k); a,f=scoop(s,edge) if kind=='scoop' else plough(s,edge); a.line_d=.0006*f
    st=simC.on_ground(a,sink=press*f); r=design.pull(a,S_,way*f,start=st); w=r['pull']/f; T=r['T']/f**3/G*1e3; d=design.tipdepth(a,r)/f; return [float(np.interp(z,w,T)) for z in (.02,.05,.10,.15,.20)]+[float(T.max()),float(np.interp(way,w,d))]
def plough(s,edge):
    """the rival's proportions: blade 150 x 100 mm, 22 deg, arm 270 mm, no hoop; s = size against the real one"""
    f=1/s; a=design.rival(); a.e=[e if e[7]!=2 else (e[0],e[1],e[2],e[3],e[4],.09*edge*f,e[6],2) for e in a.e]; m=PM*f**3/1e3; a.m=(.3*m,a.m[1],.7*m,a.m[3]); return a,f
PM=2.9       # g, printed plough (pieces.py)
def flat(s,edge):                                                    # the older light scoop's angle, joint and arm, hoop as the new one
    f=FULL/s; q=SC.par(s,ang=25.); m=.0050*f**3; return modC(edge=edge*f,ang=25.,back=.0325,Ls=.183,m=m,eye_g=1e-5,nose_g=1e-5),f
def sumA(x):
    kind,s,edge,k,rho,phi=x; f=FULL/s; g0=(2,4,20),(2,5,16),(2.5,3,25),(2.5,4,20),(3,3,30),(3,3,35),(3,4,25),(3,5,20),(3.5,4,35),(4,3,25),(4,4,30)
    so=simA.Soil('t',rho*G,0,33,22,*g0[k])
    if kind=='plough': f=1/s; a=simA.Anchor('r',.15,.075,.004,.27,.0105,.0095,22,PM*f**3/1e3,.35,.1,.0006*f,.1,.5,0,0,0)
    elif kind=='flat': a=modA(edge=edge*f,ang=25,back=.0325,Ls=.183,m=.0050*f**3,eye_g=1e-6,nose_g=1e-6)
    else: a=modA(edge=edge*f,m=SC.masses(SC.par(s))[1]/1e3*f**3,eye_g=1e-6,nose_g=1e-6)
    a.line=.0006*f; r=simA.run(a,so,.2*f,.002,line0=3.,start=.005*f); w,T=r[:,0]/f,r[:,1]/f**3/G*1e3; i=np.searchsorted(w,.19); return T[i:].mean(),T.max()
def curve(x):
    kind,s,edge,n,k,press,way=x; S_,rho=mat(n,k); a,f=dict(scoop=scoop,plough=plough,flat=flat)[kind](s,edge); a.line_d=.0006*f
    r=design.pull(a,S_,way*f,start=simC.on_ground(a,sink=press*f)); w=r['pull']/f; T=r['T']/f**3/G*1e3; d=design.tipdepth(a,r)/f; return [float(np.interp(z,w,T)) for z in (.05,.10,.20)]+[float(T.max()),float(np.interp(way,w,d))]
def plate(k,n,W=.040,top=.010,bot=.035):
    """upright plate: Coulomb passive pressure + side wedges (1 + 0.6 z/W), both as in dragsim.py; low: Rankine, no sides"""
    S_,rho=mat(n,k); kp=S_[3]; z=(top+bot)/2; ph=np.radians(np.random.default_rng([k,17]).uniform(*MAT[n][1])); q=.5*rho*G*(bot**2-top**2)*W; return q*kp*(1+.6*z/W*2)/G*1e3,q*np.tan(np.pi/4+ph/2)**2/G*1e3
def ranges(n='salt'):
    o={}; rho=np.mean(MAT[n][0])
    with Pool(4) as p:
        for name,kind,s,e in (('scoop','scoop',.25,.0005),('small scoop','scoop',.18,.0005),('flat scoop','flat',.25,.0005),('plough','plough',.28,.0008)):
            c=np.array(p.map(curve,[(kind,s,e,n,k,.005,.2) for k in range(60)],chunksize=3)); a=np.array(p.map(sumA,[(kind,s,e,k,rho,0) for k in range(11)]))
            o[name]=(c[:,2],a[:,0]); print(f'{n:9s} {name:12s} sum C at 5/10/20 cm {np.median(c[:,0]):.0f} / {np.median(c[:,1]):.0f} / {np.median(c[:,2]):.0f} g ({np.percentile(c[:,2],10):.0f} to {np.percentile(c[:,2],90):.0f}), nose {np.median(c[:,4]):.0f} mm | sum A at 20 cm {np.median(a[:,0]):.0f} g ({a[:,0].min():.0f} to {a[:,0].max():.0f})',flush=True)
    q=np.array([plate(k,n) for k in range(60)]); o['plate']=(q[:,0],q[:,1]); print(f'{n:9s} plate        with sides {np.median(q[:,0]):.0f}, without sides {np.median(q[:,1]):.0f} g'); return o
if __name__=='__main__':
    for n in ('salt','dry sand','sugar','rice'): ranges(n)
