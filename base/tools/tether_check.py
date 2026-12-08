"""Whole-assembly tether check: the line (launch.line_path spans, D51 path from the spincast eye) against every part
over the mission timeline. A span may touch only the parts it names (pulleys, the rail-rear fork, the reel parts);
the line model parts are skipped. python -m tools.tether_check OUT [--dt 0.5] -> OUT/tether_check.json, CLEAN / NOT CLEAN
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from fnmatch import fnmatchcase

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim  # noqa: E402
from tools.assembly import Assembly  # noqa: E402
from tools.params import load_params  # noqa: E402
from tools import timeline as TL  # noqa: E402

R_LINE = 0.5
SKIP = ("launch_line_*", "launch_dart")


def seg_tube(p, q, r=R_LINE):
    import manifold3d as m3
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return None
    u = d / L
    z = np.array([0.0, 0.0, 1.0])
    v = np.cross(z, u)
    c = float(z @ u)
    s = float(np.linalg.norm(v))
    if s < 1e-9:
        R = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        k = v / s
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        R = np.eye(3) + s * K + (1 - c) * K @ K
    return m3.Manifold.cylinder(L, r, r, 8).transform(np.c_[R, p].tolist())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dt", type=float, default=0.5)
    a = ap.parse_args(argv)
    P = load_params()
    A = Assembly.load(P)
    import launch as LA
    states = TL.timeline(P, a.dt)
    worst = {}
    for S in states:
        spans = LA.line_path(P, S)
        W = A.world(S)
        posed = {}
        for pts, allowed in spans:
            pts = np.asarray(pts, float)
            for i in range(len(pts) - 1):
                t = seg_tube(pts[i], pts[i + 1])
                if t is None:
                    continue
                lo, hi = prim.bbox(t)
                for n in A.parts:
                    if any(fnmatchcase(n, s) for s in SKIP) or n in allowed:
                        continue
                    if n not in posed:
                        posed[n] = (prim.place(A.parts[n].solid, W[n]),)
                        posed[n] += tuple(prim.bbox(posed[n][0]))
                    sol, l2, h2 = posed[n]
                    if np.any(np.array(lo) > np.array(h2)) or np.any(np.array(l2) > np.array(hi)):
                        continue
                    v = (t ^ sol).volume()
                    if v > 0.01 and v > worst.get(n, (0,))[0]:
                        worst[n] = (round(v, 3), S.get("phase"), round(S.get("t", 0.0), 2))
    rep = dict(states=len(states), dt=a.dt, line_r=R_LINE, hits=worst, clean=not worst)
    json.dump(rep, open(os.path.join(a.out, "tether_check.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))
    print("CLEAN" if not worst else "NOT CLEAN")
    return 0 if not worst else 1


if __name__ == "__main__":
    sys.exit(main())
