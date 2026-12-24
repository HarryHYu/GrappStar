"""D53: the motor end of the base (subsystem "motor"): the real wiper motor, driven off its WHITE WORM WHEEL.

What the builder has (HANDOVER, photos): a 12 V wiper motor with the gearbox opened and the oscillating linkage taken out. The
old output shaft does not turn any more; the white (nylon) worm wheel on its own steel pin inside the gearbox does.

The chain (nothing bought, every link printed):
  white wheel -> motor_disc -> motor_puck -> motor_shaft -> filament shear pins -> motor_pinion 16T
              -> the 44T gear of the main gear (drum_coupler) on the main axis, 2.75 : 1.
- motor_cover  replaces the steel gearbox cover on the same screw ears. It holds the grease in, carries the shaft's rear
               bearing and bolts to the motor plate, so it is the motor mount as well.
- motor_disc   sits on the wheel's face, centred on the wheel's steel pin. The wheel's off-centre crank pin (if it is
               still there) runs in a slot of the disc and carries the whole torque alone; four M3 x 8 through the disc
               into the nylon do the same (either one is enough). Two dogs on its front face.
- motor_puck   the floating joint (an Oldham joint): two slots take the disc's dogs, two dogs at 90 deg to them go into
               the shaft's slots. The wheel may sit 1.5 mm off the shaft's axis; nothing is pushed sideways. The stack
               also holds the wheel down (0.9 mm of float), the job of the steel cover.
- motor_shaft  a flange with two slots inside the cover and a d20 shaft through the cover and the motor plate.
- motor_pinion slides on the shaft outside the plate and is held by 1 to 3 pieces of 1.75 mm PLA filament pushed
               straight through hub and shaft: these are the overload fuse (about 1.7 N m each, two for normal use).
- motor_plate  one PLA print: the plate, its foot on the deck, the rib, and the d26 stub the main gear turns on.
ONLY motor_cover and motor_disc depend on the motor's own numbers (params MOTOR; tools/measure_photo.py writes them, tools/motor_day.py does all the rest).

Frames. M: params MOTOR frame: seen from above into the open gearbox, origin on the wheel's pin, z = 0 on the gearbox rim,
+z out of the gearbox. World: x forward, y left, z up, origin on the main axis (along y); the motor plate is y -8..0 and
the motor hangs behind it, its +z = world +y. S (shaft frame): origin on the pinion axis at world y 0, local z = world +y,
local x = world x, local y = world -z.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from cad.lib import Part, Joint, Allow, Clearance, Mesh, prim, tf, fits, gears  # noqa: E402

cyl, box = prim.cyl, prim.box

# ------------------------------------------------------------------------------------------------ fixed numbers (not the motor's)
Z1, Z2, MOD = 16, 44, 2.5            # pinion on the motor unit, gear on the main gear
RATIO = Z2 / Z1                      # pinion turns per main shaft turn (2.75), opposite sense
CD = gears.center_distance(MOD, Z1, Z2)
AXIS_DEG = 225.0                     # the pinion axis seen from the main axis: world angle in the x-z plane (225 = rear, low)
PLATE_Y = (-8.0, 0.0)                # motor plate
GEAR_Y = (2.0, 14.0)                 # both gears
HUB_Y1 = 30.0                        # pinion hub end
SHAFT_D = 20.0
R_J = 24.0                           # the joint's parts (disc, puck, flange)
DOG_R0, DOG_W, DOG_H = 14.0, 10.0, 5.6
NOTCH_R0 = DOG_R0 - 1.7              # radial float of the joint
JG = 0.30                            # axial gap at each of the three faces of the joint (0.9 of float in all)
PUCK_T, FLANGE_T = 6.0, 6.0
FLOOR = 10.0                         # cover floor with the bearing bore
DISC_MIN = 5.0                       # least disc thickness
R_PKT = 27.0                         # pocket in the cover round the joint
EAR_T = 2.4                          # cover thickness under the ear screw's head
EAR_R = 8.0                          # lobe radius round an ear hole
HEAD_D = 9.0                         # access hole for the ear screw's head
BOLT_R, BOLT_N = 29.5, 3             # M3 x 8 through the plate into the cover (inserts); D55: 3, a plate with the older 6 holes fits too
BOLT_A0 = 0.0
R_BODY = 37.5                        # cover body
PIN_Y = (18.5, 23.0, 27.5)           # filament shear pins, world y
PIN_A = (0.0, 60.0, 120.0)
PIN_D = 2.2                          # hole for the 1.75 mm filament
HUB_R = 16.8
STUB_R, STUB_Y = 13.0, 26.5          # main gear's bearing stub on the plate
THRUST = 1.5                         # raised rings on the plate the gears run against
HEAD_CB = fits.M3_HEAD_D + 0.2       # 6.3 counterbore
LINING = 1.6
HUB_AIR = 0.4                        # over a raised hub of the wheel
RIM_SEAT = 1.6                       # the cover lies on at least that much of the gearbox's edge all round (the edge is about 2.4 wide)
PIN_L = 40.0                         # pieces of filament: 3 stick out on each side of the pinion's hub, enough for pliers


def cfg(P):
    m = dict(getattr(P, "MOTOR", {}) or {})
    if not m:
        raise ValueError("params MOTOR is missing (GRAPPSTAR_BUILD=D51)")
    # disc top above the rim: over the ends of the crank pin and the centre pin and over the raised hub, never below 2.0,
    # never a disc thinner than DISC_MIN
    top = max(2.0, DISC_MIN - m["wheel_below_rim"], -m["pin_below_rim"] + 0.6)
    if m.get("hub_h", 0.0) > 0.0:
        top = max(top, -m["wheel_below_rim"] + m["hub_h"] + HUB_AIR + 0.6)
    if m.get("crank"):
        top = max(top, -m["crank_below_rim"] + 0.6)
    m["z_wheel"] = -float(m["wheel_below_rim"])
    m["z_disc"] = round(top, 2)
    m["z_puck"] = m["z_disc"] + JG
    m["z_fl"] = m["z_puck"] + PUCK_T + JG
    m["z_roof"] = m["z_fl"] + FLANGE_T + JG + float(m.get("cover_extra", 0.0))
    m["z_front"] = m["z_roof"] + FLOOR
    a = math.radians(AXIS_DEG)
    m["xp"], m["zp"] = CD * math.cos(a), CD * math.sin(a)
    m["y_rim"] = PLATE_Y[0] - m["z_front"]
    m["phi"] = -float(m["can_dir_deg"]) + float(m.get("turn_deg", 0.0))      # turns the motor so that its can points to world -x (the rear)
    m["ears_m"] = [tuple(map(float, e)) for e in m["ears"]]
    return m


def M_motor(P):
    """M frame -> world."""
    m = cfg(P)
    B = np.eye(4)
    B[:3, 0], B[:3, 1], B[:3, 2] = (-1, 0, 0), (0, 0, 1), (0, 1, 0)
    return tf.mul(tf.T(m["xp"], m["y_rim"], m["zp"]), B, tf.Rz(m["phi"]))


def M_shaft(P):
    """S frame -> world."""
    m = cfg(P)
    return tf.mul(tf.T(m["xp"], 0.0, m["zp"]), tf.Rx(-90))


def s_of(m, z):
    """M frame z -> S frame z (= world y)."""
    return m["y_rim"] + z


# ------------------------------------------------------------------------------------------------ small cutters
def ins_cut(depth=9.0):
    """Heat-set insert hole with room for a longer screw: mouth at z = 0, going -z (M3 x 8, 10 or 12 all fit)."""
    return cyl(fits.M3_INSERT_D / 2, 6.0, z=-6.0, seg=32) + cyl(1.75, depth, z=-depth, seg=24) + \
        cyl(fits.M3_INSERT_D / 2, 0.6, z=-0.6, r2=fits.M3_INSERT_D / 2 + 0.4, seg=32) + cyl(fits.M3_INSERT_D / 2 + 0.4, 1.0, z=-0.001, seg=32)


def scr_cut(under, depth=40.0, up=20.0):
    """M3 screw hole: head seat at z = 0 (counterbore going +z), clearance hole going -z `under` + depth."""
    return cyl(fits.M3_CLEAR_D / 2, under + depth, z=-under - depth, seg=32) + cyl(HEAD_CB / 2, up, z=0.0, seg=40) + \
        cyl(fits.M3_CLEAR_D / 2, 0.4, z=-0.01, seg=32)


def bridged_step(r_big, r_small, layer=fits.LAYER):
    """For a big hole that prints below a small one: the first layer of the ceiling is a slot across the big hole, the
    second a square, so the printer only makes short straight bridges and nothing starts in the air. Cutter.
    Local z: the big hole is at z > 0, the small one at z < 0."""
    a = cyl(r_big, layer + 0.02, z=-layer) ^ box(-50, 50, -r_small, r_small, -layer, 0.02)
    b = box(-r_small, r_small, -r_small, r_small, -2 * layer, 0.01)
    return a + b


def _sector_bar(r0, r1, w, z0, z1, deg):
    b = box(r0, r1, -w / 2, w / 2, z0, z1)
    return prim.place(b, tf.Rz(deg))


def _round_dog(deg, z0, z1):
    """A dog: 10 wide from r 14 to the rim r 24, its corners rounded 1 mm, 0.6 chamfer at the tip."""
    ring = Point(0, 0).buffer(R_J, 96)
    d = sbox(DOG_R0, -DOG_W / 2, R_J + 5, DOG_W / 2).intersection(ring).buffer(-1.0).buffer(1.0, 12)
    body = prim.extrude(prim.shapely_cs(d), z1 - z0 - 0.6, z=z0)
    for k, e in enumerate((0.15, 0.3, 0.45, 0.6)):
        body = body + prim.extrude(prim.shapely_cs(d.buffer(-e)), 0.16, z=z1 - 0.6 + 0.15 * k - 0.01)
    return prim.place(body, tf.Rz(deg))


def _notch(deg, z0, z1):
    """The slot for a dog: 0.25 clearance a side, runs out through the rim, inner corners rounded."""
    w = DOG_W + 2 * fits.RUN
    s = sbox(NOTCH_R0, -w / 2, R_J + 10, w / 2).buffer(-1.0).buffer(1.0, 12)
    return prim.place(prim.extrude(prim.shapely_cs(s), z1 - z0, z=z0), tf.Rz(deg))


# ------------------------------------------------------------------------------------------------ the two parts that follow the motor (M frame)
SCREW_R, SCREW_A = 18.5, (45.0, 135.0, 225.0, 315.0)      # M3 x 8 into the nylon, from the crank pin's direction
UNDER = 2.5                                              # plastic under those heads: 5.5 mm of screw in the nylon


def disc_solid(P):
    """Drive disc, crank pin direction = +x (it turns with the wheel). Prints on its wheel face, dogs up, no support."""
    m = cfg(P)
    z0, z1 = m["z_wheel"], m["z_disc"]
    d = cyl(R_J, z1 - z0, z=z0) - prim.chamfer_ring(R_J + 0.01, 0.6, 0.6, z=z0, top=False)
    d = d + _round_dog(90.0, z1 - 0.01, z1 + DOG_H) + _round_dog(270.0, z1 - 0.01, z1 + DOG_H)
    d = d - cyl(m["pin_d"] / 2 + fits.RUN, 60.0, z=z0 - 1.0)                      # turns on (or with) the wheel's own pin
    if m.get("hub_h", 0.0) > 0.0:                                                 # a raised hub round the pin, if there is one
        r, h = m["hub_d"] / 2 + 0.5, m["hub_h"] + HUB_AIR
        d = d - cyl(r, h, z=z0 - 0.01) - cyl(r, r - m["pin_d"] / 2, z=z0 + h - 0.02, r2=m["pin_d"] / 2)
    if m.get("crank"):
        w = m["crank_d"] + 2 * fits.STEEL
        s = Point(m["crank_r"] - 1.5, 0).buffer(w / 2, 32).union(Point(m["crank_r"] + 1.5, 0).buffer(w / 2, 32)).convex_hull
        d = d - prim.extrude(prim.shapely_cs(s), 60.0, z=z0 - 1.0)
    for a in SCREW_A:
        d = d - prim.place(scr_cut(UNDER), tf.mul(tf.Rz(a), tf.T(SCREW_R, 0, z0 + UNDER)))
    return d


def cover_outline(P, grow=0.0):
    m = cfg(P)
    s = [Point(0, 0).buffer(R_BODY, 128), Point(m["rim_dx"], m["rim_dy"]).buffer(m["rim_d"] / 2, 128)]      # it covers the whole edge of the gearbox
    for (x, y, _d) in m["ears_m"]:
        r = math.hypot(x, y)
        s.append(unary_union([Point(x, y).buffer(EAR_R, 48), Point(0, 0).buffer(2 * EAR_R / 2)]).convex_hull)
    return unary_union(s).buffer(4.0, 24).buffer(-4.0 + grow, 24)


def cover_solid(P):
    """Printed gearbox cover (M frame). Rim face at z 0, front face (on the motor plate) at z_front. Prints front face down:
    the bore, the pocket and the screw holes are all vertical, nothing overhangs."""
    m = cfg(P)
    zf = m["z_front"]
    c = prim.extrude(prim.shapely_cs(cover_outline(P)), zf)
    c = c - cyl(R_PKT, m["z_roof"] + 1.0, z=-1.0)
    c = c - cyl(SHAFT_D / 2 + fits.RUN, 60.0, z=-1.0) - cyl(SHAFT_D / 2 + fits.RUN + 1.2, 1.2, z=m["z_roof"] - 0.01, r2=SHAFT_D / 2 + fits.RUN)
    c = c - cyl(SHAFT_D / 2 + fits.RUN, 1.0, z=zf - 0.99, r2=SHAFT_D / 2 + fits.RUN + 1.0)
    for (x, y, d) in m["ears_m"]:
        if m["ears_fixed"] == "from below":                # M3 x 8 from the gearbox's side through its ear into the plastic
            c = c - cyl(fits.M3_TAP_D / 2, 9.0, x=x, y=y, z=-1.0, seg=24) - cyl(1.9, 0.6, x=x, y=y, z=-0.01, r2=fits.M3_TAP_D / 2, seg=24)
            continue
        q = 0.5 * (fits.M3_CLEAR_D + 0.4 if m["ears_fixed"] == "m3" else d + 1.3)       # ear screws: from the front, down a deep hole
        c = c - cyl(q, 10.0, x=x, y=y, z=-1.0, seg=40) - cyl(HEAD_D / 2, zf, x=x, y=y, z=EAR_T, seg=48)
        c = c - bridged_step(HEAD_D / 2, q).translate((x, y, EAR_T))
    Mi = tf.mul(tf.inv(M_motor(P)))
    for (x, z) in bolt_xz(P):                              # inserts for the plate's screws, on the front face
        p = tf.apply(Mi, np.array([[x, PLATE_Y[0], z]]))[0]
        c = c - ins_cut(FLOOR - 1.2).translate((p[0], p[1], zf))
    return c


def bolt_xz(P):
    """World (x, z) of the cover's plate screws: fixed on the plate, whatever the motor's own numbers are."""
    m = cfg(P)
    return [(m["xp"] + BOLT_R * math.cos(math.radians(BOLT_A0 + 360.0 / BOLT_N * k)),
             m["zp"] + BOLT_R * math.sin(math.radians(BOLT_A0 + 360.0 / BOLT_N * k))) for k in range(BOLT_N)]


# ------------------------------------------------------------------------------------------------ the parts that do not (S frame)
def puck_solid(P):
    """The floating puck: slots (for the disc's dogs) at 90 and 270 deg, dogs (for the shaft's slots) at 0 and 180."""
    m = cfg(P)
    z0 = s_of(m, m["z_puck"])
    p = cyl(R_J, PUCK_T, z=z0) - prim.chamfer_ring(R_J + 0.01, 0.6, 0.6, z=z0, top=False)
    p = p + _round_dog(0.0, z0 + PUCK_T - 0.01, z0 + PUCK_T + DOG_H) + _round_dog(180.0, z0 + PUCK_T - 0.01, z0 + PUCK_T + DOG_H)
    return p - _notch(90.0, z0 - 1, z0 + PUCK_T + 1) - _notch(270.0, z0 - 1, z0 + PUCK_T + 1)


def shaft_solid(P):
    """Flange with two slots, d20 shaft up through the cover and the plate. Prints on its flange, shaft up, no support."""
    m = cfg(P)
    z0 = s_of(m, m["z_fl"])
    r = SHAFT_D / 2
    s = cyl(R_J, FLANGE_T, z=z0) - prim.chamfer_ring(R_J + 0.01, 0.6, 0.6, z=z0, top=False)
    s = s - _notch(0.0, z0 - 1, z0 + FLANGE_T + 1) - _notch(180.0, z0 - 1, z0 + FLANGE_T + 1)
    s = s + cyl(r, HUB_Y1 + 0.5 - z0, z=z0) - prim.chamfer_ring(r + 0.01, 1.0, 1.0, z=HUB_Y1 + 0.5, top=True)
    s = s + cyl(r + 0.9, 1.0, z=z0 + FLANGE_T - 0.05, r2=r - 0.1)                 # a small foot at the flange
    return s - pin_cutters()


def pin_cutters(d=PIN_D, r=60.0):
    return prim.union([prim.place(cyl(d / 2, 2 * r, z=-r, seg=24), tf.mul(tf.T(0, 0, y), tf.Rz(a), tf.Ry(90)))
                       for y, a in zip(PIN_Y, PIN_A)])


def pinion_solid(P=None):
    """Pinion 16T m2.5 with its hub, round bore on the shaft, three cross holes for the filament. Prints gear down."""
    g = gears.spur_gear(MOD, Z1, GEAR_Y[1] - GEAR_Y[0]).translate((0, 0, GEAR_Y[0]))
    g = gears.bed_relief(g, prim.shapely_cs(gears.spur_profile(MOD, Z1)), GEAR_Y[0])
    g = g + cyl(HUB_R, HUB_Y1 - GEAR_Y[1] + 0.01, z=GEAR_Y[1] - 0.01) - prim.chamfer_ring(HUB_R + 0.01, 0.8, 0.8, z=HUB_Y1, top=True)
    g = g - cyl(SHAFT_D / 2 + fits.SLIDE, 60, z=-10) - cyl(SHAFT_D / 2 + fits.SLIDE + 0.8, 0.8, z=GEAR_Y[0] - 0.01, r2=SHAFT_D / 2 + fits.SLIDE)
    g = g - pin_cutters()
    for y, a in zip(PIN_Y, PIN_A):                       # funnels: the filament finds its hole
        for s_ in (0.0, 180.0):
            g = g - prim.place(cyl(PIN_D / 2, 1.2, z=HUB_R - 1.2, r2=PIN_D / 2 + 1.0, seg=32),
                               tf.mul(tf.T(0, 0, y), tf.Rz(a + s_), tf.Ry(90)))
    return g


def pins_solid(n=2):
    """The pieces of 1.75 mm filament in the holes nearest the gear."""
    return prim.union([prim.place(cyl(0.875, PIN_L, z=-PIN_L / 2, seg=24), tf.mul(tf.T(0, 0, y), tf.Rz(a), tf.Ry(90)))
                       for y, a in list(zip(PIN_Y, PIN_A))[:n]])


# ------------------------------------------------------------------------------------------------ the motor plate (world)
FOOT_X = (-114.0, -48.5)
FOOT_Y1 = 37.0
FOOT_T = 6.0
RIB_T = 8.0
FOOT_SCREWS = [(-97.0, 13.0), (-97.0, 29.0), (-63.0, 13.0), (-63.0, 29.0)]


def plate_outline(P):
    m = cfg(P)
    dz = float(P.LAYOUT["deck_top_z"])
    xp, zp = m["xp"], m["zp"]
    # the lower right edge stays on the Jetson's left (x -45): a 45 deg flank from the gearbox ring down to the foot
    q = 0.7071 * (R_BODY + 2.0)
    a = unary_union([sbox(FOOT_X[0], dz, FOOT_X[1], zp - 30.0), sbox(FOOT_X[0], dz, FOOT_X[0] + 4.0, zp + 25.0),
                     Point(xp, zp).buffer(R_BODY + 2.0, 96), Polygon([(FOOT_X[1], zp - 60.0), (xp + q, zp - q), (xp, zp)])])
    a = a.union(sbox(FOOT_X[0], zp - 30.0, xp, zp + 25.0).intersection(unary_union([sbox(FOOT_X[0], dz, FOOT_X[0] + 4.0, zp + 25.0), Point(xp, zp).buffer(R_BODY + 2.0, 96)]).convex_hull))
    b = unary_union([Point(xp, zp).buffer(R_BODY + 2.0, 96), Point(0, 0).buffer(24.0, 96)]).convex_hull
    p = unary_union([a, b]).buffer(-10.0, 32).buffer(10.0, 32).buffer(12.0, 32).buffer(-12.0, 32)
    return unary_union([p, sbox(FOOT_X[0], dz, FOOT_X[1], dz + 20.0)]).intersection(sbox(-300, dz, 300, 300))


def plate_solid(P):
    """Motor plate (PLA, one print lying on its back face): the plate, the deck foot and the two ribs that stand forward,
    the d26 stub the main gear turns on, the front bearing of the motor shaft, three screw holes for the cover."""
    m = cfg(P)
    dz = float(P.LAYOUT["deck_top_z"])
    y0, y1 = PLATE_Y
    toY = tf.mul(tf.T(0, y1, 0), tf.Rx(90))                       # local (x, y, z) -> world (x, y1 - z, y)

    def ext(poly, ya, yb):
        return prim.place(prim.extrude(prim.shapely_cs(poly), yb - ya, z=-yb), tf.Rx(90))
    s = [ext(plate_outline(P), y0, y1)]
    s.append(box(FOOT_X[0], FOOT_X[1], y1 - 0.01, FOOT_Y1, dz, dz + FOOT_T))
    # left rib: full depth at the deck, tapering to 12 at the top; right rib: a 45 deg gusset beside the Jetson tray
    ztop = m["zp"] + 20.0
    rib = Polygon([(y1 - 1.0, dz), (FOOT_Y1, dz), (FOOT_Y1, dz + 40.0), (12.0, ztop), (y1 - 1.0, ztop)])
    s.append(prim.place(prim.extrude(prim.shapely_cs(rib), RIB_T, z=FOOT_X[0]), _yz_to_world()))
    gus = Polygon([(y1 - 1.0, dz), (FOOT_Y1, dz), (FOOT_Y1, dz + 8.0), (6.0, dz + 40.0), (y1 - 1.0, dz + 40.0)])
    s.append(prim.place(prim.extrude(prim.shapely_cs(gus), RIB_T, z=FOOT_X[1] - RIB_T), _yz_to_world()))
    # 5 mm fillet along the foot's root on the inside (between the ribs)
    s.append(prim.place(prim.extrude(prim.shapely_cs(Polygon([(y1 - 0.5, dz + FOOT_T - 0.5), (y1 + 5.0, dz + FOOT_T - 0.5), (y1 - 0.5, dz + FOOT_T + 5.0)])),
                                     FOOT_X[1] - FOOT_X[0] - 2.0, z=FOOT_X[0] + 1.0), _yz_to_world()))
    # the stub and the two thrust rings
    s.append(prim.cylY(STUB_R, y1 - 0.01, STUB_Y))
    s.append(prim.cylY(20.0, y1 - 0.01, y1 + THRUST))
    s.append(prim.cylY(16.0, y1 - 0.01, y1 + THRUST, x=m["xp"], z=m["zp"]))
    b = prim.union(s)
    b = b - prim.place(prim.chamfer_ring(STUB_R + 0.01, 1.2, 1.2, z=STUB_Y, top=True), tf.Rx(-90))
    # front bearing of the motor shaft
    Ms = M_shaft(P)
    b = b - prim.place(cyl(SHAFT_D / 2 + fits.RUN, 60.0, z=-30.0) + cyl(SHAFT_D / 2 + fits.RUN + 1.0, 1.01, z=y0 - 0.01, r2=SHAFT_D / 2 + fits.RUN), Ms)
    for (x, z) in bolt_xz(P):                                       # M3 x 8 from the front into the cover: 3 mm under the head
        b = b - prim.place(scr_cut(3.0), tf.mul(tf.T(x, y0 + 3.0, z), tf.Rx(-90)))
    for (x, y) in FOOT_SCREWS:
        b = b - scr_cut(3.0).translate((x, y, dz + 3.0))
    return b


def _yz_to_world():
    """Local (x, y, z) -> world (y, z, x): a (y, z) profile extruded along world x."""
    M = np.zeros((4, 4))
    M[1, 0] = M[2, 1] = M[0, 2] = M[3, 3] = 1.0
    return M


DECK_SCREWS = (FOOT_SCREWS[0], FOOT_SCREWS[3])       # two of the four holes are enough on the deck (all four: on a board)


def deck_holes(P):
    return [tuple(map(float, q)) for q in DECK_SCREWS]


def deck_extra(P):
    """A low ridge on the deck along the left end of the plate's foot, WORLD; the one along its right end belongs to the
    Jetson's rim (winch.deck_extra). Between the two the motor unit slides in from the right side of the machine."""
    dz = float(P.LAYOUT["deck_top_z"])
    g, h = 0.4, 3.0
    r = box(FOOT_X[0] - g - 5.0, FOOT_X[0] - g, PLATE_Y[0] - 14.0, 14.0, dz - 0.01, dz + h)
    lead = prim.place(box(0.0, 9.0, -9.0, 9.0, -1.0, h + 1.0), tf.mul(tf.T(FOOT_X[0] - g + 0.01, PLATE_Y[0] - 14.0 + 0.0, dz), tf.Rz(-150.0)))
    return dict(add=[r - lead])


