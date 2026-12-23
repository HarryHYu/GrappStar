"""does the next round still fit the launcher?  Today's dart fits (kedge/out37.fit.log, all states).  So only what sticks out of today's outside
can touch: the drills' longer points (as full round envelopes, any turn), and whatever the body, covers and arms have more than today.
Those pieces are tried against every launcher part in every launcher state of kedge/launcher_fit.py.
   cd base; GRAPPSTAR_BUILD=D51 python launcher_new.py OUT38"""
import sys, os, json, math, time, numpy as np, trimesh, manifold3d as m3
sys.dont_write_bytecode=True; os.environ.setdefault("GRAPPSTAR_BUILD","D51"); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/../base")
O37=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/out37"; O38=os.path.abspath(sys.argv[1]); T0=time.time()
def mesh(o,n): z=np.load(f"{o}/{n}.npz"); return np.asarray(z["v"],float),z["f"]
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
def env(o):                                               # outer radius of the turning drill by x (0.25 bins)
    v,f=mesh(o,"drill_leg_L_auger"); t=trimesh.Trimesh(v,f,process=False); np.random.seed(0); p=np.vstack([v,trimesh.sample.sample_surface(t,600000)[0]]); x=p[:,0]; r=np.hypot(p[:,1],p[:,2]); b=np.arange(8,110,.25)
    return b,np.array([r[(x>=a)&(x<a+.25)].max() if ((x>=a)&(x<a+.25)).any() else 0 for a in b])
b,e37=env(O37); _,e38=env(O38); out=np.flatnonzero(e38>e37+0.04); print("the drill is wider than today only at x %.1f to %.1f from the axle, by at most %.1f; the point ends %.1f before the dart's tail end"%(b[out].min(),b[out].max()+.25,(e38-e37).max(),160-50-b[out].max()-.25))
print("  (folded, along the dart: x %.1f to %.1f of 160)"%(50+b[out].min(),50+b[out].max()+.25))
def drill(grow):
    i0,i1=out.min(),out.max(); pts=[(0,b[i0]-grow)]+[(e38[i]+grow,b[i]) for i in range(i0,i1+1)]+[(e38[i1]+grow,b[i1]+.25+grow),(0,b[i1]+.25+grow)]
    m=m3.CrossSection([pts]).revolve(48); m=m if m.volume()>0 else m3.CrossSection([pts[::-1]]).revolve(48)
    M=m.transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]]); return M.translate((50,23,11))+M.translate((50,-23,11))
pieces={f"points, {g} mm bigger all round" if g else "points":drill(g) for g in (0,.5,1,2,3)}
more=None
for n,p in (("frame",(0,0,0)),("cover_top",(0,0,0)),("cover_belly",(0,0,0)),("drill_leg_L",(50,23,11)),("drill_leg_R",(50,-23,11)),("righting_leg",None)):
    if p is None or not os.path.exists(f"{O38}/{n}.npz"): continue
    d=man(*mesh(O38,n))-man(*mesh(O37,n)); vol=d.volume(); keep=[c for c in d.decompose() if c.volume()>0.02]; print("  %-12s has %.2f mm3 more than today in %d places"%(n,vol,len(keep)))
    for c in keep: c=c.translate(p); more=c if more is None else more+c
if more is not None: pieces["body, covers, arms: all that is more than today"]=more
pieces={k:v.translate((-8,0,0)) for k,v in pieces.items()}      # the launcher model holds the 160 long dart 8 further forward (kedge/run_all37.sh: DART_DX=-8)
print("pieces ready %.0f s"%(time.time()-T0),flush=True)
from cad.lib import prim
from tools.assembly import Assembly
from tools.timeline import timeline
A=Assembly.load(); S_=[S for S in A.extra_states if str(S.get("phase","")).startswith("launch")]
S_+=[S for S in timeline(A.P) if any(float(S.get(k,0) or 0)>0 for k in ("dart_flight","dart_return")) or S.get("phase") in ("load","aim","fire")]
others=[n for n in A.parts if n!="launch_dart"]; hit={k:{} for k in pieces}; print("states",len(S_),"parts",len(others),"%.0f s"%(time.time()-T0),flush=True)
for S in S_:
    W=A.world(S); D={k:prim.place(p,W["launch_dart"]) for k,p in pieces.items()}; B={k:[np.array(q) for q in prim.bbox(d)] for k,d in D.items()}
    lo=np.min([q[0] for q in B.values()],0); hi=np.max([q[1] for q in B.values()],0)
    for n in others:
        s=A.posed(n,S,W); a,c=prim.bbox(s)
        if (np.array(a)>hi).any() or (np.array(c)<lo).any(): continue
        for k,d in D.items():
            v=(d^s).volume()
            if v>1e-3 and v>hit[k].get(n,(0,))[0]: hit[k][n]=(round(v,2),S.get("phase"))
for k,h in hit.items(): print("%-50s %s"%(k,"touches nothing" if not h else h))
print("%.0f s"%(time.time()-T0))
