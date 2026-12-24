"""D54 launcher (D51 build): the same mechanism as before (sprag drive gear, sector gear, rack, backstop, springs, stroke
and release unchanged) in a few plain parts that print without support and come apart with one screw size.

    launch_side_l, launch_side_r    two flat side plates standing on the deck (the rail angle is cut into them), lying flat
                                    in print; they hold the sleeve, the gear stub and both rail pieces
    launch_rail_rear                U channel with the sled's track, printed standing on its rear end; carries the winch
    launch_rail_front               the same channel, with the stop ears and the gate the springs hook onto
    launch_sled                     flat runner with the rack teeth (printed on its side edge: the teeth lie in the layers)
    launch_yoke                     pusher, spring arms and the dart's half pipe in one print, standing on its rear face
    launch_bumper_l, _r             TPU rings that stop the carriage (they replace 2 printed leaf spring frames)
    launch_gear_stub, launch_big_gear, launch_drive_gear, launch_sleeve, two spacers
    launch_key_sprag, launch_key_backstop    loose keys between the two gears and their steel bearings (D69)
    launch_pin (x 4)                spring pins, each kept in by one M3 x 8 from above
    launch_sw_home, launch_sw_seated    the same contact lever twice
    launch_safety_bar               red bar through the rear rail in front of the cocked carriage

Rail frame (u, y, w) as in launch.py: origin on the main axis at the dart plane, u along the rail (muzzle +), w up.
Carriage local: s = u - u_c_home; s = 0 is the pusher's front face (the dart's tail).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from cad.lib import Part, Joint, Allow, Clearance, prim, tf, fits, fasteners   # noqa: E402
import launch_gears as G                                                        # noqa: E402
from cad.lib import gears as GL                                                 # noqa: E402

FF = fasteners

# ------------------------------------------------------------------------------------------------ numbers
Y0W, Y1W = 22.0, 28.0            # rail wall, inner and outer |y|
PL_T = 8.0                       # side plate thickness (|y| 28..36)
YP = Y1W + PL_T
W_BOT, W_FLOOR = 30.0, 36.0      # channel: underside and top of its floor
Y_SHELF, Y_LIP = 15.0, 18.0      # shelf and lip inner edges
W_SHELF = (47.0, 53.1)           # shelf strip the sled rides on
W_LIP = (60.1, 64.1)             # lip over the sled's edges (0.5 above it)
SLED_W = (53.1, 59.6)            # sled edge thickness
SLED_Y = 21.2                    # sled half width (0.8 to the walls: a long thin print may bow half a millimetre)
U_REAR, U_SPLIT = -178.0, 35.0   # rail rear end, joint between the two rail pieces
UP = (-57.0, 121.0)              # side plate's band along the rail
WP = (29.0, 63.0)
SLEEVE_R1, SLEEVE_R0 = 15.0, 10.0    # nominal journals in the right and the left plate
STUB_FL_R, STUB_SQ = 30.0, 30.0  # gear stub: flange radius, square in the right plate
DIA = 12.0                       # side of the square locating bosses (standing on a corner)
DIA_H = 5.5
W_LOC = 47.0
DIA_U = ((-42.0, 24.0), (45.0, 106.0))           # locating bosses of the rear and the front piece: D59 as far apart as they go (they were 40 and 36
                                                 # apart and the rail rocked half a degree in them, which moved the winch gear 1 mm)
SCR_U = ((-24.0, 6.0), (62.0, 90.0))  # M3 x 8, w 50, into the rail (13 thick there), between the lugs: the lugs carry the load, the screws only hold the plate on. LEFT side: brass
                                  # inserts (that plate comes off to change the moving parts), right side: straight into the plastic
W_SCR = 50.0
FLANGE_U = (U_REAR, U_REAR + 12.0)               # winch flange at the rear end
FLANGE_W0, FLANGE_Y, FLANGE_W1 = 19.0, 50.0, 37.5   # it reaches out to |y| 50 below the yoke's lobes
WINCH_SCREWS = ((-44.7, 28.5), (44.7, 28.5))    # (y, w) inserts in the rear face: a screwdriver reaches both with the winch built
WINCH_KEYS, KEY_A, KEY_T = ((-21.0, 33.0), (21.0, 33.0)), 13.0, 9.0      # two loose square blocks between winch and rail (y, w), side, length
# two windows for the safety bar, u and w. The base stops the draw early on purpose (firmware/base/REPORT.md: at 211 to 227 mm with two or
# three springs, 171 to 198 with one): the rear window is free from 209 mm on, the front one from 169
SAFE_U, SAFE_U2, SAFE_W = (-138.0, -117.0), (-98.0, -77.0), (36.4, 46.4)
MARK_D, MARK_L = 0.6, 0.9                        # the two lines cut into the left lip (see bar_marks): depth, width
# yoke
YK_T = 15.0                      # yoke plate, s -15..0
LOBE_Y, LOBE_W0 = (38.8, 64.5), 41.0
WING_Y, WING_W = 75.0, (66.0, 84.0)
PIN_S, PIN_W, PIN_YS = -7.5, 74.0, (47.0, 65.0)  # spring pin axis (along y) and the two spring places a side
PIN_R = 4.0
WIN_Y, WIN_W = 3.3, 9.5          # half size of the window for a spring hook
TROUGH_L, TR_RI, TR_T = 125.0, 21.4, 1.8
POD_GAP = 0.6                    # the half pipe's top edges end this far under the dart's pods: the dart cannot roll
LINE_HOLE_R = 7.0
YK_SCR_S, YK_SCR_Y = (9.0, 113.0), 12.0          # 4 x M3 x 8 from under the sled
TONGUE_S, TONGUE_Y = (-15.0, -5.0), 12.0
TAB_S, TAB_Y, TAB_W = (86.0, 125.0), (23.0, 33.0), (79.5, 83.0)   # SW_HOME tab on the half pipe's right edge
# sled
SL_S = (-20.0, 244.0)
RACK_Y = (-6.5, 5.0)
LIP_L = 9.0
RAMP_S, RAMP_W = (127.0, 146.0), 63.0            # ramp in front of the half pipe (which ends at 125): from its high end to its foot; top 0.6 under the dart's belly
# stop
BUMP_L, BUMP_OD, BUMP_T, BUMP_W = 63.0, 28.0, 3.5, (39.5, 62.5)     # D63: wall 3.5 (was 4): the springs are weaker than thought, so 4 was too stiff
EAR_AHEAD = 60.0                 # the ears stand this far ahead of the yoke's drawn home place. D59: the bumper is 3 longer, because the springs press the
                                 # yoke 1 to 2 mm into it (and soft TPU gives way more overnight): too far forward the first tooth lands on a tooth
BUMP_Y = 53.0
STOP_TRAVEL = 31.0               # carriage travel into the bumpers the model allows for (30 with soft TPU, physics/d51.bumper; the rings close at 40)
EAR_Y1, EAR_W, EAR_T = 65.5, (38.5, 63.0), 8.0
# gate
GATE_T = 15.0
# switch levers
# name, side, place. Order of fitting: r (one spring: on the right, the person at the crank stands on the left), l, then m outside r on
# the same two pins
SPRING_AT = (("l", 1, 0), ("r", -1, 0), ("m", -1, 1))
HOOK_L = 12.0
SLEEVE_RING = (-47.5, -36.5, 24.0)       # rail y0, y1, radius
HAND_HEX = (47.0, 59.0, 17.0)            # rail y0, y1, across flats: the hand crank goes on here


def B(u0, u1, y0, y1, w0, w1):
    return prim.box(u0, u1, min(y0, y1), max(y0, y1), w0, w1)


def Bs(u0, u1, y0, y1, w0, w1):
    return B(u0, u1, y0, y1, w0, w1) + B(u0, u1, -y1, -y0, w0, w1)


def ext_y(poly, y0, y1):
    """(u, w) polygon extruded along y."""
    return prim.place(prim.extrude(_cs(poly), abs(y1 - y0)), tf.mul(tf.T(0, max(y0, y1), 0), tf.Rx(90)))


def ext_u(poly, u0, u1):
    """(y, w) polygon extruded along u."""
    M = np.array([[0, 0, 1, min(u0, u1)], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    return prim.place(prim.extrude(_cs(poly), abs(u1 - u0)), M)


def ext_w(poly, w0, w1):
    """(u, y) polygon extruded along w."""
    return prim.extrude(_cs(poly), w1 - w0, z=w0)


def _cs(poly):
    from shapely.geometry import Polygon
    from shapely.geometry.base import BaseGeometry
    if not isinstance(poly, BaseGeometry):
        poly = Polygon(poly)
    return prim.shapely_cs(poly)


def cyl_y(r, y0, y1, u=0.0, w=0.0, seg=None):
    return prim.cylY(r, y0, y1, x=u, z=w, seg=seg)


def bolt(kind, p, d, **kw):
    """Hole from fasteners (axis +z, mouth at z 0) with its mouth at p and its axis pointing OUT along d (unit vector
    in the rail frame)."""
    s = {"insert": FF.m3_insert, "tap": FF.m3_tap, "clear": FF.m3_clear, "bore": FF.m3_counterbore}[kind](**kw)
    return prim.place(s, tf.mul(tf.T(*p), _z_to(d)))


def _z_to(d):
    d = np.asarray(d, float)
    z = np.array([0.0, 0.0, 1.0])
    ax = np.cross(z, d)
    n = np.linalg.norm(ax)
    if n < 1e-9:
        return tf.I4 if d[2] > 0 else tf.Rx(180)
    return tf.R(ax / n, math.degrees(math.atan2(n, float(z @ d))))


def diamond(u, w, side):
    h = side / math.sqrt(2.0)
    return [(u - h, w), (u, w - h), (u + h, w), (u, w + h)]


_DJ = {}


def dart_info(P=None):
    """launch_dart_v37.json (written by launch_dartmesh.py from the dart's own files)."""
    if not _DJ:
        import json
        _DJ.update(json.load(open(os.path.join(_HERE, "launch_dart_v37.json"))))
    return _DJ


def trough_top(P):
    return L(P)["w_dart"] - 0.4 + dart_info(P)["POD"]["z0"] - POD_GAP


def L(P):
    import launch as LA
    return LA.L(P)


def lead_in(u, d):
    """Cuts 45 deg leads into the track's running faces at a rail end (d = +1: the end faces +u)."""
    c = []
    for w, s in ((W_SHELF[1], 1.0), (W_LIP[0], -1.0)):
        c.append(ext_y([(u + 0.01 * d, w - 0.8 * s), (u - 2.4 * d, w + 0.001 * s), (u + 0.01 * d, w + 0.3 * s)], -21.9, 21.9)
                 ^ (Bs(-400, 400, 14.0, 21.95, 40, 70)))
    return prim.union(c)


def channel(u0, u1, f0, f1):
    """Track cross-section along u0..u1 with a floor over f0..f1."""
    s = [Bs(u0, u1, Y0W, Y1W, W_BOT, W_LIP[1]), Bs(u0, u1, Y_SHELF, Y0W + 0.01, *W_SHELF), Bs(u0, u1, Y_LIP, Y0W + 0.01, *W_LIP),
         B(f0, f1, -Y0W - 0.01, Y0W + 0.01, W_BOT, W_FLOOR)]
    return prim.union(s)


def gear_room(n):
    """Air for the gears (0.8 round the tips, 0.8 beside the wide layer)."""
    y0, y1 = n["y_full"][0] - 1.0, n["y_full"][1] + 0.8
    return prim.union([cyl_y(n["rb"] + n["m"] + 0.8, y0, y1, n["cd"], 0.0), cyl_y(n["rd"] + n["m"] + 0.8, y0, y1),
                       cyl_y(n["rb"] + n["m"] + 0.8, -8.0, y0, n["cd"], 0.0)])


def _rail_mounts(us, dia, low):
    """Square locating bosses (added) and the screw holes (cut) on both outer faces. low: the end (+1 or -1 along u) that is down on the printer."""
    add, cut = [], []
    h = DIA / math.sqrt(2.0)
    for sg in (1, -1):
        for u in dia:
            b = ext_y(diamond(u, W_LOC, DIA), sg * (Y1W - 1.0), sg * (Y1W + DIA_H))
            ue = u + low * h                             # D67: the lowest corner climbs from the wall at 45 deg; as a level edge it was a finger 5.5 long, printed into the air
            b = b - ext_w([(ue, sg * Y1W), (ue - low * (DIA_H + 0.5), sg * (Y1W + DIA_H + 0.5)), (ue + low, sg * (Y1W + DIA_H + 0.5)), (ue + low, sg * Y1W)], W_LOC - DIA, W_LOC + DIA)
            add.append(b)
        for u in us:
            cut.append(bolt("insert", (u, sg * Y1W, W_SCR), (0, sg, 0), horizontal=True, depth=6.2) if sg > 0 else
                       bolt("tap", (u, sg * Y1W, W_SCR), (0, sg, 0), horizontal=True, depth=7.5))
    return add, cut


def key_pocket(u, y, w, d):
    """Square pocket (standing on a corner) for one of the loose key blocks, going in along d * u from the face at u."""
    h = (KEY_A + 2 * fits.SLIDE) / math.sqrt(2.0)
    e = KEY_T / 2.0 + 0.4
    return ext_u([(y - h, w), (y, w - h), (y + h, w), (y, w + h)], u - 0.01 * d, u + e * d) + _frus_u(h, 0.8, u, y, w, d)


def _frus_u(h, c, u, y, w, d):
    """45 deg lead round the pocket's mouth (h: half diagonal, c: size)."""
    g = c * math.sqrt(2.0)
    out = []
    for uu, hh in ((u - 0.01 * d, h + g), (u + c * d, h - 0.03)):
        out += [(uu, y - hh, w), (uu, y, w - hh), (uu, y + hh, w), (uu, y, w + hh)]
    return _hull(out)


def winch_key_solid(P=None):
    """Loose square block, half in the rail's rear end, half in the winch frame (the same print twice). Local: z along u."""
    a = KEY_A / 2.0
    b = prim.box(-a, a, -a, a, -KEY_T / 2, KEY_T / 2)
    e = 0.7
    return b ^ _hull([(sx * (a - (e if abs(z) == KEY_T / 2 else 0)), sy * (a - (e if abs(z) == KEY_T / 2 else 0)), z)
                      for sx in (1, -1) for sy in (1, -1) for z in (-KEY_T / 2, -KEY_T / 2 + e, KEY_T / 2 - e, KEY_T / 2)])


def bar_marks(P):
    """The yoke's front edge (u) when the red bar just fits in front of it (rear window), and when the teeth let the sled go: (u_fits, u_flies)."""
    n = L(P)
    return SAFE_U[0] + fits.LOOSE - 1.2, n["u_c_home"] - n["stroke"]


def _bar_mark_cut(P):
    """Two lines and the word BAR between them on the top of the left lip. The yoke's front edge passes 2 mm over it: between the lines
    the red bar fits, at the second line the sled flies. Read from the left side of the launcher."""
    from cad.parts import rig as RG
    a, b = bar_marks(P)
    w = W_LIP[1]
    c = [B(a, a + MARK_L, Y_LIP - 1.0, Y1W + 1.0, w - MARK_D, w + 1.0), B(b - MARK_L, b, Y_LIP - 1.0, Y1W + 1.0, w - MARK_D, w + 1.0)]
    t = RG.text("BAR", 7.0, MARK_D + 1.0)
    M = np.array([[-1, 0, 0, 0.5 * (a + b)], [0, -1, 0, 0.5 * (Y_LIP + Y1W)], [0, 0, 1, w - MARK_D], [0, 0, 0, 1]], float)
    return c + [prim.place(t, M)]


def rail_rear_solid(P):
    n = L(P)
    add, cut = _rail_mounts(SCR_U[0], DIA_U[0], -1)
    u0, u1 = U_REAR, U_SPLIT - 0.2
    f0, f1 = FLANGE_U
    s = [channel(u0, u1, u0, -24.0), *add, B(f0, f1, -Y1W, Y1W, FLANGE_W0, W_SHELF[0] + 0.01),
         ext_w([(f0, -FLANGE_Y), (f1, -FLANGE_Y), (f1 + FLANGE_Y - Y1W + 1.0, -Y1W + 1.0), (f1 + FLANGE_Y - Y1W + 1.0, Y1W - 1.0), (f1, FLANGE_Y), (f0, FLANGE_Y)], W_BOT, W_FLOOR),
         B(f0, f1, -FLANGE_Y, FLANGE_Y, FLANGE_W0, FLANGE_W1),
         Bs(f0, f1, Y_SHELF, Y1W, W_SHELF[0], W_SHELF[1])]
    for yc in (-25.0, 0.0, 25.0):                       # webs from the flange up into the floor
        s.append(ext_y([(f1 - 0.01, FLANGE_W0), (f1 + W_BOT - FLANGE_W0, W_BOT + 0.01), (f1 - 0.01, W_BOT + 0.01)], yc - 3.0, yc + 3.0))
    r = prim.union(s)
    for (y, w) in WINCH_SCREWS:
        cut.append(bolt("insert", (u0, y, w), (-1, 0, 0), depth=7.0))
    for (y, w) in WINCH_KEYS:
        cut.append(key_pocket(u0, y, w, 1))
    cut += [Bs(*SAFE_U, Y0W - 1.0, Y1W + 1.0, *SAFE_W), Bs(*SAFE_U2, Y0W - 1.0, Y1W + 1.0, *SAFE_W), gear_room(n), lead_in(u1, 1), lead_in(u0, -1), *_bar_mark_cut(P)]
    return prim.tidy(prim.diff(r, cut))


def _pin_hole(u, w, y_in, y_out, sg, up):
    """Hole for a spring pin along y, from the outside (|y| y_out) to |y| y_in; a 45 deg roof towards the print's top
    (up = +1: print up is +u, -1: -u)."""
    r = PIN_R + fits.SLIDE
    c = cyl_y(r, sg * y_in, sg * (y_out + 1.0), u, w) if sg > 0 else cyl_y(r, sg * (y_out + 1.0), sg * y_in, u, w)
    k = r / math.sqrt(2.0)
    roof = ext_y([(u + up * k, w - k), (u + up * (r * math.sqrt(2.0) - 0.8), w - 0.8), (u + up * (r * math.sqrt(2.0) - 0.8), w + 0.8),
                  (u + up * k, w + k), (u, w)], sg * y_in, sg * (y_out + 1.0))
    return c + roof


KEEP_Y = 71.6                    # |y| of the M3 x 8 that goes from the wing's top (w 82) down into the pin (D59: it was a bit of filament, and a pin that
                                 # comes out lets a drawn spring fly)
WING_TOP = 82.0


def rail_front_solid(P):
    n = L(P)
    ug1 = gate_u(P)[1]
    ug0 = ug1 - GATE_T
    ue = ear_u(P)
    add, cut = _rail_mounts(SCR_U[1], DIA_U[1], 1)
    s = [channel(U_SPLIT + 0.2, ug1, 129.0, ug1), *add]
    for sg in (1, -1):
        d = EAR_Y1 - Y1W                                # stop ears: flat face to the rear, 45 deg underneath as printed
        s.append(ext_w([(ue, sg * (Y1W - 1)), (ue, sg * EAR_Y1), (ue + EAR_T, sg * EAR_Y1), (ue + EAR_T + d, sg * Y1W), (ue + EAR_T + d, sg * (Y1W - 1))],
                       *EAR_W))
        s.append(ext_u(_gate_poly(sg), ug0, ug1))
        a, w = STP_A / 2, STP_W                         # one thick square peg per ear for the bumper, a screw from outside holds it on
        s.append(B(ue - STP_H, ue + 0.5, sg * (BUMP_Y - a), sg * (BUMP_Y + a), w - a, w + a))
        cut.append(bolt("tap", (ue - STP_H / 2, sg * (BUMP_Y + a), w), (0, sg, 0), horizontal=True, depth=7.0))
    s.append(B(ug0, ug1, -Y1W, Y1W, W_BOT - 4.0, 45.5))
    s.append(Bs(ug0, ug1, Y_SHELF, Y1W, 45.0, W_SHELF[0] + 0.1))
    add2, cut2 = _switch_host(P)
    us, _, ws = sw_root(P, "seated")                    # room for the seat lever in the left ear's gusset
    wl, un = _ledge_top(ws), SW_U["seated"] - 7.5
    cut2.append(ext_y([(us - 8.5, wl), (us - 8.5, 80.0), (un + wl - 75.0, 80.0), (un + 5.0, wl)], Y1W, Y1W + SW_B + 1.7))     # 45 deg roof as printed
    # D67: what stays of the ear outside that room began as a finger 7 long in the air, as printed; now it climbs from the wall below it at 45 deg
    yo, wt = Y1W + SW_B + 1.7, EAR_W[1] + 0.5
    uo = ue + EAR_T + (EAR_Y1 - yo)
    cut2.append(ext_y([(uo + 1.0, wl), (uo, wl), (uo - (wt - wl), wt), (uo + 1.0, wt)], yo - 0.05, EAR_Y1))
    # and the shelf beside the big gear comes back where it is 0.5 thick, not as a feather
    yg, uf = n["y_full"][1] + 0.8, n["cd"] - math.sqrt((n["rb"] + n["m"] + 0.8) ** 2 - (W_SHELF[1] - 0.5) ** 2)
    cut2.append(ext_w([(uf + 5.0, yg), (uf, yg), (uf - (yg - Y_SHELF + 0.2), Y_SHELF - 0.2), (uf + 5.0, Y_SHELF - 0.2)], W_SHELF[0] - 0.5, W_SHELF[1] + 0.5))
    r = prim.union(s + add2)
    cut += cut2 + [_fork_cut(gate_pin_u(P), ug0, ug1, -1), gear_room(n), lead_in(U_SPLIT + 0.2, -1), lead_in(ug1, 1),
                   B(ug0 - 1, ug1 + 1, 0.1 - Y_SHELF, Y_SHELF - 0.1, 45.4, W_SHELF[0])]
    return prim.tidy(prim.diff(r, cut))


STP_A, STP_H, STP_W = 14.0, 9.0, 51.0       # the ear's square peg for the bumper: side, length, w of its middle


def gate_pin_u(P):
    n = L(P)
    return n["u_c_home"] + PIN_S + n["L_home"]


def gate_u(P):
    u = gate_pin_u(P)
    return (u - YK_T / 2, u + YK_T / 2)


def ear_u(P):
    """Rear face of the stop ears."""
    return L(P)["u_c_home"] + EAR_AHEAD


def _gate_poly(sg):
    from shapely.geometry import Polygon
    p = Polygon([(sg * (Y1W - 1), W_BOT - 4), (sg * 44.0, W_BOT - 4), (sg * WING_Y, 58.0), (sg * WING_Y, 82.0), (sg * 38.5, 82.0),
                 (sg * 34.0, 66.0), (sg * (Y1W - 1), 64.1)])
    return p.buffer(-2.5, 24).buffer(2.5, 24).union(Polygon([(sg * (Y1W - 1), W_BOT - 4), (sg * 34.0, W_BOT - 4), (sg * 34.0, 64.1),
                                                             (sg * (Y1W - 1), 64.1)]))


# ------------------------------------------------------------------------------------------------ switches
SW_X, SW_XC = 45.0, 35.0         # lever: nub and contact screw from the root screw
SW_H = 30.8                      # nub tip above the root screw's axis (lever at rest)
SW_GAP, SW_OVER = 0.8, 0.5       # contact gap at the screws, extra push after it closes (at the nub)
SW_PRESS = SW_GAP * SW_X / SW_XC + SW_OVER
SW_B = 8.0                       # lever width
SW_TAIL = 4.5                    # how far the nub's foot goes on behind the nub (6 cut into the gusset of the right ear once the home place had moved)
SW_KEY = (12.0, 11.0, 1.5)       # recess round the root screw (both faces, so left and right are the same print)
SW_SINK = 1.5                    # the head goes this much deeper than the recess (both faces too): without it only 2.2 mm of thread held the lever
SW_U = dict(seated=144.5, home=181.5)            # nub place along the rail (D59: both moved back with the place where the sled rests now)


def sw_root(P, nm):
    """(u, sign of y, w) of a lever's root screw."""
    n = L(P)
    if nm == "seated":
        w = n["w_dart"] - 0.4 + dart_info(P)["POD"]["z_lever"]
    else:
        w = TAB_W[0]
    return SW_U[nm] + SW_X, (1.0 if nm == "seated" else -1.0), w + SW_PRESS - SW_H


def lever_solid(P=None):
    """Contact lever, the same print three times (it lies on its side; both sides are equal). Local x from the root screw to
    the nub, z up, y across (0..8). Beam 1.6 thick; the contact screw (M3 x 8) goes straight down through the block, the
    wire sits under its head."""
    t, z0 = 1.6, 3.9
    pf = [(-8.0, -7.0), (8.0, -7.0), (8.0, 7.0), (-8.0, 7.0)]
    s = [prim.poly_cs(pf), prim.poly_cs([(6.0, z0), (SW_X + SW_TAIL, z0), (SW_X + SW_TAIL, z0 + t), (6.0, z0 + t)]),
         prim.poly_cs([(SW_XC - 5.0, z0), (SW_XC + 5.0, z0), (SW_XC + 5.0, z0 + 5.5), (SW_XC - 5.0, z0 + 5.5)]),
         prim.poly_cs([(SW_X - 3.0, z0), (SW_X + SW_TAIL, z0), (SW_X + SW_TAIL, z0 + 3.5), (SW_X + 3.6, SW_H - 4.0), (SW_X + 1.6, SW_H - 0.4),
                       (SW_X + 0.6, SW_H), (SW_X - 0.6, SW_H), (SW_X - 1.6, SW_H - 0.4), (SW_X - 3.0, SW_H - 4.0)])]
    cs = s[0]
    for q in s[1:]:
        cs = cs + q
    cs = cs.offset(-0.4).offset(0.8).offset(-0.4)                      # small fillets where the beam meets the blocks
    lv = prim.place(prim.extrude(cs, SW_B), tf.mul(tf.T(0, SW_B, 0), tf.Rx(90)))
    kx, kz, kd = SW_KEY
    for y0, d in ((0.0, 1.0), (SW_B, -1.0)):
        lv = lv - _frustum(kx / 2, kz / 2, kd, 0.0, y0, d)
    lv = lv - prim.cylY(FF.M3_CLEAR_D / 2, -1.0, SW_B + 1.0)
    for y0, y1 in ((kd - 0.1, kd + SW_SINK), (SW_B - kd - SW_SINK, SW_B - kd + 0.1)):
        lv = lv - prim.cylY(FF.M3_HEAD_D / 2, y0, y1)
    return prim.tidy(lv - bolt("tap", (SW_XC, SW_B / 2, z0 + 5.5), (0, 0, 1), depth=9.0, horizontal=True))


def _frustum(a, b, h, more, y0, d):
    """Pyramid stump along +-y (d): half sizes a, b at y0, 45 deg flanks, h high (more: how far it goes on below y0)."""
    pts = [(sx * (a + e), y0 - d * e, sz * (b + e)) for e in (max(more, 0.5), -h) for sx in (1, -1) for sz in (1, -1)]
    return prim.hull_pts(pts) if hasattr(prim, "hull_pts") else _hull(pts)


def _hull(pts):
    from manifold3d import Manifold
    return Manifold.hull_points(np.asarray(pts, float))


SW_LEDGE = 10.0                                   # how far the ledge under the contact screw stands out of the wall


def _ledge_top(w):
    """Height of the ledge the fixed contact screw's head stands on, for a lever root screw at w."""
    return w + 3.9 + 5.5 - 8.0 - SW_GAP - FF.M3_SHCS_HEAD_H


def _switch_host(P):
    """What the front rail carries for the two levers: a square boss that fills the lever's recess and holds its root
    screw, and a ledge with the fixed contact screw."""
    add, cut = [], []
    kx, kz, kd = SW_KEY
    for nm in ("seated", "home"):
        u, sg, w = sw_root(P, nm)
        a, b = kx / 2 - fits.SLIDE, kz / 2 - fits.SLIDE
        y0, y1 = sg * (Y1W - 0.5), sg * (Y1W + 0.2 + kd - 0.4)
        add.append(prim.place(_frustum(a, b, kd - 0.4, 0.7, 0.0, 1.0), tf.mul(tf.T(u, sg * (Y1W + 0.2), w), tf.I4 if sg > 0 else tf.Rz(180))))
        cut.append(bolt("tap", (u, y1, w), (0, sg, 0), horizontal=True, depth=7.5))
        uc = u - SW_XC
        wt = _ledge_top(w)
        ye = sg * (Y1W + SW_LEDGE)
        add.append(ext_w([(uc - 6.0, y0), (uc - 6.0, ye), (uc + 6.0, ye), (uc + 6.0 + SW_LEDGE, sg * Y1W), (uc + 6.0 + SW_LEDGE, y0)],
                         wt - 9.0, wt))
        cut.append(bolt("tap", (uc, sg * (Y1W + SW_B / 2), wt), (0, 0, 1), horizontal=True, depth=8.0))
    return add, cut


def lever_host(xw=8.0):
    """What a contact lever is screwed to, in the LEVER's own frame, for a wall on its y = SW_B side: (solids, cuts). The
    boss fills the lever's recess, the ledge carries the fixed contact screw. Wall face at y = SW_B + 0.2."""
    kx, kz, kd = SW_KEY
    a, b = kx / 2 - fits.SLIDE, kz / 2 - fits.SLIDE
    yf = SW_B + 0.2
    wt = _ledge_top(0.0)
    add = [prim.place(_frustum(a, b, kd - 0.4, 0.7, 0.0, -1.0), tf.T(0, yf, 0)),
           prim.box(SW_XC - xw, SW_XC + xw, yf - SW_LEDGE, yf + 0.5, wt - 11.0, wt)]
    cut = [prim.place(FF.m3_tap(7.5), tf.mul(tf.T(0, yf - kd + 0.4, 0), tf.Rx(90))),
           prim.place(FF.m3_tap(8.0, horizontal=True), tf.T(SW_XC, SW_B / 2, wt))]
    return add, cut


def lever_place(P, nm):
    """Lever -> rail frame: x points to the rear, z up."""
    u, sg, w = sw_root(P, nm)
    return tf.mul(tf.T(u, sg * (Y1W + 0.2) + (SW_B if sg > 0 else 0.0), w), tf.Rz(180))


# ------------------------------------------------------------------------------------------------ side plates
def _w2r(P, x, z):
    import launch as LA
    W = LA._rail_to_world(P, pitch(P))
    p = tf.apply(tf.inv(W), np.array([[x, 0.0, z]]))[0]
    return float(p[0]), float(p[2])


def pitch(P):
    return float((getattr(P, "D51", None) or {}).get("pitch_deg", 34.0))


def deck_z(P):
    return float((getattr(P, "LAYOUT", None) or {}).get("deck_top_z", -165.0))


# The feet: the rear end of each foot (a tab) goes under a bridge printed on the deck, the front edge drops behind a low
# step on the deck, one M3 x 8 at the front holds it down. The shot tips the launcher forward: the bridges take that pull,
# the step takes the push. In: nose a little up, slide back until it stops, lower the nose.
FOOT_X, FOOT_Y1, FOOT_T = (-50.0, 48.0), 50.0, 8.0
TAB_X1, TAB_H = -31.0, 13.0              # the tab ends here, its height (D63: was -34.8, room for a bigger round in the corner above it)
FOOT_SCREWS_X = (40.0,)
FOOT_RIBS = ((-31.0, 17.0, 45.0), (-14.5, 6.5, 15.0), (12.0, 4.0, 15.0), (30.0, 4.0, 15.0), (44.0, 4.0, 15.0))   # x, thick, high
BRG_GAP = 0.5                            # over the tab: the tunnel's ceiling is a 22 mm bridge and may sag a little in the print
BRG_X, BRG_WALL, BRG_TOP = (-56.0, -36.0), (12.0, 5.6), 28.0      # bridge on the deck: x range, thickness of the inner wall (the plate
                                         # pulls beside it) and of the outer one (flush with the deck's edge), height
BRG_CH, TAB_CH, BRG_FOOT = 3.0, 3.5, 3.0      # 45 deg: tunnel's upper corners, tab's upper edges, feet in front of both walls
BRG_REL = (3.0, 0.4)                         # the tunnel's ceiling is 0.4 higher over its front 3 mm: the tab must not press on the free front edge
STEP_X, STEP_H = (48.4, 53.5), 3.0       # step in front of the feet


def side_outline(P):
    from shapely.geometry import Polygon, Point, box
    from shapely.ops import unary_union
    n = L(P)
    dz = deck_z(P)
    band = box(UP[0], WP[0], UP[1], WP[1])
    main, stub = Point(0, 0).buffer(24.0, 48), Point(n["cd"], 0).buffer(33.0, 48)
    foot = Polygon([_w2r(P, x, z) for x, z in ((TAB_X1, dz), (FOOT_X[1], dz), (FOOT_X[1], dz + 16.0), (TAB_X1, dz + 16.0))])
    tab = Polygon([_w2r(P, x, z) for x, z in ((FOOT_X[0], dz), (0.0, dz), (0.0, dz + TAB_H), (FOOT_X[0], dz + TAB_H))])
    top = unary_union([band, main, stub]).convex_hull
    leg = unary_union([foot, main, stub]).convex_hull
    out = unary_union([top, leg]).buffer(4.0, 16).buffer(-8.0, 16).buffer(4.0, 16)
    out = unary_union([out, foot, tab])
    out = out.buffer(5.0, 16).buffer(-5.0, 16).union(foot)         # the round where the tab meets the leg: the hardest loaded place of the plate (D63, was 1.5)
    # windows: inside the leg, with one diagonal
    inner = leg.buffer(-17.0, 16)
    a, b = _w2r(P, FOOT_X[1] - 8.0, dz + 8.0), _w2r(P, -14.0, -20.0)
    from shapely.geometry import LineString
    keep = unary_union([main.buffer(6.0), stub.buffer(5.0), band.buffer(4.0), LineString([a, b]).buffer(5.0),
                        Polygon([_w2r(P, x, z) for x, z in ((-70, dz), (70, dz), (70, dz + 20.0), (-70, dz + 20.0))])])
    win = inner.difference(keep).buffer(-3.0, 16).buffer(3.0, 16)
    return out.difference(win)


def side_solid(P, side):
    """Side plate, print bed on its inner face (|y| 28). side "l": the left one (+y)."""
    from shapely.geometry import Polygon
    import launch as LA
    n = L(P)
    sg = 1.0 if side == "l" else -1.0
    dz = deck_z(P)
    s = [ext_y(side_outline(P), sg * Y1W, sg * YP)]
    iW = tf.inv(LA._rail_to_world(P, pitch(P)))
    y0w, y1w = n["Y0"] + sg * (YP - 1.0), n["Y0"] + sg * FOOT_Y1

    def wbox(x0, x1, z0, z1):
        return prim.place(prim.box(x0, x1, min(y0w, y1w), max(y0w, y1w), z0, z1), iW)
    e = 0.02                                                # a hair off the plate's own faces: clean edges in the mesh
    s += [wbox(TAB_X1 - 1.0, FOOT_X[1] - e, dz + e, dz + FOOT_T), wbox(FOOT_X[0] + e, TAB_X1 + 3.0, dz + e, dz + TAB_H)]
    for x0, th, hi in FOOT_RIBS:                            # ribs from the foot up the plate
        pts = [(y0w, dz + 1.0), (y1w, dz + 1.0), (y1w, dz + FOOT_T), (y0w, dz + FOOT_T + hi)]
        M = np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        s.append(prim.place(prim.extrude(_cs(Polygon(pts)), th), tf.mul(iW, M)))
    if sg > 0:                                           # longer bearings on the left
        s += [cyl_y(17.0, Y1W, YP + 4.0), cyl_y(16.0, Y1W, YP + 2.0, n["cd"], 0.0)]
    b = prim.union(s)
    cut = []
    for us in SCR_U:
        for u in us:
            cut.append(bolt("bore", (u, sg * YP, W_SCR), (0, sg, 0), depth=PL_T + 1.0, head_depth=5.0))
    for ds in DIA_U:
        for u in ds:
            cut.append(ext_y(diamond(u, W_LOC, DIA + 2 * fits.SLIDE), sg * (Y1W - 1.0), sg * (YP + 1.0)))
    # the tab's underside rises to the rear (2.5 deg), so the nose can come up while the tab is under the bridge
    M = np.array([[1, 0, 0, 0], [0, 0, 1, n["Y0"] - 60.0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    rise = (BRG_X[1] - 1.0 - FOOT_X[0]) * math.tan(math.radians(2.6))
    wedge = [(BRG_X[1] - 1.0, dz - 0.01), (FOOT_X[0] - 1.0, dz - 0.01), (FOOT_X[0] - 1.0, dz + rise)]
    cut.append(prim.place(prim.extrude(_cs(wedge), 120.0), tf.mul(iW, M)))
    for a, d in ((Y1W, 1.0), (FOOT_Y1, -1.0)):              # 45 deg on the tab's two upper edges, to match the tunnel
        yy, zz = n["Y0"] + sg * a, dz + TAB_H
        tri = [(yy - 0.01 * d * sg, zz + 0.01), (yy + TAB_CH * d * sg, zz + 0.01), (yy - 0.01 * d * sg, zz - TAB_CH)]
        M = np.array([[0, 0, 1, FOOT_X[0] - 2.0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        cut.append(prim.place(prim.extrude(_cs(tri), BRG_X[1] - FOOT_X[0] + 3.5), tf.mul(iW, M)))
    for (x, y) in deck_holes(P, side):
        cut.append(prim.place(prim.place(FF.m3_counterbore(FOOT_T + 1.0, head_depth=5.0, horizontal=True), tf.T(x, y, dz + FOOT_T)), iW))
        cut.append(prim.place(prim.cyl(3.4, 40.0, x=x, y=y, z=dz + FOOT_T - 1.0), iW))
    if sg > 0:
        cut += [cyl_y(SLEEVE_R0 - fits.STEEL + fits.RUN, Y1W - 1, YP + 9), cyl_y(SLEEVE_R0 - fits.STEEL + fits.SLIDE, Y1W - 1, YP + 9, n["cd"], 0.0)]
    else:
        cut.append(cyl_y(SLEEVE_R1 - fits.STEEL + fits.RUN, -YP - 9, -Y1W + 1))
        h = STUB_SQ / 2 + fits.SLIDE
        cut.append(B(n["cd"] - h, n["cd"] + h, -YP - 1, -Y1W + 1, -h, h))
        cut += [bolt("tap", (n["cd"] + sx * STUB_SCR_R, -YP, 0.0), (0, -1, 0), depth=6.5) for sx in (1, -1)]
    return prim.tidy(prim.diff(b, cut))


def deck_holes(P, side=None):
    """World (x, y) of the two foot screws (cad-frame puts an insert in the deck under each)."""
    n = L(P)
    out = []
    for sg in ((1.0,) if side == "l" else (-1.0,) if side == "r" else (1.0, -1.0)):
        out += [(x, n["Y0"] + sg * (YP + FOOT_Y1) / 2.0 + sg * 0.6) for x in FOOT_SCREWS_X]
    return out


def deck_extra(P):
    """What the launcher needs on the deck, WORLD: dict(add, cut, bolts). Two bridges for the tabs of the feet (the electronics
    box puts its two tongues under them from behind), a low step in front of the feet, four rover bolts round the bridges'
    inner walls (the pull goes straight into the rover plate)."""
    n = L(P)
    dz = deck_z(P)
    Y0, f = n["Y0"], fits.LOOSE
    add, cut = [], []
    for sg in (1.0, -1.0):
        ya, yb = Y1W - f, FOOT_Y1 + f                                      # the tunnel's inner and outer wall face
        y = lambda a, b: sorted((Y0 + sg * a, Y0 + sg * b))
        (i0, i1), (o0, o1), (t0, t1) = y(ya - BRG_WALL[0], yb + BRG_WALL[1]), y(ya, yb), y(Y1W, FOOT_Y1)
        b = prim.box(BRG_X[0], BRG_X[1], i0, i1, dz - 0.01, dz + BRG_TOP)
        b = b - prim.box(BRG_X[0] - 1, BRG_X[1] + 1, o0, o1, dz - 1, dz + TAB_H + BRG_GAP)
        for a, d in ((ya - BRG_WALL[0], -1.0), (yb + BRG_WALL[1], 1.0)):         # 45 deg shoulders on the outer top edges
            yy = Y0 + sg * a
            k = 5.0
            tri = [(yy + 0.01 * d * sg, dz + BRG_TOP + 0.01), (yy - k * d * sg, dz + BRG_TOP + 0.01), (yy + 0.01 * d * sg, dz + BRG_TOP - k)]
            M = np.array([[0, 0, 1, BRG_X[0] - 1], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            b = b - prim.place(prim.extrude(_cs(tri), BRG_X[1] - BRG_X[0] + 2.0), M)
        for a, d in ((ya, 1.0), (yb, -1.0)):                     # 45 deg in the tunnel's upper corners, only in front of the electronics box's tongues (they end at x -52)
            yy, zz = Y0 + sg * a, dz + TAB_H + BRG_GAP
            tri = [(yy - 0.1 * d * sg, zz + 0.1), (yy + (BRG_CH + 0.1) * d * sg, zz + 0.1), (yy - 0.1 * d * sg, zz - BRG_CH - 0.1)]
            M = np.array([[0, 0, 1, -51.0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            b = b + prim.place(prim.extrude(_cs(tri), BRG_X[1] + 51.0), M)
        r0, r1 = y(ya + BRG_CH - 0.05, yb - BRG_CH + 0.05)       # 0.05 into the 45 deg corners: an edge that only touches is not a clean mesh
        b = b - prim.box(BRG_X[1] - BRG_REL[0], BRG_X[1] + 1, r0, r1, dz + TAB_H, dz + TAB_H + BRG_GAP + BRG_REL[1])
        for w in ((ya - BRG_WALL[0], ya), (yb, yb + BRG_WALL[1])):  # 45 deg feet in front of both walls
            w0, w1 = y(*w)
            tri = [(BRG_X[1] - 0.5, dz - 0.01), (BRG_X[1] + BRG_FOOT, dz - 0.01), (BRG_X[1] - 0.5, dz + BRG_FOOT + 0.5)]
            M = np.array([[1, 0, 0, 0], [0, 0, 1, w0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            b = b + prim.place(prim.extrude(_cs(tri), w1 - w0), M)
        add.append(b)
        st = prim.box(STEP_X[0], STEP_X[1], t0, t1, dz - 0.01, dz + STEP_H)
        c = [(STEP_X[0] - 0.01, dz + STEP_H + 0.01), (STEP_X[0] - 0.01, dz + STEP_H - 1.2), (STEP_X[0] + 1.2, dz + STEP_H + 0.01)]
        M = np.array([[1, 0, 0, 0], [0, 0, 1, t0 - 1], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        add.append(st - prim.place(prim.extrude(_cs(c), t1 - t0 + 2.0), M))
    return dict(add=add, cut=cut, bolts=[(x, Y0 + y) for x in (BRG_X[0] - 9.0, BRG_X[1] + 9.0) for y in (-19.0, 19.0)] + [(43.5, Y0 + 19.0), (43.5, Y0 - 66.0)])


# ------------------------------------------------------------------------------------------------ gears, stub, sleeve
SEAT_R = 23.5 + fits.STEEL                       # sprag bearing outer race in a printed seat
SPR1_Y = (2.5, 16.5)                             # sprag #1 (drive gear) rail y
SPR2_Y = (-8.5, 5.5)                             # sprag #2 (backstop)
# D69: nobody has measured the two bearings, so what goes into their slots fits both kinds there are (cad/lib/bearings.py): outside a loose key with a
# 3 mm and a 6 mm nose in a closed pocket of the gear, inside one low rib on the axle and on the sleeve
MOUTH = 1.0                                      # both hubs reach this much further out than before: the lip that keeps the key in
KEY_BOSS_R = 31.0                                # big gear: hub behind the key, where it is only 28 otherwise
PUSH_D, PUSH_R = 8.5, 19.0                       # big gear: two round holes behind the bearing, half of each stands over its outer ring; a pencil is 7 to 8 thick
KEY_BOSS_R_DRIVE = 29.4                          # drive gear: not more, the big gear's teeth pass 0.85 beside it


def _inner_rib(y0, y1, r0=5.0):
    from cad.lib import bearings as BR
    return BR.csk20_inner_rib(y0, y1, r0)


def _seat_with_key(g, y, r_boss, y_boss):
    """Bearing seat with the key's pocket in a gear whose hub ends at y[0] - 0.5 - MOUTH (its open end)."""
    from cad.lib import bearings as BR
    ym = y[0] - 0.5 - MOUTH
    g = g + (prim.cyl(r_boss, y_boss - ym, z=ym) ^ prim.box(0.0, 40.0, -8.0, 8.0, ym - 1, y_boss + 1))
    g = g - prim.cyl(SEAT_R, 40.0, z=y[1] - 40.0) - prim.cyl(SEAT_R + 0.61, 0.62, z=ym - 0.01, r2=SEAT_R - 0.01)
    return g - BR.csk20_pocket(y[1] - 0.1, ym, up=False)


def _BR():
    from cad.lib import bearings
    return bearings


def bearing_key_solid(P=None, narrow=True):
    """Loose key, lying in its place on +x with local z 0..13.6: the narrow nose looks at the bearing (turned round: the wide one)."""
    from cad.lib import bearings as BR
    return BR.csk20_key(narrow)


def big_gear_solid(P):
    """Local frame: z = rail y (gear local x = u, y = -w at angle 0). Printed on its left face (y 18.5): sprag seat and
    pocket open upwards."""
    n = L(P)
    m = n["m"]
    ys0, ys1 = n["y_sec"]
    yf0, yf1 = n["y_full"]
    cs = G.sector_gear_2d(m, n["z_big"], n["n_present"], first_tooth_angle=n["fta"])
    g = prim.extrude(cs, yf0 - ys0, z=ys0) + G.spur(m, n["z_big"], yf1 - yf0).translate((0, 0, yf0))
    hub0 = SPR2_Y[0] - 0.5 - MOUTH
    g = g + prim.cyl(28.0, yf1 - hub0, z=hub0)
    g = g - prim.tube(40.0, 31.0, 40.0, z=yf1 - 5.0 - 40.0)                                   # light pocket, web 5
    g = _seat_with_key(g, SPR2_Y, KEY_BOSS_R, ys0 + 1.0)
    g = g - prim.cyl(19.0, 0.8, z=SPR2_Y[1] - 0.01) - prim.cyl(SLEEVE_R0 - fits.STEEL + fits.RUN, 60.0, z=0.0)
    for s in (1, -1):                                             # a pencil through each pushes the steel bearing out of its closed seat (4 tenths of slope on the bed)
        g = g - prim.cyl(PUSH_D / 2, yf1 - SPR2_Y[1] + 2.0, z=SPR2_Y[1] - 1.0).translate((0, s * PUSH_R, 0)) - prim.cyl(PUSH_D / 2, 0.41, z=yf1 - 0.4, r2=PUSH_D / 2 + 0.41).translate((0, s * PUSH_R, 0))
    return prim.tidy(GL.bed_relief(g, G.spur_2d(m, n["z_big"]), yf1, -1.0))


def drive_gear_solid(P):
    """Local z = rail y. Plain gear with the sprag seat open to the right (up in print) and a 2 mm lip on the bed side."""
    n = L(P)
    yf0, yf1 = n["y_full"]
    g = G.spur(n["m"], n["z_drive"], yf1 - yf0).translate((0, 0, yf0)) + prim.cyl(28.0, yf1 - SPR1_Y[0] + 0.5 + MOUTH, z=SPR1_Y[0] - 0.5 - MOUTH)
    g = _seat_with_key(g, SPR1_Y, KEY_BOSS_R_DRIVE, yf0 + 1.0)
    return prim.tidy(GL.bed_relief(g - prim.cyl(19.0, 10.0, z=SPR1_Y[1] - 0.01), G.spur_2d(n["m"], n["z_drive"]), yf1, -1.0))


def sprag_solid(P, slot=0):
    """One-way bearing with its outer slot, local z = 0..14; slot 0: 3 x 1.5 (data sheet), 1: 6 x 1.5."""
    from cad.lib import bearings as BR
    w, d = BR.CSK20_OSLOTS[slot]
    return prim.tube(23.5, 10.0, 14.0) - prim.box(23.5 - d, 25, -w / 2, w / 2, -1, 15)


def _cup(r, play, z0, z1):
    """The six sided hole (corner radius r) turned through 0..play deg, with clean arcs at the corners."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    pt = lambda a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    hx = [Polygon([pt(60 * k + a) for k in range(6)]) for a in np.linspace(0.0, play, int(math.ceil(play)) + 1)]
    fan = [Polygon([(0.0, 0.0)] + [pt(60 * k + a) for a in np.linspace(0.0, play, 13)]) for k in range(6)]
    return prim.extrude(prim.shapely_cs(unary_union(hx + fan).buffer(0.05).buffer(-0.05).simplify(0.004)), z1 - z0, z=z0)


def sleeve_solid(P):
    """Launch sleeve, local z = rail y, printed standing on its hex ring; every step gets smaller upwards."""
    import launch as LA
    y0, y1, rr = SLEEVE_RING
    r1, r0 = SLEEVE_R1 - fits.STEEL, SLEEVE_R0 - fits.STEEL
    h0, h1, af = HAND_HEX
    s = [prim.cyl(rr, y1 - y0, z=y0), prim.cyl(r1, 10.0, z=y1 - 0.01), prim.cyl(r1, 2.0, z=y1 + 9.9, r2=13.0),
         prim.cyl(13.0, SPR1_Y[0] - 0.2 - (y1 + 11.0), z=y1 + 11.0), prim.cyl(r0, h0 - SPR1_Y[0] + 1.0, z=SPR1_Y[0] - 1.0),
         _inner_rib(SPR1_Y[0] - 1.0, SPR1_Y[1] - 0.4, 5.0), LA._hex_prism(af, h0 - 1.0, h1)]
    b = prim.union(s)
    play = float(((getattr(P, "D51", None) or {}).get("cock_steps") or {}).get("play_deg", 36.0))
    hexr = (22.0 + fits.HOLE_SLIDE) / math.sqrt(3.0)
    c = [_cup(hexr, play, y0 - 1.0, y1), prim.cyl(hexr - 0.03, hexr - 6.0, z=y1 - 0.01, r2=6.0),
         prim.cyl(6.0 + fits.RUN, 24.0, z=y1), prim.cyl(6.0 + fits.RUN, 6.2, z=y1 + 24.0 - 0.01, r2=0.2),
         prim.chamfer_ring(af / 2 + 0.9, h1 - h0, 1.0, z=h0), prim.cylY((fits.M3_TAP_D + fits.HOLE_HORIZ_EXTRA) / 2, -20.0, 20.0, x=0.0, z=HAND_SCR_Y)]
    return prim.tidy(prim.diff(b, c))


STUB_END_Y = 40.5                # the stub's thin end stands 2.5 out of the left plate's boss
STUB_SCR_R = 24.0                # D59: two M3 x 8 through the flange into the right side plate hold the stub (it was one bit of filament). This axle
                                 # carries the bearing that holds the drawn sled: if it walked 8 mm to the right, the sled would fly


def gear_stub_solid(P):
    """Fixed axle of the big gear, local z = rail y, printed standing on its flange. The square in the right plate takes the
    backstop's torque; two screws through the flange keep it in."""
    r0 = SLEEVE_R0 - fits.STEEL
    a = STUB_SQ / 2
    ze = STUB_END_Y
    s = [prim.cyl(STUB_FL_R, 4.0, z=-YP - 4.0), prim.box(-a, a, -a, a, -YP - 0.01, -Y1W - 0.2),
         prim.cyl(13.0, SPR2_Y[0] - 0.2 + Y1W + 0.3, z=-Y1W - 0.3), prim.cyl(r0, ze - SPR2_Y[0] + 1.0, z=SPR2_Y[0] - 1.0),
         _inner_rib(SPR2_Y[0] - 1.0, SPR2_Y[1] - 0.4, 5.0)]
    b = prim.union(s) - prim.chamfer_ring(r0, 10.0, 1.2, z=ze - 10.0)
    return prim.tidy(prim.diff(b, [prim.place(FF.m3_counterbore(5.0, head_depth=1.0, head_d=fits.M3_HEAD_WIDE_D), tf.mul(tf.T(sx * STUB_SCR_R, 0, -YP - 4.0), tf.Rx(180))) for sx in (1, -1)]))


def spacer_solid(which):
    """Loose rings between the gears and the left plate. "drive": with a nose through the drive gear's lip onto the
    bearing's inner ring; "big": plain."""
    r = SLEEVE_R0 + 0.2
    y1 = Y1W - 0.2
    if which == "drive":
        return prim.tube(22.0, r, y1 - 18.8, z=18.8) + prim.tube(16.5, r, 18.9 - SPR1_Y[1] - 0.15, z=SPR1_Y[1] + 0.15)
    return prim.tube(22.0, r, y1 - 18.8, z=18.8)


# ------------------------------------------------------------------------------------------------ carriage
def _lip_profile(s1, d=0.0):
    """(s, w) outline of the sled's nose, d smaller: a half round (r 4.4) the line bends over and hangs from."""
    from shapely.geometry import Polygon, Point, box
    r, top = 4.4, 62.3
    c = (s1 + LIP_L - r, top - r)
    pr = Point(c).buffer(r - d, 64).union(box(s1 - 6.0, c[1] - r + d, c[0], top - d))
    return pr.difference(Polygon([(s1 - 7, SLED_W[1] - 1.0), (s1 + 1.0, top), (s1 + 1.0, 70), (s1 - 7, 70)]))


def sled_solid(P):
    """Sled (carriage local s, y, w): two running strips, the rack on its spine, 45 deg lattice between them, the round
    nose for the line at the front. Printed standing on its right edge, so the teeth and the nose lie in the layers."""
    from shapely.geometry import Polygon, LineString, box
    from shapely.ops import unary_union
    n = L(P)
    m = n["m"]
    s0, s1 = SL_S
    w0, w1 = SLED_W
    wr = n["w_rroot"]
    wt = w1 - 2.4                                       # lattice and spine: lower than the running strips
    yi = SLED_Y - 3.6
    strips = unary_union([box(s0, yi, s1, SLED_Y), box(s0, -SLED_Y, s1, -yi)])
    pads = [box(s0, -SLED_Y, YK_SCR_S[0] + 7.0, SLED_Y), box(s1 - 8.0, -SLED_Y, s1, SLED_Y)]
    for sy in (1, -1):
        pads.append(box(YK_SCR_S[1] - 6.5, min(sy * 4.0, sy * SLED_Y), YK_SCR_S[1] + 6.5, max(sy * 4.0, sy * SLED_Y)))
    pads = unary_union(pads)
    lat = [box(s0, RACK_Y[0], s1, RACK_Y[1])]
    x, stp = YK_SCR_S[0] + 7.0, 15.0                    # crossing 45 deg bars: every opening ends in a point or a 10 mm bridge
    while x < s1:
        for d in (1.0, -1.0):
            for ya, yb in ((RACK_Y[1] - 1.0, yi + 1.0), (RACK_Y[0] + 1.0, -yi - 1.0)):
                r = abs(yb - ya)
                lat.append(LineString([(x, ya), (x + d * r, yb)]).buffer(1.0, cap_style=2))
        x += stp
    lim = box(s0, -SLED_Y, s1, SLED_Y)
    lat = unary_union(lat).intersection(lim)

    def filled(g):
        g = g.buffer(0.8, 8).buffer(-0.8, 8)            # rounds the corners
        gs = [g] if g.geom_type == "Polygon" else list(g.geoms)
        return unary_union([g] + [Polygon(h) for q in gs for h in q.interiors if Polygon(h).area < 14.0])
    full = unary_union([strips, pads])
    pl = filled(unary_union([full, lat]))
    body = ext_w(pl, wr - 0.01, wt) + ext_w(full, wr - 0.01, w1) + ext_w(full.intersection(unary_union([box(s0, Y_SHELF + 1.0, s1, SLED_Y), box(s0, -SLED_Y, s1, -Y_SHELF - 1.0)])), w0, wr + 0.01)
    # rack
    u_first = n["u_mesh"] - n["u_c_home"] + (n["n_lead"] - 0.5) * math.pi * m
    rk = prim.extrude(G.rack_2d(m, n["n_present"], back=2.0, dedendum=1.45), RACK_Y[1] - RACK_Y[0])
    body = body + prim.place(rk, tf.mul(tf.T(u_first, RACK_Y[1], n["w_rp"]), tf.Rx(90)))
    # 45 deg web under the teeth (as printed), beside the gear's rack layer: it also ties the teeth together
    h = wr - n["w_rtip"]
    y0 = RACK_Y[0]
    x0, x1 = u_first - math.pi * m / 2, u_first + (n["n_present"] - 0.5) * math.pi * m
    body = body + ext_u([(y0 + 0.01, n["w_rtip"]), (y0 + 0.01, wr + 0.5), (y0 - h - 0.5, wr + 0.5), (y0 - h, wr)], x0, x1)
    # nose for the line: a shallow valley with 45 deg sides keeps it in the middle
    k, st = 4, 0.3
    lo_, hi_ = box(s1 - 20, 0, s1 + 40, SLED_W[1] - 0.05), box(s1 - 20, SLED_W[1] - 0.06, s1 + 40, 80)
    nose = [ext_y(_lip_profile(s1, k * st), -9.0, 9.0)]
    for i in range(k):
        pf = _lip_profile(s1, i * st)
        nose.append(prim.union([ext_y(pf, sy * (9.0 - i * st), sy * 14.0) for sy in (1, -1)]))
    pf = _lip_profile(s1)
    nose.append(prim.union([ext_y(pf.intersection(lo_), sy * 13.9, sy * SLED_Y) for sy in (1, -1)]))
    for i in range(7):                                  # above the strips it stays between the rail's lips: 45 deg shoulders
        nose.append(prim.union([ext_y(pf.intersection(hi_).intersection(box(s1 - 20, 0, s1 + 40, 62.3 - 0.4 * i)), sy * 13.9, sy * (14.4 + 0.4 * i)) for sy in (1, -1)]))
    body = body + prim.union(nose)
    # D59: a ramp behind the nose. The dart comes home over the nose and drops behind it; the ramp lifts its tail over the half pipe's edge.
    # Its lower side (as printed) climbs at 45 deg
    (ra, rb_), top, yr = RAMP_S, RAMP_W, 12.0
    body = body + _hull([(ra, -yr, wt), (ra, yr, wt), (rb_, -yr, wt), (rb_, yr, wt), (ra, -yr, wr + 0.2), (ra, yr, wr + 0.2), (rb_, -yr, wr + 0.2), (rb_, yr, wr + 0.2),
                         (ra, -yr + top - wt, top), (ra, yr, top)])
    cut = []
    f = fits.SLIDE
    cut.append(B(TONGUE_S[0] - f, TONGUE_S[1] + f, -TONGUE_Y - f, TONGUE_Y + f, w0 - 1, w1 + 1))
    for sc in YK_SCR_S:
        for sy in (1, -1):
            cut.append(bolt("bore", (sc, sy * YK_SCR_Y, w0), (0, 0, -1), depth=9.0, head_depth=3.7, horizontal=True, extra=3.0, head_d=fits.M3_HEAD_WIDE_D))          # extra: an edge of the sled stood 0.3 into the head's way
    x_ = YK_SCR_S[0] + 7.0                              # the upper strip (as printed) starts from the lattice at 45 deg
    cut.append(ext_u([(yi - 1.0, wt - 0.01), (yi + 0.01, wt - 0.01), (yi + 2.0, wt + 2.0), (yi + 2.0, w1 + 1.0), (yi - 1.0, w1 + 1.0)], x_, YK_SCR_S[1] - 6.5))
    cut.append(ext_u([(yi - 1.0, wt - 0.01), (yi + 0.01, wt - 0.01), (yi + 2.0, wt + 2.0), (yi + 2.0, w1 + 1.0), (yi - 1.0, w1 + 1.0)], YK_SCR_S[1] + 6.5, s1 - 8.0))
    # leads at both ends of the running strips
    for se, d in ((s0, -1), (s1, 1)):
        for w, k in ((w0, 1), (w1, -1)):
            c = ext_y([(se + 0.01 * d, w - 0.01 * k), (se + 0.01 * d, w + 1.0 * k), (se - 3.0 * d, w - 0.01 * k)], -30, 30)
            if d < 0:
                cut.append(c)
    return prim.tidy(prim.diff(body, cut))


CHEEKS = ((38.8, PIN_YS[0] - WIN_Y), (PIN_YS[0] + WIN_Y, PIN_YS[1] - WIN_Y), (PIN_YS[1] + WIN_Y, WING_Y))   # |y| of the three cheeks a side
WIN_BOT = PIN_W - 9.0            # floor of the open slots for the spring loops


def _yoke_outline(P):
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    parts_ = [Polygon([(-16.0, 62.0), (16.0, 62.0), (19.5, 65.2), (30.0, 66.0), (24.0, 91.0), (13.0, 94.0), (-13.0, 94.0), (-24.0, 91.0), (-30.0, 66.0), (-19.5, 65.2)])]
    for sg in (1, -1):
        parts_.append(Polygon([(sg * 10, 66.0), (sg * 38.8, 66.0), (sg * WING_Y, 66.0), (sg * WING_Y, 82.0), (sg * 42.0, 82.0), (sg * 22.0, 92.0), (sg * 10, 92.0)]))
        parts_.append(Polygon([(sg * LOBE_Y[0], LOBE_W0), (sg * LOBE_Y[1], LOBE_W0), (sg * LOBE_Y[1], 60.0), (sg * WING_Y, 68.0), (sg * LOBE_Y[0], 70.0)]))
    o = unary_union(parts_)
    o = o.buffer(-2.0, 16).buffer(4.0, 16).buffer(-2.0, 16)
    o = o.difference(box(-100.0, 0.0, -16.0, 64.7).union(box(16.0, 0.0, 100.0, 64.7)).intersection(box(-38.0, 0.0, 38.0, 70.0))).union(box(-16.0, 59.75, 16.0, 67.0))
    return o.union(o.buffer(2.0, 16).buffer(-2.0, 16).intersection(box(-20.0, 60.0, 20.0, 66.0)))       # D63: the two sharp corners beside the tongue rounded


def yoke_solid(P):
    """Yoke (carriage local): plate s -15..0 with the pusher face, the forks for the springs and the stop lobes; the half
    pipe for the dart grows out of it. Printed standing on its rear face."""
    from shapely.geometry import Polygon, Point, LineString, box
    from shapely.ops import unary_union
    n = L(P)
    wd = n["w_dart"]
    top = trough_top(P)
    o = _yoke_outline(P)
    # light pockets from the front (up in print): 3 mm floor at the rear, 3 mm walls
    c0 = Point(0, wd)
    hl = wd - 0.4 + dart_info(P)["TIE"]["line_z"], -dart_info(P)["TIE"]["line_y"]              # the line's axis (w, y)
    keep = [c0.buffer(TR_RI + TR_T, 96).difference(c0.buffer(TR_RI - 1.2, 96)).intersection(box(-30, 60, 30, top + 1.0)),
            # the collar round the line's hole; without its corner under the wire loop of the dart's ON plug (5 behind the tail at the dart's
            # y 3.7..5.2, here -5.2..-3.7, z -11.5 and lower): 0.6 of air, the wall there is still 1.0
            Point(hl[1], hl[0]).buffer(LINE_HOLE_R + 3.0, 64).difference(box(-40.0, 0.0, hl[1] - 1.5, hl[0] - 7.9)), box(-19.0, 50.0, 19.0, 65.0)]
    for y in (-11.5, 11.5):
        keep.append(box(y - 1.5, 60.0, y + 1.5, 96.0))                                       # the tail stands on these
    for sg in (1, -1):
        for a, b in (CHEEKS[0], (CHEEKS[1][0], CHEEKS[1][0] + 3.2), (CHEEKS[1][1] - 3.2, CHEEKS[1][1]), CHEEKS[2]):
            keep.append(box(min(sg * a, sg * b), WIN_BOT - 3.5, max(sg * a, sg * b), 100.0))
        keep.append(box(min(sg * 38.0, sg * WING_Y), WIN_BOT - 3.5, max(sg * 38.0, sg * WING_Y), WIN_BOT))
        keep.append(LineString([(sg * 18.0, 79.0), (sg * 40.0, 63.0)]).buffer(1.5, cap_style=2))
        keep.append(box(sg * BUMP_Y - 1.5, LOBE_W0, sg * BUMP_Y + 1.5, 66.0))                  # rib where the bumper pushes
    thick = o                                                                                # the arms carry the stop's push: solid there (D63)
    keep += [thick.intersection(box(min(sg * 24.0, sg * 42.0), 60.0, max(sg * 24.0, sg * 42.0), 100.0)) for sg in (1, -1)]
    core = o.buffer(-3.0, 16).difference(unary_union(keep)).buffer(-1.2, 16).buffer(1.2, 16)
    pock = ext_u(core, -YK_T + 3.0, 1.0)
    b = ext_u(o, -YK_T, 0.0) - pock
    # half pipe with 45 deg windows in its flanks
    ring = c0.buffer(TR_RI + TR_T, 128).difference(c0.buffer(TR_RI, 128)).intersection(box(-40, 40, 40, top))
    tr = [ext_u(ring, -2.0, TROUGH_L)]
    win = []
    for sg in (1, -1):
        for sc in (30.5, 52.5, 74.5, 96.5):
            h, hw = 9.5, 8.6                             # diamond: half length along s, half height along w
            if sg < 0 and TAB_S[0] - 14.0 < sc + h and sc - h < TAB_S[1] + 4.0:
                continue                                 # the tab stands there
            lo = 72.4 if sc + h > YK_SCR_S[1] - 20.0 else 0.0      # D67: beside the front screw pad the wall stays up to the pad's edge (w 72), else the pad's corner starts in the air as printed
            q = Polygon([(sc - h, 74.2), (sc, 74.2 - hw), (sc + h, 74.2), (sc, 74.2 + hw)]).intersection(box(sc - 50.0, lo, sc + 50.0, 200.0))
            win.append(ext_y(list(q.exterior.coords)[:-1], min(sg * 9.0, sg * 40.0), max(sg * 9.0, sg * 40.0)))
    base = box(-16.5, 59.75, 16.5, 72.0).difference(c0.buffer(TR_RI, 128))
    tr[0] = tr[0] - prim.union(win)
    tr.append(ext_u(base, -1.0, YK_SCR_S[0] + 7.0))
    tr.append(_pad_front(base, YK_SCR_S[1]))
    b = b + prim.union(tr) + B(TONGUE_S[0], TONGUE_S[1], -TONGUE_Y, TONGUE_Y, SLED_W[0] + 0.4, 60.5)
    # SW_HOME tab on the right edge of the half pipe
    t0, t1 = TAB_S
    y0, y1 = TAB_Y
    b = b + ext_w([(t0 - (y1 - y0), -y0), (t0, -y1), (t1, -y1), (t1, -y0)], *TAB_W)
    cut = [prim.cylX(LINE_HOLE_R, -YK_T - 1, 1.0, y=hl[1], z=hl[0]),
           prim.place(prim.cyl(LINE_HOLE_R + 2.0, 2.0, r2=LINE_HOLE_R), tf.mul(tf.T(-YK_T - 0.001, hl[1], hl[0]), tf.Ry(90))),
           _fork_cut(PIN_S, -YK_T, 0.0, 1)]
    cut.append(prim.place(prim.cyl(TR_RI - 0.01, 1.2, r2=TR_RI + 1.2), tf.mul(tf.T(TROUGH_L - 1.2, 0, wd), tf.Ry(90))) + prim.cylX(TR_RI + 1.2, TROUGH_L - 0.01, TROUGH_L + 1.0, y=0.0, z=wd))      # the dart's tail finds its way in
    # the tail touches only the middle of the pusher face
    cut.append(ext_u(c0.buffer(TR_RI, 128).difference(box(-13.0, 40, 13.0, 100.0)), -1.2, 5.0))
    for sc in YK_SCR_S:
        for sy in (1, -1):
            cut.append(bolt("insert", (sc, sy * YK_SCR_Y, 59.75), (0, 0, -1), horizontal=True, depth=6.2))
    # ramp under the tab: its front end meets the lever first
    cut.append(ext_y([(t1 + 0.01, TAB_W[0] - 0.01), (t1 - 9.0, TAB_W[0] - 0.01), (t1 + 0.01, TAB_W[0] + 2.4)], -40, -y0 + 0.2))
    return prim.tidy(prim.diff(b, cut))


def _fork_cut(u_pin, u0, u1, up):
    """Open slots for the spring loops, the pin holes and the holes for their screws (both sides) in a plate u0..u1."""
    c = []
    for sg in (1, -1):
        for y in PIN_YS:
            c.append(B(u0 - 1.0, u1 + 1.0, sg * (y - WIN_Y), sg * (y + WIN_Y), WIN_BOT, 120.0))
        c.append(_pin_hole(u_pin, PIN_W, 39.5, WING_Y, sg, up))
        c.append(prim.cyl(fits.M3_CLEAR_D / 2 + 0.05, 20.0, x=u_pin, y=sg * KEEP_Y, z=PIN_W, seg=24))     # the screw from above; its thread is in the pin
    return prim.union(c)


def _pad_front(base, sc):
    """Front screw pad under the half pipe: full from sc - 7 to sc + 7, a 45 deg ramp below it (as printed)."""
    full = ext_u(base, sc - 20.0, sc + 7.0)
    x0, w0 = sc - 7.0, 59.75                             # the ramp climbs from the bottom face at x0 back to the pipe
    ramp = ext_y([(sc - 21.0, w0 - 1.0), (x0 - 0.0, w0 - 1.0), (x0, w0), (x0 - 13.0, w0 + 13.0), (sc - 21.0, w0 + 14.0)], -40, 40)
    return full - ramp


def pin_solid(P=None):
    """Spring pin: d8, lying on a flat; a thumb plate at the outer end, a 2.6 hole from above for the M3 x 8 that keeps it in.
    Local y = 0 at the inner end, pointing out."""
    ln = WING_Y - 40.0
    p = prim.cylY(PIN_R - 0.05, 0.0, ln + 0.5) + prim.box(-7.0, 7.0, ln + 0.4, ln + 4.4, -PIN_R + 0.55, PIN_R - 0.45)
    p = p - prim.box(-20, 20, -5, ln + 10, -10, -PIN_R + 0.6)
    p = p - prim.cyl(fits.M3_TAP_D / 2, 20.0, x=0.0, y=KEEP_Y - 40.0, z=-1.4, seg=24)          # the screw's tip ends at -0.0 .. 0.2, 2 mm of pin stay below the hole
    return p - prim.box(-20, 20, -1, 1.2, -10, -PIN_R + 1.6)


def pin_place(sg, u, w=None):
    """Pin -> rail frame, for the side sg, at u."""
    M = tf.T(u, sg * 40.0, PIN_W)
    return M if sg > 0 else tf.mul(M, tf.Rz(180))


def bumper_solid(P=None):
    """Bumper (TPU): two rings behind each other and a solid foot that sits on the ear's square peg; one M3 x 8 from outside goes
    through the foot into the peg (the same hole on both sides, so both bumpers are the same print). Local: s from the ear face
    backwards (towards -u), y and w as the rail's; origin at the ear face, y = 0 in the middle."""
    from shapely.geometry import Point, box
    from shapely.ops import unary_union
    r = BUMP_OD / 2
    foot = BUMP_L - 50.0
    lr = (BUMP_L - foot) / 2.0                      # each ring's length along s
    from shapely import affinity
    rings = []
    for k in (0, 1):
        c = foot + lr * (k + 0.5) - 0.0
        o = affinity.scale(Point(0, 0).buffer(1.0, 64), lr / 2.0 + (1.0 if k == 0 else 0.0), r)
        i = affinity.scale(Point(0, 0).buffer(1.0, 64), lr / 2.0 - BUMP_T + (1.0 if k == 0 else 0.0), r - BUMP_T)
        rings.append(affinity.translate(o.difference(i), c, 0))
    pads = [box(0.0, -r, foot, r), box(foot - 1.0, -7.0, foot + 2.5, 7.0), box(foot + lr - 2.0, -7.0, foot + lr + 2.0, 7.0), box(BUMP_L - 4.0, -9.0, BUMP_L, 9.0)]
    pl = unary_union(rings + pads).intersection(box(0, -r, BUMP_L, r))
    pl = pl.buffer(-1.0, 16).buffer(1.0, 16).buffer(1.0, 16).buffer(-1.0, 16)
    b = prim.extrude(_cs(pl), BUMP_W[1] - BUMP_W[0], z=BUMP_W[0])
    a = STP_A / 2 + 0.1
    cut = [prim.box(-1.0, STP_H + 0.4, -a, a, STP_W - a, STP_W + a)]
    for sy in (1, -1):
        cut += [prim.place(FF.m3_counterbore(r, head_depth=4.0, horizontal=True), tf.mul(tf.T(STP_H / 2, sy * r, STP_W), _z_to((0, sy, 0))))]
    return prim.diff(b, cut)


BAR_HOOK = 3.0


def safety_bar_solid(P=None):
    """Red bar pushed through both rail walls in front of the cocked carriage. Local = rail frame."""
    f = fits.LOOSE
    u0, u1 = SAFE_U[0] + f, SAFE_U[1] - f
    w0, w1 = SAFE_W[0] + 0.1, SAFE_W[1] - 0.5
    # D59: a hook at the far end. The rail leans 34 deg, so the bar slides back by itself: the hook (the bar's full width) then sits behind the far
    # wall and the bar cannot be knocked out sideways. To take it out push it forward and pull. Behind the hook the bar is BAR_HOOK narrower
    b = B(u0 - BAR_HOOK, u1 - BAR_HOOK, -66.0, 80.0, w0, w1)
    b = b - B(u0 - BAR_HOOK - 1.0, u0, -Y1W - 0.4, 90.0, w0 - 1.0, w1 + 1.0) - B(u0 - BAR_HOOK - 1.0, u0, -70.0, -LOBE_Y[0] + 0.6, w0 - 1.0, w1 + 1.0)
    b = b + ext_w([(u0 - 15.0, 80.0), (u1 - 1.0, 80.0), (u1 - 1.0, 112.0), (u0 - 15.0, 112.0)], w0, w1)              # to the rear: the crank swings past in front
    b = b - ext_w([(u0 - 7.5, 88.0), (u1 - 8.5, 88.0), (u1 - 8.5, 104.0), (u0 - 7.5, 104.0)], w0 - 1, w1 + 1)
    # lead at the tip
    return b - ext_w([(u0 - 1, -60.0), (u0 - 1, -70.0), (u0 + 5.0, -70.0)], w0 - 1, w1 + 1) - ext_w([(u1 + 1, -60.0), (u1 + 1, -70.0), (u1 - 5.0, -70.0)], w0 - 1, w1 + 1)


def bar_in_front_window(P=None):
    return safety_bar_solid(P).translate((SAFE_U2[0] - SAFE_U[0], 0, 0))


# ================================================================================================ module contract (D51 build)
def _LA():
    import launch as LA
    return LA


_DART = {}


def dart_solid(P=None):
    """KEDGE v37 folded, dart frame (nose tip x 0, tail face x 160, belly z -21): every closed part mesh of kedge/out37."""
    if "v37" not in _DART:
        from manifold3d import Manifold, Mesh
        d = np.load(os.path.join(_HERE, "launch_dart_v37_solid.npz"))
        _DART["v37"] = Manifold(Mesh(vert_properties=np.asarray(d["v"], np.float32), tri_verts=np.asarray(d["f"], np.uint32))).simplify(0.15)
    return _DART["v37"]


def dart_tie(P):
    """Rail frame (u, y, w) at HOME: the knot behind the tail face and the two holes. Dart -> rail: u = u_tail_home + L - x,
    y = -y, w = w_dart - 0.4 + z."""
    n = L(P)
    J = dart_info(P)
    T = J["TIE"]

    def rail(p):
        return (n["u_tail_home"] + J["L"] - p[0], -p[1], n["w_dart"] - 0.4 + p[2])
    return dict(knot=rail(T["knot"]), holes=[rail(h) for h in T["holes"]], knot_r=T["knot_r"], line_d=T["line_d"])


NOSE_R = 4.4                                   # half round at the sled's front end
VALLEY = 1.2                                   # depth of the line's valley in it


def nose_axis():
    """Carriage-local (s, w) of the half round nose and the radius the line's centre runs on."""
    return SL_S[1] + LIP_L - NOSE_R, 62.3 - NOSE_R, NOSE_R - VALLEY + 0.5


def bed_fit(solid, R, limit=236.0):
    """Print pose with the smallest square footprint (turned round z)."""
    LA = _LA()
    v, _ = prim.mesh_of(prim.place(solid, R))
    from scipy.spatial import ConvexHull
    h = v[ConvexHull(v[:, :2]).vertices][:, :2]
    best = min((max(np.ptp(h @ np.array([math.cos(a), -math.sin(a)])), np.ptp(h @ np.array([math.sin(a), math.cos(a)]))), a)
               for a in np.radians(np.arange(0.0, 180.0, 1.0)))
    return LA.bed(solid, R, math.degrees(best[1]))


def parts(P):
    LA = _LA()
    n = L(P)
    bed = LA.bed
    out = []
    uc = n["u_c_home"]
    Y = tf.Rx(-90)                                                       # local z = rail +y
    car = tf.T(uc, 0, 0)

    def add(name, s, mat, joint, place=tf.I4, pr=None, color="#c8ccd2", infill=1.0, **kw):
        out.append(Part(name, s, mat, joint=joint, place=place, print_tf=pr, color=color, infill=infill, **kw))
    for sd, R in (("l", tf.Rx(90)), ("r", tf.Rx(-90))):
        s = side_solid(P, sd)
        add(f"launch_side_{sd}", s, "PLA", "launch_rail", pr=bed_fit(s, R), color="#a9c8a2", infill=1.0,
            notes=("Left" if sd == "l" else "Right") + " side plate of the launcher: its foot goes under the bridge on the deck and "
                  "takes one M3 x 8 at the front; it holds the gears' bearings and both rail pieces (lugs and 4 x M3 x 8); prints lying on its "
                  "flat inner face")
    s = rail_rear_solid(P)
    add("launch_rail_rear", s, "PLA", "launch_rail", pr=bed(s, tf.Ry(-90)), color="#c9ccd1", infill=1.0,
        notes="Rear rail: a U channel with the sled's track; prints standing on its rear end, no support")
    s = rail_front_solid(P)
    add("launch_rail_front", s, "PLA", "launch_rail", pr=bed(s, tf.Ry(90)), color="#b0b8c4", infill=1.0,
        notes="Front rail: the same channel with the two stop ears and the gate the springs hook onto; prints standing on its front end")
    s = sled_solid(P)
    add("launch_carriage", s, "PPA-CF", "launch_carriage", car, bed(s, tf.Rx(90), rz=45.0), "#4c86c6",
        notes="Sled: runs in the track, rack teeth underneath, round nose for the line in front; prints standing on its long side edge")
    s = yoke_solid(P)
    add("launch_carriage_yoke", s, "PPA-CF", "launch_carriage", car, bed(s, tf.Ry(-90)), "#d98a3a",
        notes="Yoke: pushes the dart, carries the springs and the dart's half pipe, its lobes hit the bumpers; on the sled with "
              "a tongue and 4 x M3 x 8 from below; prints standing on its flat rear face")
    s = big_gear_solid(P)
    add("launch_big_gear", s, "PPA-CF", "launch_big_gear", Y, bed(s, tf.Rx(180)), "#3d7cc9",
        notes=f"Big gear m2.5: {n['n_present']} of 40 teeth for the rack and a full ring of 40 for the small gear; the one-way bearing sits in its back")
    s = drive_gear_solid(P)
    add("launch_drive_gear", s, "PPA-CF", "launch_drive", Y, bed(s, tf.Rx(180)), "#2f6db5",
        notes="Small drive gear, 26 teeth, with the other one-way bearing")
    for nm, sy, jt, note in (("launch_sprag", SPR1_Y[0], "launch_drive", "One-way bearing in the drive gear: forward cocks and fires"),
                             ("launch_backstop", SPR2_Y[0], "launch_big_gear", "One-way bearing in the big gear: it can only turn forward, so nothing slips back")):
        add(nm, sprag_solid(P), "bought", jt, tf.mul(Y, tf.T(0, 0, sy)), color="#777c84", bought_ref="CSK20PP 20x47x14 one-way bearing", notes=note)
    for nm, sy, jt, g in (("launch_key_sprag", SPR1_Y, "launch_drive", "drive"), ("launch_key_backstop", SPR2_Y, "launch_big_gear", "big")):
        add(nm, bearing_key_solid(P), "PPA-CF", jt, tf.mul(Y, tf.T(0, 0, sy[1] - 0.3 - _BR().KEY_L)), tf.I4, "#d98a3a",
            notes=f"Loose key in the {g} gear's pocket (D69): a narrow nose for a bearing with a 3 mm slot, a wide one on the other side for a 6 mm slot; "
                  "the bearing keeps it in; prints standing")
    s = sleeve_solid(P)
    add("launch_sleeve", s, "PPA-CF", "launch_sleeve", Y, bed(s, tf.I4), "#3a3f45",
        notes="Launch sleeve: its hex cup sits loose on the main shaft (36 deg of play on purpose), its key drives the bearing in "
              "the drive gear, the hex at the far end takes the hand crank; prints standing on the cup")
    s = gear_stub_solid(P)
    add("launch_gear_stub", s, "PPA-CF", "launch_rail", tf.mul(tf.T(n["cd"], 0, 0), Y), bed(s, tf.I4), "#3a3f45",
        notes="Fixed axle of the big gear: the square sits in the right side plate, two M3 x 8 through the flange hold it; prints standing on its flange")
    for wh, x, jt in (("drive", 0.0, "launch_rail"), ("big", n["cd"], "launch_rail")):
        s = spacer_solid(wh)
        add(f"launch_spacer_{wh}", s, "PLA", jt, tf.mul(tf.T(x, 0, 0), Y), bed(s, tf.Rx(180)), "#5a5f65",
            notes=f"Loose ring between the {'drive' if wh == 'drive' else 'big'} gear and the left side plate")
    s = winch_key_solid(P)
    for k, (y, w) in zip("rl", WINCH_KEYS):
        add(f"launch_winch_key_{k}", s, "PLA", "launch_rail", tf.mul(tf.T(U_REAR, y, w), tf.Ry(90), tf.Rz(45)), bed(s, tf.I4), "#d0a030",
            notes="Loose square block, half in the rail's rear end, half in the winch frame: it takes the sideways load off the screws")
    for sg, sd in ((1, "l"), (-1, "r")):
        s = bumper_solid(P)
        add(f"launch_bumper_{sd}", s, "TPU", "launch_rail", tf.mul(tf.T(ear_u(P), sg * BUMP_Y, 0), tf.Rz(180)), bed(s, tf.I4), "#404040",
            notes="Bumper: two soft rings that stop the carriage; its foot sits on the square peg of the stop ear, one M3 x 8 from outside holds it")
        s = pin_solid(P)
        add(f"launch_pin_yoke_{sd}", s, "PPA-CF", "launch_carriage", tf.mul(car, pin_place(sg, PIN_S)), bed(s, tf.I4), "#c03030",
            notes="Spring pin in the yoke, one M3 x 8 from above keeps it in")
        add(f"launch_pin_gate_{sd}", s, "PPA-CF", "launch_rail", pin_place(sg, gate_pin_u(P)), bed(s, tf.I4), "#c03030",
            notes="Spring pin in the front rail's gate, one M3 x 8 from above keeps it in")
    # springs
    seg = (n["L_home"] - 2 * LA.HOOK_L) / LA.N_SEG
    ref = (getattr(P, "SPRING", None) or {}).get("name", "extension spring") + " extension spring"
    Rh = tf.Rx(90)
    ha, hc = prim.place(LA.hook_solid(P, -1), Rh), prim.place(LA.hook_solid(P, 1), Rh)
    for nm, sg, pl in SPRING_AT:
        y = sg * PIN_YS[pl]
        add(f"launch_spring_{nm}_hook_a", ha, "bought", "launch_rail", tf.T(gate_pin_u(P), y, PIN_W), color="#b0b5bb", bought_ref=ref,
            notes="Spring loop on the gate's pin")
        add(f"launch_spring_{nm}_hook_c", hc, "bought", "launch_carriage", tf.T(uc + PIN_S, y, PIN_W), color="#b0b5bb",
            notes="Spring loop on the yoke's pin")
        for i in range(LA.N_SEG):
            add(f"launch_spring_{nm}_{i}", LA.spring_segment_solid(P, seg), "bought", f"launch_spring_seg_{i}",
                tf.T(uc + PIN_S + LA.HOOK_L + i * seg, y, PIN_W), color="#c2c7cc", notes="Spring coils (drawn in pieces that spread when stretched)")
    # contact levers
    for nm in ("seated", "home"):
        u, sg, w = sw_root(P, nm)
        s = lever_solid(P)
        add(f"launch_sw_{nm}", s, "PLA", f"launch_sw_{nm}_lever", tf.mul(tf.T(-u, 0, -w), lever_place(P, nm)), bed(s, tf.Rx(90)), "#5fae5f",
            notes=("Contact lever felt by the dart's motor pod: closed when the dart sits on the pusher" if nm == "seated" else
                   "Contact lever felt by the carriage: closed when the carriage is home") + "; the same print as the other one")
    out += LA.LN.parts_line(n, bed, d51=True)
    J = dart_info(P)
    add("launch_dart", dart_solid(P), "bought", "launch_dart_rot",
        tf.mul(tf.T(-(n["u_tail_home"] + 76.0), 0, -n["w_dart"]), tf.T(n["u_tail_home"] + J["L"], 0, n["w_dart"] - 0.4), tf.Rz(180)),
        color="#e8e8e8", bought_ref="KEDGE v37 dart (made separately)", notes="The dart, folded, in its half pipe, tail on the pusher")
    from cad.parts import hardware
    return hardware.dress(P, out)


def joints(P):
    LA = _LA()
    n = L(P)
    ax = (0.0, n["Y0"], n["axis_z"])
    out = [
        Joint("launch_rail", None, "rev", ax, (0, -1, 0), limits=(5.5, 47.5)),
        Joint("launch_sleeve", None, "rev", ax, (0, 1, 0)),
        Joint("launch_drive", None, "rev", ax, (0, 1, 0)),
        Joint("launch_carriage", "launch_rail", "slide", (0, 0, 0), (-1, 0, 0), limits=(-STOP_TRAVEL - 0.5, n["stroke"] + 0.5)),
        Joint("launch_big_gear", "launch_rail", "rev", (n["cd"], 0, 0), (0, 1, 0)),
        Joint("launch_dart", "launch_carriage", "slide", (0, 0, 0), (1, 0, 0)),
        Joint("launch_dart_w", "launch_dart", "slide", (0, 0, 0), (0, 0, 1)),
        Joint("launch_dart_rot", "launch_dart_w", "rev", (n["u_tail_home"] + 76.0, 0, n["w_dart"]), (0, -1, 0)),
    ]
    for i in range(LA.N_SEG):
        out.append(Joint(f"launch_spring_seg_{i}", "launch_rail", "slide", (0, 0, 0), (-1, 0, 0),
                         gear=("launch_carriage", (LA.N_SEG - i - 0.5) / LA.N_SEG, 0.0)))
    out += LA.LN.joints_line(n, d51=True)
    for nm in ("seated", "home"):
        u, _, w = sw_root(P, nm)
        out.append(Joint(f"launch_sw_{nm}_lever", "launch_rail", "rev", (u, 0.0, w), (0, 1, 0)))
    return out


SW_DEG = -math.degrees(SW_PRESS / SW_X) * 1.03


def lever_kin(P, travel, du, dw=0.0, dr=0.0):
    """Lever angles: pressed while the carriage's tab / the dart's pod is over the nub."""
    n = L(P)
    out = {}
    s = SW_U["home"] - n["u_c_home"] + travel                  # carriage local place of the nub
    s0, s1 = TAB_S
    h = 0.0 if s0 - 12.0 < s < s1 - 9.0 else (2.4 * (s - s1 + 9.0) / 9.0 if s1 - 9.0 <= s < s1 + 1.0 else 9.0)
    out["launch_sw_home_lever"] = SW_DEG * min(1.0, max(0.0, 1.0 - (h - 0.2) / SW_PRESS)) if h > 0 else SW_DEG
    J = dart_info(P)
    x = n["u_tail_home"] - travel + du + J["L"] - SW_U["seated"]
    on = J["POD"]["x0"] - 3.0 < x < J["POD"]["x1"] + 6.0 and abs(dw) < 3.0
    out["launch_sw_seated_lever"] = SW_DEG if on else 0.0
    return out


def allowed(P):
    LA = _LA()
    return [
        Allow("launch_sprag", "launch_sleeve", "the sleeve's key in the bearing's inner ring (the model has no slot there)"),
        Allow("launch_key_*", "launch_big_gear", "the pocket's two small ridges press the key into the slot", max_vol=2.0),
        Allow("launch_key_*", "launch_drive_gear", "the same", max_vol=2.0),
        Allow("launch_backstop", "launch_gear_stub", "the stub's key in the bearing's inner ring"),
        Allow("launch_spring_*", "launch_spring_*", "the drawn spring pieces telescope when the carriage runs into the bumpers"),
        Allow("launch_bumper_*", "launch_rail_front", "TPU foot flat on the ear", max_vol=2.0),
        Allow("launch_bumper_*", "launch_carriage_yoke", "the lobes press the bumpers (3 mm too long on purpose)"),
        Allow("launch_sw_seated", "launch_dart", "the dart's pod presses the nub", max_vol=6.0),
        Allow("launch_sw_home", "launch_carriage_yoke", "the tab presses the nub", max_vol=6.0),
    ] + LA.LN.allowed_line()


def clearances(P):
    return [Clearance("launch_carriage", "launch_rail_*", 0.0, "the sled lies on the track"),
            Clearance("launch_big_gear", "launch_drive_gear", 0.0, "teeth in mesh"),
            Clearance("launch_big_gear", "launch_rail_*", 0.6, "big gear in its slot through the rails"),
            Clearance("launch_drive_gear", "launch_rail_rear", 0.6, "drive gear in its slot through the rails"),
            Clearance("launch_carriage_yoke", "launch_side_*", 1.0, "the yoke passes over and beside the side plates"),
            Clearance("launch_carriage_yoke", "launch_rail_*", 0.4, "the yoke rides over the rail")]


def audit_states(P):
    LA = _LA()
    n = L(P)
    S = []
    for c in np.linspace(0.0, 1.0, 21):
        S.append(dict(cock=float(c), phase="launch_sweep", wiper_deg=0.0))
    rel = LA.gear_release_angle(P)
    for f in np.linspace(0, 1, 11):
        for lag in (0.0, 12.0):
            S.append(dict(launch_travel=n["stroke"] * (1 - f), cock=0.5, launch_gear_deg=rel - lag * f, phase="launch_shot", wiper_deg=0.0))
    for a in np.linspace(rel, -360.0, 9):
        S.append(dict(launch_travel=0.0, launch_gear_deg=float(a), phase="launch_reset", wiper_deg=0.0))
    for d in np.arange(0.0, 320.0, 20.0):
        S.append(dict(launch_travel=0.0, launch_dart_fly=float(d), phase="launch_flight", wiper_deg=0.0))
    for d in np.linspace(0.0, STOP_TRAVEL, 9):
        S.append(dict(launch_travel=-float(d), launch_gear_deg=rel - 12.0, launch_dart_fly=float(d), phase="launch_stop", wiper_deg=0.0))
    return S


def first_tooth_table(P, rests):
    """D59. The sled rests `rest` mm ahead of its drawn home place (minus: behind it) when the big gear's first tooth comes round. For every
    rest place: the largest sudden push backwards (mm) the turning gear asks of the sled, beyond what its own turning gives. A smooth
    catch is about 0; tooth on tooth needs a jump of millimetres, that is a jam."""
    LA = _LA()
    G, n = LA.G, L(P)
    m, rb, p = n["m"], n["rb"], math.pi * n["m"]
    gear = G.sector_gear_2d(m, n["z_big"], n["n_present"], first_tooth_angle=n["fta"])
    rack = G.rack_2d(m, n["n_present"], back=7.0, dedendum=1.45).scale((1.0, -1.0))
    u0 = -p / 2 + n["n_lead"] * p
    st = 0.5
    arc = math.radians(st) * rb
    out = []
    for rest in rests:
        x, worst = -float(rest), 0.0
        for k in range(1, int(75.0 / st)):
            g = gear.rotate(-k * st)
            x1 = x
            while x1 < x + 8.0 and (g ^ rack.translate((u0 - x1, -n["w_rp"]))).area() > 1e-4:
                x1 += 0.1
            worst, x = max(worst, x1 - x - arc), x1
        out.append((float(rest), worst))
    return out


FIRST_TOOTH = (-2.5, 1.0)        # rest places (mm ahead of the drawn home) from which the first tooth has to catch smoothly


def slot_fits(P):
    """D69. Every rib and nose against every slot it may meet, printed 0.2 too fat on each face: [(what, mm of air left at the sides, over the
    top)], and the turning play of each pair in its nominal size, degrees."""
    B_ = _BR()
    e, out = B_.PRINT_ERR, []
    for (w, d), nose in zip(B_.CSK20_OSLOTS, B_.KEY_N):
        out.append((f"nose {nose:.2f} in the outer slot {w:g} x {d:g}", (w - nose) / 2 - e, B_.KEY_CREST - (B_.CSK20_OD / 2 - d) - e, math.degrees((w - nose) / 22.8)))
    for w, d in B_.CSK20_ISLOTS:
        out.append((f"rib in the slot of the bore {w:g} x {d:g}", (w - B_.RIB_W) / 2 - e, B_.CSK20_D / 2 + d - B_.RIB_CREST - e, math.degrees((w - B_.RIB_W) / 10.5)))
    return out


def checks(P, asm):
    """Numbers the audit does not see: the safety bar, the home place's tolerance, the bumpers' room."""
    fails = [f"{q[0]}: only {min(q[1:3]):.2f} mm of air when it prints 0.2 too fat" for q in slot_fits(P) if min(q[1:3]) < 0.02]
    n = L(P)
    bar = safety_bar_solid(P)
    rail = rail_rear_solid(P)
    cf = float(((getattr(P, "D51", None) or {})).get("cock_frac", 0.967))
    yk, sl = yoke_solid(P), sled_solid(P)
    v = (bar ^ rail).volume()
    if v > 1e-3:
        fails.append(f"safety bar cuts the rear rail ({v:.2f} mm3)")
    bar2 = bar_in_front_window(P)
    if (bar2 ^ rail).volume() > 1e-3:
        fails.append("safety bar does not go into the front window")
    for b, tr0, nm in ((bar, 209.5, "rear"), (bar2, 169.5, "front")):             # travel (mm) from which the bar has to go in
        for tr in np.linspace(tr0, n["stroke"], 6):
            M = tf.T(n["u_c_home"] - tr, 0, 0)
            v = (prim.place(yk, M) ^ b).volume() + (prim.place(sl, M) ^ b).volume()
            if v > 1e-3:
                fails.append(f"safety bar in the {nm} window touches the carriage at {tr:.0f} mm ({v:.2f} mm3)")
        M = tf.T(n["u_c_home"] - tr0 + 2.5, 0, 0)
        if (prim.place(yk, M) ^ b).volume() < 50.0:
            fails.append(f"safety bar in the {nm} window does not stop the carriage at {tr0 - 2.5:.0f} mm")
    for rest, j in first_tooth_table(P, np.linspace(FIRST_TOOTH[0], FIRST_TOOTH[1], 6)):
        if j > 0.6:
            fails.append(f"the big gear's first tooth jams when the sled rests {rest:+.1f} mm from home (jump {j:.1f} mm)")
    return fails


def loose(P):
    """Parts held with play on purpose (the audit counts them as touching up to this gap)."""
    return [("launch_winch_key_*", "launch_rail_rear", 0.3, "square block in its pocket"),
            ("launch_pin_yoke_*", "launch_carriage_yoke", 0.3, "spring pin in its hole"),
            ("launch_pin_gate_*", "launch_rail_front", 0.3, "spring pin in its hole")]


def grounded(P):
    return ["launch_side_l", "launch_side_r"]


def line_path(P, S):
    """Tether, WORLD frame spans: from the top of the drum straight on the line axis through the pusher hole to the dart's
    tail; over the sled's round nose when the dart is ahead and below."""
    LA = _LA()
    import winch as SC
    n = L(P)
    v = LA.kin(P, S)
    travel = v["launch_carriage"]
    g = LA.LN.geom(n)
    W = LA._rail_to_world(P, v["launch_rail"])
    spans, eye_w = SC.line_head(P, S)
    eye = tuple(tf.apply(tf.inv(W), np.array([eye_w]))[0])
    c = n["u_c_home"] - travel
    pusher = (c - YK_T, g["y_line"], g["w_line"])
    tail = np.array(dart_tie(P)["knot"]) + np.array((v.get("launch_dart", 0.0) - travel, 0.0, v.get("launch_dart_w", 0.0)))
    tip, ok = [pusher], {"launch_carriage_yoke", "launch_dart", "launch_line_p"}
    s_n, w_n, r_n = nose_axis()
    ur = c + s_n
    if tail[0] > ur + r_n:
        f = (ur - pusher[0]) / (tail[0] - pusher[0])
        if pusher[2] + f * (tail[2] - pusher[2]) < w_n + r_n + 1.5:
            a_d = min(90.0, LA._tangent_angle((ur, w_n), r_n, (tail[0], tail[2]), 1.0))
            tip += [(ur + r_n * math.cos(math.radians(a)), g["y_line"] * 0.0, w_n + r_n * math.sin(math.radians(a))) for a in np.linspace(90.0, a_d, 4)]
            ok.add("launch_carriage")
    tip.append(tuple(tail))
    slack = float(S.get("slack_mm", 0.0) or 0.0)
    if slack > 0.05:
        ew, pw = tf.apply(W, np.array([eye, pusher]))
        spans += [(np.array(LA.sag_points(ew, pw, slack)), {"winch_drum", "winch_line_pack"})]
    else:
        spans += [(tf.apply(W, np.array([eye, pusher])), {"winch_drum", "winch_line_pack"})]
    spans += [(tf.apply(W, np.array(tip)), ok)]
    return spans


# ------------------------------------------------------------------------------------------------ tools for the test stages
CRANK_R = 110.0                # arm of the hand crank: the hand clears the deck (165 below the axis) and the safety bar's grip
CRANK_T = 12.0
CRANK_Y = 82.0                 # rail y of the crank's inner face on the launcher: outside the spring pins (79.4)
CRANK_PIN_Z = 6.0              # one M3 x 8 from the side goes through the hub into the hex here and keeps the crank on
HAND_SCR_Y = 53.0              # and one through the extension's cup into the launch sleeve's hex


CRANK_TONGUE = dict(y=(-11.7, -9.5), root=16.0, tip=-27.0, nose=(-5.0, 0.0), r=7.55, top=2.7, gap=2.8)


def crank_tongue(bent=0.0):
    """D70: the springy tongue beside the crank's hole (cutter, tongue). Its nose clicks into the groove round the winch shaft's six sides, so the crank
    can not slide off even without its screw. To take it off: pull the round end of the tongue away from the hub. bent: the nose pushed out by so much."""
    from shapely.geometry import Point, Polygon, box as sbox
    from shapely.ops import unary_union
    t = CRANK_TONGUE
    (ya, yb), x1, x0 = t["y"], t["root"], t["tip"]
    ln = x1 - 0.5 * sum(t["nose"])
    sag = lambda x: 0.0 if x >= x1 else bent * min(((x1 - x) / ln) ** 2 * (3 - (x1 - x) / ln) / 2, 1.0) if x1 - x <= ln else bent * (1 + 1.5 * (x1 - x - ln) / ln)
    xs = np.linspace(x1 + 1.0, x0, 30)
    strip = Polygon([(x, yb - sag(x)) for x in xs] + [(x, ya - sag(x)) for x in xs[::-1]])
    strip = unary_union([strip, Point(x0, 0.5 * (ya + yb) - 0.8 - sag(x0)).buffer(3.2, 32)])
    cut = unary_union([sbox(-60.0, ya - t["gap"], x1 - 1.0, -8.0), Point(x1 - 1.0, 0.5 * (ya - t["gap"] + yb)).buffer(0.5 * (yb - ya + t["gap"]), 32), Point(x0, 0.5 * (ya + yb) - 0.8).buffer(6.5, 32)])
    n0, n1 = t["nose"]
    y_ = -yb                                                              # the nose from the side: (distance from the shaft's axis, height)
    pr = [(y_ + 1.0, 0.0), (y_ - 0.35, 0.0), (t["r"], (y_ - 0.35 - t["r"]) / 1.25), (t["r"], t["top"] - 0.25), (t["r"] + 0.25, t["top"]), (y_ + 1.0, t["top"])]
    nose = prim.place(prim.extrude(prim.poly_cs(pr), n1 - n0, z=0.0), np.array([[0, 0, 1, n0], [-1, 0, 0, -bent], [0, 1, 0, 0], [0, 0, 0, 1]], float))
    return cut, prim.extrude(_cs(strip), CRANK_T), nose


def crank_solid(P=None, bent=0.0):
    """Hand crank (PLA, prints flat, handle up): fits the winch's hex end and, with the extension, the launch sleeve's (there the tongue stays bent, bent = 0.95)."""
    af = HAND_HEX[2] + 2 * fits.SLIDE
    from shapely.geometry import Point, LineString
    from shapely.ops import unary_union
    r = CRANK_R
    a = unary_union([Point(0, 0).buffer(20.0, 64), LineString([(0, 0), (r, 0)]).buffer(9.0, 32), Point(r, 0).buffer(13.0, 48)])
    from shapely.geometry import box as sbox
    a = a.buffer(-6.0, 16).buffer(12.0, 16).buffer(-6.0, 16).union(sbox(4.0, -20.0, 25.0, -2.0).buffer(-3.0, 16).buffer(3.0, 16))      # D70: foot of the tongue
    cut, tongue, nose = crank_tongue(bent)
    c = prim.extrude(_cs(a), CRANK_T)
    rc = af / math.sqrt(3)
    c = c + prim.cyl(11.0, 72.0, x=r) + prim.cyl(11.0, 3.0, x=r, z=72.0 - 0.01, r2=8.0)
    c = c - _LA()._hex_prism(af, -1.0, CRANK_T + 1.0) - prim.cyl(rc + 0.8, 0.81, z=-0.01, r2=rc + 0.05) - prim.cyl(4.0, 90.0, x=r, z=3.0)
    c = c - (prim.extrude(_cs(cut), CRANK_T + 2.0, z=-1.0) ^ prim.box(-60.0, 40.0, -40.0, -8.7, -2.0, CRANK_T + 2.0)) + tongue + nose
    return c - prim.place(FF.m3_counterbore(14.0, head_depth=20.0 - af / 2 - 3.0, head_d=fits.M3_HEAD_WIDE_D, horizontal=True), tf.mul(tf.T(0, 20.0, CRANK_PIN_Z), _z_to((0, 1, 0))))


def crank_ext_solid(P=None):
    """Extension between the launch sleeve's hex and the hand crank (PLA, stands on its cup). Local z = rail y: a cup on
    the sleeve's hex, a round body, a shoulder at CRANK_Y, the same hex again for the crank."""
    LA = _LA()
    h0, h1, af = HAND_HEX
    ai = af + 2 * fits.SLIDE
    z0, zc = h0 + 0.4, h1 + 0.6
    rc = ai / math.sqrt(3)
    b = prim.cyl(14.5, CRANK_Y - z0, z=z0) + LA._hex_prism(af, CRANK_Y - 1.0, CRANK_Y + CRANK_T)
    b = b - LA._hex_prism(ai, z0 - 1.0, zc) - (LA._hex_prism(ai, zc - 0.01, zc + 12.0) ^ prim.cyl(rc + 0.05, rc - 2.0, z=zc - 0.02, r2=2.0).rotate((0, 0, 1.3)))
    b = b - prim.cyl(rc + 0.8, 0.81, z=z0 - 0.01, r2=rc + 0.05).rotate((0, 0, 1.3)) - prim.chamfer_ring(af / 2 + 0.95, CRANK_T, 1.0, z=CRANK_Y).rotate((0, 0, 1.3))
    b = b - prim.place(FF.m3_counterbore(8.0, head_depth=14.5 - ai / 2 - 3.0, head_d=fits.M3_HEAD_WIDE_D, horizontal=True), tf.mul(tf.T(0, 14.5, HAND_SCR_Y), _z_to((0, 1, 0))))
    return b - prim.cylY((fits.M3_TAP_D + fits.HOLE_HORIZ_EXTRA) / 2, -30.0, 30.0, x=0.0, z=CRANK_Y + CRANK_PIN_Z)


def crank_place(P, th=0.0):
    """Crank on the launcher -> rail frame, turned by th degrees round the main axis (0: arm along +u)."""
    return tf.mul(tf.Ry(th), np.array([[1, 0, 0, 0], [0, 0, 1, CRANK_Y], [0, -1, 0, 0], [0, 0, 0, 1]], float))


def ext_place(P, th=0.0):
    return tf.mul(tf.Ry(th), np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float))


DUMMY_G = 255.0


def dummy_dart_solid(P=None):
    """Dummy dart for the first shots (PLA, solid, standing on its tail face): the real dart's length, belly, tail face, the
    pods' width and height, and its mass (the flat top is cut where the mass comes out right). A hole in the tail where the
    real line goes in, and a window from the top for the knot."""
    J = dart_info(P)
    R_, z = J["R_OUT"], J["POD"]["z0"] + 9.35 + 0.05
    b0 = prim.cylX(R_, 26.0, J["L"]) + prim.place(prim.cyl(9.0, 26.0, r2=R_), tf.Ry(90))
    pods = []
    for sg in (1, -1):
        pods += [prim.cylX(9.35, 57.0, 88.3, y=sg * 23.0, z=z), prim.place(prim.cyl(9.35, 9.0, r2=0.5), tf.mul(tf.T(57.01, sg * 23.0, z), tf.Ry(-90))),
                 (prim.cylX(9.35, 88.2, 88.3, y=sg * 23.0, z=z) + prim.cylX(1.0, 108.5, 109.0, y=sg * 14.0, z=6.5)).hull()]      # grows out of the body: printable
    ly, lz = J["TIE"]["line_y"], J["TIE"]["line_z"]
    win = prim.box(130.0, 142.0, ly - 7.0, ly + 7.0, lz - 5.0, 40.0)
    win = win + prim.place(prim.box(-7.0 / math.sqrt(2) - 0.01, 7.0 / math.sqrt(2), -7.0 / math.sqrt(2), 7.0 / math.sqrt(2), lz - 5.0, 40.0), tf.mul(tf.T(130.0, ly, 0.0), tf.Rz(45.0)))
    cut = win + prim.cylX(1.7, 135.0, J["L"] + 1.0, y=ly, z=lz)

    def make(top):
        flat = prim.box(-1.0, 141.0, -40, 40, top, 60.0) + prim.place(prim.box(0, 40.0, -40, 40, 0, 40.0), tf.mul(tf.T(141.0 - 0.01, 0, top), tf.Ry(-45)))
        return prim.diff((b0 - flat) + prim.union(pods), [cut])
    lo, hi = 2.0, 20.9
    for _ in range(18):
        m = 0.5 * (lo + hi)
        if make(m).volume() / 1000.0 * 1.24 > DUMMY_G:
            hi = m
        else:
            lo = m
    return prim.tidy(make(0.5 * (lo + hi)))