# ------------------------------------------------------------------------------------------------ the bought motor (pictures only)
def gearbox_solid(P):
    m = cfg(P)
    t = m["box_depth"]
    rx, ry, rr = m["rim_dx"], m["rim_dy"], m["rim_d"] / 2
    g = cyl(rr, t, x=rx, y=ry, z=-t) - cyl(rr - 2.4, t - 3.0 + 1.0, x=rx, y=ry, z=-t + 3.0)
    for (x, y, d) in m["ears_m"]:
        a = math.atan2(y - ry, x - rx)
        lug = unary_union([Point(x, y).buffer(4.5, 32), Point(rx + (rr - 3) * math.cos(a), ry + (rr - 3) * math.sin(a)).buffer(4.5, 32)]).convex_hull
        lug = lug.difference(Point(rx, ry).buffer(rr - 1.0, 96))
        g = g + prim.extrude(prim.shapely_cs(lug), 6.0, z=-6.0) - cyl(d / 2, 20, x=x, y=y, z=-10, seg=24)
    # motor can along its own axis
    a = math.radians(m["can_dir_deg"])
    u = np.array([math.cos(a), math.sin(a)]); nrm = np.array([-u[1], u[0]])
    p0 = nrm * m["can_offset"]
    zc = m["z_wheel"] - 6.0
    r = m["can_d"] / 2
    T = tf.mul(tf.T(p0[0], p0[1], min(zc, -r - 0.5)), tf.Rz(m["can_dir_deg"]), tf.Ry(90))
    g = g + (prim.place(cyl(r, m["can_len"], z=rr - 4.0) + cyl(r - 4.0, rr, z=0.0), T) - cyl(rr - 2.4, t, x=rx, y=ry, z=-t + 3.0))
    return g


