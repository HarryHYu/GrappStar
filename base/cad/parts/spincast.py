"""D51 MVP base station: the spincast reel, the launcher end block and strut, the drive ring (subsystem "spincast").

D51 (base/spec/D51.md, DECISIONS D51): one wiper motor, the direction picks the job. FORWARD cocks and fires through
sprag #1 (launch.py, D50 launch drive); BACKWARD reels. The reel is Harry's ground-station spincast
(kedge/gs/gs_gen.py: spool_solid, rotor_solid, drag_disc, pickup_pin, cover, bracket, stub) on this base:
- the reel gear 40T m1.5 meshes drum_coupler's 50T bus gear (y 40..48), so the rotor turns 1.25 x the wiper in the
  opposite sense in BOTH directions (no one-way): a backward wiper run winds, a forward run unwinds and the friction
  drag disc's spiral slot pulls the pickup pin IN, so at the shot the line peels off the front of the STATIONARY spool;
- the line leaves the cover eye along +y (reel axis), turns 90 deg on the TURN pulley (693ZZ, in a fork on the cover)
  into the rail plane y 140, and runs under the rail to launch.py's rail-rear pulleys (D36 path);
- the self-locking wiper worm holds the tow tension (rotor geared to the shaft).
Also here: launch_end_block (replaces the aim housing: deck feet, the sleeve end bushing) and launch_strut (end block
to the rail's outboard wall at the old aim lug holes: the fixed rail angle), drum_drive_ring (the LAUNCH dog ring with
a hex bore: the shaft drives the launch sleeve directly), and drop(P): the D50 parts D51 leaves out.

Frames: world (x forward, y left, z up, origin on the main axis). Reel parts are built in the REEL frame = world
shifted to the reel axis (x, z offsets from the axis, y = world y); the rotor turns about +y.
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

cylY, cylX, box = prim.cylY, prim.cylX, prim.box

PUL_R, PUL_W, R_PATH = 7.0, 5.0, 6.5
BOSS = (2.05, 3.5, 2.4)       # inner-race boss on the fork plate: |e3| 2.05 .. plate face 3.5, r 2.4
PLATE_T = 4.0
DECK_T = 6.0                  # foot flange thickness on the deck


# ------------------------------------------------------------------------------------------------ numbers
_N = {}


def N(P):
    key = id(P)
    if key in _N:
        return _N[key]
    d51 = getattr(P, "D51", None) or {}
    r = d51.get("reel", {})
    lay = getattr(P, "LAYOUT", {}) or {}
    deck_z = float(lay.get("deck_top_z", -165.0))
    ang = math.radians(float(r.get("angle_deg", 250.0)))
    cd = float(r.get("centre", 67.6))
    n = dict(deck_z=deck_z, pitch=float(d51.get("pitch_deg", 34.0)),
             xr=cd * math.cos(ang), zr=cd * math.sin(ang), cd=cd,
             ratio=float(r.get("rotor_ratio", 1.25)), z_gear=int(r.get("gear", {}).get("teeth", 40)),
             m=float(r.get("gear", {}).get("module", 1.5)), gy=tuple(r.get("gear", {}).get("y", (40.0, 48.0))),
             R=float(r.get("rotor_od", 66.0)) / 2, pin_out=float(r.get("pin_out", 3.0)),
             yf=float(r.get("rotor_face_y", 97.0)), eye_y=float(r.get("eye_y", 100.4)),
             core_r=float(r.get("spool", {}).get("core_d", 36.0)) / 2,
             y_turn=float((d51.get("turn_pulley") or {}).get("y_c", 133.5)),
             cam=r.get("pin_cam", dict(dwell_in_deg=20.0, spiral_deg=18.0, dwell_out_deg=10.0)))
    n["br_y"] = (n["gy"][1] + 0.5, n["gy"][1] + 5.5)          # bracket plate 48.5..53.5
    n["sp_y0"] = n["br_y"][1]                                  # spool rear flange back face on the bracket (53.5)
    n["sp_fl_rear"] = (n["sp_y0"], n["sp_y0"] + 5.0)           # 54..59, r 31
    n["sp_fl_front"] = (n["yf"] - 19.0, n["yf"] - 16.0)       # 78..81, r 30
    n["boss_y"] = (n["sp_fl_front"][1], n["yf"] - 6.5)         # spool front boss r 10, 81..90.5
    n["disc_y"] = (n["yf"] - 13.5, n["yf"] - 10.8)             # drag disc 83.5..86.2
    n["pin_y"] = n["yf"] - 8.0                                 # pickup pin plane 89
    n["cov_y"] = (n["yf"] - 24.0, n["eye_y"])                  # cover 73 .. 100.4 (front wall 98..100.4)
    n["peg_r_in"] = n["R"] - 4.8 - n["pin_out"]                # 25.2: peg radius with the pin IN
    n["peg_r_out"] = n["R"] - 4.8                              # 28.2: pin OUT
    c = n["cam"]
    n["rho_in"] = -0.5 * (c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"]) + 0.6
    n["rho_out"] = 0.5 * (c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"]) - 0.6
    # turn pulley: the line from the reel axis point T (y_turn) toward the rail's bottom pulley (CW tangent)
    import launch as LA
    import launch_line as LN
    ln = LA.L(P)
    g = LN.geom(ln)
    W = LA._rail_to_world(P, n["pitch"])
    Wi = tf.inv(W)
    q = tf.apply(Wi, np.array([[n["xr"], 140.0, n["zr"]]]))[0]
    cb = (g["bottom"][0], g["bottom"][2])
    a_b = LA._cw_tangent(cb, LN.R_PATH, (q[0], q[2]))
    tb = (cb[0] + LN.R_PATH * math.cos(math.radians(a_b)), 0.0, cb[1] + LN.R_PATH * math.sin(math.radians(a_b)))
    tbw = tf.apply(W, np.array([tb]))[0]
    dv = np.array([tbw[0] - n["xr"], 0.0, tbw[2] - n["zr"]])
    dv /= np.linalg.norm(dv)
    n["d"] = dv
    n["a"] = np.cross(dv, np.array([0.0, 1.0, 0.0]))           # pulley axis (d x y: right-handed turn frame)
    n["C"] = np.array([n["xr"], n["y_turn"], n["zr"]]) + R_PATH * dv
    _N[key] = n
    return n


def turn_frame(n):
    """4x4: turn-pulley frame -> world: origin C, x = d (toward the rail), y = +y, z = a (pulley axis)."""
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = n["d"], (0.0, 1.0, 0.0), n["a"]
    M[:3, 3] = n["C"]
    return M


def reel_T(n):
    return tf.T(n["xr"], 0.0, n["zr"])


def _ang(psi_deg, r, y):
    """Reel-frame point at angle psi (deg; rotation about +y increases psi: x = r cos, z = -r sin)."""
    a = math.radians(psi_deg)
    return (r * math.cos(a), y, -r * math.sin(a))


# ------------------------------------------------------------------------------------------------ reel solids (reel frame)
def gear_solid(P):
    """Reel gear m1.5 z40 face 8 (local z 0..8 = world y 40..48), D bore on the 8 mm stub (0.5 mm filed flat at x 3.5),
    hub collar to y 49 on the 608 inner race. No set screw: the flat drives, and the stub is captive between the gear
    (its flat ends in a shoulder at y 48.5) and the rotor (shoulder at y 90.5); a drop of CA on each flat stops rattle."""
    from cad.lib import gears
    n = N(P)
    face = n["gy"][1] - n["gy"][0]
    gr = gears.spur_gear(n["m"], n["z_gear"], face) + prim.cyl(6.0, 1.0, z=face - 0.01)
    gr = gr - (prim.cyl(4.05, face + 4, z=-1) - prim.box(3.5, 10, -10, 10, -2, face + 0.5))   # D bore, round past y 48.5
    return gr


def stub_solid(P):
    n = N(P)
    s = cylY(4.0, n["gy"][0] - 1.0, n["yf"] - 0.5)
    for y0, y1 in ((n["gy"][0] - 1.5, n["gy"][1] + 0.5), (n["yf"] - 6.0, n["yf"])):
        s = s - box(3.5, 5.0, y0, y1, -5.0, 5.0)
    return s


def brg608_solid(P):
    n = N(P)
    y0 = n["br_y"][0] + 0.5
    return cylY(11.0, y0, y0 + 7.0) - cylY(4.0, y0 - 1, y0 + 8.0)


def spool_solid(P):
    """Stationary spool (GS spool_solid on the D51 stack): rear flange d62 (54..59, screwed to the bracket), core d36
    tapering 4 deg larger to the front (the turns the rotor lays at the front slide back), front flange d60 0.5 mm
    inside the rotor skirt, shoulder and front boss r 10 for the drag disc, d8.3 plain bushing for the stub."""
    from manifold3d import Manifold
    n = N(P)
    f0, f1 = n["sp_fl_rear"]
    a0, a1 = n["sp_fl_front"]
    L_core = a1 - f1
    core = Manifold.cylinder(L_core, n["core_r"], n["core_r"] + L_core * math.tan(math.radians(4.0)), 96)
    core = core.rotate((-90, 0, 0)).translate((0, f1, 0))
    s = prim.union([core, cylY(31.0, f0, f1), cylY(30.0, a0, a1), cylY(12.0, a1, a1 + 2.3), cylY(10.0, a1, n["boss_y"][1])])
    s = s - cylY(15.5, f0 - 1.0, f0 + 3.5)                      # rear recess over the bracket's 608 boss
    s = s - cylY(4.15, f0 - 1.0, n["boss_y"][1] + 1.0)          # stub bushing
    s = s - (cylY(13.0, f0 + 3.5, a0 - 3.0) - cylY(7.0, f0, a1))   # lightening: core hollow between r 7 and 13
    for k in range(3):
        x, _, z = _ang(90.0 + 120.0 * k, 23.0, 0.0)
        s = s - cylY(1.25, f0 - 1.0, f1 - 0.6, x=x, z=z)          # M3 x 12 from the bracket back, tapped into the flange
    return s


def rotor_solid(P):
    """Spincast rotor (GS rotor_solid): face, skirt over the spool front flange, hub with the D bore (on
    the stub flat), rounded face edge and skirt lip (the line runs over them), radial pin guide at psi 0."""
    from manifold3d import Manifold
    n = N(P)
    R, yf = n["R"], n["yf"]
    face = cylY(R, yf - 3.0, yf)
    skirt = cylY(R, yf - 20.0, yf) - cylY(R - 2.5, yf - 21.0, yf - 3.0)
    hub = cylY(8.0, yf - 5.5, yf)
    r = prim.union([face, skirt, hub]) - cylY(4.05, yf - 10.0, yf + 1.0)
    r = r + box(3.5, 4.2, yf - 5.5, yf, -3.0, 3.0)                       # D bore flat
    ch = Manifold.cylinder(1.27, R, R - 1.27, 96).rotate((-90, 0, 0)).translate((0, yf - 1.25, 0))
    r = r - (cylY(R + 2.0, yf - 1.25, yf + 0.02) - ch)
    lip = Manifold.cylinder(1.36, R - 1.35, R, 96).rotate((-90, 0, 0)).translate((0, yf - 20.1, 0))
    r = r - (cylY(R + 2.0, yf - 20.1, yf - 18.75) - lip)
    r = r - (cylX(2.6, R - 4.0, R + 1.0, y=n["pin_y"], z=0.0)
             - box(R - 5.0, R + 2.0, n["pin_y"] - 3.0, n["pin_y"] + 3.0, -3.0, -2.15))  # pin guide with a flat (pin cannot turn)
    return r


def pin_solid(P):
    """Pickup pin (GS pickup_pin), modelled IN the OUT position: slider in the skirt guide, line post 3 mm proud of the
    skirt, peg into the drag disc slot. The joint slides it in by pin_out."""
    n = N(P)
    R = n["R"]
    p = cylX(2.45, R - 5.7, R + n["pin_out"], y=n["pin_y"], z=0.0)
    p = p - box(R - 7.0, R + n["pin_out"] + 1.0, n["pin_y"] - 3.0, n["pin_y"] + 3.0, -3.0, -1.9)   # print flat (and it keys in the guide flat)
    peg = cylY(1.15, n["disc_y"][0] + 0.3, n["pin_y"], x=n["peg_r_out"], z=0.0)
    return p + peg


def _slot_r(n, rho):
    c = n["cam"]
    lo = -0.5 * (c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"])
    a, b = lo + c["dwell_in_deg"], lo + c["dwell_in_deg"] + c["spiral_deg"]
    if rho <= a:
        return n["peg_r_in"]
    if rho >= b:
        return n["peg_r_out"]
    u = (rho - a) / (b - a)
    u = u * u * (3 - 2 * u)
    return n["peg_r_in"] + u * (n["peg_r_out"] - n["peg_r_in"])


def drag_disc_solid(P):
    """Friction drag disc (GS drag_disc): on the spool boss, the spiral slot moves the pin peg in (rotor unwinding) and
    out (winding). D51: no O-ring in hand, so 3 printed flexure fingers in the bore press on the boss (the D50 aim
    drag pad idea): cantilever t 1.6, tip bump 0.35 into the boss r 10."""
    from shapely.geometry import LineString, Polygon
    n = N(P)
    y0, y1 = n["disc_y"]
    d = cylY(30.0, y0, y1) - cylY(12.6, y0 - 1.0, y1 + 1.0)
    c = n["cam"]
    lo = -0.5 * (c["dwell_in_deg"] + c["spiral_deg"] + c["dwell_out_deg"])
    hi = -lo
    pts = []
    for rho in np.linspace(lo, hi, 90):
        r = _slot_r(n, rho)
        a = math.radians(rho)
        pts.append((r * math.cos(a), r * math.sin(a)))           # (x, -z) plane: psi = rho
    slot = LineString(pts).buffer(1.3, 16)
    cs = prim.shapely_cs(slot)
    cut = prim.place(prim.extrude(cs, y1 - y0 + 2.0, z=0.0), tf.mul(tf.T(0, y0 - 1.0, 0), tf.Rx(-90)))
    d = d - cut
    for k in range(3):                                           # flexure fingers
        a0 = 120.0 * k
        arc = [(11.4 * math.cos(math.radians(a)), 11.4 * math.sin(math.radians(a))) for a in np.linspace(a0, a0 + 70.0, 24)]
        fin = LineString(arc).buffer(0.8, 8)
        tip = Polygon([(10.0 * math.cos(math.radians(a0 + 70.0 + t)), 10.0 * math.sin(math.radians(a0 + 70.0 + t)))
                       for t in (-3, 3)] + [(12.0 * math.cos(math.radians(a0 + 73.0)), 12.0 * math.sin(math.radians(a0 + 73.0))),
                                             (12.0 * math.cos(math.radians(a0 + 67.0)), 12.0 * math.sin(math.radians(a0 + 67.0)))])
        root = Polygon([(11.4 * math.cos(math.radians(a0 + t)), 11.4 * math.sin(math.radians(a0 + t))) for t in (-2, 4)] +
                       [(13.0 * math.cos(math.radians(a0 + 4)), 13.0 * math.sin(math.radians(a0 + 4))),
                        (13.0 * math.cos(math.radians(a0 - 2)), 13.0 * math.sin(math.radians(a0 - 2)))])
        sh = fin.union(tip.buffer(0.05)).union(root.buffer(0.05))
        f = prim.place(prim.extrude(prim.shapely_cs(sh), y1 - y0, z=0.0), tf.mul(tf.T(0, y0, 0), tf.Rx(-90)))
        d = d + f
    return d - cylY(9.65, y0 - 1.0, y1 + 1.0)                    # finger tips 0.35 into the boss r 10


def cover_solid(P):
    """Front cover (GS cover, D51): cup r 40 over the rotor, open at the back, front wall y 98..100.4 (stops short of
    the drive ring at 100.5) with the eye on the axis (d4, rounded mouths), threading window at the bottom, two legs
    to the bracket (psi 160 and 320, clear of the coupler), and the TURN pulley fork: two plates either side of the
    line from the front wall to the pulley; the -a plate carries the inner-race boss (screw tapped in), the +a plate a
    hole for the screw head."""
    from manifold3d import Manifold
    n = N(P)
    R = n["R"]
    c0, c1 = n["cov_y"]
    c = cylY(R + 7.0, c0, c1) - cylY(R + 4.5, c0 - 1.0, c1 - 2.4)
    c = c - cylY(2.0, c1 - 4.0, c1 + 1.0)
    for y in (c1 - 2.4, c1):                                     # rounded eye mouths
        tor = Manifold.cylinder(1.2, 3.2, 2.0, 32).translate((0, 0, -0.6)) if y == c1 else \
            Manifold.cylinder(1.2, 2.0, 3.2, 32).translate((0, 0, -0.6))
        c = c - prim.place(tor, tf.mul(tf.T(0, y, 0), tf.Rx(-90)))
    c = c - box(-12.0, 12.0, c0 - 1.0, c1 - 6.0, -R - 10.0, -R - 2.0)  # threading window at the bottom
    for psi in (160.0, 320.0):                                   # rim tabs onto the bracket posts (M3 x 12 from the front)
        x, _, z = _ang(psi, R + 5.5, 0.0)
        c = c + cylY(4.5, c0, c0 + 5.0, x=x, z=z)
        c = c + prim.place(box(-4.5, 4.5, c0, c0 + 5.0, 0.0, 3.0), tf.mul(tf.T(x, 0, z), tf.Ry(psi - 90.0)))
        c = c - cylY(1.7, c0 - 1.0, c0 + 6.0, x=x, z=z)
        c = c - cylY(3.2, c0 + 2.0, c0 + 6.0, x=x, z=z)
    # fork (built in the turn frame, mapped to the reel frame)
    M = tf.mul(tf.inv(reel_T(n)), turn_frame(n))
    e2_0 = c1 - 1.0 - n["y_turn"]
    plates = []
    for sg in (1, -1):
        z0, z1 = (BOSS[1], BOSS[1] + PLATE_T) if sg > 0 else (-BOSS[1] - PLATE_T, -BOSS[1])
        plates.append(box(-13.0, 9.0, e2_0, 9.0, z0, z1))
    plates.append(prim.cyl(BOSS[2], BOSS[1] - BOSS[0], z=-BOSS[1] - 0.01))
    fork = prim.union(plates)
    fork = fork - prim.cyl(1.25, 12.0, z=-BOSS[1] - PLATE_T - 1.0)          # M3 tapped into the boss
    fork = fork - prim.cyl(3.3, PLATE_T + 2.0, z=BOSS[1] - 0.5)            # head hole
    fork = fork - box(-6.5 - 2.6, -6.5 + 2.6, e2_0 - 1.0, 0.0, -2.6, 2.6)   # line passage over the wall
    c = c + prim.place(fork, M)
    c = c - cylY(2.0, c1 - 4.0, c1 + 1.0)
    return c


def bracket_solid(P):
    """Reel bracket (world frame): plate y 48.5..53.5 behind the spool (608 seat in a boss to y 56.5, 3 spool screws,
    the 2 cover legs), web to the two SW_INDEX block bosses (D50 index block, 2 x M3 x 20 tapped into it), two ribs
    on the back face and a foot flange on the deck (4 x M3 into deck inserts). Kept 1.5 clear of the coupler (r 35)."""
    import drum as DR
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    from cad.lib import fasteners
    n = N(P)
    g = DR.G(P)
    xr, zr = n["xr"], n["zr"]
    b0, b1 = n["br_y"]
    dz = n["deck_z"]
    idx = [(float(x), -float(y)) for (x, y) in DR.idx_block_holes(g)]       # world (x, z)
    legs = [_ang(psi, n["R"] + 5.5, 0.0) for psi in (160.0, 320.0)]
    shapes = [Point(xr, zr).buffer(34.0, 96)]
    shapes += [Point(xr + lx, zr + lz).buffer(7.5, 48) for lx, _, lz in legs]
    shapes.append(Polygon([(xr - 34.0, zr), (xr + 30.0, zr), (xr + 30.0, dz), (xr - 34.0, dz)]))
    ix = idx[0][0]
    shapes.append(Polygon([(xr + 10.0, zr - 25.0), (ix - 8.0, idx[1][1] - 8.0), (ix + 8.0, idx[1][1] - 8.0),
                           (ix + 8.0, idx[0][1] + 8.0), (ix - 8.0, idx[0][1] + 8.0), (xr + 20.0, zr + 10.0)]))
    shapes.append(Polygon([(xr + 25.0, dz), (ix + 8.0, dz), (ix + 8.0, idx[1][1] - 6.0), (xr + 25.0, zr - 20.0)]))
    poly = unary_union(shapes).difference(Point(0.0, 0.0).buffer(35.0, 128)).buffer(0.4, 16).buffer(-0.4, 16)
    cs = prim.shapely_cs(poly)
    pl = prim.place(prim.extrude(cs, b1 - b0, z=0.0), tf.mul(tf.T(0, b0, 0), tf.Rx(90)))
    # extrude along local z then Rx(90): local z -> world -y, so shift: build from b1 down to b0
    pl = prim.place(prim.extrude(cs, b1 - b0, z=0.0), tf.mul(tf.T(0, b1, 0), tf.Rx(90)))
    s = [pl, cylY(15.0, b0, b1 + 3.0, x=xr, z=zr)]
    for (x, z) in idx:
        s.append(cylY(4.5, g["brI2"][0] + 0.0, b1, x=x, z=z))
    for xx in (xr - 34.0, xr + 34.0):                                       # back ribs (clear of the reel gear r 31.5)
        s.append(box(xx + 0.5, xx + 6.0, b0 - 7.0, b0 + 1.0, dz, zr - 33.0))
    s.append(box(xr - 34.5, ix + 8.5, b0 - 7.0, b1 + 18.0, dz, dz + DECK_T))  # foot
    s.append(box(xr - 34.5, xr + 30.5, b1 - 0.01, b1 + 18.0, dz, dz + 20.0))  # gusset band at the foot
    b = prim.union(s)
    b = b - cylY(11.0 + fits.HOLE_PRESS / 2, b0 + 0.5, b1 + 3.5, x=xr, z=zr)  # 608 seat
    b = b - cylY(9.0, b0 - 1.0, b0 + 0.6, x=xr, z=zr)                         # lip: the gear collar passes
    for k in range(3):
        x, _, z = _ang(90.0 + 120.0 * k, 23.0, 0.0)
        b = b - cylY(1.7, b0 - 8.0, b1 + 1.0, x=xr + x, z=zr + z)
    for lx, _, lz in legs:                                        # posts up to the cover rim, M3 tapped from the front
        b = b + cylY(4.5, b1 - 0.01, n["cov_y"][0], x=xr + lx, z=zr + lz)
        b = b - cylY(1.25, n["cov_y"][0] - 12.0, n["cov_y"][0] + 1.0, x=xr + lx, z=zr + lz)
    for (x, z) in idx:
        b = b - cylY(1.7, g["brI2"][0] - 1.0, b1 + 1.0, x=x, z=z)
    for (x, y) in bracket_deck_holes(P):
        b = b - fasteners.m3_counterbore(DECK_T + 1.0).translate((x, y, dz + DECK_T))
    return b


def bracket_deck_holes(P):
    n = N(P)
    import drum as DR
    g = DR.G(P)
    ix = float(DR.idx_block_holes(g)[0][0])
    b0, b1 = n["br_y"]
    return [(n["xr"] - 28.0, b1 + 10.0), (n["xr"] + 17.0, b1 + 10.0), (ix + 2.0, b1 + 10.0), (ix + 2.0, b0 - 3.5)]


def turn_pulley_solid():
    import launch_line as LN
    return LN.pulley_solid()


# ------------------------------------------------------------------------------------------------ end block, strut, drive ring
EB_Y = (184.0, 194.5)          # tower plate (sleeve end bushing y 184..193, thrust lip 193..194.5)
STRUT_Y = (174.5, 184.0)       # strut plane: outboard of the rail's split flange plates (y 174), clear of the springs (w < 52)
PAD_U = (100.0, 130.0)         # rail pad (the old aim lug bolting plate) and its 2 x M3 at u 107 / 123, w 41
PAD_W = (32.0, 48.0)
LOW_XZ = ((14.0, -16.0), (40.0, 12.0))   # strut lower plate on the tower (world x, z box)
LOW_SCREWS = ((22.0, -6.0), (33.0, 4.0))


def end_block_solid(P):
    """End block (world): tower plate y 184..194.5 on the deck carrying the launch sleeve end (d20 bushing, thrust lip
    at y 193, spigot clearance), a foot flange with 4 x M3 into deck inserts, and the strut's lower seat (2 x M3 tapped,
    along y)."""
    from cad.lib import fasteners
    n = N(P)
    dz = n["deck_z"]
    s = [box(-26.0, 42.0, EB_Y[0], EB_Y[1], dz, 14.0), cylY(18.0, EB_Y[0], EB_Y[1])]
    s.append(box(-40.0, 50.0, STRUT_Y[0] - 4.0, 214.0, dz, dz + DECK_T))
    for x0 in (-26.0, 36.0):                                     # side ribs on the outer face
        s.append(box(x0, x0 + 6.0, EB_Y[1] - 0.01, 214.0, dz, -60.0))
    b = prim.union(s)
    b = b - cylY(10.0 + 0.35 / 2, EB_Y[0] - 1.0, 193.0)          # sleeve end bushing
    b = b - cylY(7.0, 192.0, EB_Y[1] + 1.0)                      # spigot clearance (d14)
    for (x, z) in LOW_SCREWS:
        b = b - cylY(1.25, EB_Y[0] - 1.0, EB_Y[0] + 9.0, x=x, z=z)
    for (x, y) in end_block_deck_holes(P):
        b = b - fasteners.m3_counterbore(DECK_T + 1.0).translate((x, y, dz + DECK_T))
    return b


def end_block_deck_holes(P):
    return [(-33.0, STRUT_Y[0] + 1.0), (-33.0, 208.0), (44.0, STRUT_Y[0] + 1.0), (44.0, 208.0)]


def strut_solid(P):
    """Strut (world): rail pad on the outboard rail wall (rail u 100..130, w 32..48, y 168..184, 2 x M3 x 20 into the
    wall pilots at the old aim lug holes) and a straight bar down to the lower plate on the end block (2 x M3 x 16 along
    y, tapped into the tower). Fixes the rail at the D51 pitch."""
    import launch as LA
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    n = N(P)
    ln = LA.L(P)
    W = LA._rail_to_world(P, n["pitch"])
    y_w = ln["Y0"] + ln["y_wall1"]                               # rail outer wall face, world y 168
    pad_r = [(PAD_U[0], PAD_W[0]), (PAD_U[1], PAD_W[0]), (PAD_U[1], PAD_W[1]), (PAD_U[0], PAD_W[1])]
    pad_xz = [tuple(tf.apply(W, np.array([[u, 0.0, w]]))[0][[0, 2]]) for u, w in pad_r]
    lo = LOW_XZ
    low = [(lo[0][0], lo[0][1]), (lo[1][0], lo[0][1]), (lo[1][0], lo[1][1]), (lo[0][0], lo[1][1])]
    pu = tuple(tf.apply(W, np.array([[112.0, 0.0, 30.0]]))[0][[0, 2]])     # under the stop frame rear foot (u 81.6..93.6, w >= 30.5)
    a = np.array(pu); bpt = np.array(((lo[0][0] + lo[1][0]) / 2, (lo[0][1] + lo[1][1]) / 2))
    v = (a - bpt) / np.linalg.norm(a - bpt)
    nrm = np.array((-v[1], v[0])) * 7.0
    bar = Polygon([tuple(bpt + nrm), tuple(a + nrm), tuple(a - nrm), tuple(bpt - nrm)])
    poly = unary_union([Polygon(pad_xz), Polygon(low), bar]).buffer(0.4, 16).buffer(-0.4, 16)
    cs = prim.shapely_cs(poly)
    st = prim.place(prim.extrude(cs, STRUT_Y[1] - STRUT_Y[0], z=0.0), tf.mul(tf.T(0, STRUT_Y[1], 0), tf.Rx(90)))
    pad3 = prim.place(prim.extrude(prim.shapely_cs(Polygon(pad_xz).buffer(-0.3, join_style=2)), STRUT_Y[0] + 1.0 - y_w, z=0.0),
                      tf.mul(tf.T(0, STRUT_Y[0] + 1.0, 0), tf.Rx(90)))
    st = st + pad3
    for uu in (107.0, 123.0):
        p = tf.apply(W, np.array([[uu, 0.0, 41.0]]))[0]
        st = st - cylY(1.7, y_w - 1.0, STRUT_Y[1] + 1.0, x=p[0], z=p[2])
        st = st - cylY(3.2, STRUT_Y[1] - 4.0, STRUT_Y[1] + 1.0, x=p[0], z=p[2])
    for (x, z) in LOW_SCREWS:
        st = st - cylY(1.7, STRUT_Y[0] - 1.0, STRUT_Y[1] + 1.0, x=x, z=z)
        st = st - cylY(3.2, STRUT_Y[0] - 1.0, STRUT_Y[0] + 3.0, x=x, z=z)
    return st


def drive_ring_solid(P):
    """D51 drive ring (drum frame: local z = world y): the D50 LAUNCH dog ring body (OD 62, y 100.5..111, 3 slots for
    the sleeve lugs, 3 x M3 tapped from the sleeve side, D37) with a 22 AF hex bore instead of the dogs: it slides on
    the main shaft hex (now to y 110.5) and drives the launch sleeve in both directions."""
    import drum as DR
    g = DR.G(P)
    s1 = g["ring_s"][1]
    s0 = 100.5
    r = DR.cyl(g["ring_od"] / 2, s0, s1) - DR.hexprism(g["hex_af"] + fits.HOLE_SLIDE, s0 - 1, s1 + 1)
    lw, lh, lr0, lr1 = g["ring_lug"]
    for k in range(3):
        a = 60.0 + 120.0 * k
        r = r - prim.place(prim.box(lr0 - 0.2, lr1 + 0.2, -lw / 2 - 0.2, lw / 2 + 0.2, s1 - lh - 0.2, s1 + 1), tf.Rz(a))
    for k in range(3):
        a = math.radians(120.0 * k)
        r = r - DR.cyl(1.25, s0 - 1, s1 + 1, g["ring_screw_r"] * math.cos(a), g["ring_screw_r"] * math.sin(a), seg=24)
    return r


# ------------------------------------------------------------------------------------------------ module contract
def _bed(solid, R=None):
    import launch as LA
    return LA.best_bed(solid) if R is None else LA.bed(solid, R)


def parts(P):
    n = N(P)
    RT = reel_T(n)
    out = []
    gr = gear_solid(P)
    out.append(Part("spincast_gear", gr, "PPA-CF", joint="spincast_rotor", place=tf.mul(tf.T(0, n["gy"][0], 0), tf.Rx(-90)),
                    print_tf=_bed(gr, tf.I4), color="#d97a00",
                    notes="Reel gear m1.5 40T face 8 on the stub (D bore on the filed flat, a drop of CA): meshes the coupler's "
                          "50T bus gear, rotor 1.25 x wiper both ways"))
    out.append(Part("spincast_stub", stub_solid(P), "steel", joint="spincast_rotor", color="#8a8f94",
                    bought_ref="8 mm steel rod, 57 long, two 0.5 mm flats filed from the ends (gear end 9.5 long, rotor end 5.5 long)",
                    notes="Reel stub shaft: 608 in the bracket, plain bushing in the stationary spool, gear and rotor on its flats"))
    out.append(Part("spincast_brg", brg608_solid(P), "bought", place=RT, color="#777c84", bought_ref="608ZZ 8x22x7",
                    notes="Reel stub bearing, pressed in the bracket boss"))
    sp = spool_solid(P)
    out.append(Part("spincast_spool", sp, "PLA", place=RT, print_tf=_bed(sp, tf.Rx(90)), color="#7b68ee",
                    notes="Stationary spool: up to 20 m of 1 mm Dyneema (pack y 59..78, core d36 tapered, flanges d62 / d60); "
                          "3 x M3 x 12 from the bracket back; the stub runs in its bore"))
    ro = rotor_solid(P)
    out.append(Part("spincast_rotor", ro, "PPA-CF", joint="spincast_rotor", print_tf=_bed(ro, tf.Rx(-90)), color="#9b88ff",
                    infill=1.0, notes="Spincast rotor (the ground-station design): skirt over the spool front, pickup pin guide, D bore "
                                      "on the stub flat (a drop of CA), captive between the spool boss and the cover; prints face down"))
    pn = pin_solid(P)
    out.append(Part("spincast_pin", pn, "PPA-CF", joint="spincast_pin", print_tf=_bed(pn), color="#ff4060", infill=1.0,
                    notes="Pickup pin: slides in the rotor skirt; OUT (3 mm proud) when the rotor winds, IN when it unwinds, "
                          "moved by the drag disc slot; its peg rides the slot"))
    dd = drag_disc_solid(P)
    out.append(Part("spincast_drag", dd, "PLA", joint="spincast_drag", print_tf=_bed(dd, tf.Rx(90)), color="#5a5ad0",
                    notes="Drag disc: 3 printed flexure fingers drag on the spool boss (no O-ring), spiral slot moves the pin"))
    cv = cover_solid(P)
    out.append(Part("spincast_cover", cv, "PLA", place=RT, print_tf=_bed(cv, tf.Rx(90)), color="#d0d0e8",
                    notes="Front cover with the axial eye (rounded mouths) and the turn pulley fork; 2 legs, M3 x 12 from the "
                          "bracket back; threading window at the bottom; prints front face down"))
    bk = bracket_solid(P)
    out.append(Part("spincast_bracket", bk, "PLA", print_tf=_bed(bk, tf.I4), color="#9aa4ae",
                    notes="Reel bracket on the deck: 608 seat, spool and cover screws, the SW_INDEX block bosses, 4 x M3 x 10 into "
                          "deck inserts"))
    TF = turn_frame(n)
    tp = turn_pulley_solid()
    out.append(Part("spincast_turn_pulley", tp, "PLA", joint="spincast_turn", print_tf=_bed(tp), color="#e0c060",
                    notes="Turn pulley (693ZZ): the line from the reel eye (+y) turns 90 deg into the rail plane y 140"))
    import launch_line as LN
    out.append(Part("spincast_turn_brg", LN.bearing_solid(), "bought", joint="spincast_turn", color="#777c84",
                    bought_ref="693ZZ 3x8x4", notes="Turn pulley bearing"))
    out.append(Part("spincast_turn_axle", LN.axle_solid(10.0), "bought", place=tf.mul(TF, tf.T(0, 0, PUL_W / 2 - 0.5), tf.Rx(180)),
                    color="#444444", bought_ref="M3x10 SHCS",
                    notes="Turn pulley axle: head on the inner race inside the +a plate hole, tapped into the -a plate boss"))
    eb = end_block_solid(P)
    out.append(Part("launch_end_block", eb, "PLA", print_tf=_bed(eb, tf.Rx(-90)), color="#9aa4ae",
                    notes="End block (replaces the aim housing): launch sleeve end bushing with the thrust lip, strut seat, "
                          "4 x M3 x 10 into deck inserts"))
    stt = strut_solid(P)
    out.append(Part("launch_strut", stt, "PLA", print_tf=_bed(stt, tf.Rx(90)), color="#8796a5",
                    notes=f"Strut: fixes the rail at {n['pitch']:g} deg; pad on the outboard rail wall (2 x M3 x 20 into the old "
                          f"aim lug pilots), lower plate on the end block (2 x M3 x 16)"))
    dr = drive_ring_solid(P)
    out.append(Part("drum_drive_ring", dr, "PPA-CF", joint="drum_out_launch", print_tf=_bed(dr, tf.Rx(180)), color="#d97a00",
                    infill=1.0, notes="Drive ring (the D50 LAUNCH dog ring with a hex bore): slides on the shaft hex, bolted to the "
                                      "launch sleeve flange (3 lugs, 3 x M3 x 8): the shaft drives the sleeve both ways"))
    return out


def joints(P):
    n = N(P)
    o = (n["xr"], 0.0, n["zr"])
    TF = turn_frame(n)
    return [
        Joint("spincast_rotor", None, "rev", o, (0, 1, 0)),
        Joint("spincast_pin", "spincast_rotor", "slide", (0, 0, 0), (-1, 0, 0), limits=(-0.01, n["pin_out"] + 0.01)),
        Joint("spincast_drag", None, "rev", o, (0, 1, 0)),
        Joint("spincast_turn", None, "rev", tuple(TF[:3, 3]), (0, 0, 1), base=np.c_[np.r_[TF[:3, :3], np.zeros((1, 3))], [0, 0, 0, 1]]),
    ]


_PHASE = {}


def gear_phase(P):
    """Rotor offset (deg) at wiper 0 so the 40T teeth sit in the 50T bus gear gaps (smallest overlap, 0.25 deg scan)."""
    key = id(P)
    if key in _PHASE:
        return _PHASE[key]
    import drum as DR
    n = N(P)
    g = DR.G(P)
    cp = prim.place(DR.coupler(g, P), tf.mul(tf.T(*g["main_origin"]), tf.Rx(-90)))
    cp = cp ^ box(-60, 60, n["gy"][0] - 0.5, n["gy"][1] + 0.5, -80, 40)
    gr = gear_solid(P)
    best = None
    for ph in np.arange(0.0, 9.0, 0.25):
        M = tf.mul(reel_T(n), tf.R((0, 1, 0), ph), tf.T(0, n["gy"][0], 0), tf.Rx(-90))
        v = (prim.place(gr, M) ^ cp).volume()
        if best is None or v < best[0] - 1e-6:
            best = (v, float(ph))
    _PHASE[key] = best[1]
    return best[1]


def _f(S, k, d):
    v = S.get(k, d)
    try:
        return float(d if v is None else v)
    except (TypeError, ValueError):
        return float(d)


def kin(P, S):
    n = N(P)
    if S.get("wiper_deg") is not None:
        w = _f(S, "wiper_deg", 0.0)
    else:                                                        # other modules' states: the shaft as cad-drum poses it
        import drum as DR
        w = float(DR.kin(P, S).get("drum_main", 0.0))
    rot = -n["ratio"] * w + gear_phase(P)
    if S.get("spincast_rotor_deg") is not None:
        rot = _f(S, "spincast_rotor_deg", rot)
    po = float(np.clip(_f(S, "pin_out", 0.0), 0.0, 1.0))
    if S.get("spincast_pin_out") is not None:
        po = float(np.clip(_f(S, "spincast_pin_out", po), 0.0, 1.0))
    rho = n["rho_in"] + po * (n["rho_out"] - n["rho_in"])
    slide_in = n["peg_r_out"] - _slot_r(n, rho)
    turn = 0.5 * rot                                             # cosmetic (the line speed is not tracked here)
    return {"spincast_rotor": rot, "spincast_pin": slide_in, "spincast_drag": rot - rho, "spincast_turn": turn}


def allowed(P):
    return [
        Allow("spincast_stub", "spincast_gear", "gear on the stub flat (D bore)", max_vol=2.0),
        Allow("spincast_stub", "spincast_rotor", "rotor hub on the stub flat (D bore)", max_vol=2.0),
        Allow("spincast_stub", "spincast_brg", "stub in the 608 bore"),
        Allow("spincast_brg", "spincast_bracket", "608 pressed in the bracket boss"),
        Allow("spincast_drag", "spincast_spool", "flexure finger tips preloaded on the spool boss (the drag)", max_vol=3.0),
        Allow("spincast_turn_brg", "spincast_turn_pulley", "693ZZ pressed in the pulley"),
        Allow("spincast_turn_axle", "spincast_turn_brg", "M3 axle through the bearing bore"),
        Allow("spincast_turn_axle", "spincast_cover", "axle tapped into the fork boss"),
        Allow("launch_pulley_*_axle", "launch_rail_rear", "axle tapped into the fork plate boss"),
    ]


def clearances(P):
    return [Clearance("spincast_rotor", "spincast_cover", 0.5, "rotor turns inside the cover"),
            Clearance("spincast_rotor", "spincast_spool", 0.3, "skirt over the stationary spool flange"),
            Clearance("spincast_gear", "spincast_bracket", 0.3, "gear in front of the bracket"),
            Clearance("drum_coupler", "spincast_bracket", 0.4, "bus gear face 0.5 in front of the bracket plate"),
            Clearance("drum_drive_ring", "spincast_cover", 0.5, "drive ring past the cover front")]


def meshes(P):
    import drum as DR
    g = DR.G(P)
    return [Mesh("drum_coupler", "spincast_gear", 1.5, int(g["bus_z"]), N(P)["z_gear"], face_a=g["bus_s"][1] - g["bus_s"][0],
                 frame_a=tf.T(0, 0, g["bus_s"][0]), face_b=N(P)["gy"][1] - N(P)["gy"][0],
                 why="D51: coupler bus gear 50T drives the spincast reel gear 40T")]


def audit_states(P):
    out = []
    for w in np.arange(0.0, 36.0, 0.5):                            # mesh over one 40T pitch (9 rotor deg = 7.2 wiper)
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
    """Tether from the spool to the turn pulley exit, WORLD: ([(points, allowed names)], exit point T2 at y 140)."""
    n = N(P)
    RT = reel_T(n)
    po = _f(S, "pin_out", 0.0)
    pack_r = 20.0 + 5.0 * max(0.0, 1.0 - _f(S, "line_out_m", 0.0) / 20.0)
    yf = n["yf"]
    pts = [(0.0, 70.0, -pack_r), (0.0, yf - 21.0, -(n["R"] + 0.6)), (0.0, yf - 1.0, -(n["R"] + 0.6) if po < 0.5 else -(n["R"] + 0.6)),
           (0.0, yf + 0.5, -n["R"] + 2.0), (0.0, n["eye_y"] - 1.2, 0.0), (0.0, n["y_turn"], 0.0)]
    head = tf.apply(RT, np.array(pts))
    TF = turn_frame(n)
    arc = [tf.apply(TF, np.array([[-R_PATH * math.cos(math.radians(a)), R_PATH * math.sin(math.radians(a)), 0.0]]))[0]
           for a in np.linspace(0.0, 90.0, 7)]
    allowed = {"spincast_spool", "spincast_rotor", "spincast_cover", "spincast_pin", "spincast_turn_pulley"}
    pts_all = np.vstack([head, np.array(arc)])
    return [(pts_all, allowed)], np.array(arc[-1])


def steps(P):
    """The whole D51 build order (frame, drive, reel, launcher, line, electronics), plain language, hardware per step.
    The D50 modules return no steps in D51."""
    n = N(P)
    import launch_line as LN
    deck = ["frame_deck_1", "frame_deck_2"]
    pull = [f"launch_spring_{sd}_{i}" for sd in "lr" for i in range(5)]
    return [
        dict(stage=100, title="Print the parts",
             text="PLA unless named; PPA-CF: coupler hub, coupler, main shaft, drive ring, motor puck, big gear, gear stub, "
                  "drive gear, launch sleeve, SW_SEATED plunger and pushrod, reel gear, rotor, pickup pin. Use each part's "
                  "orientation from the print sheet; 0.2 mm layers, 4 walls on loaded parts; the stop springs, the rotor and "
                  "the pin at 100 percent infill; the shear pin lies down (D44: print 6, break 3 on a torque arm first). "
                  "Bought, all in hand: wiper motor, 2 x CSK20PP, 2 x Century C-243 springs, 1 x 608ZZ, 4 x 693ZZ, 8 mm "
                  "steel rod (2 anchor pins, 2 yoke pegs 20 long, reel stub 57 long with two 0.5 mm flats filed from the ends), M3 screws, "
                  "nuts and heat-set inserts, Dyneema 1 mm.", parts=[]),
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
                  "over the hub and push one printed shear pin through both (the torque limiter, about 5 N m). The 50T gear "
                  "on the coupler now drives the reel; its 6-bump cam is the SW_INDEX encoder.",
             parts=["drum_coupler_hub", "drum_coupler", "drum_shear_pin"]),
        dict(stage=121, title="Reel bracket",
             text="Press the 608 into the bracket boss from the front (spool side) until it sits on the lip. Stand the "
                  "bracket on the deck behind the coupler, plate across the shaft, and fit 4 x M3 x 10 through the foot into "
                  "the deck inserts.", parts=["spincast_bracket", "spincast_brg"]),
        dict(stage=122, title="Reel gear and stub shaft",
             text="Hold the reel gear behind the bracket, in mesh with the coupler's 50T gear, collar toward the bearing. "
                  "Push the 8 mm stub (flats at both ends) from the front through the 608 into the gear's D bore, flat to "
                  "flat, until the gear collar touches the bearing's inner race. A drop of CA on the gear "
                  "flat first. Turn the wiper shaft by hand: the reel gear turns without binding.",
             parts=["spincast_gear", "spincast_stub"]),
        dict(stage=123, title="Spool, drag disc, pin and rotor",
             text="Slide the spool over the stub until its rear flange sits on the bracket; 3 x M3 x 12 from the bracket "
                  "back into the flange. Push the drag disc onto the spool's front boss (the three printed fingers grip it: "
                  "it must turn by hand with a light drag). Put the pickup pin into the rotor's radial hole, peg toward the "
                  "spool, then slide the rotor onto the stub so the peg drops into the disc's curved slot; rotor flat to "
                  "the stub flat (a drop of CA). Turn the rotor forward (wind sense, as a BACKWARD wiper run "
                  "turns it): the pin comes out 3 mm; turn it back: the pin goes in flush.",
             parts=["spincast_spool", "spincast_drag", "spincast_pin", "spincast_rotor"]),
        dict(stage=124, title="Cover and turn pulley",
             text="Slide the cover over the rotor, legs to the bracket, and fit 2 x M3 x 12 from the bracket back into the "
                  "legs. Press a 693ZZ into the turn pulley. Slide the pulley into the fork at the cover front, held toward "
                  "the plate with the clearance hole, then push it onto the boss on the other plate and fit the M3 x 10 "
                  "through the hole and the bearing into the boss (the head clamps the inner race; the pulley spins).",
             parts=["spincast_cover", "spincast_turn_pulley", "spincast_turn_brg", "spincast_turn_axle"]),
        dict(stage=125, title="SW_INDEX contact",
             text="Index lever on the block's pivot, M3 nut in the block's trap with a stripped wire end under it. Hold the "
                  "block against the two bosses on the front of the reel bracket and fit 2 x M3 x 20 from the bracket back "
                  "into the block. The lever nub rides the coupler cam: 6 closures per wiper turn.",
             parts=["drum_index_block", "drum_index_lever"]),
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
        dict(stage=132, title="Rail bench 3: drive gear, sprag #1, sleeve, drive ring",
             text="Bolt the drive ring to the sleeve flange: lugs in the ring slots, 3 x M3 x 8 from the flange side into "
                  "the tapped ring. Slide sprag #1 into the drive gear (outer keyway on the gear's rib). Check: seen from "
                  "the collar side (the motor side), the inner race turns freely counter-clockwise (BACKWARD) and locks "
                  "clockwise (FORWARD = cock). Hold the drive gear between the cheeks (collar right, spacer washer left) "
                  "meshing the big gear's full ring; turn the cheek bores so their slots point down and push the sleeve in "
                  "from the motor side, ribs through the slots, the long rib into the sprag.",
             parts=["launch_drive_gear", "launch_sprag", "launch_sleeve", "launch_drive_washer", "drum_drive_ring"]),
        dict(stage=133, title="Rail bench 4: carriage and lip roller",
             text="Turn the big gear so its toothless gap faces the rack (the backstop lets it turn forward only). Slide the "
                  "carriage body into the track from the FRONT, rack down, to the stop position. Yoke: pushrod into the "
                  "block from the rear, plunger pin up from below, head cap on top; yoke onto the carriage rear (key plates "
                  "in the web slots), 1 x M3 x 10 per side. Press a 20 mm steel peg into each inner peg hole from below. "
                  "Lip roller: 693ZZ in the roller, a printed thrust washer each side, into the carriage front fork, "
                  "M3 x 16 and nyloc; it must spin.",
             parts=["launch_carriage", "launch_carriage_yoke", "launch_seat_plunger", "launch_seat_pushrod", "launch_seat_clip",
                    "launch_yoke_peg_l", "launch_yoke_peg_r", "launch_muzzle_roller", "launch_muzzle_roller_brg",
                    "launch_muzzle_roller_axle", "launch_muzzle_washer_l", "launch_muzzle_washer_r"]),
        dict(stage=134, title="Rail bench 5: stops and contacts",
             text="Each side, before any spring: stop frame on from the outboard side, 2 x M3 x 12 through the rear foot "
                  "into the rail wall, 2 x M3 x 16 down through the front foot. Stop spring on its ledges, drawn onto the "
                  "front wall with 2 x M3 x 20 (6.6 mm preload). SW_HOME (right lip) and SW_SEATED (left lip): nut in the "
                  "wall slot with a wire under it, M3 x 6 up into the lever boss, lever root M3 x 10 self tap; gap: down "
                  "to touch, back ONE turn. Carriage on its stop: SW_HOME reads closed; 2 mm back it reads open.",
             parts=["launch_stop_frame_l", "launch_stop_frame_r", "launch_stop_spring_l", "launch_stop_spring_r",
                    "launch_sw_home", "launch_sw_home_screw", "launch_sw_home_nut", "launch_sw_seated",
                    "launch_sw_seated_screw", "launch_sw_seated_nut"]),
        dict(stage=135, title="Rail bench 6: rail-rear pulleys",
             text="Press a 693ZZ into each pulley. Top pulley first: slide it into the rear fork from behind, held toward "
                  "the plate with the clearance holes, then onto the boss of the other plate; M3 x 10 through the hole and "
                  "the bearing into the boss. Same for the bottom pulley. Both spin freely.",
             parts=["launch_pulley_top", "launch_pulley_top_brg", "launch_pulley_top_axle", "launch_pulley_bottom",
                    "launch_pulley_bottom_brg", "launch_pulley_bottom_axle"]),
        dict(stage=136, title="Rail bench 7: time the big gear (fingers clear)",
             text="No springs yet. Hold the carriage on its stop and turn the drive gear FORWARD until the first tooth after "
                  "the gap touches the rearmost rack tooth: that is the shot start. Turning on draws the carriage back; at "
                  "full draw the cut last tooth lets go (push it home by hand). Turning the drive gear backward does "
                  "nothing (sprag #1 freewheels, the backstop holds the big gear). Never put a hand in front of the carriage.",
             parts=[]),
        dict(stage=140, title="Rail onto the base: shaft, end block, strut",
             text="Slide the main shaft's spigot into the launch sleeve bore from the motor side, hex through the drive ring, "
                  "and push the hex end into the coupler socket. Stand the end block on the deck so the sleeve end enters its "
                  "bushing; 4 x M3 x 10 down through the foot into the deck inserts. Push the end cap onto the spigot end "
                  "outside the block, M3 x 6 onto the flat. Swing the rail to its angle and fit the strut: pad on the left "
                  f"rail wall (2 x M3 x 20 into the pilots), lower plate on the end block (2 x M3 x 16). The rail now sits at "
                  f"{n['pitch']:g} deg.",
             parts=["drum_shaft", "launch_end_block", "drum_magnet_cap", "launch_strut"]),
        dict(stage=150, title="Thread the line",
             text="Wind up to 20 m of 1 mm Dyneema on the spool by hand through the cover window (or run the wiper BACKWARD "
                  "slowly with the line held taut). Lead the end over the rotor rim, out through the eye, round the turn "
                  "pulley, back under the rail, round the BACK of the bottom pulley, up and OVER the top pulley, forward "
                  "along the rail and through the pusher hole. Thread it through the two holes in the dart's tail face and "
                  "tie it to itself behind the tail (bowline and stopper). Never fire without the tether (D11).",
             parts=["launch_line_p"] + [f"launch_line_a{k}" for k in range(LN.N_A)] + ["launch_dart"]),
        dict(stage=160, title="Electronics bay and wiring",
             text="Battery unplugged before any wire moves. ESP32-S3 DevKitC-1 in its cradle (clamp, 2 x M3 x 8), BTS7960 on "
                  "its standoffs, perfboard with the dividers, fuse. Wire: BTS7960 RPWM GPIO4 (FORWARD: cock and fire), "
                  "LPWM GPIO5 (BACKWARD: reel), R_EN GPIO6, L_EN GPIO7, IS to GPIO1 (1 k / 680 R), VBAT GPIO2 (100 k / 22 k); "
                  "SW_HOME GPIO21, SW_SEATED GPIO41, SW_INDEX GPIO40 (contacts to GND, internal pull-ups). Wiper red to "
                  "M+, black to M-; never wire the wiper's park switch. Lid on (4 x M3).",
             parts=["frame_ebay", "frame_ebay_lid", "frame_ebay_esp_clamp", "frame_pcb_esp32", "frame_pcb_bts7960",
                    "frame_perfboard", "frame_fuse_20a"]),
        dict(stage=999, title="Springs (test stage 5)",
             text="Only at the test stage, carriage on its stop, nobody in front: hook each spring on its anchor pin (8 mm "
                  "rod through post and strap) and on the yoke peg. Safety glasses; nobody beside the rail while cocked; "
                  "check both hooks before each session.",
             parts=["launch_anchor_pin_l", "launch_anchor_pin_r", "launch_spring_l_hook_a", "launch_spring_r_hook_a",
                    "launch_spring_l_hook_c", "launch_spring_r_hook_c"] + pull),
    ]
