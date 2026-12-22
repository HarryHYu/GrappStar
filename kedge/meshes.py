import json, sys, numpy as np, trimesh
OUT = sys.argv[1]; J = json.load(open(OUT + '/parts.json')); M = {}
for p in J['parts']:
    z = np.load(f"{OUT}/{p['name']}.npz"); m = trimesh.Trimesh(z['v'], z['f'], process=False)
    try:                                                      # 22 Dec 2026: the rounded print meshes made the page 27 MB: within 0.02 mm the viewer needs far fewer triangles
        import manifold3d
        w = m.copy(); w.merge_vertices(digits_vertex=5)
        mm = manifold3d.Manifold(manifold3d.Mesh(np.asarray(w.vertices, np.float32), np.asarray(w.faces, np.uint32)))
        if mm.status() == manifold3d.Error.NoError and mm.volume() > 0:
            q = mm.simplify(0.02).to_mesh(); q_ = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
            if len(q_.faces) and abs(q_.volume - m.volume) < 0.004 * abs(m.volume) + 0.5: m = q_
    except Exception as e: print("not simplified:", p["name"], e)
    # smooth shading with a crease angle: split vertices on sharp edges
    m2 = m.smooth_shaded if len(m.faces) < 60000 else m
    try:
        m2 = trimesh.graph.smooth_shade(m, angle=np.radians(35))
    except Exception:
        m2 = m
    v = np.round(m2.vertices, 2); n = np.round(m2.vertex_normals, 3)
    M[p['name']] = dict(v=v.ravel().tolist(), n=n.ravel().tolist(), f=m2.faces.ravel().tolist())
json.dump(M, open(OUT + '/meshes.json', 'w'), separators=(',', ':'))
import os; print('meshes.json', round(os.path.getsize(OUT + '/meshes.json') / 1e6, 1), 'MB')
