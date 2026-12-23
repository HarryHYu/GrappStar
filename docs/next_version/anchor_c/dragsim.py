"""Drag anchor simulation in a vertical plane. Two rigid bodies (shank, fluke) on a hinge
with stops, pulled by a line through soil. Needs numpy + numba.

Soil force on each small face:  pressure = gamma*z*K + c*Kc
  K  goes smoothly from passive (face pushes soil) to nearly zero (face runs away from soil).
  Passive K depends on where the face looks: down = bearing capacity, level = Coulomb passive
  wall, up = lifting the soil on top. Narrow parts get a 3D bonus (1 + K3*z/width, capped).
Friction on faces and on the sides of the shank. The line cuts into the soil and bends
(Neubecker and Randolph chain equation), which lifts the pull angle at the eye.
Units: m, N, rad. x = pull direction, z = up, ground surface z = 0.
"""
import numpy as np
from numba import njit

# Five numbers, the same for every anchor and soil in this folder (fitted in validate.py --fit):
# 3D bonus per depth/width, its cap for level and upward faces, its cap for faces looking down,
# how fast the soil pressure builds up when a face starts to press (level or up), same for down
# Sixth number, NOT fitted (all nine tests were in dry sand): cover in m at which sticky soil on top of a blade holds with full strength.
# A lid that shears off at its edges holds about 4 x cover / width x cohesion, so 2.5 x cohesion needs about 0.6 x width: 5 to 9 cm here. Error found by team A.
PAR = (0.6, 5.0, 1.25, 0.06, 0.42, 0.05)

def soil(phi, gam, c=0.0, delta_ratio=0.7, adh=0.5, qc=0.0, top=1.0):
    """qc = hardness against a cutting edge in Pa (0 = leave it out); top = share of it at the surface, full from 5 cm on (sticky soil)"""
    p = np.radians(phi); d = delta_ratio*p
    # Coulomb passive, wall friction limited to phi/2 because the plane wedge overshoots above that
    dd = min(d, p/2)
    kp = np.cos(p)**2/(np.cos(dd)*(1-np.sqrt(np.sin(p+dd)*np.sin(p)/np.cos(dd)))**2)
    nq = np.exp(np.pi*np.tan(p))*np.tan(np.pi/4+p/2)**2
    k0 = 1-np.sin(p)
    return np.array([gam, c, np.tan(d), kp, nq, k0, adh, qc, top])

class Anchor:
    """parts are added as lists of faces; body 0 = shank, 1 = fluke (local axis a points to eye / tip)"""
    def __init__(s, eye, opening, mass_shank, cg_shank, mass_fluke, cg_fluke, fixed=False, line_d=0.001):
        s.e=[]; s.eye=eye; s.open=np.radians(opening); s.fixed=fixed; s.line_d=line_d
        s.m=(mass_shank, cg_shank, mass_fluke, cg_fluke)
    def plate(s, body, s0, s1, h, width, t, n=16, wref=None):
        """plate along the axis, both faces, width = number or function(fraction from s0 to s1)"""
        ds=(s1-s0)/n
        for i in range(n):
            f=(i+.5)/n; w=width(f) if callable(width) else width
            r=wref or w
            for sg in (1,-1):
                s.e.append((body, s0+f*(s1-s0), h+sg*t/2, 0., sg, w*abs(ds), r, 0))
    def edge(s, body, pos, h, area, w, dirn=1):
        s.e.append((body,pos,h,dirn,0.,area,w,2))
    def cross(s, body, pos, h0, h1, width, n=6):
        """plate square to the axis (palm, stock end), both faces"""
        for i in range(n):
            h=h0+(i+.5)/n*(h1-h0)
            for sg in (1,-1): s.e.append((body,pos,h,sg,0.,width*abs(h1-h0)/n,width,0))
    def sides(s, body, p0, p1, height, n=12, faces=2):
        for i in range(n):
            f=(i+.5)/n; q=(np.array(p0)*(1-f)+np.array(p1)*f)
            L=np.hypot(p1[0]-p0[0],p1[1]-p0[1])
            hh=height(f) if callable(height) else height
            s.e.append((body,q[0],q[1],0.,0.,faces*hh*L/n,1.,1))
    def bar(s, body, p0, p1, height, thick, n=14, count=1):
        """sloping bar from p0 to p1 (local): upper and lower narrow faces + sides"""
        p0=np.array(p0,float);p1=np.array(p1,float);L=np.hypot(*(p1-p0));a=(p1-p0)/L;b=np.array([-a[1],a[0]])
        for i in range(n):
            f=(i+.5)/n;q=p0+f*(p1-p0);hh=height(f) if callable(height) else height
            for sg in (1,-1):
                r=q+sg*b*hh/2; s.e.append((body,r[0],r[1],sg*b[0],sg*b[1],count*thick*L/n,thick,0))
        s.sides(body,p0,p1,height,n,2*count)

