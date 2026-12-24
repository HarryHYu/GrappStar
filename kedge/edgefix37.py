"""KEDGE v37 round 2 (the builder: no sharp edges): 0.6 chamfers on every edge the edge scan (edges37.py) found on the folded dart's OUTER
SHAPE, listed per part in edges_fix37.json (segments in the part's own frame; merge_edges37.py builds it from a scan).

Why on the mesh: most of those edges sit on faceted surfaces (arcs made of 0.5 mm polygon facets from the 2D profile tools), where the
CAD kernel's chamfer fails on 9 edges in 10 (measured on the v37 tail cover 6 of 99, top cover 4 of 44). So each listed edge is cut with
an exact mesh boolean (manifold3d): a wedge along the edge that removes the corner down to a 45 deg face 0.6 back along each side (0.4 or
0.25 where a side face is narrower), wedges overlapping 0.3 at the joints of a curved edge, each chamfer run on along its sharp line to
the next corner (so it does not stop in mid-edge). The print meshes (STL, 3MF, npz, every
check) carry the chamfers; the STEP files are the CAD solids without them (noted in the run sheet).
mesh_chamfer(mesh, segs) -> (mesh, report). Offline: python3 edgefix37.py OUT NAME [out.stl]  (uses OUT/NAME.npz)"""
import json, math, os
import numpy as np
import trimesh
import manifold3d as m3


def _man(m):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


def _tm(M):
    o = M.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=False)   # (manifold's own indexing: closed)


def sharp_edges(m, angle=60.0, macro=0.3):
    """face-adjacency indices of convex edges turning more than `angle`, judged over `macro` mm (area-weighted normals of the faces
    within that radius on each side), as edges37.py judges them"""
    from scipy.spatial import cKDTree
    si = np.flatnonzero((m.face_adjacency_angles > math.radians(angle)) & m.face_adjacency_convex)
    if not len(si) or not macro:
        return si
    fa = m.face_adjacency[si]; ev = m.face_adjacency_edges[si]; md = (m.vertices[ev[:, 0]] + m.vertices[ev[:, 1]]) / 2
    FT = cKDTree(m.triangles_center); FN = m.face_normals; FA = m.area_faces
    keep = np.ones(len(si), bool)
    for k, (f1, f2) in enumerate(fa):
        near = FT.query_ball_point(md[k], macro)
        if len(near) <= 2:
            continue
        nn = FN[near]; aa = FA[near]
        g1 = nn @ FN[f1] >= nn @ FN[f2]
        N1 = (nn[g1] * aa[g1, None]).sum(0); N2 = (nn[~g1] * aa[~g1, None]).sum(0)
        if np.linalg.norm(N1) < 1e-9 or np.linalg.norm(N2) < 1e-9:
            continue
        c = float(np.dot(N1, N2) / np.linalg.norm(N1) / np.linalg.norm(N2))
        keep[k] = math.degrees(math.acos(max(-1.0, min(1.0, c)))) > angle
    return si[keep]


