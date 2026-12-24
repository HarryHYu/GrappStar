#!/usr/bin/env python3
"""The whole launcher (with winch and motor side) taken apart in the reverse order of the sheets: is the way free, and does a hand or a tool get hold of every part?
    cd base; GRAPPSTAR_BUILD=D51 PY ../docs/review/take_apart/launcher.py > ../docs/review/take_apart/out_launcher.txt        PY has manifold3d; about 10 minutes"""
import multiprocessing as mp
import os
import sys

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, "..", "..", "..", "base")]
from tools import build_check as B  # noqa: E402
from grips import grips, words  # noqa: E402

m = None


def init():
    global m
    m = B.M()
    m.screws, m.inserts = B.catalogue(m)


def tasks(m):
    """(id, words, parts, there, way, state): the steps of build_check backwards, and the small joints it does not have"""
    out = []
    y = lambda d: [((0, 0, 0), (0, 0, 1), 0.0, (0.0, float(d), 0.0))]
    r = lambda *v: [((0, 0, 0), (0, 0, 1), 0.0, tuple(float(x) for x in m.r(*v)))]
    for s in reversed(B.steps(m)):
        for i in range(len(s["new"]) - 1, -1, -1):
            parts, way = s["new"][i]
            there = list(s["there"]) + [p for a, _ in s["new"][:i] for p in a]
            out.append((s["id"], s["t"], parts, there, way, s["st"]))
    WI = ["winch_frame", "winch_finger_*", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing"]
    out += [("x1", "square block out of the winch's pocket, winch off the rail", ["launch_winch_key_l"], WI, r(60, 0, 0), "home"),
            ("x2", "square block, if it stayed in the rail", ["launch_winch_key_l"], ["launch_rail_rear"], r(-60, 0, 0), "home"),
            ("x3", "steel bearing out of the big gear, key stays", ["launch_backstop"], ["launch_big_gear", "launch_key_backstop"], y(-60), "home"),
            ("x4", "steel bearing out of the drive gear, key stays", ["launch_sprag"], ["launch_drive_gear", "launch_key_sprag"], y(-60), "home"),
            ("x5", "right side plate off the rails", ["launch_side_r"], ["launch_rail_rear", "launch_rail_front"], y(-60), "home"),
            ("x6", "left side plate off, everything else on", ["launch_side_l"], ["launch_rail_*", "launch_side_r", "launch_gear_stub", "launch_big_gear", "launch_drive_gear", "launch_sleeve", "launch_spacer_*", "winch_frame", "winch_shaft", "winch_drum"], y(90), "home")]
    for g in ("big_gear", "drive_gear"):
        k = {"big_gear": "launch_key_backstop", "drive_gear": "launch_key_sprag"}[g]
        w = np.asarray(m.world["home"][k])[:3, 0]
        out.append(("x7", f"loose key out of the {g.replace('_', ' ')}", [k], ["launch_" + g], [((0, 0, 0), (0, 0, 1), 0.0, tuple(-7.0 * w)), *y(-60)], "home"))
    return out


def first(way):
    for p, a, deg, t in way:
        if np.linalg.norm(t) > 0.4:
            return np.array(t) / np.linalg.norm(t)


def one(i):
    id_, t, parts, there, way, st = tasks(m)[i]
    mv = m.names(parts)
    th = [n for n in m.names(there) if n not in mv]
    ok, w = B.way(m, dict(st=st, there=there, new=[(parts, way)], dt=1.0 if id_ != "3.5" else 4.0), 0)
    Q = m.sol[st][mv[0]]
    for n in mv[1:]:
        Q = Q + m.sol[st][n]
    g = grips(Q, [m.sol[st][n] for n in th], first(way), n=360)
    few = max(g.values()) < 4
    return i, f"{id_:6s} {'free ' if ok else 'BLOCK'} {'FEW GRIPS' if few else '         '} {'+'.join(parts)[:70]}: {words(g)}   [{t[:80]}]" + ("" if ok else f"\n        {w[:300]}")


if __name__ == "__main__":
    init()
    n = len(tasks(m))
    with mp.get_context("spawn").Pool(4, init) as pool:
        for i, w in sorted(pool.imap_unordered(one, range(n)), key=lambda q: q[0]):
            print(w, flush=True)
