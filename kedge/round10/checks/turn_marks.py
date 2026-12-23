"""today's dart: which turns of the drill let the arm out freely?  (dimples on the thick end; seen from the tail, folded)   python turn_marks.py OUT"""
import sys, numpy as np, manifold3d as m3
O=sys.argv[1]
def man(n): z=np.load(f"{O}/{n}.npz"); return m3.Manifold(m3.Mesh(vert_properties=np.asarray(z["v"],np.float32),tri_verts=np.asarray(z["f"],np.uint32)))
F=man("frame")^m3.Manifold.cube([30,60,60]).translate([140,-30,-30])
for s,pos in (("L",23),("R",-23)):
    A=man(f"drill_leg_{s}_auger"); z=np.load(f"{O}/drill_leg_{s}_auger.npz")["v"]; h=z[(z[:,0]>18)&(z[:,0]<24)]; r=np.hypot(h[:,1],h[:,2]); i=(r>8.7)&(r<9.2); d=h[i].mean(0); a0=np.degrees(np.arctan2(d[2],d[1]))
    ok=[]
    for t in range(0,360,20):
        v=max((A.rotate([t,0,0]).rotate([0,dep,0]).translate([50,pos,11])^F).volume() for dep in range(1,11)); ok.append((round((a0+t)%360),round(v,1)))
    print(s,"dimple direction (0 = left, 90 = up, 180 = right) : overlap mm3",sorted(ok))
