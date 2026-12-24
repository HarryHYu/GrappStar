"""Screws, inserts and the hand crank of the launcher with their places, out of the building page (base/tools/build3d.py), for export.py.

    cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -W ignore ../site_sources/scene/tools/launcher_items.py OUT.json"""
import json
import os
import sys

sys.dont_write_bytecode = True
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "base")
sys.path.insert(0, os.path.abspath(BASE))
os.environ["GRAPPSTAR_BUILD"] = "D51"
import numpy as np  # noqa: E402
from tools import build3d as B  # noqa: E402


class St(B.Store):
    def geom(self, solid=None, vf=None):
        v, f = B.prim.mesh_of(solid) if vf is None else vf
        self.raw = getattr(self, "raw", [])
        key = (round(float(np.sum(v)), 3), len(f))
        for i, (k, _, _) in enumerate(self.raw):
            if k == key:
                return i
        self.raw.append((key, np.asarray(v, float), np.asarray(f)))
        return len(self.raw) - 1


def main(out):
    s = St()
    L = B.launcher(s)
    JW = L["A"].joint_world(dict(cock=0.0, clutch=0.0))
    use = {}
    items = []
    for k, it in s.items.items():
        if not (k.startswith("s:") or k.startswith("i:")):
            continue
        if k in ("s:ext", "s:crank"):
            continue
        use.setdefault(it["g"], len(use))
        joint = "launch_carriage" if ("yoke" in k and "winch" not in k) else "winch_shaft" if "winch gear" in k else None
        M = np.vstack([np.array(it["m"], float).reshape(3, 4), [0, 0, 0, 1]])
        if joint:
            M = np.linalg.inv(JW[joint]) @ M                       # in the joint's own frame
        items.append(dict(id=k, mesh=use[it["g"]], m=[float(x) for x in M[:3].reshape(-1)], joint=joint, g="screws",
                          mat="steel" if k.startswith("s:") else "brass", c="#b9bdc2" if k.startswith("s:") else "#d6a13a"))
    mesh = [None] * len(use)
    for g, i in use.items():
        mesh[i] = dict(v=np.round(s.raw[g][1], 4).tolist(), f=s.raw[g][2].tolist())
    json.dump(dict(mesh=mesh, items=items), open(out, "w"))
    print(len(items), "items", [len(m["f"]) for m in mesh])


if __name__ == "__main__":
    main(sys.argv[1])
