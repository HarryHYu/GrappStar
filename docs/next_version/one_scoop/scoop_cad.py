"""The joint scoop, ONE piece, printed standing on its rear edge.  python scoop_cad.py
Frame: u along the blade (0 rear, + to the nose), v sideways, n square to the blade (arm side up). mm."""
import numpy as np, trimesh, math
from shapely.geometry import Polygon, Point
RHO=1.24e-3
def par(s=.8125,**k):
    q=dict(s=s,L=168*s,W=184*s,rear=.18,nose=4.,ang=28.,hinge=20*s,Ls=265*s,ts=15.4*s,tw=9.8*s,strut=5.6*s**.5,sat=.62,rim=6.*s,keelx=1.,h0=29*s,h1=14*s,edge=.5,keel=3.7*s**.5*1.05,
           lean=14.,hoop=44.,hoopz=112*s,bar=6.2*s**.5,web=117*s,eye_g=18*s**3,nose_g=18*s**3); q.update(k); return q
def outline(p): L,w,r=p['L'],p['W']/2,p['rear']*p['L']; t=p['nose']/2; return Polygon([(0,-w),(r,-w),(L,-t),(L,t),(r,w),(0,w)])
def hull(P): return trimesh.convex.convex_hull(np.array(P,float))
def eye(p): a=math.radians(p['ang']); return np.array([p['hinge']+p['Ls']*math.cos(a),0,p['Ls']*math.sin(a)])
def plane(poly,t):                                   # polygon in (u,n) -> plate of thickness t in v
    m=trimesh.creation.extrude_polygon(poly,t); T=np.array([[1,0,0,0],[0,0,-1,t/2],[0,1,0,0],[0,0,0,1.]]); m.apply_transform(T); return m
def bar(a,b,r,n=8):
    d=np.array(b,float)-a; L=np.linalg.norm(d); m=trimesh.creation.cylinder(r,L,sections=n); m.apply_transform(trimesh.geometry.align_vectors([0,0,1],d/L)); m.apply_translation((np.array(a)+b)/2); return m
def parts(p):
    o=outline(p); L=p['L']; b=hull([(u,v,n) for u,v in o.exterior.coords[:-1] for n in (0,-p['edge'])]+[(u,v,-p['keel']*p['keelx']) for u in (0,L-26*p['s']) for v in (-4,4)])      # flat on top, keel below, thin edges
    a=math.radians(p['ang']); d=np.array([math.cos(a),math.sin(a)]); n=np.array([-d[1],d[0]]); h=np.array([p['hinge'],0.]); e=h+d*p['Ls']; r=p['h1']/2
    k0,k1=h+d*p['web'],e
    low=lambda f:p['h0']+(p['h1']-p['h0'])*f
    arm=Polygon([(-2,-1),(-2,p['h0']*.62),tuple(h+n*p['h0']*.55),tuple(e+n*r),tuple(e-n*r),tuple(k0-n*low(p['web']/p['Ls'])*.5),(p['web']*1.02,-1)]).union(Point(*e).buffer(r*1.15)).buffer(3).buffer(-3).difference(Point(*e).buffer(min(2.1,r*.67)))
    # the arm gets thinner toward the line end: cut the thick plate with a long wedge
    big=[]
    for q,w in ((h-d*60,p['ts']),(h+d*p['web'],p['ts']),(e+d*30,p['tw'])): big.append([(q+n*k)[[0,1]].tolist()+[w/2] for k in (-200,200)])
    wedge=[hull([(x,s*w,y) for g in pr for x,y,w in g for s in (-1,1)]) for pr in (big[:2],big[1:])]
    A=trimesh.boolean.intersection([plane(arm,p['ts']+2),trimesh.boolean.union(wedge,engine='manifold')],engine='manifold')
    f=math.radians(p['hoop']+p['lean']); H=p['hoopz']/math.cos(math.radians(p['hoop'])); ap=np.array([H*math.cos(f),0,H*math.sin(f)]); w=p['W']/2-p['bar']/2-.5
    hoop=[bar((-3*math.cos(f),s*w,-3*math.sin(f)+.5),ap+np.array([0,-s*1.0,0]),p['bar']/2) for s in (-1,1)]
    q=h+d*p['Ls']*p['sat']; hoop+=[bar(ap,(q[0],0,q[1]),p['strut']/2)] if p['strut'] else []                                          # strut from the peak up to the arm
    m_=p['rim']; hoop.append(hull([(u,v,n_) for v in (-p['W']/2+1,p['W']/2-1) for u,n_ in ((-2,-.5),(-2,m_*.8),(m_*.6,m_*.8),(m_*1.6,-.2))]))      # bar along the rear edge: foot of the print, holds the hoop
    return b,A,hoop
def to_print(p):
    """blade leans back by `lean`, arm and hoop lean to the other side; rear edge down"""
    a=math.radians(p['lean']); return np.array([[math.sin(a),0,math.cos(a),0],[0,1,0,0],[-math.cos(a),0,math.sin(a),0],[0,0,0,1.]])@np.diag([-1,-1,1,1.])
def piece(p):
    b,a,h=parts(p); m=trimesh.boolean.union([b,a,*h],engine='manifold'); m.apply_transform(to_print(p)); base=0.; big=trimesh.creation.box((900,900,400)); 
    base=(trimesh.transform_points([[0,0,0]],to_print(p))[0,2])+.9*p['s']; big.apply_translation([0,0,base+200]); m=trimesh.boolean.intersection([m,big],engine='manifold'); m.apply_translation([0,0,-base]); 
    T=to_print(p).copy(); T[2,3]-=base; return m,T
def solid(p): m,T=piece(p); m=m.copy(); m.apply_transform(np.linalg.inv(T)); return m
def masses(p): m=solid(p); g=m.volume*RHO; e=eye(p); W=[(g,m.center_mass),(p['eye_g'],e*[1,1,1]-[8*p['s'],0,0]),(p['nose_g'],np.array([p['L']-22*p['s'],0,1.]))]; M=sum(w for w,_ in W); return m,g,M,sum(w*np.array(c) for w,c in W)/M,W
if __name__=='__main__':
    for n,s in (('quick',.47),('middle',.8125)):
        p=par(s); m,g,M,c,_=masses(p); q,T=piece(p); z=q.face_normals[:,2]; ov=(z<-math.cos(math.radians(38)))&(q.triangles_center[:,2]>.5)     # flatter than 38 deg above the bed
        print(f"{n}: {g:.0f} g printed + {p['eye_g']:.0f} g line end + {p['nose_g']:.0f} g nose = {M:.0f} g; volume ok {q.is_volume}, bodies {q.body_count}; blade {outline(p).area/100:.0f} cm2; printed {np.round(q.extents)}; steep overhang {q.area_faces[ov].sum():.0f} mm2; on the bed {q.area_faces[(z<-.99)&(q.triangles_center[:,2]<.1)].sum():.0f} mm2")