def _cut(m, si, depths, ext=0.3, margin=0.6, rep=None):
    """cut a 45 deg chamfer along each face-adjacency edge in si, as deep as both side faces allow (first of `depths` that fits)"""
    ev = m.face_adjacency_edges[si]; adj = m.face_adjacency[si]
    A = m.vertices[ev[:, 0]]; B = m.vertices[ev[:, 1]]
    E = B - A; L = np.linalg.norm(E, axis=1); ok_ = L > 1e-6
    A, B, adj, E, L = A[ok_], B[ok_], adj[ok_], E[ok_], L[ok_]; E = E / L[:, None]
    n1 = m.face_normals[adj[:, 0]]; n2 = m.face_normals[adj[:, 1]]
    c1 = m.triangles_center[adj[:, 0]]; c2 = m.triangles_center[adj[:, 1]]
    u1 = np.cross(n1, E); u1 /= np.maximum(np.linalg.norm(u1, axis=1), 1e-12)[:, None]
    u2 = np.cross(n2, E); u2 /= np.maximum(np.linalg.norm(u2, axis=1), 1e-12)[:, None]
    M_ = (A + B) / 2
    u1 *= np.sign(np.einsum("ij,ij->i", u1, c1 - M_))[:, None]          # into each face, away from the edge
    u2 *= np.sign(np.einsum("ij,ij->i", u2, c2 - M_))[:, None]
    dd = np.zeros(len(A))                                                  # both side faces must run on that far: just under each is
    for dt in depths:                                                      # solid, just over it is air
        todo = np.flatnonzero(dd == 0)
        if not len(todo):
            break
        P = M_[todo]
        q = np.vstack([P + dt * u1[todo] - 0.15 * n1[todo], P + dt * u1[todo] + 0.15 * n1[todo],
                       P + dt * u2[todo] - 0.15 * n2[todo], P + dt * u2[todo] + 0.15 * n2[todo]])
        ins = np.concatenate([m.contains(q[i0:i0 + 1500]) for i0 in range(0, len(q), 1500)]).reshape(4, -1)   # in chunks (memory)
        dd[todo[ins[0] & ~ins[1] & ins[2] & ~ins[3]]] = dt
    cut = []
    for i in np.flatnonzero(dd > 0):
        t = dd[i]
        bis = n1[i] + n2[i]; nb = np.linalg.norm(bis); bis = bis / nb if nb > 1e-6 else n1[i]
        sec = [t * u1[i], t * u1[i] + margin * n1[i], margin * bis * 1.5, t * u2[i] + margin * n2[i], t * u2[i]]
        P0 = A[i] - ext * E[i]; P1 = B[i] + ext * E[i]
        try:
            cut.append(m3.Manifold.hull_points(np.array([P0 + s for s in sec] + [P1 + s for s in sec], np.float64)))
        except Exception:
            dd[i] = 0
            continue
        if rep is not None:
            rep["edges"] += 1; rep["mm"] += float(L[i]); rep["expected_mm3"] += 0.5 * t * t * float(L[i])
            key = "at_0p6" if t > 0.55 else ("at_0p4" if t > 0.37 else ("at_0p35" if t > 0.3 else "at_0p25"))
            rep[key] = rep.get(key, 0) + 1
    if rep is not None:
        rep["skipped"] += int((dd == 0).sum())
    if not cut:
        return m
    return _tm(_man(m) - m3.Manifold.batch_boolean(cut, m3.OpType.Add))


def mesh_chamfer(m, segs, d=0.6, second=False, extend=True):
    out, rep = _mesh_chamfer(m, segs, d, second, extend)
    if rep.get("rejected") and extend:                                     # fall back: only the listed edges themselves
        out2, rep2 = _mesh_chamfer(m, segs, d, second, False)
        if not rep2.get("rejected"):
            rep2["note"] = "run-on along the lines rejected (%s); listed edges only" % rep["rejected"][:60]
            return out2, rep2
    return out, rep


