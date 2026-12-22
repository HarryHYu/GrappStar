"""Refresh the base's own copy of the dart from the dart's files. python -m tools.dart_copy [--write] [../kedge/out37]

cad/parts/launch_dart_v37_solid.npz is the folded dart as one solid (dart frame: nose tip x 0, tail face x 160, belly z -21), used by
every check of the launcher. Without --write it only says how far the copy is from the dart's files now. Lines and leads (soft) are left out."""
from __future__ import annotations

import json
import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]
FILE = os.path.join(BASE, "cad", "parts", "launch_dart_v37_solid.npz")
SOFT = ("tow_line", "drill_lead_", "drill_leg_L_lead", "drill_leg_R_lead", "jst_plug", "xiao_antenna", "antenna")


def folded(src):
    from manifold3d import Manifold, Mesh, OpType
    parts = json.load(open(os.path.join(src, "parts.json")))["parts"]
    if isinstance(parts, dict):
        parts = list(parts.values())
    at = {p["name"]: p for p in parts}
    sol = []
    for p in parts:
        if p["name"].startswith(SOFT):
            continue
        d = np.load(os.path.join(src, p["name"] + ".npz"))
        k = list(d)
        v, f = d["v" if "v" in k else k[0]], d["f" if "f" in k else k[1]]
        o, q = np.zeros(3), p
        while q:
            o, q = o + np.asarray(q["pos"], float), at.get(q.get("parent"))
        m = Manifold(Mesh(vert_properties=np.asarray(v + o, np.float32), tri_verts=np.asarray(f, np.uint32)))
        if m.is_empty():
            print("  not closed, left out:", p["name"])
            continue
        sol.append(m)
    return Manifold.batch_boolean(sol, OpType.Add)


def main(argv=None):
    from launch_d54 import dart_solid
    a = list(argv or sys.argv[1:])
    write = "--write" in a
    a = [x for x in a if x != "--write"]
    new = folded(a[0] if a else os.path.join(os.path.dirname(BASE), "kedge", "out37")).simplify(0.02)
    old = dart_solid()
    for nm, x, y in (("the parts now, outside the copy", new, old), ("the copy, outside the parts now", old, new)):
        d = x - y
        print(f"  {nm}: {d.volume():.0f} mm3, {d.volume() / max(d.surface_area() / 2, 1e-9):.2f} mm thick on average")
    print("  bounding box, copy:", [round(float(c), 2) for c in old.bounding_box()], "now:", [round(float(c), 2) for c in new.bounding_box()])
    if write:
        m = new.to_mesh()
        np.savez_compressed(FILE, v=np.asarray(m.vert_properties, np.float32)[:, :3], f=np.asarray(m.tri_verts, np.uint32))
        print("  written:", FILE, m.vert_properties.shape[0], "points")
    return 0


if __name__ == "__main__":
    sys.exit(main())
