"""D51 build, revision D52: the SELF-CLUTCHING DRUM reel and the base integration (subsystem "winch").

D52 (base/spec/D51.md v3.0, DECISIONS D52): the spincast reel is replaced by a plain winch drum that clutches itself.
- The DRUM spins on its own shaft, axis along world y (parallel to the wiper shaft), behind the rail's rear end. Its
  centre sits R_MID under the LINE AXIS (rail y -3.5, w 82.2: parallel to the dart axis through the v35 tail knot), so
  the line leaves the TOP of the drum tangentially ON the line axis and runs dead straight through the yoke post hole and
  the pusher hole to the knot: no pulley, no bend. A narrow deep groove (10 wide, core r 20, 12 m to about r 29) keeps
  the small shifts from the pack radius and the line's sideways position to a few deg (the line check reports them).
- The CLUTCH: a thick SCREW COLLAR runs on a coarse 2-start right-hand thread (lead 36, 45 deg flanks) on the drum shaft,
  on the motor side of the drum. A light printed FINGER rubs the collar, so it lags the shaft and screws itself along
  the thread: motor BACKWARD drives it INTO the drum's 6 chunky dog teeth (wind, tow: the line pull drives it deeper,
  never out), motor FORWARD screws it OUT, so the drum is free for the shot. A second leaf of the same part rubs the
  drum flange rim: the light DRAG PAD that stops overrun after the shot.
- The DRIVE: plain spur gears m2.5, parallel axes: the coupler's bus gear 30T -> idler 76T -> drum gear 16T: the drum
  turns 1.875 x the wiper, in the wiper's sense (backward winds).
- NO SLACK AT THE SHOT: the launch sleeve's hex ring has PLAY_DEG of lost motion on the shaft hex (launch.py), so every
  forward run first turns the shaft up to PLAY_DEG with the big gear standing (the collar screws fully out in 29.3), and
  the fire is three stages: forward to the full-draw plateau, a last take-up there, then forward through the lost motion
  and the rest of the plateau to the release: the line is taut through the pusher hole when the dart goes, and the free
  drum spins up with it (no snatch).
Also here: the D51 end block (deck feet, the sleeve end bushing, the pad that fixes the rail), the drive bracket (deck
foot, the idler axle, the SW_INDEX block bosses), the Jetson Orin Nano tray on the deck front, drop(P) (the D50 parts
D51 leaves out) and the whole D51 build order.

Frames: world (x forward, y left, z up, origin on the main axis); rail (u, y, w) as launch.py. DRUM frame: origin on the
drum axis at world y 0, local z = world +y, local x = world x, local y = world -z (Rx(-90) from world); every drum-axis
part is modelled in it (its joint turns it about world +y).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from cad.lib import Part, Joint, Allow, Clearance, Mesh, prim, tf, fits   # noqa: E402

cylY, cylX, box, cyl = prim.cylY, prim.cylX, prim.box, prim.cyl

# ------------------------------------------------------------------------------------------------ design numbers
DECK_T = 6.0                  # foot flange thickness on the deck
M_G = 2.5                     # spur module of the reel drive (fat teeth)
Z_BUS, Z_IDLER, Z_DRUM = 30, 76, 16
RATIO = Z_BUS / Z_DRUM        # drum turns per wiper turn (1.875), same sense as the wiper (two meshes)
GEAR_Y = (36.0, 48.0)         # idler and drum gear face 12 (the coupler's bus gear is y 40..48, face 8)
BR_Y = (48.5, 53.5)           # drive bracket plate, 0.5 in front of the gears
U_D = -236.0                  # drum centre, rail u: the flanges stay behind the cocked yoke
R0, WG = 20.0, 10.0           # core radius, groove width
LINE_M, LINE_A = 12.0, 1.15   # line on the drum (m) and its packed area per mm (1 mm braid)
R_FULL = math.sqrt(R0 ** 2 + LINE_M * 1000.0 * LINE_A / (math.pi * WG))      # about 29.0
R_MID = 0.5 * (R0 + R_FULL)   # the line axis is tangent at the mid pack radius
FL_T = 2.5
R_FL = R_FULL + 2.5           # flange radius
HUB_RI = 12.25                # drum hub bore on the d24 journal
HEX_AF = 28.0                 # drum hub hex under the dog ring (torque from the dog ring into the drum)
DOG_N, DOG_H, DOG_DEG = 6, 5.0, 25.0     # 6 chunky dog teeth, 5 tall, 25 deg wide (35 deg gaps: 5 deg each side)
DOG_R = (16.8, 21.8)
TRAVEL, ENGAGE = 5.5, 4.5     # collar travel; dog overlap when in
COLLAR_L, COLLAR_R = 18.0, 23.0
LEAD, STARTS = 36.0, 2        # 2-start right-hand thread, lead 36 (pitch 18), 45 deg flanks
R_MAJ, R_MIN = 12.0, 9.0      # thread d24 / d18
CREST_W = 6.0                 # thread crest width (root width 12, root gap 6 at pitch 18)
THREAD_CR, THREAD_CN = 0.4, 0.3   # collar thread: radial clearance at crest and root, normal flank clearance
CLUTCH_DEG = TRAVEL / LEAD * 360.0 / RATIO   # wiper deg to screw the collar fully in or out (29.3)
PLAY_DEG = 36.0               # lost motion in the launch sleeve hex ring (params cock_steps.play_deg)
SHAFT_R = 9.0                 # d18 journals
FAR_R = 12.0                  # d24 far journal
SHOULDER_R = 17.0
BUSH = 0.2                    # radial running clearance of the plain bushings


def line_plane_y(P):
    import launch as LA
    import launch_line as LN
    return LA.L(P)["Y0"] + LN.geom(LA.L(P))["y_line"]


def Y_(P):
    """World y stations along the drum shaft (motor side to far side)."""
    yl = line_plane_y(P)
    y = dict(line=yl)
    y["groove"] = (yl - WG / 2, yl + WG / 2)
    y["fl_near"] = (y["groove"][0] - FL_T, y["groove"][0])       # dog ring flange (groove face at fl_near[1])
    y["fl_far"] = (y["groove"][1], y["groove"][1] + FL_T)
    y["droot"] = y["fl_near"][0] - 2.5                          # dog disk -y face = the drum dogs' roots
    y["dtip"] = y["droot"] - DOG_H
    y["hub_far"] = y["fl_far"][1]                               # the hub ends flush with the far flange (prints on it)
    y["c_in"] = y["droot"] - (DOG_H - ENGAGE) - DOG_H            # collar dog roots when in (tips 0.5 short of the drum's)
    y["c_out"] = y["c_in"] - TRAVEL
    y["stop"] = y["c_out"] - COLLAR_L                           # collar -y face when out
    y["mid"] = (y["stop"] - 0.3 - 6.0, y["stop"] - 0.3)         # mid cheek: its +y face is the collar's out-stop
    y["gear_cheek"] = (GEAR_Y[1] + 1.0, GEAR_Y[1] + 7.0)
    y["thread"] = (y["stop"] + 0.5, y["c_in"] + 0.5)
    y["shoulder"] = (y["hub_far"] + 0.5, y["hub_far"] + 4.5)
    y["cone"] = (y["shoulder"][1], y["shoulder"][1] + (SHOULDER_R - FAR_R))
    y["far"] = (y["cone"][1] + 1.0, y["cone"][1] + 7.0)          # far cheek (the bushing ring in its d35 bore)
    y["shaft_end"] = y["far"][1] + 2.5
    return y


_N = {}


def N(P):
    key = id(P)
    if key in _N:
        return _N[key]
    import launch as LA
    import launch_line as LN
    d51 = getattr(P, "D51", None) or {}
    lay = getattr(P, "LAYOUT", {}) or {}
    ln = LA.L(P)
    g = LN.geom(ln)
    pitch = float(d51.get("pitch_deg", 34.0))
    W = LA._rail_to_world(P, pitch)
    n = dict(deck_z=float(lay.get("deck_top_z", -165.0)), pitch=pitch, W=W, y_axis=float(g["y_line"]),
             w_axis=float(g["w_line"]), u_track0=ln["u_track0"], Y0=ln["Y0"])
    n["cp"], n["sp"] = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    n["u_dir"] = np.array([n["cp"], 0.0, n["sp"]])
    n["w_dir"] = np.array([-n["sp"], 0.0, n["cp"]])
    n["w_d"] = n["w_axis"] - R_MID                                         # drum centre, rail w
    dw = tf.apply(W, np.array([[U_D, 0.0, n["w_d"]]]))[0]
    n["d"] = (float(dw[0]), float(dw[2]))                                  # drum axis, world (x, z)
    n["Md"] = tf.mul(tf.T(n["d"][0], 0.0, n["d"][1]), tf.Rx(-90))         # drum frame -> world
    n["y"] = Y_(P)
    # idler on the bus gear and the drum gear: two-circle intersection, the higher one
    from cad.lib import gears
    a = gears.center_distance(M_G, Z_BUS, Z_IDLER)
    b = gears.center_distance(M_G, Z_IDLER, Z_DRUM)
    D = np.array(n["d"])
    dd = float(np.linalg.norm(D))
    e = D / dd
    nn = np.array([-e[1], e[0]])
    xa = (a * a - b * b + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, a * a - xa * xa))
    cands = [xa * e + s * h * nn for s in (1, -1)]
    I = max(cands, key=lambda p: p[1])
    n["i"] = (float(I[0]), float(I[1]))
    n["Mi"] = tf.mul(tf.T(n["i"][0], 0.0, n["i"][1]), tf.Rx(-90))
    n["cd_bi"], n["cd_id"] = a, b
    n["u_block"] = ln["u_track0"] - LN.D51_BLOCK[0]                       # rail-rear block rear face
    _N[key] = n
    return n


# ------------------------------------------------------------------------------------------------ the thread
def _w_screw(r):
    """Axial width of the shaft's thread ridge at radius r: crest 6 at r 12, 45 deg flanks, root 12 at r 9."""
    return CREST_W + 2.0 * (R_MAJ - r)


