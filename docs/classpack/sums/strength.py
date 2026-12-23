#!/usr/bin/env python3
"""Do the printed anchors break before the ground lets go? Cross-sections measured in the STL files, loads from predict.py (pile formula, the higher one).

    cd <repo>; OMP_NUM_THREADS=1 nice -n 10 kedge/.venv/bin/python -B -W ignore docs/classpack/sums/strength.py

PLA in MPa. Allowed (the project's own values, kedge/calc37.py): 40 along the layers, 15 across them. A maker's data sheet gives a bending
strength of about 76 along and 68 across for solid test bars (Bambu PLA Basic, extract), printed parts with 20 % inside are weaker."""
import json, math, os, sys
import numpy as np, trimesh
from shapely.geometry import Point
from shapely.ops import unary_union
from predict import ANCHORS, HERE, HIGH, pull, soils
PRINT = os.path.join(HERE, "..", "print")
ALLOW, ACROSS, INSIDE = 40.0, 15.0, 0.90                 # INSIDE: 6 walls and 20 % filling keep about 90 % of a solid section's strength (checked below)
END, STOP = 100.0, 50.0                                  # twice the stop rule, and the stop rule for pupils = the end of the 5 kg scale (N)


def section(m, origin, normal, u):
    """section modulus (mm3) of the cut, bending so that the direction u is stretched and squeezed; and the area"""
    n = np.array(normal, float) / np.linalg.norm(normal); u = np.array(u, float); w = np.cross(n, u)
    T = np.eye(4); T[:3, :3] = [u, w, n]; T[:3, 3] = -T[:3, :3] @ np.array(origin, float)
    s = m.section(plane_origin=origin, plane_normal=n)
    p = unary_union(s.to_2D(to_2D=T)[0].polygons_full)
    ps = [min(getattr(p, "geoms", [p]), key=lambda g: g.distance(Point(0, 0)))]                                       # only the piece at the origin
    A = sum(g.area for g in ps); cx = sum(g.area * g.centroid.x for g in ps) / A; I = 0
    for g in ps:
        for ring, sg in [(g.exterior, 1)] + [(r, -1) for r in g.interiors]:
            x, y = np.array(ring.coords).T; x = x - cx; k = x[:-1] * y[1:] - x[1:] * y[:-1]
            I += sg * abs((k * (x[:-1] ** 2 + x[:-1] * x[1:] + x[1:] ** 2)).sum()) / 12
    lo, hi = min(g.bounds[0] for g in ps) - cx, max(g.bounds[2] for g in ps) - cx
    return I / max(-lo, hi), A


if __name__ == "__main__":
    M = {n: trimesh.load(os.path.join(PRINT, n + ".stl")) for n in ("stick", "screw", "plough", "short_stick")}
    s_in = 1 - (4.6 / 10) ** 4 * .8
    print(f"a 10 mm bar with 6 walls of 0.45 mm and 20 % inside keeps {100 * s_in:.0f} % of the bending strength of a solid one")
    b = math.radians(30)
    S = {}
    for n in ("stick", "screw", "short_stick"):
        deep = 30 if n == "short_stick" else 50
        S[n] = min(section(M[n], (0, y, 5), (0, 1, 0), (1, 0, 0))[0] for y in np.arange(deep - 28, deep + .1, 1.0))                     # worst cut from the ground down to 28 mm
    S["blade"] = min(section(M["plough"], (0, y, 5), (0, 1, 0), (0, 0, 1))[0] for y in np.arange(20, 52, 2.0))
    f0, h = 50 * math.tan(b) * -1 + 3 / math.cos(b) + 10, 57.0                                                                         # foot, 10 mm in front of the blade
    o = (0, h * math.cos(b) - f0 * math.sin(b), h * math.sin(b) + f0 * math.cos(b)); fw = (0, -math.sin(b), math.cos(b)); up = (0, math.cos(b), math.sin(b))
    S["foot"], Af = section(M["plough"], o, fw, up)
    print("section modulus, mm3:", {k: round(float(v)) for k, v in S.items()}, f"foot area {Af:.0f} mm2")
    out, soil = {}, list(soils("lawn_hard", 24))
    print("\nfirm soil, pile formula (the higher one). Bending in N mm for each N of pull, and the stress")
    for a, part in (("stick, 5 cm", "stick"), ("stick, 5 cm, leaning", "stick"), ("screw, 5 cm", "screw"), ("short stick, 3 cm", "short_stick"), ("plough, 5 cm", "blade"), ("plough, 5 cm", "foot")):
        L, w, lean, foot, loose = ANCHORS[a]
        r = [pull(L, w, lean, s, "hansen", foot=foot, parts=True) for s in soil]
        P = np.array([q[0] for q in r]); k = max(q[2 if part == "foot" else 1] / q[0] for q in r) * 1000
        if part == "foot": k = max(k, 28.0)                                                                                           # worst case: only the front end of the foot stands on something hard
        lim = ACROSS if part == "foot" else ALLOW
        top = HIGH * float(np.percentile(P, 90)); st = lambda F: F * k / (S[part] * INSIDE)
        brk = lim * S[part] * INSIDE / k
        out[f"{a} ({part})"] = d = dict(highest_hold_firm_soil_N=round(top), bending_mm=round(float(k), 1), stress_at_stop_MPa=round(float(st(STOP)), 1), stress_at_100N_MPa=round(float(st(END)), 1), allowed_MPa=lim,
                                        safety_at_stop=round(float(lim / st(STOP)), 1), safety_at_100N=round(float(lim / st(END)), 1), allowed_pull_N=round(brk))
        print(f"   {a:22s} {part:12s}", d)
    ring = 2 * 3.0 * (10 - 1.5 - 1)
    mr = END * 4.5 / math.pi / (ring / 2 * 3.0 / 6)
    print(f"\neye ring at 100 N: {END / ring:.1f} MPa straight, about {mr:.0f} MPa bending")
    print(f"levering at the handle, 45 mm above the ground: the stick reaches {ALLOW:.0f} MPa at {ALLOW * S['stick'] * INSIDE / 45:.0f} N of side push")
    json.dump(out, open(os.path.join(HERE, "strength.json"), "w"), indent=1)