def _mesh_chamfer(m, segs, d=0.6, second=False, extend=True):
    from scipy.spatial import cKDTree
    rep = dict(edges=0, mm=0.0, at_0p6=0, at_0p4=0, at_0p25=0, skipped=0, expected_mm3=0.0, removed_mm3=0.0, pass2_edges=0)
    if not segs:
        return m, rep
    m = trimesh.Trimesh(np.asarray(m.vertices), np.asarray(m.faces), process=True)   # merged seams: every edge has its two faces
    pts = []
    for a_, b_ in segs:
        a_, b_ = np.asarray(a_, float), np.asarray(b_, float)
        pts.append(a_ + (b_ - a_) * np.linspace(0, 1, max(2, int(np.linalg.norm(b_ - a_) / 0.1) + 2))[:, None])
    tree = cKDTree(np.vstack(pts))
    si = np.flatnonzero((m.face_adjacency_angles > math.radians(60.0)) & m.face_adjacency_convex)
    ev = m.face_adjacency_edges[si]; A = m.vertices[ev[:, 0]]; B = m.vertices[ev[:, 1]]
    hit = (tree.query((A + B) / 2)[0] < 0.06) & (tree.query(A + (B - A) * 0.2)[0] < 0.06) & (tree.query(A + (B - A) * 0.8)[0] < 0.06)
    if not hit.any():
        return m, rep
    # run each chamfer on to the natural end of its sharp line (the next corner), so a chamfer does not stop in mid-edge
    ev_all = ev; sel = hit.copy()
    from collections import defaultdict
    vmap = defaultdict(list)
    for k, (v0, v1) in enumerate(ev_all):
        vmap[v0].append(k); vmap[v1].append(k)
    dirs = (B - A) / np.maximum(np.linalg.norm(B - A, axis=1), 1e-12)[:, None]
    front = list(np.flatnonzero(sel))
    while front and extend:
        k = front.pop()
        for v in ev_all[k]:
            nb = [j for j in vmap[v] if j != k]
            if len(nb) != 1:                                                # a corner (three sharp lines) or a line end: stop there
                continue
            j = nb[0]
            if not sel[j] and abs(float(np.dot(dirs[k], dirs[j]))) > 0.7:  # the same line (it turns less than 45 deg)
                sel[j] = True; front.append(j)
    rep["extended"] = int(sel.sum() - hit.sum())
    out = _cut(m, si[sel], (d, 0.4, 0.25), rep=rep)
    if second:                                                             # the corners the first cuts left next to the listed edges
        s2 = sharp_edges(out)
        if len(s2):
            ev2 = out.face_adjacency_edges[s2]; md2 = (out.vertices[ev2[:, 0]] + out.vertices[ev2[:, 1]]) / 2
            near = (tree.query(md2)[0] < 1.2) & (np.linalg.norm(out.vertices[ev2[:, 1]] - out.vertices[ev2[:, 0]], axis=1) > 0.05)
            if near.any() and near.sum() < 20000:
                r2 = dict(edges=0, mm=0.0, skipped=0, expected_mm3=0.0)
                out2 = _cut(out, s2[near], (0.35, 0.25), rep=r2)
                if out2.is_watertight:
                    out = out2; rep["pass2_edges"] = r2["edges"]; rep["expected_mm3"] += r2["expected_mm3"]
    rep["removed_mm3"] = round(float(m.volume - out.volume), 2); rep["mm"] = round(rep["mm"], 1); rep["expected_mm3"] = round(rep["expected_mm3"], 2)
    big = lambda mm: [p_ for p_ in mm.split(only_watertight=False) if abs(p_.volume) > 0.01]
    parts_ = big(out); n0 = len(big(m))
    if len(parts_) != len(out.split(only_watertight=False)):                      # zero-volume crumbs from the boolean: drop their faces
        comps = trimesh.graph.connected_components(out.face_adjacency, nodes=np.arange(len(out.faces)), min_len=1)   # (keep the
        keep = [c for c in comps if abs(trimesh.Trimesh(out.vertices, out.faces[c], process=False).volume) > 0.01]       # manifold's own
        out = trimesh.Trimesh(out.vertices, out.faces[np.sort(np.concatenate(keep))], process=False)                       # indexing: round 3)
        out.remove_unreferenced_vertices()
    if not out.is_watertight:
        o2 = trimesh.Trimesh(np.asarray(out.vertices), np.asarray(out.faces), process=True)
        if o2.is_watertight:
            out = o2
    if not out.is_watertight or len(parts_) != n0 or out.volume <= 0:
        rep["rejected"] = "not %d closed body after the cut (%d, watertight %s; bodies %s)" % (
            n0, len(parts_), out.is_watertight, [(round(float(p_.volume), 2), np.round(p_.centroid, 1).tolist()) for p_ in parts_][:4])
        return m, rep
    return out, rep


if __name__ == "__main__":
    import sys, time
    OUT, name = sys.argv[1], sys.argv[2]
    z = np.load(os.path.join(OUT, name + ".npz")); m = trimesh.Trimesh(z["v"], z["f"], process=True)
    segs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "edges_fix37.json")))["parts"].get(name, [])
    t0 = time.time()
    m2, rep = mesh_chamfer(m, segs)
    print(name, rep, "%.1f s" % (time.time() - t0), "watertight", m2.is_watertight)
    if len(sys.argv) > 3:
        m2.export(sys.argv[3])
