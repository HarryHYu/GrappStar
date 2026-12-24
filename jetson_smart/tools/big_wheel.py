"""STUDY ONLY: a printed wheel 15 cm high and 5 cm wide with low ribs. Draws it, checks it, slices it.   python tools/big_wheel.py [folder for the files]
Writes results/big_wheel.json. No print file goes into the project: the axle of the rover is not known yet.   (needs trimesh, shapely, manifold3d, prusa-slicer)"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import trimesh
from shapely.affinity import rotate
from shapely.geometry import Point, box
from shapely.ops import unary_union

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RHO, EX = 1.24e-3, trimesh.creation.extrude_polygon
D, B, RIB, NRIB, RIBT, RIM, WEB, HUB, HUBL, SPOKES = 150., 50., 5., 24, 2.4, 2.0, 3.2, 24., 30., 6      # height over the ribs, width, rib, ribs, rib and rim thickness, side disc, hub


def wheel(bore=6.0):
    """lies on its closed side. bore: an example, the real axle is not known"""
    r = D / 2 - RIB
    turn = lambda p, k, n: rotate(p, 360 * k / n, origin=(0, 0))                                  # noqa: E731
    rim = unary_union([Point(0, 0).buffer(r, 96)] + [turn(box(r - 1, -RIBT / 2, D / 2, RIBT / 2), k, NRIB) for k in range(NRIB)]).difference(Point(0, 0).buffer(r - RIM, 96))
    disc = Point(0, 0).buffer(r - RIM / 2, 96)
    ribs = unary_union([Point(0, 0).buffer(HUB / 2, 48)] + [turn(box(HUB / 2 - 1, -1.2, r - RIM / 2, 1.2), k, SPOKES) for k in range(SPOKES)])
    m = trimesh.boolean.union([EX(rim, B), EX(disc, WEB), EX(ribs, 14), EX(Point(0, 0).buffer(HUB / 2, 48), HUBL)], engine="manifold")
    hole = trimesh.creation.cylinder(bore / 2, 100, sections=48)
    return trimesh.boolean.difference([m, hole], engine="manifold")


def strength(m, kg=5.0, shock=3.0, clear=.3):
    """rough: one rib carries a wheel's load times a shock as a beam; the rim between two ribs as a clamped strip; the hub's key flat"""
    N = kg * 9.81 / 4 * shock
    torque = .59 * kg * 9.81 / 4 * D / 2000
    rib = 6 * (.59 * N) * RIB / (B * RIBT ** 2)                                                    # push on one rib alone, MPa
    span = 2 * math.pi * (D / 2 - RIB) / NRIB
    rim = 6 * N * span / 8 / (B * RIM ** 2)
    return {"N m at each wheel": round(torque, 2), "rib MPa": round(rib, 1), "rim MPa": round(rim, 1)}


def cut(f, layer):
    g = f[:-4] + ".gcode"
    r = subprocess.run(["prusa-slicer", "--layer-height", str(layer), "--first-layer-height", ".2", "--nozzle-diameter", "0.4", "--perimeters", "3", "--fill-density", "20%", "--filament-density", "1.24",
                        "--perimeter-speed", "150", "--external-perimeter-speed", "120", "--infill-speed", "200", "--solid-infill-speed", "180", "--travel-speed", "300", "--max-volumetric-speed", "15",
                        "--bed-shape", "0x0,250x0,250x250,0x250", "--center", "125,125", "--export-gcode", "-o", g, f], capture_output=True, text=True)
    if not os.path.exists(g):
        raise SystemExit(r.stdout + r.stderr)
    s = open(g).read()
    t = re.search(r"estimated printing time \(normal mode\) = (.*)", s)[1]
    h = sum(float(v) * dict(d=24, h=1, m=1 / 60, s=1 / 3600)[u] for v, u in re.findall(r"(\d+)([dhms])", t))
    mm3 = float(re.search(r"filament used \[cm3\] = ([\d.]+)", s)[1])
    return {"grams": round(mm3 * 1.24, 1), "hours, slicer": round(h, 2), "warnings": [x for x in (r.stdout + r.stderr).splitlines() if "warn" in x.lower()][:3]}


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    m = wheel()
    c = m.triangles_center
    hang = float(m.area_faces[(m.face_normals[:, 2] < -.8) & (c[:, 2] > .3)].sum())
    f = os.path.join(out, "study_wheel.stl")
    m.export(f)
    R = {"mm": [round(float(x), 1) for x in m.extents], "closed": bool(m.is_watertight), "one piece": len(m.split()) == 1, "faces hanging in the air mm2": round(hang),
         "grams if solid": round(m.volume * RHO, 1), "one wheel, 0.28 mm layers": cut(f, .28), "calculated for 5 kg": strength(m), "for 3 kg": strength(m, 3.0)}
    print(json.dumps(R, indent=1))
    json.dump(R, open(os.path.join(HERE, "results", "big_wheel.json"), "w"), indent=1)
