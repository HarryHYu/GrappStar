"""Stage 1: the fit coupon of the base. Small pieces that try every kind of joint of the base in three sizes, on the real
printer and with the real bearing, before the big parts are printed. Not an assembly module.

Every row has the sizes tight, planned, loose, marked with one, two, three dots. The planned one is what the fit table
(cad/lib/fits.py) uses; when another one is better, only that table changes."""
from __future__ import annotations

import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from cad.lib import prim, tf, fits, fasteners as FF
from cad.lib import bearings as BR

cyl, box = prim.cyl, prim.box
RUNS = (fits.RUN - 0.10, fits.RUN, fits.RUN + 0.10)                  # a side: round shaft turning in a hole
SLIDES = (fits.SLIDE - 0.10, fits.SLIDE, fits.SLIDE + 0.10)          # a side: six sided end in its hole
SEATS = (fits.STEEL - 0.08, fits.STEEL, fits.STEEL + 0.10)           # a side: the steel bearing in a printed seat
PINS = (fits.FIL_D - 0.2, fits.FIL_D, fits.FIL_D + 0.2)                                               # holes for a bit of 1.75 filament
HEX = 17.0
T = 8.0                              # strap (as thick as a side plate)
T_BAR = 6.0                          # bar with the holes


def _dots(k, x, y, z, up=True):
    """k small round dents (1.2 deep) that count the size."""
    return prim.union([cyl(1.1, 2.4, x=x + (i - (k - 1) / 2) * 3.6, y=y, z=z - 1.2, seg=24) for i in range(k)])


def plug_solid():
    """Handle, a d20 shaft, a 17 mm six sided end. Prints standing on the handle."""
    import launch as LA
    s = cyl(15.0, 5.0) + cyl(10.0, 15.0, z=4.99) + LA._hex_prism(HEX, 19.98, 30.0)
    s = s - prim.chamfer_ring(HEX / 2 + 0.9, 10.0, 1.0, z=20.0) - prim.chamfer_ring(15.0, 5.0, 0.8, z=0.0, top=False)
    return prim.tidy(s)


def stub_solid():
    """Handle and the seat of the one-way bearing's inner ring with its rib, exactly as on the launch sleeve."""
    s = cyl(15.0, 5.0) + cyl(10.0 - fits.STEEL, 17.0, z=4.99) + BR.csk20_inner_rib(4.99, 18.6, 5.0)
    return prim.tidy(s - prim.chamfer_ring(15.0, 5.0, 0.8, z=0.0, top=False))


def hole_bar_solid():
    """Bar with three round holes, three six sided holes and three small pin holes."""
    import launch as LA
    p = 27.0
    b = prim.extrude(_rr(3 * p + 3.0, 60.0, 4.0), T_BAR)
    c = []
    for i in range(3):
        x = (i - 1) * p
        c.append(cyl(10.0 + RUNS[i], T_BAR + 2, x=x, y=14.0, z=-1))
        c.append(LA._hex_prism(HEX + 2 * SLIDES[i], -1.0, T_BAR + 1).translate((x, -13.5, 0)))
        c.append(cyl(PINS[i] / 2, T_BAR + 2, x=x + 9.0, y=0.3, z=-1, seg=24))
        c.append(_dots(i + 1, x - 2.0, 0.3, T_BAR))
    return prim.tidy(prim.diff(b, c))


def _rr(w, h, r):
    from shapely.geometry import box as sbox
    return prim.shapely_cs(sbox(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, 16))


def seats_solid():
    """Three thin rings in a row: the seat of the one-way bearing with the pocket for the loose key (D69), in three sizes."""
    p, h, wall = 52.0, 6.0, 2.4
    s, c = [], []
    for i in range(3):
        R = 23.5 + SEATS[i]
        x = (i - 1) * p
        s += [cyl(R + wall, h, x=x), box(x - 9.0, x + 9.0, -R - wall - 8.0, -R - 0.8, 0, h), box(x - 8.0, x + 8.0, 20.0, BR.KEY_POCKET_R + 2.0, 0, h)]
        c += [cyl(R, h + 2, x=x, z=-1), prim.place(BR.csk20_pocket(-1.0, 40.0), tf.mul(tf.T(x, 0, 0), tf.Rz(90)))]
        c.append(_dots(i + 1, x, -R - wall - 3.6, h))
    return prim.tidy(prim.diff(prim.union(s), c))


