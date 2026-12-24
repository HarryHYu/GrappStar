"""D51 MVP base station: the IN-LINE spincast reel and its drive (with its gear cap and lane guard), the end block
(subsystem "spincast").

D51 (base/spec/D51.md, DECISIONS D51, D51g): one wiper motor, the direction picks the job. FORWARD cocks and fires
through sprag #1 (launch.py, D50 launch drive); BACKWARD reels. The reel is the builder's ground-station spincast
(kedge/gs/gs_gen.py: stationary spool, rotor with a pickup pin, friction drag disc, cover with the eye) and it sits ON
THE DART AXIS (D51g, hard rule): the spool axis IS the rail axis at the fixed pitch, the reel hangs behind the rail's
rear end on the reel frame, and the line leaves the cover eye straight along the dart axis to the pusher hole and the
tail tie. No turn pulley, no rail-rear pulleys, no line under the rail. The drive turns the corner, never the line:
- drum_coupler's 50T bus gear (y 40..48) drives the CLUSTER (spur 25T + d8 shaft) through the drive bracket on the
  deck; a bevel pair 20T / 20T m1.5 (apex at world y 72) turns the drive onto the LANE, a d10 shaft parallel to the rail
  on its motor side (rail y -68, w 42); at the reel the lane gear 20T, an idler 28T (693ZZ) and the rotor gear 32T
  turn the rotor about the dart axis: rotor = 2 x 20/32 = 1.25 x wiper, both directions (no one-way). A backward wiper
  run winds (the drag disc slot pushes the pickup pin OUT), a forward run unwinds (pin IN: at the shot the line peels
  off the front of the stationary spool, over the rotor and out through the eye on the axis);
- the self-locking wiper worm holds the tow tension (rotor geared to the shaft).
Also here: launch_end_block (replaces the aim housing and the strut: deck feet, the sleeve end bushing and the pad on
the rail's outboard wall at the old aim lug holes: the fixed rail angle), and drop(P): the D50 parts D51 leaves out.
(The D50 LAUNCH dog ring's hex bore is now part of the D51 launch sleeve, launch.py.)

Frames: world (x forward, y left, z up, origin on the main axis); rail (u, y, w) as launch.py. REEL frame: origin on the
LINE axis at the eye (rail u_eye, y_axis, w_axis: parallel to the dart axis through the tail knot), local z = +u (forward along the dart axis, the reel body at z < 0),
local x = +w, local y = -y (right handed). The lane and idler frames are the reel frame moved to their axes (same z).
Polar angle psi in the reel frame: from +x (rail up) towards +y.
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

DECK_T = 6.0                  # foot flange thickness on the deck
M_G = 1.5                     # module of every reel drive gear

# ---- reel stack, reel frame z (0 = eye front face, negative = behind the eye, towards the reel's rear)
EYE_DU = 26.7                 # eye 26.7 behind the rail rear end (the cocked yoke reaches 24.0 behind it)
R_NOSE, Z_NOSE = 8.0, -3.0    # nose: front wall z -2.5..0 with the eye, cone r 8 at z -3 ...
R_COV, Z_CONE = 33.0, -28.0   # ... to r 33 at z -28 (45 deg), cylinder r 33 back to the frame plate
COV_T = 2.5
R_EYE = 1.6                   # eye bore d3.2 (1 mm line), rounded mouths
ZF = -32.0                    # rotor face
R_ROT = 26.0                  # rotor d52 (the GS rotor scaled to the 12 m spool)
PIN_OUT = 3.0
CORE_R = 14.0                 # spool core r 14 (d28), 4 deg taper; 12 m of 1 mm Dyneema fills it to r 21
LINE_FULL_R = 21.0
PL = (-74.0, -69.0)           # reel frame rear plate (the stub runs in a plain bushing in it and in the spool)
GZ = (-82.0, -75.0)           # rear gear plane: lane gear 20T, idler 28T, rotor gear 32T (face 7)
CAP = (-86.0, -83.0)          # gear cap plate behind the gears; its rim reaches the frame plate (-74)
SP_REAR = (PL[1], PL[1] + 4.0)            # spool rear flange -69..-65 (d48, 3 screw tabs) on the plate
SP_FRONT = (ZF - 17.0, ZF - 14.0)         # front flange -49..-46 (d46), inside the rotor skirt (to -50)
SKIRT_Z0 = ZF - 18.0
SHOULDER = 1.8                            # spool shoulder r 12 in front of the front flange
BOSS_Z1 = ZF - 6.5                        # spool front boss r 10 to -38.5 (the drag disc rides it)
DISC_Z = (ZF - 12.0, ZF - 9.3)            # drag disc -44..-41.3
PIN_Z = ZF - 6.5                          # pickup pin plane -38.5
PACK_R = 19.0                             # line pack drawn at about two thirds full
SPOOL_TAB_R, SPOOL_TAB_PSI = 26.5, (60.0, 180.0, 300.0)   # rear flange tabs: M3 x 8 from the front into the plate
TAB_R, TAB_PSI = R_COV + 4.5, (0.0, 120.0, 240.0)
IDLER_BRG = (-80.5, -76.5)    # idler 693ZZ, held by bosses on the cap (behind) and the frame plate (in front)
LANE_BOSS_Z1 = -55.0          # lane bushing boss in front of the frame plate
GUARD_R, GUARD_RI, GUARD_SOCKET = 8.0, 6.5, 6.0   # lane guard tube d16 / d13, 6 deep in the boss socket
GUARD_GAP = 17.5              # tube end to the bevel hub: the bevel sits on the lane 17 mm back while the rail goes on
Z_TEETH = dict(cluster=25, bevel=20, lane=20, idler=28, rotor=32)
FACE_BEV = 8.0
Y_APEX = 72.0                 # bevel apex (world y): cluster bevel back face y 57, lane on rail y -68
W_LANE = 42.0                 # lane and cluster centre height in the rail frame (w)
LANE_R = 5.0                  # lane d10, D flat 0.5 (prints on the flat)
FB_U = (-28.0, -18.0)         # lane front bushing beyond the bevel apex (over the cluster bevel), rail u
FB_Y0 = 63.8                  # its underside (world y), 1.1 over the cluster bevel's small end
POST_W = (59.5, 69.0)         # the post from the bracket plate to that bushing, rail w (clear of the cluster bevel)
POST_Y1 = 75.5                # its top (world y): 1.2 short of the yoke's -y edge (rail y -63.3) as the cocked yoke passes
CL_Y = (29.5, 62.5)           # cluster shaft (8 mm steel): rear bushing y 29.5..38.5 (bracket arm), plate bushing 48.5..56.2
BOSS_Y1 = 56.2                # plate bushing boss front face (the cluster bevel hub bears on it)
BR_Y = (48.5, 53.5)           # drive bracket plate (as the old reel bracket: 0.5 in front of the bus gear)
BR_X = (-56.5, 54.46)         # its deck foot (world x): the bay ends 1 mm behind it, the deck front 6 mm in front
FL_U = (-199.0, -190.32)      # reel frame flange on the rail-rear block (block u -190.27 .. -178.27)
RAIL_SCREWS = ((-10.0, 40.0), (10.0, 40.0), (-10.0, 54.0), (10.0, 54.0))   # rail (y, w): block <-> frame flange
KEEL_Y = (8.6, 14.6)          # keel webs |y| (reel frame)


# ------------------------------------------------------------------------------------------------ numbers
_N = {}
RM = np.array([[0.0, 0.0, 1.0, 0.0], [0.0, -1.0, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0]])   # reel axes in rail


def N(P):
    key = id(P)
    if key in _N:
        return _N[key]
    import launch as LA
    import launch_line as LN
    from cad.lib import gears
    d51 = getattr(P, "D51", None) or {}
    r = d51.get("reel", {})
    lay = getattr(P, "LAYOUT", {}) or {}
    ln = LA.L(P)
    g = LN.geom(ln)
    pitch = float(d51.get("pitch_deg", 34.0))
    n = dict(deck_z=float(lay.get("deck_top_z", -165.0)), pitch=pitch, ratio=float(r.get("rotor_ratio", 1.25)),
             cam=r.get("pin_cam", dict(dwell_in_deg=20.0, spiral_deg=18.0, dwell_out_deg=10.0)),
             u_eye=float(g["eye"][0]), y_axis=float(g["eye"][1]), w_axis=float(g["eye"][2]))
    W = LA._rail_to_world(P, pitch)
    n["W"] = W
    n["RF"] = tf.mul(W, tf.T(n["u_eye"], n["y_axis"], n["w_axis"]), RM)   # reel frame -> world
    n["cp"], n["sp"] = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    n["u_dir"] = np.array([n["cp"], 0.0, n["sp"]])
    # cluster on the bus gear circle at rail w = W_LANE (rail u < 0: behind the main axis)
    cd_c = gears.center_distance(M_G, 50, Z_TEETH["cluster"]) if hasattr(gears, "center_distance") else M_G * 37.5 + 0.1
    n["cd_c"] = cd_c
    u_c = -math.sqrt(cd_c ** 2 - W_LANE ** 2)
    n["u_c"] = u_c
    cw = tf.apply(W, np.array([[u_c, 0.0, W_LANE]]))[0]
    n["c"] = (float(cw[0]), float(cw[2]))                                   # cluster axis world (x, z), along +y
    n["y_lane"] = Y_APEX - 140.0                                            # rail y of the lane
    n["H"] = M_G * Z_TEETH["bevel"] / 2.0                                   # 1:1 bevel: apex 15 above each back face
    n["y_bev_a"] = Y_APEX - n["H"]                                          # cluster bevel back face (world y 57)
    n["u_bev_b"] = u_c - n["H"]                                             # lane bevel back face (rail u)
    # rear train in the reel frame plane (x = w - w_axis, y = -(rail y - y_axis))
    n["xl"], n["yl"] = W_LANE - n["w_axis"], -(n["y_lane"] - n["y_axis"])
    a = M_G * (Z_TEETH["lane"] + Z_TEETH["idler"]) / 2.0 + 0.1
    b = M_G * (Z_TEETH["idler"] + Z_TEETH["rotor"]) / 2.0 + 0.1
    d = math.hypot(n["xl"], n["yl"])
    ex = np.array([-n["xl"], -n["yl"]]) / d                                # lane -> reel axis
    ey = np.array([-ex[1], ex[0]])
    xa = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(0.0, a * a - xa * xa))
    cand = [np.array([n["xl"], n["yl"]]) + xa * ex + s * h * ey for s in (1, -1)]
    I = max(cand, key=lambda p: p[0])                                       # the higher one (larger w)
    n["xi"], n["yi"] = float(I[0]), float(I[1])
    n["cd_li"], n["cd_ir"] = a, b
    # pin cam: rho = rotor - disc (deg). Winding turns the rotor NEGATIVE about +u, the disc lags: rho < 0, pin OUT
    c = n["cam"]
    span = c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"]
    n["rho_in"] = 0.5 * span - 0.6
    n["rho_out"] = -0.5 * span + 0.6
    n["peg_r_in"] = R_ROT - 4.8 - PIN_OUT
    n["peg_r_out"] = R_ROT - 4.8
    _N[key] = n
    return n


def frame_at(n, x=0.0, y=0.0):
    """Reel-frame copy moved to the parallel axis through reel (x, y): -> world."""
    return tf.mul(n["RF"], tf.T(x, y, 0.0))


def rot_base(n):
    M = np.array(n["RF"], float).copy()
    M[:3, 3] = 0.0
    return M


def G1(n):
    """Bevel frame of cad.lib bevel_pair gear 1 (the cluster bevel) -> world: origin on the cluster axis at its back
    face (world y 57), x = -u (the lane runs that way from the apex), y = +w, z = +y (towards the apex)."""
    cp, sp = n["cp"], n["sp"]
    M = np.eye(4)
    M[:3, 0] = (-cp, 0.0, -sp)
    M[:3, 1] = (-sp, 0.0, cp)
    M[:3, 2] = (0.0, 1.0, 0.0)
    M[:3, 3] = (n["c"][0], n["y_bev_a"], n["c"][1])
    return M


def _pol(psi_deg, r, z):
    a = math.radians(psi_deg)
    return (r * math.cos(a), r * math.sin(a), z)


# ------------------------------------------------------------------------------------------------ reel solids (reel frame)
def rotor_gear_solid(P):
    """Rotor gear 32T m1.5 face 7 (local z 0..7 = reel z -82..-75), collar r 6 to 0.35 short of the frame plate (the
    stub's end stop), D bore on the stub (0.5 mm filed flat at x 3.5)."""
    from cad.lib import gears
    face = GZ[1] - GZ[0]
    col = PL[0] - 0.35 - GZ[1]
    gr = gears.spur_gear(M_G, Z_TEETH["rotor"], face) + cyl(6.0, col + 0.01, z=face - 0.01)
    return gr - (cyl(4.05, face + col + 4, z=-1) - box(3.5, 10, -10, 10, -2, face + col + 0.5))


def stub_solid(P):
    """Reel stub, 8 mm steel: plain bushings in the frame plate and the spool, rotor gear and rotor on its flats."""
    s = cyl(4.0, ZF - 1.4 - (GZ[0] - 0.5), z=GZ[0] - 0.5)
    for z0, z1 in ((GZ[0] - 1.5, GZ[1] + 0.5), (ZF - 6.0, ZF - 1.0)):
        s = s - box(3.5, 5.0, -5.0, 5.0, z0, z1)
    return s


def _core(z0, z1, extra=0.0):
    from manifold3d import Manifold
    L = z1 - z0
    return Manifold.cylinder(L, CORE_R + extra, CORE_R + extra + L * math.tan(math.radians(4.0)), 96).translate((0, 0, z0))


def spool_solid(P):
    """Stationary spool for 12 m (GS spool_solid, scaled): rear flange d48 with 3 screw tabs (M3 x 8 from the front into
    the frame plate), core d28 tapering 4 deg larger to the front (the turns the rotor lays at the front slide back),
    front flange d46 0.5 inside the rotor skirt, shoulder and front boss r 10 for the drag disc, d8.3 plain bushing for
    the stub (the reel's front bearing)."""
    f0, f1 = SP_REAR
    a0, a1 = SP_FRONT
    tabs = [cyl(3.6, f1 - f0, x=_pol(psi, SPOOL_TAB_R, 0)[0], y=_pol(psi, SPOOL_TAB_R, 0)[1], z=f0) for psi in SPOOL_TAB_PSI]
    tabs += [prim.place(box(LINE_FULL_R, SPOOL_TAB_R, -3.6, 3.6, f0, f1), tf.Rz(psi)) for psi in SPOOL_TAB_PSI]
    s = prim.union([_core(f1 - 0.01, a0 + 0.01), cyl(LINE_FULL_R + 3.0, f1 - f0, z=f0), cyl(R_ROT - 3.0, a1 - a0, z=a0),
                    cyl(12.0, SHOULDER, z=a1), cyl(10.0, BOSS_Z1 - a1, z=a1 - 0.01)] + tabs)
    s = s - cyl(4.15, BOSS_Z1 - f0 + 2.0, z=f0 - 1.0)                         # stub bushing
    s = s - (cyl(10.0, a0 - 3.0 - (f0 - 1.0), z=f0 - 1.0) - cyl(6.5, 80.0, z=f0 - 2.0))   # hollow core r 6.5 .. 10, open at the back
    for psi in SPOOL_TAB_PSI:
        x, y, _ = _pol(psi, SPOOL_TAB_R, 0.0)
        s = s - cyl(1.7, f1 - f0 + 2.0, x=x, y=y, z=f0 - 1.0)
    return s


def pack_solid(P):
    """The line on the spool (drawn at about two thirds full: r 19)."""
    f1, a0 = SP_REAR[1], SP_FRONT[0]
    return cyl(PACK_R, a0 - f1 - 0.1, z=f1 + 0.05) - _core(f1 - 1.0, a0 + 1.0, extra=0.02)


def rotor_solid(P):
    """Spincast rotor (GS rotor_solid): face, skirt over the spool front flange, hub with the D bore (on the stub flat),
    rounded face edge and skirt lip (the line runs over them), radial pin guide at psi 0 (rail up at rotor angle 0)."""
    from manifold3d import Manifold
    R = R_ROT
    face = cyl(R, 3.0, z=ZF - 3.0)
    skirt = cyl(R, ZF - SKIRT_Z0, z=SKIRT_Z0) - cyl(R - 2.5, ZF - 3.0 - SKIRT_Z0 + 1.0, z=SKIRT_Z0 - 1.0)
    hub = cyl(8.0, 5.5, z=ZF - 5.5)
    r = prim.union([face, skirt, hub]) - cyl(4.05, 9.0, z=ZF - 10.0)       # blind bore: the face stays closed
    r = r + box(3.5, 4.2, -3.0, 3.0, ZF - 5.5, ZF)                          # D bore flat
    ch = Manifold.cylinder(1.27, R, R - 1.27, 96).translate((0, 0, ZF - 1.25))
    r = r - (cyl(R + 2.0, 1.27, z=ZF - 1.25) - ch)                           # rounded face edge (the line runs over it)
    lip = Manifold.cylinder(1.36, R - 1.35, R, 96).translate((0, 0, SKIRT_Z0 - 0.1))
    r = r - (cyl(R + 2.0, 1.35, z=SKIRT_Z0 - 0.1) - lip)
    r = r - (cylX(2.6, R - 4.0, R + 1.0, y=0.0, z=PIN_Z) - box(R - 5.0, R + 2.0, -3.0, -2.15, PIN_Z - 3.0, PIN_Z + 3.0))
    return r


def pin_solid(P):
    """Pickup pin (GS pickup_pin), modelled in the OUT position: slider in the skirt guide (flat keys it), line post 3 mm
    proud of the skirt, peg back into the drag disc slot. The joint slides it in."""
    R = R_ROT
    p = cylX(2.45, R - 5.7, R + PIN_OUT, y=0.0, z=PIN_Z)
    p = p - box(R - 7.0, R + PIN_OUT + 1.0, -3.0, -1.9, PIN_Z - 3.0, PIN_Z + 3.0)
    peg = cyl(1.15, PIN_Z - (DISC_Z[0] + 0.3), x=R - 4.8, y=0.0, z=DISC_Z[0] + 0.3)
    return p + peg


def _slot_r(n, rho):
    """Peg radius over rho = rotor - disc (deg): pin IN for rho >= +a, OUT for rho <= -a (smoothstep between)."""
    c = n["cam"]
    hi = 0.5 * (c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"])
    a, b = hi - c["dwell_in_deg"], hi - c["dwell_in_deg"] - c["spiral_deg"]
    if rho >= a:
        return n["peg_r_in"]
    if rho <= b:
        return n["peg_r_out"]
    u = (a - rho) / (a - b)
    u = u * u * (3 - 2 * u)
    return n["peg_r_in"] + u * (n["peg_r_out"] - n["peg_r_in"])


def drag_disc_solid(P):
    """Friction drag disc (GS drag_disc) on the spool boss: the spiral slot moves the pin peg in (rotor unwinding) and
    out (winding). No O-ring in hand: 3 printed flexure fingers in the bore press on the boss (cantilever t 1.6, tip bump
    0.35 into the boss r 10)."""
    from shapely.geometry import LineString, Polygon
    n = N(P)
    z0, z1 = DISC_Z
    d = cyl(R_ROT - 3.0, z1 - z0, z=z0) - cyl(12.6, z1 - z0 + 2, z=z0 - 1.0)
    c = n["cam"]
    hi = 0.5 * (c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"])
    pts = []
    for rho in np.linspace(-hi, hi, 90):
        rr = _slot_r(n, rho)
        pts.append((rr * math.cos(math.radians(rho)), rr * math.sin(math.radians(rho))))
    slot = LineString(pts).buffer(1.3, 16)
    d = d - prim.extrude(prim.shapely_cs(slot), z1 - z0 + 2.0, z=z0 - 1.0)

    def pp(r_, a_):
        return (r_ * math.cos(math.radians(a_)), r_ * math.sin(math.radians(a_)))
    for k in range(3):
        a0 = 120.0 * k
        fin = LineString([pp(11.4, a) for a in np.linspace(a0, a0 + 70.0, 24)]).buffer(0.8, 8)
        tip = Polygon([pp(10.0, a0 + 67.0), pp(10.0, a0 + 73.0), pp(12.0, a0 + 73.0), pp(12.0, a0 + 67.0)])
        root = Polygon([pp(11.4, a0 - 2.0), pp(11.4, a0 + 4.0), pp(13.0, a0 + 4.0), pp(13.0, a0 - 2.0)])
        sh = fin.union(tip.buffer(0.05)).union(root.buffer(0.05))
        d = d + prim.extrude(prim.shapely_cs(sh), z1 - z0, z=z0)
    return d - cyl(9.65, z1 - z0 + 2, z=z0 - 1.0)


def cover_solid(P):
    """Front cover, the nose cone of a spincast reel: cylinder r 40 over the rotor from the frame plate, 45 deg cone to
    the nose r 8, the EYE on the axis in the nose front wall (d3.2, rounded mouths both sides); 3 rim tabs, M3 x 12 from
    the front into the plate. Open at the back (the plate closes it)."""
    from shapely.geometry import Polygon, box as sbox
    z_r = PL[1]
    F = Polygon([(-R_COV, z_r), (R_COV, z_r), (R_COV, Z_CONE), (R_NOSE, Z_NOSE), (R_NOSE, 0.0), (-R_NOSE, 0.0),
                 (-R_NOSE, Z_NOSE), (-R_COV, Z_CONE)])
    C = F.buffer(-COV_T, join_style=2).union(sbox(-(R_COV - COV_T), z_r - 2.0, R_COV - COV_T, z_r + 4.0))
    sec = F.difference(C).intersection(sbox(0.0, z_r - 5.0, R_COV + 5.0, 5.0))
    c = prim.revolve(prim.shapely_cs(sec), seg=128)
    z_in = -COV_T
    c = c - cyl(R_EYE, 6.0, z=-4.0)
    from manifold3d import Manifold
    c = c - Manifold.cylinder(1.0, R_EYE, R_EYE + 1.2, 48).translate((0, 0, -1.0 + 0.001))       # front mouth (wide at z 0)
    c = c - Manifold.cylinder(1.0, R_EYE + 1.2, R_EYE, 48).translate((0, 0, z_in - 0.001))       # inner mouth (wide inside)
    for psi in TAB_PSI:
        x, y, _ = _pol(psi, TAB_R, 0.0)
        c = c + cyl(4.5, 5.0, x=x, y=y, z=z_r)
        c = c + prim.place(box(R_COV - 2.0, TAB_R, -4.5, 4.5, z_r, z_r + 5.0), tf.Rz(psi))
        c = c - cyl(1.7, 7.0, x=x, y=y, z=z_r - 1.0)
    return c


def _x_print(n):
    """Reel frame x of its print face: the keel floor, the flange bottom and the plate's lowest edge (2 mm of cap rim
    inside it stays 2 mm off the lane gear tips)."""
    return n["xl"] - (M_G * Z_TEETH["lane"] / 2 + M_G) - 4.0


def box2(x0, y0, x1, y1):
    from shapely.geometry import box as sbox
    return sbox(x0, y0, x1, y1)


def _cap_geom(n):
    """Gear cap outline (reel frame xy): convex hull of the three gear tip circles + 2.5, and 2 screw boss centres on an
    inset of it, as far apart as possible and at least 5 mm (boss 3.5 + 1.5) clear of every gear tip."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    gears_ = [((0.0, 0.0), M_G * Z_TEETH["rotor"] / 2 + M_G), ((n["xi"], n["yi"]), M_G * Z_TEETH["idler"] / 2 + M_G),
              ((n["xl"], n["yl"]), M_G * Z_TEETH["lane"] / 2 + M_G)]
    hull = unary_union([Point(c).buffer(r + 2.5 + 3.5, 64) for c, r in gears_]).convex_hull
    hull = hull.intersection(box2(_x_print(n), -500.0, 500.0, 500.0))         # flat bottom: the frame prints on it
    ring = hull.buffer(-4.0, 32).exterior
    cand = []
    for t in np.linspace(0.0, 1.0, 400, endpoint=False):
        q = ring.interpolate(t, normalized=True)
        clr = min(math.hypot(q.x - c[0], q.y - c[1]) - r for c, r in gears_)
        if clr >= 5.0:
            cand.append((q.x, q.y))
    best = max(((a, b) for a in cand for b in cand), key=lambda ab: math.hypot(ab[0][0] - ab[1][0], ab[0][1] - ab[1][1]))
    return dict(hull=hull, screws=list(best), gears=gears_)


def frame_solid(P):
    """Reel frame (reel frame coords): rear plate z -74..-69 (stub bushing, 3 tapped spool tab holes, 3 tapped cover tab
    holes, the lane bushing boss with the guard tube socket, the idler boss, the 2 gear cap screws), a U keel under the
    cover forward to the flange on the rail-rear block (4 x M3 x 20 from the block front, tapped into the flange)."""
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    n = N(P)
    xl, yl, xi, yi = n["xl"], n["yl"], n["xi"], n["yi"]
    wl, ya = n["w_axis"], n["y_axis"]
    cg = _cap_geom(n)
    x_bot = _x_print(n)                     # keel floor, flange bottom and the plate's lowest edge: one flat print face
                                            # (rail w 21.5, 2.5 under the rail block; the bay lid stays 6.5 mm below)
    x_keel = -R_COV - 1.5                                                   # keel top 1.5 under the cover
    shapes = [Point(0, 0).buffer(TAB_R + 4.5, 128), cg["hull"].buffer(1.0, 32), Point(xl, yl).buffer(12.0, 64)]
    shapes.append(Polygon([(x_bot + 0.5, -14.0), (-25.0, -14.0), (-25.0, 14.0), (x_bot + 0.5, 14.0)]))
    poly = unary_union(shapes).buffer(0.5, 16).buffer(-0.5, 16).intersection(box2(x_bot, -500.0, 500.0, 500.0))
    pl = prim.extrude(prim.shapely_cs(poly), PL[1] - PL[0], z=PL[0])
    z_fl0 = FL_U[0] - n["u_eye"]
    z_fl1 = FL_U[1] - n["u_eye"]
    keel = [box(x_bot, x_bot + 5.5, -15.0, 15.0, PL[0], z_fl0 + 1.0)]                # floor under the plate, end buried in the flange
    for sg in (1, -1):
        keel.append(box(x_bot + 5.0, x_keel, min(sg * KEEL_Y[0], sg * KEEL_Y[1]), max(sg * KEEL_Y[0], sg * KEEL_Y[1]),
                        PL[0] + 1.0, z_fl0 + 1.0))
    fl = box(x_bot, 58.0 - wl, -28.0 + ya, 28.0 + ya, z_fl0, z_fl1)
    s = prim.union([pl, fl] + keel + [cyl(11.0, LANE_BOSS_Z1 - PL[1] + 0.01, x=xl, y=yl, z=PL[1] - 0.01),
                                       cyl(2.4, PL[0] - IDLER_BRG[1], x=xi, y=yi, z=IDLER_BRG[1])])
    s = s - cyl(4.15, PL[1] - PL[0] + 2.0, z=PL[0] - 1.0)                              # stub bushing d8.3
    for psi in SPOOL_TAB_PSI:
        x, y, _ = _pol(psi, SPOOL_TAB_R, 0.0)
        s = s - cyl(1.25, PL[1] - PL[0] + 1.0, x=x, y=y, z=PL[0] + 0.5)              # M3 x 8 tapped from the front
    for psi in TAB_PSI:
        x, y, _ = _pol(psi, TAB_R, 0.0)
        s = s - cyl(1.25, PL[1] - PL[0] + 2.0, x=x, y=y, z=PL[0] - 1.0)
    s = s - cyl(LANE_R + 0.2, LANE_BOSS_Z1 - PL[0] + 2.0, x=xl, y=yl, z=PL[0] - 1.0)    # lane bushing d10.4
    s = s - prim.place(_d_cs_solid(GUARD_R + 0.1, GUARD_R - 1.0 + 0.1, GUARD_SOCKET + 0.01), tf.T(xl, yl, LANE_BOSS_Z1 - GUARD_SOCKET))
    s = s - cyl(1.25, PL[1] - IDLER_BRG[1] - 1.0, x=xi, y=yi, z=IDLER_BRG[1] - 0.1)   # idler axle, M3 tapped
    for (x, y) in cg["screws"]:
        s = s - cyl(1.25, 5.0, x=x, y=y, z=PL[0] - 0.1)                               # gear cap screws, M3 tapped
    for (yr, wr) in RAIL_SCREWS:
        s = s - cyl(1.25, 9.0, x=wr - wl, y=-(yr - ya), z=z_fl1 - 8.5)                # M3 tapped from the flange front
    return s


def _d_cs_solid(r, flat, h):
    """D profile along +z: circle r with a flat at x = -flat."""
    return cyl(r, h) - box(-r - 1.0, -flat, -r - 1.0, r + 1.0, -1.0, h + 1.0)


def cap_solid(P):
    """Gear cap (reel frame): 3 mm plate behind the rear train and a 2 mm rim forward to the frame plate: the lane gear,
    idler and rotor gear run inside it. The idler axle (M3 x 16) goes through it into the frame plate (both ends of the
    idler held), 2 more M3 x 16 through its rim bosses."""
    n = N(P)
    cg = _cap_geom(n)
    hull = cg["hull"]
    plate = prim.extrude(prim.shapely_cs(hull), CAP[1] - CAP[0], z=CAP[0])
    rim = prim.extrude(prim.shapely_cs(hull.difference(hull.buffer(-2.0, 32))), PL[0] - CAP[1] + 0.01, z=CAP[1] - 0.01)
    s = [plate, rim, cyl(2.4, IDLER_BRG[0] - CAP[1] + 0.01, x=n["xi"], y=n["yi"], z=CAP[1] - 0.01)]
    for (x, y) in cg["screws"]:
        s.append(cyl(3.5, PL[0] - CAP[1] + 0.01, x=x, y=y, z=CAP[1] - 0.01))
    c = prim.union(s)
    c = c - cyl(1.7, CAP[1] - CAP[0] + 4.0, x=n["xi"], y=n["yi"], z=CAP[0] - 1.0)
    for (x, y) in cg["screws"]:
        c = c - cyl(1.7, PL[0] - CAP[0] + 2.0, x=x, y=y, z=CAP[0] - 1.0)
    return c


def guard_solid(P):
    """Lane guard tube (lane frame, z = reel z): the lane turns inside it from the frame boss socket to 17.5 short of the
    bevel hub (room for the loose bevel during assembly); D profile (prints on the flat, keyed in the socket)."""
    n = N(P)
    z1 = (n["u_bev_b"] - 3.9 - GUARD_GAP) - n["u_eye"]
    z0 = LANE_BOSS_Z1 - GUARD_SOCKET
    return _d_cs_solid(GUARD_R, GUARD_R - 1.0, z1 - z0).translate((0, 0, z0)) - cyl(GUARD_RI, z1 - z0 + 2, z=z0 - 1)


# ------------------------------------------------------------------------------------------------ rear train (own frames)
def lane_solid(P):
    """Lane shaft (lane frame, z = reel z): d10 with a 0.5 flat along its whole length (prints on it; the bevel and the
    lane gear sit on the flat, a drop of CA each), from behind the lane gear, over the cluster bevel, into the front
    bushing beyond the apex."""
    n = N(P)
    z1 = (FB_U[1] - 0.5) - n["u_eye"]
    z0 = GZ[0] - 0.5
    return cyl(LANE_R, z1 - z0, z=z0) - box(LANE_R - 0.5, LANE_R + 1, -LANE_R - 1, LANE_R + 1, z0 - 1, z1 + 1)


def _d_bore(r_shaft, flat_x, z0, z1, fit=0.05):
    return cyl(r_shaft + fit, z1 - z0, z=z0) - box(flat_x + fit, r_shaft + 2, -r_shaft - 2, r_shaft + 2, z0 - 1, z1 + 1)


def lane_gear_solid(P):
    from cad.lib import gears
    face = GZ[1] - GZ[0]
    g = gears.spur_gear(M_G, Z_TEETH["lane"], face) + cyl(8.0, 0.66, z=face - 0.01)   # collar: thrust face 0.35 off the plate
    return g - _d_bore(LANE_R, LANE_R - 0.5, -1.0, face + 2.0)


def idler_solid(P):
    """Idler 28T face 7 on a 693ZZ (pressed in, 4 wide at z -80.5..-76.5); recesses front and back round the frame
    plate boss and the gear cap boss, which clamp the inner race on the M3 axle."""
    from cad.lib import gears
    face = GZ[1] - GZ[0]
    g = gears.spur_gear(M_G, Z_TEETH["idler"], face)
    zb0, zb1 = IDLER_BRG[0] - GZ[0], IDLER_BRG[1] - GZ[0]
    g = g - cyl(4.0 - 0.05, zb1 - zb0, z=zb0)                                 # 693ZZ press
    g = g - cyl(3.5, face - zb1 + 1.0, z=zb1)                                 # front recess round the plate boss
    g = g - cyl(3.5, zb0 + 1.0, z=-1.0)                                       # rear recess round the cap boss
    return g


def bearing693_solid():
    return prim.tube(4.0, 1.5, 4.0, z=0.0)


def axle_solid(length):
    return cyl(1.5, length) + cyl(2.75, 3.0, z=-3.0)


# ------------------------------------------------------------------------------------------------ front drive (world)
def cluster_solid(P):
    """Cluster spur 25T m1.5 face 8 (lib frame: axis +z, z = world y - 40): meshes the 50T bus gear between the
    bracket's rear arm and its plate, D bore on the cluster shaft flat (a drop of CA)."""
    from cad.lib import gears
    g = gears.spur_gear(M_G, Z_TEETH["cluster"], 8.0)
    return g - (cyl(4.05, 12.0, z=-2.0) - box(3.55, 6.0, -6.0, 6.0, -3.0, 11.0))


def cluster_shaft_solid(P):
    """Cluster shaft, 8 mm steel rod y 29.5..62.5 (lib frame z = y - 40): rear bushing in the bracket arm, plate bushing,
    two 0.5 mm flats (spur, bevel)."""
    z0, z1 = CL_Y[0] - 40.0, CL_Y[1] - 40.0
    s = cyl(4.0, z1 - z0, z=z0)
    for a, b in ((-0.5, 8.5), (56.0 - 40.0, z1 + 1.0)):
        s = s - box(3.5, 5.0, -5.0, 5.0, a, b)
    return s


def _bevel_pair():
    from cad.lib import gears as _g
    import launch_gears as G
    g1, g2, bi = G.bevel_pair(M_G, Z_TEETH["bevel"], Z_TEETH["bevel"], FACE_BEV)
    return g1, g2, bi, G


def bevel_a_world(P, phi_c):
    """Cluster bevel 20T, WORLD pose at cluster joint angle 0 (the cluster's own phase phi_c taken out): back face at
    world y 57, hub back to the bracket boss, D bore on the cluster shaft flat (world +x side at angle 0)."""
    n = N(P)
    g1, _, bi, G = _bevel_pair()
    s = g1 + cyl(9.0, n["y_bev_a"] - (BOSS_Y1 + 0.3) + 0.01, z=-(n["y_bev_a"] - (BOSS_Y1 + 0.3)))
    s = prim.place(s, tf.mul(G1(n), tf.Rz(-phi_c)))
    cx, cz = n["c"]
    bore = cylY(4.05, 50.0, 70.0, x=cx, z=cz) - box(cx + 3.55, cx + 9, 49.0, 71.0, cz - 9, cz + 9)
    return s - bore


def bevel_b_world(P):
    """Lane bevel 20T, WORLD pose at lane angle 0 (meshes bevel_a at cluster angle phi_c): hub back along the lane."""
    n = N(P)
    _, g2, bi, G = _bevel_pair()
    s = g2 + cyl(9.0, 3.9, z=-3.9)
    return prim.place(G.bevel_place_second(s, bi, 0.0), G1(n))


def lane_joint_frame(n):
    return tf.mul(n["RF"], tf.T(n["xl"], n["yl"], 0.0))


def _rail_poly_xz(W, uw):
    return [tuple(tf.apply(W, np.array([[u, 0.0, w]]))[0][[0, 2]]) for u, w in uw]


def bracket_geom(P):
    """World (x, z) outlines of the drive bracket pieces: the rear arm (outside the cluster spur), the post of the
    lane front bushing, the plate outline."""
    import drum as DR
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    n = N(P)
    g = DR.G(P)
    W = n["W"]
    cx, cz = n["c"]
    dz = n["deck_z"]
    e = np.array([cx, cz]) / math.hypot(cx, cz)                            # outward from the main axis
    t = np.array([-e[1], e[0]])
    c = np.array([cx, cz])
    arm = Polygon([tuple(c + 22.5 * e + 9.0 * t), tuple(c + 30.0 * e + 9.0 * t), tuple(c + 30.0 * e - 9.0 * t),
                   tuple(c + 22.5 * e - 9.0 * t)])
    pad = unary_union([Point(cx, cz).buffer(8.0, 48), arm]).convex_hull
    post = Polygon(_rail_poly_xz(W, ((FB_U[0], POST_W[0]), (FB_U[1], POST_W[0]), (FB_U[1], POST_W[1]), (FB_U[0], POST_W[1]))))
    idx = [(float(x), -float(y)) for (x, y) in DR.idx_block_holes(g)]       # world (x, z)
    ix = idx[0][0]
    x_l, x_r = BR_X                                                         # on the deck: the deck stays one 248 mm tile long
    x_r -= 0.5                                                              # the plate stops 0.5 inside the foot (no coplanar faces)
    top = unary_union([Point(cx, cz).buffer(13.0, 64), arm.buffer(2.0), post.buffer(2.5)]).convex_hull
    shapes = [top,
              Polygon([(x_l, dz), (-34.0, dz), (-34.0, -24.0), (cx + 6.0, cz - 4.0), (x_l, cz - 4.0)]),
              Polygon([(ix - 8.0, dz), (x_r, dz), (x_r, idx[0][1] + 8.0), (ix - 8.0, idx[0][1] + 8.0)]),
              Polygon([(x_l, dz), (x_r, dz), (x_r, dz + 28.0), (x_l, dz + 28.0)]),
              Polygon([(x_l, -58.0), (x_r, -58.0), (x_r, -42.0), (x_l, -42.0)])]
    shapes += [Point(x, z).buffer(x_r - ix, 48) for (x, z) in idx]       # r 5.8 round the SW_INDEX screws
    plate = unary_union(shapes).difference(Point(0.0, 0.0).buffer(24.0, 128)).buffer(0.4, 16).buffer(-0.4, 16)
    return dict(arm=arm, pad=pad, post=post, plate=plate, idx=idx, ix=ix, x_l=x_l, x_r=BR_X[1])


def bracket_solid(P):
    """Drive bracket (world): plate y 48.5..53.5 in front of the bus gear (the old reel bracket place) with the cluster
    plate bushing, a rear arm round the cluster spur to the rear bushing (y 29.5..38.5: the cluster shaft runs in two
    bushings 19 apart), the post and front bushing of the lane beyond the bevel apex (over the cluster bevel), the two
    SW_INDEX block bosses behind the plate (2 x M3 x 20 from the front, tapped into the block), legs to a foot on the
    deck (4 x M3 x 10 into deck inserts), back ribs."""
    import drum as DR
    from cad.lib import fasteners
    n = N(P)
    g = DR.G(P)
    W = n["W"]
    b0, b1 = BR_Y
    dz = n["deck_z"]
    cx, cz = n["c"]
    G_ = bracket_geom(P)
    idx, ix, x_l, x_r = G_["idx"], G_["ix"], G_["x_l"], G_["x_r"]

    def ext_y(poly, y0, y1):
        return prim.place(prim.extrude(prim.shapely_cs(poly), y1 - y0, z=0.0), tf.mul(tf.T(0, y1, 0), tf.Rx(90)))
    s = [ext_y(G_["plate"], b0, b1), cylY(8.0, b0, BOSS_Y1, x=cx, z=cz),
         ext_y(G_["arm"], CL_Y[0], b0 + 0.1), ext_y(G_["pad"], CL_Y[0], CL_Y[0] + 9.0)]
    for (x, z) in idx:
        s.append(cylY(4.5, g["brI2"][0], b1, x=x, z=z))
    yl = n["y_lane"]
    s.append(prim.place(box(FB_U[0], FB_U[1], b1 - 0.1 - 140.0, POST_Y1 - 140.0, POST_W[0], POST_W[1]), W))  # post
    s.append(prim.place(box(FB_U[0], FB_U[1], FB_Y0 - 140.0, yl + 9.0, W_LANE - 9.5, POST_W[0] + 0.1), W))    # bushing block
    for xx in (x_l, -40.0):                                                 # back ribs on the -x leg (below the cluster spur)
        s.append(box(xx, xx + 5.0, b0 - 7.0, b0 + 1.0, dz, -24.0))
    s.append(box(x_r - 6.0, x_r - 1.0, b0 - 7.0, b0 + 1.0, dz, idx[1][1] - 6.0))  # back rib on the +x leg
    s.append(box(x_l, x_r, b0 - 7.0, b1 + 18.0, dz, dz + DECK_T))          # foot
    s.append(box(x_l, x_r, b1 - 0.01, b1 + 18.0, dz, dz + 20.0))           # gusset band at the foot
    b = prim.union(s)
    b = b - cylY(4.1, CL_Y[0] - 1.0, BOSS_Y1 + 1.0, x=cx, z=cz)             # cluster shaft bushings d8.2 (rear and plate)
    b = b - prim.place(cylX(LANE_R + 0.2, FB_U[0] - 1.0, FB_U[1] + 1.0, y=yl, z=W_LANE), W)
    for (x, z) in idx:
        b = b - cylY(1.7, g["brI2"][0] - 1.0, b1 + 1.0, x=x, z=z)
    for (x, y) in bracket_deck_holes(P):
        b = b - fasteners.m3_counterbore(DECK_T + 1.0).translate((x, y, dz + DECK_T))
        b = b - prim.cyl(3.3, 30.0, x=x, y=y, z=dz + DECK_T - 1.0)       # head and key access through the foot band
    return b


def bracket_deck_holes(P):
    import drum as DR
    g = DR.G(P)
    ix = float(DR.idx_block_holes(g)[0][0])
    b0, b1 = BR_Y
    return [(BR_X[0] + 5.5, b1 + 10.0), (-12.0, b1 + 10.0), (ix - 1.0, b1 + 10.0), (ix - 6.0, b0 - 3.5)]


# ------------------------------------------------------------------------------------------------ end block (with the strut)
EB_Y = (174.5, 184.0)          # end block plate: outboard of the rail's flange plates (y 174), the old strut plane
SLEEVE_END_Y = 182.0           # D51 launch sleeve outer end (bushing y 174.5..182, thrust lip 182..184)
FOOT_Y0 = 150.0                # deck foot and ribs on the inner side (the deck ends just outside the plate)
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
    y_w = ln["Y0"] + ln["y_wall1"]                               # rail outer wall face, world y 168
    pad_r = [(PAD_U[0], PAD_W[0]), (PAD_U[1], PAD_W[0]), (PAD_U[1], PAD_W[1]), (PAD_U[0], PAD_W[1])]
    pad_xz = [tuple(tf.apply(W, np.array([[u, 0.0, w]]))[0][[0, 2]]) for u, w in pad_r]
    lo = TOWER_XZ
    pu = tuple(tf.apply(W, np.array([[112.0, 0.0, 30.0]]))[0][[0, 2]])     # under the stop frame rear foot (u 81.6..93.6, w >= 30.5)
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
    for x0 in (-26.0, 34.0):                                     # ribs on the inner face (clear of the screw heads at x 45)
        s_.append(box(x0, x0 + 6.0, FOOT_Y0, EB_Y[0] + 0.01, dz, -60.0))
    b = prim.union(s_)
    b = b - cylY(10.0 + 0.35 / 2, EB_Y[0] - 1.0, SLEEVE_END_Y)          # sleeve end bushing
    b = b - cylY(7.0, SLEEVE_END_Y - 1.0, EB_Y[1] + 1.0)                # spigot clearance (d14)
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
    RF = n["RF"]
    cx, cz = n["c"]
    ph = phases(P)
    out = []
    cl = cluster_solid(P)
    Mc = tf.mul(tf.T(0, 40.0, 0), tf.Rx(-90))
    out.append(Part("spincast_cluster", cl, "PPA-CF", joint="spincast_cluster", place=Mc,
                    print_tf=_bed(cl, tf.I4), color="#d97a00", infill=1.0,
                    notes="Cluster spur 25T m1.5: meshes the coupler's 50T bus gear between the drive bracket's rear arm and its "
                          "plate, on the cluster shaft flat (a drop of CA)"))
    out.append(Part("spincast_cluster_shaft", cluster_shaft_solid(P), "steel", joint="spincast_cluster", place=Mc, color="#8a8f94",
                    bought_ref="8 mm steel rod, 33 long, two 0.5 mm flats filed (spur 9 long from the rear end + 10, bevel end 6.5)",
                    notes="Cluster shaft: rear bushing in the bracket arm and the plate bushing; spur and bevel on its flats"))
    ba = bevel_a_world(P, ph["c"])
    out.append(Part("spincast_bevel_a", ba, "PPA-CF", joint="spincast_cluster", place=tf.T(-cx, 0.0, -cz),
                    print_tf=_bed(ba), color="#e08a10", infill=1.0,
                    notes="Bevel 20T m1.5 on the cluster shaft flat (a drop of CA): turns the drive onto the lane"))
    Ml = lane_joint_frame(n)
    zb0 = n["u_bev_b"] - 3.9 - 1.0 - n["u_eye"]
    zb1 = n["u_bev_b"] + n["H"] + 1.0 - n["u_eye"]
    bb = prim.place(bevel_b_world(P), tf.inv(Ml)) - _d_bore(LANE_R, LANE_R - 0.5, zb0, zb1)
    out.append(Part("spincast_bevel_b", bb, "PPA-CF", joint="spincast_lane", print_tf=_bed(bb), color="#e08a10", infill=1.0,
                    notes="Bevel 20T m1.5 on the lane's front flat: slid along the lane into mesh (towards the apex), a drop of CA"))
    la = lane_solid(P)
    out.append(Part("spincast_lane", la, "PPA-CF", joint="spincast_lane", print_tf=_bed(la, None, 45.0), color="#c87000",
                    notes="Lane shaft d10 along the rail's motor side (rail y -68, w 42): from the reel frame plate bushing to the "
                          "drive bracket's front bushing beyond the bevel apex; one flat full length (prints on it, diagonal on the bed)"))
    lg = lane_gear_solid(P)
    out.append(Part("spincast_lane_gear", lg, "PPA-CF", joint="spincast_lane", place=tf.T(0, 0, GZ[0]), print_tf=_bed(lg, tf.I4),
                    color="#d97a00", infill=1.0, notes="Lane gear 20T m1.5 behind the reel frame plate, on the lane flat (CA)"))
    ig = idler_solid(P)
    out.append(Part("spincast_idler", ig, "PPA-CF", joint="spincast_idler", place=tf.T(0, 0, GZ[0]), print_tf=_bed(ig, tf.I4),
                    color="#d97a00", infill=1.0, notes="Idler 28T m1.5 on a 693ZZ: lane gear to rotor gear (same sense)"))
    out.append(Part("spincast_idler_brg", bearing693_solid(), "bought", joint="spincast_idler", place=tf.T(0, 0, IDLER_BRG[0]),
                    color="#777c84", bought_ref="693ZZ 3x8x4", notes="Idler bearing (one of the freed rail-rear pulley bearings)"))
    out.append(Part("spincast_idler_axle", axle_solid(16.0), "bought", place=tf.mul(frame_at(n, n["xi"], n["yi"]), tf.T(0, 0, CAP[0])),
                    color="#444444", bought_ref="M3x16 SHCS",
                    notes="Idler axle: through the gear cap, its boss, the bearing and the frame boss, tapped into the frame plate"))
    gr = rotor_gear_solid(P)
    out.append(Part("spincast_gear", gr, "PPA-CF", joint="spincast_rotor", place=tf.T(0, 0, GZ[0]), print_tf=_bed(gr, tf.I4),
                    color="#d97a00", infill=1.0,
                    notes="Rotor gear 32T m1.5 on the stub's rear flat (a drop of CA): rotor 1.25 x wiper both ways"))
    out.append(Part("spincast_stub", stub_solid(P), "steel", joint="spincast_rotor", color="#8a8f94",
                    bought_ref=f"8 mm steel rod, {ZF - 1.4 - GZ[0] + 0.5:.0f} long, two 0.5 mm flats filed from the ends "
                               f"(gear end 8.5 long, rotor end 5 long)",
                    notes="Reel stub shaft ON THE LINE AXIS: plain bushings in the frame plate and the spool, gear and rotor on its flats"))
    sp = spool_solid(P)
    out.append(Part("spincast_spool", sp, "PLA", place=RF, print_tf=_bed(sp, tf.I4), color="#7b68ee",
                    notes="Stationary spool on the line axis: 12 m of 1 mm Dyneema (core d28 tapered, flanges d48 / d46); "
                          "3 x M3 x 8 through its tabs into the frame plate; the stub runs in its bore"))
    out.append(Part("spincast_line_pack", pack_solid(P), "bought", place=RF, color="#f0f0f0", bought_ref="Dyneema braid 1 mm (LINE)",
                    notes="The line on the spool (drawn about two thirds full)"))
    ro = rotor_solid(P)
    out.append(Part("spincast_rotor", ro, "PPA-CF", joint="spincast_rotor", print_tf=_bed(ro, tf.Rx(180)), color="#9b88ff",
                    infill=1.0, notes="Spincast rotor (the ground-station design) about the dart axis: skirt over the spool front, "
                                      "pickup pin guide, D bore on the stub flat (a drop of CA); prints face down"))
    pn = pin_solid(P)
    out.append(Part("spincast_pin", pn, "PPA-CF", joint="spincast_pin", print_tf=_bed(pn), color="#ff4060", infill=1.0,
                    notes="Pickup pin: slides in the rotor skirt; OUT (3 mm proud) when the rotor winds, IN when it unwinds, "
                          "moved by the drag disc slot; its peg rides the slot"))
    dd = drag_disc_solid(P)
    out.append(Part("spincast_drag", dd, "PLA", joint="spincast_drag", print_tf=_bed(dd, tf.I4), color="#5a5ad0",
                    notes="Drag disc: 3 printed flexure fingers drag on the spool boss (no O-ring), spiral slot moves the pin"))
    cv = cover_solid(P)
    out.append(Part("spincast_cover", cv, "PLA", place=RF, print_tf=_bed(cv, tf.I4), color="#d0d0e8",
                    notes="Nose cone with the EYE on the dart axis (rounded mouths): the line leaves straight towards the "
                          "pusher; 3 rim tabs, M3 x 12 from the front into the frame plate; prints rim down"))
    fr = frame_solid(P)
    out.append(Part("spincast_frame", fr, "PLA", place=RF, print_tf=_bed(fr, tf.Ry(-90)), color="#9aa4ae",
                    notes="Reel frame: rear plate (stub bushing, spool, cover, gear cap, lane bushing and guard socket, idler) and "
                          "a U keel under the cover to the flange on the rail-rear block (4 x M3 x 20 from the block front); prints "
                          "on the keel"))
    cp = cap_solid(P)
    out.append(Part("spincast_gear_cap", cp, "PLA", place=RF, print_tf=_bed(cp, tf.I4), color="#aab4be",
                    notes="Gear cap: encloses the lane gear, idler and rotor gear behind the frame plate and holds the idler axle "
                          "at its outer end; the idler axle and 2 x M3 x 16 into the frame plate"))
    gd = guard_solid(P)
    out.append(Part("spincast_lane_guard", gd, "PLA", place=frame_at(n, n["xl"], n["yl"]), print_tf=_bed(gd, tf.Ry(-90), 45.0),
                    color="#c0c8d0", notes="Lane guard tube d16: the lane turns inside it from the reel frame (keyed D socket) "
                                           "to just behind the bevel; prints on its flat"))
    bk = bracket_solid(P)
    out.append(Part("spincast_bracket", bk, "PLA", print_tf=_bed(bk, tf.I4), color="#8796a5",
                    notes="Drive bracket on the deck: the cluster's two bushings (plate and rear arm), the lane's front bushing "
                          "beyond the bevel apex, the SW_INDEX block bosses, 4 x M3 x 10 into deck inserts"))
    eb = end_block_solid(P)
    out.append(Part("launch_end_block", eb, "PLA", print_tf=_bed(eb, tf.Rx(-90), 153.5), color="#9aa4ae",   # diagonal: 235 x 235
                    notes=f"End block and strut in one plate on the rail's outer wall: the launch sleeve end bushing with the "
                          f"thrust lip, the pad that fixes the rail at {n['pitch']:g} deg (2 x M3 x 20 into the old aim lug pilots), "
                          f"4 x M3 x 10 into deck inserts"))
    return out


def joints(P):
    n = N(P)
    RB = rot_base(n)
    cx, cz = n["c"]
    o_r = tuple(n["RF"][:3, 3])
    o_l = tuple(frame_at(n, n["xl"], n["yl"])[:3, 3])
    o_i = tuple(frame_at(n, n["xi"], n["yi"])[:3, 3])
    return [
        Joint("spincast_cluster", None, "rev", (cx, 0.0, cz), (0, 1, 0)),
        Joint("spincast_lane", None, "rev", o_l, (0, 0, 1), base=RB),
        Joint("spincast_idler", None, "rev", o_i, (0, 0, 1), base=RB),
        Joint("spincast_rotor", None, "rev", o_r, (0, 0, 1), base=RB),
        Joint("spincast_pin", "spincast_rotor", "slide", (0, 0, 0), (-1, 0, 0), limits=(-0.01, PIN_OUT + 0.01)),
        Joint("spincast_drag", None, "rev", o_r, (0, 0, 1), base=RB),
    ]


_PHASE = {}


def _scan(fixed, moving, M_of, period, step=0.25):
    best = None
    for ph in np.arange(0.0, period, step):
        v = (prim.place(moving, M_of(ph)) ^ fixed).volume()
        if best is None or v < best[0] - 1e-6:
            best = (v, float(ph))
    return best[1]


def phases(P):
    """Joint offsets (deg) at wiper 0 that put the teeth in the gaps (smallest overlap, 0.25 deg scans): cluster on
    the bus gear, idler on the lane gear (lane angle 0), rotor gear on the idler."""
    key = id(P)
    if key in _PHASE:
        return _PHASE[key]
    import drum as DR
    n = N(P)
    g = DR.G(P)
    cp_ = prim.place(DR.coupler(g, P), tf.mul(tf.T(*g["main_origin"]), tf.Rx(-90)))
    cp_ = cp_ ^ box(-60, 60, 39.5, 48.5, -80, 80)
    cx, cz = n["c"]
    spur = cluster_solid(P)
    phi_c = _scan(cp_, spur, lambda a: tf.mul(tf.T(cx, 0, cz), tf.R((0, 1, 0), a), tf.T(0, 40.0, 0), tf.Rx(-90)),
                  360.0 / Z_TEETH["cluster"])
    lg = prim.place(lane_gear_solid(P) ^ box(-30, 30, -30, 30, -0.5, 7.5), tf.T(n["xl"], n["yl"], GZ[0]))
    ig = idler_solid(P)
    phi_i = _scan(lg, ig, lambda a: tf.mul(tf.T(n["xi"], n["yi"], GZ[0]), tf.Rz(a)), 360.0 / Z_TEETH["idler"])
    igp = prim.place(ig, tf.mul(tf.T(n["xi"], n["yi"], GZ[0]), tf.Rz(phi_i)))
    rg = rotor_gear_solid(P) ^ box(-30, 30, -30, 30, -0.5, 7.5)
    phi_r = _scan(igp, rg, lambda a: tf.mul(tf.T(0, 0, GZ[0]), tf.Rz(a)), 360.0 / Z_TEETH["rotor"])
    _PHASE[key] = dict(c=phi_c, i=phi_i, r=phi_r)
    return _PHASE[key]


def _f(S, k, d):
    v = S.get(k, d)
    try:
        return float(d if v is None else v)
    except (TypeError, ValueError):
        return float(d)


def kin(P, S):
    n = N(P)
    ph = phases(P)
    if S.get("wiper_deg") is not None:
        w = _f(S, "wiper_deg", 0.0)
    else:                                                        # other modules' states: the shaft as cad-drum poses it
        import drum as DR
        w = float(DR.kin(P, S).get("drum_main", 0.0))
    th_c = -50.0 / Z_TEETH["cluster"] * w + ph["c"]
    th_l = 50.0 / Z_TEETH["cluster"] * w                         # 1:1 bevel: lane = -(cluster - phase) about +u
    th_i = -Z_TEETH["lane"] / Z_TEETH["idler"] * th_l + ph["i"]
    th_r = Z_TEETH["lane"] / Z_TEETH["rotor"] * th_l + ph["r"]   # 1.25 x wiper, same sense as the lane (idler)
    if S.get("spincast_rotor_deg") is not None:
        th_r = _f(S, "spincast_rotor_deg", th_r)
    po = float(np.clip(_f(S, "pin_out", 0.0), 0.0, 1.0))
    if S.get("spincast_pin_out") is not None:
        po = float(np.clip(_f(S, "spincast_pin_out", po), 0.0, 1.0))
    rho = n["rho_in"] + po * (n["rho_out"] - n["rho_in"])
    slide_in = n["peg_r_out"] - _slot_r(n, rho)
    return {"spincast_cluster": th_c, "spincast_lane": th_l, "spincast_idler": th_i, "spincast_rotor": th_r,
            "spincast_pin": slide_in, "spincast_drag": th_r - rho}


def allowed(P):
    return [
        Allow("spincast_stub", "spincast_gear", "gear on the stub flat (D bore)", max_vol=2.0),
        Allow("spincast_stub", "spincast_rotor", "rotor hub on the stub flat (D bore)", max_vol=2.0),
        Allow("spincast_gear_cap", "spincast_frame", "cap rim screwed to the frame plate", max_vol=1.0),
        Allow("spincast_idler_axle", "spincast_gear_cap", "axle through the cap", max_vol=1.0),
        Allow("spincast_idler_brg", "spincast_gear_cap", "cap boss on the inner race", max_vol=0.5),
        Allow("spincast_idler_brg", "spincast_frame", "plate boss on the inner race", max_vol=0.5),
        Allow("spincast_drag", "spincast_spool", "flexure finger tips preloaded on the spool boss (the drag)", max_vol=3.0),
        Allow("spincast_idler_brg", "spincast_idler", "693ZZ pressed in the idler"),
        Allow("spincast_idler_axle", "spincast_idler_brg", "M3 axle through the bearing bore"),
        Allow("spincast_idler_axle", "spincast_frame", "axle tapped into the plate boss"),
        Allow("spincast_bevel_a", "spincast_cluster_shaft", "bevel on the cluster shaft flat (D bore)", max_vol=2.0),
        Allow("spincast_cluster", "spincast_cluster_shaft", "spur on the cluster shaft flat (D bore)", max_vol=2.0),
        Allow("spincast_cluster_shaft", "spincast_bracket", "shaft in the bracket bushings", max_vol=1.0),
        Allow("spincast_bevel_b", "spincast_lane", "bevel on the lane flat (D bore)", max_vol=2.0),
        Allow("spincast_lane_gear", "spincast_lane", "lane gear on the lane flat (D bore)", max_vol=2.0),
        Allow("spincast_line_pack", "spincast_spool", "the line wound on the core", max_vol=1.0),
    ]


def clearances(P):
    return [Clearance("spincast_rotor", "spincast_cover", 0.5, "rotor turns inside the cover"),
            Clearance("spincast_rotor", "spincast_spool", 0.3, "skirt over the stationary spool flange"),
            Clearance("drum_coupler", "spincast_bracket", 0.4, "bus gear face 0.5 behind the bracket plate"),
            Clearance("spincast_cluster", "spincast_bracket", 0.3, "cluster spur behind the bracket plate"),
            Clearance("spincast_bevel_b", "spincast_bracket", 0.5, "lane bevel in front of the plate"),
            Clearance("launch_carriage_yoke", "spincast_cover", 0.5, "the cocked yoke short of the nose")]


def meshes(P):
    import drum as DR
    g = DR.G(P)
    fz = GZ[1] - GZ[0]
    return [Mesh("drum_coupler", "spincast_cluster", M_G, int(g["bus_z"]), Z_TEETH["cluster"], face_a=g["bus_s"][1] - g["bus_s"][0],
                 frame_a=tf.T(0, 0, g["bus_s"][0]), face_b=8.0, why="D51: coupler bus gear 50T drives the cluster spur 25T"),
            Mesh("spincast_lane_gear", "spincast_idler", M_G, Z_TEETH["lane"], Z_TEETH["idler"], face_a=fz, face_b=fz,
                 why="D51 in-line reel: lane gear 20T to the idler 28T"),
            Mesh("spincast_idler", "spincast_gear", M_G, Z_TEETH["idler"], Z_TEETH["rotor"], face_a=fz, face_b=fz,
                 why="D51 in-line reel: idler 28T to the rotor gear 32T")]


def audit_states(P):
    out = []
    for w in np.arange(0.0, 36.0, 0.5):                            # every mesh over at least one pitch (bevel 9 wiper deg)
        out.append(dict(phase="spincast_mesh", wiper_deg=float(w), pin_out=1.0))
    for po in np.linspace(0.0, 1.0, 11):                           # pin travel through the slot
        out.append(dict(phase="spincast_pin", wiper_deg=0.0, pin_out=float(po)))
    for w in np.arange(0.0, 60.0, 0.5):                            # index lever over one cam period
        out.append(dict(phase="spincast_index", wiper_deg=float(w), pin_out=0.0))
    return out


def grounded(P):
    return ["spincast_bracket", "launch_end_block", "frame_*"]


def deck_holes(P):
    return [tuple(map(float, h)) for h in bracket_deck_holes(P) + end_block_deck_holes(P)]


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


def line_head(P, S):
    """Tether inside the reel, WORLD: ([(points, allowed names)], eye exit point on the dart axis).
    Pin IN (cock, fire, flight): the line peels off the front of the pack, over the rotor skirt and face edge to the eye.
    Pin OUT (take-up, tow, reel-in, approach): eye -> face edge -> skirt -> round the pin post (it turns with the rotor)
    -> back over the skirt lip onto the pack, trailing the pin: the pin lays the line on the spool."""
    n = N(P)
    RF = n["RF"]
    po = _f(S, "pin_out", 0.0)
    k = kin(P, S)
    eye = [(0.0, 0.0, -COV_T - 0.1), (0.0, 0.0, 0.0)]
    pr = PACK_R + 0.6
    zp = SP_FRONT[0] - 5.0
    if po >= 0.5:
        psi = k["spincast_rotor"]
        rp = R_ROT + 1.6                                         # on the post, 1.6 above the skirt
        wrap = [_pol(psi + a, pr, zp - 0.02 * a) for a in (150.0, 120.0, 90.0, 60.0)]   # the turn just laid on the pack
        pts = wrap + [_pol(psi + 30.0, pr + 2.0, zp + 2.0), _pol(psi + 10.0, R_ROT + 0.6, ZF - 20.6), _pol(psi - 2.0, rp, PIN_Z - 2.95),
               _pol(psi - 4.9, rp, PIN_Z), _pol(psi - 2.0, rp, PIN_Z + 2.95), _pol(psi, R_ROT + 0.6, ZF - 1.2),
               _pol(psi, R_ROT - 1.2, ZF + 0.6)] + eye
    else:
        psi = -math.degrees(_f(S, "line_out_m", 0.0) * 1000.0 / pr) + 90.0
        pts = [_pol(psi, pr, zp), _pol(psi - 15.0, R_ROT + 0.6, ZF - 20.6), _pol(psi - 20.0, R_ROT + 0.6, ZF - 1.2),
               _pol(psi - 20.0, R_ROT - 1.2, ZF + 0.6)] + eye
    W = tf.apply(RF, np.array(pts, float))
    allowed = {"spincast_spool", "spincast_line_pack", "spincast_rotor", "spincast_cover", "spincast_pin"}
    return [(W, allowed)], np.array(W[-1])


def steps(P):
    """The whole D51 build order (frame, drive, launcher with the reel, line, electronics), plain language, hardware per
    step, sorted by stage. The D50 modules return no steps in D51."""
    return sorted(_steps(P), key=lambda d: d["stage"])


def _steps(P):
    n = N(P)
    import launch_line as LN
    deck = ["frame_deck_1", "frame_deck_2"]
    pull = [f"launch_spring_{sd}_{i}" for sd in "lrm" for i in range(5)]
    return [
        dict(stage=100, title="Print the parts",
             text="PLA unless named; PPA-CF: coupler hub, coupler, main shaft, motor puck, big gear, gear stub, "
                  "drive gear, launch sleeve, SW_SEATED plunger and pushrod, the three yoke pegs, cluster, both bevels, lane, "
                  "lane gear, idler, rotor gear, rotor, pickup pin. Use each part's orientation from the print sheet (the lane lies on its flat, "
                  "diagonal on the bed); 0.2 mm layers, 4 walls on loaded parts; the stop springs, the gears, the rotor and the "
                  "pin at 100 percent infill; the shear pin (d4.8, about 7 N m) lies down (D44: print 6, break 3 on a torque "
                  "arm first). Bought, all in hand: wiper motor, 2 x CSK20PP, 3 x Century C-243 springs, 2 x 693ZZ (lip "
                  "roller, idler), 8 mm steel rod (2 anchor pins, the bridge pin 14 long, the reel stub 49 long and the "
                  "cluster shaft 33 long, each shaft with two 0.5 mm flats filed), M3 screws, nuts and heat-set inserts, "
                  "12 m of Dyneema 1 mm.", parts=[]),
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
                  "over the hub and push one printed shear pin through both (the torque limiter, d4.8, about 7 N m). The 50T gear "
                  "on the coupler drives the reel; its 6-bump cam is the SW_INDEX encoder.",
             parts=["drum_coupler_hub", "drum_coupler", "drum_shear_pin"]),
        dict(stage=121, title="Drive bracket, cluster and SW_INDEX",
             text="On the bench: hold the cluster spur in the pocket between the drive bracket's rear arm and its plate and "
                  "push the 8 mm cluster shaft from the front through the plate bushing, the spur's D bore (flat to flat, a "
                  "drop of CA) and into the rear arm bushing. Slide the first bevel onto the shaft's front flat, hub on the "
                  "boss, a drop of CA. Set the bracket on the deck in front of the coupler and slide it back along the deck: "
                  "the plate passes over the coupler's front, the spur slides into mesh with the 50T gear. 4 x M3 x 10 down "
                  "through the foot into the deck inserts. Turn the wiper shaft by hand: the cluster turns freely. SW_INDEX: "
                  "index lever on the block's pivot, M3 nut in the block's trap with a stripped wire end under it; block "
                  "against the two bosses behind the plate, 2 x M3 x 20 from the front of the plate into the block. The "
                  "lever nub rides the coupler cam: 6 closures per turn.",
             parts=["spincast_bracket", "spincast_cluster", "spincast_cluster_shaft", "spincast_bevel_a", "drum_index_block",
                    "drum_index_lever"]),
        dict(stage=135, title="Reel bench 1: frame, spool, stub, rotor gear",
             text="Stand the spool on the frame plate's front face, tabs on the plate; 3 x M3 x 8 from the front through the "
                  "tabs into the plate. Hold the rotor gear behind the plate, collar towards it, and push the 8 mm stub from "
                  "the front through the spool bore and the plate into the gear's D bore, flat to flat (a drop of CA on the "
                  "flat). The gear turns freely; the idler and the gear cap go on with the lane, later.",
             parts=["spincast_frame", "spincast_spool", "spincast_stub", "spincast_gear"]),
        dict(stage=136, title="Reel bench 2: drag disc, pin, rotor, cover",
             text="Push the drag disc onto the spool's front boss (the three printed fingers grip it: it turns by hand with a "
                  "light drag). Pickup pin into the rotor's radial hole FROM INSIDE the skirt, peg towards the spool; rotor "
                  "onto the stub so the peg drops into the disc's curved slot, rotor flat to the stub flat (a drop of CA). Turn "
                  "the rotor clockwise seen from the front (the wind sense, as a BACKWARD wiper run turns it): the pin comes "
                  "out 3 mm; anticlockwise: it goes in flush. Tie the Dyneema to the spool core (two turns and a knot), lead "
                  "the end forward over the rotor and out through the cover EYE from the inside, then the cover over the rotor, "
                  "3 x M3 x 12 from the front through the rim tabs into the plate.",
             parts=["spincast_drag", "spincast_pin", "spincast_rotor", "spincast_line_pack", "spincast_cover"]),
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
                  "from the motor side, ribs through the slots, the long rib into the sprag.",
             parts=["launch_drive_gear", "launch_sprag", "launch_sleeve", "launch_drive_washer"]),
        dict(stage=133, title="Rail bench 4: carriage and lip roller",
             text="Turn the big gear so its toothless gap faces the rack (the backstop lets it turn forward only). Slide the "
                  "carriage body into the track from the FRONT, rack down, to the stop position. Yoke: pushrod into the "
                  "block from the rear, plunger pin up from below, head cap on top; yoke onto the carriage rear (key plates "
                  "in the web slots), 1 x M3 x 10 per side. Press a printed peg into each inner peg hole from below (the third "
                  "peg goes across the fork on top of the yoke's centre post with its spring, test stage 5). Thread the line "
                  "end through the post's hole and the pusher hole when the line is threaded (step 150). "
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
        dict(stage=137, title="Rail bench 6: the reel on the rail's rear end, the lane in its guard",
             text="Hold the reel frame's flange against the block on the rail's rear end, keel under the rail axis, the cover "
                  "nose pointing along the track. 4 x M3 x 20 from the block's front face (inside the channel, the long arm "
                  "of the hex key up out of the channel) into the tapped flange. Sight along the rail from the front: the "
                  "eye sits on the line through the pusher hole, so the line runs straight back with no pulley. Now push the "
                  "lane (flat full length) from behind the frame plate through its bushing, slide the guard tube over its "
                  "front end and press the tube's D end into the socket in front of the bushing, slide the second bevel onto "
                  "the lane's front flat (hub to the rear, loose), and leave the lane's front end about 17 mm short of where "
                  "it ends (it slides forward once the rail is on the base).",
             parts=["spincast_lane", "spincast_lane_guard", "spincast_bevel_b"]),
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
        dict(stage=145, title="The lane: the drive turns the corner, never the line",
             text="Slide the lane forward (about 17 mm) until its front end passes over the first bevel and enters the drive "
                  "bracket's front bushing, flush with its front face. Slide the second bevel forward along the lane into "
                  "mesh with the first (a bevel only enters its mesh moving towards the apex; leave a hair of backlash) and "
                  "fix it with a drop of CA. Lane gear onto the rear flat behind the frame plate, collar 0.3 mm off the "
                  "plate, a drop of CA. Press a 693ZZ into the idler and set it on the plate boss, in mesh with the lane gear "
                  "and the rotor gear. Gear cap over the three gears: the idler axle (M3 x 16) through the cap, the bearing "
                  "and the plate boss into the plate, and 2 x M3 x 16 through the cap's rim bosses. Turn the wiper shaft by "
                  "hand both ways: the rotor turns 1.25 times per wiper turn with no tight spot.",
             parts=["spincast_lane_gear", "spincast_idler", "spincast_idler_brg", "spincast_idler_axle", "spincast_gear_cap"]),
        dict(stage=150, title="Thread the line",
             text="The line already leaves the cover eye. Lead it straight forward along the rail axis, through the hole in "
                  "the yoke's centre post and the pusher hole right in front of it, through the two holes in the dart's tail face and tie it to itself behind the tail (bowline and "
                  "stopper). Wind the rest of the 12 m on later with a slow BACKWARD wiper run, the line held taut by hand "
                  "in front of the rail. Never fire without the tether (D11).",
             parts=["launch_line_p"] + [f"launch_line_a{k}" for k in range(LN.N_A)] + ["launch_dart"]),
        dict(stage=160, title="Electronics bay and wiring",
             text="Battery unplugged before any wire moves. ESP32-S3 DevKitC-1 in its cradle (clamp, 2 x M3 x 8), BTS7960 on "
                  "its standoffs, perfboard with the dividers, fuse. Wire: BTS7960 RPWM GPIO4 (FORWARD: cock and fire), "
                  "LPWM GPIO5 (BACKWARD: reel), R_EN GPIO6, L_EN GPIO7, IS to GPIO1 (1 k / 680 R), VBAT GPIO2 (100 k / 22 k); "
                  "SW_HOME GPIO21, SW_SEATED GPIO41, SW_INDEX GPIO40 (contacts to GND, internal pull-ups). Wiper red to "
                  "M+, black to M-; never wire the wiper's park switch. The bay sits under the rail's rear half: lid on, tilted "
                  "in from the front under the rail, 4 x M3 x 6 (the rear right one, under the lane guard, takes the short "
                  "arm of the 2.5 mm key).",
             parts=["frame_ebay", "frame_ebay_lid", "frame_ebay_esp_clamp", "frame_pcb_esp32", "frame_pcb_bts7960",
                    "frame_perfboard", "frame_fuse_20a"]),
        dict(stage=999, title="Springs (test stage 5)",
             text="Only at the test stage, carriage on its stop, nobody in front: hook each outer spring on its anchor pin "
                  "(8 mm rod through post and strap) and on its yoke peg, then the centre spring over the dart: hold each "
                  "hook in its fork and slide the pin across (bridge: the 8 mm rod 14 long; yoke post: the printed peg). Three springs, 18 J: safety "
                  "glasses; nobody beside or in front of the rail while cocked; check all six hooks before each session.",
             parts=["launch_anchor_pin_l", "launch_anchor_pin_r", "launch_spring_l_hook_a", "launch_spring_r_hook_a",
                    "launch_spring_l_hook_c", "launch_spring_r_hook_c", "launch_anchor_pin_m", "launch_yoke_peg_m",
                    "launch_spring_m_hook_a", "launch_spring_m_hook_c"] + pull),
    ]
