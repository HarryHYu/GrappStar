"""Print meshes the slicer calls whole (22 Dec 2026). The cut chamfers (edgefix37, roundoff37) leave slivers thinner than a micrometre. An STL
stores only corner points, so the two sides of such a sliver fall together when it is read, and a slicer then says "non-manifold edges" (Bambu
Studio warns, PrusaSlicer counted 221 open edges on the frame), although the part is whole. A 3MF stores which triangles share a corner:
  whole(mesh, t) -> mesh    the same part as one closed mesh, numbered so that every edge has exactly two triangles, slivers under t gone
  export(scene parts, file) writes the plate from such meshes, every corner with 6 decimals
  python3 cleanmesh.py FILE.3mf ...   reads plates back: every edge of every part shared by exactly two triangles, else exit 1; PrusaSlicer's own count too"""
import subprocess, sys, zipfile
import numpy as np, trimesh, manifold3d as m3

def edges(F):
    F = np.asarray(F, np.int64); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = E[:, 0] * 10 ** 9 + E[:, 1]; r = E[:, 1] * 10 ** 9 + E[:, 0]
    return int((~np.isin(k, r)).sum()), int((np.unique(k, return_counts=True)[1] > 1).sum())

def whole(m, t=0.001):
    M = m3.Manifold(m3.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64))); assert M.status() == m3.Error.NoError, M.status()
    S = M.simplify(t).to_mesh64(); V, F = np.asarray(S.vert_properties)[:, :3], np.asarray(S.tri_verts, np.int64)
    r = trimesh.Trimesh(V, F, process=False); assert edges(F) == (0, 0), edges(F)
    assert abs(r.volume - m.volume) < 0.0002 * m.area + 0.05 and np.abs(np.array(r.bounds) - np.array(m.bounds)).max() < 0.01, ("cleaning moved the part", r.volume - m.volume)
    return r

def write_3mf(parts, path):
    """parts: {name: mesh, already in its place on the plate}"""
    X = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n<resources>\n']
    for i, (n, m) in enumerate(parts.items(), 1):
        X.append('<object id="%d" name="%s" type="model"><mesh><vertices>\n' % (i, n)); X += ['<vertex x="%.6f" y="%.6f" z="%.6f"/>\n' % tuple(v) for v in m.vertices]
        X.append('</vertices><triangles>\n'); X += ['<triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(f) for f in m.faces]; X.append('</triangles></mesh></object>\n')
    X.append('</resources>\n<build>\n' + "".join('<item objectid="%d"/>\n' % i for i in range(1, len(parts) + 1)) + '</build>\n</model>\n')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" '
                   'ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" '
                   'Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", "".join(X))

if __name__ == "__main__":
    from lxml import etree
    bad = 0
    for f in sys.argv[1:]:
        z = zipfile.ZipFile(f)
        for nm in [x for x in z.namelist() if x.endswith(".model")]:
            r = etree.fromstring(z.read(nm)); q = "{%s}" % r.nsmap[None]
            for o in r.iter(q + "object"):
                F = np.array([[int(t.get(a)) for a in ("v1", "v2", "v3")] for t in o.iter(q + "triangle")])
                if len(F) and edges(F) != (0, 0): bad += 1; print("NOT WHOLE", f, o.get("name"), edges(F))
        s = subprocess.run(["prusa-slicer", "--info", f], capture_output=True, text=True).stdout; no = s.count("manifold = no")
        if no or not s.count("manifold = yes"): bad += 1; print("SLICER SAYS NOT MANIFOLD", f, no)
    print("PLATE MESHES WHOLE" if not bad else "%d findings" % bad); sys.exit(1 if bad else 0)
