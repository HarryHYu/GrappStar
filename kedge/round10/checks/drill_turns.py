"""the drill as a round body (any turn of the drill) against every other part: folded, on the way out, fully out, and with the leg swinging.   python drill_turns.py OUT"""
import sys, json, math, numpy as np, trimesh, manifold3d as m3
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
O=sys.argv[1]; J=json.load(open(O+"/parts.json")); PP={p["name"]:p for p in J["parts"]}; P=J["P"]
def raw(n): z=np.load(f"{O}/{n}.npz"); return np.asarray(z["v"],float),z["f"]
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
def top(n):
    while PP[n].get("parent"): n=PP[n]["parent"]
    return n
def T(n,dep,leg):
    p=PP[n]
    if p.get("parent"): return T(p["parent"],dep,leg)@TM(p["pos"])
    a=0 if not p.get("axis") else (leg if p.get("joint")=="leg" else dep); return TM(p["pos"])@RM(math.radians(p.get("sgn",1)*a),[0,1,0])
def at(n,dep,leg): v,f=raw(n); return man((np.c_[v,np.ones(len(v))]@T(n,dep,leg).T)[:,:3],f)
np.random.seed(0); v,f=raw("drill_leg_L_auger"); t=trimesh.Trimesh(v,f,process=False); p=np.vstack([v,trimesh.sample.sample_surface(t,400000)[0]]); r=np.hypot(p[:,1],p[:,2]); xs=np.arange(p[:,0].min(),p[:,0].max(),.5); e=[r[(p[:,0]>=a)&(p[:,0]<a+.5)].max() for a in xs]
def body(g):
    pts=[(0,xs[0])]+[(q+g,a) for a,q in zip(xs,e)]+[(e[-1]+g,xs[-1]+.5+g),(0,xs[-1]+.5+g)]; m=m3.CrossSection([pts]).revolve(72); m=m if m.volume()>0 else m3.CrossSection([pts[::-1]]).revolve(72); return m.transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]])
D=P["DEPLOY_DEG"]; oth=[n for n in PP if top(n) not in("drill_leg_L","coupler_L") and not PP[n].get("flex") and n!="tow_line"]
for g in (0.0,0.3,0.45):
    B=body(g); bad={}
    for dep,leg in [(0,0),(2,0),(4,0),(5,0),(6,0),(8,0),(10,0),(20,0),(30,0),(40,0),(D,0)]+[(0,a) for a in range(10,180,20)]+[(D,a) for a in range(10,180,20)]:
        A=B.transform((T("drill_leg_L_auger",dep,leg))[:3].tolist())
        for n in oth:
            if (dep,leg)!=(0,0) and leg>0 and PP[top(n)].get("joint")!="leg": continue
            o=at(n,dep,leg); a,b=A.bounding_box(),o.bounding_box()
            if any(a[i]>b[i+3] or b[i]>a[i+3] for i in range(3)): continue
            x=(A^o).volume()
            if x>0.02: bad.setdefault(n,[]).append((dep,leg,round(x,2),np.round((A^o).bounding_box(),1).tolist()))
    print("drill grown by %.1f all round:"%g,"touches nothing" if not bad else bad)