def wheel_solid(P):
    """The white wheel with its crank pin, crank direction = +x (turns with the disc)."""
    m = cfg(P)
    z = m["z_wheel"]
    w = cyl(m["wheel_d"] / 2, 12.0, z=z - 12.0) - cyl(m["pin_d"] / 2 + 0.05, 40, z=z - 20)
    if m.get("hub_h", 0.0) > 0.0:
        w = w + (cyl(m["hub_d"] / 2, m["hub_h"] + 1.0, z=z - 1.0) - cyl(m["pin_d"] / 2 + 0.05, 40, z=z - 20))
    if m.get("crank"):
        h = -m["crank_below_rim"] - z
        w = w + cyl(m["crank_d"] / 2, h + 4.0, x=m["crank_r"], z=z - 4.0, seg=32)
    return w


def pin_solid(P):
    m = cfg(P)
    return cyl(m["pin_d"] / 2, 16.0 - m["pin_below_rim"] - m["z_wheel"], z=m["z_wheel"] - 16.0 + 0.0, seg=48)


def screws_solid(P):
    m = cfg(P)
    s = [prim.place(cyl(1.5, 8.0, z=-8.0, seg=24) + cyl(2.75, 3.0, seg=32), tf.mul(tf.Rz(a), tf.T(SCREW_R, 0, m["z_wheel"] + UNDER))) for a in SCREW_A]
    return prim.union(s)


