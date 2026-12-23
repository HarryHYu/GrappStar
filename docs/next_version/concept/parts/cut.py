"""half parts for the section picture: everything with y < 0 cut away.  python cut.py cache_folder"""
import sys, os, trimesh; from poses import *; import check_collisions as cc
for k, v in cc.INFO.items():
    if v["group"] in ("carriage", "screw") or "foot" in k:
        whole = v["name"] in ("rod", "screwmotor_gearbox", "screwmotor_can", "screwmotor_encoder"); m = cc.load(k)
        if v["group"] == "screw": m = m.transform(T(0, 0, -HT)[:3, :4])
        m = m if whole else m ^ cc.box(-300, 300, 0, 300, -500, 500); q = m.to_mesh(); trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts).export(os.path.join(cc.CACHE, "cut_" + k + ".stl"))
