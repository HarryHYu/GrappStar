"""Which flat faces of the black launcher parts carry nothing? Every flat face, a letter box of 9 x 11, 7 x 9 or 5.5 x 7 mm: 1.8 mm of plastic behind it, 3 / 1.5 / 0.8 mm of air in front of it in all four states of the machine
(MEASURED in the drawing). For tools/print_sets.py S_AT.   /tmp/v2/bin/python -W ignore s_faces.py"""
import os,sys; os.environ["GRAPPSTAR_BUILD"]="D51"; os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/../../../../base"); sys.path.insert(0,".")
import numpy as np, trimesh, warnings; warnings.filterwarnings("ignore")
from tools import build_check as BC, print_sets as PS
from cad.lib import prim, tf
import manifold3d as m3, inspect
cl=[c for n,c in inspect.getmembers(BC,inspect.isclass) if hasattr(c,"rp")][0]
M=cl(); S=BC.STATES
I={i.name:i for k in("strong","motor_strong") for i in PS.groups()[k]}
others={}
for nm,it in I.items():
    n=(it.model or (nm,))[0] if it.model else nm
    if n not in M.own: print(nm,"not in model",n); continue
    P=np.asarray(it.print_tf,float); sol=it.solid; me=sol.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts,process=True)
    W={k:np.asarray(M.world[k][n],float) if n in M.world[k] else None for k in S}
    nb={k:m3.Manifold.batch_boolean([s for q,s in M.sol[k].items() if q!=n and s is not None and q not in("crank_on_winch",)],m3.OpType.Add) for k in S}
    if nm not in others: pass
    res=[]
    for f,nr,ar in zip(t.facets,t.facets_normal,t.facets_area):
        if ar<30: continue
        up=(P[:3,:3]@nr)[2]
        if up<-.2: continue
        o=t.triangles[f].reshape(-1,3).mean(0); u=np.cross(nr,[0,0,1.]); u=u/np.linalg.norm(u) if np.linalg.norm(u)>.1 else np.array([1.,0,0]); v=np.cross(nr,u); B=np.c_[u,v,nr]
        pts=t.triangles[f].reshape(-1,3); q=(pts-pts[0])@B; lo,hi=q.min(0),q.max(0)
        for a,b in ((9.,11.),(7.,9.),(5.5,7.)):
            hit=[]
            for x in np.arange(lo[0]+a/2,hi[0]-a/2+.01,max(2,(hi[0]-lo[0])/14)):
                for y in np.arange(lo[1]+b/2,hi[1]-b/2+.01,max(2,(hi[1]-lo[1])/14)):
                    T=np.eye(4); T[:3,:3]=B; T[:3,3]=pts[0]+B@np.array([x,y,0]); T34=T[:3,:]
                    inn=m3.Manifold.cube((a,b,1.8),True).translate((0,0,-.91)).transform(T34); 
                    if (inn^sol).volume()<a*b*1.8*.999: continue
                    c=9.
                    for g in (3.,1.5,.8):
                        out=m3.Manifold.cube((a,b,g),True).translate((0,0,g/2+.02)).transform(T34)
                        if (out^sol).volume()>.01: continue
                        if all((out.transform(W[k][:3,:])^nb[k]).volume()<.01 for k in S): hit.append((g,round(up,2),a,b,np.round(T[:3,3],1).tolist(),np.round(nr,2).tolist())); break
            if hit: res.append((max(hit,key=lambda h:h[0]),len(hit),round(ar))); break
    res.sort(key=lambda r:(-r[0][0],-r[0][2],-r[1]))
    print("##",nm,np.round(np.array(sol.bounding_box()),1).tolist()); [print("   ",r) for r in res[:7]]