# ------------------------------------------------------------------------------------------------ module contract
def _bed(s, R=None, rz=0.0):
    import launch as LA
    return LA.bed(s, tf.I4 if R is None else R, rz)


def parts(P):
    m = cfg(P)
    MM, MS = M_motor(P), M_shaft(P)
    out = []
    cv = cover_solid(P)
    out.append(Part("motor_cover", cv, "PPA-CF", place=MM, print_tf=_bed(cv, tf.Rx(180)), color="#ff7a1a", infill=1.0,
                    notes="Printed gearbox cover and motor mount: on the gearbox's own ear screws, three inserts on the front for the "
                          "motor plate, plain bearing d20.5 for the shaft. FOLLOWS THE MOTOR: reprint when it is measured"))
    di = disc_solid(P)
    out.append(Part("motor_disc", di, "PPA-CF", joint="motor_wheel", print_tf=_bed(di), color="#2f6fd0", infill=1.0,
                    notes="Drive disc on the white wheel: slot for the wheel's crank pin, 4 x M3 x 8 into the nylon, two dogs. "
                          "FOLLOWS THE MOTOR: reprint when it is measured"))
    pu = puck_solid(P)
    out.append(Part("motor_puck", pu, "PPA-CF", joint="motor_pinion", print_tf=_bed(pu), color="#e0b040", infill=1.0,
                    notes="Floating joint: loose between disc and shaft, takes up to 1.5 mm of offset"))
    sh = shaft_solid(P)
    out.append(Part("motor_shaft", sh, "PPA-CF", joint="motor_pinion", print_tf=_bed(sh), color="#3a3f45", infill=1.0,
                    notes="Shaft d20 with its flange; prints on the flange"))
    pi = pinion_solid(P)
    out.append(Part("motor_pinion", pi, "PPA-CF", joint="motor_pinion", print_tf=_bed(pi), color="#d97a00", infill=1.0,
                    notes=f"Pinion {Z1}T m{MOD:g}, prints gear down; held by the filament pins"))
    out.append(Part("motor_shear_pins", pins_solid(int(m["shear_pins"])), "bought", joint="motor_pinion", color="#ff3030",
                    bought_ref=f"1.75 mm PLA filament, pieces {PIN_L:.0f} long (off any spool)",
                    notes=f"Overload fuse: {m['shear_pins']} pieces of filament, about {m['shear_pin_nm']:g} N m each"))
    pl = plate_solid(P)
    out.append(Part("motor_plate", pl, "PLA", print_tf=_bed(pl, tf.Rx(90)), color="#aab4be", infill=1.0,
                    notes="Motor plate with its deck foot, ribs and the main gear's d26 stub, one print on its back face, no support"))
    out.append(Part("motor_gearbox", gearbox_solid(P), "bought", place=MM, color="#8f979e",
                    bought_ref="12 V wiper motor (in hand), gearbox open, linkage out", notes="Drawn from photos (params MOTOR)"))
    out.append(Part("motor_wheel_pin", pin_solid(P), "bought", place=MM, color="#c0c6cc", bought_ref="(part of the wiper motor)"))
    out.append(Part("motor_white_wheel", wheel_solid(P), "bought", joint="motor_wheel", color="#f2f2ee", bought_ref="(part of the wiper motor)"))
    out.append(Part("motor_disc_screws", screws_solid(P), "bought", joint="motor_wheel", color="#707880", bought_ref="(the disc's four screws, drawn)",
                    notes="Into the white wheel (pilot holes 2.5 mm, 6 deep)"))
    from . import hardware
    return hardware.dress(P, out)


