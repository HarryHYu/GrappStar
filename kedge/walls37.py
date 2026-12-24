"""KEDGE v37 minimum wall / feature check of every printed part (exact meshes): python3 walls37.py OUT [pitch]
Method (morphological opening, the honest version of 'can a 1.2 mm ball reach everywhere'): each part is voxelised (pitch 0.1 mm,
slices of the exact mesh rasterised even-odd), then opened with a ball of the rule's diameter D (erode by D/2, dilate by D/2). Material
the opening removes is thinner than D somewhere. Plain convex corners lose a little too (a 90 deg corner about 0.25 deep), so a voxel
only counts as THIN when it lies more than D/2 from the opened part: that flags walls under D and wedges sharper than about 60 deg,
not ordinary corners. Rules (Harry 20 Dec): D 1.2 everywhere; the per-part table also reports the 1.6 and 2.0 openings for the PPA-CF
load paths and the handled tabs. Writes OUT/walls37.json: per part and rule, the thin volume (mm3), its deepest point and the boxes of
its clusters (where to look)."""
import os, sys, json, math, numpy as np, trimesh
from scipy import ndimage as ndi
import manifold3d as m3
from matplotlib.path import Path as MPath
OUT = sys.argv[1]; PITCH = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
J = json.load(open(f"{OUT}/parts.json"))

def voxels(m, pitch):
    M = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
    lo, hi = m.bounds[0] - 2 * pitch, m.bounds[1] + 2 * pitch
    nx, ny, nz = (np.ceil((hi - lo) / pitch)).astype(int) + 1
    xs = lo[0] + (np.arange(nx) + 0.5) * pitch; ys = lo[1] + (np.arange(ny) + 0.5) * pitch
    G = np.zeros((nz, ny, nx), bool)
    XX, YY = np.meshgrid(xs, ys); pts = np.c_[XX.ravel(), YY.ravel()]
    for k in range(nz):
        z = lo[2] + (k + 0.5) * pitch
        cs = M.slice(z); polys = cs.to_polygons()
        if not polys: continue
        acc = np.zeros(len(pts), bool)
        for ring in polys:
            ring = np.asarray(ring)
            if len(ring) < 3: continue
            b0, b1 = ring.min(0), ring.max(0)
            sel = (pts[:, 0] >= b0[0]) & (pts[:, 0] <= b1[0]) & (pts[:, 1] >= b0[1]) & (pts[:, 1] <= b1[1])
            if not sel.any(): continue
            inside = MPath(ring).contains_points(pts[sel])
            acc[np.flatnonzero(sel)[inside]] ^= True
        G[k] = acc.reshape(ny, nx)
    return G, lo

def thin_report(G, lo, pitch, D, keep=None):
    r = D / 2 - 0.25 * pitch                                       # voxel quantisation allowance (a wall of exactly D passes)
    if keep is not None:                                            # tile ends: extend the solid 3 mm past each cut face (not real walls)
        ia = int(round((keep[0] - 3.0 - lo[0]) / pitch)); ib = int(round((keep[1] + 3.0 - lo[0]) / pitch))
        ia = max(ia, 0); ib = min(ib, G.shape[2] - 1)
        pad = int(round(2.5 / pitch))
        G = np.concatenate([np.repeat(G[:, :, ia:ia + 1], pad, axis=2), G, np.repeat(G[:, :, ib:ib + 1], pad, axis=2)], axis=2)
        lo = lo.copy(); lo[0] -= pad * pitch
    din = ndi.distance_transform_edt(G) * pitch                     # inside distance to the surface
    core = din > r                                                  # centres of balls of radius r that fit
    if not core.any():
        return dict(thin_mm3=round(float(G.sum() * pitch ** 3), 2), deepest=None, clusters=[], note="no ball of this size fits anywhere")
    dout = ndi.distance_transform_edt(~core) * pitch                # distance to the nearest ball centre
    opened = dout <= r + 1e-9
    lost = G & ~opened
    depth = np.where(lost, ndi.distance_transform_edt(~opened) * pitch, 0.0)
    thin = depth > D / 2 + pitch                                    # deeper than a plain corner's loss
    if keep is not None:
        xc = lo[0] + (np.arange(G.shape[2]) + 0.5) * pitch
        thin &= ((xc >= keep[0]) & (xc < keep[1]))[None, None, :]
    vol = float(thin.sum() * pitch ** 3)
    out = dict(thin_mm3=round(vol, 3), deepest=None, clusters=[])
    if thin.any():
        k = np.unravel_index(np.argmax(depth * thin), depth.shape)
        out["deepest"] = [round(float(lo[0] + (k[2] + 0.5) * pitch), 2), round(float(lo[1] + (k[1] + 0.5) * pitch), 2), round(float(lo[2] + (k[0] + 0.5) * pitch), 2), round(float(depth[k]), 2)]
        lab, n = ndi.label(thin, structure=np.ones((3, 3, 3)))
        sl = ndi.find_objects(lab)
        cl = []
        for i, s in enumerate(sl):
            v = float((lab[s] == i + 1).sum() * pitch ** 3)
            if v < 0.002: continue
            z0, y0, x0 = lo[2] + s[0].start * pitch, lo[1] + s[1].start * pitch, lo[0] + s[2].start * pitch
            z1, y1, x1 = lo[2] + s[0].stop * pitch, lo[1] + s[1].stop * pitch, lo[0] + s[2].stop * pitch
            cl.append(dict(mm3=round(v, 3), box=[round(x0, 1), round(x1, 1), round(y0, 1), round(y1, 1), round(z0, 1), round(z1, 1)]))
        out["clusters"] = sorted(cl, key=lambda c: -c["mm3"])[:12]
    return out

