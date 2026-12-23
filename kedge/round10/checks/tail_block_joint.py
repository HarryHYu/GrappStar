"""where the socket block at the tail meets the body's side walls: material along y at a few heights (gaps show as separate pieces).   python tail_block_joint.py OUT"""
import sys, numpy as np, manifold3d as m3
O=sys.argv[1]; z=np.load(O+"/frame.npz"); M=m3.Manifold(m3.Mesh(vert_properties=np.asarray(z["v"],np.float32),tri_verts=np.asarray(z["f"],np.uint32)))
for h in (-14,-13,-12.5,-12,-11,-10.5,-10.1,-9.5,-8):
    out=[]
    for s in (1,-1):
        for x in (147.0,150.5):
            c=m3.Manifold.cube([.02,8,.02]).translate([x,5.5 if s>0 else -13.5,h]); q=(M^c).decompose(); out.append("%s x %.1f: "%("one side  " if s>0 else "other side",x)+" ".join("%.2f..%.2f"%tuple(sorted((abs(p.bounding_box()[1]),abs(p.bounding_box()[4])))) for p in sorted(q,key=lambda p:abs(p.bounding_box()[1]))))
    print("z %5.1f  "%h+" | ".join(out))
