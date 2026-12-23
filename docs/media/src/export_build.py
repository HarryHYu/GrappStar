"""The building steps of both machines (base/tools/build3d_steps.py: order, groups, the way each group goes in) for the building films. Reads the repository only.

    cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -W ignore ../docs/media/src/export_build.py DATA
"""
import os, sys, json
os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.environ.get("GS_BASE") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "base")); sys.path.insert(0, BASE)
from tools import build3d as B3
DATA = sys.argv[1]


class Store:
    def __init__(s): s.items, s.mid = {}, {}
    def add(s, iid, name, color, M, solid=None, vf=None):
        s.items[iid] = dict(n=name, c=color, m=B3.mat(M))
        if vf is not None: v = np.asarray(vf[0], float); s.mid[iid] = [round(float(x), 3) for x in (v.min(0) + v.max(0)) / 2]
        return iid


St = Store(); L = B3.launcher(St); T = B3.dart(St); ch = B3.chapters(L, T, St); out = []
for c in ch:
    out.append(dict(id=c["id"], t=c["t"], steps=[dict(t=s["t"], k=s.get("k"), only=s.get("only"), off=s.get("off"), new=[dict(i=g["i"], p=g["p"], l=g.get("l")) for g in s.get("new", [])]) for s in c["steps"]]))
json.dump(dict(ch=out, mid={k: v for k, v in St.mid.items() if k.startswith("d:")}, names={k: v["n"] for k, v in St.items.items()}), open(os.path.join(DATA, "build.json"), "w"), separators=(",", ":"))
for c in out:
    print("==", c["id"], c["t"])
    for s in c["steps"]:
        print("  *", s["t"], "" if not s["k"] else "(" + s["k"] + ")")
        for g in s["new"]: print("      ", g["l"], g["p"], " ".join(g["i"])[:150])
