"""are the sloped corners at the ends of the covers' long hooks there?  A small cube at each hook end's outer corner: how full is it (0 = cut away)."""
import sys, json, numpy as np, manifold3d as m3
O=sys.argv[1]; P=json.load(open(O+"/parts.json"))["P"]
def man(n): z=np.load(f"{O}/{n}.npz"); return m3.Manifold(m3.Mesh(vert_properties=np.asarray(z["v"],np.float32),tri_verts=np.asarray(z["f"],np.uint32)))
for n,top in (("cover_top",1),("cover_belly",0)):
    hy0,hy1,hy2,z0,z1=P["HOOK_T"] if top else P["HOOK_B"]; x0=P["X_TC"]+.15 if top else P["NOSE_L"]+2.0; x1=P["X_TP"]-(3.5 if top else 7.6); M=man(n); s_=1 if top else -1
    zm=s_*(z0+z1)/2
    for s in (1,-1):
        for xe,d in ((x0,1),(x1,-1)):
            c=[xe+d*.2,s*(hy2-.2),zm-s_*0.2]; q=m3.Manifold.cube([.2,.2,.2],True).translate(c); print(n,"left" if s>0 else "right","front" if d>0 else "tail","corner: %.0f %% full"%(100*(M^q).volume()/q.volume()))
