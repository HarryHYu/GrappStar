"""Independent hold calculation for the scoop. SI units, vertical plane, x forward, z up, ground z=0.
Rigid piece, no inertia. Each 1 mm of line travel: find the motion (vx,vz,spin) and line tension T
for which weight + soil + line are in balance (Newton, forces taken at the end of the step).
Soil: faces  - moving into soil on top side: passive wedge (McKyes/Reece trial wedge with side crescents),
               spread with depth, never above deep bearing; underside: bearing capacity (Vesic/Reissner)
      gliding along itself: earth pressure at rest on both sides, plastic friction
      edges  - hardness x thickness x cut width;  arm - Broms 3 Kp for narrow bodies, side friction
      line   - cuts in as an inverse catenary (Neubecker-Randolph) with the hardness as its bearing.
Depth is a result, not an input. The surface stays flat (no heap, no furrow)."""
import os, sys, time
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from numba import njit
from multiprocessing import Pool
R=np.pi/180
# free choices: value, low, high
FREE=dict(eps=(.10,.03,.30),   # sideways slip / travel at which passive pressure is about 3/4 mobilised
 side=(1.,0.,1.5),             # weight of side crescents (3D effect), 1 = McKyes
 arm=(1.,.5,2.),               # arm pressure as multiple of Broms 3Kp
 line=(1.,.2,1.5),             # line bearing as multiple of the hardness
 edge=(1.,.5,2.),              # edge pressure as multiple of the hardness
 keel=(.5,0.,1.),              # share of blunt keel area at the nose that meets the hardness
 K0=(.5,.4,1.),                # earth pressure at rest
 bear=(1.,.5,2.),              # underside bearing multiple
 adh=(.5,0.,1.),               # adhesion / (cohesion*tan(delta)/tan(phi))
 mul=(.4,.2,.6),               # line on soil friction
 dr=(.65,.6,.7))               # plastic friction angle / soil friction angle (given range)
BASE={k:v[0] for k,v in FREE.items()}
# L, width, straight part, keel, edge, arm root, arm length, height root, height end, thickness, mass, coin nose, coin end, fixed angle
SC={'light 104 g':(.118,.129,.18,.0026,.0003,.014,.185,.020,.010,.009,.104,.006,.006,28*R),
    'middle 141 g':(.137,.150,.18,.002,.0003,.016,.215,.024,.012,.0105,.141,.010,.010,28*R),
    # rival: root 97 mm in front of rear so that the total is 36 cm; 1.5 mm edge, 3 mm keel guessed
    'rival 250 g':(.150,.100,.50,.003,.0015,.097,.270,.0064,.0064,.0064,.250,0.,0.,22*R)}
NB,NA=30,24
def shape(s):
    L,W,fr,tk,te,ar,AL,h0,h1,ta,m,cn,ce,ang=s
    # local axes: u along blade rear->nose, w normal to the blade on the arm side
    u=(np.arange(NB)+.5)*L/NB
    wid=lambda x: np.where(x<fr*L,W,W+(.004-W)*(x-fr*L)/(L-fr*L))
    w=wid(u); e=np.linspace(0,L,NB+1); dw=wid(e[:-1])-wid(e[1:])
    B=np.stack([u,w,dw],1)
    a=(np.arange(NA)+.5)*AL/NA; ca,sa=np.cos(ang),np.sin(ang)
    A=np.stack([ar+a*ca,a*sa,h0+(h1-h0)*a/AL],1)
    vb=w.sum()*L/NB*.7*tk; va=A[:,2].sum()*AL/NA*ta
    if m==.25: mb,ma=.182,.068
    else: mb,ma=[(m-cn-ce)*v/(vb+va) for v in (vb,va)]
    cu=(mb*(u*w).sum()/w.sum()+ma*A[:,0].mean()+cn*L+ce*(ar+AL*ca))/m
    cw=(ma*A[:,1].mean()+ce*AL*sa)/m
    P=np.array([L,W,tk,te,ar+AL*ca,AL*sa,ca,sa,ta,h1,m*9.81,cu,cw,L/NB,AL/NA,ar])
    return B,A,P
