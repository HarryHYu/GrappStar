"""Meshes of the repaired shapes (material added in the model only; the part files are not touched).  python variants.py NAME -> WORK/v_NAME/<part>_<h>_0.npz
keel: tapers where the keel narrows at x 61.  arm: the two tongues joined by side walls.  drill: thicker neck behind the sleeve.  top, belly, hatch: cover 0.8 mm thicker inwards."""
import sys, os, numpy as np, fe
name = sys.argv[1]; base = fe.WORK; fe.WORK = f"{base}/v_{name}"; os.makedirs(fe.WORK, exist_ok=True)
def occ_mesh(part, h, add):
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 1); o = gmsh.model.occ
    a = o.importShapes(f"{fe.OUT}/{part}.step"); o.synchronize(); o.fuse([x for x in a if x[0] == 3], add(o), removeObject=True, removeTool=True); o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1, len(gmsh.model.getEntities(3))
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 14); gmsh.option.setNumber("Mesh.CharacteristicLengthMax", h); gmsh.option.setNumber("Mesh.CharacteristicLengthMin", h / 4)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1); gmsh.model.mesh.generate(3); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1); gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes(); X = np.zeros((int(tags.max()) + 1, 3)); X[tags.astype(int)] = xyz.reshape(-1, 3); T = gmsh.model.mesh.getElementsByType(11)[1].astype(int).reshape(-1, 10); gmsh.finalize()
    u, inv = np.unique(T, return_inverse=True); X = X[u]; T = inv.reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    v = np.einsum("ij,ij->i", np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), X[T[:, 3]] - X[T[:, 0]])
    if (v < 0).mean() > .5: T = T[:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]]
    np.savez_compressed(f"{fe.WORK}/{part}_{h:g}_0.npz", X=X, T=T); print(part, "nodes", len(X))
if name == "keel":
    def add(o):
        out = []
        for s in (1, -1):
            p = [o.addPoint(x, s * y, -19.05) for x, y in ((60.6, 3.0), (60.6, 7.2), (68.5, 3.0))]; l = [o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)]; f = o.addPlaneSurface([o.addCurveLoop(l)])
            out += [e for e in o.extrude([(2, f)], 0, 0, .8) if e[0] == 3]
        return out
    occ_mesh("frame", 1.5, add)
if name == "keel2":
    def add(o):
        return [(3, o.addBox(60.6, s * 3.8 - 1.4, -19.05, 88.4, 2.8, .8)) for s in (1, -1)]
    occ_mesh("frame", 1.5, add)
if name == "arm":
    def add(o):
        out = []
        for s in (1, -1):
            c = o.addCylinder(25.6, .6, .6, 34.67 - 25.6, 0, 0, 7.94); k = o.addCylinder(25.6, .6, .6, 34.67 - 25.6, 0, 0, 6.6); o.cut([(3, c)], [(3, k)])
            ring = o.getEntities(3)[-1]; box = o.addBox(25, .6 + 6.15 if s > 0 else .6 - 6.15 - 4, -9, 11, 4, 19); r = o.intersect([ring], [(3, box)])[0]; out += [e for e in r if e[0] == 3]
        return out
    occ_mesh("drill_leg_L", .9, add)
if name == "arm2":
    def add(o):
        c = o.addCylinder(24, .6, .6, 34.67 - 24, 0, 0, 8.95); k = o.addCylinder(24, .6, .6, 34.67 - 24, 0, 0, 7.8); ring = o.cut([(3, c)], [(3, k)])[0]; out = list(ring)
        for s in (1, -1):
            c = o.addCylinder(25.6, .6, .6, 34.67 - 25.6, 0, 0, 7.9); k = o.addCylinder(25.6, .6, .6, 34.67 - 25.6, 0, 0, 6.6); w = o.cut([(3, c)], [(3, k)])[0]
            box = o.addBox(25, .6 + 6.15 if s > 0 else .6 - 6.15 - 4, -9, 11, 4, 19); out += [e for e in o.intersect(w, [(3, box)])[0] if e[0] == 3]
        o.synchronize(); return out
    occ_mesh("drill_leg_L", .9, add)
if name in ("top", "belly", "hatch"):
    part = dict(top="cover_top", belly="cover_belly", hatch="hatch")[name]
    def add(o):
        c = o.copy([e for e in o.getEntities(3)]); t = float(os.environ.get("THICK", ".8")); o.translate(c, 0, 0, t if name == "belly" else -t); return c
    occ_mesh(part, 1.1 if part != "hatch" else .8, add)
if name == "drill":
    import trimesh, manifold3d as mf, subprocess
    # the neck's outline (x, radius): outside grows to a straight cone from the sleeve to the thread core; the inside stays
    prof = [(39.0, 9.6), (41.0, 9.6), (47.0, 7.2), (54.0, 6.2), (58.0, 4.6), (58.0, 3.7), (46.0, 3.7), (43.0, 4.2), (39.0, 7.8), (39.0, 9.6)]
    s = trimesh.creation.revolve(np.array([(r, x) for x, r in prof]), sections=96); s.apply_transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]))
    if s.volume < 0: s.invert()
    print("ring", np.round(s.bounds, 1).tolist(), s.is_watertight)
    M = lambda m: mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
    u = (M(trimesh.load(fe.OUT + "/drill_leg_L_auger.stl")) + M(s)).to_mesh()
    os.makedirs(fe.WORK + "/out", exist_ok=True); trimesh.Trimesh(np.asarray(u.vert_properties)[:, :3], np.asarray(u.tri_verts)).export(fe.WORK + "/out/drill_leg_L_auger.stl")
    subprocess.run([sys.executable, "augmesh.py", "1.1", "62"], env=dict(os.environ, WORK=fe.WORK, AUGER=fe.WORK + "/out/drill_leg_L_auger.stl"), check=True)
if name in ("wall", "wall2"):
    # outer face of both side walls moved 1 mm outwards (outer face is at |y| = 13.3), x 61..148, z -14..14
    def add(o):
        t = float(os.environ.get("THICK", "1"))
        return [(3, o.addBox(61, y0, -14, 87, t + .3, 28)) for y0 in (13.0, -13.3 - t)]
    occ_mesh("frame", 1.5, add)
if name == "horn":
    # the arm's stop lug: a slope on its +x face, 3 mm deep at the root (z -5), running out at z -14
    def add(o):
        p = [o.addPoint(x, -9.6, z) for x, z in ((7.5, -5.0), (11.0, -6.0), (7.8, -14.0))]; l = [o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)]
        f = o.addPlaneSurface([o.addCurveLoop(l)]); return [e for e in o.extrude([(2, f)], 0, 5.4, 0) if e[0] == 3]
    occ_mesh("drill_leg_L", .9, add)
if name == "horn2":
    # the stop lug wider (x up to 11 instead of 8) and thicker (y out to -11.1 instead of -9.6) from its root down to z -13
    def add(o):
        return [(3, o.addBox(3.2, -11.1, -13.0, 7.8, 6.9, 7.5))]
    occ_mesh("drill_leg_L", .9, add)