def tiles_report(m, pitch, rules, tile=16.0):
    """thin_report over x tiles (tile mm + 3 mm overlap each side) so fine voxels fit in memory; keeps each tile's middle; one
    voxelisation per tile serves every rule"""
    x0, x1 = m.bounds[0][0], m.bounds[1][0]
    xs = list(np.arange(x0, x1, tile)) + [x1]
    M = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
    agg = {D: dict(thin_mm3=0.0, deepest=None, clusters=[]) for D in rules}
    for a_, b_ in zip(xs[:-1], xs[1:]):
        if b_ - a_ < 1e-6: continue
        box = trimesh.creation.box(bounds=[[a_ - 3.0, m.bounds[0][1] - 1, m.bounds[0][2] - 1], [b_ + 3.0, m.bounds[1][1] + 1, m.bounds[1][2] + 1]])
        B = m3.Manifold(m3.Mesh(vert_properties=np.asarray(box.vertices, np.float32), tri_verts=np.asarray(box.faces, np.uint32)))
        o = (M ^ B).to_mesh()
        if len(o.tri_verts) == 0: continue
        sub = trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)
        G, lo = voxels(sub, pitch)
        for D in rules:
            r = thin_report(G, lo, pitch, D, keep=(a_, b_) if len(xs) > 2 else None)
            A = agg[D]; A["thin_mm3"] += r["thin_mm3"]; A["clusters"] += r["clusters"]
            if r["deepest"] and (A["deepest"] is None or r["deepest"][3] > A["deepest"][3]): A["deepest"] = r["deepest"]
    for D in rules:
        A = agg[D]; A["thin_mm3"] = round(A["thin_mm3"], 3); A["clusters"] = sorted(A["clusters"], key=lambda c: -c["mm3"])[:14]
    return agg

def part_mesh(n): z = np.load(f"{OUT}/{n}.npz"); return trimesh.Trimesh(z["v"], z["f"], process=True)
def tiles_of(m, tile=16.0): x0, x1 = m.bounds[0][0], m.bounds[1][0]; return [(a, b) for a, b in zip(list(np.arange(x0, x1, tile)), list(np.arange(x0, x1, tile))[1:] + [x1]) if b - a > 1e-6]
def one_tile(j):
    """WALL_JOBS > 1: one x tile of one part, exactly as tiles_report cuts it (the same calculation, only shared out over processes)"""
    n, rules, a_, b_, many = j; m = part_mesh(n); box = trimesh.creation.box(bounds=[[a_ - 3.0, m.bounds[0][1] - 1, m.bounds[0][2] - 1], [b_ + 3.0, m.bounds[1][1] + 1, m.bounds[1][2] + 1]])
    mk = lambda q: m3.Manifold(m3.Mesh(vert_properties=np.asarray(q.vertices, np.float32), tri_verts=np.asarray(q.faces, np.uint32))); o = (mk(m) ^ mk(box)).to_mesh()
    if len(o.tri_verts) == 0: return n, {}
    G, lo = voxels(trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True), PITCH)
    return n, {D: thin_report(G, lo, PITCH, D, keep=(a_, b_) if many else None) for D in rules}
def pooled(jobs):
    from concurrent.futures import ProcessPoolExecutor          # (a killed worker stops it with an error; a Pool would wait for ever)
    T = [(n, r, a, b, len(tl) > 1) for n, r in jobs for tl in [tiles_of(part_mesh(n))] for a, b in tl]; T.sort(key=lambda t: t[0] != "frame"); R = {n: {D: dict(thin_mm3=0.0, deepest=None, clusters=[]) for D in r} for n, r in jobs}
    with ProcessPoolExecutor(int(os.environ["WALL_JOBS"])) as p:
        for n, r in p.map(one_tile, T):
            for D, q in r.items():
                A = R[n][D]; A["thin_mm3"] += q["thin_mm3"]; A["clusters"] += q["clusters"]
                if q["deepest"] and (A["deepest"] is None or q["deepest"][3] > A["deepest"][3]): A["deepest"] = q["deepest"]
    for r in R.values():
        for A in r.values(): A["thin_mm3"] = round(A["thin_mm3"], 3); A["clusters"] = sorted(A["clusters"], key=lambda c: -c["mm3"])[:14]
    return R

if __name__ == "__main__":
    res = {}
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    L = [(p["name"], [1.2] + ([1.6] if p.get("material") == "PPA-CF" else []) + [2.0]) for p in J["parts"] if p["printable"] and not p["name"].endswith("_R") and not (only and p["name"] not in only)]
    MATP = {p["name"]: p.get("material") for p in J["parts"]}; ALL = pooled(L) if int(os.environ.get("WALL_JOBS", "1")) > 1 else None
    for n, rules in L:
        m = part_mesh(n); res[n] = dict(material=MATP[n], vol_mm3=round(float(m.volume), 1), pitch=PITCH)
        for D, r_ in (ALL[n] if ALL else tiles_report(m, PITCH, rules)).items(): res[n]["D%.1f" % D] = r_
        r12 = res[n]["D1.2"]
        print("%-20s %-6s thin<1.2: %7.3f mm3  deepest %s  %s" % (n, MATP[n], r12["thin_mm3"], r12["deepest"], [[float(v) for v in c["box"]] for c in r12["clusters"][:3]]), flush=True)
    json.dump(res, open(f"{OUT}/walls37.json", "w"), indent=1, default=float)
