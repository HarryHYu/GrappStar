"""Test parts that are not in the machine (stages of base/stages): the arm, check sheet, drill guide and shims of the motor
rig (stage 2). Not an assembly module."""
from __future__ import annotations

import math

import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union

from cad.lib import prim, tf, fits
from cad.parts import motor as MO

cyl, box = prim.cyl, prim.box
ARM_L = 150.0            # mm from the shaft's middle to the middle of the arm's round end


def text(s, h, depth, x=0.0, y=0.0, z=0.0, anchor="mm"):
    """Raised or cut text block (letters extruded `depth`), cap height about h, middle at (x, y)."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    tp = TextPath((0, 0), s, size=h * 1.38, prop=FontProperties(family="Liberation Sans", weight="bold"))
    from shapely.geometry import Polygon
    out = None
    for r in tp.to_polygons():
        if len(r) < 4:
            continue
        p = Polygon(r).buffer(0)
        out = p if out is None else out.symmetric_difference(p)
    a, b, c, d = out.bounds
    from shapely.affinity import translate
    out = translate(out, x - (a + c) / 2, y - (b + d) / 2)
    return prim.extrude(prim.shapely_cs(out), depth, z=z)


ARM_STEP = 30.0          # deg: the arm fits on the shaft every 30 deg


def arm_holes(d=MO.PIN_D, r=30.0):
    """The shaft has one cross hole at each of three heights. The arm has one every 30 deg at each height, so wherever the shaft stops
    the arm goes on pointing where it should, within 15 deg, and three pieces of filament go straight through. Round below, a
    pointed roof above (twelve little bridges in one layer would sag)."""
    q = d / 2
    one = (cyl(q, 2 * r, z=-r, seg=24) + prim.box(-math.sqrt(2) * q, 0.0, -0.05, 0.05, -r, r)).hull()              # local -x is up after Ry(90)
    return prim.union([prim.place(one, tf.mul(tf.T(0, 0, y), tf.Rz(k * ARM_STEP), tf.Ry(90)))
                       for y in MO.PIN_Y for k in range(int(round(180.0 / ARM_STEP)))])


def arm_solid():
    """Test arm (S frame like the pinion, hub y 2..30): the pinion's bore, a star of pin holes, a flat bar to a round end 150 mm out.
    Prints flat."""
    y0 = MO.GEAR_Y[0]
    t = 12.0
    s = unary_union([Point(0, 0).buffer(20.0, 96), Point(ARM_L, 0).buffer(12.0, 64)]).convex_hull
    s = s.intersection(unary_union([Point(0, 0).buffer(20.0, 96), _bar(ARM_L, 24.0), Point(ARM_L, 0).buffer(12.0, 64)]).buffer(6).buffer(-6))
    a = prim.extrude(prim.shapely_cs(s), t, z=y0) + cyl(MO.HUB_R, MO.HUB_Y1 - y0, z=y0)
    a = a - prim.chamfer_ring(MO.HUB_R + 0.01, 0.8, 0.8, z=MO.HUB_Y1, top=True)
    r = MO.SHAFT_D / 2 + fits.SLIDE
    a = a - cyl(r, 60, z=-10) - cyl(r + 0.8, 0.8, z=y0 - 0.01, r2=r) - arm_holes()
    a = a - text("150 mm", 9.0, 1.0, x=80.0, z=y0 + t - 0.8)
    return prim.tidy(a)


def _bar(L, w):
    from shapely.geometry import box as sbox
    return sbox(0, -w / 2, L, w / 2)


SHEET_GAP = 1.0          # the check sheet's big hole is that much bigger than the white wheel, all round


def sheet_hole_r(P):
    return min(MO.cfg(P)["wheel_d"] / 2 + SHEET_GAP, MO.R_BODY - 7.5)


def check_sheet(P):
    """1.6 mm sheet with the cover's outline and ear holes (M frame): laid on the open gearbox before the real cover is
    printed. The big hole is the white wheel plus 1 mm all round: seen from straight above the same narrow gap goes round the
    wheel when the cover's middle is right. The notch at the edge shows where the motor's long can is."""
    m = MO.cfg(P)
    s = prim.extrude(prim.shapely_cs(MO.cover_outline(P)), 1.6)
    s = s - cyl(sheet_hole_r(P), 5, z=-1)
    for (x, y, d) in m["ears_m"]:
        s = s - cyl((d + 0.6) / 2, 5, x=x, y=y, z=-1, seg=40)
    a = math.radians(m["can_dir_deg"])
    s = s - cyl(3.0, 5, x=(MO.R_BODY + 0.5) * math.cos(a), y=(MO.R_BODY + 0.5) * math.sin(a), z=-1)
    rt = 0.5 * (sheet_hole_r(P) + MO.R_BODY)                      # "UP" cut into the top face, opposite the can
    return prim.tidy(s - text("UP", 5.0, 1.0, x=-rt * math.cos(a), y=-rt * math.sin(a), z=1.0))


GUIDE_R, GUIDE_T, DRILL_DEEP = 7.5, 5.0, 6.0      # the collar stays clear of the disc's two blocks; depth of the hole in the nylon


def drill_mark(P):
    """How far from its tip the 2.5 mm drill gets its tape: the guide's collar, the disc, and 6 mm into the white wheel."""
    m = MO.cfg(P)
    return GUIDE_T + (m["z_disc"] - m["z_wheel"]) + DRILL_DEEP


def drill_guide():
    """Drops into the disc's screw holes and holds a 2.5 mm drill in the middle and upright. Prints head down."""
    r = MO.HEAD_CB / 2 - 0.15
    g = cyl(GUIDE_R, GUIDE_T, z=0.0) + cyl(r, 6.0, z=4.99) - prim.chamfer_ring(r + 0.01, 0.6, 0.6, z=10.99, top=True)
    return g - cyl(1.35, 30, z=-5, seg=32) - cyl(2.4, 1.05, z=-0.01, r2=1.35, seg=32)


def shim(t):
    """Ring on the shaft between its flange and the cover's floor: takes up play along the shaft."""
    return prim.tube(18.0, MO.SHAFT_D / 2 + 1.4, t)
