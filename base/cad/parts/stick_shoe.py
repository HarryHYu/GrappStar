"""Flat shoe for the end of a wooden stick (24 Dec 2026, docs/rover/LOW_ROPE.md). NOT in any print plate yet, NOT part of the machine model.

Two sticks reach ahead of the rover's front wheels and stop it from tipping onto its nose when the rope pulls (docs/rover/MOUNTING_SHEET.pdf). In loose sand the
bare end of a stick sinks in. The shoe spreads the load. The stick lies in the channel, its end against the front wall, and is tied down with the thin strong rope:
through the two holes, under the stick and over it, four turns at each pair of holes. No screw, no glue.

Local frame: x forward, z up, the sole at z = 0. Prints as it stands, sole down, solid (100 % infill), no support: the front ramp is 45 degrees, the rope holes are small.
The bed of the stick falls 6 degrees to the front: when the rover has tipped so far that the shoe touches, the stick points 6 degrees down and the sole lies flat.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m cad.parts.stick_shoe        checks, print time, distance to every part of the machine in every state
    ... -m cad.parts.stick_shoe ready ../docs/next_version/faster_print/launcher_pieces/not_on_a_plate              the print file
"""
from __future__ import annotations

import math
import tempfile

import numpy as np
from shapely.geometry import Polygon, box as sbox

from cad.lib import prim, tf

SOLE_L, SOLE_W, RAMP = 78.0, 60.0, 8.0          # flat sole, width, height and length of the 45 degree ramp in front
SOLE_T = 2.8                                     # thickness of the sole
CHAN_W, CHAN_L = 23.0, 76.0                      # for a stick up to 22 mm wide, square or round
FLOOR, TILT = 8.4, 6.0                           # top of the front bar that carries the stick, degrees
BAR_X, BAR_T = ((0.0, 5.0), (71.0, 76.0)), 5.0   # the stick lies on two bars, the rope goes through under it between them
CHEEK_T, CHEEK_H = 3.4, 4.0                      # side walls, height over the line of the stick's underside
HOLE_D, HOLE_X = 4.6, (13.0, 63.0)               # rope holes in the walls (x from the heel)


def _xz(poly, y0, y1):
    """a profile in x and z, pushed out along y"""
    return prim.place(prim.extrude(prim.shapely_cs(poly), y1 - y0, z=-y1), tf.Rx(90))


def _under(x):
    """height of the stick's underside at x"""
    return FLOOR + (CHAN_L - x) * math.tan(math.radians(TILT))


def solid():
    L, w = SOLE_L + RAMP, CHAN_W / 2 + CHEEK_T
    s = _xz(Polygon([(0, 0), (SOLE_L, 0), (L, RAMP), (L - 2.0, RAMP + 2.0), (SOLE_L - 1.3, SOLE_T), (0, SOLE_T)]), -SOLE_W / 2, SOLE_W / 2)
    for a, b in BAR_X:
        s = s + _xz(Polygon([(a, 0), (b, 0), (b, _under(b)), (a, _under(a))]), -w, w)
    s = s + _xz(Polygon([(CHAN_L - 0.01, 0), (SOLE_L, 0), (SOLE_L + 3, 3), (SOLE_L + 1.5, FLOOR + 7), (CHAN_L - 0.01, FLOOR + 7)]), -w, w)      # the wall the stick's end stands against
    for a in (-1, 1):
        y0, y1 = sorted((a * CHAN_W / 2, a * w))
        c = _xz(Polygon([(0, 0), (CHAN_L + 1, 0), (CHAN_L + 1, FLOOR + CHEEK_H), (0, _under(0) + CHEEK_H)]), y0, y1)
        for x in HOLE_X:
            c = c - prim.cylY(HOLE_D / 2, y0 - 1, y1 + 1, x=x, z=SOLE_T + HOLE_D / 2 - 0.3, seg=32)
        s = s + c
    return prim.tidy(s)


def stick(length=330.0, w=21.5, h=21.5):
    """a stick in the shoe, in the shoe's frame (pictures and checks)"""
    b = prim.box(-length + CHAN_L - 0.5, CHAN_L - 3.0, -w / 2, w / 2, 0, h)
    return prim.place(b, tf.mul(tf.T(CHAN_L, 0, FLOOR + 0.2), tf.Ry(TILT), tf.T(-CHAN_L, 0, 0)))


