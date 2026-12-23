#!/usr/bin/env python3
"""three_drill_ends_PLA.3mf: today's drill, the thin core and the two cutting lips (all right hand, two dents), standing, point up, left to right.
    kedge/.venv/bin/python docs/report/after_the_drill_test/make_plate.py      then slices it with PrusaSlicer (solid PLA, brim 8 mm)"""
import os
import sys

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path.insert(0, R + "/base")
import trimesh                                         # noqa: E402
from tools import stage_kit as sk                      # noqa: E402
from tools.pack import write_3mf                       # noqa: E402

B = R + "/docs/next_version/drill_bite/stl/"
ms = []
for i, (n, f) in enumerate((("1_today", R + "/kedge/pack_v37/drill_leg_R_auger.stl"), ("2_thin_core", B + "c_thin_core_right.stl"), ("3_two_lips", B + "d_cutting_lips_right.stl"))):
    m = trimesh.load(f); m.merge_vertices(); lo, hi = m.bounds; assert m.is_watertight
    m.apply_translation([90 + 38 * i - (lo[0] + hi[0]) / 2, 128 - (lo[1] + hi[1]) / 2, -lo[2]])
    foot, top = (m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_2D()[0].area for z in (0.3, m.bounds[1][2] - 0.6)); assert foot > 10 * top, "the point must look up"
    ms.append((n, m))
fn = H + "/three_drill_ends_PLA.3mf"; write_3mf(fn, ms); r = sk.slice_3mf(fn, "PLA", "100 %", brim=8); print(r); assert r["ok"] and not r["supports_used"] and not r["warnings"]
