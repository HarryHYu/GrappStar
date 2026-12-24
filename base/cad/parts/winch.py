"""D51 build: the winch (a drum that clutches itself) and the parts that tie the machine together (subsystem "winch"), state D54.

- The DRUM turns on its own shaft, axis along world y, behind the rail's rear end. Its centre sits R_MID under the LINE AXIS
  (rail y -1.5, w 81.6: the axis through the v37 dart's tail knot), so the line leaves the TOP of the drum on that axis and
  runs straight through the hole in the yoke to the knot: no pulley, no bend. A narrow deep groove (10 wide, core r 20,
  12 m to about r 29) keeps the line's sideways place within a few deg (tools/tether_check.py).
- The CLUTCH: a big SCREW COLLAR on a coarse 2-start right-hand thread (lead 36, 45 deg flanks) on the shaft, beside the
  drum. A soft FINGER rubs on it, so it lags the shaft and screws itself along: motor BACKWARD drives it into the drum's 6
  big teeth (wind, tow: the pull drives it deeper), FORWARD screws it out, so the drum is free for the shot. A second
  finger, the same print, rubs on the drum's flange and stops it running on after the shot.
- The FRAME stands alone: three walls on a floor, one print. On the bench it stands on its floor; on the machine it bolts to
  the rail's rear end (2 x M3 x 8, two loose square blocks take the load).
- The DRIVE (D57): main gear's 30T ring -> three equal 26T gears in a straight row on the gear stand's three posts -> winch gear
  20T: the drum turns 1.5 x the main shaft, in the same sense (backward winds). A printed bar joins the free ends of the posts,
  so every gear is held on both sides. (Until D56 one wheel of 76 teeth, 195 across, on a short post: it could wobble 2 mm.)
- NO SLACK AT THE SHOT: the launch sleeve's six sided cup has PLAY_DEG of play on the main shaft, so every forward run
  first turns the shaft PLAY_DEG with the big gear standing (the collar screws out in CLUTCH_DEG), and the shot is three
  runs: forward to full draw, a last take-up there, forward through the play to the release.
Also here: the gear stand (deck foot, post, tower for the third contact lever), the Jetson tray, drop(P) (the D50 parts this
build leaves out) and the whole build order (steps_d54.py).

Frames: world (x forward, y left, z up, origin on the main axis); rail (u, y, w) as launch.py. DRUM frame: origin on the
drum axis at world y 0, local z = world +y, local x = world x, local y = world -z (Rx(-90) from world); every part on the
drum axis is modelled in it (its joint turns it about world +y).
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
Z_BUS, Z_IDLER, Z_DRUM = 30, 26, 20
N_IDLER = 3                   # equal gears in a row (an odd number, so the drum turns like the main shaft)
RATIO = Z_BUS / Z_DRUM        # drum turns per main shaft turn (1.5), same sense (four meshes)
GEAR_Y = (36.0, 48.0)         # face 12 of the gears in the row and of the winch gear
BR_Y = (48.5, 56.5)           # drive bracket plate, 0.5 in front of the gears
U_D = -236.0                  # drum centre, rail u: the flanges stay behind the cocked yoke
R0, WG = 20.0, 10.0           # core radius, groove width
LINE_M, LINE_A = 12.0, 1.15   # line that would fill the drum (m) and its packed area per mm (1 mm braid)
LINE_ON = 9.0                 # line that goes on it (m), to r 27: 2 mm more rim, so a loose loop does not climb over it (params reel line_m)
R_FULL = math.sqrt(R0 ** 2 + LINE_M * 1000.0 * LINE_A / (math.pi * WG))      # about 29.0
R_MID = 0.5 * (R0 + R_FULL)   # the line axis is tangent at the mid pack radius
FL_T = 2.5
R_FL = R_FULL + 2.5           # flange radius
HUB_RI = 13.0 + fits.RUN      # drum hub bore on the d26 journal
DOG_N, DOG_H, DOG_DEG = 6, 5.0, 25.0     # 6 chunky dog teeth, 5 tall, 25 deg wide (35 deg gaps: 5 deg each side)
DOG_R = (16.8, 21.8)
TRAVEL, ENGAGE = 5.5, 4.5     # collar travel; dog overlap when in
COLLAR_L, COLLAR_R = 18.0, 23.0
LEAD, STARTS = 45.0, 2        # 2-start right-hand thread, lead 45 (pitch 22.5), 45 deg flanks (D57: 36 x 1.875 / 1.5, so the collar still needs 29.3 deg of the main shaft)
R_MAJ, R_MIN = 13.0, 10.0     # thread d26 / d20
CREST_W = 6.0                 # thread crest width (root width 12, root gap 10.5 at pitch 22.5)
THREAD_CR, THREAD_CN = 0.4, 0.3   # collar thread: radial clearance at crest and root, normal flank clearance
CLUTCH_DEG = TRAVEL / LEAD * 360.0 / RATIO   # main shaft deg to screw the collar fully in or out (29.3)
PLAY_DEG = 36.0               # lost motion in the launch sleeve hex ring (params cock_steps.play_deg)
SHAFT_R = 9.9                 # d19.8 journals
FAR_R = 13.0                  # d26 far journal
COLLAR_LIP = 2.4              # D70: the collar's smooth end is closed down to this ring, so the coarse screw can only come in from the side with the teeth:
                              # turned round, the collar does not go onto the shaft at all
HOOK_Z, HOOK_R = 27.0, 7.25   # D70: a groove round the six sides (from z 27 on, down to r 7.25). The crank's tongue clicks into it
HEX_AF = 16.8                 # gear end: a hex, the same as on the launch sleeve (the hand crank fits both)
SHOULDER_R = 17.0
BUSH = fits.RUN               # radial running clearance of the plain bushings (the fit table)
CONE_W = 1.5                  # the drum's motor side flange is a 45 deg cone on a disc this thick


def line_plane_y(P):
    import launch as LA
    import launch_line as LN
    return LA.L(P)["Y0"] + LN.geom(LA.L(P))["y_line"]


def Y_(P):
    """World y stations along the drum shaft (motor side to far side)."""
    yl = line_plane_y(P)
    y = dict(line=yl)
    y["groove"] = (yl - WG / 2, yl + WG / 2)
    y["cone_n"] = (y["groove"][0] - (R_FL - R0), y["groove"][0])  # motor side flange: a 45 deg cone, so the drum is one print
    y["fl_far"] = (y["groove"][1], y["groove"][1] + FL_T)
    y["droot"] = y["cone_n"][0] - CONE_W                        # dog disc -y face = the drum dogs' roots
    y["dtip"] = y["droot"] - DOG_H
    y["hub_far"] = y["fl_far"][1]                               # the hub ends flush with the far flange (prints on it)
    y["c_in"] = y["droot"] - (DOG_H - ENGAGE) - DOG_H            # collar dog roots when in (tips 0.5 short of the drum's)
    y["c_out"] = y["c_in"] - TRAVEL
    y["stop"] = y["c_out"] - COLLAR_L                           # collar -y face when out
    y["mid"] = (y["stop"] - 0.3 - 6.0, y["stop"] - 0.3)         # mid cheek: its +y face is the collar's out-stop
    y["gear_cheek"] = (GEAR_Y[1] + 1.0, GEAR_Y[1] + 7.0)
    y["thread"] = (y["stop"] + TRAVEL + COLLAR_LIP + 0.4, y["c_in"] + 0.5)      # D70: it starts later, so the collar's lip never reaches it, also when the collar is in the drum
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
    # the row of equal gears: a straight line from the main axis, its last gear on the drum gear (two-circle intersection, the higher one)
    from cad.lib import gears
    c1, c2 = gears.center_distance(M_G, Z_BUS, Z_IDLER), gears.center_distance(M_G, Z_IDLER, Z_IDLER)
    a = c1 + (N_IDLER - 1) * c2
    b = gears.center_distance(M_G, Z_IDLER, Z_DRUM)
    D = np.array(n["d"])
    dd = float(np.linalg.norm(D))
    e = D / dd
    nn = np.array([-e[1], e[0]])
    xa = (a * a - b * b + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, a * a - xa * xa))
    cands = [xa * e + s * h * nn for s in (1, -1)]
    I = max(cands, key=lambda p: p[1])
    n["row"] = [(float(I[0] / a * q), float(I[1] / a * q)) for q in (c1 + k * c2 for k in range(N_IDLER))]      # gear centres, world (x, z)
    n["u_block"] = -178.0                                                  # rail rear face (launch_d54.U_REAR)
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
    """Drum shaft (PPA-CF, 100 percent, printed STANDING on its far end: the 45 deg screw and the 45 deg cone under the
    shoulder print without support): a hex end for the gear (and the hand crank), d19.8 journals in the gear cheek and the
    mid cheek, the 2-start screw under the collar, d26 journal under the drum, the d34 shoulder, the d26 far journal."""
    import launch as LA
    y = N(P)["y"]
    e = GEAR_HUB_Y0 - 0.5
    s = [LA._hex_prism(HEX_AF, e, GEAR_Y[1] + 0.51),
         cyl(SHAFT_R, y["thread"][0] - GEAR_Y[1] - 0.5 + 0.01, z=GEAR_Y[1] + 0.5),
         thread_solid(*y["thread"]),
         cyl(R_MAJ - 0.05, y["shoulder"][0] - y["thread"][1] + 0.02, z=y["thread"][1] - 0.01),
         cyl(SHOULDER_R, y["shoulder"][1] - y["shoulder"][0], z=y["shoulder"][0]),
         cyl(SHOULDER_R, y["cone"][1] - y["cone"][0], z=y["cone"][0], r2=FAR_R),
         cyl(FAR_R, y["shaft_end"] - y["cone"][1] + 0.01, z=y["cone"][1] - 0.01)]
    sh = prim.union(s) - prim.chamfer_ring(HEX_AF / 2 + 1.0, 10.0, 1.2, z=e, top=False)
    # D70: the groove for the crank's tongue: steep on the side of the shaft's end (it holds), 45 deg on the other (it slides in, and prints)
    sh = sh - prim.revolve_pts([(HOOK_R, HOOK_Z + 0.3), (12.0, HOOK_Z - 0.26), (12.0, HOOK_Z + 6.65), (HOOK_R, HOOK_Z + 1.9)])
    from cad.lib import fasteners as FF
    for k in range(6):                                                    # D70: a screw hole in every one of the six sides (it was one straight through, two of six)
        sh = sh - prim.place(FF.m3_tap(5.6, horizontal=True), tf.mul(tf.T(0, 0, GEAR_SCR_Y), tf.Rz(30.0 + 60.0 * k), tf.T(HEX_AF / 2, 0, 0), tf.Ry(90)))
    return prim.tidy(sh)


GEAR_HUB_Y0 = 20.0            # the winch gear's hub reaches here (motor side). D59: it runs in the bar over the three posts (y 28.6 to 35.6), so the
                              # bar keeps the gears' distance and not the rail, which rocks a little on its lugs
GEAR_SCR_Y = 24.0             # one M3 x 8 from the side through the hub into the shaft's six sided end (it was a bit of filament)
CRANK_FACE = GEAR_SCR_Y + 6.0      # D70: here stands the hand crank's inner face, its tongue in the groove, its screw hole (6 mm further out) over one of the six holes


HUB_RO = 15.0


def gear_solid(P):
    from cad.lib import gears, fasteners as FF
    import launch as LA
    g = gears.spur_gear(M_G, Z_DRUM, GEAR_Y[1] - GEAR_Y[0]).translate((0, 0, GEAR_Y[0]))
    g = gears.bed_relief(g, prim.shapely_cs(gears.spur_profile(M_G, Z_DRUM)), GEAR_Y[1], -1.0)                  # prints gear down, hub up
    g = g + cyl(HUB_RO, GEAR_Y[0] - GEAR_HUB_Y0 + 0.01, z=GEAR_HUB_Y0) - prim.chamfer_ring(HUB_RO + 0.01, 1.0, 1.0, z=GEAR_HUB_Y0, top=False)
    af = HEX_AF + 2 * fits.SLIDE
    g = g - LA._hex_prism(af, 0.0, 60.0) - prim.place(FF.m3_counterbore(9.0, head_depth=HUB_RO - af / 2 - 3.0, horizontal=True), tf.mul(tf.T(0, HUB_RO, GEAR_SCR_Y), tf.Rx(-90)))
    return prim.tidy(g)


def collar_solid(P):
    """Screw collar (PPA-CF, 100 percent, printed on its -y face: thread axis vertical, no support): r 23 x 18, the
    internal 2-start thread (0.4 radial, 0.3 flank clearance), 6 dog teeth 5 tall on its drum face."""
    y = N(P)["y"]
    z0, z1 = y["c_in"] - COLLAR_L, y["c_in"]
    c = cyl(COLLAR_R, COLLAR_L, z=z0) + _dogs(z1 - 0.01, z1 + DOG_H, 0.0)
    c = c - thread_solid(z0 + COLLAR_LIP, z1 + DOG_H + 1.0, hole=True) - cyl(R_MIN + THREAD_CR, COLLAR_LIP + 1.01, z=z0 - 1.0)
    c = c - prim.chamfer_ring(COLLAR_R + 0.01, 1.0, 1.0, z=z0, top=False)
    return c


def drum_solid(P):
    """Drum in one print (PPA-CF, standing on its far flange): far flange r 31.5, core r 20, the motor side flange as a 45 deg
    cone (no support) on a thin disc, 6 dog teeth on top; d26.5 bore on the shaft's journal, the line's anchor hole."""
    y = N(P)["y"]
    c0, c1 = y["cone_n"]
    d = prim.union([cyl(R0, WG + 0.02, z=y["groove"][0] - 0.01), cyl(R_FL, FL_T, z=y["fl_far"][0]),
                    cyl(R_FL, c1 - c0, z=c0, r2=R0), cyl(R_FL, CONE_W + 0.01, z=y["droot"]),
                    _dogs(y["droot"] + 0.01, y["dtip"], DRUM_DOG_PHASE)])
    d = d - cyl(HUB_RI, y["hub_far"] - y["dtip"] + 10, z=y["dtip"] - 5)
    # light: a ring shaped pocket behind the cone, open on the dog side (up in print); the wall under the cone stays 2 mm
    ri, zr = DOG_R[1] + 1.4, y["droot"]
    ro = R_FL - 1.8
    zb = c0 + (R_FL - 2.9 - ri)
    d = d - prim.revolve_pts([(ri, zr - 1.0), (ro, zr - 1.0), (ro, c0 - 1.1), (ri, zb)])
    d = d - cylX(1.0, HUB_RI - 1.0, R0 + 1.0, y=0.0, z=y["groove"][0] + 2.0)      # the line goes in here ...
    d = d - prim.cylX(2.8, HUB_RI - 1.0, HUB_RI + 4.2, y=0.0, z=y["groove"][0] + 2.0)   # ... its stopper knot sits in this pocket (D69: was 4.4 wide, 3.2 deep)
    return prim.tidy(d)


def pack_solid(P, r_pack=None):
    y = N(P)["y"]
    r = R_MID if r_pack is None else r_pack
    return prim.tube(r, R0 + 0.05, WG - 0.4, z=y["groove"][0] + 0.2)


def idler_solid(P):
    """One of the three equal gears between the main gear and the winch gear: 26T m2.5, face 12, solid, bore on a post of the
    gear stand; both of its sides run on a flat ring of the stand and on the bar."""
    from cad.lib import gears
    g = gears.spur_gear(M_G, Z_IDLER, GEAR_Y[1] - GEAR_Y[0]) - cyl(POST_R + fits.RUN, 20, z=-2)
    g = gears.bed_relief(g, prim.shapely_cs(gears.spur_profile(M_G, Z_IDLER)), 0.0)
    r, h = POST_R + fits.RUN, GEAR_Y[1] - GEAR_Y[0]
    g = g - cyl(r + 0.7, 0.71, z=-0.01, r2=r) - cyl(r, 0.71, z=h - 0.7, r2=r + 0.7)          # 0.7 x 45 deg at both ends of the bore
    return prim.tidy(g.translate((0, 0, GEAR_Y[0])))


POST_R = 10.0                 # the gear stand's three posts the row of gears turns on
POST_NECK = 7.0               # their ends are thinner: the bar sits against the step
BAR_Y = (GEAR_Y[0] - 7.4, GEAR_Y[0] - 0.4)       # the bar that joins the free ends of the posts and the winch gear's hub, 0.4 in front of the gears
POST_Y = BAR_Y[1] - 3.5       # the thin ends of the posts sit in 3.8 deep round pockets of the bar; M3 x 8 through the bar into the first and the last post
BAR_W = 30.0


def bar_solid(P):
    """Bar over the ends of the three posts and round the winch gear's hub (world): the posts cannot bend away from each other, the
    gears cannot come off, and the winch gear keeps its distance to the last of them. Prints lying on its outer face."""
    from shapely.geometry import LineString, Point
    row = N(P)["row"]
    from shapely.ops import unary_union
    D = N(P)["d"]
    poly = unary_union([LineString([row[0], row[-1], D]).buffer(BAR_W / 2, 32), Point(*D).buffer(HUB_RO + fits.RUN + 6.5, 64)]).buffer(6.0, 16).buffer(-6.0, 16)
    b = prim.place(prim.extrude(prim.shapely_cs(poly), BAR_Y[1] - BAR_Y[0], z=0.0), tf.mul(tf.T(0, BAR_Y[1], 0), tf.Rx(90)))
    for x, z in row:
        b = b - cylY(POST_NECK + fits.SLIDE, POST_Y - 0.3, BAR_Y[1] + 1, x=x, z=z)
    for x, z in (row[0], row[-1]):
        b = b - cylY(fits.M3_CLEAR_D / 2, BAR_Y[0] - 1, BAR_Y[1], x=x, z=z)
    b = b - cylY(HUB_RO + fits.RUN, BAR_Y[0] - 1, BAR_Y[1] + 1, x=D[0], z=D[1])
    return prim.tidy(b)


def bushing_solid(P):
    """Far bearing plate (PPA-CF): it fills the far wall's d35 bore (the shaft's d34 shoulder passes it when the shaft goes
    in) and carries the d26 end of the shaft; its flange has a peg for the wall and takes one M3 x 8."""
    y = N(P)["y"]
    f0, f1 = y["far"]
    b = cyl(17.5 - BUSH_RING, f1 - f0, z=f0) + cyl(24.0, 3.0, z=f1)
    b = b - cyl(FAR_R + BUSH, 20.0, z=f0 - 1.0)
    for a in BUSH_SCREW_DEG:
        b = b - cyl(1.7, 4.0, x=20.2 * math.cos(math.radians(a)), y=20.2 * math.sin(math.radians(a)), z=f1 - 1.0)
    a = math.radians(BUSH_PEG_DEG)
    return b + cyl(1.8, 2.8, x=20.4 * math.cos(a), y=20.4 * math.sin(a), z=f1 - 2.5, r2=2.2) + cyl(2.2, 1.0, x=20.4 * math.cos(a), y=20.4 * math.sin(a), z=f1)


BUSH_RING = 0.30              # D70: room of its ring in the wall, each side (was 0.20 and the tightest joint of the winch); screw and peg hold it in the middle
BUSH_SCREW_DEG = (0.0,)
BUSH_PEG_DEG = 180.0


# ------------------------------------------------------------------------------------------------ frame on the rail block
def _rail_poly(pts_uw, y0, y1, W=None):
    """Extrude a (u, w) polygon across rail y0..y1 and place it in the world (rail frame -> world)."""
    from shapely.geometry import Polygon
    pg = Polygon(pts_uw) if not hasattr(pts_uw, "exterior") else pts_uw
    s = prim.extrude(prim.shapely_cs(pg), y1 - y0, z=0.0)                    # (x=u, y=w, z=y)
    M = np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    return prim.place(s, M if W is None else tf.mul(W, M))


def _rail_axis(n, d):
    """Rotation taking local z to the rail direction d ('u' or 'w'), world."""
    M = np.eye(4)
    if d == "u":
        M[:3, 2], M[:3, 0] = n["u_dir"], n["w_dir"]
    else:
        M[:3, 2], M[:3, 0] = n["w_dir"], n["u_dir"]
    M[:3, 1] = np.cross(M[:3, 2], M[:3, 0])
    return M


# The frame is modelled in the RAIL frame (u, y, w); its front face u -178 bolts to the rail's rear end (and is the print bed).
FR_W0, FR_FLOOR = 19.0, 24.0  # underside (it stands on a table like that) and top of the floor
FR_FRONT = 8.0                # front wall thickness
FR_LUG = 14.0                 # and is this thick on the left, where no wall stands behind its screw
FR_YP = 50.0                  # the front wall reaches this far to the left (+y) and right, like the rail's flange
CH_T = 7.0                    # cheeks
FIN_FOOT = 30.0               # w of the M3 x 8 that holds each rubbing finger's foot on the front wall (D59: it was only pushed onto a peg)
FIN_T0 = 9.0                  # the foot's thickness (the screw's head sits 6 deep in it, 3 stay under it)
FIN_RIB = 0.3                 # gap to the low rib beside the foot, which keeps it from turning
FIN_B = 9.0                   # finger width
FIN_T = 2.0                   # its bending part
FIN_PRESS = 3.0               # how far the free finger would reach into the drum's rim
FIN_MORE = 2.0                # and that much more into the collar


def _cheeks(P):
    y, Y0 = N(P)["y"], N(P)["Y0"]
    return dict(gear=(y["gear_cheek"][0] - Y0, y["gear_cheek"][0] - Y0 + CH_T), mid=(y["mid"][1] - Y0 - CH_T, y["mid"][1] - Y0),
                far=(y["far"][0] - Y0, y["far"][1] - Y0))


def frame_solid(P):
    """Drum frame (PLA, one print standing on its front face), rail frame: a front wall that bolts to the rail's rear end,
    a floor and three cheeks. It also stands on a table on its floor (test stage 3)."""
    from shapely.geometry import Point, Polygon
    from cad.lib import fasteners as FF
    import launch_d54 as D54
    n = N(P)
    y, Y0 = n["y"], n["Y0"]
    wd, uf = n["w_d"], n["u_block"]
    ch = _cheeks(P)
    u1 = U_D - 16.0
    y0, y1 = ch["gear"][0], ch["far"][1]
    s = [box(uf - FR_FRONT, uf, y0, FR_YP, FR_W0, 30.0), box(uf - FR_FRONT, uf, -FR_YP, FR_YP, FR_W0, 37.5), box(uf - FR_LUG, uf, 18.0, FR_YP, FR_W0, 37.5),
         box(uf - FR_FRONT, uf, -28.0, 28.0, FR_W0, 51.4), box(u1, uf, y0, y1, FR_W0, FR_FLOOR)]
    prof = Polygon([(uf, FR_W0), (uf, 30.0), (uf - 13.0, 40.5), (U_D + 12.0, wd + 13.5), (U_D, wd + 16.0), (U_D - 13.0, wd + 11.0), (u1, wd), (u1, FR_W0)])
    prof = prof.union(Point(U_D, wd).buffer(17.0, 64)).intersection(Polygon([(uf, 0), (uf, 200), (u1, 200), (u1, 0)]))
    big = prof.union(Point(U_D, wd).buffer(26.0, 64)).intersection(Polygon([(uf, 0), (uf, 200), (u1 - 8.0, 200), (u1 - 8.0, 0)]))
    # as printed (up = -u) the round parts must rise at 45 deg: fill up to the 45 deg tangent on their upper side
    def ramp(r, w_lo):
        k = r * math.sqrt(2.0)
        return Polygon([(U_D + r / math.sqrt(2.0), wd + r / math.sqrt(2.0)), (U_D + k + wd - w_lo, w_lo), (U_D, w_lo), (U_D, wd)])
    prof, big = prof.union(ramp(17.0, 36.5)), big.union(ramp(26.0, 36.5))
    s += [_rail_poly(prof, *ch["gear"]), _rail_poly(prof, *ch["mid"]), _rail_poly(big, *ch["far"])]
    f = prim.union(s)
    Md = tf.mul(tf.T(U_D, -Y0, wd), tf.Rx(-90))                            # drum frame -> rail frame (turned to rail axes)
    c = [prim.place(cyl(SHAFT_R + BUSH, 200.0, z=y["gear_cheek"][0] - 5.0) ^ cyl(40.0, y["mid"][1] + 1.0 - y["gear_cheek"][0] + 5.0, z=y["gear_cheek"][0] - 5.0), Md),
         prim.place(cyl(17.5, 30.0, z=y["far"][0] - 1.0), Md)]
    for r, (ya, yb) in ((SHAFT_R + BUSH, ch["gear"]), (SHAFT_R + BUSH, ch["mid"]), (17.5, ch["far"])):      # 45 deg roofs over the bores (print's top is -u)
        h, q = r + 0.8, r / math.sqrt(2.0)
        t = r * math.sqrt(2.0) - h
        c.append(_rail_poly([(U_D, wd), (U_D - q, wd - q), (U_D - h, wd - t), (U_D - h, wd + t), (U_D - q, wd + q)], ya - 1.0, yb + 1.0))
    # a window in the floor under the drum and in the cheeks (45 deg pointed towards the print's top, -u)
    yy = (y["dtip"] - Y0 - 2.0, y["fl_far"][1] - Y0 + 2.0)
    ym, h = 0.5 * (yy[0] + yy[1]), 0.5 * (yy[1] - yy[0])
    c.append(_ext_w([(uf - 20.0, yy[0]), (u1 + 22.0, yy[0]), (u1 + 22.0 - h, ym), (u1 + 22.0, yy[1]), (uf - 20.0, yy[1])], FR_W0 - 1, FR_FLOOR + 1))
    # a notch in the floor's rear edge between the two right cheeks: only through it an L key can turn the right one of the two screws to the rail
    # (docs/review/buildable.md; the cheeks carry the pull into the front wall, 13 mm of floor stay between the notch and the window)
    c.append(box(u1 - 1.0, u1 + 20.0, -48.7, -20.0, FR_W0 - 1, FR_FLOOR + 1))
    # D67: the notch takes away the foot of the window's right 45 deg side; what was left of the floor there would start in the air as printed. Off with it:
    # from the window's point on, the floor's edge climbs at 45 deg to the notch
    ua, yn = u1 + 22.0 - h, -21.0
    c.append(_ext_w([(ua, ym), (ua - (ym - yn), yn), (ua + (ym - yn), yn)], FR_W0 - 1, FR_FLOOR + 1))
    for (yy_, ww) in D54.WINCH_SCREWS:
        t_ = FR_LUG if yy_ > 0 else FR_FRONT
        c.append(prim.place(FF.m3_counterbore(t_ + 1.0, head_depth=t_ - 3.0, head_d=fits.M3_HEAD_WIDE_D), tf.mul(tf.T(uf - t_, yy_, ww), tf.Ry(-90))))
    for (yy_, ww) in D54.WINCH_KEYS:
        c.append(D54.key_pocket(uf, yy_, ww, -1))
    f = prim.diff(f, c)
    for nm, yc, back in fingers(P):
        if back > 0:                                                       # pad under the collar's finger
            f = f + box(uf - FR_FRONT - back, uf - FR_FRONT + 0.1, yc - 4.7, yc + 6.6, FR_FLOOR - 0.1, 37.0)
        ua, yr = uf - FR_FRONT - back, yc + FIN_B / 2 + FIN_RIB
        f = f + box(ua - 3.0, ua + 0.1, yr, yr + 1.8, FR_FLOOR - 0.1, 35.0)
        f = f - prim.place(FF.m3_tap(5.8), tf.mul(tf.T(ua, yc, FIN_FOOT), tf.Ry(-90)))
    # guide rib: the free drum cannot wander towards the collar's teeth (0.5 off the drum's face, near its rim)
    yg = y["droot"] - Y0 - 0.5
    f = f + _rail_poly([(uf - FR_FRONT + 0.1, FR_FLOOR - 0.1), (uf - FR_FRONT + 0.1, 49.0), (U_D + 26.5, 46.0), (U_D + 26.5, 38.0), (uf - FR_FRONT - 6.0, FR_FLOOR - 0.1)], yg - 6.0, yg)
    k = []
    for a, r, h in [(a, 20.2, FF.m3_tap(CH_T - 1.0, horizontal=True)) for a in BUSH_SCREW_DEG] + [(BUSH_PEG_DEG, 20.4, cyl(2.6, 6.0, z=-3.4))]:
        q = tf.apply(Md, np.array([[r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), y["far"][1]]]))[0]      # far bearing plate
        k.append(prim.place(h, tf.mul(tf.T(*q), tf.Rx(-90))))
    return prim.tidy(prim.diff(f, k))


def _ext_w(poly, w0, w1):
    from shapely.geometry import Polygon
    return prim.extrude(prim.shapely_cs(Polygon(poly)), w1 - w0, z=w0)


def fingers(P):
    """The two rubbing fingers (the same print twice): (name, middle y in the rail frame, extra pad behind its foot)."""
    y, Y0 = N(P)["y"], N(P)["Y0"]
    land = 0.5 * (y["c_in"] - COLLAR_L + y["c_out"])                       # the collar's band that is there in both positions
    return [("collar", land - Y0, R_FL - COLLAR_R + FIN_MORE), ("drum", 0.5 * (y["fl_far"][0] + y["fl_far"][1]) - Y0, 0.0)]


def finger_solid(P):
    """Rubbing finger (TPU, lying on its side), local (d, y, w): d from its foot's back face towards the drum axis, y across,
    w up as in the rail frame. A stiff foot screwed to the frame's front wall, a 2 mm bending strip, a rounded rubbing pad at the axis' height."""
    from cad.lib import fasteners as FF
    n = N(P)
    reach = -(U_D - (n["u_block"] - FR_FRONT)) - R_FL                      # foot face to the drum's rim
    from shapely.geometry import Point, box as sbox
    from shapely.ops import unary_union
    d1 = reach + FIN_PRESS
    w_s = 41.0
    pr = unary_union([sbox(0, FR_FLOOR + 0.6, FIN_T0, FIN_FOOT + 5.2), sbox(0, FR_FLOOR + 0.6, 4.0, w_s), sbox(0, 35.2, d1 - 1.2, w_s), sbox(d1 - 1.2 - FIN_T, 35.2, d1 - 1.2, n["w_d"] + 3.0),
                      Point(d1 - 2.7, n["w_d"]).buffer(2.7, 32)]).buffer(1.0, 16).buffer(-2.0, 16).buffer(1.0, 16)
    f = _rail_poly(pr, -FIN_B / 2, FIN_B / 2)
    return prim.tidy(f - prim.place(FF.m3_counterbore(FIN_T0 + 1.0, head_depth=6.0), tf.mul(tf.T(FIN_T0, 0.0, FIN_FOOT), tf.Ry(90))))


def finger_place(P, yc, back):
    n = N(P)
    M = tf.mul(tf.T(n["u_block"] - FR_FRONT - back, yc, 0.0), np.diag([-1.0, -1.0, 1.0, 1.0]))
    return tf.mul(n["W"], M)


# ------------------------------------------------------------------------------------------------ drive bracket (deck)
BR_FOOT_X = (-160.0, -47.0)   # deck foot, clear of the bay (y 60) and of the Jetson tray (x -45.2)
BR_FOOT_Y0 = 38.0             # the foot reaches back to here (the motor plate's foot ends at y 37)
BR_EAR = (-160.0, -116.5, 20.0)   # and to y 20 beside the motor plate's foot (x0, x1, y0)
BR_FOOT_T = 8.0
BR_RIB_W, BR_RIB_Y0, BR_RIB_FREE = 8.0, 38.0, 42.0   # ribs on the motor side: width, how far back, how far below the middle post they start
IDX_FREE = 26.7               # the SW_INDEX lever's nub (free) stands this far from the main axis: 0.7 off the cam's valleys, 1.8 pressed on its bumps
IDX_Y = 23.7                  # front face of the tower the lever is screwed to


IDX_TURN = 60.0               # D57: the lever sits one bump (60 deg) further round the main axis, below it: the stand stays inside the print bed


def _idx(q):
    """(x, z) of the lever drawn upright in front of the main axis -> its real place, IDX_TURN round the axis (downwards)."""
    a = math.radians(IDX_TURN)
    c, s_ = math.cos(a), math.sin(a)
    return [(x * c + z * s_, -x * s_ + z * c) for x, z in q]


def idx_place(P):
    """SW_INDEX lever (the same print as the launcher's two) -> world: drawn upright in front of the cam (+x side), its nub at the
    height of the main axis, its root screw 45 mm below, then all of it turned IDX_TURN down round the main axis (one bump of
    the cam: it clicks at the same shaft angles)."""
    import launch_d54 as D54
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = (0, 0, 1), (0, 1, 0), (-1, 0, 0)
    M[:3, 3] = (IDX_FREE + D54.SW_H, IDX_Y - D54.SW_B - 0.2, -D54.SW_X)
    return tf.mul(tf.Ry(IDX_TURN), M)


def idx_deg(P, wiper):
    """Lever angle (deg about its root, the sign of the joint) at a main shaft angle: how far the cam's bump pushes the nub."""
    import drum as DR
    import launch_d54 as D54
    g = DR.G(P)
    r = max(DR.idx_centre_r(g, a - wiper) for a in (-1.5, 0.0, 1.5)) - g["nub_r"] - 0.3
    return -math.degrees(max(0.0, r - IDX_FREE) / D54.SW_X)


def bracket_geom(P):
    from shapely.geometry import Point, Polygon, LineString
    from shapely.ops import unary_union
    import launch_d54 as D54
    n = N(P)
    dz = n["deck_z"]
    row = [np.array(q) for q in n["row"]]
    f0, f1 = BR_FOOT_X
    xr = IDX_FREE + D54.SW_H
    tower = Polygon(_idx([(xr - 8.0, -54.0), (xr + 13.4, -54.0), (xr + 13.4, -1.5), (xr + 2.4, -1.5), (xr + 2.4, -20.0), (xr - 8.0, -33.0)]))
    beam = LineString([row[0], row[-1]]).buffer(20.0, 32)                                          # along the three posts
    legs = Polygon([(f0, dz), (f1, dz), (f1, dz + 26.0), (row[0][0] + 14.0, row[0][1] - 4.0), (row[2][0] + 6.0, row[2][1] - 12.0), (f0 + 12.0, dz + 81.0), (f0, dz + 26.0)])   # rear edge 3 mm off the winch frame's front wall
    tx, tz = tower.centroid.x, tower.centroid.y
    arm = unary_union([tower.buffer(4.0), LineString([row[0], (tx, tz)]).buffer(11.0), LineString([(f1 - 11.0, dz + 20.0), (tx, tz)]).buffer(11.0)])
    plate = unary_union([legs, beam, arm]).difference(Point(0.0, 0.0).buffer(24.0, 128))
    plate = plate.buffer(3.0, 16).buffer(-6.0, 16).buffer(3.0, 16)
    # windows, struts between them from the foot up to the posts
    keep = unary_union([beam, tower.buffer(5.0), Polygon([(f0 - 5, dz), (f1 + 5, dz), (f1 + 5, dz + 24.0), (f0 - 5, dz + 24.0)]),
                        LineString([row[1], (f1 - 14.0, dz + 20.0)]).buffer(7.0), LineString([row[1], (f0 + 12.0, dz + 20.0)]).buffer(7.0)])
    win = plate.buffer(-12.0, 16).difference(keep).buffer(-6.0, 16).buffer(6.0, 16)
    win = unary_union([q for q in getattr(win, "geoms", [win]) if q.area > 400.0])
    # ribs behind the gears (D58): the teeth push 10 mm in front of the 8 mm plate, without ribs all three posts leaned 1.3 mm at a
    # 50 N pull. Along the two struts and the rear edge, from the foot up to just below the gears' tips (r 35)
    ends = [np.array([f1 - 14.0, dz + 20.0]), np.array([f0 + 12.0, dz + 20.0])]                        # the lower ends of the two struts
    under = [row[1] + BR_RIB_FREE * (q - row[1]) / np.linalg.norm(q - row[1]) for q in ends]
    ribs = [LineString(q).buffer(BR_RIB_W / 2, 8) for q in (
        [under[0], ends[0], (f1 - 14.0, dz + 4.0)], [under[1], ends[1], (f0 + 12.0, dz + 4.0)],
        [(-162.5, -64.7), (f0 + 17.4, dz + 80.5), (f0 + 5.5, dz + 25.0), (f0 + 5.5, dz + 4.0)])]
    tips = unary_union([Point(*q).buffer(35.0 + 2.0, 64) for q in row])
    ribs = unary_union(ribs).difference(tips).intersection(plate.union(tower))
    return dict(plate=plate.union(tower), win=win.difference(ribs), tower=tower, ribs=ribs)


def bracket_solid(P):
    """Gear stand (PLA, one print lying on its front face, everything grows straight up from it): the plate in front of
    the gears, the three d20 posts of the row of gears, the tower for the SW_INDEX lever, the foot (2 x M3 x 8 into the deck)."""
    import launch_d54 as D54
    from cad.lib import fasteners as FF
    n = N(P)
    b0, b1 = BR_Y
    dz = n["deck_z"]
    G_ = bracket_geom(P)

    def ext_y(poly, y0, y1):
        return prim.place(prim.extrude(prim.shapely_cs(poly), y1 - y0, z=0.0), tf.mul(tf.T(0, y1, 0), tf.Rx(90)))
    f0, f1 = BR_FOOT_X
    s = [ext_y(G_["plate"].difference(G_["win"]), b0, b1), ext_y(G_["tower"], IDX_Y, b1),
         box(f0, f1, BR_FOOT_Y0, b1, dz, dz + BR_FOOT_T), box(BR_EAR[0], BR_EAR[1], BR_EAR[2], b1, dz, dz + BR_FOOT_T)]
    s += [ext_y(q, BR_RIB_Y0, b0 + 0.5) for q in getattr(G_["ribs"], "geoms", [G_["ribs"]])]
    for x, z in n["row"]:
        s += [cylY(POST_R, BAR_Y[1], b0 + 0.5, x=x, z=z), cylY(POST_NECK, POST_Y, BAR_Y[1] + 0.5, x=x, z=z), cylY(POST_R + 5.0, b0 - 0.3, b0 + 0.5, x=x, z=z)]
    for x, ye in ((f0 + 3.0, BR_EAR[2]), (BR_EAR[1] - 3.0, BR_EAR[2]), (f1 - 3.0, BR_FOOT_Y0), (-76.0, BR_FOOT_Y0)):                         # ribs from the foot up the plate
        M = np.array([[0, 0, 1, x - 3.0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        s.append(prim.place(prim.extrude(prim.poly_cs([(ye, dz + 1.0), (b0 + 0.5, dz + 1.0), (b0 + 0.5, dz + 24.0), (ye + 3.0, dz + BR_FOOT_T), (ye, dz + BR_FOOT_T)]), 6.0), M))
    M = idx_place(P)
    add, cut = D54.lever_host(7.0)
    s += [prim.place(a, M) for a in add]
    b = prim.union(s)
    c = [prim.place(q, M) for q in cut]
    for k, (x, z) in enumerate(n["row"]):
        c.append(prim.place(prim.chamfer_ring(POST_NECK + 0.01, 0.0, 1.0, z=0.0, top=True), tf.mul(tf.T(x, POST_Y, z), tf.Rx(90))))
        if k in (0, N_IDLER - 1):
            c.append(prim.place(FF.m3_tap(8.0), tf.mul(tf.T(x, POST_Y, z), tf.Rx(90))))
    for (x, yy) in bracket_deck_holes(P):
        c.append(FF.m3_counterbore(BR_FOOT_T + 1.0, head_depth=5.0, horizontal=True).translate((x, yy, dz + BR_FOOT_T)))
        c.append(prim.cyl(3.4, 30.0, x=x, y=yy, z=dz + BR_FOOT_T - 1.0))
    return prim.tidy(prim.diff(b, c))


def bracket_deck_holes(P):
    return [(-146.0, 28.0), (-110.0, 43.4)]


# ------------------------------------------------------------------------------------------------ Jetson on the deck
JET = (103.0, 90.5, 35.0)     # Orin Nano developer kit envelope with its fan (y long side x x short side, height)
JET_X = (-43.2, 47.3)         # short side along x, the port edge 13 mm from the deck front (rover bolts in front of it)
JET_Y = (-55.0, 48.0)         # on the motor side of the deck front, under the motor plate (its edge 27 above)


JET_RIM = 2.4                 # the rim round it, printed on the deck
JET_GAP = (0.4, 0.8)          # room between Jetson and rim at the back (x) and on each side (y): the rim was exactly as wide as the Jetson (D69)


def jetson_rim(P):
    """Rim on the deck round the Jetson (no tray, no screws), open at the port edge (+x) so every plug stays reachable from
    the deck front; two low corners in front, a slot for the cables towards the electronics box, two slots for a strap or
    cable tie over the Jetson."""
    dz = N(P)["deck_z"]
    r = JET_RIM
    (x0, x1), (y0, y1) = (JET_X[0] - JET_GAP[0], JET_X[1]), (JET_Y[0] - JET_GAP[1], JET_Y[1] + JET_GAP[1])
    t = box(x0 - r, x1 - 0.3, y0 - r, y1 + r, dz - 0.01, dz + 10.0) - box(x0, x1 + 1.0, y0, y1, dz - 1, dz + 11.0)
    t = t + box(x1 + 0.4, x1 + 0.4 + r, y0 - r, y0 + 5.0, dz - 0.01, dz + 3.0) + box(x1 + 0.4, x1 + 0.4 + r, y1 - 5.0, y1 + r, dz - 0.01, dz + 3.0) \
        + box(x1 - 2.0, x1 + 1.0, y0 - r, y0 - 0.2, dz - 0.01, dz + 3.0) + box(x1 - 2.0, x1 + 1.0, y1 + 0.2, y1 + r, dz - 0.01, dz + 3.0)
    t = t - box(-40.0, -15.0, y1 - 3.0, y1 + r + 1.0, dz + 3.0, dz + 11.0)                          # USB cable to the box
    return t - box(0.0, 14.0, y0 - r - 1.0, y1 + r + 1.0, dz + 0.4, dz + 5.0)                       # strap


def jetson_solid(P):
    dz = N(P)["deck_z"]
    j = box(JET_X[0], JET_X[1], JET_Y[0], JET_Y[1], dz, dz + 22.0)
    return j + box(JET_X[0] + 8.0, JET_X[1] - 8.0, JET_Y[0] + 10.0, JET_Y[1] - 10.0, dz + 21.99, dz + JET[2])


RIDGE = 3.0                   # height of the low ridges on the deck
RIDGE_GAP = 0.4


def deck_extra(P):
    """On the deck, WORLD: low ridges that place the gear stand (the screws only hold it down) and the electronics box, the
    Jetson's rim, two rover bolts near the gear stand."""
    dz, g, h = N(P)["deck_z"], RIDGE_GAP, RIDGE
    (f0, f1), y1 = BR_FOOT_X, BR_Y[1]
    r = [(f0 - g - 5.0, f0 - g, 24.0, y1), (f0 + 10.0, f1 - 15.0, y1 + g, y1 + g + 2.7), (f0, BR_EAR[1] - 4.5, BR_EAR[2] - g - 5.0, BR_EAR[2] - g)]
    rim = jetson_rim(P) + box(f1 + g, JET_X[0] - JET_RIM + 0.1, 39.0, y1 - 6.2, dz - 0.01, dz + h) \
        + box(-48.5 + g, JET_X[0] - JET_RIM + 0.1, -8.0, 36.0, dz - 0.01, dz + h)                   # beside the motor plate's foot
    return dict(add=[box(a, b, c, d, dz - 0.01, dz + h) for a, b, c, d in r] + [rim], bolts=[(-175.5, 45.0), (-100.0, 67.0)])


# ------------------------------------------------------------------------------------------------ module contract
def _bed(solid, R=None, rz=0.0):
    import launch as LA
    return LA.best_bed(solid, rz) if R is None else LA.bed(solid, R, rz)


def parts(P):
    import launch_d54 as D54
    n = N(P)
    W, I4 = n["W"], tf.I4
    out = []

    def add(name, solid, mat, joint=None, place=I4, R=I4, rz=0.0, color="#9aa4ae", infill=1.0, **kw):
        kw2 = dict(joint=joint) if joint else {}
        out.append(Part(name, solid, mat, place=place, print_tf=None if mat == "bought" else _bed(solid, R, rz), color=color,
                        **(dict(infill=infill) if mat != "bought" else {}), **kw2, **kw))
    add("winch_shaft", shaft_solid(P), "PPA-CF", "winch_shaft", R=tf.Rx(180), color="#3a3f45",
        notes="Winch shaft with a coarse screw on it; prints standing on its thick end with a brim, no support")
    add("winch_gear", gear_solid(P), "PPA-CF", "winch_shaft", R=tf.Rx(180), color="#d97a00",
        notes="Winch gear, 20 teeth, on the shaft's six sided end, one M3 x 8 through its hub; the hub runs in the bar over the posts")
    add("winch_collar", collar_solid(P), "PPA-CF", "winch_collar", color="#ff4f00",
        notes="Screw collar: a big nut with 6 teeth on its face. Motor backward screws it into the drum, forward out of it")
    add("winch_drum", drum_solid(P), "PPA-CF", "winch_drum", R=tf.Rx(180), color="#9aa4ae",
        notes="Line drum in one print, 6 teeth on its motor side; prints on its flat side, no support")
    add("winch_line_pack", pack_solid(P), "bought", "winch_drum", color="#f0f0f0",
        bought_ref=f"Dyneema braid 1 mm, {LINE_ON:g} m (LINE)", notes="The line on the drum (drawn at the mid pack radius)")
    ig = idler_solid(P)
    for k in range(N_IDLER):
        add(f"winch_idler_{k + 1}", ig, "PLA", f"winch_idler_{k + 1}", color="#2563eb",
            notes="One of three equal gears, 26 teeth, in a row between the main gear and the winch gear")
    add("winch_idler_bar", bar_solid(P), "PLA", R=tf.Rx(90), color="#5a5f65",
        notes="Bar over the ends of the three posts: holds them together, keeps the three gears on and the winch gear at the right distance; 2 x M3 x 8")
    add("winch_bushing", bushing_solid(P), "PPA-CF", place=tf.mul(W, tf.T(U_D, -n["Y0"], n["w_d"]), tf.Rx(-90)), R=tf.Rx(180), color="#3a3f45",
        notes="Round bearing plate at the shaft's thick end: a peg and one M3 x 8; take it off and the shaft comes out")
    add("winch_frame", frame_solid(P), "PLA", place=W, R=tf.Ry(90), rz=45.0, color="#aab4be", infill=1.0,
        notes="Winch frame: three walls on a floor. Bolts to the rear end of the rail (2 x M3 x 8 and two loose square blocks), "
              "stands on a table on its floor; prints standing on its bolting face, no support")
    fi = finger_solid(P)
    for nm, yc, back in fingers(P):
        add(f"winch_finger_{nm}", fi, "TPU", place=finger_place(P, yc, back), R=tf.Rx(90), color="#e0b040",
            notes="Soft rubbing finger, the same print twice, one M3 x 8 through its foot into the winch frame: " + (
                "holds the collar back a little so that it screws along the shaft" if nm == "collar" else "a light brake on the drum, so the line does not overrun"))
    add("winch_bracket", bracket_solid(P), "PLA", R=tf.Rx(-90), rz=-46.0, color="#9aa4ae", infill=1.0,
        notes="Gear stand: three posts for the three equal gears, the tower for the index contact lever, 2 x M3 x 8 into the deck; prints lying "
              "on its front face, no support")
    lv = D54.lever_solid(P)
    M = idx_place(P)
    add("winch_sw_index", lv, "PLA", "winch_idx_lever", place=tf.mul(tf.T(*(-M[:3, 3] * np.array([1.0, 0.0, 1.0]))), M), R=tf.Rx(90), color="#5fae5f",
        notes="Contact lever felt by the main gear's six bumps: tells the computer how far the shaft has turned; the same print as the two on the launcher")
    out.append(Part("base_jetson", jetson_solid(P), "bought", color="#2b2f33",
                    bought_ref="NVIDIA Jetson Orin Nano developer kit (in hand)",
                    notes="Jetson Orin Nano in its rim on the deck front, ports outward, a strap or cable tie over it"))
    from . import hardware
    return hardware.dress(P, out)


def joints(P):
    n = N(P)
    xd, zd = n["d"]
    B = tf.Rx(-90)
    q = idx_place(P)[:3, 3]
    return [
        Joint("winch_shaft", None, "rev", (xd, 0.0, zd), (0, 0, 1), base=B),
        *[Joint(f"winch_idler_{k + 1}", None, "rev", (x, 0.0, z), (0, 0, 1), base=B) for k, (x, z) in enumerate(n["row"])],
        Joint("winch_drum", None, "rev", (xd, 0.0, zd), (0, 0, 1), base=B),
        Joint("winch_collar_slide", None, "slide", (0.0, 0.0, 0.0), (0, 1, 0), limits=(-TRAVEL - 0.01, 0.01)),
        Joint("winch_collar", "winch_collar_slide", "rev", (xd, 0.0, zd), (0, 0, 1), base=B),
        Joint("winch_idx_lever", None, "rev", (float(q[0]), 0.0, float(q[2])), (0, -1, 0)),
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
    """Joint offsets (deg about world +y) at wiper 0 that put the teeth in the gaps: the first gear of the row on the main
    gear's 30T ring, each next one on the one before it, the winch gear on the last (0.25 deg scans)."""
    key = id(P)
    if key in _PHASE:
        return _PHASE[key]
    import drum as DR
    n = N(P)
    g = DR.G(P)
    cp_ = prim.place(DR.coupler(g, P), tf.mul(tf.T(*g["main_origin"]), tf.Rx(-90)))
    cp_ = cp_ ^ box(-60, 60, g["bus_s"][0] - 0.5, g["bus_s"][1] + 0.5, -80, 80)
    idl = idler_solid(P)
    ip, phi_i = cp_, []
    for xi, zi in n["row"]:
        at = lambda a: tf.mul(tf.T(xi, 0, zi), tf.Rx(-90), tf.Rz(a))
        phi_i.append(_scan(ip, idl, at, 360.0 / Z_IDLER))
        ip = prim.place(idl, at(phi_i[-1]))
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
    th_i = {f"winch_idler_{k + 1}": (-1.0) ** (k + 1) * Z_BUS / Z_IDLER * w + a for k, a in enumerate(ph["i"])}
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
    return {"winch_shaft": th_s, **th_i, "winch_collar_slide": slide, "winch_collar": th_c, "winch_drum": th_d,
            "winch_idx_lever": idx_deg(P, w)}


def allowed(P):
    return [
        Allow("winch_line_pack", "launch_line_*", "the line leaves the pack at the drum top", max_vol=2.0),
        Allow("winch_finger_collar", "winch_collar", "soft finger drawn unbent: it presses on the collar", max_vol=420.0),
        Allow("winch_finger_drum", "winch_drum", "soft finger drawn unbent: it presses on the drum's rim", max_vol=90.0),
        Allow("winch_sw_index", "drum_coupler", "the nub rides on the bumps", max_vol=2.0),
        Allow("winch_finger_*", "winch_frame", "soft finger on the wall", max_vol=2.0),
    ]


def clearances(P):
    return [Clearance("winch_collar", "winch_frame", 0.2, "collar 0.3 off the middle wall at its out position"),
            Clearance("drum_coupler", "winch_bracket", 0.4, "main gear 0.5 behind the gear stand"),
            Clearance("winch_idler_[123]", "winch_bracket", 0.2, "gears of the row on their posts"),
            Clearance("winch_bracket", "winch_frame", 1.5, "gear stand in front of the winch frame: they stand on different parts"),
            Clearance("winch_bracket", "motor_*", 0.5, "ribs of the gear stand behind the motor unit"),
            Clearance("winch_idler_[123]", "winch_idler_bar", 0.3, "gears of the row behind the bar"),
            Clearance("winch_drum", "winch_frame", 0.4, "drum between the walls, 0.5 off the guide rib"),
            Clearance("winch_shaft", "winch_drum", 0.2, "drum runs on the shaft"),
            Clearance("launch_carriage_yoke", "winch_*", 0.8, "the drawn yoke over the winch frame's front wall"),
            Clearance("launch_carriage", "winch_frame", 0.5, "the drawn sled over the winch frame's front wall")]


def meshes(P):
    import drum as DR
    g = DR.G(P)
    fz = GEAR_Y[1] - GEAR_Y[0]
    F = tf.T(0, 0, GEAR_Y[0])
    row = [f"winch_idler_{k + 1}" for k in range(N_IDLER)]
    return [Mesh("drum_coupler", row[0], M_G, Z_BUS, Z_IDLER, face_a=g["bus_s"][1] - g["bus_s"][0],
                 frame_a=tf.T(0, 0, g["bus_s"][0]), face_b=fz, frame_b=F, why="main gear's 30T ring to the first gear of the row"),
            *[Mesh(a, b, M_G, Z_IDLER, Z_IDLER, face_a=fz, face_b=fz, frame_a=F, frame_b=F, why="equal gears of the row") for a, b in zip(row, row[1:])],
            Mesh(row[-1], "winch_gear", M_G, Z_IDLER, Z_DRUM, face_a=fz, face_b=fz, frame_a=F, frame_b=F, why="last gear of the row to the winch gear 20T")]


def audit_states(P):
    out = []
    for w in np.arange(0.0, 2.0 * 360.0 / Z_BUS, 0.5):               # all meshes over at least one pitch
        out.append(dict(phase="winch_mesh", wiper_deg=float(w), clutch=1.0))
    for c in np.linspace(0.0, 1.0, 12):                              # the collar along its thread (backward: drum still)
        w = -CLUTCH_DEG * c
        out.append(dict(phase="winch_clutch", wiper_deg=float(w), clutch=float(c), winch_deg=0.0))
    for d in np.arange(0.0, 60.0, 5.0):                              # collar out, drum anywhere
        out.append(dict(phase="winch_free", wiper_deg=0.0, clutch=0.0, winch_deg=float(d)))
    for w in np.arange(0.0, 60.0, 0.5):                              # index lever over one cam period
        out.append(dict(phase="winch_index", wiper_deg=float(w), clutch=1.0))
    return out


def checks(P, asm=None):
    """The whole build's screws and inserts against what is in hand (cad.parts.hardware)."""
    from . import hardware
    return hardware.check(P, asm)


def loose(P):
    """Parts held with play on purpose (the audit counts them as touching up to this gap)."""
    return [("winch_idler_[123]", "winch_bracket", 0.35, "gears that turn on their posts")]


def grounded(P):
    return ["winch_bracket", "frame_*"]


def deck_holes(P):
    return [tuple(map(float, h)) for h in bracket_deck_holes(P)]


DROP = [
    # selector drum (only the main gear and the main shaft stay); the old end cap and index contact
    "drum_magnet_cap", "drum_index_block", "drum_index_lever",
    "drum_bracket_*", "drum_dog_post", "drum_drum_a", "drum_drum_b", "drum_fork", "drum_hand_lever", "drum_n20*",
    "drum_sw_lever_*", "drum_switch_block", "drum_axle", "drum_collar", "drum_gear_reel", "drum_idler", "drum_idler_gear",
    "drum_rail", "drum_reel_washer", "drum_dogring_launch",
    # frame: the AS5600 bracket and board (no magnet; SW_INDEX is the encoder), the N20 driver chain and the load cell
    "frame_as5600_bracket", "frame_pcb_as5600", "frame_pcb_mp1584", "frame_pcb_drv8833", "frame_pcb_hx711",
]


def drop(P):
    return list(DROP)


def r_pack(line_out_m):
    """Pack radius (mm) with line_out_m paid out of the 9 m."""
    left = max(0.0, LINE_ON - float(line_out_m)) * 1000.0
    return math.sqrt(R0 ** 2 + left * LINE_A / (math.pi * WG))


def line_head(P, S):
    """Tether start, WORLD: ([(points, allowed)], tangent point). The line leaves the TOP of the drum tangentially: the
    tangent point sits at the pack radius over the drum axis (rail w = w_d + r_pack) and, on the narrow groove, at the
    line's sideways place (S key line_y_mm, default 0: the mid groove). At the mid pack radius it is exactly on the line
    axis; empty or full, the line runs from there straight to the hole in the yoke (the line check measures the angle)."""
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
    """The whole D51 build order in plain words (steps_d54.py), sorted by stage."""
    import steps_d54
    return sorted(steps_d54.build_steps(P, PLAY_DEG, CLUTCH_DEG, RATIO), key=lambda d: d["stage"])
