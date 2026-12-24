"""Round 11: Bambu Studio says one overhang on the left drill arm can not get support. Where, how big? Down-facing faces (steeper than 45 deg) in the print pose
that stand over the part itself, in patches; the free width of each patch.   kedge/.venv/bin/python kedge/round11/checks/arm_overhang.py"""
import numpy as np, trimesh, os
K = os.path.dirname(os.path.abspath(__file__)) + "/../../"
for pk in ("pack_v38", "pack_v39"):
    for n in ("drill_leg_L", "drill_leg_R"):
        m = trimesh.load(K + f"{pk}/{n}.stl", process=True); f = np.flatnonzero((m.face_normals[:, 2] < -.72) & (m.triangles_center[:, 2] > .3)); c = m.triangles_center[f]
        f = f[m.ray.intersects_any(c - [0, 0, .02], np.tile([0, 0, -1.], (len(f), 1)))]; g = trimesh.graph.connected_components(np.array([e for e in m.face_adjacency if e[0] in set(f) and e[1] in set(f)]).reshape(-1, 2), nodes=f)
        R = []
        for q in g:
            v = m.triangles[q].reshape(-1, 3); a = m.area_faces[q].sum(); p = v[:, :2] - v[:, :2].mean(0); w = min(np.ptp(p @ [np.cos(t), np.sin(t)]) for t in np.linspace(0, np.pi, 60))
            if a > 1: R.append((round(a, 1), "width %.1f" % w, "x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % tuple(np.c_[v.min(0), v.max(0)].ravel())))
        print(pk, n, "size", m.extents.round(1)); [print("   ", *r) for r in sorted(R, reverse=True)[:6]]
