"""which parts are different from today's, by how much, and whether every printed part is one closed body.   python what_changed.py OUT38"""
import os
import sys, json, numpy as np, trimesh, manifold3d as m3
O37=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/out37"; O38=sys.argv[1]
def man(o,n): z=np.load(f"{o}/{n}.npz"); return m3.Manifold(m3.Mesh(vert_properties=np.asarray(z["v"],np.float32),tri_verts=np.asarray(z["f"],np.uint32)))
A={p["name"]:p for p in json.load(open(O37+"/parts.json"))["parts"]}; B={p["name"]:p for p in json.load(open(O38+"/parts.json"))["parts"]}
assert set(A)==set(B),set(A)^set(B); same=[]
for n in A:
    a,b=man(O37,n),man(O38,n); more=(b-a).volume(); less=(a-b).volume()
    if more<0.02 and less<0.02 and A[n]["pos"]==B[n]["pos"]: same.append(n)
    else: print("%-20s changed: %7.1f mm3 more, %7.1f less   closed %s, bodies %d (today %d)"%(n,more,less,B[n]["watertight"],B[n]["nsolids"],A[n]["nsolids"]))
print(len(same),"parts are the same as today; open meshes:",[n for n in B if not B[n]["watertight"]])