@njit(cache=True)
def forces(q, v, E, S, P, out):
    # q = hinge x,z, shank angle, fluke angle
    gam,c,tand,kp,nq,k0,adh,qc,top = S; k3,cap,capd,sm,smd,lid=P
    out[:]=0.
    ca=(np.cos(q[2]),np.cos(q[3])); sa=(np.sin(q[2]),np.sin(q[3]))
    lkp,lnq=np.log(kp),np.log(nq)
    for i in range(E.shape[0]):
        b=int(E[i,0]); C=ca[b]; D=sa[b]; s,h=E[i,1],E[i,2]
        rx=s*C-h*D; rz=s*D+h*C; z=-(q[1]+rz)
        if z<=0: continue
        w=v[2+b]; vx=v[0]-w*rz; vz=v[1]+w*rx
        sp=np.sqrt(vx*vx+vz*vz+1e-6)
        A=E[i,5]; cc=c*min(1.,z/0.004)      # cohesion fades in over 4 mm, keeps the solver smooth
        if E[i,7]==1:
            f=(gam*z*k0*tand+adh*cc)*A*1.0
            fx=-f*vx/sp; fz=-f*vz/sp
        else:
            nx=E[i,3]*C-E[i,4]*D; nz=E[i,3]*D+E[i,4]*C
            vn=(vx*nx+vz*nz)/sp
            e=np.arcsin(max(-1.,min(1.,nz)))/(np.pi/2)
            if e<0: K=np.exp(lkp-e*(lnq-lkp)); kc=5.+4.*(-e)
            else:   K=np.exp(lkp*(1-e)+0.3*e); kc=(5.-2.5*e)*(1-nz+nz*min(1.,z/lid))
            lo=max(0.,-e)
            K*=min(cap*(1-lo)+capd*lo,1+k3*z/E[i,6])
            g=np.tanh(vn/(sm*(1-lo)+smd*lo))
            if g>=0: p=gam*z*(k0+(K-k0)*g)+cc*kc*g
            else:    p=gam*z*k0*(1+g)
            if E[i,7]==2 and g>0:      # cutting edge: at least the hardness. Sand reaches it 10 cm deep, sticky soil at once
                p=max(p,qc*g*min(1.,z/(0.1 if c<400 else 0.008))*(1. if c<400 else top+(1-top)*min(1.,z/0.05)))
            tx=vx-(vx*nx+vz*nz)*nx; tz=vz-(vx*nx+vz*nz)*nz
            tt=np.sqrt(tx*tx+tz*tz+1e-6)
            fr=p*tand+adh*cc*(1. if g>=0 else 1+g)
            fx=-A*(p*nx+fr*tx/tt); fz=-A*(p*nz+fr*tz/tt)
        out[0]+=fx; out[1]+=fz; out[2+b]+=rx*fz-rz*fx

@njit(cache=True)
def resid(q0,v,vold,dt,X,E,S,P,G,out,info):
    # G: 0 V,1 k line,2 rover dist,3 rover height,4 line d,5 eye s,6 eye h,7 opening,8 fixed,9..12 masses/cg
    q=q0+v*dt
    forces(q,v,E,S,P,out)
    ex=G[5]*np.cos(q[2])-G[6]*np.sin(q[2]); ez=G[5]*np.sin(q[2])+G[6]*np.cos(q[2])
    fix=G[2]<0; cf,sf=(np.cos(G[3]),np.sin(G[3])) if fix else (1.,0.)     # fix: straight pull in a fixed direction
    ext=X+G[0]*dt-(q[0]+ex)*cf-(q[1]+ez)*sf; T=max(0.,G[1]*ext)
    ze=-(q[1]+ez)
    th=G[3] if fix else np.arctan2(G[3]+ze,G[2])
    if ze>0 and T>1e-6 and not fix:
        qint=G[4]*(S[0]*S[4]*ze*ze/2+9*S[1]*ze)
        th=np.sqrt(th*th+2*qint/max(T,1.0)); th=min(th,1.5)
    tx,tz=T*np.cos(th),T*np.sin(th)
    out[0]+=tx; out[1]+=tz; out[2]+=ex*tz-ez*tx
    g=9.81
    out[1]-=g*(G[9]+G[11]); out[2]-=g*G[9]*G[10]*np.cos(q[2]); out[3]-=g*G[11]*G[12]*np.cos(q[3])
    o=q[2]-q[3]; ks=G[13]; M=0.
    if G[8]>0: M=-ks*(o-G[7])
    elif o>G[7]: M=-ks*(o-G[7])
    elif o<-G[7]: M=-ks*(o+G[7])
    out[2]+=M; out[3]-=M
    m=G[9]+G[11]; J=m*0.05**2
    out[0]-=m*(v[0]-vold[0])/dt; out[1]-=m*(v[1]-vold[1])/dt
    out[2]-=J*(v[2]-vold[2])/dt; out[3]-=J*(v[3]-vold[3])/dt
    info[0]=T; info[1]=th; info[2]=M