BG=np.linspace(4,90,44)*R; HG=np.linspace(0,3,16)
def wedge(phi,de,side):
    """trial wedge: tables of normal pressure factor on the blade, weight and cohesion part"""
    rho=np.linspace(8,75,200)*R
    b=BG[:,None,None]; h=HG[None,:,None]; r=rho[None,None,:]
    cr=1/np.tan(r); s=np.sqrt(cr**2+2*cr/np.tan(b))
    D=np.cos(b+de)+np.sin(b+de)/np.tan(r+phi)
    ng=.5*(1/np.tan(b)+cr)*(1+side*2*s*h/3)/D
    nc=(1+cr/np.tan(r+phi))*(1+side*s*h)/D
    ng=np.where(D>.02,ng,1e9); i=ng.argmin(2)
    G=np.take_along_axis(ng,i[...,None],2)[...,0]; C=np.take_along_axis(np.broadcast_to(nc,ng.shape),i[...,None],2)[...,0]
    sb=np.sin(BG)[:,None]*np.cos(de)
    return 2*G*sb, np.maximum(C,0)*sb
@njit(cache=True)
def force(q,v,T,B,A,P,S,kp,kc,ths,out):
    """sum of forces x,z and moment about line end; q = rear edge x,z, blade angle below level"""
    L,W,tk,te,eu,ew,ca,sa,ta,h1,G,cu,cw,db,da,ar=P
    g,phi,c,q0,q1,dl,eps,arm,line,edge,keel,K0,bear,ad,mul,wide=S
    eps*=wide; vs=.05*wide
    cb,sb=np.cos(q[2]),np.sin(q[2]); tx,tz=cb,-sb; nx,nz=sb,cb
    ex=q[0]+eu*tx+ew*nx; ez=q[1]+eu*tz+ew*nz
    td=np.tan(dl); tf=np.tan(phi)
    Nq=np.exp(np.pi*tf)*np.tan(np.pi/4+phi/2)**2; Nc=(Nq-1)/tf; Ng=2*(Nq+1)*tf
    Kp=np.tan(np.pi/4+phi/2)**2
    X=0.;Z=-G; gx=q[0]+cu*tx+cw*nx; M=(gx-ex)*(-G)
    dmax=0.
    for i in range(B.shape[0]):
        u,w,dw=B[i]
        x=q[0]+u*tx; z=q[1]+u*tz; d=-z
        fz=-.02*(v[1]-v[2]*(x-q[0])); Z+=fz; M+=(x-ex)*fz   # weak damper on rise and fall, so a free piece falls at a finite speed
        if d<=0: continue
        dmax=max(dmax,d); f=min(1.,d/.001)
        # velocity; spin positive = nose turning down (angle grows)
        vx=v[0]+v[2]*(z-q[1]); vz=v[1]-v[2]*(x-q[0])
        vn=vx*nx+vz*nz; vt=vx*tx+vz*tz
        m=np.tanh(vn/eps); s0=K0*g*d
        deep=(g*d*Nq*(1+tf)+c*Nc*1.2)
        a=w*db*f
        if m>0:
            p=max(s0,min(g*d*kp+c*kc,deep)); top=s0+(p-s0)*m; bot=s0*(1-m)
        else:
            p=max(s0,bear*(deep+.3*g*w*Ng)); bot=s0-(p-s0)*m; top=s0*(1+m)
        fn=(bot-top)*a
        ft=-((bot+top)*td+2*ad)*a*np.tanh(vt/vs)
        h=q0+(q1-q0)*d/.1
        if vt>0:
            area=dw*te
            if i==B.shape[0]-1: area+=.004*(te+keel*(tk-te))
            ft-=edge*h*area*f*np.tanh(vt/vs)
        fx=fn*nx+ft*tx; fz=fn*nz+ft*tz
        X+=fx;Z+=fz; M+=(x-ex)*fz-(z-ez)*fx
    # arm, axis tangent and normal
    ax,az=ca*tx+sa*nx,ca*tz+sa*nz; bx,bz=-az,ax
    for i in range(A.shape[0]):
        u,w,ht=A[i]
        x=q[0]+u*tx+w*nx; z=q[1]+u*tz+w*nz; d=-z
        fz=-.02*(v[1]-v[2]*(x-q[0])); Z+=fz; M+=(x-ex)*fz
        if d<=0: continue
        f=min(1.,d/.001)
        vx=v[0]+v[2]*(z-q[1]); vz=v[1]-v[2]*(x-q[0])
        vn=vx*bx+vz*bz; vt=vx*ax+vz*az
        p=arm*(3*Kp*g*d+c*min(9.,2+2.3*d/ta))
        if vn*bz>0: p=min(p,g*d*(1+2*d/ta*K0*tf)+2*c*d/ta)   # lifting: soil block above
        else: p+=.4*g*ta*Ng*.5
        fn=-p*ta*da*f*np.tanh(vn/eps)
        sp=np.sqrt(vx*vx+vz*vz+vs*vs*.04)
        sf=2*ht*da*f*(K0*g*d*td+ad)/sp
        ft=-abs(fn)*td*np.tanh(vt/vs)
        if i==A.shape[0]-1 and vt>0: ft-=p*ta*h1*f*np.tanh(vt/vs)
        fx=fn*bx+ft*ax-sf*vx; fz=fn*bz+ft*az-sf*vz
        X+=fx;Z+=fz; M+=(x-ex)*fz-(z-ez)*fx
    # line: T(cos ths - cos tha) = integral of bearing over depth of line end
    tha=ths; de=-ez
    if de>0:
        I=line*.001*(q0*de+(q1-q0)*de*de/.2)
        co=max(np.cos(80*np.pi/180),np.cos(ths)-I/max(T,1e-3)); tha=max(ths,np.arccos(co))
    X+=T*np.cos(tha);Z+=T*np.sin(tha)
    out[0]=X;out[1]=Z;out[2]=M/.1; out[3]=tha;out[4]=dmax;out[5]=T*np.exp(mul*(tha-ths));out[6]=de