def thread_solid(z0, z1, hole=False):
    """The 2-start right-hand thread (lead 36, 45 deg flanks) from z0 to z1 in the drum frame, phase tied to z = 0
    (cad.lib.screw: the section turns +360 / lead per mm). hole=True: the collar's thread hole (the screw grown by the
    radial and normal clearances)."""
    from cad.lib import screw
    if hole:
        dn = 2.0 * THREAD_CN / math.cos(math.radians(45.0))
        cs = screw.thread_cs(R_MIN + THREAD_CR, R_MAJ + THREAD_CR, lambda r: _w_screw(r) + dn, LEAD, STARTS)
    else:
        cs = screw.thread_cs(R_MIN, R_MAJ, _w_screw, LEAD, STARTS)
    return screw.helix_extrude(cs, z1 - z0, LEAD, z0=z0, step_deg=3.0)


def _dogs(z_root, z_tip, phase_deg):
    """DOG_N dog teeth (drum frame), axial driving faces, from z_root to z_tip, centred at phase + k * 360/N; the tips
    carry a 0.8 mm chamfer on both corners (they find the gaps)."""
    r0, r1 = DOG_R
    lo, hi = sorted((z_root, z_tip))
    tip_hi = z_tip > z_root
    out = []
    for k in range(DOG_N):
        c = phase_deg + k * 360.0 / DOG_N
        ch = 0.8 / (0.5 * (r0 + r1))                         # tip chamfer (rad at the mean radius)
        a0, a1 = c - DOG_DEG / 2, c + DOG_DEG / 2
        aa = np.radians(np.linspace(a0, a1, 14))
        ring = [(r1 * math.cos(t), r1 * math.sin(t)) for t in aa] + [(r0 * math.cos(t), r0 * math.sin(t)) for t in aa[::-1]]
        body = prim.extrude(prim.poly_cs(ring), hi - lo - 0.8, z=lo if tip_hi else lo + 0.8)
        aa2 = np.radians(np.linspace(a0 + math.degrees(ch), a1 - math.degrees(ch), 14))
        ring2 = [(r1 * math.cos(t), r1 * math.sin(t)) for t in aa2] + [(r0 * math.cos(t), r0 * math.sin(t)) for t in aa2[::-1]]
        tip = prim.extrude(prim.poly_cs(ring2), 0.81, z=hi - 0.81 if tip_hi else lo)
        out += [body, tip]
    return prim.union(out)


DRUM_DOG_PHASE = 360.0 / DOG_N / 2       # drum dogs sit between the collar dogs (collar dogs at 0 + k 60)


# ------------------------------------------------------------------------------------------------ parts (drum frame)
def shaft_solid(P):
    """Drum shaft (PPA-CF, 100 percent, printed STANDING on its far journal end: the 45 deg screw and the 45 deg cone
    under the thrust shoulder print without support): D end for the gear, d18 journals in the gear cheek and the mid
    cheek, the 2-start screw under the collar, d24 journal under the drum, the d34 thrust shoulder, the d24 far journal."""
    y = N(P)["y"]
    g0 = GEAR_Y[0] - 0.5
    s = [cyl(SHAFT_R, y["thread"][0] - g0 + 0.01, z=g0),
         thread_solid(*y["thread"]),
         cyl(R_MAJ - 0.05, y["shoulder"][0] - y["thread"][1] + 0.02, z=y["thread"][1] - 0.01),
         cyl(SHOULDER_R, y["shoulder"][1] - y["shoulder"][0], z=y["shoulder"][0]),
         cyl(SHOULDER_R, y["cone"][1] - y["cone"][0], z=y["cone"][0], r2=FAR_R),
         cyl(FAR_R, y["shaft_end"] - y["cone"][1] + 0.01, z=y["cone"][1] - 0.01)]
    sh = prim.union(s)
    sh = sh - box(SHAFT_R - 1.0, SHAFT_R + 1.0, -12, 12, g0 - 1.0, GEAR_Y[1] + 0.5)     # D flat for the gear
    return sh


def gear_solid(P):
    from cad.lib import gears
    g = gears.spur_gear(M_G, Z_DRUM, GEAR_Y[1] - GEAR_Y[0]).translate((0, 0, GEAR_Y[0]))
    g = g - cyl(SHAFT_R + 0.1, 20, z=GEAR_Y[0] - 1)
    return g + box(SHAFT_R - 0.9, SHAFT_R + 0.5, -5.0, 5.0, GEAR_Y[0], GEAR_Y[1])       # the D onto the shaft flat


def collar_solid(P):
    """Screw collar (PPA-CF, 100 percent, printed on its -y face: thread axis vertical, no support): r 23 x 18, the
    internal 2-start thread (0.4 radial, 0.3 flank clearance), 6 dog teeth 5 tall on its drum face."""
    y = N(P)["y"]
    z0, z1 = y["c_in"] - COLLAR_L, y["c_in"]
    c = cyl(COLLAR_R, COLLAR_L, z=z0) + _dogs(z1 - 0.01, z1 + DOG_H, 0.0)
    c = c - thread_solid(z0 - 1.0, z1 + DOG_H + 1.0, hole=True)
    c = c - prim.chamfer_ring(COLLAR_R + 0.01, 1.0, 1.0, z=z0, top=False)
    return c


def drum_solid(P):
    """Drum (PPA-CF, printed on its far flange: everything above it is smaller): far flange r 31.5, core r 20 (the hub
    wall, light), the hex under the dog ring, d24.5 bore on the shaft journal, the line anchor hole."""
    y = N(P)["y"]
    parts = [cyl(R0, WG + 0.01, z=y["groove"][0]),
             cyl(R_FL, FL_T, z=y["fl_far"][0]),
             _hex(HEX_AF, y["droot"], y["groove"][0] + 0.01)]
    d = prim.union(parts) - cyl(HUB_RI, y["hub_far"] - y["droot"] + 10, z=y["droot"] - 5)
    d = d - cylX(1.0, R0 - 4.0, R0 + 1.0, y=0.0, z=y["line"])                    # line anchor hole (a stopper knot inside)
    d = d - box(R0 - 7.0, R0 - 3.0, -3.0, 3.0, y["line"] - 3.0, y["line"] + 3.0)  # knot pocket
    return d