def joints(P):
    m = cfg(P)
    MM = M_motor(P)
    return [Joint("motor_wheel", None, "rev", tuple(MM[:3, 3]), (0, 0, 1), base=_rot4(MM)),
            Joint("motor_pinion", None, "rev", (m["xp"], 0.0, m["zp"]), (0, 0, 1), base=tf.Rx(-90))]


def _rot4(M):
    R = np.eye(4)
    R[:3, :3] = M[:3, :3]
    return R


_PH = {}


def phases(P):
    """Joint offsets at main shaft angle 0: the pinion's teeth in the 44T gear's gaps; the wheel follows the pinion (the
    disc's dogs in the puck's slots)."""
    key = (id(P), float(P.MOTOR["can_dir_deg"]), float(P.MOTOR.get("turn_deg", 0.0)))
    if key in _PH:
        return _PH[key]
    import winch as WI
    import drum as DR
    m = cfg(P)
    g = DR.G(P)
    gear = prim.place(DR.coupler(g, P), tf.mul(tf.T(*g["main_origin"]), tf.Rx(-90)))
    gear = gear ^ box(-80, 80, GEAR_Y[0] - 0.5, GEAR_Y[1] + 0.5, -80, 80)
    pin = pinion_solid(P) ^ cyl(40, GEAR_Y[1] - GEAR_Y[0] + 1, z=GEAR_Y[0] - 0.5)
    ph = WI._scan(gear, pin, lambda a: tf.mul(tf.T(m["xp"], 0, m["zp"]), tf.Rx(-90), tf.Rz(a)), 360.0 / Z1)
    # the wheel frame's angle for a pinion angle: world direction of S +x at th (Rx(-90) Rz(th)) against M's axes
    d = tf.Rx(-90)[:3, :3] @ np.array([1.0, 0, 0])
    mm = M_motor(P)[:3, :3].T @ d
    _PH[key] = dict(p=ph, w=math.degrees(math.atan2(mm[1], mm[0])))
    return _PH[key]