def key_solid():
    """The real loose key."""
    return BR.csk20_key()


def key_try_ring(P):
    """The bearing's seat with its pocket and its lip, cut out of the real drive gear (the big gear's seat is the same shape), thin outside."""
    import launch_d54 as D
    ym = D.SPR1_Y[0] - 0.5 - D.MOUTH
    keep = cyl(26.2, 40.0, z=ym - 1.0) + (cyl(D.KEY_BOSS_R_DRIVE + 1.6, 40.0, z=ym - 1.0) ^ box(15.0, 40.0, -8.0, 8.0, ym - 1.0, 40.0))
    return prim.tidy(D.drive_gear_solid(P) ^ keep)


def key_try_plug(P):
    """The seat for the bearing's inner ring with its rib, cut out of the real gear axle (the launch sleeve has the same rib), on a small handle. Hollow."""
    import launch_d54 as D
    y0, y1 = D.SPR2_Y
    s = D.gear_stub_solid(P) ^ box(-13.1, 13.1, -13.1, 13.1, y0 - 3.2, y1 + 2.0)
    return prim.tidy((s + cyl(15.0, 3.0, z=y0 - 6.0)) - cyl(6.0, 40.0, z=y0 - 20.0))


def screw_block_solid():
    """Block with two 2.6 mm holes for screws straight into the plastic, as most of the base has them, and a rib like the lugs of the
    side plates (a square standing on its corner)."""
    b = prim.extrude(_rr(56.0, 18.0, 3.0), 11.0)
    b = b + _diamond(12.0, 5.0).translate((0, 0, 10.99))
    for x in (-20.0, 20.0):
        b = b - FF.m3_tap(7.0).translate((x, 0, 11.0))
    return prim.tidy(b)


def insert_bar_solid():
    """Bar with the hole for a brass insert in three sizes, one, two, three dots. Which one is right depends on how thick the inserts
    are outside: "M3 x 4 x 5" is used for two kinds."""
    p, h = 14.0, 9.0
    b = prim.extrude(_rr(3 * p + 2.0, 20.0, 3.0), h)
    for i, d in enumerate(fits.INSERT_TRY):
        x = (i - 1) * p
        b = b - cyl(d / 2, 7.0, x=x, y=-3.0, z=h - 6.5, seg=48) - cyl(1.75, h + 2, x=x, y=-3.0, z=-1.0, seg=24) - \
            cyl(d / 2, 0.41, x=x, y=-3.0, z=h - 0.4, r2=d / 2 + 0.4, seg=48) - _dots(i + 1, x, 6.0, h)
    return prim.tidy(b)


def screw_strap_solid():
    """Strap with two countersunk screw places (8 thick, head 5 deep) and the square hole for the lug."""
    b = prim.extrude(_rr(56.0, 18.0, 3.0), T)
    for x in (-20.0, 20.0):
        b = b - FF.m3_counterbore(T + 1.0, head_depth=5.0, head_d=fits.M3_HEAD_WIDE_D).translate((x, 0, T))
    return prim.tidy(b - _diamond(12.0 + 2 * fits.SLIDE, T + 2).translate((0, 0, -1)))


def _diamond(a, h):
    from shapely.geometry import box as sbox
    from shapely.affinity import rotate
    return prim.extrude(prim.shapely_cs(rotate(sbox(-a / 2, -a / 2, a / 2, a / 2), 45)), h)


def track_solid(P):
    """18 mm of the real rear rail: the track the carriage slides in. Prints standing, like the rail."""
    import launch_d54 as D
    s = D.rail_rear_solid(P) ^ box(-118.0, -100.0, -60, 60, 0, 90)
    return prim.tidy(s.translate((118.0, 0, 0)))


def runner_solid(P):
    """43 mm of the real sled with its teeth. Prints on its long edge, like the sled (cut where no tooth and no bar of the lattice starts in the air: 46 to 48 is clean in Bambu Studio too, 40 was not)."""
    import launch_d54 as D
    s = D.sled_solid(P) ^ box(47.0, 90.0, -60, 60, 0, 90)
    return prim.tidy(s.translate((-47.0, 0, 0)))


R_TRACK, R_RUNNER = tf.Ry(-90), tf.mul(tf.Rz(0), tf.Rx(90))
