"""wall thickness at every place that was changed: nearest distance from the new inside faces to the outside skin (dense points, 0.05 apart or so), today and next round
   python walls_new.py OUT38"""
import os
import sys, numpy as np, trimesh, manifold3d as m3
from scipy.spatial import cKDTree
O37=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/out37"; O38=sys.argv[1]
def ld(o,n): z=np.load(f"{o}/{n}.npz"); return trimesh.Trimesh(z["v"],z["f"],process=False)
def box(m,lo,hi):
    M=m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))^m3.Manifold.cube([float(h-l) for l,h in zip(lo,hi)]).translate([float(v) for v in lo]); o=M.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:,:3],np.asarray(o.tri_verts),process=False)
def pts(m,sel,n=150000):
    np.random.seed(0); p,i=trimesh.sample.sample_surface(m,n); k=sel(p,m.face_normals[i]); return p[k]
def wall(name,m,inside,outside):
    a=pts(m,inside); b=pts(m,outside); d,i=cKDTree(b).query(a); k=d.argmin(); print("  %-46s %.2f at %s"%(name,d[k],np.round(a[k],1)),"(%d / %d points)"%(len(a),len(b))); return d[k]
for tag,o in (("today",O37),("next round",O38)):
    print(tag)
    for s in "LR":
        m=box(ld(o,f"drill_leg_{s}_auger"),(8,-12,-12),(60,12,12)); r=lambda p: np.hypot(p[:,1],p[:,2])
        rad=lambda p,n: (p[:,1]*n[:,1]+p[:,2]*n[:,2])/np.maximum(r(p),.1)
        wall(f"drill {s}: over the wire's groove",m,lambda p,n:(r(p)>8.2)&(r(p)<8.8)&(p[:,0]<13)&(rad(p,n)<0.2)&(np.hypot(p[:,1]-0,p[:,2]-9.35)>2.5),lambda p,n:(r(p)>9.3)&(p[:,0]<20)&(rad(p,n)>.9))
        wall(f"drill {s}: roof of the thick end",m,lambda p,n:(p[:,0]>35.0)&(p[:,0]<42.5)&(r(p)>1.6)&(rad(p,n)<0.01)&(n[:,0]<-0.3),lambda p,n:(p[:,0]>28)&(rad(p,n)>.3))
        a=ld(o,f"drill_leg_{s}"); g=1 if s=="L" else -1; m=box(a,(11.6,-12,-12),(33,12,12))
        wall(f"arm {s}: tube wall over its printed ceiling",m,lambda p,n:(g*p[:,1]>5.0)&(r(p)<7.0)&(g*n[:,1]<-0.3)&(p[:,0]>13)&(p[:,0]<BX),lambda p,n:(r(p)>7.7)&(rad(p,n)>.8)) if (BX:=m.bounds[1][0]-0.3) else 0
    m=box(ld(o,"frame"),(26,-8,16),(40,8,24)); wall("body: roof over the leg motor",m,lambda p,n:(np.abs(p[:,0]-33)<6.2)&(np.abs(p[:,1])<5.2)&(p[:,2]>18.7)&(n[:,2]<-0.3),lambda p,n:(n[:,2]>0.3)&(p[:,2]>19))
    m=box(ld(o,"frame"),(145.5,8,-7),(155.5,23,9)); wall("body: between the tail screw's hole and the outside",m,lambda p,n:(np.abs(np.hypot(p[:,1]-14.85,p[:,2]-3.4)-2.0)<0.05)&(p[:,0]>148.4),lambda p,n:(p[:,1]>17.0)&(n[:,1]>0.5)&(p[:,0]<155))
