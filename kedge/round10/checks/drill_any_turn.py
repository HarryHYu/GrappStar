"""the real drill mesh, turned in steps, on the first degrees of the arm's way out, against the body.   python drill_any_turn.py OUT [parts,to,try]"""
import sys, json, math, numpy as np, manifold3d as m3
O=sys.argv[1]; tgt=(sys.argv[2] if len(sys.argv)>2 else "frame,cover_belly,tail_plate,cover_top").split(",")
J=json.load(open(O+"/parts.json")); P=J["P"]
def man(n): z=np.load(f"{O}/{n}.npz"); return m3.Manifold(m3.Mesh(vert_properties=np.asarray(z["v"],np.float32),tri_verts=np.asarray(z["f"],np.uint32)))
F={n:man(n)^m3.Manifold.cube([60,60,60]).translate([110,-30,-30]) for n in tgt}
for s,pos in (("L",23),("R",-23)):
    A=man(f"drill_leg_{s}_auger"); worst=(0,); n_hit=0; turns=range(0,360,20)
    for turn in turns:
        hit=False
        for dep in range(0,13):
            a=A.rotate([turn,0,0]).rotate([0,dep,0]).translate([50,pos,11])
            for n,f in F.items():
                x=a^f; v=x.volume()
                if v>0.02:
                    hit=True
                    if v>worst[0]: b=np.round(x.bounding_box(),1).tolist(); worst=(round(v,2),n,"drill turned %d deg"%turn,"arm at %d deg"%dep,b)
        n_hit+=hit
    print("drill %s: touches in %d of %d turn positions; worst: %s"%(s,n_hit,len(turns),worst))