@njit(cache=True)
def res(y,q,dt,tha,B,A,P,S,kp,kc,ths,out,r):
    # y = velocity of LINE END (x,z), spin*0.1, tension/10
    v=np.empty(3); v[2]=y[2]/.1
    cb,sb=np.cos(q[2]),np.sin(q[2]); rx=P[4]*cb+P[5]*sb; rz=-P[4]*sb+P[5]*cb
    v[0]=y[0]-v[2]*rz; v[1]=y[1]+v[2]*rx
    q2=q+dt*v; force(q2,v,y[3]*10,B,A,P,S,kp,kc,ths,out)
    r[0]=out[0];r[1]=out[1];r[2]=out[2]; r[3]=10*(y[0]*np.cos(tha)+y[1]*np.sin(tha)-1)
    return q2
@njit(cache=True)
def look(tab,beta,h,BG,HG):
    b=min(max((beta-BG[0])/(BG[1]-BG[0]),0),len(BG)-1.001); k=min(max(h/(HG[1]-HG[0]),0),len(HG)-1.001)
    i=int(b);j=int(k);b-=i;k-=j
    return (1-b)*((1-k)*tab[i,j]+k*tab[i,j+1])+b*((1-k)*tab[i+1,j]+k*tab[i+1,j+1])
@njit(cache=True)
def drag(q,y,n,dt,ths,B,A,P,S,TP,TC,BG,HG,log):
    out=np.zeros(7);o2=np.zeros(7);r=np.zeros(4);r2=np.zeros(4);J=np.zeros((4,4)); bad=0
    tha=ths; D=max(0.,-(q[1]-P[0]*np.sin(q[2])))
    for s in range(n):
        wet=0.;ww=0.
        for i in range(B.shape[0]):
            if q[1]-B[i,0]*np.sin(q[2])<0: wet+=1;ww+=B[i,1]
        w=ww/wet if wet>0 else .01
        kp=look(TP,q[2],D/w,BG,HG);kc=look(TC,q[2],D/w,BG,HG)
        best=1e9; yb=y.copy()
        for att in range(6):
            yy=y.copy()
            if att==1: yy=np.array([1.,0.,0.,.1])
            if att==2: yy=np.array([1.,-.2,.0,.5])
            if att==3: yy=np.array([1.,.2,.0,2.])
            if att==4: yy=np.array([1.,.0,.2,1.])
            if att==5: yy=np.array([1.,.0,-.2,1.])
            # soften the slip laws first (x30), then sharpen step by step; damped least squares when Newton stalls
            for wd in ((1.,1.,1.,1.) if att==0 else (30.,10.,3.,1.)):
                S[-1]=wd; lam=0.
                res(yy,q,dt,tha,B,A,P,S,kp,kc,ths,out,r); e=np.sqrt((r**2).sum())
                for it in range(50):
                    if e<1e-3: break
                    for k in range(4):
                        h=1e-6; yy[k]+=h; res(yy,q,dt,tha,B,A,P,S,kp,kc,ths,o2,r2); yy[k]-=h
                        for m in range(4): J[m,k]=(r2[m]-r[m])/h
                    ok=False; H=J.T@J; gr=J.T@r
                    for z in range(12):
                        HH=H.copy()
                        for k in range(4): HH[k,k]+=lam*(H[k,k]+1e-3)+1e-9
                        dy=-np.linalg.solve(HH,gr); big=np.abs(dy).max()
                        if big>2: dy*=2/big
                        yn=yy+dy; yn[3]=max(yn[3],0.)
                        res(yn,q,dt,tha,B,A,P,S,kp,kc,ths,o2,r2); e2=np.sqrt((r2**2).sum())
                        if e2<e: ok=True; lam=lam*.1 if lam>1e-6 else 0.; break
                        lam=max(lam*6,1e-5)
                    if not ok: break
                    yy=yn; e=e2; r[:]=r2
            S[-1]=1.
            if e<best: best=e; yb=yy.copy()
            if best<1e-3: break
        if best>.05: bad+=1
        y=yb
        q=res(y,q,dt,tha,B,A,P,S,kp,kc,ths,out,r); tha=out[3]; D=out[4]
        log[s,0]=out[5];log[s,1]=D;log[s,2]=q[2];log[s,3]=out[6];log[s,4]=tha
    return q,y,bad
