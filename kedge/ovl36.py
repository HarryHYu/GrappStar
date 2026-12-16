"""python3 ovl36.py OUT a b [dep_deg] : bounding box and volume of the overlap of two parts (folded unless dep_deg)"""
import sys, json, math, numpy as np, manifold3d as mf
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
OUT, A, B = sys.argv[1:4]; D = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
J = json.load(open(OUT + "/parts.json")); PP = {p["name"]: p for p in J["parts"]}
def world(n):
    chain = []; q = PP[n]
    while True:
        chain.append(q)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    T = np.eye(4)
    for i, q in enumerate(chain[::-1]):
        T = T @ (TM(q["pos"]) @ RM(math.radians(q.get("sgn", 1) * (D if q.get("joint") == "deploy" else 0)), [0, 1, 0]) if (i == 0 and q.get("axis")) else TM(q["pos"]))
    z = np.load(f"{OUT}/{n}.npz"); v = (np.c_[z["v"], np.ones(len(z["v"]))] @ T.T)[:, :3]
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(z["f"], np.uint32)))
I = world(A) ^ world(B)
print("vol %.2f" % I.volume(), "bbox", np.round(I.bounding_box(), 2))
for c in I.decompose():
    if c.volume() > 0.05: print("  piece %.2f" % c.volume(), np.round(c.bounding_box(), 2))
