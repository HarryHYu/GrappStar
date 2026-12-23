"""Export the present launcher (D51 build) at full CAD resolution for the pictures. Reads the repository only, writes into DATA.

    cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -W ignore ../docs/media/src/export_base.py DATA
"""
import os, sys, json, base64
os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("GS_BASE") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "base"))
sys.path.insert(0, BASE)
from cad.lib import prim, tf
from tools import build3d as B3
DATA = sys.argv[1]; os.makedirs(DATA, exist_ok=True)


class Store:
    """like build3d.Store, but keeps the whole mesh"""
    def __init__(self): self.items, self.geo = {}, {}
    def add(self, iid, name, color, M, solid=None, vf=None):
        v, f = prim.mesh_of(solid) if vf is None else vf
        self.items[iid] = dict(n=name, c=color, m=B3.mat(M)); self.geo[iid] = (np.asarray(v, np.float32), np.asarray(f, np.uint32))
        return iid


St = Store()
L = B3.launcher(St)
A, P, W, D = L["A"], L["P"], L["W"], L["D"]
W0 = L["W0"]
pack = A.parts["winch_line_pack"]
St.add("winch_line_pack", "line on the drum", "#f0c000", W0["winch_line_pack"], pack.solid)
S0 = dict(cock=0.0, clutch=0.0)
JW0 = A.joint_world(S0)
V0 = A.values(S0)
rec = {}
for k, it in St.items.items():
    r = dict(it)
    M = np.vstack([np.asarray(it["m"]).reshape(3, 4), [0, 0, 0, 1]])
    if k in A.parts:
        p = A.parts[k]
        r.update(joint=p.joint, material=p.material, notes=p.notes, print_tf=None if p.print_tf is None else np.asarray(p.print_tf).tolist(), place=np.asarray(p.place).tolist())
    r["M0"] = M.tolist()
    rec[k] = r
np.savez(os.path.join(DATA, "base_mesh.npz"), **{f"{k}|v": g[0] for k, g in St.geo.items()}, **{f"{k}|f": g[1] for k, g in St.geo.items()})
joints = [dict(name=j.name, parent=j.parent, kind=j.kind, origin=list(j.origin), axis=list(j.axis), base=None if j.base is None else np.asarray(j.base).tolist(), v0=float(V0[j.name])) for j in A.joints.values()]
lh = W.line_head(P, S0)
n = L["n"]
info = dict(parts=rec, joints=joints, dart_place=np.asarray(L["dart"](P)).tolist(), R=np.asarray(L["R"]).tolist(),
            spring=dict(P.SPRING), pin_w=float(D.PIN_W), pin_ys=list(D.PIN_YS), pin_s=float(D.PIN_S), gate_u=float(D.gate_pin_u(P)), u_c_home=float(n["u_c_home"]), stroke=float(n["stroke"]),
            line_head=[[list(map(float, p)) for p in lh[0][0][0]], [float(x) for x in lh[1]]], n={k: float(v) for k, v in n.items() if isinstance(v, (int, float))},
            screws=L["seats"], deck_z=float(L["dz"]))
json.dump(info, open(os.path.join(DATA, "base.json"), "w"), default=str)
# where the dart sits on the sled at rest
json.dump(sorted(St.items), open(os.path.join(DATA, "names.json"), "w"), indent=0)
# checks of the joint values of the mission page against the present parts
print(len(rec), "pieces", sum(len(g[1]) for g in St.geo.values()), "triangles")
print([k for k in rec if k not in A.parts])