def soils(kind,n,seed=1):
    u=np.random.default_rng(seed).random((n,5)); f=lambda a,b,x:a+(b-a)*x
    # density rank x[0] drives friction and weight; hardness: low end at surface, high end at 10 cm, times 0.6..1.4
    if kind=='dry sand': return [(f(14.5,17,x[0])*1e3,f(30,40,x[0])*R,f(0,300,x[1]),.05e6*f(.6,1.4,x[0]),.25e6*f(.6,1.4,x[0]),x[4]) for x in u]
    if kind=='damp sand':return [(f(16,18,x[0])*1e3,f(32,38,x[3])*R,f(500,2000,x[1]),.12e6*f(.6,1.4,x[2]),1.6e6*f(.6,1.4,x[2]),x[4]) for x in u]
    return [(f(11,14,x[0])*1e3,f(25,31,x[3])*R,f(1000,3000,x[1]),.2e6*f(.6,1.4,x[2]),1.0e6*f(.6,1.4,x[2]),x[4]) for x in u]
DT=.001
def one(a):
    sc,so,fr,up,dt=a
    B,A,P=shape(sc); g,phi,c,q0,q1,x=so
    dl=phi*(fr['dr'] if fr['dr']!=.65 else .6+.1*x)
    S=np.array([g,phi,c,q0,q1,dl,fr['eps'],fr['arm'],fr['line'],fr['edge'],fr['keel'],fr['K0'],fr['bear'],fr['adh']*c*np.tan(dl)/np.tan(phi),fr['mul'],1.])
    TP,TC=wedge(phi,dl,fr['side'])
    # start: nose and line end both on the ground
    from scipy.optimize import brentq
    b=brentq(lambda b:P[4]*np.sin(b)-P[5]*np.cos(b)-P[0]*np.sin(b),.02,1.55) if P[4]!=P[0] else np.pi/2
    q=np.array([0.,P[0]*np.sin(b)+1e-5,b]); y=np.array([1.,0.,0.,.1])
    n=int(round(.66/dt)); m=int(round(.54/dt)); l1=np.zeros((n,5)); l2=np.zeros((m,5))
    q,y,b1=drag(q,y,n,dt,0.,B,A,P,S,TP,TC,BG,HG,l1)
    _,_,b2=drag(q,y,m,dt,0.,B,A,P,S,TP,TC,BG,HG,l2)
    left=[]
    if up:
        for t in (5,10,20):
            l=np.zeros((int(round(.2/dt)),5)); _,_,b3=drag(q,y,len(l),dt,t*R,B,A,P,S,TP,TC,BG,HG,l)
            left+=[l[:,0].max(),l[len(l)//2-1,0],l[-1,0]]
    return np.vstack([l1,l2]),b1+b2,left
def batch(p,sc,ss,fr=BASE,up=True,dt=DT): return p.map(one,[(sc,s,fr,up,dt) for s in ss],chunksize=4)
def m3(x,f='%.1f'): return ' '.join(f%v for v in (np.median(x),))+' ('+' to '.join(f%v for v in np.percentile(x,[10,90]))+')'
def main():
    t0=time.time(); one((SC['light 104 g'],soils('dry sand',1)[0],BASE,False,.01))
    with Pool(4) as p:
        keep={}
        for kind in ('dry sand','damp sand','loose bed'):
            for nm,sc in SC.items():
                if nm[0]=='r' and kind!='dry sand': continue
                r=batch(p,sc,soils(kind,100),up=nm[0]!='r'); L=np.array([a[0] for a in r]); keep[nm,kind]=L
                print(f'\n== {nm}, {kind}, 100 soils; pull in N, middle (10 to 90 %)')
                i=lambda cm:int(round(cm/100/DT))-1
                for cm in (20,40,66,120): print(f'  after {cm:3d} cm {m3(L[:,i(cm),0])}   highest so far {m3(L[:,:i(cm)+1,0].max(1))}   nose depth mm {m3(L[:,i(cm),1]*1e3,"%.0f")}  blade angle {m3(L[:,i(cm),2]/R,"%.0f")}  line end depth mm {m3(L[:,i(cm),3]*1e3,"%.0f")}')
                print('  highest between 60 and 120 cm',m3(L[:,i(60):,0].max(1)))
                print('  never holds (highest < 5 N):',int((L[:,:,0].max(1)<5).sum()),'of 100;  steps without balance:',sum(a[1] for a in r),'of',L.shape[0]*L.shape[1])
                if nm[0]!='r':
                    U=np.array([a[2] for a in r]); P0=np.maximum(L[:,i(66),0],1e-6)
                    ok=P0>5
                    for k,t in enumerate((5,10,20)):
                        if ok.any(): print(f'  line up {t:2d} deg, % of the pull at 66 cm ({ok.sum()} soils over 5 N): highest in next 20 cm {m3(100*U[ok,3*k]/P0[ok],"%.0f")}, after 10 cm {m3(100*U[ok,3*k+1]/P0[ok],"%.0f")}, after 20 cm {m3(100*U[ok,3*k+2]/P0[ok],"%.0f")}')
        print('\n== free choices, light scoop, dry sand, 60 soils, pull after 66 cm; nose depth mm')
        ss=soils('dry sand',60); j=int(round(.66/DT))-1
        def sh(fr,dt=DT):
            r=batch(p,SC['light 104 g'],ss,fr,False,dt); k=int(round(.66/dt))-1
            return m3([a[0][k,0] for a in r])+'  depth '+m3([a[0][k,1]*1e3 for a in r],'%.0f')
        print('  base ',sh(BASE)); print('  step 0.5 mm',sh(BASE,.0005)); print('  step 2 mm',sh(BASE,.002))
        for k,(b,lo,hi) in FREE.items(): print(f'  {k:5s} {lo}: {sh({**BASE,k:lo})}   |  {hi}: {sh({**BASE,k:hi})}')
        r2=SC['rival 250 g']; r=batch(p,r2[:5]+(.014,)+r2[6:],soils('dry sand',60),up=False)
        print('  rival with rod at 14 mm from rear, highest 60 to 120 cm',m3([a[0][600:,0].max() for a in r]))
        print('\n== other reading of the hardness column: one value per soil, drawn between the ends, same at all depths (60 soils)')
        for kind,(lo,hi) in {'dry sand':(.05e6,.25e6),'damp sand':(.12e6,1.6e6),'loose bed':(.2e6,1.0e6)}.items():
            z=np.random.default_rng(2).random(60); ss=[]
            for x,so in zip(z,soils(kind,60)):
                if kind=='dry sand': x=(so[1]/R-30)/10
                ss.append(so[:3]+(lo+(hi-lo)*x,)*2+so[5:])
            for nm in list(SC)[:2]:
                r=batch(p,SC[nm],ss,up=False); print(f'  {nm}, {kind}: after 66 cm',m3([a[0][659,0] for a in r]),' never holds',sum(a[0][:,0].max()<5 for a in r),'of 60')
    # hand check: flat Rankine passive pressure on the projected area at the depth found
    print('\n== hand check, dry sand, middle soil (15.75 kN/m3, 35 deg, 0.15 kPa), after 66 cm')
    for nm in list(SC)[:2]:
        L=np.median(keep[nm,'dry sand'][:,j,:],0); D,b=L[1],L[2]; s=SC[nm]; B,A,P=shape(s)
        z=D-(s[0]-B[:,0])*np.sin(b); w=B[:,1]*(z>0); dz=P[13]*np.sin(b); Kp=np.tan(62.5*R)**2; z=np.maximum(z,0)
        F=(w*dz*(Kp*15750*z+2*150*np.sqrt(Kp))).sum(); wm=w.sum()/max((w>0).sum(),1)
        k3=1+2*D/np.tan(27.5*R)/(3*wm)
        E=(B[:,2]*s[4]*(z>0)*(5e4+2e6*z)).sum(); f=2*(w*P[13]*.5*15750*z).sum()*np.tan(22.75*R)
        print(f'  {nm}: depth {D*1e3:.0f} mm, angle {b/R:.0f}, area {(w*dz).sum()*1e4:.0f} cm2: wedge {F:.1f} N x side factor {k3:.2f} = {F*k3:.1f}; edge {E:.1f}; face friction {f:.1f}; sum {F*k3+E+f:.1f} N; program {L[0]:.1f} N')
    print('\ntime %.0f s'%(time.time()-t0))
if __name__=='__main__': main()
