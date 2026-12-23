"""Run in base/ of helper/launcher-fix: writes the new shapes to the file named as argument (manifold3d 3.5.4)."""
import os,sys; os.environ["GRAPPSTAR_BUILD"]="D51"; sys.path[:0]=[os.getcwd(),os.getcwd()+"/cad/parts"]
from tools.params import load_params
P=load_params(); import launch_d54 as D, numpy as np, pickle
from cad.lib import bearings as B
o=dict(big=D.big_gear_solid(P),drive=D.drive_gear_solid(P),stub=D.gear_stub_solid(P),sleeve=D.sleeve_solid(P),key=B.csk20_key(True),crank=D.crank_solid(P),ext=D.crank_ext_solid(P),sled=D.sled_solid(P),yoke=D.yoke_solid(P) if hasattr(D,"yoke_solid") else None)
r={}
for k,s in o.items():
    if s is None: continue
    m=s.to_mesh(); r[k]=(np.array(m.vert_properties)[:,:3],np.array(m.tri_verts)); print(k,round(s.volume()),np.round(s.bounding_box(),2))
pickle.dump(r,open(sys.argv[1],"wb"))