def kin(P, S):
    import drum as DR
    ph = phases(P)
    w = S.get("wiper_deg")
    w = float(DR.kin(P, S).get("drum_main", 0.0)) if w is None else float(w)
    th = -RATIO * w + ph["p"]
    return {"motor_pinion": th, "motor_wheel": th + ph["w"]}


def allowed(P):
    return [
        Allow("motor_disc_screws", "motor_white_wheel", "screws cut into the nylon"),
        Allow("motor_wheel_pin", "motor_gearbox", "the wheel's pin in its own gearbox"),
    ]


def clearances(P):
    # round parts turning in round holes (disc, shaft, puck in the cover and the plate) are measured in checks(): the gap
    # does not change with the angle, so the audit need not measure it at every one of its thousands of angles
    return [Clearance("motor_pinion", "motor_plate", 0.4, "pinion on its thrust ring"),
            Clearance("motor_gearbox", "base_jetson*", 5.0, "motor over the Jetson")]


def _gap_checks(P):
    """Smallest gaps of the turning pairs at a few angles."""
    import drum as DR
    js = {j.name: j for j in joints(P)}
    W = {}
    f = []
    for w in (0.0, 7.0, 13.0):
        v = kin(P, {"wiper_deg": w})
        for p in parts(P):
            W[p.name] = prim.place(p.solid, p.place if p.joint is None else js[p.joint].local(v[p.joint]) @ p.place)
        g = DR.G(P)
        W["drum_coupler"] = prim.place(DR.coupler(g, P), tf.mul(tf.T(*g["main_origin"]), tf.Rx(-90), tf.Rz(w)))
        for a, b, need in (("motor_disc", "motor_cover", 1.0), ("motor_shaft", "motor_cover", 0.2), ("motor_shaft", "motor_plate", 0.2),
                           ("motor_puck", "motor_disc", 0.15), ("motor_puck", "motor_shaft", 0.15), ("motor_puck", "motor_cover", 1.0),
                           ("drum_coupler", "motor_plate", 0.2)):
            d = W[a].min_gap(W[b], 3.0)
            if d < need:
                f.append(f"{a} / {b}: {d:.2f} mm at {w:g} deg, need {need:g}")
    return f


