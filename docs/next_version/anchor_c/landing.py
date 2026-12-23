"""Does a nose first landing help the blade to bite?   python landing.py
1. How deep: energy = hardness x cross-section x way, plus soil sticking to both faces. Same energy rule and the same guessed hardness as anchor B.
2. Then the pull starts with the nose already that deep, the eye of the arm on the ground."""
from compare import *; from cad import outline
from shapely.geometry import LineString
def section(p,x):
    """cross-section of the blade in m2, x mm behind the nose, and its width in m"""
    w=outline(p).intersection(LineString([(p['L']-x,-1e3),(p['L']-x,1e3)])).length; s=p['s']; a=w*min(p['tp'],p['edge']+(p['tp']-p['edge'])*x/p['bevel'])
    if x>.05*p['L']: a+=2*p['rib']*min(p['tc']-p['tp']+p['ribh']*.75,(x-.05*p['L'])*.35)
    if x>.337*p['L']: a+=p['strip']*(p['tc']-p['tp'])
    return a/1e6,w/1e3
def deep(p,S,E):
    gam,c,tand,kp,nq,k0,adh,qc,top=S; d=0.; stick=0.
    while E>0 and d<.12:
        a,w=section(p,d*1000+.5); q=qc*(min(1,d/.1) if c<400 else 1); stick+=2*w*.001*(adh*c+gam*d*k0*tand); E-=(q*a+stick)*.001; d+=.001
    return d
def start(a,d):
    """stiff anchor, nose d deep, eye on the ground"""
    tip=max(e[1] for e in a.e if e[0]==1); f=lambda th:(tip-a.eye[0])*np.sin(th)-a.eye[1]*np.cos(th)      # nose height minus eye height
    T=np.radians(np.linspace(-89,0,2000)); th=T[np.argmin(np.abs(f(T)+d))]; return (-(a.eye[0]*np.sin(th)+a.eye[1]*np.cos(th)),th,th)
def job2(x):
    who,nm,k,h,E=x; a=ours(SIZES[who]); S,_=draw(nm,k,h); d=deep(SIZES[who],S,E); r=pull(a,S,.61,start=start(a,max(d,.002)),stop=100.); return d*1000,min(r['T'][-1],100)>15,r['T'][-1]
if __name__=='__main__':
    with Pool(4) as pool:
        for who,m in (('large',.121),('middle',.070)):
            for h in (1.,2.):
                for v,eff in ((0,0),(7.,.5),(7.,.8)):
                    E=.5*m*v*v*eff; r=np.array(pool.map(job2,[(who,nm,k,h,E) for nm in R5 for k in range(40)],chunksize=5)).reshape(5,40,3)
                    print(f"{who} hardness x{h:.0f}, {E:.1f} J into the soil:",'; '.join(f"{nm} {np.median(q[:,0]):.0f} mm ({np.percentile(q[:,0],10):.0f} to {np.percentile(q[:,0],90):.0f}), bites {100*q[:,1].mean():.0f} %" for nm,q in zip(R5,r)))