@njit(cache=True)
def run(q0,E,S,P,G,drag,step):
    dt0=step/G[0]; q=q0.copy(); v=np.zeros(4); n=int(drag/step)
    X=q[0]+G[5]*np.cos(q[2])-G[6]*np.sin(q[2])
    if G[2]<0: X=X*np.cos(G[3])+(q[1]+G[5]*np.sin(q[2])+G[6]*np.cos(q[2]))*np.sin(G[3])
    rec=np.zeros((n,8))
    r=np.zeros(4);r1=np.zeros(4);info=np.zeros(3);J=np.zeros((4,4));bad=0
    for k in range(n):
        sub=1; done=0.
        dt=dt0
        while done<dt0-1e-12:
            x=v.copy(); ok=False
            sc=np.array([1.,1.,20.,20.])
            resid(q,x,v,dt,X,E,S,P,G,r,info); nr=np.sqrt(np.sum((r*sc)**2))
            for it in range(25):
                if nr<max(0.02,2e-3*info[0]): ok=True; break
                for j in range(4):
                    h=1e-6 if j<2 else 1e-5
                    x[j]+=h; resid(q,x,v,dt,X,E,S,P,G,r1,info); x[j]-=h
                    J[:,j]=(r1-r)/h
                for j in range(4): J[j,j]-=1e-9
                d=np.linalg.solve(J,-r); lam=1.
                while True:
                    xn=x+lam*d; resid(q,xn,v,dt,X,E,S,P,G,r1,info); n1=np.sqrt(np.sum((r1*sc)**2))
                    if n1<nr*(1-0.1*lam) or lam<1e-3: break
                    lam*=.5
                x=xn; nr=n1; r[:]=r1
            if not ok and dt>dt0/30: dt/=2; continue
            if not ok: bad+=1
            resid(q,x,v,dt,X,E,S,P,G,r,info)
            v=x; q=q+v*dt; X+=G[0]*dt; done+=dt; dt=min(dt*2,dt0-done) if dt0-done>1e-12 else dt
        rec[k,0]=(k+1)*step; rec[k,1]=info[0]; rec[k,2]=q[0]-q0[0]; rec[k,3]=-q[1]
        rec[k,4]=q[2]; rec[k,5]=q[3]; rec[k,6]=info[1]; rec[k,7]=info[2]
        if info[0]>G[14]:                       # winch stops here: the rest of the way is not pulled
            for j in range(k+1,n):
                rec[j]=rec[k]; rec[j,0]=(j+1)*step
            break
    return rec,bad

def on_ground(a, sink=0.002):
    """start of a stiff anchor: it stands on its nose and on the eye of the arm, nose only `sink` deep"""
    tip=max(e[1] for e in a.e if e[0]==1); th=-np.arctan2(a.eye[1],a.eye[0]-tip)
    return (tip*np.sin(-th)-sink,th,th)

def simulate(a, S, drag=0.6, start=None, dist=3.0, height=0.0, V=0.05, step=0.001, k=4000., par=PAR, ks=2000., stop=1e9):
    E=np.array(a.e,float); m=a.m
    G=np.array([V,k,dist,height,a.line_d,a.eye[0],a.eye[1],a.open,1. if a.fixed else 0.,*m,ks,stop],float)
    if start is None:
        start=(0.002,0.,-a.open if a.fixed else np.radians(-3))
    q0=np.array([0.,start[0],start[1],start[2]])
    rec,bad=run(q0,E,S,np.array(par,float),G,drag,step)
    return dict(pull=rec[:,0],T=rec[:,1],move=rec[:,2],depth=rec[:,3],shank=np.degrees(rec[:,4]),
                fluke=np.degrees(rec[:,5]),line=np.degrees(rec[:,6]),stop=rec[:,7],bad=bad)