def meshes(P):
    f = GEAR_Y[1] - GEAR_Y[0]
    T = tf.T(0, 0, GEAR_Y[0])
    return [Mesh("motor_pinion", "drum_coupler", MOD, Z1, Z2, face_a=f, face_b=f, frame_a=T, frame_b=T,
                 why="D53: motor pinion 16T to the main gear 44T")]


def audit_states(P):
    out = []
    for w in np.arange(0.0, 2 * 360.0 / Z2, 0.4):
        out.append(dict(phase="motor_mesh", wiper_deg=float(w)))
    for w in np.arange(0.0, 131.0, 7.3):                       # the joint once round
        out.append(dict(phase="motor_turn", wiper_deg=float(w)))
    return out


def grounded(P):
    return ["motor_plate", "motor_cover", "motor_gearbox", "motor_wheel_pin"]


def loose(P):
    """Parts held with play on purpose (the audit counts them as touching up to this gap)."""
    return [("motor_puck", "motor_disc", 0.45, "floating ring between the disc's and the shaft's dogs"),
            ("motor_puck", "motor_shaft", 0.45, "floating ring between the disc's and the shaft's dogs"),
            ("motor_shear_pins", "motor_pinion", 0.3, "filament in its hole")]


WHEEL_EDGE = 3.5                     # teeth (about 2.5) and 1 mm of nylon outside the disc's screws


def limits(P):
    """Every size of the motor that can make the printed parts impossible: dicts with name, have, need (mm), spare (mm, below 0: impossible) and what
    it means in plain words. The printed joint (disc, ring, shaft foot: d 48) and the motor plate are the same for every motor, so these are real walls."""
    m = cfg(P)
    off = math.hypot(m["rim_dx"], m["rim_dy"])
    out = []

    def row(size, have, need, words, most=False):
        out.append(dict(size=size, have=round(float(have), 2), need=round(float(need), 2), most=most, spare=round(float(need - have if most else have - need), 2), words=words))
    row("rim_in_d", m["rim_in_d"], 2 * (R_J + 0.8 + off), "the opening of the gearbox: our drive disc (48 mm across) must go in")
    if not m.get("crank"):
        row("wheel_d", m["wheel_d"], 2 * (SCREW_R + 1.5 + WHEEL_EDGE), "the white wheel, across: four screws must find solid plastic inside its teeth")
    if m["wheel_d"] / 2 > R_PKT - 1.0:
        row("wheel_below_rim", m["wheel_below_rim"], 1.0, "how deep the white wheel lies under the edge: our cover must not rub on it")
    if m.get("crank"):
        w = m["crank_d"] / 2 + fits.STEEL
        row("crank_r", m["crank_r"], 6.0, "how far the second steel pin stands from the middle")
        row("crank_r", m["crank_r"], DOG_R0 + 6.0, "how far the second steel pin stands from the middle: its slot must stay inside the disc", most=True)
        row("crank_d", w, m["crank_r"] - 1.5 - m["pin_d"] / 2 - fits.RUN - 1.2, "half the second steel pin with its play: a wall must stay between the two pins", most=True)
        x, y = SCREW_R * math.cos(math.radians(45)), SCREW_R * math.sin(math.radians(45))
        gap = Point(x, y).distance(sbox(m["crank_r"] - 1.5, -0.01, m["crank_r"] + 1.5, 0.01))
        row("crank_d", w, gap - HEAD_CB / 2 - 1.0, "half the second steel pin with its play: a wall must stay to the screws of the disc", most=True)
    reach = fits.M3_TAP_D / 2 if m["ears_fixed"] == "from below" else HEAD_D / 2
    for k, (x, y, _d) in enumerate(m["ears_m"]):
        row(f"ears[{k}]", math.hypot(x, y), R_PKT + 1.6 + reach, f"screw hole {k + 1}, how far it is from the steel pin in the middle: our cover is hollow nearer to it")
    a = sorted(math.degrees(math.atan2(y, x)) % 360 for x, y, _ in m["ears_m"])
    if a:
        row("ears", max((q - p) % 360 or 360.0 for p, q in zip(a, a[1:] + a[:1])), 210.0, "the screw holes sit all on one side (widest gap in degrees): the cover would lift on the other", most=True)
    return out


