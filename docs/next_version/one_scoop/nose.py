"""Does the front of the blade survive a landing flat on the nose?  python nose.py
Sand pushes on the front part of the lower side. Pressure = k x depth, k from the published hardness of dry sand at 10 cm (0.05 loose, 0.24 middle, 1.0 MPa firm), so force = k A z,
and the energy of the landing gives the peak force sqrt(2 E k A). 80 % of the weight counts (solid model of team A). The front is a beam that starts where the web of the arm ends;
sections are cut out of the real shape. Quasi static: the ringing of the blade is left out."""
from scoop_cad import *; import sys
from shapely.ops import unary_union
def sections(p,b,step=3.):
    o=[]
    for u in np.arange(p['hinge']+p['web']*.86,p['L']-6,step):
        s=b.section(plane_origin=[u,0,0],plane_normal=[1,0,0]); 
        if s is None: continue
        P=unary_union([Polygon(np.asarray(d)[:,1:]).buffer(0) for d in s.discrete]); y=np.array(P.exterior.coords); a=P.area; cz=P.centroid.y; x,z=y[:,0],y[:,1]-cz
        c=x[:-1]*z[1:]-x[1:]*z[:-1]; I=abs(np.sum(c*(z[:-1]**2+z[:-1]*z[1:]+z[1:]**2))/12); o.append((u,I/max(abs(z.max()),abs(z.min())),P.bounds[2]-P.bounds[0]))
    return np.array(o)
def width(p,u): r=p['rear']*p['L']; return np.interp(u,[0,r,p['L']],[p['W'],p['W'],p['nose']])
def worst(p,v,q10,Mg,blade=None,front=(15,30,60)):
    """worst stress (MPa) over how much of the front lies on the sand"""
    b=blade if blade is not None else parts(p)[0]; S=sections(p,b); out=(0,)
    for Lc in front:
        Lc=min(Lc,p['L']*.5); x=np.linspace(p['L']-Lc,p['L'],80); w=width(p,x); A=np.trapezoid(w,x)*1e-6; k=q10*1e6/.1; E=.8*Mg/1e3*v*v/2; F=math.sqrt(2*E*k*A); z=math.sqrt(2*E/(k*A)); q=F/np.trapezoid(w,x)
        for u,Z,_ in S:
            m=x>u; M=np.trapezoid((q*w*(x-u))[m],x[m]) if m.sum()>2 else 0.; s=M/Z
            if s>out[0]: out=(s,u,Lc,F,z*1e3)
    return out
if __name__=='__main__':
    # check against team A's solid model: middle size, 100 N at 6 mm from the tip gives 62 MPa; 0.60 size, 60 N gives 43 MPa
    for s,F in ((.8125,100.),(.60,60.)):
        p=par(s); S=sections(p,parts(p)[0]); print(f'check, size {s}: {max(F*(p["L"]-6-u)/Z for u,Z,_ in S if u<p["L"]-8):.0f} MPa')
    V=[('as drawn',{},25.),('keel 1.5 x thicker',dict(k=1.5),25.),('keel 2 x thicker',dict(k=2.),25.),('flat print, layers along the blade',{},50.),('flat print, keel 1.5 x',dict(k=1.5),50.)]
    for s,n in ((.47,'quick 31 g, 1 m drop'),(.60,'61 g scoop'),(.70,'93 g scoop'),(.8125,'middle 141 g')):
        print(n)
        for t,o,ok in V:
            p=par(s,keelx=o.get('k',1.)); _,g,M,_,_=masses(p)
            r=[f"{v} m/s "+' / '.join('%.1f'%(ok/worst(p,v,q,M)[0]) for q in (.05,.24,1.)) for v in ((4.4,) if s<.5 else (5.,7.))]; print(f'   {t:36s} {M:4.0f} g  factor in loose / middle / firm dry sand:',' | '.join(r))
    p=par(.6);_,g,M,_,_=masses(p);print('61 g, 7 m/s, middle sand:',[round(float(x),1) for x in worst(p,7.,.24,M)],'(MPa, mm from the rear, mm of front on the sand, N, mm into the sand)')