def _hex(af, z0, z1):
    r = af / math.sqrt(3.0)
    pts = [(r * math.cos(math.radians(30 + 60 * k)), r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    return prim.extrude(prim.poly_cs(pts), z1 - z0, z=z0)


def dog_ring_solid(P):
    """Dog ring (PPA-CF, printed on its groove face): the near flange r 31.5 and the dog disk with 6 dog teeth 5 tall,
    a hex bore on the drum's hub hex (the torque), pressed on and glued with CA; the collar's thrust pushes it home."""
    y = N(P)["y"]
    zr = y["droot"]
    r = prim.union([cyl(R_FL, FL_T, z=y["fl_near"][0]),
                    cyl(DOG_R[1] + 1.2, y["fl_near"][0] - zr + 0.01, z=zr),
                    _dogs(zr + 0.01, y["dtip"], DRUM_DOG_PHASE)])
    return r - _hex(HEX_AF + 0.3, zr - 6.0, y["fl_near"][1] + 1.0)


def pack_solid(P, r_pack=None):
    y = N(P)["y"]
    r = R_MID if r_pack is None else r_pack
    return prim.tube(r, R0 + 0.05, WG - 0.4, z=y["groove"][0] + 0.2)


def idler_solid(P):
    """Idler 76T m2.5 face 12 (PPA-CF): full-face rim and hub, a 6 mm spoked web (light), d16.4 bore on the PPA-CF
    axle pin; prints web down."""
    from cad.lib import gears
    from shapely.geometry import Point, Polygon
    g = gears.spur_gear(M_G, Z_IDLER, GEAR_Y[1] - GEAR_Y[0])
    rr = M_G * Z_IDLER / 2 - 1.25 * M_G - 5.0
    win = []
    for k in range(6):
        a = math.radians(30.0 + 60.0 * k)
        ring = Point(0, 0).buffer(rr, 96).difference(Point(0, 0).buffer(20.0, 64))
        sector = Polygon([(0, 0), (200 * math.cos(a - 0.36), 200 * math.sin(a - 0.36)),
                          (200 * math.cos(a + 0.36), 200 * math.sin(a + 0.36))])
        win.append(prim.extrude(prim.shapely_cs(ring.intersection(sector).buffer(-3.0, 16)), 20, z=-2))
    face = GEAR_Y[1] - GEAR_Y[0]
    web = prim.tube(rr + 0.5, 20.5, face - IDLER_WEB + 0.01, z=IDLER_WEB)     # leaves the web z 0..6 (y 36..42)
    g = g - prim.union(win) - web - cyl(8.2, 20, z=-2)
    return g.translate((0, 0, GEAR_Y[0]))


IDLER_WEB = 6.0               # idler web thickness at the motor side (rim and hub keep the full face)


AXLE_Y = (GEAR_Y[0] - 3.5, BR_Y[1] + 6.0)


def idler_axle_solid(P):
    """Idler axle pin (PPA-CF, 100 percent, printed lying on a 0.6 flat): d16, head d24 behind the idler, pressed into
    the bracket plate and its boss (a drop of CA)."""
    a = cyl(8.0, AXLE_Y[1] - (GEAR_Y[0] - 0.5), z=GEAR_Y[0] - 0.5) + cyl(12.0, 3.0, z=AXLE_Y[0])
    return a - box(-20, 20, -20, -7.4, AXLE_Y[0] - 1, AXLE_Y[1] + 1)          # one flat along pin and head (the bed)


def bushing_solid(P):
    """Far bushing ring (PPA-CF): OD 34.8 in the far cheek's d35 bore (the shaft's d34 shoulder passes it when the
    shaft goes in), ID 24.4 on the far journal, flange with 2 x M3 x 8 into the cheek."""
    y = N(P)["y"]
    f0, f1 = y["far"]
    b = cyl(17.4, f1 - f0, z=f0) + cyl(23.0, 2.0, z=f1)
    b = b - cyl(FAR_R + BUSH, 20.0, z=f0 - 1.0)
    for a in BUSH_SCREW_DEG:
        b = b - cyl(1.7, 4.0, x=20.2 * math.cos(math.radians(a)), y=20.2 * math.sin(math.radians(a)), z=f1 - 1.0)
    return b


BUSH_SCREW_DEG = (0.0, 180.0)


# ------------------------------------------------------------------------------------------------ frame on the rail block
def _rail_poly(pts_uw, y0, y1, W):
    """Extrude a (u, w) polygon across rail y0..y1 and place it in the world (rail frame -> world)."""
    from shapely.geometry import Polygon
    pg = Polygon(pts_uw) if not hasattr(pts_uw, "exterior") else pts_uw
    s = prim.extrude(prim.shapely_cs(pg), y1 - y0, z=0.0)                    # (x=u, y=w, z=y)
    M = np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    return prim.place(s, tf.mul(W, M))


def _rail_axis(n, d):
    """Rotation taking local z to the rail direction d ('u' or 'w'), world."""
    M = np.eye(4)
    if d == "u":
        M[:3, 2], M[:3, 0] = n["u_dir"], n["w_dir"]
    else:
        M[:3, 2], M[:3, 0] = n["w_dir"], n["u_dir"]
    M[:3, 1] = np.cross(M[:3, 2], M[:3, 0])
    return M


BAR_W = (-50.0, -40.0)        # finger bar under the drum, rail w relative to the drum axis
BAR_U = 8.0                   # half width (rail u)
FINGER_SCREWS = (104.0, 138.0)    # world y of the 2 x M3 x 10 from under the bar into the finger base


def frame_profile(P):
    from shapely.geometry import Point, Polygon
    n = N(P)
    ub, wd = n["u_block"], n["w_d"]
    plate = Polygon([(ub - 5.0, 24.0), (ub, 24.0), (ub, 58.0), (ub - 5.0, 58.0)])
    boss = Point(U_D, wd).buffer(15.0, 64)
    bar = Polygon([(U_D - BAR_U, wd + BAR_W[0]), (U_D + BAR_U, wd + BAR_W[0]), (U_D + BAR_U, wd + BAR_W[1]),
                   (U_D - BAR_U, wd + BAR_W[1])])
    return plate.union(boss).union(bar).convex_hull


def frame_solid(P):
    """Drum frame (PLA, one print, on its rear plate face): the rear plate on the rail-rear block (4 x M3 x 20 from the
    block's front face, the D51 holes), the gear cheek (shaft bushing beside the gear), the mid cheek (shaft bushing and
    the collar's out-stop face), the far cheek (the bushing ring's d35 seat) and the finger bar between the mid and far
    cheeks. World solid."""
    import launch_line as LN
    n = N(P)
    y = n["y"]
    W, Y0 = n["W"], n["Y0"]
    ub, wd = n["u_block"], n["w_d"]
    rp = [(ub - 5.0, 24.0), (ub, 24.0), (ub, 58.0), (ub - 5.0, 58.0)]
    prof = frame_profile(P)
    s = [_rail_poly(rp, y["gear_cheek"][0] - Y0, LN.D51_BLOCK[1], W)]
    for k in ("gear_cheek", "mid", "far"):
        s.append(_rail_poly(prof, y[k][0] - Y0, y[k][1] - Y0, W))
    bar = [(U_D - BAR_U, wd + BAR_W[0]), (U_D + BAR_U, wd + BAR_W[0]), (U_D + BAR_U, wd + BAR_W[1]), (U_D - BAR_U, wd + BAR_W[1])]
    s.append(_rail_poly(bar, y["mid"][1] - Y0 - 1.0, y["far"][0] - Y0 + 1.0, W))
    f = prim.union(s)
    Md = n["Md"]
    f = f - prim.place(cyl(SHAFT_R + BUSH, y["mid"][1] - y["gear_cheek"][0] + 2.0, z=y["gear_cheek"][0] - 1.0), Md)
    f = f - prim.place(cyl(17.5, y["far"][1] - y["far"][0] + 2.0, z=y["far"][0] - 1.0), Md)
    # the drum, collar and dog ring sweep: nothing of the frame inside r 33 between the cheeks
    f = f - prim.place(cyl(R_FL + 1.5, y["far"][0] - y["mid"][1] - 0.02, z=y["mid"][1] + 0.01), Md)
    for a in BUSH_SCREW_DEG:                                   # bushing ring screws, tapped
        p = (20.2 * math.cos(math.radians(a)), 20.2 * math.sin(math.radians(a)))
        f = f - prim.place(cyl(1.25, 9.0, x=p[0], y=p[1], z=y["far"][1] - 8.0), Md)
    for (yy, ww) in LN.D51_SCREWS:                             # 4 x M3 x 20 from the block front, tapped d2.5
        p = tf.apply(W, np.array([[ub - 2.5, yy, ww]]))[0]
        f = f - prim.place(cyl(1.25, 12.0, z=-6.0), tf.mul(tf.T(*p), _rail_axis(n, "u")))
    for yy in FINGER_SCREWS:                                   # finger screws from below: clearance and counterbore
        p = tf.apply(W, np.array([[U_D, yy - Y0, wd + BAR_W[0]]]))[0]
        M = tf.mul(tf.T(*p), _rail_axis(n, "w"))
        f = f - prim.place(cyl(1.7, 12.0, z=-1.0), M) - prim.place(cyl(3.1, 3.4, z=-1.0), M)
    return f


FIN_T = 0.8                   # finger leaf thickness (PPA-CF): k about 4 to 5 N/mm


def finger_profile(P):
    """The finger's side profile in (world y, rail w relative to the drum axis): the base on the bar, the COLLAR leaf (a
    cantilever strip 12.8 long, its riser beside the dog ring, its pad under the collar land common to both collar
    positions) and the DRAG PAD leaf (strip 11.8 long from a riser under the dog ring flange, pad under the far flange
    rim). Drawn installed with 0.1 mm of preload; the leaves (k about 4 and 5 N/mm) take 0.2 / 0.3 mm more when their
    screws are tight: about 0.8 N on the collar, 1.5 N on the rim (base/physics/d51.py strength.finger)."""
    from shapely.geometry import box as sbox
    from shapely.ops import unary_union
    y = N(P)["y"]
    b0 = BAR_W[1]
    land = (y["c_in"] - COLLAR_L + 3.0, y["c_out"] - 3.0)         # collar land common to in and out
    yc = 0.5 * (land[0] + land[1])
    top_c = -COLLAR_R + 0.1
    strip_c = top_c - 3.2 - FIN_T
    base = sbox(y["mid"][1] + 0.8, b0, y["fl_far"][1] + 2.0, b0 + 5.0)
    riser_c = sbox(y["dtip"] + 0.5, b0 + 4.99, y["dtip"] + 3.5, strip_c + FIN_T)
    leaf_c = sbox(yc - 4.0, strip_c, y["dtip"] + 3.5, strip_c + FIN_T)
    pad_c = sbox(yc - 3.0, strip_c + FIN_T - 0.01, yc + 3.0, top_c)
    top_d = -R_FL + 0.1
    strip_d = top_d - 1.2 - FIN_T
    yf = 0.5 * (y["fl_far"][0] + y["fl_far"][1])
    riser_d = sbox(y["fl_near"][0] + 0.5, b0 + 4.99, y["fl_near"][1] - 0.5, strip_d + FIN_T)
    leaf_d = sbox(y["fl_near"][0] + 0.5, strip_d, yf + 1.0, strip_d + FIN_T)
    pad_d = sbox(yf - 0.9, strip_d + FIN_T - 0.01, yf + 0.9, top_d)
    return unary_union([base, riser_c, leaf_c, pad_c, riser_d, leaf_d, pad_d])


def finger_solid(P):
    """Finger and drag pad (PPA-CF, one print lying on its side: the leaves are 0.8 walls in the layer plane): base on
    the frame bar (2 x M3 x 10 from below, tapped), the COLLAR leaf (its pad makes the collar lag the shaft, so the screw
    moves it: BACKWARD in, FORWARD out; about 0.8 N) and the DRAG PAD leaf on the far flange rim (holds the free drum,
    stops its overrun after landing; about 1.5 N). World solid."""
    n = N(P)
    W, Y0, wd = n["W"], n["Y0"], n["w_d"]
    pr = finger_profile(P)
    # profile (y, w_rel) -> extrude along u (U_D - 4 .. U_D + 4): build in a local (y, w) plane and map to the rail frame
    s = prim.extrude(prim.shapely_cs(pr), 8.0, z=0.0)                       # local x = y, local y = w_rel, local z = u
    M = np.array([[0, 0, 1, U_D - 4.0], [1, 0, 0, -Y0], [0, 1, 0, wd], [0, 0, 0, 1]], float)
    f = prim.place(s, tf.mul(W, M))
    for yy in FINGER_SCREWS:
        p = tf.apply(W, np.array([[U_D, yy - Y0, wd + BAR_W[1]]]))[0]
        f = f - prim.place(cyl(1.25, 6.0, z=-1.0), tf.mul(tf.T(*p), _rail_axis(n, "w")))
    return f


# ------------------------------------------------------------------------------------------------ drive bracket (deck)
BR_X = (-160.0, 54.46)        # foot from behind the idler to the SW_INDEX leg (the Jetson tray sits between, under it)
BR_FOOT_X = (-160.0, -47.0)   # deck foot (y 41.5..55), clear of the bay (y 60) and of the Jetson tray (x -45.2)


def bracket_geom(P):
    import drum as DR
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    n = N(P)
    g = DR.G(P)
    dz = n["deck_z"]
    xi, zi = n["i"]
    idx = [(float(x), -float(yy)) for (x, yy) in DR.idx_block_holes(g)]
    ix = idx[0][0]
    f0, f1 = BR_FOOT_X
    shapes = [Polygon([(f0, dz), (f1, dz), (f1, dz + 28.0), (f0, dz + 28.0)]),
              Polygon([(f0 + 10.0, dz + 27.0), (f1 - 5.0, dz + 27.0), (xi + 10.0, zi), (xi - 10.0, zi)]),
              Point(xi, zi).buffer(15.0, 64),
              Polygon([(xi, zi - 12.0), (ix + 5.0, idx[1][1] - 6.0), (ix + 5.0, idx[0][1] + 6.0), (xi, zi + 12.0)])]
    shapes += [Point(x, z).buffer(7.5, 48) for (x, z) in idx]
    plate = unary_union(shapes).difference(Point(0.0, 0.0).buffer(24.0, 128)).buffer(0.4, 16).buffer(-0.4, 16)
    return dict(plate=plate, idx=idx, ix=ix)


def bracket_solid(P):
    """Drive bracket (PLA, world): plate y 48.5..53.5 in front of the gears with the idler axle bore and boss, the two
    SW_INDEX block bosses behind the plate (2 x M3 x 20 from the front, tapped into the block), an arm over the Jetson,
    a deck foot in front of the bay (4 x M3 x 10 into deck inserts)."""
    import drum as DR
    from cad.lib import fasteners
    n = N(P)
    g = DR.G(P)
    b0, b1 = BR_Y
    dz = n["deck_z"]
    xi, zi = n["i"]
    G_ = bracket_geom(P)

    def ext_y(poly, y0, y1):
        return prim.place(prim.extrude(prim.shapely_cs(poly), y1 - y0, z=0.0), tf.mul(tf.T(0, y1, 0), tf.Rx(90)))
    s = [ext_y(G_["plate"], b0, b1), cylY(14.0, b1 - 0.01, b1 + 5.5, x=xi, z=zi)]
    for (x, z) in G_["idx"]:
        s.append(cylY(4.5, g["brI2"][0], b1, x=x, z=z))
    f0, f1 = BR_FOOT_X
    s.append(box(f0, f1, b0 - 7.0, b1 + 1.5, dz, dz + DECK_T))
    s.append(box(f0, f1, b1 - 0.01, b1 + 1.5, dz, dz + 20.0))
    b = prim.union(s)
    b = b - cylY(8.0 + 0.05, b0 - 1.0, b1 + 7.0, x=xi, z=zi)                   # idler axle press bore d16.1
    for (x, z) in G_["idx"]:
        b = b - cylY(1.7, g["brI2"][0] - 1.0, b1 + 1.0, x=x, z=z)
    for (x, yy) in bracket_deck_holes(P):
        b = b - fasteners.m3_counterbore(DECK_T + 1.0).translate((x, yy, dz + DECK_T))
        b = b - prim.cyl(3.3, 30.0, x=x, y=yy, z=dz + DECK_T - 1.0)
    return b


def bracket_deck_holes(P):
    b0, b1 = BR_Y
    f0, f1 = BR_FOOT_X
    return [(f0 + 7.0, b0 - 3.5), (f0 + 7.0, b1 - 1.5), (f1 - 8.0, b0 - 3.5), (0.5 * (f0 + f1), b0 - 3.5)]


# ------------------------------------------------------------------------------------------------ Jetson on the deck
JET = (103.0, 90.5, 35.0)     # Orin Nano developer kit envelope with its fan (y long side x x short side, height)
JET_X = (-43.2, 47.3)         # short side along x, the port edge 13 mm from the deck front (rover bolts in front of it)
JET_Y = (-55.0, 48.0)         # on the motor side of the deck front, under the motor plate (its edge 27 above)


def jetson_tray_solid(P):
    """Jetson tray (PLA): 3 mm floor with a 10 mm rim, open at the port edge (+x) so every plug stays reachable from the
    deck front, cable slot in the +y rim towards the bay's USB; 4 x M3 x 10 into deck inserts."""
    from cad.lib import fasteners
    dz = N(P)["deck_z"]
    x0, x1 = JET_X[0] - 2.0, JET_X[1] + 2.0
    y0, y1 = JET_Y[0] - 2.0, JET_Y[1] + 2.0
    t = box(x0, x1, y0, y1, dz, dz + 3.0) + box(x0, x1, y0, y1, dz, dz + 13.0)
    t = t - box(x0 + 2.0, x1 + 1.0, y0 + 2.0, y1 - 2.0, dz + 3.0, dz + 14.0)    # the port edge stays open
    t = t - box(-40.0, -15.0, y1 - 3.0, y1 + 1.0, dz + 3.0, dz + 14.0)           # USB cable out to the bay (+y)
    for (x, yy) in jetson_deck_holes(P):
        t = t - fasteners.m3_counterbore(4.0).translate((x, yy, dz + 3.0))
    return t


def jetson_solid(P):
    dz = N(P)["deck_z"]
    j = box(JET_X[0], JET_X[1], JET_Y[0], JET_Y[1], dz + 3.0, dz + 3.0 + 22.0)
    j = j + box(JET_X[0] + 8.0, JET_X[1] - 8.0, JET_Y[0] + 10.0, JET_Y[1] - 10.0, dz + 3.0 + 21.99, dz + 3.0 + JET[2])
    return j


def jetson_deck_holes(P):
    return [(JET_X[0] + 8.0, JET_Y[0] + 8.0), (JET_X[0] + 8.0, JET_Y[1] - 8.0), (JET_X[1] - 8.0, JET_Y[0] + 8.0),
            (JET_X[1] - 8.0, JET_Y[1] - 8.0)]


# ------------------------------------------------------------------------------------------------ end block (D51)
EB_Y = (174.5, 184.0)          # end block plate: outboard of the rail's flange plates (y 174), the old strut plane
SLEEVE_END_Y = 182.0           # D51 launch sleeve outer end (bushing y 174.5..182, thrust lip 182..184)
FOOT_Y0 = 152.0                # deck foot and ribs on the inner side (D52: from y 152, the Jetson tray ends at 151)
PAD_U = (100.0, 130.0)         # rail pad (the old aim lug bolting plate) and its 2 x M3 at u 107 / 123, w 41
PAD_W = (32.0, 48.0)
TOWER_XZ = ((14.0, -16.0), (40.0, 12.0))   # where the bar leaves the tower (world x, z box)


def end_block_solid(P):
    """End block and strut in one plate (world, y 174.5..184): the tower round the launch sleeve end (d20 bushing, thrust
    lip at y 182, spigot clearance) on a deck foot (4 x M3 into deck inserts, foot and ribs inboard), a straight bar up to
    the pad on the rail's outer wall (rail u 100..130, w 32..48; 2 x M3 x 20 into the wall pilots at the old aim lug
    holes). Fixes the rail at the D51 pitch and carries the sleeve end."""
    import launch as LA
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from cad.lib import fasteners
    n = N(P)
    dz = n["deck_z"]
    ln = LA.L(P)
    W = LA._rail_to_world(P, n["pitch"])
    y_w = ln["Y0"] + ln["y_wall1"]
    pad_r = [(PAD_U[0], PAD_W[0]), (PAD_U[1], PAD_W[0]), (PAD_U[1], PAD_W[1]), (PAD_U[0], PAD_W[1])]
    pad_xz = [tuple(tf.apply(W, np.array([[u, 0.0, w]]))[0][[0, 2]]) for u, w in pad_r]
    lo = TOWER_XZ
    pu = tuple(tf.apply(W, np.array([[112.0, 0.0, 30.0]]))[0][[0, 2]])
    a = np.array(pu)
    bpt = np.array(((lo[0][0] + lo[1][0]) / 2, (lo[0][1] + lo[1][1]) / 2))
    v = (a - bpt) / np.linalg.norm(a - bpt)
    nrm = np.array((-v[1], v[0])) * 7.0
    bar = Polygon([tuple(bpt + nrm), tuple(a + nrm), tuple(a - nrm), tuple(bpt - nrm)])
    tower = Polygon([(-26.0, dz), (42.0, dz), (42.0, 14.0), (-26.0, 14.0)])
    poly = unary_union([Polygon(pad_xz), bar, tower]).buffer(0.4, 16).buffer(-0.4, 16)
    st = prim.place(prim.extrude(prim.shapely_cs(poly), EB_Y[1] - EB_Y[0], z=0.0), tf.mul(tf.T(0, EB_Y[1], 0), tf.Rx(90)))
    pad3 = prim.place(prim.extrude(prim.shapely_cs(Polygon(pad_xz).buffer(-0.3, join_style=2)), EB_Y[0] + 1.0 - y_w, z=0.0),
                      tf.mul(tf.T(0, EB_Y[0] + 1.0, 0), tf.Rx(90)))
    s_ = [st, pad3, cylY(18.0, EB_Y[0], EB_Y[1]), box(-40.0, 50.0, FOOT_Y0, EB_Y[1], dz, dz + DECK_T)]
    for x0 in (-26.0, 34.0):
        s_.append(box(x0, x0 + 6.0, FOOT_Y0, EB_Y[0] + 0.01, dz, -60.0))
    b = prim.union(s_)
    b = b - cylY(10.0 + 0.35 / 2, EB_Y[0] - 1.0, SLEEVE_END_Y)
    b = b - cylY(7.0, SLEEVE_END_Y - 1.0, EB_Y[1] + 1.0)
    for uu in (107.0, 123.0):
        p = tf.apply(W, np.array([[uu, 0.0, 41.0]]))[0]
        b = b - cylY(1.7, y_w - 1.0, EB_Y[1] + 1.0, x=p[0], z=p[2])
        b = b - cylY(3.2, EB_Y[1] - 4.0, EB_Y[1] + 1.0, x=p[0], z=p[2])
    for (x, y) in end_block_deck_holes(P):
        b = b - fasteners.m3_counterbore(DECK_T + 1.0).translate((x, y, dz + DECK_T))
    return b


def end_block_deck_holes(P):
    return [(-33.0, FOOT_Y0 + 6.0), (-33.0, EB_Y[1] - 6.0), (45.0, FOOT_Y0 + 6.0), (45.0, EB_Y[1] - 6.0)]


# ------------------------------------------------------------------------------------------------ module contract
def _bed(solid, R=None, rz=0.0):
    import launch as LA
    return LA.best_bed(solid, rz) if R is None else LA.bed(solid, R, rz)


def parts(P):
    n = N(P)
    Mi = n["Mi"]
    I4 = tf.I4
    out = []
    sh = shaft_solid(P)
    out.append(Part("winch_shaft", sh, "PPA-CF", joint="winch_shaft", place=I4, print_tf=_bed(sh, tf.Rx(180)),
                    color="#3a3f45", infill=1.0,
                    notes="Drum shaft with the 2-start screw (d24, lead 36, 45 deg flanks): PPA-CF 100 percent, 5 walls, printed "
                          "STANDING on its d24 far journal end with a brim (screw and shoulder cone need no support)"))
    gr = gear_solid(P)
    out.append(Part("winch_gear", gr, "PPA-CF", joint="winch_shaft", place=I4, print_tf=_bed(gr, I4), color="#d97a00",
                    infill=1.0, notes="Drum gear 16T m2.5 face 12 on the shaft's D end (a drop of CA)"))
    co = collar_solid(P)
    out.append(Part("winch_collar", co, "PPA-CF", joint="winch_collar", place=I4, print_tf=_bed(co, I4), color="#ff4f00",
                    infill=1.0, notes="Screw collar d46 x 18 with the internal 2-start thread and 6 dog teeth 5 tall: PPA-CF 100 "
                                      "percent, printed on its plain face (thread axis vertical, no support)"))
    dr = drum_solid(P)
    out.append(Part("winch_drum", dr, "PPA-CF", joint="winch_drum", place=I4, print_tf=_bed(dr, tf.Rx(180)), color="#9aa4ae",
                    infill=1.0, notes="Drum: core r 20 x 10 wide, far flange r 31.5, hub hex for the dog ring; printed on the far "
                                      "flange. Light (about 14 g) so it spins up gently with the dart"))
    dg = dog_ring_solid(P)
    out.append(Part("winch_dog_ring", dg, "PPA-CF", joint="winch_drum", place=I4, print_tf=_bed(dg, tf.Rx(180)), color="#b8c2cc",
                    infill=1.0, notes="Dog ring: near flange r 31.5 and 6 dog teeth 5 tall, on the drum's hub hex (CA); printed "
                                      "on its flange face"))
    out.append(Part("winch_line_pack", pack_solid(P), "bought", joint="winch_drum", place=I4, color="#f0f0f0",
                    bought_ref=f"Dyneema braid 1 mm, {LINE_M:g} m (LINE)", notes="The line on the drum (drawn at the mid pack radius)"))
    idl = idler_solid(P)
    out.append(Part("winch_idler", idl, "PPA-CF", joint="winch_idler", place=I4, print_tf=_bed(idl, I4), color="#2563eb",
                    infill=1.0, notes="Idler 76T m2.5 face 12, spoked; runs on the PPA-CF axle pin"))
    ax = idler_axle_solid(P)
    out.append(Part("winch_idler_axle", ax, "PPA-CF", place=Mi, print_tf=_bed(ax, tf.Rx(90)), color="#3a3f45", infill=1.0,
                    notes="Idler axle pin d16 with a head: PPA-CF 100 percent, printed lying on its flat (layers along the pin), "
                          "pressed into the drive bracket"))
    bu = bushing_solid(P)
    out.append(Part("winch_bushing", bu, "PPA-CF", place=n["Md"], print_tf=_bed(bu, tf.Rx(180)), color="#3a3f45", infill=1.0,
                    notes="Far bushing ring: in the far cheek's d35 seat round the shaft's d24 far journal, 2 x M3 x 8"))
    fr = frame_solid(P)
    out.append(Part("winch_frame", fr, "PLA", print_tf=_bed(fr, tf.Ry(124.0)), color="#aab4be", infill=0.4,
                    notes="Drum frame (one print, on the rear plate's block face, 5 walls): rear plate on the rail-rear block (4 x M3 x 20 "
                          "from the block front), gear cheek and mid cheek bushings (the mid cheek is the collar's out-stop), far "
                          "cheek with the bushing ring, the finger bar"))
    fi = finger_solid(P)
    out.append(Part("winch_finger", fi, "PPA-CF", print_tf=_bed(fi, tf.Ry(124.0)), color="#e0b040", infill=1.0,
                    notes="Finger and drag pad (one print lying on its side, the 0.8 leaves in the layer plane): 2 x M3 x 10 "
                          "from under the frame bar; the collar leaf makes the collar lag (it screws in on BACKWARD, out on "
                          "FORWARD), the pad leaf brakes the drum rim lightly"))
    br = bracket_solid(P)
    out.append(Part("winch_bracket", br, "PLA", print_tf=_bed(br, I4), color="#9aa4ae",
                    notes="Drive bracket: idler axle bore and boss, the SW_INDEX block bosses, deck foot (4 x M3 x 10 into deck "
                          "inserts); prints standing on its foot (the plate is a vertical wall, no support)"))
    jt = jetson_tray_solid(P)
    out.append(Part("base_jetson_tray", jt, "PLA", print_tf=_bed(jt, I4), color="#c9d1d9",
                    notes="Jetson tray on the deck front: ports at the deck edge, 4 x M3 x 10 into deck inserts, a strap "
                          "round the kit"))
    out.append(Part("base_jetson", jetson_solid(P), "bought", color="#2b2f33",
                    bought_ref="NVIDIA Jetson Orin Nano developer kit (in hand)",
                    notes="Jetson Orin Nano on the deck front, ports outward (USB to the ESP32 in the bay, camera, capture)"))
    eb = end_block_solid(P)
    out.append(Part("launch_end_block", eb, "PLA", print_tf=_bed(eb, tf.Rx(-90), 153.5), color="#9aa4ae",
                    notes=f"End block and strut in one plate on the rail's outer wall: the launch sleeve end bushing with the "
                          f"thrust lip, the pad that fixes the rail at {n['pitch']:g} deg (2 x M3 x 20 into the old aim lug pilots), "
                          f"4 x M3 x 10 into deck inserts"))
    return out


def joints(P):
    n = N(P)
    xd, zd = n["d"]
    xi, zi = n["i"]
    B = tf.Rx(-90)
    return [
        Joint("winch_shaft", None, "rev", (xd, 0.0, zd), (0, 0, 1), base=B),
        Joint("winch_idler", None, "rev", (xi, 0.0, zi), (0, 0, 1), base=B),
        Joint("winch_drum", None, "rev", (xd, 0.0, zd), (0, 0, 1), base=B),
        Joint("winch_collar_slide", None, "slide", (0.0, 0.0, 0.0), (0, 1, 0), limits=(-TRAVEL - 0.01, 0.01)),
        Joint("winch_collar", "winch_collar_slide", "rev", (xd, 0.0, zd), (0, 0, 1), base=B),
    ]


_PHASE = {}


def _scan(fixed, moving, M_of, period, step=0.2):
    """Phase (deg) in the MIDDLE of the window where the teeth do not touch (the backlash split evenly): a coarse scan
    over one pitch, then a fine one (0.004 deg) round the least overlap; else the phase of least overlap."""
    def vol(ph):
        return (prim.place(moving, M_of(ph)) ^ fixed).volume()
    phs = np.arange(0.0, period, step)
    k = int(np.argmin([vol(ph) for ph in phs]))
    fine = np.arange(phs[k] - 1.5 * step, phs[k] + 1.5 * step, 0.004)
    vs = np.array([vol(ph) for ph in fine])
    free = np.where(vs < 1e-4)[0]
    if len(free) == 0:
        return float(fine[int(np.argmin(vs))] % period)
    return float(0.5 * (fine[free[0]] + fine[free[-1]]) % period)


def phases(P):
    """Joint offsets (deg about world +y) at wiper 0 that put the teeth in the gaps: the idler on the coupler's bus gear,
    the drum gear on the idler (0.25 deg scans)."""
    key = id(P)
    if key in _PHASE:
        return _PHASE[key]
    import drum as DR
    n = N(P)
    g = DR.G(P)
    cp_ = prim.place(DR.coupler(g, P), tf.mul(tf.T(*g["main_origin"]), tf.Rx(-90)))
    cp_ = cp_ ^ box(-60, 60, g["bus_s"][0] - 0.5, g["bus_s"][1] + 0.5, -80, 80)
    idl = idler_solid(P)
    xi, zi = n["i"]
    phi_i = _scan(cp_, idl, lambda a: tf.mul(tf.T(xi, 0, zi), tf.Rx(-90), tf.Rz(a)), 360.0 / Z_IDLER)
    ip = prim.place(idl, tf.mul(tf.T(xi, 0, zi), tf.Rx(-90), tf.Rz(phi_i)))
    gr = gear_solid(P)
    xd, zd = n["d"]
    phi_s = _scan(ip, gr, lambda a: tf.mul(tf.T(xd, 0, zd), tf.Rx(-90), tf.Rz(a)), 360.0 / Z_DRUM)
    _PHASE[key] = dict(i=phi_i, s=phi_s)
    return _PHASE[key]


def _f(S, k, d):
    v = S.get(k, d)
    try:
        return float(d if v is None else v)
    except (TypeError, ValueError):
        return float(d)


ENGAGE_FROM = (TRAVEL - ENGAGE) / TRAVEL            # clutch value where the dog tips begin to overlap (0.18)


def kin(P, S):
    """S keys: wiper_deg (else cad-drum's main shaft), clutch (1 = the collar in the drum's dogs, 0 = out at the mid
    cheek; default 1), winch_deg (the free drum's own angle; default: it stays with the collar). The collar always sits
    on the helix: collar = shaft + 360 x slide / LEAD (it lags the shaft by exactly what screws it along). Once the dog
    tips overlap (clutch above ENGAGE_FROM) the drum sits in the collar's dog gaps (the chamfered tips find them)."""
    ph = phases(P)
    if S.get("wiper_deg") is not None:
        w = _f(S, "wiper_deg", 0.0)
    else:
        import drum as DR
        w = float(DR.kin(P, S).get("drum_main", 0.0))
    th_s = RATIO * w + ph["s"]
    th_i = -Z_BUS / Z_IDLER * w + ph["i"]
    cl = float(np.clip(_f(S, "clutch", 1.0), 0.0, 1.0))
    slide = -(1.0 - cl) * TRAVEL
    th_c = th_s + 360.0 * slide / LEAD
    if S.get("winch_deg") is not None:
        th_d = ph["s"] + _f(S, "winch_deg", 0.0)
        if cl > ENGAGE_FROM - 0.02:
            p = 360.0 / DOG_N
            th_d = th_c + p * round((th_d - th_c) / p)
    else:
        th_d = th_c
    return {"winch_shaft": th_s, "winch_idler": th_i, "winch_collar_slide": slide, "winch_collar": th_c, "winch_drum": th_d}


def allowed(P):
    return [
        Allow("winch_gear", "winch_shaft", "gear on the shaft's D flat", max_vol=3.0),
        Allow("winch_dog_ring", "winch_drum", "dog ring on the hub hex", max_vol=2.0),
        Allow("winch_line_pack", "winch_drum", "the line wound on the core", max_vol=1.0),
        Allow("winch_line_pack", "winch_dog_ring", "the line against the near flange", max_vol=1.0),
        Allow("winch_line_pack", "launch_line_*", "the line leaves the pack at the drum top", max_vol=2.0),
        Allow("winch_finger", "winch_collar", "the collar leaf's pad preloaded on the collar (it makes the collar lag)", max_vol=4.0),
        Allow("winch_finger", "winch_drum", "the drag pad preloaded on the far flange rim", max_vol=4.0),
        Allow("winch_finger", "winch_frame", "finger base on the frame bar", max_vol=1.0),
        Allow("winch_idler_axle", "winch_bracket", "axle pin pressed into the bracket", max_vol=2.0),
        Allow("winch_idler_axle", "winch_idler", "idler on its axle pin", max_vol=1.0),
        Allow("winch_bushing", "winch_frame", "bushing ring in the far cheek seat", max_vol=2.0),
        Allow("winch_bushing", "winch_shaft", "far journal in the bushing", max_vol=1.0),
        Allow("winch_shaft", "winch_frame", "journals in the cheek bushings", max_vol=1.0),
        Allow("winch_shaft", "winch_drum", "drum hub on the d24 journal", max_vol=1.0),
        Allow("winch_frame", "launch_rail_rear", "rear plate on the rail-rear block face", max_vol=1.0),
        Allow("base_jetson", "base_jetson_tray", "the kit in its tray", max_vol=1.0),
    ]


def clearances(P):
    return [Clearance("winch_collar", "winch_frame", 0.2, "collar 0.3 off the mid cheek at its out position"),
            Clearance("drum_coupler", "winch_bracket", 0.4, "bus gear face 0.5 behind the bracket plate"),
            Clearance("winch_idler", "winch_bracket", 0.3, "idler behind the bracket plate"),
            Clearance("winch_drum", "winch_frame", 0.5, "drum between the cheeks"),
            Clearance("winch_dog_ring", "winch_frame", 0.5, "dog ring between the cheeks"),
            Clearance("launch_carriage_yoke", "winch_*", 1.0, "the cocked yoke short of the drum and its frame")]


def meshes(P):
    import drum as DR
    g = DR.G(P)
    fz = GEAR_Y[1] - GEAR_Y[0]
    return [Mesh("drum_coupler", "winch_idler", M_G, Z_BUS, Z_IDLER, face_a=g["bus_s"][1] - g["bus_s"][0],
                 frame_a=tf.T(0, 0, g["bus_s"][0]), face_b=fz, frame_b=tf.T(0, 0, GEAR_Y[0]),
                 why="D52: coupler bus gear 30T m2.5 to the idler 76T"),
            Mesh("winch_idler", "winch_gear", M_G, Z_IDLER, Z_DRUM, face_a=fz, face_b=fz, frame_a=tf.T(0, 0, GEAR_Y[0]),
                 frame_b=tf.T(0, 0, GEAR_Y[0]), why="D52: idler 76T to the drum gear 16T")]


def audit_states(P):
    out = []
    for w in np.arange(0.0, 2.0 * 360.0 / Z_BUS, 0.5):               # both meshes over at least one pitch
        out.append(dict(phase="winch_mesh", wiper_deg=float(w), clutch=1.0))
    for c in np.linspace(0.0, 1.0, 12):                              # the collar along its thread (backward: drum still)
        w = -CLUTCH_DEG * c
        out.append(dict(phase="winch_clutch", wiper_deg=float(w), clutch=float(c), winch_deg=0.0))
    for d in np.arange(0.0, 60.0, 5.0):                              # collar out, drum anywhere
        out.append(dict(phase="winch_free", wiper_deg=0.0, clutch=0.0, winch_deg=float(d)))
    for w in np.arange(0.0, 60.0, 0.5):                              # index lever over one cam period
        out.append(dict(phase="winch_index", wiper_deg=float(w), clutch=1.0))
    return out


def grounded(P):
    return ["winch_bracket", "winch_frame", "launch_end_block", "base_jetson_tray", "frame_*"]


def deck_holes(P):
    return [tuple(map(float, h)) for h in bracket_deck_holes(P) + end_block_deck_holes(P) + jetson_deck_holes(P)]


DROP = [
    # selector drum (keep coupler hub, coupler, shear pin, shaft, end cap, SW_INDEX lever and block)
    "drum_bracket_*", "drum_dog_post", "drum_drum_a", "drum_drum_b", "drum_fork", "drum_hand_lever", "drum_n20*",
    "drum_sw_lever_*", "drum_switch_block", "drum_axle", "drum_collar", "drum_gear_reel", "drum_idler", "drum_idler_gear",
    "drum_rail", "drum_reel_washer", "drum_dogring_launch",
    # frame: the AS5600 bracket and board (no magnet; SW_INDEX is the encoder), the N20 driver chain and the load cell
    "frame_as5600_bracket", "frame_pcb_as5600", "frame_pcb_mp1584", "frame_pcb_drv8833", "frame_pcb_hx711",
]


def drop(P):
    return list(DROP)


def r_pack(line_out_m):
    """Pack radius (mm) with line_out_m paid out of the 12 m."""
    left = max(0.0, LINE_M - float(line_out_m)) * 1000.0
    return math.sqrt(R0 ** 2 + left * LINE_A / (math.pi * WG))


def line_head(P, S):
    """Tether start, WORLD: ([(points, allowed)], tangent point). The line leaves the TOP of the drum tangentially: the
    tangent point sits at the pack radius over the drum axis (rail w = w_d + r_pack) and, on the narrow groove, at the
    line's sideways place (S key line_y_mm, default 0: the mid groove). At the mid pack radius it is exactly on the line
    axis; empty or full, the line runs from there straight to the yoke post hole (the line check measures the angle)."""
    import launch as LA
    n = N(P)
    W = n["W"]
    rp = r_pack(_f(S, "line_out_m", 0.0))
    dy = float(np.clip(_f(S, "line_y_mm", 0.0), -WG / 2 + 0.5, WG / 2 - 0.5))
    y_r = line_plane_y(P) - LA.L(P)["Y0"] + dy
    pts = [(U_D - rp * math.sin(math.radians(a)), y_r, n["w_d"] + rp * math.cos(math.radians(a))) for a in (40.0, 4.0, 2.0, 0.0)]
    Wp = tf.apply(W, np.array(pts, float))
    return [(Wp, {"winch_drum", "winch_line_pack"})], np.array(Wp[-1])


def steps(P):
    """The whole D51 build order (D52 reel), plain language, hardware per step, sorted by stage."""
    return sorted(_steps(P), key=lambda d: d["stage"])


def _steps(P):
    n = N(P)
    import launch_line as LN
    deck = ["frame_deck_1", "frame_deck_2"]
    pull = [f"launch_spring_{sd}_{i}" for sd in "lrm" for i in range(5)]
    return [
        dict(stage=100, title="Print the parts",
             text="PLA unless named, 0.2 mm layers, 5 walls on loaded parts. PPA-CF at 100 percent infill, 5 walls, hardened "
                  "nozzle, dry spool: the drum shaft (STANDING on its d24 far journal end with an 8 mm brim: the 45 deg screw "
                  "and the cone under the shoulder need no support), the screw collar and the dog ring (on their flat "
                  "faces), the drum (on its far flange), the drum gear, the idler, the idler axle pin and the finger (both "
                  "lying on their sides), the far bushing ring, the coupler hub, coupler, main shaft, motor puck, big gear, "
                  "gear stub, drive gear, launch sleeve, SW_SEATED plunger and pushrod, the three yoke pegs. Use each part's "
                  "orientation from the print sheet; the stop springs at 100 percent infill; the shear pin (d4.8, about "
                  "7 N m) lies down (D44: print 6, break 3 on a torque arm first). Bought, all in hand: wiper motor, 2 x "
                  "CSK20PP, 3 x Century C-243 springs, 1 x 693ZZ (lip roller), 8 mm steel rod (2 anchor pins, the bridge pin "
                  "14 long), M3 screws, nuts and heat-set inserts, 12 m of Dyneema 1 mm, the Jetson Orin Nano kit.",
             parts=[]),
        dict(stage=101, title="Heat-set inserts",
             text="Insert tip, about 220 C for PLA, 280 C for the PPA-CF puck. Press every M3 x 4 x 5 insert flush: the "
                  "two deck tiles, the motor plate (leg bridge, can stay), the puck rear lip, the electronics bay bosses.",
             parts=deck + ["frame_cheek_r", "frame_motor_adapter", "frame_ebay"]),
        dict(stage=102, title="Deck on the rover",
             text="Slide the two tiles together on the dovetails. Lay the deck on the rover plate, launch direction forward, "
                  "mark the perimeter holes, drill 3.4 mm, then M3 x 25 down through every perimeter hole with a washer and "
                  "nyloc under the plate. Do this first: some rover bolts sit under the feet that come next.", parts=deck),
        dict(stage=110, title="Motor leg and motor plate",
             text="Stand the leg on the deck (4 x M3 x 10 into the inserts). Hold the motor plate upright with its bridge on "
                  "the top of the leg: 2 x M3 x 12 along y through the leg into the bridge inserts.",
             parts=["frame_motor_leg", "frame_cheek_r"]),
        dict(stage=111, title="Wiper motor on the puck",
             text="Battery unplugged. M6 bolts through the puck slots into the motor bosses, shaft centred in the bore, "
                  "tighten. Feed the puck into the plate window from behind until the lip sits on the plate's rear face; "
                  "M3 x 12 from the front into the lip inserts. Can stay: post on the plate's rear face (2 x M3 x 12), "
                  "cable tie round the can.",
             parts=["frame_motor_adapter", "frame_wiper_motor", "frame_wiper_shaft", "frame_can_stay"]),
        dict(stage=120, title="Coupler and shear pin",
             text="Coupler hub onto the wiper shaft flats, M8 nut on the thread inside the hub. Slide the outer coupler "
                  "over the hub and push one printed shear pin through both (the torque limiter, d4.8, about 7 N m). The 30T "
                  "gear on the coupler drives the reel; its 6-bump cam is the SW_INDEX encoder.",
             parts=["drum_coupler_hub", "drum_coupler", "drum_shear_pin"]),
        dict(stage=121, title="Drive bracket, idler and SW_INDEX",
             text="Idler (76T) on its axle pin, head behind the idler; press the pin into the drive bracket's bore from "
                  "behind until the head meets the idler and the idler still turns freely, a drop of CA on the pin's far end. "
                  "Set the bracket on the deck in front of the bay and slide it back: the idler meshes with the coupler's 30T "
                  "gear. 4 x M3 x 10 down through the foot into the deck inserts. SW_INDEX: index lever on the block's pivot, "
                  "M3 nut in the block's trap with a stripped wire end under it; block against the two bosses behind the "
                  "plate, 2 x M3 x 20 from the front of the plate into the block. The lever nub rides the coupler cam: 6 "
                  "closures per turn.",
             parts=["winch_bracket", "winch_idler", "winch_idler_axle", "drum_index_block", "drum_index_lever"]),
        dict(stage=130, title="Rail bench 1: join the rail",
             text="Rear, mid and front rail pieces in a line on a flat table: 2 x M3 x 20 with nuts through each flange "
                  "pair, tighten evenly, file any step in the track. Splice straps on the wall tops across the front joint "
                  "(4 x M3 x 10 self tap each).",
             parts=["launch_rail_rear", "launch_rail_mid", "launch_rail_front", "launch_rail_splice_l", "launch_rail_splice_r"]),
        dict(stage=131, title="Rail bench 2: big gear and the backstop",
             text="Press sprag #2 (CSK20PP) into the big gear seat from the sector side, outer keyway on the rib, up to the "
                  "lip. Check the sense: hold the gear and turn the sprag's inner race; it must turn freely ONE way only. "
                  "The big gear must be free in the COCK sense (the sector teeth move toward the rack's rear end) and lock "
                  "the other way; if not, press the sprag out and turn it over. Hold the gear between the cheeks, sector "
                  "side right, the spacer washer on its left; push the stub in from the RIGHT cheek, rib through the cheek "
                  "slot and into the sprag's inner keyway, D flat into the left cheek's D hole; C clip in the groove.",
             parts=["launch_big_gear", "launch_backstop", "launch_gear_stub", "launch_gear_washer", "launch_gear_clip"]),
        dict(stage=132, title="Rail bench 3: drive gear, sprag #1, sleeve",
             text="Slide sprag #1 into the drive gear (outer keyway on the gear's rib). Check: seen from "
                  "the collar side (the motor side), the inner race turns freely counter-clockwise (BACKWARD) and locks "
                  "clockwise (FORWARD = cock). Hold the drive gear between the cheeks (collar right, spacer washer left) "
                  "meshing the big gear's full ring; turn the cheek bores so their slots point down and push the sleeve in "
                  "from the motor side, ribs through the slots, the long rib into the sprag. The sleeve's hex ring is "
                  f"deliberately loose on the shaft hex ({PLAY_DEG:g} deg of play): every forward run frees the drum first.",
             parts=["launch_drive_gear", "launch_sprag", "launch_sleeve", "launch_drive_washer"]),
        dict(stage=133, title="Rail bench 4: carriage and lip roller",
             text="Turn the big gear so its toothless gap faces the rack (the backstop lets it turn forward only). Slide the "
                  "carriage body into the track from the FRONT, rack down, to the stop position. Yoke: pushrod into the "
                  "block from the rear, plunger pin up from below, head cap on top; yoke onto the carriage rear (key plates "
                  "in the web slots), 1 x M3 x 10 per side. Press a printed peg into each inner peg hole from below (the third "
                  "peg goes across the fork on top of the yoke's centre post with its spring, test stage 5). "
                  "Lip roller: 693ZZ in the roller, a printed thrust washer each side, into the carriage front fork, "
                  "M3 x 16 and nyloc; it must spin.",
             parts=["launch_carriage", "launch_carriage_yoke", "launch_seat_plunger", "launch_seat_pushrod", "launch_seat_clip",
                    "launch_yoke_peg_l", "launch_yoke_peg_r", "launch_muzzle_roller", "launch_muzzle_roller_brg",
                    "launch_muzzle_roller_axle", "launch_muzzle_washer_l", "launch_muzzle_washer_r"]),
        dict(stage=134, title="Rail bench 5: stops and contacts",
             text="Each side, before any spring: stop frame on from the outboard side, 2 x M3 x 12 through the rear foot "
                  "into the rail wall, 2 x M3 x 16 down through the front foot. Stop spring on its ledges, drawn onto the "
                  "front wall with 2 x M3 x 20 (preload as the print sheet says). Spring bridge over the front anchor posts: "
                  "legs outside the posts, 2 x M3 x 12 per leg into the post faces (its pin goes in with the spring). "
                  "SW_HOME (right lip) and SW_SEATED (left lip): nut in the "
                  "wall slot with a wire under it, M3 x 6 up into the lever boss, lever root M3 x 10 self tap; gap: down "
                  "to touch, back ONE turn. Carriage on its stop: SW_HOME reads closed; 2 mm back it reads open.",
             parts=["launch_stop_frame_l", "launch_stop_frame_r", "launch_stop_spring_l", "launch_stop_spring_r",
                    "launch_spring_bridge",
                    "launch_sw_home", "launch_sw_home_screw", "launch_sw_home_nut", "launch_sw_seated",
                    "launch_sw_seated_screw", "launch_sw_seated_nut"]),
        dict(stage=135, title="Drum bench: dog ring and line",
             text="Press the dog ring onto the drum's hub hex, dog teeth outward, a few drops of CA. Tie the Dyneema through "
                  "the hole in the drum core (stopper knot in the pocket inside) and wind 2 m into the groove by hand, the "
                  "turns side by side.",
             parts=["winch_drum", "winch_dog_ring", "winch_line_pack"]),
        dict(stage=136, title="Drum frame on the rail's rear end, shaft and collar",
             text="Hold the drum frame's rear plate against the block on the rail's rear end, cheeks backward: 4 x M3 x 20 "
                  "from the block's front face (inside the channel) into the plate. Hold the drum (dog teeth towards the "
                  "motor side) and the collar (its teeth towards the drum) between the mid and far cheeks. Push the shaft in "
                  "gear end first through the far cheek's big bore, the drum hub and the collar (turn the shaft: the collar "
                  "screws on), on through the mid cheek and the gear cheek bushings. Slide the bushing ring over the far "
                  "journal into the far cheek, 2 x M3 x 8. Finger from below the frame bar, 2 x M3 x 10: its long leaf presses "
                  "on the collar, its short leaf on the drum's far flange rim. Check by hand: turn the shaft one way and the "
                  "collar walks into the drum's teeth and drives it; the other way it walks out to the mid cheek and the drum "
                  "stands. Sight along the rail: the line leaves the top of the drum straight towards the pusher hole.",
             parts=["winch_frame", "winch_collar", "winch_shaft", "winch_bushing", "winch_finger"]),
        dict(stage=138, title="Rail bench 7: time the big gear (fingers clear)",
             text="No springs yet. Hold the carriage on its stop and turn the drive gear FORWARD until the first tooth after "
                  "the gap touches the rearmost rack tooth: that is the shot start. Turning on draws the carriage back; at "
                  "full draw the cut last tooth lets go (push it home by hand). Turning the drive gear backward does "
                  "nothing (sprag #1 freewheels, the backstop holds the big gear). Never put a hand in front of the carriage.",
             parts=[]),
        dict(stage=140, title="Rail onto the base: shaft and end block",
             text="Slide the main shaft's spigot into the launch sleeve bore from the motor side, hex through the sleeve's hex "
                  "ring, and push the hex end into the coupler socket. Swing the rail to its angle and slide the end block "
                  "onto the sleeve end from outside: the sleeve end enters its bushing and the pad meets the left rail wall. "
                  "2 x M3 x 20 through the pad into the wall pilots, 4 x M3 x 10 down through the foot into the deck inserts. "
                  f"Push the end cap onto the spigot end outside the block, M3 x 6 onto the flat. The rail now sits at "
                  f"{n['pitch']:g} deg.",
             parts=["drum_shaft", "launch_end_block", "drum_magnet_cap"]),
        dict(stage=145, title="Drum gear: the spur drive",
             text="Drum gear (16T) onto the shaft's D end, in mesh with the idler, a drop of CA. Turn the wiper shaft by "
                  f"hand: BACKWARD, the collar screws into the drum's teeth within {CLUTCH_DEG:.0f} deg of the wiper and the "
                  f"drum winds ({RATIO:g} turns per wiper turn); FORWARD, the collar backs out against the mid cheek and the "
                  f"drum stands; the launch sleeve only starts {PLAY_DEG:g} deg into every forward turn (the hex ring's play).",
             parts=["winch_gear"]),
        dict(stage=150, title="Thread the line",
             text="The line leaves the top of the drum. Lead it straight forward along the rail axis, through the hole in "
                  "the yoke's centre post and the pusher hole right in front of it, through the two holes in the dart's tail "
                  "face and tie it to itself behind the tail (bowline and stopper). Wind the rest of the 12 m on later with a "
                  "slow BACKWARD wiper run, the line held taut by hand in front of the rail (the turns side by side in the "
                  "groove). Never fire without the tether (D11).",
             parts=["launch_line_p"] + [f"launch_line_a{k}" for k in range(LN.N_A)] + ["launch_dart"]),
        dict(stage=160, title="Electronics bay, Jetson and wiring",
             text="Battery unplugged before any wire moves. ESP32-S3 DevKitC-1 in its cradle (clamp, 2 x M3 x 8), BTS7960 on "
                  "its standoffs, perfboard with the dividers, fuse. Wire: BTS7960 RPWM GPIO4 (FORWARD: cock and fire), "
                  "LPWM GPIO5 (BACKWARD: reel), R_EN GPIO6, L_EN GPIO7, IS to GPIO1 (1 k / 680 R), VBAT GPIO2 (100 k / 22 k); "
                  "SW_HOME GPIO21, SW_SEATED GPIO41, SW_INDEX GPIO40 (contacts to GND, internal pull-ups). Wiper red to "
                  "M+, black to M-; never wire the wiper's park switch. Lid on, tilted in from the front under the rail "
                  "(4 x M3 x 6). Jetson tray on the deck front (4 x M3 x 10), the kit in it with its ports at the deck edge, "
                  "a strap round it; USB from the bay's front wall to the Jetson, camera and capture into the Jetson's front "
                  "ports, the barrel lead from the LiPo along the deck edge.",
             parts=["frame_ebay", "frame_ebay_lid", "frame_ebay_esp_clamp", "frame_pcb_esp32", "frame_pcb_bts7960",
                    "frame_perfboard", "frame_fuse_20a", "base_jetson_tray", "base_jetson"]),
        dict(stage=999, title="Springs (test stage 5)",
             text="Only at the test stage, carriage on its stop, nobody in front: hook each outer spring on its anchor pin "
                  "(8 mm rod through post and strap) and on its yoke peg, then the centre spring over the dart: hold each "
                  "hook in its fork and slide the pin across (bridge: the 8 mm rod 14 long; yoke post: the printed peg). Three springs, 18 J: safety "
                  "glasses; nobody beside or in front of the rail while cocked; check all six hooks before each session.",
             parts=["launch_anchor_pin_l", "launch_anchor_pin_r", "launch_spring_l_hook_a", "launch_spring_r_hook_a",
                    "launch_spring_l_hook_c", "launch_spring_r_hook_c", "launch_anchor_pin_m", "launch_yoke_peg_m",
                    "launch_spring_m_hook_a", "launch_spring_m_hook_c"] + pull),
    ]
