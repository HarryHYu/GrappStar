"""Pose every part of the present launcher in the world frame for a few states and save the triangle meshes (scratch only)."""
import os, sys, json, time
os.environ["GRAPPSTAR_BUILD"]="D51"; os.environ.setdefault("OMP_NUM_THREADS","1")
B=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","base")); sys.dont_write_bytecode=True
sys.path[:0]=[B, B+"/cad/parts"]
import numpy as np
OUT=os.path.dirname(os.path.abspath(__file__))
from tools.params import load_params
from tools.assembly import Assembly
t=time.time(); P=load_params(); a=Assembly.load(P); print("load",time.time()-t, len(a.parts), getattr(a,'errors',None))
CF=233.02/240.87
from cad.lib import tf
states=dict(home=dict(cock=0.0), drawn=dict(cock=CF))
import launch_d54 as D
rows={}
mesh={}
for n,p in a.parts.items():
    s=p.solid
    from cad.lib import prim
    v,f=prim.mesh_of(s)
    mesh[n]=(np.asarray(v,float),np.asarray(f,int))
    rows[n]=dict(material=p.material, printed=p.printed, joint=p.joint, qty=p.qty, mass_g=p.mass_g())
W={k:{n:np.asarray(m).tolist() for n,m in a.world(S).items()} for k,S in states.items()}
np.savez_compressed(OUT+"/parts.npz", **{n+"|v":m[0] for n,m in mesh.items()}, **{n+"|f":m[1] for n,m in mesh.items()})
v=a.values({}) ; print({k:round(x,3) for k,x in v.items()})
n=D.L(P)
line={k:[(np.asarray(q).tolist(), sorted(ok)) for q,ok in D.line_path(P,S)] for k,S in states.items()}
fr=json.load(open(B+"/out/d51/asm.json"))
geo=dict(u_c_home=float(n["u_c_home"]), nose=[float(x) for x in D.nose_axis()], deck_z=float(D.deck_z(P)), pitch=float(D.pitch(P)), stroke=float(n["stroke"]), Y0=float(n["Y0"]),
         dart_knot=[float(x) for x in D.dart_tie(P)["knot"]], footprint=P.LAYOUT["footprint"]["x"]+P.LAYOUT["footprint"]["y"])
W_rail=np.asarray(D._LA()._rail_to_world(P, a.values({})["launch_rail"]))
json.dump(dict(rows=rows,world=W,line=line,geo=geo,rail_to_world=W_rail.tolist()),open(OUT+"/parts.json","w"))
print(geo); print(W_rail); print(time.time()-t)
