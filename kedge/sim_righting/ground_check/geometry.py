"""Contact shapes, masses and inertias of the dart for the ground check, taken from the final CAD meshes (kedge/out37), not typed in.
  ../../.venv/bin/python geometry.py ../../out37 geometry.json
Each piece is the convex hull of a part of the real mesh, thinned to at most N corner points. Units mm, dart axes: x from the nose tip aft,
y left, z up. Pods and leg are given from their own hinge. Also the real dart's rest positions on a flat floor (as a check of the shapes)."""
import json, sys, numpy as np, trimesh
from scipy.spatial import ConvexHull
O = sys.argv[1]; P = json.load(open(O + "/parts.json")); M = json.load(open(O + "/mass_props.json")); par = {q["name"]: q for q in P["parts"]}
def mesh(n):
    p = par[n]; off = np.array(p["pos"], float)
    while p.get("parent"): p = par[p["parent"]]; off += np.array(p["pos"], float)
    return np.load(f"{O}/{n}.npz")["v"] + off
def thin(v, n=60):
    v = v[ConvexHull(v).vertices]
    if len(v) <= n: return v
    pick = [int(np.argmax(np.linalg.norm(v - v.mean(0), axis=1)))]; d = np.linalg.norm(v - v[pick[0]], axis=1)   # farthest points first: keeps the outline
    while len(pick) < n: k = int(np.argmax(d)); pick.append(k); d = np.minimum(d, np.linalg.norm(v - v[k], axis=1))
    return v[pick]
cut = lambda v, a, b: v[(v[:, 0] >= a) & (v[:, 0] <= b)]
fr, tp = mesh("frame"), mesh("tail_plate"); body = np.vstack([fr] + [mesh(n) for n in ("cover_top", "cover_belly", "hatch")])
in_ = lambda v, y: v[np.abs(v[:, 1]) <= y]
H = {"nose": thin(mesh("nose")), "front block": thin(in_(cut(fr, 19.5, 45), 21.05)), "waist": thin(in_(cut(body, 44, 153), 13.3), 80), "tail ring": thin(np.vstack([cut(fr, 150, 156), tp])),
     "cap left": thin(np.vstack([mesh("cap_L"), fr[(fr[:, 1] > 13.2) & (fr[:, 0] < 60) & (fr[:, 0] > 28)]]), 40), "cap right": thin(np.vstack([mesh("cap_R"), fr[(fr[:, 1] < -13.2) & (fr[:, 0] < 60) & (fr[:, 0] > 28)]]), 40)}
piv, hin = np.array([P["P"]["DRILL_X"], 0, P["P"]["DRILL_PIV_Z"]]), np.array([P["P"]["LEG_X"], 0, P["P"]["LEG_Z"]])
POD = {}
for s in "LR":
    a = mesh(f"drill_leg_{s}_auger") - piv
    POD[s] = thin(np.vstack([a, mesh(f"drill_leg_{s}") - piv]), 64)
L = mesh("righting_leg") - hin
LEG = {"blade": thin(cut(L, -8, 119), 48), "pad": thin(cut(L, 117, 130), 60)}
# masses, centres and inertias by moving group; the 15 g of wires, tape, solder ("extras") go with the hull, spread like the hull
G = {}
for n, p in M["parts"].items():
    g = (p.get("printed_g") if p.get("printable") else p.get("bought_g")) or 0.0
    if not g: continue
    z = np.load(f"{O}/{n}.npz"); vol = abs(trimesh.Trimesh(z["v"], z["f"], process=False).volume); J = np.array(p["folded"]["inertia_unit_density_mm5"]) * g / vol
    r = p.get("root"); G.setdefault({"drill_leg_L": "pods", "drill_leg_R": "pods", "righting_leg": "leg"}.get(r, "hull"), []).append((g, np.array(p["folded"]["centroid_mm"]), J))
pt = lambda m, d: m * (d @ d * np.eye(3) - np.outer(d, d))
def tot(l): m = sum(a[0] for a in l); c = sum(a[0] * a[1] for a in l) / m; return m, c, sum(a[2] + pt(a[0], a[1] - c) for a in l)
T = M["totals"]["folded"]; (mp, cp, Ip), (ml, cl, Il), (mh, ch, Ih) = tot(G["pods"]), tot(G["leg"]), tot(G["hull"])
mH = T["mass_g"] - mp - ml; cH = (T["mass_g"] * np.array(T["cg_mm"]) - mp * cp - ml * cl) / mH; IH = Ih * mH / mh
mass = {"dart_g": T["mass_g"], "cg": T["cg_mm"], "hull": dict(g=mH, cg=cH.tolist(), I=(np.diag(IH) * 1e-9).tolist()), "pods": dict(g=mp, cg=(cp - piv).tolist(), I=(np.diag(Ip) * 1e-9).tolist()),
        "leg": dict(g=ml, cg=(cl - hin).tolist(), I=(np.diag(Il) * 1e-9).tolist())}
# rest positions of the real shape on a flat floor
W = np.vstack(list(H.values()) + [v + piv for v in POD.values()] + [v + hin for v in LEG.values()]); hh = trimesh.convex.convex_hull(W); tr, pr = trimesh.poses.compute_stable_poses(hh, center_mass=np.array(T["cg_mm"]), threshold=0.02)
rest = [dict(share=round(float(p), 3), roll=round(float(np.degrees(np.arctan2(*(t[:3, :3].T @ [0, 0, 1])[[1, 2]]))), 1)) for t, p in zip(tr, pr)]
R = lambda D: {k: np.round(v, 2).tolist() for k, v in D.items()}
json.dump(dict(what=__doc__.split("\n")[0], hull=R(H), pods=R(POD), leg=R(LEG), pivot=piv.tolist(), hinge=hin.tolist(), pod_tip=P["P"]["POD_TIP"], pod_y=P["P"]["DRILL_PIV_Y"], deploy_deg=P["P"]["DEPLOY_DEG"], leg_deg=P["P"]["LEG_DEG"],
               tie=[160.0, 0.0, P["P"]["TIE"]["line_z"]], mass=mass, rest_on_flat_floor=rest), open(sys.argv[2], "w"))
print({k: len(v) for D in (H, POD, LEG) for k, v in D.items()}); print(json.dumps(mass, indent=0)); print(rest)
