"""Whole-assembly tether check: the line (launch.line_path spans, D51 path from the winch drum top) against every part
over the mission timeline. A span may touch only the parts it names (pulleys, the rail-rear fork, the reel parts);
the line model parts are skipped. python -m tools.tether_check OUT [--dt 0.5] -> OUT/tether_check.json, CLEAN / NOT CLEAN
D51 (in line, D51g) also reports per phase: the line's angle to the reel axis where it leaves the eye, the largest bend
between the eye and the dart (and where), and every part the line touches (allowed ones included), so the carriage
loading (only at the lip roller) and the drag at the shot (only the reel eye) are visible.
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
    states += [TL.state_at(P, ph["t1"] - 1e-6) for ph in TL.phases(P)]     # every phase end (D51j: the cock steps peak there)
    states.sort(key=lambda s_: s_.get("t", 0.0))
    worst = {}
    d51 = getattr(P, "BUILD", "") == "D51"
    stats = {}
    if d51:
        import winch as SC
        axis = SC.N(P)["u_dir"]
    for S in states:
        spans = LA.line_path(P, S)
        W = A.world(S)
        posed = {}
        ph = S.get("phase")
        slack = float(S.get("slack_mm", 0.0) or 0.0)
        if d51:
            st = stats.setdefault(ph, dict(eye_dev_deg=0.0, bend_deg=0.0, bend_at="", contacts=set(), cone_deg=0.0, at={},
                                           slack_mm=0.0, sag_mm=0.0))
        if d51 and slack > 0.05:
            # D51j cock step: the slack hangs between the drum and the yoke post (spans[1], a catenary): report its sag;
            # the guided-path figures below are for the taut states (the end of every take-up)
            lp = np.asarray(spans[1][0], float)
            ch = lp[-1] - lp[0]
            sag = max(float(np.linalg.norm(np.cross(ch, q - lp[0])) / np.linalg.norm(ch)) for q in lp)
            st["slack_mm"] = max(st["slack_mm"], slack)
            st["sag_mm"] = max(st["sag_mm"], sag)
        elif d51:
            ext = [np.asarray(q, float) for q in spans[1][0]] + [np.asarray(q, float) for q in spans[2][0][1:]]
            ext = [q for k, q in enumerate(ext) if k == 0 or np.linalg.norm(q - ext[k - 1]) > 1e-6]
            d0 = (ext[1] - ext[0]) / np.linalg.norm(ext[1] - ext[0])
            st["eye_dev_deg"] = max(st["eye_dev_deg"], float(np.degrees(np.arccos(np.clip(d0 @ axis, -1, 1)))))
            inner = np.asarray(spans[0][0], float)
            di = (inner[-1] - inner[-3]) / np.linalg.norm(inner[-1] - inner[-3])
            st["cone_deg"] = max(st["cone_deg"], float(np.degrees(np.arccos(np.clip(di @ d0, -1, 1)))))
            for k in range(1, len(ext) - 1):
                u1, u2 = ext[k] - ext[k - 1], ext[k + 1] - ext[k]
                bd = float(np.degrees(np.arccos(np.clip(u1 @ u2 / (np.linalg.norm(u1) * np.linalg.norm(u2)), -1, 1))))
                if bd < 0.05:
                    continue
                where = "pusher hole" if k == 1 else ("lip roller" if "launch_muzzle_roller" in spans[2][1] else "tail")
                st["at"][where] = max(st["at"].get(where, 0.0), bd)
                if bd > st["bend_deg"]:
                    st["bend_deg"] = bd
                    st["bend_at"] = where
        for si, (pts, allowed) in enumerate(spans):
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
                if d51 and si > 0:                                     # contacts outside the reel, allowed ones too
                    for n in allowed:
                        if n not in A.parts or any(fnmatchcase(n, s_) for s_ in SKIP):
                            continue
                        if n not in posed:
                            posed[n] = (prim.place(A.parts[n].solid, W[n]),)
                            posed[n] += tuple(prim.bbox(posed[n][0]))
                        sol, l2, h2 = posed[n]
                        if np.any(np.array(lo) > np.array(h2)) or np.any(np.array(l2) > np.array(hi)):
                            continue
                        tc = seg_tube(pts[i], pts[i + 1], R_LINE + 0.1)   # resting on a part counts as a touch
                        if tc is not None and (tc ^ sol).volume() > 0.01:
                            stats[ph]["contacts"].add(n)
    rep = dict(states=len(states), dt=a.dt, line_r=R_LINE, hits=worst, clean=not worst)
    if d51:
        rep["line_by_phase"] = {k: dict(eye_dev_deg=round(v["eye_dev_deg"], 2), max_bend_deg=round(v["bend_deg"], 2),
                                        bend_at=v["bend_at"] or "none",
                                        bends_deg={w: round(b, 2) for w, b in sorted(v["at"].items())},
                                        touches=sorted(v["contacts"]),
                                        reel_cone_deg=round(v["cone_deg"], 1),
                                        **({"max_slack_mm": round(v["slack_mm"], 1), "max_sag_mm": round(v["sag_mm"], 1)}
                                           if v["slack_mm"] > 0 else {})) for k, v in stats.items()}
        rep["line_note"] = ("eye_dev_deg: angle between the line leaving the top of the winch drum and the line axis "
                            "(parallel to the dart axis through the tail knot; the drum's tangent point is on it at the mid "
                            "pack radius, 4.5 mm above or below it full or empty); max_bend_deg: largest bend between the "
                            "drum and the dart tail; touches: parts the line touches outside the drum (the pusher hole, the "
                            "cradle and the lip roller are on the carriage); reel_cone_deg: the line's turn where it leaves "
                            "the drum (from the pack's tangent to the line: the same angle, the exit is tangential); "
                            "max_slack_mm / max_sag_mm (D51j cock steps): the most line a cock step leaves slack and how far "
                            "it hangs below the line between the drum and the yoke post (touches lists any part it meets)")
    json.dump(rep, open(os.path.join(a.out, "tether_check.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))
    print("CLEAN" if not worst else "NOT CLEAN")
    return 0 if not worst else 1


if __name__ == "__main__":
    sys.exit(main())
