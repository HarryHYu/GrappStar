"""Flat shoe for the end of a wooden stick (24 Dec 2026, docs/rover/LOW_ROPE.md). NOT in any print plate yet, NOT part of the machine model.

Two sticks reach ahead of the rover's front wheels and stop it from tipping onto its nose when the rope pulls (docs/rover/MOUNTING_SHEET.pdf). In loose sand the
bare end of a stick sinks in. The shoe spreads the load. The stick lies in the channel, its end against the front wall, and is tied down with the thin strong rope:
through the tunnel under the stick, over the stick, four turns at each of the two tunnels. No screw, no glue.

Local frame: x forward, z up, the sole at z = 0. Prints as it stands, sole down, no support: the front ramp is 45 degrees, the rope holes are small.
The channel falls 6 degrees to the front: when the rover has tipped so far that the shoe touches, the stick points 6 degrees down and the sole lies flat.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m cad.parts.stick_shoe        checks, print time, distance to every part of the machine in every state
"""
from __future__ import annotations

import math

import numpy as np
from shapely.geometry import Polygon, box as sbox

from cad.lib import prim, tf

SOLE_L, SOLE_W, RAMP = 90.0, 70.0, 20.0        # flat sole, width, height and length of the ramp in front
CHAN_W, CHAN_L = 26.0, 90.0                     # for a stick up to 25 mm wide, square or round
FLOOR, TILT = 11.0, 6.0                           # plastic under the stick at its front end, degrees
CHEEK_T, CHEEK_H = 6.0, 9.0                     # side walls, height over the channel's floor
HOLE_D, HOLE_X = 5.0, (18.0, 72.0)               # rope tunnels (x from the heel)


def _xz(poly, y0, y1):
    """a profile in x and z, pushed out along y"""
    return prim.place(prim.extrude(prim.shapely_cs(poly), y1 - y0, z=-y1), tf.Rx(90))


def solid():
    L, rise = SOLE_L + RAMP, CHAN_L * math.tan(math.radians(TILT))
    side = lambda top_h: Polygon([(0, 0), (SOLE_L, 0), (L, RAMP), (L, RAMP + 4), (CHAN_L, FLOOR + top_h), (0, FLOOR + rise + top_h)])
    sole = Polygon([(0, 0), (SOLE_L, 0), (L, RAMP), (L, RAMP + 4), (CHAN_L + 3, FLOOR + CHEEK_H), (CHAN_L, FLOOR + CHEEK_H), (CHAN_L, FLOOR), (0, FLOOR + rise)])
    w = CHAN_W / 2 + CHEEK_T
    s = _xz(sole, -w, w)
    wing = Polygon([(0, 0), (SOLE_L, 0), (L, RAMP), (L, RAMP + 4), (SOLE_L, 5), (0, 5)])
    s = s + _xz(wing, -SOLE_W / 2, SOLE_W / 2)
    for a in (-1, 1):
        y0, y1 = sorted((a * CHAN_W / 2, a * w))
        s = s + _xz(side(CHEEK_H), y0, y1)
    for x in HOLE_X:                                                      # two tunnels under the stick, from side to side: the rope goes through and over the stick
        s = s - prim.cylY(HOLE_D / 2, -SOLE_W, SOLE_W, x=x, z=5.0 + HOLE_D / 2 + 0.5, seg=32)
    return prim.tidy(s)


def stick(length=330.0, w=22.0, h=22.0):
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


if __name__ == "__main__":
    import tempfile
    from tools import stage_kit as K
    s = solid()
    lo, hi = prim.bbox(s)
    print("size", (np.array(hi) - lo).round(1), " volume", round(s.volume() / 1000, 1), "cm3  bodies", len(s.decompose()), " overlap with a 22 mm stick", round((s ^ stick()).volume(), 3), "mm3")
    with tempfile.TemporaryDirectory() as d:
        fn = K.write_plate(K.Plate("two_shoes", "PLA", [K.Item("stick_shoe", s, tf.I4, 2)]), d)
        r = K.slice_3mf(fn, "PLA", "20 %", brim=False)
        print("two shoes, 20 % filled:", round(r["time_h"], 1), "h,", round(r["grams"]), "g", r["warnings"] or "no warning")
    near, n = nearest()
    print(n, "states; nearest parts to shoes and sticks (mm):", near)
