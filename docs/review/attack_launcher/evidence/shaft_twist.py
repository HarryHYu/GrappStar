"""How much twist do the three standing shafts take, cut every 1.5 mm through their print meshes? Behind ../WHICH_BLACK_ANSWER.md.
   cd GrappStar; kedge/.venv/bin/python -B docs/review/attack_launcher/evidence/shaft_twist.py          (about 1 minute)
W in mm3: greatest shear = twist / W. The grid is checked on a round bar and on a six sided one. Notches and screw holes shorter than a cut are not in it."""
import trimesh, numpy as np, json
from shapely.geometry import Point
from shapely import contains_xy
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
import scipy.sparse as sp
def torsion(poly, n=130):
    """tau_max/T (1/mm3), J: Prandtl on a grid; checked on a round bar and a hexagon"""
    x0,y0,x1,y1=poly.bounds; h=max(x1-x0,y1-y0)/n
    X,Y=np.meshgrid(np.arange(x0-h,x1+2*h,h),np.arange(y0-h,y1+2*h,h)); I=contains_xy(poly,X,Y)
    idx=-np.ones(I.shape,int); idx[I]=np.arange(I.sum()); N=I.sum(); r=[];c=[];v=[]
    a,b=np.where(I); k=idx[a,b]; r+=list(k);c+=list(k);v+=[4.]*N
    for da,db in((1,0),(-1,0),(0,1),(0,-1)):
        q=idx[a+da,b+db]; m=q>=0; r+=list(k[m]);c+=list(q[m]);v+=[-1.]*m.sum()
    u=spsolve(sp.csc_matrix((v,(r,c)),(N,N)),np.full(N,2*h*h)); U=np.zeros(I.shape);U[I]=u
    J=2*U.sum()*h*h; gy,gx=np.gradient(U,h); g=np.hypot(gx,gy); E=np.zeros_like(I)
    # leave out the outermost cell row: stair steps of the grid
    from scipy.ndimage import binary_erosion
    return g[binary_erosion(I)].max()/J, J
R=Point(0,0).buffer(11,128); t,_=torsion(R); print("round 22: W",1/t,"formula",np.pi*22**3/16)
from shapely.geometry import Polygon
def hexa(af): r=af/2/np.cos(np.pi/6); return Polygon([(r*np.cos(np.pi/3*i),r*np.sin(np.pi/3*i)) for i in range(6)])
t,_=torsion(hexa(22)); print("hex 22: W",1/t,"0.188d3",.188*22**3); t,_=torsion(hexa(16.8)); print("hex 16.8: W",1/t,.188*16.8**3)
for n in ("winch_shaft","drum_shaft","motor_shaft"):
    m=trimesh.load(f"base/out/d51/pack/stl/{n}.stl"); z0,z1=m.bounds[:,2]; print(n,m.extents.round(1),m.is_watertight)
    last=None
    for z in np.arange(z0+.6,z1,1.5):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); 
        if s is None: continue
        p,_=s.to_2D(); P=max(p.polygons_full,key=lambda q:q.area); 
        c=P.centroid; ins=P.exterior.distance(c); 
        t,J=torsion(P,90); cur=(round(P.area),round(1/t))
        if last is None or abs(cur[1]-last[1])>60: print(f"  z {z:6.1f} area {P.area:6.0f} middle to edge {ins:5.1f} W {1/t:6.0f} mm3 pieces {len(p.polygons_full)}")
        last=cur

W = 944.0          # winch shaft, six sided end, from the list above. Twist: d51_physics.json, 75 N of pull and the filament breaking
for what, nm in (("75 N of pull", 2.02), ("filament breaks", 6.78)):
    print(f"winch shaft, six sided end, {what}: {nm * 1e3 / W:.2f} MPa, plain (7.5) {7.5 / (nm * 1e3 / W):.2f}, black (15) {15 / (nm * 1e3 / W):.2f}")
for n, mm in ((1, 174), (2, 206), (3, 206)):          # sled hangs so far drawn: ATTACK_LAUNCHER_2, part 1. Spring: params.SPRING
    f = n * (4 + .114 * (23.8 + mm)); print(f"{n} spring(s), sled hangs on the line: {f:.0f} N, winch gear plain {15 / (7.9 * f / 75):.1f}, its six sided shaft plain {7.5 / (f * 2.02e3 / 75 / W):.1f}")
