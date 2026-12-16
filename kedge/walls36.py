"""v36 minimum wall of every printed part from the exact meshes: python3 walls36.py OUT [N]
From N surface samples a ray goes inward (against the face normal); the wall is the distance to the first face that looks the other
way (normal dot < -0.5), so rays that graze a neighbouring face at a corner do not count. Reports min, 1st and 5th percentile and where
the thinnest 0.5 % are (bounding box of those samples)."""
import sys, json, numpy as np, trimesh
OUT = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 12000
J = json.load(open(f"{OUT}/parts.json"))
res = {}
for p in J["parts"]:
    n = p["name"]
    if not p["printable"] or n.endswith("_R"): continue
    z = np.load(f"{OUT}/{n}.npz"); m = trimesh.Trimesh(z["v"], z["f"], process=True)
    pts, fi = trimesh.sample.sample_surface_even(m, N, seed=3)
    nr = m.face_normals[fi]
    loc, ri, ti = m.ray.intersects_location(pts - nr * 1e-4, -nr, multiple_hits=True)
    d = np.full(len(pts), np.inf)
    ok = (m.face_normals[ti] * nr[ri]).sum(1) < -0.5
    dist = np.linalg.norm(loc - pts[ri], axis=1)
    for r, dd, o in zip(ri, dist, ok):
        if o and dd > 1e-3 and dd < d[r]: d[r] = dd
    good = np.isfinite(d)
    dv = d[good]; P_ = pts[good]
    k = max(3, int(0.005 * len(dv))); idx = np.argsort(dv)[:k]
    res[n] = dict(material=p.get("material"), min=round(float(dv.min()), 2), p1=round(float(np.percentile(dv, 1)), 2), p5=round(float(np.percentile(dv, 5)), 2),
                  thinnest_at=[round(float(v), 1) for v in np.r_[P_[idx].min(0), P_[idx].max(0)]])
    print("%-20s %-6s min %5.2f  p1 %5.2f  p5 %5.2f  thinnest 0.5%% in x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (n, p.get("material"), res[n]["min"], res[n]["p1"], res[n]["p5"],
          *np.ravel(np.c_[P_[idx].min(0), P_[idx].max(0)])), flush=True)
json.dump(res, open(f"{OUT}/walls36.json", "w"), indent=1)