def places(front_axle_x=84.0, plate_h=150.0, reach=200.0, clear=20.0, rope_y=138.5, apart=100.0, middle_y=56.5, track=300.0):
    """[4x4]: both shoes at rest under a rover with the deck in the middle, soles about `clear` over the ground. LEFT: outside the wheel, so that `apart` mm stay
    free beside the rope (the dart comes home there)"""
    z = -173.0 - plate_h + clear
    x = front_axle_x + reach - SOLE_L / 2
    left = max(rope_y + apart + SOLE_W / 2, middle_y + track / 2 + 25 + SOLE_W / 2 + 5)
    return [tf.mul(tf.T(x, y, z), tf.Ry(-TILT)) for y in (left, middle_y - track / 2)]


def nearest(P=None, dt=0.25):
    """[(mm, part, state)] the nearest that any part of the machine, the dart included, comes to the shoes and sticks, over the whole mission and all extra states"""
    from tools import stages as S
    from tools.timeline import timeline
    P = P or S._P()
    A = S.asm(P)
    own = prim.union([prim.place(solid() + stick(), M) for M in places()])
    lo, hi = [np.array(q) for q in prim.bbox(own)]
    states, best, seen = [{}] + timeline(P, dt) + list(A.extra_states), {}, set()
    todo = []
    corner = {}
    for n, p in A.parts.items():
        a, b = [np.array(v) for v in prim.bbox(p.solid)]
        corner[n] = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2], 1.0] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    for st in states:
        for n, M in A.world(st).items():
            key = (n, tuple(np.round(M, 2).ravel()))
            if key in seen:
                continue
            seen.add(key)
            c = (corner[n] @ np.asarray(M).T)[:, :3]
            a, b = c.min(0), c.max(0)
            far = float(np.linalg.norm(np.maximum(0, np.maximum(a - hi, lo - b))))          # the boxes round them: never more than the true distance
            todo.append((far, n, st.get("phase", "rest"), M))
    group = lambda n: "dart" if n == "launch_dart" else "machine"                          # two answers: the dart, and everything else
    for far, n, ph, M in sorted(todo, key=lambda q: q[0]):                                 # the nearest boxes first, so that most need no exact distance
        old = best.get(group(n), (400.0,))[0]
        if far < old:
            g = prim.place(A.parts[n].solid, M).min_gap(own, old)
            if g < old:
                best[group(n)] = (round(float(g), 1), n, ph)
    return sorted(best.values()), len(states)


def ready(folder):
    """both shoes as one finished print file (tools/ready_to_print.py). In no plate of the machine: docs/next_version/faster_print/launcher_pieces/not_on_a_plate"""
    import os
    from tools import ready_to_print as RP, stage_kit as K
    rel = os.path.relpath(os.path.abspath(folder), RP.REPO)
    with tempfile.TemporaryDirectory() as d:
        fn = K.write_plate(K.Plate("two_stick_shoes_PLA", "PLA", [K.Item("stick_shoe", solid(), tf.I4, 2)]), d)
        j = RP.Job(os.path.relpath(fn, RP.REPO), "PLA", out=rel)
        RP.make(j)
        r = RP.check(j)
    print(r["file"], round(60 * r.get("time_h", 0)), "min", r.get("grams"), "g", r["bad"] or "OK", r.get("warnings") or "no warning")
    return r


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["ready"]:
        sys.exit(bool(ready(sys.argv[2])["bad"]))
    from tools import stage_kit as K
    s = solid()
    lo, hi = prim.bbox(s)
    print("size", (np.array(hi) - lo).round(1), " volume", round(s.volume() / 1000, 1), "cm3  bodies", len(s.decompose()), " overlap with a 22 mm stick", round((s ^ stick()).volume(), 3), "mm3")
    with tempfile.TemporaryDirectory() as d:
        fn = K.write_plate(K.Plate("two_shoes", "PLA", [K.Item("stick_shoe", s, tf.I4, 2)]), d)
        r = K.slice_3mf(fn, "PLA", "100 %", brim=False)
        print("two shoes, solid:", round(r["time_h"], 1), "h,", round(r["grams"]), "g", r["warnings"] or "no warning")
    near, n = nearest()
    print(n, "states; nearest parts to shoes and sticks (mm):", near)