def ears_free(P):
    """mm between each cover screw and the nearest insert for the plate's screws (below 0: they meet; turning the motor helps, see turn())."""
    m = cfg(P)
    Mi = tf.inv(M_motor(P))
    b = [tf.apply(Mi, np.array([[x, 0.0, z]]))[0] for x, z in bolt_xz(P)]
    return min(math.hypot(p[0] - ex, p[1] - ey) - (HEAD_D / 2 + fits.M3_INSERT_D / 2 + 1.2) for p in b for ex, ey, _ in m["ears_m"])


def turn(P, spare=0.8, most=60):
    """The smallest turn of the motor (whole degrees) that keeps its cover screws clear of the plate's screws. The plate is printed already and stays. None: there is none."""
    old = dict(P.MOTOR)
    try:
        for a in sorted(range(-most, most + 1), key=lambda q: (abs(q), -q)):
            P.MOTOR = dict(old, turn_deg=float(a))
            if ears_free(P) >= spare:
                return float(a)
    finally:
        P.MOTOR = old
    return None


def must_fit(P):
    """Stops everything before a print file is written when the motor can not take our parts. (tools/print_sets.py and tools/stages.py call it)"""
    f = checks(P)
    if f:
        raise SystemExit("NOTHING PRINTED: this motor does not fit.\n  " + "\n  ".join(f) + "\n(python -m tools.motor_day says it in plain words and draws it)")


def fit_checks(P):
    """Do cover and disc suit this gearbox? (These numbers change with the measured motor.)"""
    m = cfg(P)
    f = []
    off, ri, ro = math.hypot(m["rim_dx"], m["rim_dy"]), m["rim_in_d"] / 2, m["rim_d"] / 2
    if ri - off < R_J + 0.8:
        f.append(f"the disc (d {2 * R_J:.0f}) does not pass the gearbox opening: d {2 * ri:.1f}, {off:.1f} off the wheel's middle")
    # the cover on the gearbox's edge, all round (without the ears): from the bigger of pocket and opening to the smaller of the two outsides
    o = cover_outline(P)
    ring = Point(m["rim_dx"], m["rim_dy"]).buffer(ro, 256).difference(Point(m["rim_dx"], m["rim_dy"]).buffer(ri, 256))
    seat = ring.intersection(o).difference(Point(0, 0).buffer(R_PKT, 128))
    want = min(RIM_SEAT, ro - ri - 0.05)
    for a in range(0, 360, 5):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        ray = Polygon([(m["rim_dx"], m["rim_dy"]), (m["rim_dx"] + 60 * d[0] - 0.05 * d[1], m["rim_dy"] + 60 * d[1] + 0.05 * d[0]),
                       (m["rim_dx"] + 60 * d[0] + 0.05 * d[1], m["rim_dy"] + 60 * d[1] - 0.05 * d[0])])
        g = seat.intersection(ray)
        w = 0.0 if g.is_empty else max(math.hypot(x - m["rim_dx"], y - m["rim_dy"]) for x, y in _pts(g)) - min(math.hypot(x - m["rim_dx"], y - m["rim_dy"]) for x, y in _pts(g))
        if w < want:
            f.append(f"the cover lies on only {w:.1f} mm of the gearbox's edge at {a} deg (need {want:.1f})")
            break
    if m.get("hub_h", 0.0) > 0.0:
        r = m["hub_d"] / 2 + 0.5
        if r > SCREW_R - HEAD_CB / 2 - 0.4:
            f.append(f"the wheel's raised middle (d {m['hub_d']:.1f}) reaches under the disc's screws: move SCREW_R out or drop the screws")
        if r > DOG_R0 + 1.0 and m["z_disc"] - m["z_wheel"] - m["hub_h"] - HUB_AIR < 3.0:
            f.append("the disc is thinner than 3 mm over the wheel's raised middle: make it thicker (DISC_MIN)")
    if m["ears_fixed"] not in ("own", "m3", "from below"):
        f.append(f"ears_fixed {m['ears_fixed']!r} is not known")
    for r in limits(P):
        if r["spare"] < 0 and r["size"] != "rim_in_d":                                     # (that one has its own words above)
            f.append(f"{r['size']} is {r['have']:g}, {'at most' if r['most'] else 'at least'} {r['need']:g} is needed: {r['words']}")
    if ears_free(P) < 0:
        f.append("a plate screw's insert meets a screw hole of the cover: turn the motor (turn_deg, tools/motor_day.py finds it), the plate is printed already")
    return f


def _pts(g):
    return [p for q in (g.geoms if hasattr(g, "geoms") else [g]) if hasattr(q, "exterior") for p in q.exterior.coords]


def checks(P, asm=None):
    f = fit_checks(P)
    return f + (_gap_checks(P) if not f else [])


def drop(P):
    """The guessed motor end of D47 to D52 goes (the frame module skips its share, see frame.build)."""
    return ["frame_wiper_motor", "frame_wiper_shaft", "frame_motor_*", "frame_can_stay", "frame_cheek_*", "drum_coupler_hub",
            "drum_shear_pin"]


def steps(P):
    return []
