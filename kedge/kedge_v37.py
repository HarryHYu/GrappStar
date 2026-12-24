"""
KEDGE dart v37 generator (build123d).  Run: STEP=0 KV=v37 python3 kedge_v37.py out37   (KOV='{json}' overrides a parameter, KOV_FIT a
fit; STEP=0 skips STEP; EDGES_FIX=off builds without the edge chamfers). v37 = v36's layout with the builder's PLA fit-test fixes and the
review rounds (V37_PROGRESS.md); every clearance comes from the FIT table below.
- STRUCTURE: one PPA-CF FRAME carries every load: two flat side RAILS (2.0 thick above z -10, |y| 11.15..13.15; 1.5 below) from the
  front block to the tail blocks; the FRONT BLOCK holds the leg N20 (its holder screws up from below), the leg hinge and its stops,
  the deploy N20 cradle with the inner coupler journals, and two LOBES with the deploy stops (a keel HORN on each arm head) and the
  fold stops; each pod's axle is held on BOTH sides of the arm head (rail journal inside, a bolt-on PPA-CF CAP outside), so the deploy
  N20 stub only drives it. Cells in keel saddles under TPU clamps, boards on two decks. The tow line is tied round a printed bar in
  the frame's TIE BLOCK at the tail, threaded from outside through a window in the tail cover (round 3); the tail cover (pusher face)
  carries no tow and is held by two M3 x 8 into the tail blocks.
- HARDWARE (the builder's wish): only M3 x 8 screws, M3 x 4 x 5 brass inserts, two M3 nuts and paperclips.
- CASE: two PETG covers (top, belly) slide on from the tail along the rails' hook lips (captured, free); the tail cover closes them.
  TPU nose with the camera window snaps onto the frame's seat; a finger on each screwed-on pod cap keeps the leg's coupler in (round 9).
- SLIM: the body between the pods is 26.3 wide (rails), the pods sit at |y| 23, folded width about 65; 160 long.
Frame (mm): X along the hull, nose tip x=0, tail +X.  Y across (+Y = left), Z up.  Dart lying flat => ground z=-R_OUT.
Moving parts are built in their own LOCAL frame (pivot at origin, hinge axis = Y): world = T(pos) * RotY(sgn * deg) * local.
"""
import json, math, os, sys, time
import numpy as np
from build123d import *
import build123d as _bd
import trimesh
import manifold3d as m3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from round11 import shapes as R11              # round 11: battery seat and soft bridge, soft rings, key for the ON plug, camera dummy (the same shapes as the small test plate)
from round11 import marks as MK            # small sunk marks on parts that look alike

OUT = sys.argv[1] if len(sys.argv) > 1 else "out36"
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
DO_STEP = os.environ.get("STEP", "1") != "0"

# ------------------------------------------------------------------ parameters (measured values marked M)
P = dict(
    R_OUT=21.0, R_BAY=19.5, WALL=1.5, L_HULL=160.0, END_T=4.0,
    NOSE_L=20.0, NOSE_R0=11.0,
    # camera  M: 13.99 w x 14.59 h, 18.34 lens front to connector back
    CAM_W=13.99, CAM_H=14.59, CAM_D=18.34, CAM_LENS_D=8.0, CAM_LENS=2.7, CAM_HOLE=9.8, NOSE_LIP=1.2, CAM_Z=-2.4,
    # worm N20  M: worm box 9.94 (along the output shaft, y) x 11.93, 33.04 long box+motor, shaft 29.97 tip to tip. Round 6 (22 Dec, from
    # the builder's photos m44 to m51 and the maker's drawing; v36 and v37 to round 5 had the can turned 90 deg and the shaft 2 mm off): the box is
    # 18 long and its shaft sits 4.0 from the END (N20_SH), not in the middle of a 12 mm box; the can behind it is Ø12 round with flats at
    # y +-5 (12 across x, 10 along the shaft); behind the can a Ø4 x 1 bump and two solder tabs at x +-3.65; a Ø4 x 0.5 shoulder at each stub
    N20_L=33.04, N20_SH=4.0, N20_GB=18.0, N20_BOXW=9.94, N20_BOXH=11.93, N20_CAN_D=12.0, N20_CAN_W=10.0, N20_BUMP=(4.0, 1.0), N20_TAB=3.65,
    N20_SHLD=(4.0, 0.5), N20_TIP=29.97 / 2, SHAFT_D=3.0,
    # righting leg (v35 mechanism; the pad moves to the tail end, x 153.6..159.4)
    LEG_X=33.0, LEG_Z=14.5, LEG_DEG=178.0, LEG_REST_DEG=1.5, LEG_STUB=9.5,   # v37 round 3: stubs 9.5 (v37 10.8): the leg coupler's socket is blind now (its outer end is solid for the pull hole); 9.5 leaves the leg cheek 1.3 outside its stub slot (10.0 left 0.8)
    LEG_CH=(9.0, 24.0, 2.0, 11.6),               # round 6: one channel 2.0 deep across the whole bridge over the deploy lid (v36: 2.7 deep, +-7, for the lid's hump)
    LEG_W=8.5, LEG_W_TIP=6.6, LEG_FLARE=14.0, LEG_U0=0.8, LEG_U1=3.4, LEG_UX=78.0,
    LEG_RB=10.2, LEG_CHEEK_R=5.6, CH_Y0=7.8, CH_Y1=11.2, PK_Y0=7.6, PK_Y1=11.4,
    LEG_CPL_D=6.0, LEG_GRV_D=6.59, LEG_FNG=(6.0, 0.30, 16.2), PAD_X0=153.6, PAD_X1=157.95, PAD_DEG=62.0, PAD_T=2.0,
    # drill pods (v35 layout; pods recessed: axis |y| 23)
    DRILL_X=50.0, DRILL_PIV_Z=11.0, DRILL_PIV_Y=23.0, DEPLOY_DEG=49.75, DEPLOY_TARGET=50.0, HORN_GAP=0.15, HEAD_IN=13.45,
    CPL_D=9.0, CPL_END_D=8.0, STUB_TRIM=29.97 / 2,   # coupler Ø9 (torque: stub socket to the arm head), Ø8 end in the cap; N20 stubs NOT trimmed
    # stops: keel HORN on the arm head (deploy stop) and a FOLD LUG; angles in the pod's local x-z frame measured from +x (CCW, z up)
    HORN_RAY=233.0, HORN_R=18.5, HORN_Y1=18.8, HORN_XA=8.0, FLUG_R=9.6, FLUG_A=(118.0, 150.0),
    # drill motor  M: gearbox 11.95, 24.27 face to back, shaft 2.84 x 56.03
    MOTOR_W=12.0, MOTOR_H=10.0, MOTOR_L=24.27, DSHAFT_L=56.03, DSHAFT_D=2.84,
    SLEEVE_BORE=16.3, SLEEVE_WALL=1.8, MOTOR_GB_L=9.0,
    FLIGHT_D=13.0, D_LONGER=4.0, D_PITCH=12.0, D_CORE0=9.6, D_CORE1=6.0, D_TAPER=14.0, D_TAPER_F=14.0, D_TIP_R=0.3, D_TIP_FLIGHT_H=1.2, D_FLIGHT_GAP=1.2,   # 20 Dec 2026 (the builder): SHARP point (Ø0.6); the full thread now runs down to where the point starts (D_TAPER_F 22 -> 14) and on down the point to 1.2 from the tip, 1.2 high there: getting the tip into the dirt is the hard part, once the first turn bites the screw pulls the pod in (replaces the v36 blunt dome r 2.6)
    D_LOAD_DEG=45.0, D_LEAD_DEG=30.0, D_LAND=0.6, D_SPINE_BORE=3.1, D_SPINE_WALL=0.8, D_NECK=9.0,   # v37 round 3: spine bore Ø3.1, a clearance bore (v37 Ø2.6 self-tapped the shaft's thread)
    NUT_AF=5.5, NUT_T=2.4, NUT_N=1, NUT_FLOAT=1.2, JAM_BORE=5.0, DTERM=1.2, POST_GAP=0.15, TAB_ROOM=0.9,   # v37 round 3: ONE M3 nut on the shaft drives a hex pocket with 1.2 of float each way, a brass insert screwed on behind it jams it (no buying: the builder has 2 nuts); round 4 (review N4): the motor 0.15 off its post (0.4 let it rattle about 1 mm with the hub's roof)
    # body
    WAIST=13.15, RAIL_T=2.0, RAIL_T_LO=1.5, Z_RS=-10.0, X_FB=44.0, X_TB=152.0, X_TP=156.0, X_TC=65.0, KEEL_Z=-19.6, KEEL_W=3.15, COVER_T=1.2,
    # rails 2.0 thick above z -10 (inner face |y| 11.15; local 1.5 pockets at the BNO085 and the BMS), 1.5 below (the cells leave no more room
    # for the belly hooks). Lips (|y| from, |z| range) and hooks (stem |y| y0..y1, toe to y2, toe |z| z0..z1): every member 1.2, 1.5 under the lip
    # v37: lips and hooks are derived from the FIT table below (see hook_set); these are the lips' |z| (bottom, top)
    LIP_T_Z=(14.7, 15.9), LIP_B_Z=(14.5, 15.7), HOOK_ENGAGE=1.5, HOOK_T_THK=1.2,
    X_FL=25.5,                                  # the smooth far-rest flute (nose + front block) runs to x 25.5; exact leg sweeps behind it
    CAP_Y=(26.3, 29.3), INS_D=4.0, INS_L=6.0, INS_OD=4.2, INS_LEN=5.0, SCREW_CLR=3.4,   # M3 x 4 x 5 heat-set inserts as base designs them (base/cad/lib/fits.py): hole Ø4.0, 5 long + 1 melt room = 6 deep
    # power and boards (M)
    CELL_D=18.66, CELL_L=36.87, CELL_Z=-9.0,     # v37: cells and decks 0.2 up (keel 1.2 under the cells)
    CONTACT=2.4, MIDPLATE=0.3,
    LOCK_WIRE_D=1.0,                            # v37 round 2: the drill auger's lock wire (steel, a straightened paperclip)
    TIE_Z=-3.0, TIE_Y=0.0, TIE_R=4.4, TIE_BORE=3.0, TIE_W=8.0, TIE_MOUTH_R=1.2, TIE_WIN=(11.0, -4.6, -1.4), TIE_KNOT_Y=1.5,   # v37 round 4: the line runs round a HORIZONTAL U tunnel (centreline r 4.4, bore 3.0: room for the threader's tail and the taped line) round a printed post (Ø5.8) in the frame's tie block (|y| 8.0: 0.9 of wall outside the mouths' r 1.2 bells), its two mouths in the frame's aft face at y +-4.4; the tail cover's window (width, z0, z1) inside the pusher's Ø14 hole; the knot sits where the line pulls it (into base's yoke line bore, y about 1.5)
    CAP_D=8.0, CAP_L=12.0, BALLAST_G=14.6, BAL_RHO=9.0,
    RHO=dict(PPA=1.20, PETG=1.27, TPU=1.21, PLA=1.24),
)
P.update(LAYOUT="frame_v36", POD_DIR=1, VERSION="v37", ROUND=11)
# ---- v37 FIT TABLE: every joint takes its clearance from here (the builder's wish). Values from the
# fit coupon (fit_coupon_v37.stl): print it first, pick the clearance that slides / turns / presses right, set it here, regenerate.
FIT = dict(
    slide=0.30,    # per side, sliding parts: covers' hooks on the rail lips, trays on their ledges, tail cover, holder in its well (v36 0.15 to 0.2)
    run=0.40,      # on the diameter, pins that turn in bores: deploy couplers in the journals and the cap, leg couplers in the knuckle wall and plug
    key=0.20,      # on the diameter, D-flat drives that slide on by hand: arm head on the coupler, leg cheek on the leg coupler (flat gap half of it)
    press=0.05,    # on the diameter, press fits that hold without glue: coupler socket on the N20 stub, contacts
    pocket=0.30,   # per side, motors in their pockets: leg N20 in the holder, deploy worm box in the cradle
    box=0.20,      # per side, the leg N20's worm box in the knuckle (the knuckle's back wall is 1.2 between it and the leg's sweep)
    stop=0.15,     # hard stops (the swept arm, grown by this)
    snap=0.60,     # how deep the TPU nose's bead sits in the spigot's groove (= the nose's stretch going on); round 9: 0.45 -> 0.60 (the builder: a real print is never perfect)
    wire=0.15,     # radial play each side of the drill's lock wire in its ring channel (v37 round 3: 0.15, more than the hub's 0.2 radial play on the bushing over two sides, so a side load lands on the bushing, not the wire)
    jst=0.20,      # round 8: over the JST-XH headers' real size: they go in by hand (the pocket carries the plug's push, the tail cover's lip its pull)
    snug=0.03,     # round 4 (review N2): the leg coupler's socket on the leg N20's stub: the D flat's gap (the round part +0.10 on the diameter); slides on, no turning play, pulls off
    # ---- next round: the fits that the first test print measures (type the measured values in here, checks/fits_from_test.py does the sum)
    leg_hex=0.06,    # per side, the leg's six sided holes over the flats of the small pin (5.50 across). Too tight: + half of what you had to take off across the flats. The leg wobbles: - 0.02
    cover_side=0.15, # per side, the long covers between the walls of the body (26.00 wide at 0.15). Too tight: + half of (cover width - gap in the body + 0.2). Rattles sideways: 0.10
    cover_over=0.10, # the covers over the body, up and down. Leave it: the hooks give 0.3 already. Never over 0.15 (the body would lose the flat strip it stands on when printed)
    deck1_side=0.20, # per side, the wide tray between the walls (21.90 wide at 0.20). Too tight: + half of what is missing. Never over 0.25 (it hangs under lips of 0.75)
    camera=0.20,     # per side, the camera in its square hole. Too tight: 0.30. Falls out: 0.10
    drill_can=0.20,  # per side, the drill motor in the arm's tube. Too tight: 0.30. Rattles: 0.15
)
FIT.update(json.loads(os.environ.get("KOV_FIT", "{}")))                                  # (v37 round 2: KOV_FIT used to land in P, not in FIT)
P["FIT"] = FIT
P["HORN_GAP"] = FIT["stop"]
P.update(json.loads(os.environ.get("KOV", "{}")))
P["KICK_DEG"] = P["LEG_DEG"]
R, RB, W = P["R_OUT"], P["R_BAY"], P["WALL"]
HUB_D = P["SLEEVE_BORE"] + 2 * P["SLEEVE_WALL"]
HUB_FRAME = 18.7                                           # the drill's thick end that the FRAME makes room for (as printed in plastic): the case does not change with the thicker sleeve
POD_OFF = P["POD_OFF"] = round((HUB_D - HUB_FRAME) / 2, 3)   # 24 Dec 2026, stronger socket (round11/socket): the drill's axis sits this much further OUT and UP on its arm, so the thicker sleeve stays as far from the rail and from the launcher as the thin one
HUB_M, HUB_MX = HUB_D - 0.8, 12.4                                # the sleeve's first 3.7 mm at its open end stay 0.4 thinner (a 45 deg step after them): the motor's leads leave the rail right beside it and must not rub on the turning drill (check37: 0.11 without this)
TONGUE = dict(reach=34.6, gap=0.2, half=5.07, ease=0.1, ease_from=27.0, h=5.0); P["TONGUE"] = TONGUE   # two tongues of the arm's neck run on beside the gearbox's flat sides, in the plane of the pull
GROUND = -R
assert FIT["cover_over"] <= 0.15 and FIT["deck1_side"] <= 0.25, "see the FIT table"
L = P["L_HULL"]
WY = P["WAIST"]; RYT = WY - P["RAIL_T"]; RY = WY - P["RAIL_T_LO"]   # rail outer |y|, inner of the 2.0 rail (above z -10), inner of the 1.5 rail
Z_RS = P["Z_RS"]
def hook_set(rail_in, lip_z, g=FIT["slide"], E=P["HOOK_ENGAGE"], t=P["HOOK_T_THK"]):
    """v37: a rail lip and the cover hook under it from the fit table: lip (tip |y|, |z| bottom, top); hook (stem |y| in, out, toe tip,
    toe |z| bottom, top). Gaps = FIT slide everywhere; toe under the lip by HOOK_ENGAGE; stem, toe, lip 1.2 thick"""
    toe_tip = rail_in - g; lip_tip = toe_tip - E; stem_out = lip_tip - g; stem_in = stem_out - t
    z0, z1 = lip_z; tz1 = z0 - g; tz0 = tz1 - t
    return (round(lip_tip, 3), z0, z1), (round(stem_in, 3), round(stem_out, 3), round(toe_tip, 3), round(tz0, 3), round(tz1, 3))
P["LIP_T"], P["HOOK_T"] = hook_set(RYT, P["LIP_T_Z"])
P["LIP_B"], P["HOOK_B"] = hook_set(RY, P["LIP_B_Z"])
X_FB, X_TB, X_TP, X_TC = P["X_FB"], P["X_TB"], P["X_TP"], P["X_TC"]
KZ = P["KEEL_Z"]
X_NOSE = P["NOSE_L"]
LX, LZ = P["LEG_X"], P["LEG_Z"]
DX, DZ = P["DRILL_X"], P["DRILL_PIV_Z"]
X_LCR = (LX - 5.0 - FIT["pocket"] - 1.2, LX + 5.0 + FIT["pocket"] + 1.2)      # v37: leg N20 holder, walls 1.2 round a FIT pocket
N20_RX, N20_RY = P["N20_CAN_D"] / 2, P["N20_BOXW"] / 2                          # half sizes: across the shaft (x), along it (y)
X_DPK = (DX - N20_RX - FIT["pocket"], DX + N20_RX + FIT["pocket"])            # round 6: the deploy N20's pocket (12 wide in x, not 10)
X_DCR = (X_DPK[0] - 1.2, X_DPK[1] + 1.2)                                       # its cradle: the rear wall is the front contact bulkhead
X_FILL = 43.5                                                                  # the solid front block's aft end (v37: the old cradle's front)
X_D1B = (56.6, 58.6)                                                           # front contact bulkhead (unchanged)
X_SEAT = X_D1B[1] + P["CONTACT"]                                               # round 11: the cells sit against a HARD SEAT at the nose end (before, only the front spring pressed them to the rear plate: every landing threw them off it)
X_C1 = (X_SEAT, X_SEAT + P["CELL_L"])
X_MID = (X_C1[1], X_C1[1] + P["MIDPLATE"])
X_C2 = (X_MID[1], X_MID[1] + P["CELL_L"])
X_D2 = (137.24, 139.24)                                                        # the rear wall, where it was; round 11: 2.2 behind the last button, room for the soft bridge that pushes the rear plate after the cells
assert abs(X_D2[0] + 0.8 - X_C2[1] - R11.REAR_ROOM) < 1e-6
X_END = L - P["END_T"]
DECK1, DECK2 = 1.6, 9.2                     # board deck top surfaces (v37: +0.2 with the cells; round 3: deck 2 0.1 up, so deck 1 pushed up 0.3 by
                                            # its clamps leaves the VTX 0.09 and the BNO085 0.13 under deck 2 and its 1.2 ledges: no thin relief)
P.update(L=L, X_D1B=X_D1B, X_C1=X_C1, X_MID=X_MID, X_C2=X_C2, X_D2=X_D2, X_LCR=X_LCR, X_DCR=X_DCR)

# ------------------------------------------------------------------ helpers (v35)
def bx(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def cylx(d, l, x0, y=0, z=0):
    return Pos(x0 + l / 2, y, z) * Cylinder(d / 2, l, rotation=(0, 90, 0))

def cyly(d, l, y0, x=0, z=0):
    return Pos(x, y0 + l / 2, z) * Cylinder(d / 2, l, rotation=(90, 0, 0))

def cylz(d, l, z0, x=0, y=0):
    return Pos(x, y, z0 + l / 2) * Cylinder(d / 2, l)

def tear_y(d, l, y0, x=0, z=0):
    r = d / 2; a = r / math.sqrt(2)
    sk = Circle(r) + Polygon((-a, a), (a, a), (0, r * math.sqrt(2)), align=None)
    s = extrude(Plane.XZ * sk, amount=l)
    return Pos(x, y0 + l, z) * s

def tear_x(d, l, x0, y=0, z=0):
    r = d / 2; a = r / math.sqrt(2)
    sk = Circle(r) + Polygon((-a, a), (a, a), (0, r * math.sqrt(2)), align=None)
    s = extrude(Plane.YZ * sk, amount=l)
    return Pos(x0, y, z) * s

def rrect_x(w, h, l, x0, y=0, z=0, r=2.5):
    s = extrude(Plane.YZ * RectangleRounded(w, h, r), amount=l)
    return Pos(x0, y, z) * s

def safe_fillet(solid, edges, r, tag):
    try:
        out = fillet(edges, r)
        if out.is_valid:
            return out
    except Exception as e:
        print("  fillet skipped:", tag, str(e)[:60])
    return solid

def safe_chamfer(solid, edges, d, tag):
    try:
        out = chamfer(edges, d)
        if out.is_valid:
            return out
    except Exception as e:
        print("  chamfer skipped:", tag, str(e)[:60])
    return solid

def chord_half(z, rr=RB):
    return math.sqrt(max(rr * rr - z * z, 0.0))

def arc_hull_segs(circles):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    from shapely.geometry.polygon import orient
    g = orient(unary_union([Point(x, z).buffer(max(r, 1e-3), 256) for x, z, r in circles]).convex_hull, 1.0)
    seq = []
    for v in list(g.exterior.coords)[:-1]:
        i = min(range(len(circles)), key=lambda k: abs(math.hypot(v[0] - circles[k][0], v[1] - circles[k][1]) - circles[k][2]))
        if not seq or seq[-1] != i: seq.append(i)
    while len(seq) > 1 and seq[0] == seq[-1]: seq.pop()
    n = len(seq); tang = []
    for k in range(n):
        (x1, z1, r1), (x2, z2, r2) = circles[seq[k]], circles[seq[(k + 1) % n]]
        D = math.hypot(x2 - x1, z2 - z1); ph = math.atan2(z2 - z1, x2 - x1)
        th = ph - math.acos(max(-1.0, min(1.0, (r1 - r2) / D)))
        tang.append(((x1 + r1 * math.cos(th), z1 + r1 * math.sin(th)), (x2 + r2 * math.cos(th), z2 + r2 * math.sin(th)), th))
    segs = []
    for k in range(n):
        c = circles[seq[k]]; a0 = tang[k - 1][2]; a1 = tang[k][2]
        while a1 < a0: a1 += 2 * math.pi
        if c[2] > 1e-6 and a1 - a0 > 1e-4: segs.append(("arc", c, a0, a1))
        segs.append(("line", tang[k][0], tang[k][1]))
    return segs

def arc_prism(circles, y0, y1):
    edges = []
    for sg in arc_hull_segs(circles):
        if sg[0] == "line":
            p, q = sg[1], sg[2]
            if math.hypot(q[0] - p[0], q[1] - p[1]) > 1e-4: edges.append(Edge.make_line((p[0], y0, p[1]), (q[0], y0, q[1])))
        else:
            (cx, cz, r), a0, a1 = sg[1], sg[2], sg[3]
            pt = lambda a: (cx + r * math.cos(a), y0, cz + r * math.sin(a))
            edges.append(Edge.make_three_point_arc(pt(a0), pt((a0 + a1) / 2), pt(a1)))
    return extrude(Face(Wire(edges)), amount=y1 - y0, dir=(0, 1, 0))

def yfillet(sol, ys, r, tag, zmin=-99.0):
    ed = [e for e in sol.edges() if any(abs(e.position_at(t).Y - yy) < 1e-3 for yy in ys for t in (0.0, 0.5, 1.0)) and
          all(abs(e.position_at(t).Y - e.position_at(0.0).Y) < 1e-3 for t in (0.5, 1.0)) and e.center().Z > zmin]
    for rr in (r, r * 0.75, r * 0.5):
        try:
            out = fillet(ed, rr)
            if out.is_valid:
                return out
        except Exception:
            pass
    print("  fillet skipped:", tag)
    return sol

def xfillet(sol, xs, r, tag):
    ed = [e for e in sol.edges() if all(abs(e.position_at(t).X - xx) < 1e-3 for t in (0.0, 0.5, 1.0) for xx in [e.position_at(0.0).X]) and
          any(abs(e.position_at(0.0).X - xx) < 1e-3 for xx in xs)]
    return safe_fillet(sol, ed, r, tag)

parts = []
FIX = {}

def mesh_of(solid, tol=0.02):
    """tessellate; if the mesh is not closed, retry with other tolerances and vertex merges (OCC can leave hairline gaps on complex booleans)"""
    tmp = os.path.join(OUT, "_tmp.stl")
    best = None
    for t_, dg in ((tol, 4), (tol, 3), (0.05, 4), (0.05, 3), (0.012, 4), (0.03, 4), (0.03, 3), (0.08, 3)):
        export_stl(solid, tmp, tolerance=t_, angular_tolerance=0.15)
        raw = trimesh.load(tmp, process=True)
        for h_ in (1e-6, 0.0):                                # (round 6: dropping needle triangles can open a seam: then only the zero-area ones go)
            m = raw.copy(); m.update_faces(m.nondegenerate_faces(height=h_)); m.merge_vertices(digits_vertex=dg); m.remove_unreferenced_vertices()
            if m.is_watertight: break
        if m.is_watertight:
            try:
                M_ = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
                if M_.status() == m3.Error.NoError:
                    if (t_, dg) != (tol, 4): print("    mesh closed with tol %g, digits %d" % (t_, dg))
                    return m
            except Exception:
                pass
        best = best or m
    print("    WARNING mesh not closed")
    return best

def _extra(sgn, joint, mass_g, material, explode, print_dir):
    e = {}
    if sgn is not None: e["sgn"] = sgn
    if joint is not None: e["joint"] = joint
    if mass_g is not None: e["mass_g"] = mass_g
    if material is not None: e["material"] = material
    if explode is not None: e["explode"] = [float(v) for v in explode]
    if print_dir is not None: e["print_dir"] = print_dir
    return e

# v37 round 2 (the builder: no sharp edges): every edge the edge scan (edges37.py) found on the folded dart's OUTER SHAPE, listed per part in
# edges_fix37.json (its own frame), gets a 0.6 chamfer (0.4 / 0.25 where a side face is narrower) cut into the part's print mesh by
# edgefix37.py (exact mesh booleans: the kernel's own chamfer fails on most of these edges, which sit on faceted surfaces). The STEP
# keeps the CAD solid without them. EDGES_FIX=off builds without; refresh the list after a scan: merge_edges37.py OUT
_FXP = os.environ.get("EDGES_FIX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "edges_fix37.json"))
# round 4 (review N8): the acute outer edges that neither the kernel's chamfer (faceted CAD) nor edgefix37's mesh chamfer (a side face
# under 0.25 wide) can reach are rounded r 0.5 by a local opening of the print mesh (roundoff37.py), boxes 4.4 mm round these points
# (the review's list, both sides): the lobe tops over the leg coupler grooves, the cheek pockets' lips, the front block's aft ends where
# the horn's path cuts the skin, the flute's ends, the rail tops at the tail; then the lower lobes' aft corners, the frame's top beside
# the leg's groove at x 40 and the lobes' outer top corners (the scan's next three)
FILL_SPOTS = {"frame": [(42.0, 19.6, 2.6), (42.0, -19.6, 2.6)]}                                   # round 6: small steps where the lobe meets the skin, filled flush first (notches under 1.2)
ROUND_SPOTS = {"frame": [p for s_ in (1, -1) for p in ((36.25, s_ * 13.6, 16.05), (36.25, s_ * 16.8, 16.05), (38.0, s_ * 13.2, 16.5), (40.6, s_ * 13.2, 16.5),
                                                       (42.1, s_ * 20.3, 0.65), (42.1, s_ * 24.0, 0.65), (26.6, s_ * 6.5, 20.5), (152.2, s_ * 15.0, 14.3),
                                                       (41.7, s_ * 19.4, -7.0), (39.9, s_ * 5.9, 21.1), (42.2, s_ * 25.7, 16.8),
                                                       (41.7, s_ * 17.0, -5.8), (41.4, s_ * 18.9, -9.1),
                                                       (42.0, s_ * 19.6, 3.6), (31.0, s_ * 18.6, 11.4), (58.9, s_ * 12.8, 17.0))]}   # (round 6: the axle 1.5 higher moved the lobes' corners)
EDGE_FIX = json.load(open(_FXP))["parts"] if _FXP != "off" and os.path.exists(_FXP) else {}
EDGE_LOG = {}

def add(name, solid, group, color, pos=(0, 0, 0), axis=None, deg=(0, 0), note="", printable=True, parent=None,
        orient=None, step=True, tol=0.02, sgn=None, joint=None, mass_g=None, material=None, explode=None, print_dir=None, flex=None):
    ex = _extra(sgn, joint, mass_g, material, explode, print_dir)
    if flex: ex["flex"] = flex                               # v37 round 3: a flexible part (a lead's free span) drawn as laid in the folded pose
    if isinstance(solid, trimesh.Trimesh):
        m = solid.copy()
        m.export(os.path.join(OUT, name + ".stl"))
        if step and printable and DO_STEP:
            from meshstep import mesh_to_solid
            export_step(mesh_to_solid(m), os.path.join(OUT, name + ".step"))
        np.savez_compressed(os.path.join(OUT, name + ".npz"), v=m.vertices, f=m.faces)
        e3 = m.bounding_box.extents
        parts.append(dict(name=name, file=name + ".stl", group=group, color=color, pos=[float(v) for v in pos], axis=axis,
                          deg=list(deg), note=note, parent=parent, printable=printable, orient=orient,
                          dims=[round(float(e), 1) for e in e3], volume_cm3=round(float(m.volume) / 1000, 2),
                          watertight=bool(m.is_watertight), nsolids=len(m.split(only_watertight=False)), **ex))
        FIX[name] = m
        print(f"{name:20s} {np.round(e3,1)} vol {m.volume/1000:6.2f} cm3 wt={m.is_watertight} bodies={len(m.split(only_watertight=False))} (mesh) t={time.time()-T0:.0f}s", flush=True)
        return
    if isinstance(solid, (list, tuple)):
        solid = Compound(children=list(solid))

    if hasattr(solid, "solids") and len(solid.solids()) > 1 and printable:
        print(f"  WARNING {name}: {len(solid.solids())} separate solids")
        for so in solid.solids():
            bb = so.bounding_box(); print(f"     vol {so.volume:9.2f}  x {bb.min.X:6.1f}..{bb.max.X:6.1f} y {bb.min.Y:6.1f}..{bb.max.Y:6.1f} z {bb.min.Z:6.1f}..{bb.max.Z:6.1f}")
    m = mesh_of(solid, tol)
    if not m.is_watertight:
        try:
            s2 = solid.clean().fix()
            m2 = mesh_of(s2, tol)
            if m2.is_watertight:
                solid, m = s2, m2; print("    closed after clean/fix")
        except Exception as e:
            print("    clean/fix failed", str(e)[:60])
    if not m.is_watertight:
        m.export(os.path.join(OUT, "_open_" + name + ".stl"))                          # kept for diagnosis (holes.py)
        trimesh.repair.fill_holes(m); trimesh.repair.fix_normals(m)
    if not m.is_watertight:
        tp2 = os.path.join(OUT, "_tmp2.stl"); m.export(tp2); m3_ = trimesh.load(tp2, process=True); os.remove(tp2)
        m3_.merge_vertices(digits_vertex=3); m3_.update_faces(m3_.nondegenerate_faces(height=1e-6)); m3_.remove_unreferenced_vertices()
        if m3_.is_watertight:
            m = m3_; print("    closed by a 1 um vertex merge")
    if printable and name in EDGE_FIX:                                                  # v37 round 2: 0.6 chamfers on the outer edges
        import edgefix37
        m, rep_ = edgefix37.mesh_chamfer(m, EDGE_FIX[name]); EDGE_LOG[name] = rep_
        print("  edge chamfers %-14s %d edges, %.1f mm (0.6: %d, 0.4: %d, 0.25: %d), left %d, %.1f mm3 off%s" % (name, rep_["edges"], rep_["mm"], rep_["at_0p6"],
              rep_["at_0p4"], rep_["at_0p25"], rep_["skipped"], rep_["removed_mm3"], ("  REJECTED " + rep_["rejected"]) if rep_.get("rejected") else ""), flush=True)
    if printable and name in ROUND_SPOTS and os.environ.get("EDGES_FIX") != "off":       # round 4 (review N8): acute edges neither chamfer reaches
        import roundoff37
        m, rr_ = roundoff37.round_spots(m, ROUND_SPOTS[name], r=0.5, half=2.2, h=0.05, fill=FILL_SPOTS.get(name, ())); EDGE_LOG[name + "_roundoff"] = rr_
        print("  round-off %-17s %d spots (r %.1f opening), %.2f mm3 off, watertight %s" % (name, len(ROUND_SPOTS[name]), rr_["r"], rr_["removed_mm3"], m.is_watertight), flush=True)
    m.export(os.path.join(OUT, name + ".stl"))
    if step and printable and DO_STEP:
        export_step(solid, os.path.join(OUT, name + ".step"))
    np.savez_compressed(os.path.join(OUT, name + ".npz"), v=m.vertices, f=m.faces)
    e3 = m.bounding_box.extents
    parts.append(dict(name=name, file=name + ".stl", group=group, color=color, pos=[float(v) for v in pos], axis=axis,
                      deg=list(deg), note=note, parent=parent, printable=printable, orient=orient,
                      dims=[round(float(e), 1) for e in e3], volume_cm3=round(float(solid.volume) / 1000, 2),
                      watertight=bool(m.is_watertight), nsolids=len(solid.solids()) if hasattr(solid, "solids") else 1, **ex))
    FIX[name] = solid
    print(f"{name:20s} {np.round(e3,1)} vol {solid.volume/1000:6.2f} cm3 wt={m.is_watertight} solids={len(solid.solids())} t={time.time()-T0:.0f}s", flush=True)

def prism_xz(pts, y0, y1):
    face = Plane.XZ * Polygon(*[(x, z) for x, z in pts], align=None)
    sol = extrude(face, amount=y1 - y0)
    return Pos(0, y0 - sol.bounding_box().min.Y, 0) * sol

def poly_prism(g, y0, y1):
    gs = getattr(g, "geoms", [g]); out = None
    for p in gs:
        if p.area < 0.5: continue
        p = p.simplify(0.02)
        sol = prism_xz(list(p.exterior.coords)[:-1], y0, y1)
        for h in p.interiors:
            sol = sol - prism_xz(list(h.coords)[:-1], y0 - 1, y1 + 1)
        out = sol if out is None else out + sol
    return out

def prism_xy(pts, z0, z1):
    """polygon in (x, y), extruded along z from z0 to z1"""
    sol = extrude(Plane.XY.offset(z0) * Polygon(*pts, align=None), amount=z1 - z0)
    return Pos(0, 0, z0 - sol.bounding_box().min.Z) * sol      # (corners given clockwise: extrude goes the other way)

def prism_yz(pts, x0, x1):
    face = Plane.YZ * Polygon(*pts, align=None)
    sol = extrude(face, amount=x1 - x0)
    return Pos(x0 - sol.bounding_box().min.X, 0, 0) * sol

def prism_xz(pts, y0, y1):
    """polygon in (x, z), extruded along y from y0 to y1"""
    face = Plane.XZ * Polygon(*pts, align=None)
    sol = extrude(face, amount=y1 - y0)
    return Pos(0, y0 - sol.bounding_box().min.Y, 0) * sol

NOSE_K = (R - P["NOSE_R0"]) / P["NOSE_L"]
# v37 round 3 (review B2): the drill leads leave each rail by a stadium slot x 60.6..63.2, z 14.0..15.4 (two leads side by side), aft of
# the arm head's sweep (r 10.64 from the pivot; the slot is 11.5+ out) with 1.66..2.6 to the folded hub (v37's z 12 holes: 0.53 to the arm
# shoulder, 0.77 to the hub); a gap in the lid ledge and a notch in the lid's edge let them up from deck 2; the service slack stays inside
LEAD_SLOT = (60.45, 61.45, 13.5, 15.9)   # (round 6: 0.4 up with the pods' axle, 0.2 forward) round 4 (review N3): a VERTICAL stadium 1.0 x 2.4, the two leads one above the other, ending 0.35
                                         # ahead of the top cover (round 3's ran 1.2 under it, a 0.14 sliver over it) with 1.2+ of rail over it;
                                         # 1.0 wide it GRIPS the Ø1.1 silicone leads, so the outside span keeps the length it is set to
def lead_bezier(a, ta, b, tb, k, n=41):
    """the drill leads' free span (round 4): a cubic from the slot's mouth a (leaving along ta) to the arm hole's exit b (arriving
    against tb, the hole's outward axis); handles k x the chord. Returns points and length"""
    a, ta, b, tb = (np.asarray(v, float) for v in (a, ta, b, tb)); ch = float(np.linalg.norm(b - a))
    c1, c2 = a + k * ch * ta, b + k * ch * tb
    t = np.linspace(0, 1, n)[:, None]
    pts = (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * b
    return pts, float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
def lead_k_for(a, ta, b, tb, L0):
    lo, hi = 0.0, 8.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lead_bezier(a, ta, b, tb, m)[1] < L0 else (lo, m)
    return (lo + hi) / 2
def flute_radial_trim(sd, r_of_x, x0=14.8, x1=20.3, n=8, grow=0.3):
    """v37: where the far-rest flute's vertical wall cuts a thin ring (the frame's nose seat, the nose's rear shell), the ring ended in
    a knife edge (the wall meets the ring's cone at 40 to 50 deg). This cutter makes that end radial instead: the strip between the
    wall (|y| = w) and the radial line through the wall's foot on the ring's inner surface (r_of_x), lofted along x"""
    ws = []
    for x in np.linspace(x0, x1, n):
        w = w_flute(x) + grow - 0.05; ri = r_of_x(x)
        zw = math.sqrt(max(ri * ri - w * w, 1.0)); k = 1.5
        pts = [(w, zw), (w * k, zw * k), (w, zw * k)]
        ws.append(Wire.make_polygon([Vector(x, sd * y, z) for y, z in pts], close=True))
    return Solid.make_loft(ws)

NOSE_GX = 18.9                                               # v37: x of the nose's snap bead / the spigot's groove
CAM_TUBE_X0 = 15.0                                           # round 3: the frame's camera tube starts at the seat (v37 9.5): its roof prints as 45 deg ridges
def nose_ri(x):
    return P["NOSE_R0"] - W * 1.12 + NOSE_K * x

def env42(x0, x1):
    return cylx(2 * R, x1 - x0, x0)

# ---- augers (trimesh + manifold), v33/v35 with a blunt end (v36)
from trimesh.creation import cylinder as tcyl
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
def tU(ms): return trimesh.boolean.union(ms, engine="manifold")
def tD(a, bs): return trimesh.boolean.difference([a] + list(bs), engine="manifold")
def tcylx(d, l, x0, y=0, z=0, n=96):
    c = tcyl(radius=d / 2, height=l, sections=n); c.apply_transform(RM(math.pi / 2, [0, 1, 0])); c.apply_transform(TM([x0 + l / 2, y, z])); return c
import manifold3d as m3
def m3_of(tm): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
def tm_of(man):
    me = man.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; t = np.asarray(me.tri_verts)
    mf, mt = np.asarray(me.merge_from_vert, np.int64), np.asarray(me.merge_to_vert, np.int64)
    if len(mf): rm = np.arange(len(v)); rm[mf] = mt; t = rm[t]
    m = trimesh.Trimesh(v, t, process=False); m.remove_unreferenced_vertices(); return m
def fillet_pts(p0, p1, p2, rad, n=12):
    p0, p1, p2 = (np.array(q, float) for q in (p0, p1, p2))
    u = (p0 - p1) / np.linalg.norm(p0 - p1); v = (p2 - p1) / np.linalg.norm(p2 - p1)
    a = math.acos(max(-1.0, min(1.0, float(u @ v)))) / 2
    if a > math.pi / 2 - 1e-3: return [tuple(p1)]
    t = rad / math.tan(a); t1, t2 = p1 + u * t, p1 + v * t
    b = (u + v) / np.linalg.norm(u + v); c = p1 + b * rad / math.sin(a)
    a1, a2 = math.atan2(*(t1 - c)[::-1]), math.atan2(*(t2 - c)[::-1])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    return [tuple(c + rad * np.array([math.cos(a1 + da * k / n), math.sin(a1 + da * k / n)])) for k in range(n + 1)]
def round_poly(pts, radii):
    out = []
    for i, p in enumerate(pts):
        if i in radii and 0 < i < len(pts) - 1: out += fillet_pts(pts[i - 1], p, pts[i + 1], radii[i])
        else: out.append(tuple(p))
    return out
def revolve(pts, segs=144):
    cs = m3.CrossSection([pts])
    if cs.area() < 0: cs = m3.CrossSection([pts[::-1]])
    return m3.Manifold.revolve(cs, segs)
def buttress_flight(z0, z1, pitch, r_body, r_out, load_deg=45.0, lead_deg=30.0, land=0.6, lefthand=False, steps_per_turn=128, embed=0.4, fade=0.25, nroot=6):
    turns = (z1 - z0) / pitch; n = max(8, int(turns * steps_per_turn))
    tl, tc = math.tan(math.radians(load_deg)), math.tan(math.radians(lead_deg)); rings = []
    for i in range(n + 1):
        t = i / n; th = 2 * math.pi * turns * t * (-1 if lefthand else 1); zc = z0 + (z1 - z0) * t
        rc = r_body(zc) - embed; f = min(1.0, turns * t / fade, turns * (1 - t) / fade)
        ro = rc + 0.3 + max(0.0, r_out(zc) - rc - 0.3) * f; d = ro - rc
        za, zb = zc - land / 2 - d * tl, zc + land / 2 + d * tc
        ra, rb = min(r_body(za) - embed, ro - 0.25), min(r_body(zb) - embed, ro - 0.25)
        c, s_ = math.cos(th), math.sin(th)
        root = [(min(r_body(z_) - embed, ro - 0.25), z_) for z_ in np.linspace(zb, za, nroot + 2)[1:-1]]
        rings.append([(r * c, r * s_, z) for r, z in [(ra, za), (ro, zc - land / 2), (ro, zc + land / 2), (rb, zb)] + root])
    q = 4 + nroot; V = np.array([p for ring in rings for p in ring], float); F = []
    for i in range(n):
        a_, b_ = q * i, q * (i + 1)
        for k in range(q):
            k2 = (k + 1) % q; F += [[a_ + k, b_ + k, b_ + k2], [a_ + k, b_ + k2, a_ + k2]]
    e = q * n
    for k in range(1, q - 1): F += [[0, k + 1, k], [e, e + k, e + k + 1]]
    tm = trimesh.Trimesh(V, np.array(F), process=True); trimesh.repair.fix_winding(tm); trimesh.repair.fix_normals(tm)
    if tm.volume < 0: tm.invert()
    assert tm.is_watertight and tm.is_winding_consistent, "flight mesh not closed"
    return m3_of(tm)
Z2X = RM(math.pi / 2, [0, 1, 0])

# ================================================================== DRILL ARM + AUGER layout (local frame: pivot at origin, pod along +x)
HH = 12.8
Y_C = P["DRILL_PIV_Y"]
POD_FACE = P["HEAD_IN"]
HEAD_YL = (POD_FACE - Y_C, 3.0)
CORE_D = HUB_D
ASH_X0, ASH_X1 = 7.0, 8.5
S0 = ASH_X1 + 0.2
BW1 = ASH_X1 + 1.5
MB = BW1 + P["DTERM"]
GB0 = MB + P["MOTOR_L"] - P["MOTOR_GB_L"]
XS = MB + P["MOTOR_L"]
SHAFT_END = XS + P["DSHAFT_L"]
BUSH_X1 = GB0 - 0.3; BUSH_D = P["SLEEVE_BORE"] - FIT["run"]     # v37 round 3: the hub runs on the bushing with FIT run (0.2 a side; v37 0.25)
R_BORE = P["SLEEVE_BORE"] / 2
X_ROOF0 = XS + 0.3
HEX_R = (P["NUT_AF"] + 0.35) / math.sqrt(3)
# v37 round 3 (review B3): the auger is DRIVEN by one M3 nut on the motor's threaded shaft, sitting in a hex pocket NUT_FLOAT longer
# than it each way; a brass M3 x 4 x 5 insert (NOT heat-set: used as a jam nut) is screwed on behind it and tightened against it, so the
# nut cannot turn on the thread (the builder, 21 Dec: no buying, there are 2 nuts and 40 inserts). The insert (Ø4.2 over the knurl) floats in a
# Ø5.0 round bore past the hex (and may slide into the hex: it never touches the flats, 5.85 across). The spine bore is a Ø3.1 clearance
# bore (no thread cut in the PLA). Torque goes nut -> hex whatever the auger's axial position; push goes hub -> arm shoulder, pull goes
# hub -> lock wire -> bushing, never through the gearbox; the insert carries no torque to the auger, it only locks the nut.
NUT_LEN = P["NUT_N"] * P["NUT_T"]
JAM_L, JAM_D = P["INS_LEN"], P["INS_OD"]
X_NA = (X_ROOF0 + R_BORE - HEX_R, X_ROOF0 + R_BORE - HEX_R + NUT_LEN + 2 * P["NUT_FLOAT"] + 0.2)   # the hex (the nut's pocket)
X_NUT = (sum(X_NA) / 2 - NUT_LEN / 2, sum(X_NA) / 2 + NUT_LEN / 2)       # the nut as set (centred in the hex)
# which side of the nut the insert goes, per hand: drilling IN must push the nut INTO its insert. The right-hand auger's shaft turns
# clockwise seen from the motor's back, the soil holds the auger back, so the nut is urged anticlockwise (seen from the back) on the
# shaft's right-hand thread: toward the gearbox. Its insert goes on the gearbox side; the left-hand auger's (the mirror) on the tip side.
# Drilling OUT then relies on the jam's preload (calc37).
X_JAM_TIP = (X_NUT[1], X_NUT[1] + JAM_L)                                # left-hand auger: the insert on the tip side of the nut
# round 4 (review N7): the right drill's insert starts 2.5 from the gearbox face (not 1.37), so a short plain collar on the shaft
# cannot stop it: the right auger's nut sits RH_SHIFT further out and its hex runs RH_SHIFT longer (the float is kept both ways)
JAM_GB_MIN = 2.5
RH_SHIFT = max(0.0, JAM_GB_MIN - (X_NUT[0] - JAM_L - XS))
X_NUT_R = (X_NUT[0] + RH_SHIFT, X_NUT[1] + RH_SHIFT)                   # right-hand auger: its nut
X_JAM_GB = (X_NUT_R[0] - JAM_L, X_NUT_R[0])                             # right-hand auger: its insert on the gearbox side (in the roof cone / hex)
X_NA_R = (X_NA[0], X_NA[1] + RH_SHIFT)                                  # right-hand auger: its hex
X_JB = (X_NA[1], X_JAM_TIP[1] + P["NUT_FLOAT"] + 0.1)                   # the left auger's tip-side insert bore (Ø JAM_BORE), the same float
assert X_JAM_GB[0] - XS >= JAM_GB_MIN - 1e-6 and X_NUT_R[0] - P["NUT_FLOAT"] >= X_NA_R[0] and X_NUT_R[1] + P["NUT_FLOAT"] <= X_NA_R[1]
NUT_SET = X_NUT[0] - XS                                                # gearbox face to the nut's face (the nut gauge): left drill
NUT_SET_R = X_NUT_R[0] - XS                                            # right drill
R_FLAT = 7.9                                                           # the hub's roof is one 45 deg cone, 0.3 ahead of the gearbox face at this radius: the
                                                                       # gearbox's corners (r 7.81) have 0.39, still 0 with motor and hub pushed 0.2 apart each
assert P["JAM_BORE"] - JAM_D >= 0.6 and P["NUT_AF"] + 0.35 > JAM_D + 1.0
# v37 round 2, LOCK WIRE (the auger must not walk off its arm when the point bites and the screw pulls, or when the tow pulls a drill
# outward): a Ø1.0 steel wire lies in a ring channel made of a 0.45 groove round the arm's bushing and a 0.5 groove in the hub's bore,
# fed in through one tangential hole in the hub. The pull goes hub -> wire -> bushing -> arm, never through the motor's gearbox (an N20
# output shaft takes only a few N along its axis), and the hub still turns freely (the wire turns with it, sliding in the bushing's groove).
LW_D, LW_C, LW_CA = P["LOCK_WIRE_D"], FIT["wire"], 0.10            # radial play each side (FIT wire), axial play each side
LW_RB = 7.45                                                # bushing groove bottom (1.25 of wall left at the can's round sides; round 11: a fixed number, so the drill's file does not wait for the measured shaft. Tried 7.3 for a thicker hub: the wire's bite in the hub fell from 0.30 to 0.15, for 4 % less stress: no)
LW_RH = LW_RB + LW_D + 2 * LW_C                             # hub groove top (r 8.75: 0.6 of hub wall left over it)
LW_RC = (LW_RB + LW_RH) / 2                                 # wire centre radius
LW_XB = (BW1 + 0.05, BW1 + 0.05 + LW_D + 2 * LW_CA)         # bushing groove x (round the motor's terminal space)
LW_XC = sum(LW_XB) / 2
LW_XH = (LW_XC - (LW_D + 0.45) / 2, LW_XC + (LW_D + 0.45) / 2)   # hub groove (0.125 wider each side: the hub's axial play)
P.update(LOCK_WIRE=dict(d=LW_D, r_centre=round(LW_RC, 3), x=round(LW_XC, 3), bushing_groove=[round(LW_RB, 3), *[round(v, 3) for v in LW_XB]],
                        hub_groove=[round(LW_RH, 3), *[round(v, 3) for v in LW_XH]], hub_behind=round(LW_XH[0] - S0, 3)))
XE0 = XS + 5.6                                              # the full outside runs on over the roof cone (was XS + 1): the wall there carries the bending
XR = XE0 + 5.0
X_CONE, R_CONE = XS + 0.83, 2.5                             # where the 45 deg roof would meet the bore, and the radius that rounds that corner
SPINE_END = SHAFT_END + 0.5
_rc1, _rs = P["D_CORE1"] / 2, P["D_SPINE_BORE"] / 2 + P["D_SPINE_WALL"]
XT0 = SPINE_END - (_rc1 - _rs) / (_rc1 - 0.3) * P["D_TAPER"] + P["D_LONGER"]       # taper start: the spine keeps its 0.8 wall at SPINE_END (round 3: the Ø3.1 bore puts the point 1.3 further out)
TIP = XT0 + P["D_TAPER"]
XC0 = TIP - P["D_TAPER_F"]
P["AUGER_L"] = round(TIP - S0, 2)
P.update(POD_XS=XS, POD_S0=S0, POD_TIP=round(TIP, 2), HUB_D=HUB_D, SHAFT_END=SHAFT_END, D_HOLD=[round(XR, 2), round(XC0, 2)],
         NUT_POCKET=dict(left_hand_auger=[round(X_NA[0], 2), round(X_NA[1], 2)], right_hand_auger=[round(X_NA_R[0], 2), round(X_NA_R[1], 2)]),
         NUT_AT=dict(left_hand_auger=[round(X_NUT[0], 2), round(X_NUT[1], 2)], right_hand_auger=[round(X_NUT_R[0], 2), round(X_NUT_R[1], 2)]),
         NUT_SET=round(NUT_SET, 2), NUT_SET_R=round(NUT_SET_R, 2),
         JAM_AT=dict(left_hand_auger=[round(X_JAM_TIP[0], 2), round(X_JAM_TIP[1], 2)], right_hand_auger=[round(X_JAM_GB[0], 2), round(X_JAM_GB[1], 2)]),
         JAM_POCKET=[round(X_JB[0], 2), round(X_JB[1], 2)], JAM_D=JAM_D, JAM_SET_GB=round(X_JAM_GB[0] - XS, 2), HUB_ROOF_CONE=[R_FLAT, round(R_BORE, 2), round(X_ROOF0 - XS, 2)])
CAP_Y0, CAP_Y1 = P["CAP_Y"]
LEG_CPL_Y1 = P["LEG_CPL_Y1"] = 11.75                       # the leg coupler's outer end (|y|): 0.55 past the cheek, in the groove; the pod cap's finger ends 0.30 outside it
CPL_OUT = CAP_Y0 + 1.6                                     # coupler outer end (|y|), in the cap's blind bore (floor 1.2 behind it)
# v37 round 3 (review S5 + B2): the drill motor's leads leave the arm by one straight Ø2.8 hole from the terminal space (behind the can)
# up through the end wall and the thrust shoulder to the shoulder's cone top, in front of the hub (arm frame, left arm; the right is
# mirrored). It stays 3.4+ from the coupler's D bore (v37's path broke into the bore over 4.5 mm and took 1 mm of its flat) and 1.2+
# from the lock wire's groove and the bushing's outside (the hub runs over the bushing from x 8.7)
ARM_LEAD_D = 2.8
ARM_LEAD_IN, ARM_LEAD_OUT = (10.6, -3.5 + POD_OFF, 2.5 + POD_OFF), (6.2, -5.0 + POD_OFF, 7.1 + POD_OFF)
ARM_LEAD_K = (8.0, -3.76 + POD_OFF, 3.30 + POD_OFF)   # round 3 (walls): the hole bends here, inside the thrust shoulder: straight, it came within 0.4..0.7 of the
                                  # bushing's outside at x 8.7..9.3 (where the hub runs); now 1.7 (it climbs inside the shoulder, r 9.35)

def horn_profile_2d(with_horn=True):
    """arm head profile in the pod's local x-z plane (shapely): head circle, neck to the shoulder, the fold lug and (inner band) the keel horn;
    concave corners rounded r 1.5, convex r 1.0"""
    from shapely.geometry import Point, Polygon as SP, box as sbox
    from shapely.ops import unary_union
    g = [Point(0, 0).buffer(HH / 2, 128), sbox(0.0, -HH / 2, ASH_X1, HH / 2)]
    a0, a1 = [math.radians(a) for a in P["FLUG_A"]]
    g.append(SP([(0, 0)] + [(P["FLUG_R"] * math.cos(a), P["FLUG_R"] * math.sin(a)) for a in np.linspace(a0, a1, 24)]))
    if with_horn:
        af = math.radians(P["HORN_RAY"] + P["DEPLOY_DEG"]); u = np.array([math.cos(af), math.sin(af)])
        rh = P["HORN_R"]; ae = -math.acos(P["HORN_XA"] / rh)
        arc = [(rh * math.cos(a), rh * math.sin(a)) for a in np.linspace(af - 2 * math.pi, ae, 16)]
        g.append(SP([tuple(2.0 * u)] + arc + [(P["HORN_XA"], -8.0), (2.5, -5.5)]))
    s = unary_union(g)
    s = s.buffer(1.5, 32).buffer(-1.5, 32)       # concave corners r 1.5
    s = s.buffer(-1.0, 32).buffer(1.0, 32)       # convex corners r 1.0
    return s

def D_bore_head(d, y0, y1):
    """the arm head's bore on the coupler: round with one flat (round 6: the teardrop roof is gone: the arm prints on its side, the bore
    stands upright; the roof's point thinned the neck and came out through the thrust shoulder)"""
    r = d / 2
    return cyly(d, y1 - y0, y0) - bx(-5, 5, y0 - 1, y1 + 1, r - 0.6, 5)

def build_arm(side):
    """Drill arm (PPA-CF, printed on its side: the swing plane is the layer plane): round head on the Ø9 D coupler between the frame's
    rail journal and the bolt-on cap, a fold lug (fold stop) and, on the inner 5.55 mm, the keel HORN (deploy stop, radial face about
    11 to 18.5 from the pivot), short neck with the motor-lead channel, thrust shoulder for the auger hub, bushing that holds the drill
    gearmotor by its can"""
    y0, y1 = HEAD_YL
    yh1 = y0 + (P["HORN_Y1"] - POD_FACE)                     # horn band local y y0..yh1
    from shapely.geometry import box as sbox
    full = horn_profile_2d(False) & sbox(-30, -30, ASH_X1, 30)
    hornp = horn_profile_2d(True) & sbox(-30, -30, ASH_X1, 30)
    hn = poly_prism(full, yh1 - 0.01, y1) + poly_prism(hornp, y0, yh1)
    hn = yfillet(hn, (y0, y1), 0.8, "arm faces")
    out_ = Pos(0, POD_OFF, POD_OFF)                          # the drill's axis on the arm
    flats = lambda x0_, x1_, g_: bx(x0_, x1_, -10, 10, -P["MOTOR_H"] / 2 - g_, P["MOTOR_H"] / 2 + g_)     # 24 Dec 2026: the motor sits a quarter turn further, its flat sides up and down (in the plane of the pull)
    shoulder = cylx(CORE_D, ASH_X1 - ASH_X0, ASH_X0)
    under = Solid.make_cone(BUSH_D / 2, CORE_D / 2, 1.4, Plane.YZ.offset(ASH_X0 - 1.4))          # starts where the thin sleeve's did: the hinge cap ends 0.2 before it
    bush = cylx(BUSH_D, BUSH_X1 - ASH_X1 + 0.01, ASH_X1 - 0.01)
    tg_ = cylx(BUSH_D, TONGUE["ease_from"] - BUSH_X1 + 1.0, BUSH_X1 - 1.0) + Solid.make_cone(BUSH_D / 2, BUSH_D / 2 - TONGUE["ease"], TONGUE["reach"] - 0.6 - TONGUE["ease_from"], Plane.YZ.offset(TONGUE["ease_from"])) \
        + Solid.make_cone(BUSH_D / 2 - TONGUE["ease"], BUSH_D / 2 - TONGUE["ease"] - 0.35, 0.6, Plane.YZ.offset(TONGUE["reach"] - 0.6))
    tg_ = (tg_ & bx(BUSH_X1 - 1.0, 40, -TONGUE["half"], TONGUE["half"], -10, 10)) - flats(BUSH_X1 - 2.0, 40, TONGUE["gap"])
    can_hole = cylx(P["MOTOR_W"] + 2 * FIT["drill_can"], BUSH_X1 - BW1 + 1, BW1) & flats(BW1 - 1, BUSH_X1 + 2, FIT["drill_can"])
    arm = hn + out_ * (under + shoulder + bush - can_hole) + out_ * tg_
    cuts = [D_bore_head(P["CPL_D"] + FIT["key"], y0 - 1, y1 + 1), out_ * can_hole]
    for c in cuts:
        arm = arm - c
    a_, k_, b_ = Vector(*ARM_LEAD_IN), Vector(*ARM_LEAD_K), Vector(*ARM_LEAD_OUT)            # v37 round 3: the motor lead hole (see ARM_LEAD_IN),
    d1_ = (k_ - a_).normalized(); d_ = (b_ - k_).normalized()                                # bent once inside the shoulder (round 3 walls)
    arm = arm - Solid.make_cylinder(ARM_LEAD_D / 2, (k_ - a_).length + 0.5, Plane(origin=tuple(a_ - d1_ * 0.5), z_dir=tuple(d1_)))
    arm = arm - Pos(*tuple(k_)) * Sphere(ARM_LEAD_D / 2)
    arm = arm - Solid.make_cylinder(ARM_LEAD_D / 2, (b_ - k_).length + 3.5, Plane(origin=tuple(k_), z_dir=tuple(d_)))
    arm = arm - Solid.make_cone(ARM_LEAD_D / 2 - 0.05, ARM_LEAD_D / 2 + 0.8, 0.85, Plane(origin=tuple(b_ - d_ * 0.2), z_dir=tuple(d_)))   # 45 deg mouth (round 3: 0.8, the 1.5 one thinned the shoulder's rim)
    # round 6: the motor's back is not flat: a Ø4 x 1.0 bump stands in its middle (v37's Ø2 post would have pressed on it and pushed the
    # motor 1 mm forward). Now the bump itself is the stop: it lands on a Ø4.8 pad POST_GAP behind it, and the end wall round the pad is
    # TAB_ROOM deeper: 2.1 of room for the two solder tabs (at z +-3.65, trimmed and folded flat) and their leads
    tr = cylx(P["MOTOR_W"] + 2 * FIT["drill_can"], P["TAB_ROOM"] + 0.02, BW1 - P["TAB_ROOM"]) & flats(BW1 - 3, BW1 + 2, FIT["drill_can"])      # (the flat ceiling that round 6 raised is gone: with the motor turned the ceiling as printed is an arch)
    pad_x = MB - P["N20_BUMP"][1] - P["POST_GAP"]
    arm = arm - out_ * tr + out_ * cylx(4.8, pad_x - (BW1 - P["TAB_ROOM"]) + 0.01, BW1 - P["TAB_ROOM"] - 0.01)
    arm = arm - out_ * (cylx(BUSH_D + 2.0, LW_XB[1] - LW_XB[0], LW_XB[0]) - cylx(2 * LW_RB, LW_XB[1] - LW_XB[0] + 2, LW_XB[0] - 1))   # lock wire groove
    if side < 0:
        arm = arm.mirror(Plane.XZ)
    return arm

# ================================================================== RIGHTING LEG (v35 code; the pad is now on the tail end)
HZ = LZ
def z_top(y):
    return math.sqrt(max(R * R - y * y, 0.0)) - HZ
U0, U1, UX = P["LEG_U0"], P["LEG_U1"], P["LEG_UX"]
LEG_PX0, LEG_PX1 = P["PAD_X0"] - LX, P["PAD_X1"] - LX
def leg_under(x):
    return U0 if x <= UX else (U1 if x >= UX + 13.0 else U0 + (U1 - U0) * (1 - math.cos(math.pi * (x - UX) / 13.0)) / 2)
BR_X0, BR_X1 = 8.0, 21.0
CH_X0, CH_X1, CH_U, CH_HW = P["LEG_CH"]
def ch_under(x):
    if x < CH_X0 - 0.01 or x > CH_X1 + 2.0: return None
    return CH_U if x <= CH_X1 else CH_U + (U0 - CH_U) * (x - CH_X1) / 2.0
def leg_under_g(x):
    c = ch_under(x)
    return leg_under(x) if c is None else max(leg_under(x), c)
TINE_C = (11.0, 3.0, 3.0); P["TINE_C"] = list(TINE_C)
REL_PTS = [(CH_X0 + 0.5, U0), (CH_X0 + 0.5, CH_U), (CH_X1, CH_U), (CH_X1 + 2.0, U0)]     # the channel's profile (round 6: over the bridge's full width)
def section_yz(y0, y1, zb, n=24, zt_off=0.0, grow=0.0):
    ys = np.linspace(y0 - grow, y1 + grow, n)
    return [(y0 - grow, zb - grow), (y1 + grow, zb - grow)] + [(yy, z_top(min(abs(yy), R - 0.5)) + zt_off + grow) for yy in ys[::-1]]
def prism_x(pts_yz, x0, x1):
    face = Plane.YZ * Polygon(*pts_yz, align=None)
    sol = extrude(face, amount=x1 - x0)
    bb = sol.bounding_box()
    return Pos(x0 - bb.min.X, 0, 0) * sol
def blade_hw(x):
    h0, h1, hp = P["LEG_W"] / 2, P["LEG_W_TIP"] / 2, P["LEG_FLARE"] / 2
    xa, xb, xc = 30.0, LEG_PX0 - 14.0, LEG_PX0 + 0.6
    if x <= xa: return h0
    if x <= xb: return h0 + (h1 - h0) * (1 - math.cos(math.pi * (x - xa) / (xb - xa))) / 2
    return h1 + (hp - h1) * (1 - math.cos(math.pi * min(1.0, (x - xb) / (xc - xb)))) / 2
def blade_plan(off, x0, x1, n=80):
    xs = np.linspace(x0, x1, n)
    pts = [(x, -(blade_hw(x) + off)) for x in xs] + [(x, blade_hw(x) + off) for x in xs[::-1]]
    return extrude(Plane.XY.offset(-30) * Polygon(*pts, align=None), amount=60)
def plan_pts(bw, hw):
    out = [(BR_X0 - 0.5, -bw), (13.0, -bw)]
    n = 16
    for k in range(1, n + 1):
        t = k / n; xx = 13.0 + (BR_X1 - 13.0) * t; yy = bw + (hw - bw) * (1 - math.cos(math.pi * t)) / 2
        out.append((xx, -yy))
    out += [(BR_X1 + 8.0, -hw), (BR_X1 + 8.0, hw)]
    for k in range(n, 0, -1):
        t = k / n; xx = 13.0 + (BR_X1 - 13.0) * t; yy = bw + (hw - bw) * (1 - math.cos(math.pi * t)) / 2
        out.append((xx, yy))
    out += [(13.0, bw), (BR_X0 - 0.5, bw)]
    return out
def D_bore_y(d, y0, y1, flat=None):
    c = cyly(d, y1 - y0, y0)
    return c - bx(-d, d, y0 - 1, y1 + 1, d / 2 - 0.5 if flat is None else flat, d)
# round 4 (coordinator: the leg cheek at the righting peak): the D flat alone drove the cheek by a diametral pair (flat up, round down)
# that bent the cheek's ring: 37 MPa across the layers at the held 0.61 N m (voxel FE, legfe37.py). SIX FLATS at 2.80 round the Ø6
# (plus the D flat on top at 2.28, which the frame's plug bore needs) share the torque as a balanced ring of contacts: 12 MPa, and the
# leg is PPA-CF (allowables 80 / 30). The arcs between the flats still run in the knuckle wall's round bore and pass the plug bore
# Round 5 (22 Dec, independent review of round 4b): the D flat is GONE. The plug bore is open at its top and round (r 3.172 measured), so
# the coupler passes it at any angle; the D flat (0.03 of play over a wider flat) closed first and drove alone, the push the six flats
# were meant to end. The coupler is a plain six-flat bar turned 30 deg (flats at 30, 90, .. 330): it goes into the cheek in any of six
# turns, and rocking the raised leg lines it up with the stub, so the stub's flat needs no exact angle. In the cheek only the four side
# flats (30, 150, 210, 330) drive: two opposite pairs = pure couples, whatever the print does; top and bottom (the stub slot is there)
# are relieved to the round.
LEG_CPL_NF, LEG_CPL_HF, LEG_CPL_ROT = 6, 2.75, 30.0
LEG_DRIVE_DEG = [30.0, 150.0, 210.0, 330.0]
P["LEG_CPL_FLAT"] = LEG_CPL_FLAT = LEG_CPL_HF              # (the top one of the six: calc37 and the coupon read it)
P.update(LEG_CPL_NF=LEG_CPL_NF, LEG_CPL_HF=LEG_CPL_HF, LEG_CPL_ROT=LEG_CPL_ROT, LEG_DRIVE_DEG=LEG_DRIVE_DEG)
LEG_NECK = P["LEG_NECK"] = P["LEG_GRV_D"]                    # round 9: the groove outside the leg cheek is a plain U, as wide at its top as below (no lips: nothing snaps in any more)
def cpl_flats(f, y0, y1, degs=None):
    """the slabs beyond the leg coupler's drive flats (f from the axis; all six, or those at degs), along y from y0 to y1 (a cutter)"""
    cut = None
    for a_ in ([LEG_CPL_ROT + 360.0 * i_ / LEG_CPL_NF for i_ in range(LEG_CPL_NF)] if degs is None else degs):
        sl = Rot(0, -a_, 0) * bx(f, f + 6, y0, y1, -6, 6)
        cut = sl if cut is None else cut + sl
    return cut
def build_leg():
    hw = P["LEG_W"] / 2
    blade = prism_x(section_yz(-P["LEG_FLARE"] / 2 - 0.5, P["LEG_FLARE"] / 2 + 0.5, U0), BR_X0, LEG_PX0 + 0.6) & blade_plan(0.0, BR_X0 - 1, LEG_PX0 + 0.6)
    pts = [(UX + 13.0 * k / 12, leg_under(UX + 13.0 * k / 12)) for k in range(13)]
    rise = prism_xz([(UX - 0.01, U0 - 3)] + pts + [(LEG_PX0 + 2, U1), (LEG_PX0 + 2, U0 - 3)], -P["LEG_FLARE"] / 2 - 1, P["LEG_FLARE"] / 2 + 1)
    blade = blade - rise
    ch_pts = [(x_, leg_under(x_) - 1.0) for x_ in np.linspace(24.0, 112.0, 45)] + [(112.0, z_top(0) - 1.3), (24.0, z_top(0) - 1.3)]
    chan = prism_xz(ch_pts, -hw, hw) & blade_plan(-1.5, 20.0, 116.0)
    chan = safe_fillet(chan, [e for e in chan.edges().filter_by(Axis.Y)], 0.8, "channel ends")
    blade = blade - chan
    bw = P["CH_Y1"]
    brs = prism_x(section_yz(-bw, bw, U0), BR_X0, BR_X1 + 7.0)
    plan_sol = extrude(Plane.XY.offset(-5) * Polygon(*plan_pts(bw, hw), align=None), amount=20)
    body = blade + (brs & plan_sol)
    chn = prism_xz([(CH_X0 - 1.0, U0 - 6), (CH_X0 - 1.0, CH_U), (CH_X1, CH_U), (CH_X1 + 2.0, U0), (CH_X1 + 2.0, U0 - 6)], -CH_HW, CH_HW)
    body = body - chn
    body = body - cyly(2 * P["LEG_RB"], 2 * P["PK_Y0"] + 0.2, -P["PK_Y0"] - 0.1)
    for s in (1, -1):
        ya, yb = sorted((s * P["CH_Y0"], s * P["CH_Y1"]))
        ch = cyly(2 * P["LEG_CHEEK_R"], yb - ya, ya)
        tine = arc_prism([(0.0, 0.0, P["LEG_CHEEK_R"]), TINE_C], ya, yb)
        body = body + yfillet(ch + tine, (ya, yb), 0.6, "cheek faces")
    pa = math.radians(P["PAD_DEG"])
    arc = (cylx(2 * R - 0.04, LEG_PX1 - LEG_PX0, LEG_PX0, z=-HZ) - cylx(2 * (R - P["PAD_T"]), LEG_PX1 - LEG_PX0 + 2, LEG_PX0 - 1, z=-HZ))
    wedge = prism_x([(0, -HZ), (-30 * math.sin(pa), -HZ + 30 * math.cos(pa)), (0, -HZ + 30), (30 * math.sin(pa), -HZ + 30 * math.cos(pa))], LEG_PX0 - 1, LEG_PX1 + 1)
    pad = arc & wedge
    pad = safe_fillet(pad, pad.edges(), 0.9, "pad edges")
    body = body + pad
    for s in (1, -1):
        ya, yb = sorted((s * P["CH_Y0"], s * P["CH_Y1"]))
        # round 5: the drive bore, SNUG: the four side flats 0.03 over the coupler's, the rest round + 0.10 (relieved over the top and
        # bottom flats): no backlash at the pad (the key fit gave +-2.9 deg)
        body = body - (cyly(P["LEG_CPL_D"] + 0.10, yb - ya + 2, ya - 1) - cpl_flats(LEG_CPL_HF + FIT["leg_hex"], ya - 2, yb + 2, LEG_DRIVE_DEG))
        # v37 round 3 (review B1): a 3.5 slot from the cheek's bore down (the leg folded), as deep as the stub: with the couplers out and
        # the holder down, the leg N20's stubs drop out of the cheeks through it (the coupler, Ø6, spans it in use; its D flat is on top)
        body = body - bx(-1.75, 1.75, *sorted((s * (P["CH_Y0"] - 0.5), s * (P["LEG_STUB"] + 0.4))), -P["LEG_CHEEK_R"] - 2.0, 0.0)
    return body
def leg_profile_xz(kind, grow=0.0):
    from shapely.geometry import Point, Polygon as SP
    from shapely.ops import unary_union
    if kind == "tine":
        g = unary_union([Point(0, 0).buffer(P["LEG_CHEEK_R"], 128), Point(TINE_C[0], TINE_C[1]).buffer(TINE_C[2], 64)]).convex_hull
    elif kind == "bridge_centre":
        g = SP([(BR_X0 - 0.5, U0)] + REL_PTS + [(BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(0) + 0.15), (BR_X0 - 0.5, z_top(0) + 0.15)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    elif kind == "bridge_ch":
        g = SP([(BR_X0 - 0.5, U0), (CH_X0 + 0.5, U0), (CH_X0 + 0.5, CH_U), (CH_X1, CH_U), (CH_X1 + 2.0, U0), (BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(0) + 0.05),
                (BR_X0 - 0.5, z_top(0) + 0.05)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    elif kind == "bridge_outer":
        g = SP([(BR_X0 - 0.5, U0)] + REL_PTS + [(BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(P["LEG_W"] / 2 - 0.2) + 0.05), (BR_X0 - 0.5, z_top(P["LEG_W"] / 2 - 0.2) + 0.05)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    else:
        g = SP([(BR_X0 - 0.5, U0)] + REL_PTS + [(BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(0) + 0.05), (BR_X0 - 0.5, z_top(0) + 0.05)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    return g.buffer(grow, 32) if grow else g
def swept_xz(g, a0, a1, step=1.0):
    from shapely.ops import unary_union
    from shapely import affinity
    angs = list(np.arange(a0, a1 - 1e-6, step)) + [a1]
    return unary_union([affinity.rotate(g, a, origin=(0, 0)) for a in angs])
def place_leg(s, deg):
    return Pos(LX, 0, LZ) * (Rot(0, -deg, 0) * s)
print("leg ...", flush=True)
LEG_BODY = build_leg()

KN_X = (LX - P["N20_BOXH"] / 2 - FIT["box"], LX + P["N20_BOXH"] / 2 + FIT["box"])
KN_Y = P["N20_BOXW"] / 2 + FIT["box"]
KN_YC = KN_Y                                                # round 6: the can is 10 along the shaft, as the box
LEG_CPL_YA = P["LEG_CPL_YA"] = P["N20_BOXW"] / 2 + P["N20_SHLD"][1] + 0.15      # leg couplers' inner end (round 6: off the Ø4 shoulder)
KN_TOP = LZ + P["N20_SH"] + 0.3                             # round 6: the box ends 4.0 over the shaft (v37: 6.0): 2 mm more roof
KN_BOT = LZ - (P["N20_GB"] - P["N20_SH"])                   # where the box ends and the can begins (z 0.5)
DM_END = DZ - (P["N20_L"] - P["N20_SH"])                    # the deploy N20's can ends here (z -18.04), its bump 1.0 lower
DM_GAP = 0.3                                                # round 7: the ledges this far under the can (makers' sheets of this motor: shaft to box end
                                                            # 3.96 +-0.1 / 4.0, box 18.0 +-0.1, box and motor 33.1 +-0.2 WITHOUT the back bump: the builder's 33.04)
LID_POCK = 0.2                                              # round 7: a pocket this deep in the lid's underside over the worm box: 0.25 over it (was 0.05)
DM_WY = 3.4                                                 # half width of the window under it (bump, tabs, the leads beside the bump)
def w_flute(x):
    """half width of the far-rest flute: the leg's swept half width (sampled over 90..179.5 deg: the blade 4.25, the bridge 11.2, a cosine
    flare between x 10.3 and 18.9) + 0.35"""
    xa, xb, w0, w1 = 10.3, 18.9, P["LEG_W"] / 2, P["CH_Y1"]
    if x <= xa: return w0 + 0.35
    if x >= xb: return w1 + 0.35
    return w0 + (w1 - w0) * (1 - math.cos(math.pi * (x - xa) / (xb - xa))) / 2 + 0.35
FL_AX = (33.13, 29.0, 0.00873)          # the folded-over leg's crown at the far rest: Ø42 cylinder about z = 29.0 + 0.00873 (33.13 - x)
def flute(grow):
    """one smooth channel for the leg at the far rest (nose top and front block, x < X_FL): floor = the leg's crown + 0.3 (a Ø42.6
    cylinder about the tilted axis), walls at w_flute(x) (no steps); grown by `grow` for the fill under it"""
    g = grow; xa, xb = 10.3, 18.9; xe = P["X_FL"] + g; zw = -12.0
    yw = lambda x: w_flute(x) + g
    sp = [(x, yw(x)) for x in np.linspace(xa, xb, 15)]
    E = [Edge.make_line((-12, -yw(xa), zw), (xa, -yw(xa), zw)),
         Edge.make_spline([(x, -y, zw) for x, y in sp], tangents=[(1, 0, 0), (1, 0, 0)]),
         Edge.make_line((xb, -yw(xb), zw), (xe, -yw(xb), zw)), Edge.make_line((xe, -yw(xb), zw), (xe, yw(xb), zw)),
         Edge.make_line((xe, yw(xb), zw), (xb, yw(xb), zw)),
         Edge.make_spline([(x, y, zw) for x, y in sp[::-1]], tangents=[(-1, 0, 0), (-1, 0, 0)]),
         Edge.make_line((xa, yw(xa), zw), (-12, yw(xa), zw)), Edge.make_line((-12, yw(xa), zw), (-12, -yw(xa), zw))]
    plan = extrude(Face(Wire(E)), amount=50.0)
    plan = Pos(0, 0, zw - plan.bounding_box().min.Z) * plan
    x0, z0, k = FL_AX; d = Vector(-1, 0, k).normalized(); xs = 45.0
    cyl = Solid.make_cylinder(R + 0.3 + g, 70.0, Plane(origin=(xs, 0, z0 + k * (x0 - xs)), z_dir=d))
    return plan & cyl

def leg_cuts(grow, pad_slope=True):
    """v35: solids the leg needs out of the body (pockets, bridge sweep, groove, far-rest flute, pad recess), grown by `grow`"""
    from shapely import affinity
    a0, a1 = -2.0, P["LEG_DEG"] + P["LEG_REST_DEG"]
    out = []
    tine = affinity.translate(swept_xz(leg_profile_xz("tine"), a0, a1), LX, LZ).buffer(0.25 + grow, 32)
    for s in (1, -1):
        out.append(poly_prism(tine, *sorted((s * (P["PK_Y0"] - grow), s * (P["PK_Y1"] + grow)))))
    brg = affinity.translate(swept_xz(leg_profile_xz("bridge"), 0.0, 120.0), LX, LZ).buffer(0.25 + grow, 32)
    brc = affinity.translate(swept_xz(leg_profile_xz("bridge_ch"), 0.0, 120.0), LX, LZ).buffer(0.25 + grow, 32)
    yc_ = CH_HW - 0.3 + grow
    out.append(poly_prism(brc, -yc_, yc_))
    for s_ in (1, -1):
        out.append(poly_prism(brg, *sorted((s_ * (CH_HW - 0.5), s_ * (P["PK_Y1"] + grow)))))
    from shapely.geometry import box as sbox
    keep = sbox(P["X_FL"] - 0.1, -60, 400, 80)                     # in front of X_FL the smooth flute (below) replaces these exact sweeps
    bro = affinity.translate(swept_xz(leg_profile_xz("bridge_outer"), 115.0, a1), LX, LZ).buffer(0.25 + grow, 32) & keep
    for s_ in (1, -1):
        if bro.area > 0.5: out.append(poly_prism(bro, *sorted((s_ * max(P["LEG_W"] / 2 - 0.37 - grow, 0.3), s_ * (P["PK_Y1"] + grow)))))
    brc = affinity.translate(swept_xz(leg_profile_xz("bridge_centre"), 115.0, a1), LX, LZ).buffer(0.25 + grow, 32) & keep
    if brc.area > 0.5: out.append(poly_prism(brc, -P["LEG_W"] / 2 - 0.15 - grow, P["LEG_W"] / 2 + 0.15 + grow))
    xs = np.linspace(LX + BR_X1, P["PAD_X0"] + 1.0, 70)
    g_pts = [(x, LZ + leg_under_g(x - LX) - 0.15 - grow) for x in xs] + [(xs[-1], 30), (xs[0], 30)]
    out.append(prism_xz(g_pts, -P["LEG_FLARE"] / 2 - 2 - grow, P["LEG_FLARE"] / 2 + 2 + grow) & (Pos(LX, 0, LZ) * blade_plan(0.3 + grow, BR_X1 - 2, LEG_PX0 + 1.5)))
    out.append(flute(grow))                                  # second to last: the smooth far-rest flute (nose top and front block, x < X_FL)
    pa = math.radians(P["PAD_DEG"] + 1.0) + grow / R
    # round 3 (review S7): the recess's end walls at 45 deg (the floor at the pad's ends, opening outward), so the top cover (standing on
    # its tail end) and the tail cover (on its inner face) print them without 1.6..1.9 unsupported ledges
    # (the covers only: the frame, printed belly down, keeps vertical end walls (pad_slope False): a 45 deg front slope there cut
    # the tail block's front into a 45 deg wedge
    x0_ = P["PAD_X0"] - 0.25 - grow; x1_ = x0_ + LEG_PX1 - LEG_PX0 + 0.5 + 2 * grow; rf_ = R - P["PAD_T"] - 0.25 - grow; rt_ = R + 1.0
    sl_ = (rt_ - rf_) if pad_slope else 0.0
    arc = _bd.revolve(Plane.XZ * Polygon((x0_, rf_), (x1_, rf_), (x1_ + sl_, rt_), (x0_ - sl_, rt_), align=None), axis=Axis.X, revolution_arc=360)
    wedge = prism_x([(0, 0), (-40 * math.sin(pa), 40 * math.cos(pa)), (0, 40), (40 * math.sin(pa), 40 * math.cos(pa))], P["PAD_X0"] - 7, P["PAD_X1"] + 7)
    out.append(arc & wedge)
    return out

def union_all(ss):
    out = None
    for s in ss:
        out = s if out is None else out + s
    return out

print("leg cuts ...", flush=True)
LEGCUT = leg_cuts(0.0)
PADCUT_FRAME = leg_cuts(0.0, pad_slope=False)[-1]                                  # round 3: the frame's pad recess, vertical end walls
_lf = leg_cuts(1.2)                                           # floors under the leg (groove, flute, pad recess) 1.2
LEGFILL0 = union_all(_lf[:-1])
LEGFILL = LEGFILL0 & cylx(2 * R - 0.02, L - X_NOSE - 2, X_NOSE + 0.5)                  # pocket walls, groove floor, knuckle roof
PADFILL = _lf[-1] & cylx(2 * R - 0.02, L - X_NOSE - 2, X_NOSE + 0.5)                   # floor of the pad recess (tail)
RIN = R - P["COVER_T"] - FIT["cover_over"]                                                           # the frame stays inside r 19.9 under the covers

# ================================================================== the arm sweep (carves the frame's lobes and front block: deploy and fold stops)
def polar_sweep(prof, deg, r0):
    """v37 round 3: the EXACT region a 2D profile sweeps rotating about the origin by -a, a in [0, deg] (the v37 union of copies every
    0.5 deg left a scalloped wall whose cusps blocked the outer edges' chamfers). Outside r0 it is a Minkowski sum with a segment in
    polar coordinates (phi, rho), mapped back with the arcs at 0.25 deg; inside r0 the profile must already hold the disc."""
    import shapely
    from shapely.geometry import Point, Polygon as SP
    from shapely.ops import unary_union
    core = Point(0, 0).buffer(r0, 720)
    rest = prof.difference(Point(0, 0).buffer(r0 - 1e-4, 720))
    parts = [rest] if rest.geom_type == "Polygon" else list(rest.geoms)
    def to_polar(g):
        def ring(c):
            pts = np.asarray(shapely.segmentize(shapely.LineString(c), 0.05).coords)
            return [(math.degrees(math.atan2(y, x)), math.hypot(x, y)) for x, y in pts]
        return SP(ring(g.exterior.coords), [ring(i.coords) for i in g.interiors]).buffer(0)
    pieces = []
    pgs = []
    for g in parts:
        if g.area < 1e-6: continue
        pg_ = to_polar(g); pgs += [pg_] if pg_.geom_type == "Polygon" else list(pg_.geoms)
    for pg in pgs:
        pieces.append(pg); pieces.append(shapely.affinity.translate(pg, -deg, 0))
        for ring in [pg.exterior] + list(pg.interiors):
            c = list(ring.coords)
            for p_, q_ in zip(c[:-1], c[1:]):
                quad = SP([p_, q_, (q_[0] - deg, q_[1]), (p_[0] - deg, p_[1])])
                if quad.area > 1e-12: pieces.append(quad.buffer(0))
    sw_p = unary_union(pieces)
    sw_p = sw_p.simplify(0.002)
    def to_cart(g):
        def ring(c):
            pts = np.asarray(shapely.segmentize(shapely.LineString(c), 0.25).coords)
            return [(r * math.cos(math.radians(f)), r * math.sin(math.radians(f))) for f, r in pts]
        return SP(ring(g.exterior.coords), [ring(i.coords) for i in g.interiors]).buffer(0)
    geoms = [sw_p] if sw_p.geom_type == "Polygon" else list(sw_p.geoms)
    return unary_union([core, prof] + [to_cart(g) for g in geoms])

def arm_carve(sg):
    """the arm head (+horn, fold lug, neck) swept from folded to the deploy stop, grown HORN_GAP, as two y bands (horn band, outer band).
    Round 3: the exact sweep (polar_sweep), to 46.5 deg as v37's 0.5 deg steps ended (the stop faces stay where they were)"""
    from shapely import affinity
    from shapely.geometry import box as sbox
    out = []
    d_end = float(np.arange(0.0, P["DEPLOY_DEG"] + 0.01, 0.5)[-1])
    for horn, ya, yb in ((True, WY - 0.15, P["HORN_Y1"] + 0.2), (False, P["HORN_Y1"] + 0.19, CAP_Y0 + 0.5)):   # round 3 (final): the horn band
        prof = horn_profile_2d(horn) | sbox(S0, -HUB_FRAME / 2, S0 + 8.0, HUB_FRAME / 2) | sbox(ASH_X0 - 1.2, -HUB_FRAME / 2, ASH_X1, HUB_FRAME / 2)   # 0.1 past the lower
        sw = polar_sweep(prof, d_end, HH / 2 + 0.02)                                                                     # ends 0.2 past the horn (a 1.4 skin
        # stays outside it); at the front block's aft end (x >= 42.0) it cuts on through the skin: there the skin's aft edge round left a
        # 0.6 fin beside the horn's path (v37 round 3 first ran the whole band to +0.9: that left the skin 0.7 thick at x 39.8 to 42.6)
        sw = affinity.translate(sw.buffer(P["HORN_GAP"], 32), DX, DZ)
        out.append(poly_prism(sw.simplify(0.003), *sorted((sg * ya, sg * yb))))
        if horn:
            out[-1] = out[-1] + poly_prism((sw & sbox(42.0, -60.0, 60.0, 60.0)).simplify(0.003), *sorted((sg * (yb - 0.01), sg * (R + 1.0))))
    return out[0] + out[1]

# ================================================================== FRAME (PPA-CF, printed belly-down on the keel flat z -20: layers in x-y)
def stadium(x0, x1, r_in, ext=0.0):
    """the waist section between the rails (|y| <= WY) as a prism along x, clipped to r <= r_in"""
    return bx(x0, x1, -WY - ext, WY + ext, -30, 30) & cylx(2 * r_in, x1 - x0 + 2, x0 - 1)

def keel_section(x0, x1, w=P["KEEL_W"]):
    """keel: a strip under the cells (|y| <= w, flat bottom at KZ = the print bed face, its top a cradle 0.08 under the cells: 1.0 thick
    on the centre line, 1.6 at the edges); the saddles and bulkheads tie it to the rails"""
    k = bx(x0, x1, -w, w, KZ, KZ + 1.6) & cylx(2 * RIN, x1 - x0 + 2, x0 - 1)
    return k - cylx(P["CELL_D"] + 0.16, X_C2[1] - X_C1[0] + 1.0, X_C1[0] - 0.5, z=P["CELL_Z"])

def yz_round(poly, corners, r):
    """round the convex corners of a shapely y-z polygon that lie in the given windows [(y0, z0, y1, z1)] (opening, then keep the rest)"""
    from shapely.geometry import box as sbox
    from shapely.ops import unary_union
    op = poly.buffer(-r, 64).buffer(r, 64)
    cut = unary_union([(poly - op) & sbox(*w) for w in corners])
    return poly - cut

def ring_round(x_edge, r_skin, rr, aft=True, x_ext=0.8):
    """revolved cutter that rounds the circular skin edge (x_edge, r_skin) of an end face with radius rr (aft: the face looks to +x)"""
    sg = 1 if aft else -1
    xc = x_edge - sg * rr
    arc = [(xc + sg * rr * math.sin(a), r_skin - rr + rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)]
    prof = [(xc, r_skin + 1.0), (xc, r_skin)] + arc + [(x_edge + sg * x_ext, r_skin - rr), (x_edge + sg * x_ext, r_skin + 1.0)]
    if not aft: prof = prof[::-1]
    return _bd.revolve(Plane.XZ * Polygon(*prof, align=None), axis=Axis.X, revolution_arc=360)

def gusset(xc, yc, rr, sx, z0, z1):
    """concave fillet r rr (prism along z) in the corner between an x face at xc (material on the -sx side) and the rail's outer face
    |y| = yc (material at |y| < yc), both sides"""
    from shapely.geometry import Point, box as sbox
    out = None
    for s in (1, -1):
        xa_, xb_ = sorted((xc - sx * 0.3, xc + sx * rr)); ya_, yb_ = sorted((s * (yc - 0.3), s * (yc + rr)))
        bxy = sbox(xa_, ya_, xb_, yb_)                                                       # overlaps both neighbours 0.3
        g = bxy - Point(xc + sx * rr, s * (yc + rr)).buffer(rr, 64)
        pts = list(g.exterior.coords)[:-1]
        sol = extrude(Plane.XY * Polygon(*pts, align=None), amount=z1 - z0)
        sol = Pos(0, 0, z0 - sol.bounding_box().min.Z) * sol
        out = sol if out is None else out + sol
    return out

def rail_top_piece(x0, x1):
    """the rail between the front block and the top cover (no cover over it): |y| RYT..WY above z 0 up to the skin, its outer edge r 1"""
    out = None
    for s in (1, -1):
        sol = bx(x0, x1, s * RYT, s * WY, 0.0, 25.0) & cylx(2 * R, x1 - x0 + 2, x0 - 1)
        ed = [e for e in sol.edges() if abs(e.position_at(0).X - e.position_at(1).X) > 1.0 and abs(abs(e.center().Y) - WY) < 1e-3 and e.center().Z > 10]
        sol = safe_fillet(sol, ed, 1.0, "rail top edge")
        out = sol if out is None else out + sol
    return out

def rail_profile(s):
    """one rail's y-z section: 2.0 thick (inner |y| RYT) above Z_RS, 1.5 (inner RY) below, joined by a 45 deg step (prints belly down)"""
    pts = [(RY, -21.0), (WY, -21.0), (WY, 21.0), (RYT, 21.0), (RYT, Z_RS), (RY, Z_RS - 0.5)]
    return [(s * y, z) for y, z in pts]

BMS_DX = 4.6                                                  # v37: the BMS 3.4 mm aft (the pod sweep thins the rail's outside to 1.0 at x 63..65.6)
RAIL_POCKETS = [(128.0, X_TP + 1.0, 0.9, 7.05, (1, -1), "BNO085 (22.77 wide, at the tail end of deck 1: it slides in from the tail)"),
                (X_C1[0] + 0.2 + BMS_DX, X_C1[0] + 0.8 + BMS_DX + 40.8 + 0.6, -8.5, 0.5, (1,), "BMS stick on edge (left)", WY - 1.2)]   # v37: rail 1.2 here, the BMS 0.47 off cell 1

SEAT_TOP = -0.4                                              # round 11: top of the hard seat (0.8 under deck 1)
BOARD = {"xiao": (22.75, 17.74, 4.49), "drv8833_1": (20.31, 12.70, 3.5), "drv8833_2": (20.31, 12.70, 3.5),
         "ina219": (25.69, 20.32, 4.70), "bno085": (25.72, 22.77, 4.77), "mp1584": (22.26, 16.96, 3.98),
         "vtx": (42.25, 19.91, 6.01), "bms_2s": (40.8, 2.1, 8.0)}      # (x, y, z) as mounted
# round 7: deck 1's boards 0.75 apart (were 1.2) from 0.6 behind the bulkhead: the BNO085 ends at x 154.4, so 1.6 is free behind it for the
# capacitor's two wires (47, 48), which come up at the tail AFTER the decks are in; the MP1584 0.5 to the left: 2.9 to 3.2 beside it on the right,
# where the wires that come over the front bulkhead lie (39 to 42, 43, 44)
B1G = 0.75
LAY = {"vtx": (X_D1B[1] + 0.6, 0.0, DECK1), "ina219": (X_D1B[1] + 0.6 + 42.25 + B1G, 0.0, DECK1),
       "bno085": (X_D1B[1] + 0.6 + 42.25 + B1G + 25.69 + B1G, 0.0, DECK1),
       "mp1584": (X_D1B[1] + 1.0, 0.5, DECK2), "drv8833_1": (X_D1B[1] + 1.0 + 22.26 + 1.2, 0.0, DECK2),
       "drv8833_2": (X_D1B[1] + 1.0 + 22.26 + 1.2 + 20.31 + 1.2, 0.0, DECK2), "bms_2s": (X_C1[0] + 0.8 + BMS_DX, 10.85, -7.8),
       "xiao": (X_TP - 0.7 - 22.75, 0.0, DECK2)}
XU = X_TP; ZU = DECK2 + 1.0 + 3.26 / 2
# round 5 (wire paths, wirepath37.py): the Zeus nano is not a 42.25 x 19.91 block: its body is 13.55 wide with a tab at each end on
# opposite corners (measurements.pdf pages 17 to 20; 19.91 is measured across the slanted tabs). Outline from the photo (scaled on the
# 42.25 tip to tip), (x from its front tip, y): parts side up, its solder pads on the LEFT (+y), front tab left, rear tab right
VTX_PTS = [(0.8, 6.95), (0.0, 5.35), (0.8, 3.65), (12.9, -5.15), (14.5, -7.65), (39.2, -7.65), (42.2, -7.45), (42.2, -3.25), (31.5, 4.65), (31.5, 6.15), (14.0, 6.15), (5.5, 7.65)]
# the wire windows through both decks (round 5): before, deck 1's slots sat under the boards (nothing could pass) and deck 2's were 1.6
# wide. Now one pair of long round-ended windows, the same place in both decks (a wire goes straight up through both), where the VTX's
# rear corner, the INA219 and both cell clamps leave them open; and one pair in deck 2 in the gap between DRV#2 and the XIAO
DECK_WIN = (93.6, 101.6, 6.9, 9.3)                            # x0, x1, |y0|, |y1|: both decks, both sides
DECK2_WIN2 = (126.2, 131.8, 6.9, 9.3)                         # deck 2 only
def deck_window(w, s, z0, z1):
    x0, x1, y0, y1 = w
    return Pos((x0 + x1) / 2, s * (y0 + y1) / 2, z0) * extrude(RectangleRounded(x1 - x0, y1 - y0, 1.0), amount=z1 - z0)

def safe_sub(body, cut, tag=""):
    """body - cut, retried with the cutter nudged by a few microns when OCC returns an empty or broken result (near-coincident faces)"""
    v0 = body.volume
    for b_ in (body, None):
        if b_ is None:
            b_ = body.clean().fix(); print("  body cleaned before:", tag)
        for d in ((0, 0, 0), (0.003, 0.002, 0.001), (-0.004, 0.003, -0.002), (0.011, -0.007, 0.005)):
            try:
                r = b_ - (Pos(*d) * cut if any(d) else cut)
                if len(r.solids()) >= 1 and r.volume > 0.5 * v0 and r.is_valid:
                    if any(d): print("  cut nudged:", tag, d)
                    return r
            except Exception:
                pass
    print("  WARNING cut failed:", tag)
    return body

def lead_slot(s):
    """the drill leads' slot through one rail (a vertical stadium in x-z, along y), both mouths flared 45 deg; the grip between them"""
    x0, x1, z0, z1 = LEAD_SLOT; w = x1 - x0; c = z1 - z0 - w; xc, zc = (x0 + x1) / 2, (z0 + z1) / 2   # round 4: vertical stadium
    def slab(ya, yb, grow=0.0, taper=0.0):
        pl = Plane(origin=(xc, ya, zc), x_dir=(0, 0, 1), z_dir=(0, 1 if yb > ya else -1, 0))
        return extrude(pl * SlotCenterToCenter(c, w + 2 * grow), amount=abs(yb - ya), taper=taper)
    yi, yo = 10.0, WY + 1.0
    cut = slab(s * yi, s * yo)
    cut = cut + slab(s * (WY - 0.05), s * (WY - 0.75), grow=0.7, taper=45) + slab(s * (RYT - 0.05), s * (RYT + 0.55), grow=0.6, taper=45)   # (the rail's outside is at 13.0 here)
    return cut

def build_frame():
    lt_y, lt_z0, lt_z1 = P["LIP_T"]
    lb_y, lb_z0, lb_z1 = P["LIP_B"]
    # --- rails (flat side plates), from the front block to the tail plate, clipped to the covers' inner surface (r 19.7)
    rails = None
    for s in (1, -1):
        r_ = prism_yz(rail_profile(s), X_NOSE + 1.0, X_TP) & cylx(2 * RIN, L, 0)
        lip = bx(X_TC + 4.0, X_TP - 0.5, s * lt_y, s * (RYT + 0.3), lt_z0, lt_z1) + bx(X_NOSE + 1.0, X_TP - 0.5, s * lb_y, s * (RY + 0.3), -lb_z1, -lb_z0)
        rails = (r_ + lip) if rails is None else rails + r_ + lip
    for rp in RAIL_POCKETS:                                                                  # local pockets for the widest boards
        x0, x1, z0, z1, sides = rp[:5]; yf = rp[6] if len(rp) > 6 else RY
        for s in sides:
            rails = rails - prism_yz([(s * (RYT - 0.01), z0 - 0.5), (s * yf, z0), (s * yf, z1), (s * (RYT - 0.01), z1 + 0.5)], x0, x1)
    keel = keel_section(X_NOSE + 1.0, X_TP)
    body = rails + keel
    body = body + rail_top_piece(X_FB - 1.0, X_TC - 3.0)                                       # the rail tops between front block and top cover
    for s in (1, -1):                                                                          # round 6: a low rounded hump over the drill leads' slot (1.3 of rail over it), behind the leg bridge's sweep
        hump = bx(58.9, X_TC - 0.2, s * (RYT + 0.25), s * WY, 15.0, 17.2)
        hump = safe_fillet(hump, hump.edges().group_by(Axis.Z)[-1], 0.5, "lead slot hump")
        body = body + hump
    for s in (1, -1):
        xa, xb = DX + 3.7, 57.4                                                                # round 6: behind the couplers' bore, to the lid's lead notch
        led = bx(xa, xb, s * 10.2, s * (RYT + 0.3), LID_ZB - 1.45, LID_ZB)                     # ledges the lid rests on
        body = body + led - prism_yz([(s * 10.19, LID_ZB - 1.46), (s * 10.19, LID_ZB - 0.49), (s * 11.16, LID_ZB - 1.46)], xa - 1, xb + 1)   # round 3 (S9): 45 deg under the 0.95 overhang
    # --- front block: the Ø42 section x 20..44 above the split and the lower cheeks outside the rails; aft shoulder edge r 2 outside the rails
    up = (env42(X_NOSE, X_FB) - cylx(2 * RB, X_FB - X_NOSE - 1.5 + 1, X_NOSE + 1.5)) & bx(X_NOSE, X_FB, -30, 30, 0.0, 30)
    cheeks = None
    for s in (1, -1):
        c_ = (env42(X_NOSE, X_FB) - cylx(2 * RB, X_FB - X_NOSE + 2, X_NOSE - 1)) & bx(X_NOSE, X_FB, s * RY, s * 30, -30, 0.01)
        cheeks = c_ if cheeks is None else cheeks + c_
    fb = up + cheeks
    rcut = ring_round(X_FB, R, 2.0) & (bx(X_FB - 3, X_FB + 1, WY, 30, -30, 30) + bx(X_FB - 3, X_FB + 1, -30, -WY, -30, 30))
    fb = fb - rcut
    # lobes (deploy-stop body forward of each arm head, cap seat, fold stop), skirted into the skin
    lobes = None
    for s in (1, -1):
        UPC = [(36.8, DZ, 6.8), (42.0, DZ + 4.3, 2.6), (42.0, DZ - 5.5, 2.2)]
        up_l = arc_prism(UPC, *sorted((s * (WY - 0.5), s * CAP_Y0)))
        up_l = yfillet(up_l, (s * CAP_Y0,), 1.2, "lobe face")
        try:                                       # skirt the lobe into the skin r 2: raw lobe from the centre plane + a skin patch across it
            raw = arc_prism(UPC, *sorted((0.0, s * CAP_Y0))) & bx(X_NOSE, X_FB - 1.2, -40, 40, -30, 30)
            u_ = ((cylx(2 * R, 30, 25) - cylx(2 * RB, 34, 23)) & bx(25, 50, *sorted((-s * 1.0, s * 40.0)), -30, 30)) + raw
            ed_ = [e for e in u_.edges() if all(abs(math.hypot(e.position_at(t).Y, e.position_at(t).Z) - R) < 0.02 and abs(e.position_at(t).Y) > 5
                                                and 26 < e.position_at(t).X < 43.7 for t in (0, .25, .5, .75, 1))]
            u_ = yfillet(fillet(ed_, 2.0), (s * CAP_Y0,), 1.2, "lobe face (skirted)")
            up_l = (u_ & bx(X_NOSE, 42.0, *sorted((s * (WY - 0.5), s * CAP_Y0)), -30, 30)) + (up_l & bx(41.9, X_FB - 1.2, -40, 40, -30, 30))
            P["LOBE_SKIRT_R"] = 2.0
        except Exception as e:
            print("  lobe skirt failed:", str(e)[:50])
        lo_l = arc_prism([(39.0, DZ - 11.5, 6.6), (43.0, DZ - 6.5, 0.8), (36.0, DZ - 4.5, 2.0)], *sorted((s * (WY - 0.5), s * (P["HORN_Y1"] + 0.8))))
        lo_l = yfillet(lo_l, (s * (P["HORN_Y1"] + 0.8),), 1.0, "lower lobe face")
        lob = (up_l + lo_l) & bx(X_NOSE, X_FB - 1.2, -40, 40, -30, 30) & (cylx(2 * R, 40, 20) + bx(0, 60, -40, 40, -1.0, 30))
        lobes = lob if lobes is None else lobes + lob
    fbl = fb + lobes
    body = body + fbl
    body = body + (gusset(X_FB, WY, 2.0, 1, -21, 21) & cylx(2 * 19.0, 4, X_FB - 1))                # inside fillets r 2: rails to the front block
    bulk = env42(X_NOSE, X_NOSE + 1.5)                                                   # nose bulkhead (its rim is the belly cover's front stop)
    spig = Solid.make_cone(nose_ri(15.0) - FIT["slide"] / 2, nose_ri(X_NOSE) - FIT["slide"] / 2, X_NOSE - 15.0 + 0.01, Plane.YZ.offset(15.0)) - \
        Solid.make_cone(nose_ri(15.0) - 1.66, nose_ri(X_NOSE) - 1.66, X_NOSE - 15.0 + 0.2, Plane.YZ.offset(14.9))
    # v37 NOSE HOLD (the builder's wish): a groove round the spigot at x 18.9 (0.5 deep, the spigot thickened
    # inside to keep 1.5 under it) that a bead inside the TPU nose snaps into; it stretches the nose FIT["snap"] going on, and comes off by hand
    # v37: the flute cut the seat ring open at the top (x 15..20, |y| < 11): the nose's inside round the camera was open to the
    # outside with the leg folded (dirt in). A 1.2 floor under the flute, inside the seat cone, closes it (the nose's own floor ends at 15)
    _cw, _ch = P["CAM_W"] + 2 * FIT["camera"], P["CAM_H"] + 2 * FIT["camera"]                                  # (solid down to the camera tube's top: no 0.3 slot under a 20 mm bridge, no 1.2 side walls)
    spig = spig + ((LEGFILL0 & bx(15.0, X_NOSE + 0.05, -30, 30, 0.0, 30)) + bx(15.0, X_NOSE + 0.05, -30, 30, P["CAM_Z"] + _ch / 2 + 1.25, 30)) & Solid.make_cone(nose_ri(15.0) - FIT["slide"] / 2, nose_ri(X_NOSE + 0.05) - FIT["slide"] / 2, X_NOSE + 0.05 - 15.0, Plane.YZ.offset(15.0))
    rs_g = nose_ri(NOSE_GX) - FIT["slide"] / 2
    spig = spig + (Solid.make_cone(nose_ri(NOSE_GX - 1.0) - 1.0, nose_ri(NOSE_GX + 1.0) - 1.0, 2.0, Plane.YZ.offset(NOSE_GX - 1.0))
                   - Solid.make_cone(nose_ri(NOSE_GX - 1.0) - 2.2, nose_ri(NOSE_GX + 1.0) - 2.2, 2.2, Plane.YZ.offset(NOSE_GX - 1.1)))
    spig = spig - Solid.make_torus(rs_g + 0.21, FIT["snap"] + 0.26, plane=Plane.YZ.offset(NOSE_GX + 0.01))         # groove: the bead's circle + 0.05
    for sd in (1, -1):                                                                     # v37: no knife edge where the flute cuts the seat
        spig = safe_sub(spig, flute_radial_trim(sd, lambda x: nose_ri(x) - 2.2, grow=0.0), 'seat: radial end at the flute')
    bulk = bulk + spig                                                                     # conical seat for the TPU nose
    body = body + bulk
    # leg fill (pocket walls, flute floor, knuckle roof) inside the front block, the knuckle blister
    body = body + (LEGFILL & bx(X_NOSE + 1.0, X_FB, -30, 30, -30, 30))
    body = body + (bx(X_NOSE + 1.0, X_FILL + 0.3, -RYT - 0.3, RYT + 0.3, KZ, 0.5) & cylx(2 * RIN - 0.3, 40, X_NOSE))    # v37: the lower front block is solid
    body = body + (bx(X_NOSE + 1.0, X_LCR[0] + 0.5, -RYT - 0.3, RYT + 0.3, 0.4, 9.0) & cylx(2 * RIN - 0.3, 40, X_NOSE))   # round 3: and the closed void between the camera's tube and the holder's well (its 22 wide roof was a bridge; mass forward)
    # v37: the empty space between the leg's knuckle housing and the deploy cradle is filled up to the lid's tongue, and the front block's
    # roof comes down over the tongue: the lid's full-width tongue is captured top and bottom (0.15 / 0.2), the roof is tied in
    body = body + (bx(39.0, X_FILL + 0.7, -RYT - 0.3, RYT + 0.3, 0.4, LID_ZB - 0.15) & cylx(2 * RIN - 0.3, 20, 35))
    body = body + bx(39.0, X_FB, -LID_TG[1] - FIT["slide"], LID_TG[1] + FIT["slide"], LID_ZB - 1.0, 19.7)   # roof down to the fill (the pockets are cut; round 6: solid up to the leg sweep's shell)
    body = body + (bx(18.6, X_NOSE + 0.5, -6.5, 6.5, -14.6, -10.3) & Solid.make_cone(nose_ri(18.6) - 1.6, nose_ri(X_NOSE + 0.5) - 1.6, X_NOSE + 0.5 - 18.6, Plane.YZ.offset(18.6)))   # chin: 2.4 in front of the holder's insert
    for s in (1, -1):                                                                      # under the lid's front corners (the leg's cheeks leave 0.4 of lid there)
        body = body + bx(X_FILL + 0.6, 47.2, s * 7.6, s * (RYT + 0.3), 11.0, 15.9)               # (round 6: between the cheeks' pockets and the couplers' bore)
        body = body + bx(X_FILL + 0.6, 46.0, s * 6.25, s * 7.7, 9.0, DZ + 2.7)                   # (and the notch between the block and the journal's ring)
    blister = bx(KN_X[0] - 1.2, KN_X[1] + 1.2, -KN_Y - 1.2, KN_Y + 1.2, LZ, LZ + 7.5)      # v37: roof 1.3 (round 6: 3.3, the box ends lower); its top unchanged
    blister = safe_fillet(blister, [e for e in blister.edges() if e.center().Z > LZ + 7.4], 1.6, "blister")
    body = body + blister
    # leg N20 well walls (the knuckle walls carry the coupler bores; the carrier closes the bottom)
    for s in (1, -1):
        body = body + bx(LX - 6.4, LX + 6.4, s * (KN_YC + 0.01), s * (P["PK_Y0"] + 0.01), LZ - 7.0, LZ + 6.5)
    # camera tube (front of the frame, inside the TPU nose)
    cw, ch = P["CAM_W"] + 2 * FIT["camera"], P["CAM_H"] + 2 * FIT["camera"]
    tube = rrect_x(cw + 2 * 1.3, ch + 2 * 1.3, X_NOSE + 1.5 - CAM_TUBE_X0, CAM_TUBE_X0, z=P["CAM_Z"], r=1.6)   # walls 1.2 (round 3: from x 15, the nose holds the camera in front)
    body = body + tube
    # --- deploy N20 cradle (box rests on the front / back walls), U-slot journals each side (r 6.0 round the Ø9.2 bore), webs to the rails
    # round 6: the pocket is 12.6 wide in x and 10.5 in y (the motor's true shape), open at the bottom under the motor's back end; its rear
    # wall is the contact bulkhead. The motor hangs on the couplers; two ledges (|y| > DM_WY, DM_GAP under the can) carry it until they are in
    crt = 3.3                                                                              # top of the cradle's walls
    dc = bx(*X_DCR, -7.5, 7.5, KZ, crt) - bx(*X_DPK, -N20_RY - FIT["pocket"], N20_RY + FIT["pocket"], -30, 20)
    for s in (1, -1):
        dc = dc + bx(X_DPK[0] - 0.1, X_DPK[1] + 0.1, s * DM_WY, s * (N20_RY + FIT["pocket"] + 0.1), KZ, DM_END - DM_GAP)
        ring = cyly(2 * 6.0, RYT - 6.25 + 0.3, *[6.25 if s > 0 else -RYT - 0.3], x=DX, z=DZ) & bx(0, 100, -20, 20, -30, DZ + 2.7)
        web = bx(DX - 6.0, DX + 6.0, s * 6.25, s * (RYT + 0.3), crt - 0.1, DZ) - bx(DX - 7.0, DX + 7.0, s * 7.5, s * RYT, crt - 1.0, crt + 1.5)   # round 7: 1.6 higher over the wire channel (7 wires pass over the bulkhead here)
        dc = dc + ring + web
    # (v37: no side notch: the deploy N20's leads go forward under the cradle's front wall into the lead passage, clear of the belly hooks)
    body = body + dc
    # --- contact bulkheads (springs front, plates rear) and the cell saddles
    for xa, xb in (X_D1B, X_D2):
        body = body + (bx(xa, xb, -RY - 0.3, RY + 0.3, KZ, DECK1 - 1.2) & cylx(2 * RIN, 10, xa - 1))
    # round 11: no U rims any more. Front: the wall is filled up to the cell's flat end, a hard ring seat with the battery spring in a round pocket in it;
    # a landing presses the cells on the seat (up to about 25 kg for a few ms), never on the spring. Rear: a pocket for the soft bridge (cut last)
    body = body + (R11.seat_fill(X_D1B[1], X_SEAT, SEAT_TOP) & cylx(2 * RIN, 10, X_D1B[1] - 1))
    cz = P["CELL_Z"]; sr = P["CELL_D"] / 2 + 0.27
    for i_, xs_ in enumerate(RING_XS):
        sad = (prism_yz([(-RY - 0.3, KZ), (RY + 0.3, KZ), (RY + 0.3, cz + 1.2), (-RY - 0.3, cz + 1.2)], xs_, xs_ + 2.4) & cylx(2 * RIN, 4, xs_ - 1)) - (cylx(2 * sr, 4, xs_ - 1, z=cz) & bx(0, 200, -20, 20, KZ + 0.9, 20))
        if i_ < 2:
            sad = sad - bx(xs_ - 1, xs_ + 3.4, 9.3, RY + 0.01, cz - 0.3, cz + 1.3)                # left tab open: the BMS stands in this corridor
        sad = sad - bx(xs_ - 1, xs_ + 3.4, -8.2, 8.2, -30, -14.0) + (bx(xs_, xs_ + 2.4, -7.5, 7.5, -30, -14.0) & sad)   # v37: no wedge at the belly hooks' channel
        for s in (1, -1):                                                                  # and the tip a flat 1.27 wide at z -16.3 (it ran
            sad = sad - bx(xs_ - 1, xs_ + 3.4, *sorted((s * 6.0, s * 8.3)), -16.3, -14.0)   # out to a 30 deg wedge at |y| 7.5)
        body = body + sad
    # --- tail blocks (outside the rails, under the folded auger tips and behind them), r 2 fillets to the rails
    for s in (1, -1):
        tb = env42(X_TB, X_TP + 1.0) & bx(X_TB, X_TP + 1.0, s * (WY - 0.01), s * 25, -30, 30)
        ed = [e for e in tb.edges() if abs(e.center().X - X_TB) < 1e-3 and abs(e.center().Y) > WY + 0.5]
        tb = safe_fillet(tb, ed, 1.5, "tail block front edge") & bx(X_TB - 1, X_TP, -30, 30, -30, 30)
        body = body + tb
    body = body + (gusset(X_TB, WY, 2.0, -1, -21, 21) & cylx(2 * 19.5, 4, X_TB - 3))
    for s in (1, -1):
        body = body + (PADFILL & bx(X_TB, X_TP, s * WY, s * 30, -30, 30))
    # v37 round 3: the tail blocks run forward round the tail cover's two inserts (their bottom rises 45 deg to the front: no support)
    for s in (1, -1):
        xe_ = X_TB + 1.6                                                                   # (past the tail block's r 1.5 front edge: one skin, no step)
        tbx = env42(TB_EXT_X, xe_) & bx(TB_EXT_X, xe_, s * (WY - 0.01), s * 25, -30, TB_EXT_Z[1]) & \
            prism_xz([(TB_EXT_X - 1.0, TB_EXT_Z[1] + 1.0), (TB_EXT_X - 1.0, TB_EXT_Z[0] + 1.0), (xe_ + 0.5, TB_EXT_Z[0] - (xe_ + 0.5 - TB_EXT_X)), (xe_ + 0.5, TB_EXT_Z[1] + 1.0)], -30, 30)
        ed = [e for e in tbx.edges() if abs(e.center().X - TB_EXT_X) < 1e-3 and abs(e.center().Y) > WY + 0.5]
        body = body + safe_fillet(tbx, ed, 1.5, "tail block extension front edge")
    body = body + (bx(JST_BLK[0], X_TP, -RYT - 0.3, RYT + 0.3, KZ, JST_BLK[1]) & cylx(2 * RIN - 0.3, 20, JST_BLK[0] - 5))   # JST header block (bay floor)
    body = body + (bx(JST_BLK[0], X_TP, -RY - 0.3, RY + 0.3, KZ, Z_RS + 0.02) & cylx(2 * RIN - 0.3, 20, JST_BLK[0] - 5))   # its lower half reaches the 1.5 rails too (was 0.2 short: a slit)
    for s, yw_, zf0_, zf1_ in ((1, RYT, Z_RS, JST_BLK[1]), (-1, RYT, Z_RS, JST_BLK[1]), (1, RY, KZ, Z_RS + 0.02), (-1, RY, KZ, Z_RS + 0.02)):   # round 3: r 3 fillets where its front meets the rails (the tow path), on each wall's own face
        yr = s * (yw_ + 0.01)
        body = body + (prism_xy([(JST_BLK[0] + 0.3, yr), (JST_BLK[0] - 3.0, yr)] + [(JST_BLK[0] - 3.0 + 3.0 * math.sin(a), yr - s * 3.0 + s * 3.0 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 12)][1:] + [(JST_BLK[0] + 0.3, yr - s * 3.0)], zf0_, zf1_)
                       & cylx(2 * RIN - 0.3, 20, JST_BLK[0] - 5))
    body = body + tie_block()                                                              # round 3: the line's tie block
    jc = JST["jst_charge"]
    body = body + bx(JST_BLK[0], X_TP, jc[0] - 1.2, jc[1] + 1.2, KZ, jc[3] + 1.25)           # roof 1.2 over the 3-pin header (inside the tie block)
    body = body + (cylz(P["CAP_D"] + 2.4, -10.2 - KZ, KZ, x=CAP_X) & cylx(2 * RIN - 0.3, 20, CAP_X - 10))                  # capacitor cup (a pillar on the keel)
    # tail-end envelope (top edge r 2.5, lower edge r 6: the dart is reeled home tail first over the muzzle roller)
    body = (body - (bx(150.0, L + 5, -40, 40, -40, 40) - TAIL_ENV)) & bx(0, L + 5, -40, 40, KZ, 40)
    body = safe_sub(body, bx(150.0, L + 5, -WY, WY, -30, 0.0) - roll_env(1.3), 'belly roll')                    # inside the belly cover's tail roll
    body = safe_sub(body, bx(X_TB - 0.05, X_TP + 1, -WY, WY, 0.0, 30) & (cylx(2 * RIN + 1, 10, X_TB - 1) - cylx(2 * (R - P["PAD_T"] - 0.25 - 1.2 - 0.15), 12, X_TB - 1)), 'pad floor path')   # v37: from X_TB (the top cover's step into the pad floor is 1.2 thick)
    for s in (1, -1):                                                                      # v37: the frame's pad floor beside the cover's ran out to a
        body = safe_sub(body, bx(P["PAD_X0"] - 0.25 - 0.07, X_TP + 0.01, *sorted((s * 13.1, s * 13.75)), 12.85, 20), 'pad floor edge flat')   # 45 deg wedge at the joint: flat at z 12.85
    # ------------------------------------------------------------------ cuts
    body = safe_sub(safe_sub(body, arm_carve(1), 'arm_carve(1)'), arm_carve(-1), 'arm_carve(-1)')
    for c in LEGCUT[:-1] + [PADCUT_FRAME]:
        body = safe_sub(body, c, 'c')
    body = safe_sub(body, FLUTE_LIPS, 'FLUTE_LIPS')                                                                 # the flute's lips r 1.5 (front block part)
    # v37: the cheek pockets' outer walls ran out to a 57 deg edge where they meet the skin (|y| 11.4, z 17.6): a 45 deg chamfer from
    # z 16.5 (wall 1.6 there) takes the thin top off, only over the pocket itself
    from shapely import affinity as _aff
    tine2 = _aff.translate(swept_xz(leg_profile_xz("tine"), -2.0, P["LEG_DEG"] + P["LEG_REST_DEG"]), LX, LZ).buffer(0.35, 32)
    tine2 = tine2.union(_aff.translate(swept_xz(leg_profile_xz("bridge"), 0.0, 120.0), LX, LZ).buffer(0.35, 32))   # and the bridge's pockets
    for s in (1, -1):
        y0_ = P["PK_Y1"] - 0.01
        tri = prism_yz([(s * y0_, 16.5), (s * (y0_ + 3.0), 19.5), (s * y0_, 19.5)], 15.0, 65.0)
        body = safe_sub(body, poly_prism(tine2, *sorted((s * y0_, s * (y0_ + 3.0)))) & tri, 'cheek pocket top chamfer')
        body = safe_sub(body, bx(X_FB - 1.25, 46.6, s * 13.1, s * 21.5, -22, 22), 'front block: what the pod sweep left of its aft shoulder outboard of the rail (fins, knife edges)')
        ya_, yb_ = sorted((s * 13.1, s * 20.6)); dz_ = DZ - 9.5                                # the lower lobe's aft-bottom corner (55 deg where its arc
        body = safe_sub(body, prism_xz([(X_FB - 1.15, -6.4 + dz_), (X_FB - 1.15, -10.0 + dz_), (X_FB - 4.75, -10.0 + dz_)], ya_, yb_), 'lower lobe aft corner 45 deg')   # meets its end face), below the stop patch
        body = safe_sub(body, prism_yz([(s * 17.36, -8.44), (s * 19.34, -9.40), (s * 20.6, -9.40), (s * 20.6, -8.44)], X_FB - 4.73, X_FB - 1.0), 'skin end under the lobe corner: radial (was a 59 deg edge)')
        for xa_, xb_ in ((X_NOSE, X_FB + 0.5), (X_TB - 0.5, X_TP + 0.5)):                        # the side skin's tip at the belly cover's edge (52 deg):
            body = safe_sub(body, prism_yz([(s * (WY - 0.05), -15.3), (s * (WY - 0.05), -21.5), (s * (WY + 6.15), -21.5)], xa_, xb_), 'side skin tip at the belly joint: 45 deg')
    body = safe_sub(body, bx(*KN_X, -KN_Y, KN_Y, -5, KN_TOP), 'bx(*KN_X, -KN_Y, KN_Y, -5, KN_')
    body = safe_sub(body, bx(*X_DPK, -N20_RY - FIT["pocket"], N20_RY + FIT["pocket"], DM_END - DM_GAP, 20.0), 'deploy N20 pocket')
    for s in (1, -1):
        ya, yb = sorted((s * (KN_Y - 0.1), s * (P["PK_Y1"] + 0.5)))
        body = safe_sub(body, tear_y(P["LEG_CPL_D"] + FIT["run"], yb - ya, ya, x=LX, z=LZ), 'leg coupler bore (teardrop: prints belly down)')
        # round 9 (the builder's wish): no plug any more. A plain U groove, Ø6.59 and open at the top, runs
        # from the leg's cheek pocket out through the lobe's face; the leg coupler goes in through it from the side (or from above), then the
        # finger on the screwed-on pod cap fills it and keeps the coupler in: a screw holds it, not a tight fit
        rr_ = P["LEG_GRV_D"] / 2
        ya, yb = sorted((s * P["PK_Y1"], s * (R + 9)))                                             # (one solid with true tangents: a round and a box apart left an open mesh)
        body = safe_sub(body, arc_prism([(LX, LZ, rr_), (LX, LZ + 20, rr_)], ya, yb), 'leg coupler groove: a U, open at the top')
        ys_ = sorted((s * (P["PK_Y1"] + 6.25), s * (R + 9)))                                        # past the skin its top edges are the lobe's: 0.6 x 45 deg (z 16.2)
        body = safe_sub(body, prism_xz([(LX - rr_ + 1.0, 14.6), (LX + rr_ - 1.0, 14.6), (LX + rr_ + 3.0, 18.6), (LX - rr_ - 3.0, 18.6)], *ys_), 'leg coupler groove: chamfered edges at the lobe top')
        body = safe_sub(body, bx(LX - 1.75, LX + 1.75, s * (KN_YC - 0.05), s * (P["LEG_STUB"] + 0.4), KZ - 1, LZ), 'bx(LX - 1.75, LX + 1.75, s *')             # leg stub slots (closed by the carrier's tongues)
        # round 6: the Ø4 x 0.5 shoulder round the stub's root goes up through the slot too
        body = safe_sub(body, bx(LX - 2.3, LX + 2.3, s * (KN_YC - 0.05), s * (N20_RY + P["N20_SHLD"][1] + 0.3), KZ - 1, LZ), 'leg stub slot: the shoulder')
        # pod axle: Ø9.2 bore through the U-slot journal and the rail (the coupler slides in from outside); the stub drops in through the slot
        body = safe_sub(body, cyly(P["CPL_D"] + FIT["run"], WY + 1 - 5.0, *[5.0 if s > 0 else -WY - 1], x=DX, z=DZ), 'cyly(P["CPL_D"] + 0.2, WY + ')
        body = safe_sub(body, bx(DX - 1.75, DX + 1.75, s * 5.0, s * (WY + 1.0), DZ, DZ + 12), 'bx(DX - 1.75, DX + 1.75, s *')
        # round 6: with the pivot 1.5 higher the bore's top would leave thin horns beside that slot in the rail's top: it opens to 6.6 there
        # (the Ø9 coupler stays captured)
        body = safe_sub(body, bx(DX - 3.3, DX + 3.3, s * 10.0, s * (WY + 1.0), DZ + 3.0, DZ + 12), 'pod axle: the slot opens in the rail top')
        body = safe_sub(body, bx(44.5, 47.35, s * 7.45, s * (RYT - 0.02), DZ + 2.7, DZ + 7), 'no feather between the leg cheek pocket and the coupler bore')   # round 6: it ran out to nothing at z 16
        body = safe_sub(body, lead_slot(s), 'drill lead slot (upright stadium LEAD_SLOT, mouths flared 0.5)')
    body = safe_sub(body, rrect_x(cw + 0.2, ch + 0.2, 19.8 - 7.0, 7.0, z=P["CAM_Z"], r=0.8), 'rrect_x(cw + 0.2, ch + 0.2, ')
    # round 3 (review S9): the camera pocket's roof is a row of 45 deg ridges along x (the printer needs no bridge; v37: a 14.6 flat
    # bridge 0.1 over the camera); the camera's top bears on the ridges' valleys, 0.3 over it
    w_, zt_, n_ = cw + 0.2, P["CAM_Z"] + (ch + 0.2) / 2, 9; p_ = w_ / n_
    saw = [(-w_ / 2, zt_ - 0.05)] + [pt for i in range(n_) for pt in ((-w_ / 2 + i * p_, zt_), (-w_ / 2 + (i + 0.5) * p_, zt_ + p_ / 2))] + [(w_ / 2, zt_), (w_ / 2, zt_ - 0.05)]
    body = safe_sub(body, prism_yz(saw, CAM_TUBE_X0 - 0.5, 19.8), 'camera pocket ridged roof')
    # the leg motor's well: its ceiling (12 x 10, 38 deep, where support is hard to reach) is raised 1.7 in the middle with 45 deg sides: the worm
    # box still stops at KN_TOP, on the two clean slopes; sagging or bits of support on the flat in the middle touch nothing
    body = safe_sub(body, prism_yz([(-KN_Y, KN_TOP - 0.25), (-KN_Y, KN_TOP - 0.2), (-KN_Y + 1.7, KN_TOP + 1.5), (KN_Y - 1.7, KN_TOP + 1.5), (KN_Y, KN_TOP - 0.2), (KN_Y, KN_TOP - 0.25)], *KN_X), 'leg motor well: raised ceiling')
    # the drill's thread swings past the tail blocks' outer corners between 1 and 9 deg of the arms' way out (the arms start alone, the drills stand still in
    # any turn): round 9 let it hit them by up to 1.7 in half of the turns. A flat slope there now, about 0.5 clear of the thread in every turn, its top edge
    # broken 1.0 x 45 deg, so an arm with some play slides past instead of landing on it (1.2 of wall stays round the tail screws' inserts)
    for s in (1, -1):
        body = safe_sub(body, prism_xy([(TB_EXT_X - 0.5, s * 17.05), (X_TP - 0.65, s * 20.99), (X_TP - 0.65, s * 24.0), (TB_EXT_X - 0.5, s * 24.0)], -9.5, 8.0), 'tail blocks: room for the drills on their way out')   # (down to z -9.5: it runs out on the round side; ending at -6 it left a small shelf with a sharp tip)
        body = safe_sub(body, Pos(TB_EXT_X + 2.9, s * 18.41, TB_EXT_Z[1]) * Rot(0, 0, s * math.degrees(math.atan2(3.94, 9.85))) * Rot(45, 0, 0) * Box(7.0, 1.42, 1.42), 'tail blocks: top edge of that slope 45 deg')
        n_ = (Vector(-1, 0, -1).normalized() + Vector(-3.94, s * 9.85, 0).normalized()).normalized()   # and its lower edge, where it meets the 45 deg underside: broken about 0.6 wide (round 9 had that edge chamfered)
        body = safe_sub(body, Plane(origin=Vector(TB_EXT_X + 2.85, s * 18.39, -2.85) + n_ * 0.65, x_dir=Vector(1, s * 0.4, -1), z_dir=n_) * Box(10.0, 4.0, 2.0), 'tail blocks: lower edge of that slope')
    for s in (1, -1):                                                                      # pockets for the lid's two front tongues (0.15 under, 0.2 over, 0.3 each side)
        body = safe_sub(body, bx(LID_TX - 0.2, X_FB + 0.5, s * (LID_TG[0] - FIT["slide"]), s * (LID_TG[1] + FIT["slide"]), LID_Z - LID_TG[2] - 0.15, LID_Z + 0.2), 'lid tongue pocket')
    body = safe_sub(body, cylx(9.0, 3, X_NOSE - 0.25, z=P["CAM_Z"]), 'cylx(P["CAM_HOLE"] + 1.2, 3,')                                   # connector / wires out the back
    # cap seats on the lobes: two counterbores (the cap's bosses, shear) with the insert hole under the first
    for s in (1, -1):
        for i_, (xc, zc) in enumerate(CAP_PINS):
            body = safe_sub(body, tear_y(CAP_PIN_D[i_] + FIT["key"], 2.0, *[CAP_Y0 - 2.0 if s > 0 else -CAP_Y0], x=xc, z=zc), 'cap boss pocket (teardrop)')
        for (xc, zc) in CAP_HOLES:
            body = safe_sub(body, tear_y(P["INS_D"], P["INS_L"] + 2.0, *[CAP_Y0 - 2.0 - P["INS_L"] if s > 0 else -CAP_Y0 + 2.0], x=xc, z=zc), 'cap insert hole (teardrop)')
    for s in (1, -1):                                                                      # round 6: the lobe's front wall beside the open leg coupler groove ran up into a knife edge: down to the groove's floor, 45 deg
        body = safe_sub(body, prism_xz([(28.5, 9.6), (30.7, 11.8), (32.2, 11.8), (32.2, 14.5), (28.5, 14.5)], *sorted((s * 18.5, s * 27.0))), 'no knife edge in front of the leg coupler groove')
    # tail: the tail cover's insert holes, the tie block's slot
    for s in (1, -1):
        body = safe_sub(body, cylx(P["INS_D"], P["INS_L"] + 1.5, X_TP - P["INS_L"] - 1.5, y=s * TP_SCREW_Y, z=TP_SCREW_Z), 'tail cover insert hole (in the tail block; 1.5 deeper: the cap screw reaches 148.8)')
    body = safe_sub(body, tie_cuts(), 'tie block: the slot round the bar, its mouth rounded r 1.5')
    pr = FIT["press"]; pj = FIT["jst"] / 2
    for nm_, (y0, y1, z0, z1) in JST.items():                                              # JST headers: hand fit in their pockets (no glue), the tail cover's lip keeps them in
        body = safe_sub(body, bx(JST_X[0] - 0.05, X_TP + 1, y0 - pj, y1 + pj, z0 - pj, z1 + pj), 'JST pocket')
        ym_, zm_ = (y0 + y1) / 2, (z0 + z1) / 2                                             # round 8: 0.4 x 45 deg lead-in round the mouth
        mouth = loft([Plane(origin=(X_TP - 0.4, ym_, zm_), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Rectangle(y1 - y0 + 2 * pj, z1 - z0 + 2 * pj),
                      Plane(origin=(X_TP + 0.1, ym_, zm_), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Rectangle(y1 - y0 + 2 * pj + 1.0, z1 - z0 + 2 * pj + 1.0)])
        body = safe_sub(body, mouth, 'JST pocket mouth')
        body = safe_sub(body, bx(JST_BLK[0] - 1, JST_X[0] + 0.1, y0 + 0.8, y1 - 0.8, z0 + 0.8, z1 - 0.8), 'JST pin window')
    body = safe_sub(body, cylz(P["CAP_D"] - pr, 5.0, -14.21, x=CAP_X), 'capacitor cup bore')
    # the covers' channels: the frame stays inside r 19.7 between the rails behind the nose bulkhead (below the split) and the front block
    body = safe_sub(body, (bx(X_NOSE - 0.05, X_TP + 1, -WY, WY, -30, 0.0) - cylx(2 * RIN, L, 0)), 'belly channel')
    body = safe_sub(body, (bx(X_TC - 3.0, X_TP + 1, -WY, WY, 0.013, 30) - cylx(2 * RIN, L, 0)), 'top channel')
    hb, ht = P["HOOK_B"], P["HOOK_T"]
    for s in (1, -1):                                                                      # channels the covers' hooks slide in (the lips stay)
        body = safe_sub(body, (bx(X_NOSE + 1.0, X_TP + 1, s * (hb[0] - FIT["slide"]), s * RY, -30, -(hb[3] - FIT["slide"])) - bx(0, 200, s * lb_y, s * (RY + 0.05), -lb_z1, -lb_z0)), '(bx(X_NOSE + 1.0, X_TP + 1, ')
        body = safe_sub(body, (bx(X_TC - 0.5, X_TP + 1, s * (ht[0] - FIT["slide"]), s * RYT, ht[3] - FIT["slide"], 30) - bx(0, 200, s * lt_y, s * (RYT + 0.05), lt_z0, lt_z1)), '(bx(X_TC - 0.5, X_TP + 1, s ')
    # wire windows in the bulkheads (beside the cells), the deck's front tongue slot
    # round 5 (wirepath37): wider windows, and over the rear contact plate a slot to the left corridor: the B+ wire is soldered on the plate's
    # top edge and leaves sideways inside the bulkhead's thickness (behind it the plate has 0.2 of air and the capacitor)
    for s in (1, -1):
        body = safe_sub(body, bx(X_D1B[0] - 1, X_D1B[1] + 1, s * 8.8, s * (RYT - 0.05), -9.0, -2.0), 'front bulkhead wire window')
        body = safe_sub(body, bx(X_D2[0] - 1, X_D2[1] + 1, s * 7.0, s * (RYT - 0.05), -9.3, -2.0), 'rear bulkhead wire window')
    body = safe_sub(body, bx(X_D2[0] - 1, X_D2[1] + 1, 1.5, 7.1, -4.7, -2.1), 'rear bulkhead: the B+ wire out sideways over the plate')
    # v37 deck 2: rides on ledges under its edges with lips over them (no grooves in the 2.0 rails); a wedge seat at the front (round 3:
    # 1.6 -> 1.1 over 2 mm) holds it firmly whatever the print; its tail tongues run through slots in the tail cover (round 3: open-ended). Ledge and lip undersides at 45 deg or <= 0.8 overhang (no supports in the frame)
    yo = RYT + 0.3
    for s in (1, -1):
        ledge = bx(D2_FRONT - 1.0, X_TP, s * D2_LEDGE_Y, s * yo, D2_ZLT - 1.2, D2_ZLT)          # 1.2 thick, 0.9 overhang (clears the VTX and BNO085 by 0.2)
        lip = bx(D2_FRONT - 1.0, X_TP, s * D2_LEDGE_Y, s * yo, D2_ZLB, D2_ZLB + 1.2)
        # round 3 (review S9, ceilings no plate support reaches): 45 deg webs under the lip's root (0.3, clear of deck 2's edge) and
        # under the ledge (its full 0.9, except over the BNO085 at the tail), so they print as 0.6 and 0 overhangs
        lip = lip + prism_yz([(s * (RYT + 0.01), D2_ZLB + 0.01), (s * (RYT - 0.3), D2_ZLB + 0.01), (s * (RYT + 0.01), D2_ZLB - 0.3)], D2_FRONT - 1.0, X_TP)
        ledge = ledge + prism_yz([(s * (RYT + 0.01), D2_ZLT - 1.19), (s * D2_LEDGE_Y, D2_ZLT - 1.19), (s * (RYT + 0.01), D2_ZLT - 1.2 - (RYT - D2_LEDGE_Y))], D2_FRONT - 1.0, LAY["bno085"][0] - 0.6)
        body = body + ledge + lip
        xw0, xw1 = D2_FRONT, D2_FRONT + D2_WEDGE
        ya, yb = sorted((s * D2_LEDGE_Y, s * yo))
        body = body + prism_xz([(xw1, D2_ZLT - 0.1), (xw0, D2_ZLT - 0.1), (xw0, DECK2 - 1.2 + 0.05), (xw1, D2_ZLT)], ya, yb)       # wedge: ledge rises
        body = body + prism_xz([(xw1, D2_ZLB + 0.1), (xw0, D2_ZLB + 0.1), (xw0, DECK2 - 0.05), (xw1, D2_ZLB)], ya, yb)            # wedge: lip comes down
        side = Plane.XY.offset(D2_ZLT - 0.1) * Polygon((xw1, s * RYT), (xw0, s * (DECK2_Y + 0.05)), (xw0, s * yo), (xw1, s * yo), align=None)
        body = body + extrude(side, amount=D2_ZLB - D2_ZLT + 0.2)                                                              # wedge: sides close in
        body = body + bx(D2_FRONT - 1.3, D2_FRONT, s * 8.6, s * yo, D2_ZLT - 1.0, D2_ZLB + 1.2)                               # front stop
    # v37 deck 1: its edges run under lips on the rails (x 58.7..127.9, the VTX and INA219 leave the deck's edges free); the TPU cell
    # clamps push it up against them (the reaction stays near the rails, so the deck does not bow up under the VTX)
    for s in (1, -1):
        body = body + bx(D1_LIP[0], D1_LIP[1], s * D1_LIP[2], s * yo, DECK1 + D1_UP, DECK1 + D1_UP + 1.2)
    y_st = 9.5                                                                             # round 11: the end stops begin here (were at 8.8: a cell going in from above, 9.33 half wide, hit them by 0.5; nobody had checked that way in)
    for xm, s in CELL_PADS:                                                                # seat for each TPU cell clamp on the rail face: two end
        zb_, zt_ = DECK1 - 1.2 - 1.8 + D1_UP, DECK1 - 1.2 - 0.1                             # stops (x) and a wall behind it (takes its outward push); 0.1 under the deck going in
        for d in (-1, 1):
            xa = xm + d * (PAD_L / 2 + 0.3); xb = xa + d * 1.6
            body = body + bx(xa, xb, s * y_st, s * yo, zb_, zt_)
            body = body + prism_yz([(s * (RYT + 0.01), zb_ + 0.01), (s * y_st, zb_ + 0.01), (s * (RYT + 0.01), zb_ - (RYT - y_st))], *sorted((xa, xb)))   # round 3: 45 deg under
        body = body + bx(xm - PAD_L / 2 - 0.4, xm + PAD_L / 2 + 0.4, s * (PAD_Y[2] + 0.05), s * yo, zb_, zt_)
        body = body + prism_yz([(s * (RYT + 0.01), zb_ + 0.01), (s * (PAD_Y[2] + 0.05), zb_ + 0.01), (s * (RYT + 0.01), zb_ - (RYT - PAD_Y[2] - 0.05))], xm - PAD_L / 2 - 0.4, xm + PAD_L / 2 + 0.4)
    body = body + (bx(X_D1B[0], X_D1B[1], -7.0, 7.0, DECK1 - 1.2, DECK1 + 1.7))                # lip over the deck's front tongue (1.2 over the slot)
    body = safe_sub(body, bx(X_D1B[0] - 0.3, X_D1B[1] + 0.5, -5.0 - FIT["slide"], 5.0 + FIT["slide"], DECK1 - 1.2 - 0.4, DECK1 + D1_UP + 0.2), 'deck tongue slot (round 3: 0.4 under, 0.2 over the deck pushed up)')
    body = safe_sub(body, bx(X_D2[0] - 0.3, X_D2[1] + 0.3, -RY - 0.5, RY + 0.5, DECK1 - 1.35, DECK1 - 1.1), 'rear bulkhead top 0.15 under deck 1')
    body = safe_sub(body, R11.seat_cuts(X_D1B[1], X_SEAT, SEAT_TOP), 'round 11: pocket of the battery spring, its way in from above, its wire to the left')
    body = safe_sub(body, R11.rear_cuts(X_D2[0]), 'round 11: pocket of the soft bridge')
    # v37: the holder's well, foot pocket, insert hole and the wire channel are cut last (OCC re-filled the well in a later cut)
    sl = FIT["slide"]
    # round 6: up to the can's top (z 1.0) the well takes the whole holder; above it only the holder's two side plates: between them the
    # knuckle's own walls run down and hold the motor's gear box in x (0.2 a side over 17 mm: they take the leg's torque, not the holder)
    body = safe_sub(body, bx(X_LCR[0] - sl, X_LCR[1] + sl, -HOLD_W - sl, HOLD_W + sl, KZ - 1, KN_BOT + 0.5), 'holder well')
    for s in (1, -1):
        body = safe_sub(body, bx(X_LCR[0] - sl, X_LCR[1] + sl, s * (KN_Y - 0.1), s * (HOLD_W + sl), KN_BOT, HOLD_ZT + sl), 'holder well: the side plates')
    # (the lead-in is the 0.8 chamfer round the holder's top edges: the holder goes into its well top first)
    x0_, x1_, fy_ = HOLD_FOOT
    body = safe_sub(body, bx(NOSE_GX + 0.7, x1_ + 0.5, -fy_ - sl, fy_ + sl, KZ - 1, HOLD_FZ[1] + sl), 'holder foot pocket (open to the nose face, from the seat groove)')
    body = safe_sub(body, cylz(P["INS_D"], P["INS_L"] + 0.8, HOLD_FZ[1] + sl - 0.01, x=HOLD_SCREW[0], y=HOLD_SCREW[1]), 'holder insert hole')   # 0.8 melt room: 1.2 under the camera lead hole
    zh = -(P["HOOK_B"][3] - FIT["slide"])                                                   # top of the belly hooks' channels
    body = safe_sub(body, bx(X_NOSE + 1.5, X_FILL + 0.4, -RYT + 0.05, -9.0, zh + 1.2, -1.0), 'right wire channel (camera, motor leads): 1.2 above the belly hooks, 1.2 wall to the holder well')
    # v37 MOTOR LEAD PASSAGE (both worm N20s): the wires never cross the belly cover's hook path (v36 led them out at z -15 beside the
    # hooks): leg N20 out of the back of the holder's slot, deploy N20 forward under its cradle's front wall, up a slot in the filled
    # front block behind the holder (|y| < 2.2) and across into the right channel above the hooks. Round 6: under the deploy N20 and from
    # there to the passage the frame's floor is OPEN (the motor's back end needs the room): the leads are laid in from below, the belly
    # cover closes it
    body = safe_sub(body, bx(X_LCR[1] + sl - 0.01, 42.5, -2.2, 2.2, KZ - 1, zh + 6.1), 'lead passage: up behind the holder (2.7 x 5.8, four 28 AWG)')
    body = safe_sub(body, bx(42.4, X_DPK[0] + 0.1, -2.2, 2.2, KZ - 1, -15.9), 'lead passage: forward from under the deploy N20 (open below)')
    body = safe_sub(body, bx(*X_DPK, -DM_WY, DM_WY, KZ - 1, DM_END), 'window under the deploy N20 (its bump, tabs and leads)')
    body = safe_sub(body, bx(X_LCR[1] + sl - 0.01, 42.5, -9.1, 2.2, zh + 1.2, zh + 6.1), 'lead passage: across to the right channel (2.7 x 4.9; round 7: 1.4 higher)')
    for s in (1, -1):                                                                      # the holder well meets the belly hooks' channel below their top
        ya, yb = sorted((s * (HOLD_W + sl - 0.01), s * (P["HOOK_B"][0] - FIT["slide"] + 0.01)))
        body = safe_sub(body, bx(X_LCR[0] - sl, X_LCR[1] + sl, ya, yb, KZ - 1, zh + 0.1), 'holder well into the hook channel (no 0.25 sliver)')
    body = safe_sub(body, bx(X_NOSE + 1.5, X_NOSE + 4.0, -9.05, 0.0, -4.5, -0.7), 'camera lead passage into the right channel (roof 1.2 under the fill top)')
    return body

# stations and small features
RING_XS = (69.2, 90.07, 108.37, 129.24)                      # the cells' saddles (round 11: they stay where they were, the cells are 1.2 further forward)
CAP_HOLES = ((38.5, DZ - 1.7),)                              # one M3 x 8 per cap (it only clamps); round 6: 2.2 of wall to the leg coupler's groove, 1.2 from the peg's pocket to the stop face
CAP_PINS = ((38.5, DZ - 1.7), (34.7, DZ - 3.4))                    # bosses on the cap's inner face in pockets in the lobe: they carry the load (round 6: both inside the lobe's face; round 8: the second Ø4.0 and lower, 1.2 under the leg coupler's groove)
CAP_PIN_D = (5.8, 4.0)
LID_Y = 10.95                                                # deploy lid half width
LID_ZB = DZ + P["N20_SH"] + 0.05                             # round 6: the lid's front half is a flat plate 0.05 over the deploy N20 (z 15.05, no hump)
LID_Z = LID_ZB + 1.2                                         # its top (0.25 under the leg's bridge channel)
LID_ZB2, LID_X1 = 13.85, 56.7                                # its rear half steps down (under the leg's blade) behind the motor: underside z, x where the slope starts
LID_TX = 40.4                                                # its two front tongues' tips
LID_TG = (5.3, 7.35, 1.6)                                    # v37: the lid's two front tongues |y| from, to, thickness (v36: 1.75 x 1.2 tabs that snapped
                                                             # under supports; now 2.05 x 1.6 and printed flat on the bed; the worm box and the leg's cheeks fix the width)
# v37 TRAYS (the builder's wish): generous slides, then held firmly without a click
DECK2_Y = 10.85                                              # deck 2 half width (0.3 to the rail faces)
D2_LEDGE_Y = 10.25                                           # inner edge of the ledges under and the lips over deck 2's edges (outboard of the VTX)
D2_FRONT = 58.0                                              # deck 2's front stop; a wedge seat over x 58..60 closes the slot to 1.1 (deck 1.2)
D2_WEDGE = 2.0                                               # v37 round 3 (review S2): 2 long (v37 6): the seat moves 4 mm per mm of deck thickness, not 12 (7 deg a face, still self-locking)
D2_ZLT, D2_ZLB = DECK2 - 1.2 - 0.1, DECK2 + 0.3              # ledge top 0.1 under the deck, lip underside 0.3 over it
D2_X = (D2_FRONT + 0.4, X_TP - 1.6)                          # deck 2 as seated (the wedge holds a 1.2 deck at x 58.4; tail 1.6 short of the cover: round 3, the cover never pushes it)
DECK1_Y = RYT - FIT["deck1_side"]                                               # deck 1 half width (0.15 to the rail faces; its edges run under the rail lips)
D1_LIP = (X_D1B[1], 127.9, 10.4)                             # deck 1 edge lips on the rails: x from, x to (the BNO pocket starts at 128.0), inner |y|
D1_X = (X_D1B[0] - 0.1, X_TP - 0.3)                          # deck 1: tongue tip 0.2 short of the slot end, tail 0.3 short of the cover
TONGUE_1 = {1: (5.6, 9.2), -1: (5.6, 8.0)}                   # deck 1's two tail tongues (|y|, per side) into pockets in the tail cover (round 4: both 1.4 further out, clear of the line window's flare)
                                                             # round 7: the right one 1.2 narrower: the capacitor's wires come up beside it
D1_NOTCH = (154.0, 8.0)                                      # round 7: deck 1's right tail corner ends here (x from, |y| from): the way up for wires 47 and 48
TONGUE_2 = (DECK2_Y - 2.0, DECK2_Y)                          # deck 2's two tail tongues (|y|; round 3, review M6: 2.0 wide, v37 1.65)
TONGUE_L = 1.5                                               # tongue length past the cover's inner face (deck 1's pockets 2.0 deep; deck 2's run through the cover)
D1_UP = FIT["slide"]                                         # v37 round 3 (review S1): deck 1 slides in 0.3 under the rail lips; the TPU clamps then push it up 0.3 against them
CELL_PADS = ((82.135, -1), (119.305, 1))   # TPU cell clamps: (x centre, side): cell 1 right (the BMS is left), cell 2 left
PAD_L, PAD_Y, PAD_ZT = 20.0, (7.1, 8.6, 10.15), -4.6          # length; |y| blade inner, blade outer, base outer; blade foot z. Round 9 (the builder: a print is never perfect): the blade bites 0.80 into
                                                             # the cell (was 0.45) and is 1.5 thick (was 1.8): the same push (about 6 N), but it still pushes with 0.4 of print error (the old one hardly did)

def flute_lips(rho=1.5):
    """the front block part of the flute (x 19.5..X_FL, walls at |y| w_flute(X_FL), skin r 21): its lips rounded r 1.5 (prism along x)"""
    w = w_flute(P["X_FL"]); zc = math.sqrt(R * R - w * w)
    yc = w + rho; zf = math.sqrt((R - rho + 0.03) ** 2 - yc * yc)   # v37: 0.03 proud of tangent (a tangent cut leaves OCC hairline gaps)                          # fillet centre (tangent to the wall and the skin)
    a_s = math.atan2(zf, yc); arc = [(yc + rho * math.cos(a), zf + rho * math.sin(a)) for a in np.linspace(a_s - 0.12, math.pi + 0.12, 24)]
    ys, zs = arc[0][0] * (R + 2.0) / R, arc[0][1] * (R + 2.0) / R
    pts = [(w - 0.3, arc[-1][1]), (w - 0.3, zc + 2.0), (ys, zs)] + arc
    out = None
    for s in (1, -1):
        sol = prism_yz([(s * y, z) for y, z in pts], X_NOSE - 0.5, P["X_FL"] - 0.2)
        out = sol if out is None else out + sol
    return out

DECK_SCREW_Y = 6.5                    # cap boss / insert stations (x, z) on the lobes
TP_SCREW_Y, TP_SCREW_Z = 14.85, 3.4                        # v37 round 3: tail cover screws into inserts in the tail blocks (v37 round 1-2: in the old tie bar's bosses)
# round 8 (second independent review; JST's own drawing eXH.pdf): the XH headers are 5.75 THICK x 7.4 / 9.9 wide x 7.0 tall (v37 had 5.0 thick and 5.75
# deep: they would not have gone in), a plugged-in plug's back is 9.8 over the header's base, its last 0.8 a FLANGE as big as the header.
# Both headers stand on their narrow ends on the bay floor, the side with the two slots toward the MIDDLE, inside the belly hooks' path
JST = {"jst_loop": (1.05, 6.8, -17.2, -9.8), "jst_charge": (-6.8, -1.05, -17.2, -7.3)}   # y0, y1, z0, z1; 1.2 to the hooks' channel (|y| 8.05), 2.1 between the two, 1.2 of floor over the belly cover
JST_X = (150.0, X_TP + 1.0)                                     # header body x: 6.0 deep in the frame, its last 1.0 stands in the tail cover's opening: the plug's back is at x 159.8, 0.2 inside the pusher face
JST_PIN_Y = 6.8 - 2.35                                          # the pins' |y| (2.35 from the side without slots), 2.5 apart in z from 2.45 over the narrow end
# v37 round 4 LINE TIE (the builder's wish: no screw for the rope, a smooth way round, no force into a sharp corner;
# round 4 review N1: round 3's vertical U had 1.4 over the bar
# under deck 1, so nothing could be threaded round it). The line runs round a HORIZONTAL U-shaped tunnel in a TIE BLOCK on the frame's
# centre line at the tail: a half torus (centreline r 4.4 round a vertical axis in the frame's aft face, bore 2.8) whose two mouths open
# in the aft face at y +-4.4, both bell-mouthed r 1.5. The material inside the U is a Ø6.0 POST joined to the block above and below over
# the whole half-disc (its roots are the tunnel's own r 1.4 round). The tail cover's window (11.0 x 3.2, inside the launcher pusher's
# Ø14 hole) shows both mouths: a curved threader (printed on the coupon plate, or a paperclip
# bent on the coupon's former) is turned through the tunnel round the post's axis, its tip comes out of the other mouth in sight, and
# pulls the line after it. Load path: line -> post -> block -> bay floor (JST block, r 3 fillets) -> rails and keel. No screw, no pin.
TIE_YC, TIE_ZB, TIE_R = P["TIE_Y"], P["TIE_Z"], P["TIE_R"]       # the U's axis (in the aft face) and centreline radius
TIE_RT = P["TIE_BORE"] / 2                                        # tunnel radius
TIE_RP = TIE_R - TIE_RT                                           # the post's radius (the tunnel's inner wall)
TIE_W = P["TIE_W"]                                                # block half width
TIE_TOP = DECK1 - 1.2 - 0.3                                       # block top 0.3 under deck 1
JST_BLK = (148.4, -7.3)                                           # JST block front x (= the tie block's front), top z
assert TIE_ZB + TIE_RT + 1.2 <= TIE_TOP and X_TP - TIE_R - TIE_RT - 1.2 >= JST_BLK[0] and TIE_YC + TIE_R + TIE_RT + P["TIE_MOUTH_R"] + 0.8 <= TIE_W

def flare_x(x_face, d, yc, zc, w, h, rr, rho, n=6):
    """cutter that rounds (radius rho) the edge where a rounded-rectangle opening (axis x, w across y, h along z, corner radius rr)
    meets the face at x_face; d = +1 if the material lies at x > x_face. A loft through n + 1 offset sections, plus 0.5 outside"""
    secs = []
    for k in range(n + 1):
        ph = math.pi / 2 * k / n
        t, o = rho * (1 - math.sin(ph)) + (0.02 if k == 0 else 0.0), rho * (1 - math.cos(ph))
        pl = Plane(origin=(x_face + d * t, yc, zc), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        secs.append(pl * RectangleRounded(w + 2 * o, h + 2 * o, rr + o))
    try:
        sol = loft(secs)
    except Exception as e:
        print("  flare loft failed:", str(e)[:60]); return None
    pl = Plane(origin=(x_face, yc, zc), x_dir=(0, 1, 0), z_dir=(-d, 0, 0))
    return sol + extrude(pl * RectangleRounded(w + 2 * rho, h + 2 * rho, rr + rho), amount=0.5)

def tie_block():
    """the tie block (added to the frame): x JST_BLK[0]..X_TP, |y - TIE_YC| <= TIE_W, from 0.3 into the JST block up to 0.3 under deck 1;
    top and front edges r 1.0; r 3 fillets into the JST block's top at both sides (its front and aft faces run flush with the JST block's)"""
    zt, y0, y1 = TIE_TOP, TIE_YC - TIE_W, TIE_YC + TIE_W
    blk = bx(JST_BLK[0], X_TP, y0, y1, JST_BLK[1] - 0.3, zt)
    ed = [e for e in blk.edges() if e.center().X < X_TP - 0.05 and e.center().Z > JST_BLK[1] + 0.05 and
          (abs(abs(e.center().Y - TIE_YC) - TIE_W) < 1e-3 or abs(e.center().Z - zt) < 1e-3)]
    blk = safe_fillet(blk, ed, 1.0, "tie block top and front edges")
    rf = 3.0
    for s in (1, -1):                                                                       # r 3 root fillets (concave) into the JST block top
        yw, z0 = TIE_YC + s * TIE_W, JST_BLK[1]
        prof_f = [(yw - s * 0.3, z0 - 0.3), (yw - s * 0.3, z0 + rf)] + [(yw + s * (rf - rf * math.cos(a)), z0 + rf - rf * math.sin(a)) for a in np.linspace(0.0, math.pi / 2, 16)] + [(yw + s * rf, z0 - 0.3)]
        blk = blk + prism_yz(prof_f, JST_BLK[0], X_TP)
    return blk

def tie_tunnel_section(r_c, rt, zc, grow=0.0):
    """the tunnel's section in its radial plane: a circle (r rt + grow) centred at radius r_c, height zc, with a 45 deg TEARDROP roof
    (round 4 review: the frame prints belly down, so the 180 deg crown would print unsupported), its peak cut flat 1.2 under the tie
    block's top. The line bears only on the post side, below the roof: that stays round"""
    r = rt + grow; c45 = r * math.sqrt(0.5); hp = r * math.sqrt(2.0)
    ht = min(hp, TIE_TOP - 1.2 - zc); hw = max(hp - ht, 0.05)
    roof = Polygon((-c45, c45), (c45, c45), (hw, ht), (-hw, ht), align=None)
    return Pos(r_c, zc) * (Circle(r) + roof)

def tie_cuts():
    """the U tunnel: the teardrop section revolved 180 deg round the vertical axis at (X_TP, TIE_YC), the half ahead of the aft face,
    run 1.0 straight out past the face at both ends; the two mouths bell-mouthed r 1.2 in the aft face"""
    sec = Plane.XZ * tie_tunnel_section(TIE_R, TIE_RT, TIE_ZB)
    tor = _bd.revolve(sec, axis=Axis.Z, revolution_arc=180)                 # angles 0..180 (from +x through +y)
    tor = Pos(X_TP, TIE_YC, 0) * Rot(0, 0, 90) * tor                         # now from +y through -x to -y: the half at x < X_TP
    out = tor
    for s in (1, -1):
        ends = Plane(origin=(X_TP - 0.3, TIE_YC + s * TIE_R, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * tie_tunnel_section(0.0, TIE_RT, TIE_ZB)
        out = out + extrude(ends, amount=1.3)                                 # (0.3 into the bend: a coincident teardrop face failed the union)
        fl = flare_x(X_TP, -1, TIE_YC + s * TIE_R, TIE_ZB, 2 * TIE_RT, 2 * TIE_RT, TIE_RT - 0.01, P["TIE_MOUTH_R"])
        if fl is not None: out = out + fl
    return out

TB_EXT_X, TB_EXT_Z = 146.0, (0.0, 7.0)                            # the tail blocks run forward to x 146.0 round the tail cover's inserts (bottom 45 deg from z 0)
CAP_X = 143.5                                                   # the 470 uF capacitor stands in a press cup on the bay floor
HOLD_W = 7.5                                              # holder half width (|y|): the N20 (10 wide) + pocket + 2.2 walls
HOLD_ZT = LZ - 6.2                                        # holder's top
HOLD_FOOT = (X_NOSE + 0.3, X_LCR[0] + 0.01, 4.4)          # foot under the front block: x from (0.3 behind the nose), x to, |y| half width
HOLD_SCREW = (23.0, 0.0)                                  # (x, y) of the holder's M3 x 8, upward into an insert in the front block fill
HOLD_FZ = (KZ, KZ + 4.4)                                  # foot z (4.4: a counterbored cap screw head 3.2 + 1.2 under it)

def roll_env(dr):
    """the lower tail envelope (r 21, edge r 6 from x 154) offset inward by dr (the belly cover's inner skin, the frame under it)"""
    rr = 6.0 - dr
    prof = [(140.0, 0.0), (140.0, R - dr)] + [(L - 6.0 + rr * math.sin(a), R - 6.0 + rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(L - 6.0 + rr, 0.0)]
    sol = _bd.revolve(Plane.XZ * Polygon(*prof, align=None), axis=Axis.X, revolution_arc=360)
    return sol & bx(139, L + 1, -30, 30, -30, 0.0)

def tail_env():
    """tail-end envelope: Ø42 to x 160 with the top edge rounded r 2.5 and the lower edge r 6 (revolved halves)"""
    def half(rr, top):
        n = 16; pts = [(0.0, 0.0), (L - rr, 0.0)]
        pts += [(L - rr + rr * math.sin(a), R - rr + rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, n)][::-1][::-1]
        prof = [(0.0, 0.0), (0.0, R)] + [(L - rr + rr * math.sin(a), R - rr + rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, n)] + [(L, 0.0)]
        sol = _bd.revolve(Plane.XZ * Polygon(*prof, align=None), axis=Axis.X, revolution_arc=360)
        return sol & bx(-1, L + 1, -30, 30, 0, 30) if top else sol & bx(-1, L + 1, -30, 30, -30, 0)
    return half(2.5, True) + half(6.0, False)
print("tail envelope ...", flush=True)
TAIL_ENV = tail_env() + bx(-5, 0.5, -40, 40, -40, 40)

FLUTE_LIPS = flute_lips()
print("frame ...", flush=True)
frame = build_frame()
add("frame", frame, "hull", "#555d6b", material="PPA-CF", print_dir="z", explode=(0, 0, 0),
    orient="belly down on the keel flat (z -20), 100 % infill: layers in x-y, so the tow (x), the rail and keel bending and the bridge spans (y) run in the layers; stop faces 53 deg (deploy) and 60 deg (fold) print without support; tree supports only under the lobes' lower faces",
    note="One-piece PPA-CF frame: two flat side rails (|y| %.2f..%.2f, 2.0 thick; 1.5 below z -10: the flanks between the pods) with hook lips for the covers and the drill lead slots, a keel with 45 deg chamfers and four cell saddles, the front block (righting-leg knuckle, side pockets, coupler bores, far-rest flute, the camera tube and the nose seat), two LOBES (deploy stop faces about 11 to 18.5 from the pivot for the arm horns, fold stops, cap seats with heat-set inserts), the deploy N20 cradle with U-slot journals (inner axle bearing), contact bulkheads, the JST block (bay floor) with the TIE BLOCK on it (round 4: the line runs round a Ø%.1f post through a U tunnel, bore %.1f, threaded from outside through the tail cover's window), tail blocks with the tail cover's inserts" % (RYT, WY, 2 * TIE_RP, P["TIE_BORE"]))

# ================================================================== TAIL COVER (PPA-CF): pusher face, the line's guide holes, USB-C window; two screws
def hole_round(x_face, d, y, z, rh, rho, n=16):
    """cutter that rounds a hole's edge (axis x, radius rh, the face at x_face, d = +1 if the material lies at x > x_face) with radius rho"""
    pts = [(x_face - d * 0.5, 0.0), (x_face - d * 0.5, rh + rho), (x_face, rh + rho)]
    pts += [(x_face + d * t, rh + rho - math.sqrt(max(rho * rho - (rho - t) ** 2, 0.0))) for t in np.linspace(0.0, rho, n)[1:]]
    pts += [(x_face + d * (rho + 0.3), rh - 0.2), (x_face + d * (rho + 0.3), 0.0)]       # (inside the hole: no face on the hole's wall)
    if d < 0: pts = pts[::-1]
    sol = _bd.revolve(Plane.XZ * Polygon(*pts, align=None), axis=Axis.X, revolution_arc=360)
    return Pos(0, y, z) * sol

def build_tail_plate():
    """v37 TAIL COVER (PPA-CF): the flat launcher pusher face, a plain cover on the frame's tail; two M3 x 8 cap screws into inserts
    in the tail blocks (round 3). It carries no tow (the line passes through its window to the frame's tie bar); it closes the
    cover slides, holds the JST headers in (a 0.5 lip over their top rims; round 8: one stepped opening for both plugs) and keeps deck 1 by its tongues (deck 2's tongues pass through)"""
    tp = env42(X_TP, L + 0.1) & TAIL_ENV & bx(X_TP, L + 1, -30, 30, KZ - 1.5, 30)
    def face_chamfer(yc, zc, w, h, rr, d=0.5):
        pl_ = Plane(origin=(L + 0.01, yc, zc), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))
        try:
            return extrude(pl_ * RectangleRounded(w + 2 * d, h + 2 * d, rr + d), amount=d + 0.01, taper=45)
        except Exception as e:
            print("  opening chamfer skipped", str(e)[:40]); return None
    w_, z0_, z1_ = P["TIE_WIN"]                                                           # round 3 (round 4: a horizontal stadium): the window the line
    win_c = (z0_ + z1_) / 2                                                               # threads through to the tunnel mouths (inside the pusher's Ø14 hole;
    tp = tp - (Pos(X_TP - 1, TIE_YC, win_c) * extrude(Plane.YZ * RectangleRounded(w_, z1_ - z0_, (z1_ - z0_) / 2 - 0.01), amount=L - X_TP + 2))   # the line
    for x_, d_, rho_ in ((L, -1, 0.4), (X_TP, 1, 1.0)):                                   # never touches it: edges rounded anyway)
        fl_ = flare_x(x_, d_, TIE_YC, win_c, w_, z1_ - z0_, (z1_ - z0_) / 2 - 0.01, rho_)
        if fl_ is not None: tp = tp - fl_
    # round 4 (threader37): the line threader's tail passes 0.03 from the window's ends where it leaves a mouth (x 156.8, |y| 5.45):
    # the window is 1.0 wider for the cover's first 2.4 (inside the cover only; the outer 1.6 keeps the 11.0 inside the pusher's hole)
    tp = tp - (Pos(X_TP - 0.01, TIE_YC, win_c) * extrude(Plane.YZ * RectangleRounded(w_ + 1.0, z1_ - z0_, (z1_ - z0_) / 2 - 0.01), amount=2.4))
    tp = tp - (Pos(X_TP - 1, 0, ZU) * extrude(Plane.YZ * RectangleRounded(9.6, 3.9, 1.2), amount=10))   # USB-C window
    for s in (1, -1):                                                                     # two M3 x 8, heads under the pusher face
        tp = tp - cylx(P["SCREW_CLR"], 10, X_TP - 2, y=s * TP_SCREW_Y, z=TP_SCREW_Z)
        tp = tp - cylx(6.2, 3.2, L - 3.1, y=s * TP_SCREW_Y, z=TP_SCREW_Z)                     # round 3: a cap head 0.1 under the face (proud, it met base's seat
        tp = tp - Solid.make_cone(P["SCREW_CLR"] / 2 + 0.5, P["SCREW_CLR"] / 2 - 0.01, 0.51, Plane(origin=(L - 3.1 + 0.01, s * TP_SCREW_Y, TP_SCREW_Z), z_dir=(-1, 0, 0)))   # switch rod and yoke); the 0.9 floor is clamped flat on the tail block and the insert (compression only); 0.5 x 45 deg at the hole: a countersunk head seats too
        tp = tp - Solid.make_cone(3.1 + 0.5, 3.1 - 0.01, 0.51, Plane(origin=(L + 0.01, s * TP_SCREW_Y, TP_SCREW_Z), z_dir=(-1, 0, 0)))   # 0.5 x 45 deg
    # round 8: ONE opening for both plugs (no web between them to snap), open at the bottom, its top edge a step (2-pin side lower). The
    # headers stand 1.0 into it (0.25 round them). The LIP over each header's top rim: 0.5 past its edge, 45 deg on both sides (prints without
    # support, inner face down), its tip at x 157.55 to 158.1, so the plug's flange (x 159.0 to 159.8, as wide as the header) goes home behind it
    xe_ = JST_X[1] + 0.05
    for nm_, (y0, y1, z0, z1) in JST.items():
        ya_, yb_ = (0.0, y1 + 0.25) if y1 > 0 else (y0 - 0.25, 0.0)
        tp = tp - prism_xz([(X_TP - 1.0, z1 + 0.25), (xe_ - 0.25, z1 + 0.25), (xe_ + 0.5, z1 - 0.5), (X_TP + 2.1, z1 - 0.5), (X_TP + 3.0, z1 + 0.4), (L + 1.0, z1 + 0.4),
                            (L + 1.0, KZ - 6.0), (X_TP - 1.0, KZ - 6.0)], ya_, yb_)
    for s_ in (1, -1):                                                                     # round 8: the two points beside the opening's foot cut blunt (45 deg, from 2 up)
        tp = tp - prism_yz([(s_ * 6.9, -17.75), (s_ * 10.9, -21.75), (s_ * 6.9, -21.75)], X_TP - 1.0, L + 1.0)
    for (yc, zc, w, h, rr) in [(0.0, ZU, 9.6, 3.9, 1.2)]:                                  # v37: the USB window only (the JST openings run into the r 6 roll)
        fc = face_chamfer(yc, zc, w, h, rr)
        if fc is not None: tp = tp - fc
    for s in (1, -1):                                                                     # pockets for the decks' tail tongues
        tp = tp - bx(X_TP - 1, X_TP + TONGUE_L + 0.5, s * (TONGUE_1[s][0] - 0.3), s * (TONGUE_1[s][1] + 0.3), DECK1 - 1.2 - 0.3, DECK1 + D1_UP + 0.2)
        tp = tp - bx(X_TP - 1, L + 1, s * (TONGUE_2[0] - 0.3), s * (TONGUE_2[1] + 0.3), DECK2 - 1.2 - 0.2, DECK2 + 0.2)   # round 3 (S2): through (deck 2's seat varies)
        fc_ = face_chamfer(s * (TONGUE_2[0] + TONGUE_2[1]) / 2, DECK2 - 0.6, TONGUE_2[1] - TONGUE_2[0] + 0.6, 1.6, 0.3)
        if fc_ is not None: tp = tp - fc_
    tp = tp - R11.cover_cut(X_TP - 1.0, L + 1.0)                                          # round 11: the opening goes 4.5 further out beside the ON socket only: the slot for the key's finger
    for c in LEGCUT[-1:]:
        tp = tp - c
    tp = tp - (cylx(2 * 23.0, 3.0, X_TP - 1.0) - Solid.make_cone(R - 0.7 - 1.0, R - 0.7 + 2.0, 3.0, Plane.YZ.offset(X_TP - 1.0)))   # leading edge 0.7
    return tp

# ================================================================== COVERS (PETG): slide on from the tail along the rails' hook lips
def cover_shell(top, x0, x1):
    """the cover's crown (1.2 PETG) between the rails' outer faces, its two long outer edges r 1.0"""
    s_ = 1 if top else -1; yw = WY - FIT["cover_side"]
    sh = (cylx(2 * R, x1 - x0, x0) - cylx(2 * (R - P["COVER_T"]), x1 - x0 + 2, x0 - 1)) & bx(x0, x1, -yw, yw, 0.0, s_ * 30.0)
    ed = [e for e in sh.edges() if abs(e.position_at(0).X - e.position_at(1).X) > 1.0 and abs(abs(e.center().Y) - yw) < 1e-3
          and abs(math.hypot(e.center().Y, e.center().Z) - R) < 0.05]
    return safe_fillet(sh, ed, 1.0, "cover long edges")

def end_chamfer(x_end, front, d=0.4):
    """cutter: 45 deg chamfer d on the outer skin edge of a cover end at x_end (front: the end faces -x)"""
    if front:
        cone = Solid.make_cone(R - d - 1.0, R - d + 1.4, 2.4, Plane.YZ.offset(x_end - 1.0))
        return cylx(2 * 23.0, 2.4, x_end - 1.0) - cone
    cone = Solid.make_cone(R - d + 1.4, R - d - 1.0, 2.4, Plane.YZ.offset(x_end - 1.4))
    return cylx(2 * 23.0, 2.4, x_end - 1.4) - cone

def build_cover(top):
    s_ = 1 if top else -1
    x0 = X_TC - 3.0 if top else X_NOSE + 0.15                                                # belly: runs to the TPU nose (0.15 gap)
    x1 = X_TP - 0.15
    sh = cover_shell(top, x0, x1) & TAIL_ENV
    if not top:
        sh = (sh + ((cylx(2 * (R - P["COVER_T"]) + 0.2, x1 - 150.0, 150.0) & bx(150.0, x1, -(WY - FIT["cover_side"]), WY - FIT["cover_side"], -30, 0.0)) & TAIL_ENV)) - roll_env(1.2)   # 1.2 through the tail roll
    zc_ = math.sqrt((R - P["COVER_T"]) ** 2 - (WY - FIT["cover_side"]) ** 2)                               # v37: the edge's inner corner at the rail (49 deg, exposed on
    for s in (1, -1):                                                                        # the flank) gets a 45 deg cut: no knife edge on the joint line
        sh = sh - prism_yz([(s * (WY + 0.1), s_ * (zc_ + 0.95)), (s * (WY + 0.1), s_ * 12.5), (s * (WY - 1.05), s_ * 12.5), (s * (WY - 1.05), s_ * (zc_ - 0.1))], x0 - 1, x1 + 1)
    sh = sh - end_chamfer(x0, True, 0.4 if top else 0.8)     # v37 round 2: the belly cover's lead-in 0.8 (r 20.2), under the nose's chamfered rim (r 20.4)
    if top: sh = sh - end_chamfer(x1, False)               # (the belly cover's tail end stays full: the tail plate's leading edge is chamfered below it)
    hy0, hy1, hy2, hz0, hz1 = P["HOOK_T"] if top else P["HOOK_B"]
    hx0 = X_TC + 0.15 if top else X_NOSE + 2.0                                               # round 3 (review M2): the top hooks start 0.15 behind the lid's rear tabs: the lid can't slide back
    hx1 = X_TP - 3.5 if top else X_TP - 7.6                                                  # top: clear of the deck's rear hook and the JST bracket
    toe = [(hy0, hz0), (hy2, hz0), (hy2, hz1), (hy0, hz1)] if top else [(hy0, hz1), (hy2, hz1), (hy2, hz0), (hy0 + 0.8, hz0), (hy0, hz0 + 0.8)]
    for s in (1, -1):
        sz0 = hz0 if top else hz0 + 0.8                                                     # (belly: the stem starts under the toe's chamfer)
        stem = prism_yz([(s * hy0, s_ * sz0), (s * hy1, s_ * sz0), (s * hy1, s_ * 21.0), (s * hy0, s_ * 21.0)], hx0, hx1) & cylx(2 * (R - P["COVER_T"]) + 0.4, L, 0)
        tp_ = prism_yz([(s * y, s_ * z) for y, z in toe], hx0, hx1)
        hk = stem + tp_
        for xe, d in ((hx0, 1), (hx1, -1)):                                                  # round 3 (review M7): both ends of each hook 45 deg x 0.8
            ya_, yb_ = sorted((s * (hy1 - 0.01), s * (hy2 + 1.0)))                          # on the toe's tip (plan) and its face toward the lip
            za_, zb_ = sorted((s_ * (hz0 - 0.01), s_ * (hz1 + 0.01)))                       # (side): no square corner to catch a lip
            hk = hk - prism_xy([(xe - d * 1.0, s * (hy2 - 1.8)), (xe - d * 1.0, s * (hy2 + 1.0)), (xe + d * 1.8, s * (hy2 + 1.0))], za_, zb_)
            zf_ = s_ * hz1
            hk = hk - prism_xz([(xe - d * 1.0, zf_ - s_ * 1.8), (xe - d * 1.0, zf_ + s_ * 1.0), (xe + d * 1.8, zf_ + s_ * 1.0)], ya_, yb_)
        sh = sh + hk
    if top:
        fill = (LEGFILL + PADFILL) & bx(X_TC, X_TP - 0.15, -(P["HOOK_T"][0] - FIT["slide"]), P["HOOK_T"][0] - FIT["slide"], 0, 30)
        fill = fill + (PADFILL & bx(X_TB + 0.15, X_TP - 0.15, -(WY - FIT["cover_side"]), WY - FIT["cover_side"], 0, 30))        # the pad recess floor over the rails (no hole beside it); v37 from X_TB + 0.15: the step down from the shell 1.2 thick (was a 0.45 neck)
        sh = sh + fill
        for c in LEGCUT:
            sh = sh - c
        for s in (1, -1):                                                                    # v37: the pad floor's outer edge underneath (48 deg)
            sh = sh - bx(X_TB, X_TP, *sorted((s * 12.7, s * 13.3)), 0, 12.25)                # gets a flat at z 12.25
    return sh

def build_hatch():
    """deploy lid (PETG): the floor between the rails under the folded leg's bridge, over the deploy N20 (0.25: a pocket over the worm box). It
    rests on ledges on the rails, its two front tongues slide under the front block's roof, its two rear tabs sit under the top cover's front
    end (locked when the cover slides on). Round 6: a plain plate 1.2 thick, its rear half a step lower under the leg's blade (v37: 0.45 steps
    over the couplers and a hump over the worm box). It goes on after the drill leads (they pass its two edge notches), the first power-up and
    the deploy couplers (round 7: 0.15 over their flats, it keeps them down in their open journals), before the covers; it carries nothing"""
    x0, x1 = X_FB + 0.15, X_TC - 3.0
    prof = [(x0, LID_ZB), (LID_X1, LID_ZB), (LID_X1 + 2.0, LID_ZB2), (x1, LID_ZB2), (x1, 17.5), (x0, 17.5)]    # its top is cut by the leg's sweep below
    sh = prism_xz(prof, -LID_Y, LID_Y)
    for s in (1, -1):                                                                        # v37: two front tongues 2.05 x 1.6 (beside the worm box,
        sh = sh + bx(LID_TX, x0 + 0.6, s * LID_TG[0], s * LID_TG[1], LID_Z - LID_TG[2], LID_Z)   # inside the leg's cheeks), flat on the bed with the top
        sh = sh + (bx(x1 - 0.01, X_TC, s * 6.0, s * LID_Y, LID_ZB2, LID_Z) & cylx(2 * RIN, 10, x1 - 1))   # rear tabs (under the top cover)
    sh = sh - bx(X_DPK[0] - 4.2, X_DPK[1] + 0.2, -N20_RY - 0.5, N20_RY + 0.5, LID_ZB - 1, LID_ZB + LID_POCK)   # round 7: the pocket over the worm box (4.0 longer: the lid goes on 4 back)
    for c in LEGCUT:
        sh = sh - c
    for s in (1, -1):                                                                        # round 3 (B2): a notch in the lid's edge at the drill
        sh = sh - bx(LEAD_SLOT[0] - 0.2 - 4.0, LEAD_SLOT[1] + 0.9, s * 9.6, s * (LID_Y + 1), LID_ZB2 - 1, 30)   # lead slot: the leads come up past it (4.0 longer: the lid drops in 4.0 back)
        sh = sh - bx(x0 - 1, 47.4, s * 7.6, s * (LID_Y + 1), LID_ZB - 1, 30)                 # v37: the front corners are the leg's cheek pockets
    sh = sh & bx(0, 200, -30, 30, 0, LID_Z)                                                  # flat top (= the print bed)
    return sh

# ================================================================== TPU NOSE (impact tip with the camera window; the putty pocket inside)
def nose_lips(sd, rho=1.5, n_arc=14):
    """cutter that rounds the nose flute's lips r rho: in each x section the corner between the wall |y| = w_flute(x) and the
    cone r(x) = NOSE_R0 + NOSE_K x, lofted along x"""
    ws = []
    for x in np.linspace(-0.6, P["NOSE_L"] + 0.6, 23):
        Rx = P["NOSE_R0"] + NOSE_K * max(x, 0.0); w = w_flute(x)
        zc = math.sqrt(Rx * Rx - w * w); yc = w + rho; zf = math.sqrt((Rx - rho + 0.03) ** 2 - yc * yc)   # v37: 0.03 proud (no tangent knife edge)
        a_s = math.atan2(zf, yc)
        arc = [(yc + rho * math.cos(a), zf + rho * math.sin(a)) for a in np.linspace(a_s - 0.12, math.pi + 0.12, n_arc)]   # crosses the skin and the wall (no tangency)
        push = (arc[0][0] * (Rx + 2.0) / Rx, arc[0][1] * (Rx + 2.0) / Rx)
        pts = [(w - 0.3, arc[-1][1]), (w - 0.3, zc + 2.0), push] + arc
        ws.append(Wire.make_polygon([Vector(x, sd * y, z) for y, z in pts], close=True))
    return Solid.make_loft(ws)

def build_nose():
    nl, r0 = P["NOSE_L"], P["NOSE_R0"]
    outer = Solid.make_cone(r0, R, nl, Plane.YZ)
    outer = safe_fillet(outer, outer.edges().group_by(Axis.X)[0], 1.5, "nose tip")
    xi0, xi1 = W * 1.6, nl
    inner = Solid.make_cone(nose_ri(xi0) - 0.03, nose_ri(xi1) - 0.03, xi1 - xi0 + 0.01, Plane.YZ.offset(xi0))   # round 3 (review S6): 0.12 a side on the seat cone (v37 0.37..0.45)
    body = outer - inner
    cz = P["CAM_Z"]; cw, ch = P["CAM_W"] + 2 * FIT["camera"], P["CAM_H"] + 2 * FIT["camera"]
    tube = rrect_x(cw + 2 * 1.4, ch + 2 * 1.4, CAM_TUBE_X0 - 0.2 - 0.5, 0.5, z=cz, r=1.5)        # round 3: the sleeve runs on to the frame's tube (x 14.8)
    body = body + (tube & outer)
    body = body - bx(P["NOSE_LIP"] + P["CAM_LENS"], nl + 5, -cw / 2, cw / 2, cz - ch / 2, cz + ch / 2)
    body = body - cylx(P["CAM_HOLE"], P["NOSE_LIP"] + P["CAM_LENS"] + 1, -1, z=cz)
    fill = (union_all(leg_cuts(2.2)[:-1]) & outer) - rrect_x(cw + 2 * 1.3 + 0.4, ch + 2 * 1.3 + 0.4, 10, CAM_TUBE_X0 - 0.2, z=cz, r=1.8) - Solid.make_cone(nose_ri(15.0) + 0.05, nose_ri(nl) + 0.05, nl - 15.0 + 0.5, Plane.YZ.offset(14.9))   # solid under the flute, clear of the frame's seat
    body = body + fill
    # round 3 (review M4): the nose is solid above the camera's sleeve up to the flute (v37 left the flute's flared side walls hanging
    # over the hollow: 50 deg overhangs as it prints, tip down); the lower hollow (the putty pocket) stays
    body = body + (bx(xi0 - 0.4, CAM_TUBE_X0 - 0.2, -30, 30, cz + (ch + 2 * 1.4) / 2 - 0.01, 30) & outer)
    body = body - bx(P["NOSE_LIP"] + P["CAM_LENS"], nl + 5, -cw / 2, cw / 2, cz - ch / 2, cz + ch / 2)
    rw_ = lambda x: nose_ri(x) - 0.03                                                        # round 3 (S6, M4): a 45 deg V bead, fused into the
    gx_ = NOSE_GX                                                                            # wall (v37's round bead left a 0.1 slit behind it and
    bead = _bd.revolve(Plane.XZ * Polygon((gx_ - 0.8, rw_(gx_ - 0.8) + 0.5), (gx_ - 0.3, rw_(gx_ - 0.3)), (gx_, rw_(gx_) - FIT["snap"]),   # hung its
                                         (gx_ + 0.9, rw_(gx_ + 0.9)), (gx_ + 1.4, rw_(gx_ + 1.4) + 0.5), align=None), axis=Axis.X, revolution_arc=360) & outer   # front side flat as printed)
    body = body + bead
    for c in leg_cuts(0.3)[:-2] + [flute(0.0)]:                                              # the smooth flute (same walls as the frame's) + tine pockets
        body = body - c
    for sd in (1, -1):                                                                       # the flute's lips r 1.5 (lofted, follows the cone)
        body = body - nose_lips(sd)
    for sd in (1, -1):                                                                       # v37: radial end of the shell over the seat (no knife edge)
        body = safe_sub(body, flute_radial_trim(sd, lambda x: nose_ri(x) + 0.05, x0=14.0, x1=20.5, grow=0.0), 'nose: radial end at the flute')
    zf0 = FL_AX[1] + FL_AX[2] * FL_AX[0] - (R + 0.3); w0 = w_flute(0.0)                     # the flute floor's front edge: 45 deg x 1.2
    body = body - prism_xz([(-1.0, zf0 - 2.2), (1.3, zf0 + 0.1), (1.3, 16.0), (-1.0, 16.0)], -w0, w0)
    return body

# ================================================================== CAPS (PPA-CF): outer axle bearing + pod retention, two bosses in the lobe counterbores
def build_cap(s):
    fd, fgap, fzt = P["LEG_FNG"]                                                            # round 9: the finger: width, gap to the leg coupler's end, top z
    c = arc_prism([(DX, DZ, 5.4), (37.5, DZ - 0.3, 6.6), (LX, LZ, fd / 2 + 1.4)], *sorted((s * CAP_Y0, s * CAP_Y1)))          # 1.3 round the Ø8.2 bore (the arm's shoulder cone sweeps at r 5.55)
    c = yfillet(c, (s * CAP_Y0,), 0.8, "cap inner")                                            # inner face edges r 0.8
    ed = [e for e in c.edges() if all(abs(e.position_at(t).Y - s * CAP_Y1) < 1e-3 for t in (0.0, 0.5, 1.0))]
    c = safe_chamfer(c, ed, 0.8, "cap bed face")                                               # the outer face prints on the bed: chamfer 0.8
    for i_, (xc, zc) in enumerate(CAP_PINS):
        c = c + cyly(CAP_PIN_D[i_], 1.8, *[CAP_Y0 - 1.8 if s > 0 else -CAP_Y0], x=xc, z=zc)
    for (xc, zc) in CAP_HOLES:
        c = c - cyly(P["SCREW_CLR"], 10, -5 + s * CAP_Y0, x=xc, z=zc)
        # round 3 (review M1 + the builder's no-buying rule): a seat for EITHER head: a Ø6.2 counterbore 1.25 deep with 0.5 x 45 deg at the hole
        # (a countersunk M3 x 8 sits on it 0.45 under the face; a cap head on the floor, 1.75 proud: the 3 mm cap has no room for 3.0)
        c = c - cyly(6.2, 1.25 + 0.01, *[CAP_Y1 - 1.25 if s > 0 else -CAP_Y1 - 0.01], x=xc, z=zc)
        c = c - Solid.make_cone(P["SCREW_CLR"] / 2 + 0.5, P["SCREW_CLR"] / 2 - 0.01, 0.51, Plane(origin=(xc, s * (CAP_Y1 - 1.25 + 0.005), zc), z_dir=(0, -s, 0)))
        c = c - Solid.make_cone(3.1 + 0.5, 3.1 - 0.01, 0.51, Plane(origin=(xc, s * (CAP_Y1 + 0.01), zc), z_dir=(0, -s, 0)))   # rim 0.5 x 45 deg
    c = c - cyly(P["CPL_END_D"] + FIT["run"], CPL_OUT - CAP_Y0 + 0.2, *[CAP_Y0 - 0.01 if s > 0 else -CPL_OUT - 0.19], x=DX, z=DZ)   # blind bore on the coupler's Ø8 end
    # round 9 (the builder's wish): a solid FINGER on the cap's inner face lies in the frame's U groove
    # and ends 0.30 outside the leg coupler: the cap's own M3 x 8 keeps the coupler in (v37 had a TPU plug there, held by 0.08 a side of squeeze).
    # 0.3 of air all round in the groove: it locates nothing and carries nothing, so a rough print still fits
    yf_ = LEG_CPL_Y1 + fgap; ya_, yb_ = sorted((s * yf_, s * (CAP_Y0 + 1.0)))
    f_ = arc_prism([(LX, LZ, fd / 2), (LX, LZ + 10, fd / 2)], ya_, yb_) - bx(LX - 9, LX + 9, ya_ - 1, yb_ + 1, fzt, LZ + 20)
    f_ = safe_chamfer(f_, [e for e in f_.edges() if all(abs(e.position_at(t).Y - s * yf_) < 1e-3 for t in (0.0, 0.5, 1.0))], 0.6, "cap finger tip")
    f_ = safe_chamfer(f_, [e for e in f_.edges() if abs(e.center().Z - fzt) < 1e-3 and abs(e.position_at(0).Y - e.position_at(1).Y) > 5], 0.6, "cap finger top edges")
    c = c + f_
    cone_ = Solid.make_cone(fd / 2 + 0.75, fd / 2 - 0.1, 0.85, Plane(origin=(LX, s * (CAP_Y0 + 0.2), LZ), z_dir=(0, -s, 0)))
    c = c + (cone_ - bx(LX - 5, LX + 5, *sorted((s * (CAP_Y0 - 2), s * (CAP_Y0 + 2))), fzt - 0.7, LZ + 9))                    # its root 0.55 x 45 deg (the lobe's edge there is chamfered 0.6)
    return c

# ================================================================== LEG N20 CARRIER (PPA-CF): holds the leg N20 from below, tongues close the stub slots
def build_carrier():
    """v37 leg N20 holder (PPA-CF): it holds the motor from below; slides UP into a snug well in the filled front block (FIT slide, chamfered
    lead-in) and one M3 x 8 through its front foot into a brass insert holds it. Prints on its flat bottom. No small tongues (the leg
    couplers bear on the bore flanks either side of the stub slot)"""
    # round 6 (the motor as it really is: Ø12 across x with flats at y +-5, its box and can the same size, so nothing rests on the holder's
    # top): the can stands on the holder's FLOOR, 0.15 under it, its bump and tabs over a slot; up to z 0.35 four corner walls wrap the
    # round can (x), two 2.2 side plates run on up beside the gear box (y); front and back are open (there the round can leaves 0.2)
    pk = FIT["pocket"]; zf = LZ - (P["N20_L"] - P["N20_SH"]) - 0.20; yp = N20_RY + pk; zg = KN_BOT - 0.15
    lc = bx(X_LCR[0], X_LCR[1], -HOLD_W, HOLD_W, KZ, HOLD_ZT) - bx(X_LCR[0] - 1, X_LCR[1] + 1, -yp, yp, zg, 30)
    lc = lc - (cylz(P["N20_CAN_D"] + 2 * pk, zg - zf + 0.02, zf, x=LX) & bx(0, 100, -yp, yp, -40, 40)) - bx(X_LCR[0] - 1, X_LCR[1] + 1, -2.9, 2.9, zf, zg + 0.01)
    lc = lc - bx(LX - 5.4, X_LCR[1] + 1, -2.2, 2.2, zf - 2.3, zf + 0.01)                    # under the can: bump, tabs, and the leads out of the back (into the lead passage)
    x0, x1, fy = HOLD_FOOT
    foot = bx(x0, x1, -fy, fy, HOLD_FZ[0], HOLD_FZ[1])
    cb = 5.8 + FIT["run"]                                                                 # screw head counterbore, a U-slot open at the front
    foot = foot - cylz(P["SCREW_CLR"], 10, KZ - 1, x=HOLD_SCREW[0], y=HOLD_SCREW[1]) - cylz(cb, 3.2, KZ - 0.01, x=HOLD_SCREW[0], y=HOLD_SCREW[1]) \
        - bx(x0 - 1, HOLD_SCREW[0], HOLD_SCREW[1] - cb / 2, HOLD_SCREW[1] + cb / 2, KZ - 0.01, KZ + 3.2) \
        - Solid.make_cone(P["SCREW_CLR"] / 2 + 0.5, P["SCREW_CLR"] / 2 - 0.01, 0.51, Plane(origin=(HOLD_SCREW[0], HOLD_SCREW[1], KZ + 3.2 - 0.01), z_dir=(0, 0, 1)))   # round 3: 0.5 x 45 deg at the hole (a countersunk M3 x 8 seats too)
    lc = lc + foot
    ztop = HOLD_ZT
    top_e = [e for e in lc.edges() if abs(e.center().Z - ztop) < 1e-3]
    outer = [e for e in top_e if abs(abs(e.center().Y) - HOLD_W) < 1e-3 or min(abs(e.center().X - X_LCR[0]), abs(e.center().X - X_LCR[1])) < 1e-3]
    lc = safe_chamfer(lc, outer, 0.8, "holder top outer edges (lead-in into the well)")
    inner = [e for e in lc.edges() if abs(e.center().Z - ztop) < 1e-3 and abs(abs(e.center().Y) - yp) < 1e-3]
    lc = safe_chamfer(lc, inner, 0.3, "holder pocket rim (lead-in for the N20)")
    # v37: a FLAT bottom at the belly circle's height at the box's sides (z -18.2): it prints on it (v36's r 19.7 bottom left a 4 mm
    # strip on the bed); the screw head stands 1.4 below it, 0.2 over the belly cover as before
    return lc & cylx(2 * RIN, 40, X_NOSE - 1) & bx(0, 200, -40, 40, -math.sqrt(RIN ** 2 - HOLD_W ** 2) + 0.01, 40)

# ================================================================== DECK (PPA-CF): board deck over the cells (clamps them), deck 2 on posts
def build_deck():
    """v37 deck 1 (PPA-CF plate 1.2): over the cells, between the rails; slides in from the tail under the rail lips (x 58.7..127.9),
    its front tongue into the front bulkhead's slot (the stop), its two tail tongues into the tail cover's pockets (no click, no hook).
    The two TPU cell clamps bear on its underside next to the rails: they push the cells down into the keel and the deck up against the lips"""
    x0, x1 = X_D1B[1] + 0.4, D1_X[1]
    d1 = bx(x0, x1, -DECK1_Y, DECK1_Y, DECK1 - 1.2, DECK1)
    d1 = safe_chamfer(d1, [e for e in d1.edges() if abs(e.center().X - x0) < 1e-3 and abs(e.center().Z - (DECK1 - 1.2)) < 1e-3], 0.5, "deck 1 front bottom edge (rides over the cell clamps)")
    d1 = d1 + bx(D1_X[0], x0 + 0.3, -5.0, 5.0, DECK1 - 1.2, DECK1)                           # front tongue (into the front bulkhead's slot)
    for s in (1, -1):
        tg = bx(x1 - 0.01, X_TP + TONGUE_L, s * TONGUE_1[s][0], s * TONGUE_1[s][1], DECK1 - 1.2, DECK1)
        d1 = d1 + safe_chamfer(tg, [e for e in tg.edges() if abs(e.center().X - (X_TP + TONGUE_L)) < 1e-3 and abs(e.position_at(0).Y - e.position_at(1).Y) > 1], 0.4, "deck 1 tongue tip")
    d1 = d1 - bx(D1_NOTCH[0], X_TP + 5, -30, -D1_NOTCH[1], -5, 5)                             # round 7: the right tail corner (wires 47, 48)
    for s in (1, -1):
        d1 = d1 - deck_window(DECK_WIN, s, -5, 5)                                         # wire windows (round 5: none under a board)
    return safe_sub(safe_sub(d1, board_marks(("vtx", "ina219", "bno085"), DECK1), "deck 1 board marks"), MK.arrow(72.0, DECK1), "deck 1 arrow")

def build_cell_pad(s, xm):
    """v37 TPU cell clamp (one per cell, the builder: batteries must not rattle): a base 1.0 thick under deck 1 beside the rail, between two
    stops on the rail face, and a 1.5 blade hanging down beside the cell; the blade's rounded foot sits 0.80 into the cell's upper flank (round 9),
    so the blade bends out about 0.9 and presses the cell down and across into its saddle (about 6 N; the v36 ribs gave about 0.2 N).
    Its reaction goes up through deck 1 into the rail lip right above it. Fitted after the cells, before deck 1 (the deck rides over it)"""
    yl0, yl1, yo = PAD_Y; zt = DECK1 - 1.2 + D1_UP                                         # round 3: the base meets the deck pushed up (the deck rides over it going in)
    base = bx(xm - PAD_L / 2, xm + PAD_L / 2, s * yl0, s * yo, zt - 1.2, zt)                    # 1.2 thick
    base = safe_chamfer(base, [e for e in base.edges() if abs(e.center().Z - zt) < 1e-3 and abs(abs(e.center().X - xm) - PAD_L / 2) < 1e-3], 0.6, "cell pad top ends (deck lead-in)")
    blade = bx(xm - PAD_L / 2, xm + PAD_L / 2, s * yl0, s * yl1, PAD_ZT, zt - 0.99)
    blade = safe_fillet(blade, [e for e in blade.edges() if abs(e.center().Z - PAD_ZT) < 1e-3 and abs(abs(e.center().Y) - yl0) < 1e-3], 0.5, "cell pad foot")
    pad = base + blade
    for x_ in (xm - PAD_L / 2, xm + PAD_L / 2):                                          # ramps at both ends of the blade's foot (2.5 x 2.5)
        d = 1 if x_ > xm else -1
        ya, yb = sorted((s * (yl0 - 1), s * (yl1 + 1)))
        pad = pad - prism_xz([(x_ - d * 2.5, PAD_ZT - 1), (x_ + d * 1, PAD_ZT - 1), (x_ + d * 1, PAD_ZT + 2.5), (x_, PAD_ZT + 2.5)], ya, yb)
    return pad

def build_deck2():
    """v37 deck 2 (PPA-CF plate 1.2): rides on the rails' ledges under its lips; slides in from the tail into the front wedge seat (its
    chamfered front end jams where the slot is as thick as the deck: firm in every direction whatever the print), two tail tongues
    into the tail cover's pockets. MP1584, two DRV8833 and the XIAO on it"""
    x2a, x2b = D2_X
    d2 = bx(x2a, x2b, -DECK2_Y, DECK2_Y, DECK2 - 1.2, DECK2)
    d2 = safe_chamfer(d2, [e for e in d2.edges() if abs(e.center().X - x2a) < 1e-3 and abs(e.position_at(0).Y - e.position_at(1).Y) > 5], 0.3, "deck 2 front edge")
    for s in (1, -1):
        d2 = d2 - (Pos(x2a, s * DECK2_Y, DECK2 - 0.6) * Rot(0, 0, 45) * Box(1.0, 1.0, 3.0))   # front corners 0.7 x 45 deg (plan): lead-in to the wedge
        tg = bx(x2b - 0.01, X_TP + TONGUE_L, s * TONGUE_2[0], s * TONGUE_2[1], DECK2 - 1.2, DECK2)
        d2 = d2 + safe_chamfer(tg, [e for e in tg.edges() if abs(e.center().X - (X_TP + TONGUE_L)) < 1e-3 and abs(e.position_at(0).Y - e.position_at(1).Y) > 1], 0.4, "deck 2 tongue tip")
    for w in (DECK_WIN, DECK2_WIN2):
        for s in (1, -1):
            d2 = d2 - deck_window(w, s, 5, 15)                                                # wire windows (inside the ledges; round 5: 2.4 wide)
    return safe_sub(safe_sub(d2, board_marks(("mp1584", "drv8833_1", "drv8833_2", "xiao"), DECK2), "deck 2 board marks"), MK.arrow(66.0, DECK2), "deck 2 arrow")

MARK_D, MARK_W, MARK_L = 0.3, 0.5, 3.0
def board_marks(names, z):
    """round 8: a corner of a square, 0.3 deep and 0.5 wide, outside each corner of each board: lay the board between its four marks
    (its place across the deck matters to 0.25: the covers' hooks and the other deck pass close to it)"""
    out = None
    for nm in names:
        lx, ly, _ = BOARD[nm]; x, y, _z = LAY[nm]
        if nm == "xiao": lx = 21.45
        for cx, sx in ((x, -1), (x + lx, 1)):
            for cy, sy in ((y - ly / 2, -1), (y + ly / 2, 1)):
                xa, xb = sorted((cx - sx * MARK_L, cx + sx * MARK_W)); ya, yb = sorted((cy, cy + sy * MARK_W))
                xc, xd = sorted((cx, cx + sx * MARK_W)); yc, yd = sorted((cy - sy * MARK_L, cy + sy * MARK_W))
                m = bx(xa, xb, ya, yb, z - MARK_D, z + 1) + bx(xc, xd, yc, yd, z - MARK_D, z + 1)
                out = m if out is None else out + m
    return out

print("tail plate, covers, nose, caps, carrier, deck ...", flush=True)
tplate = build_tail_plate()
add("tail_plate", tplate, "hull", "#5f6876", material="PPA-CF", print_dir="x", explode=(25, 0, -45),
    orient="flat on its inner face (x 156), the pusher face up: plain plate, no supports",
    note="Tail cover (PPA-CF, v37 round 3, window round 4): the flat launcher pusher face; a plain 4 mm cover held by two M3 x 8 into inserts in the frame's tail blocks (heads in counterbores 0.1 under the face; easy on and off). A %.1f wide window (z %.1f to %.1f, inside the pusher's Ø14 hole, edges rounded) shows the two mouths of the FRAME's line tunnel behind it (round 4: a U round a printed post): the line is threaded and tied from outside and never touches the cover, which carries no tow. Also the XIAO USB-C window and the openings for the two JST plugs (a 0.5 lip holds the headers in); it closes the cover slides and keeps deck 1 by its tail tongues" % tuple(P["TIE_WIN"]))
ctop = build_cover(True)
add("cover_top", ctop, "hull", "#a9c7e8", material="PETG", print_dir="x", explode=(0, 0, 40),
    orient="standing on its tail end (layers across x: the section is prismatic, no supports), translucent PETG",
    note="Top cover (PETG, not structural): the crown between the rails with the righting leg's groove and its floor, two hook stems with toes that run under the rails' top lips (captured, free to slide along x); slides on from the tail until its hooks reach the deploy lid's rear tabs (the lid's tongues are under the front block's roof), locked by the tail cover")
hatch = build_hatch()
add("hatch", hatch, "hull", "#a9c7e8", material="PETG", print_dir="z", explode=(0, 0, 52),
    orient="upside down: its flat top on the bed (tongues and rear tabs too); only the half step behind the motor hangs 1.2 over it, PETG",
    note="Deploy lid (PETG, v37): the cover over the deploy N20 (the leg bridge's floor; a plain plate 1.2 thick, 0.15 over the two deploy couplers: it keeps them down in their journals, 0.25 over the worm box); goes on after the first power-up and the deploy couplers, after the deploy N20 and the drill leads (they pass its two edge notches), before the covers: slides forward so its two front tongues (2.05 x 1.6, flat on the bed) go under the front block's roof, its two rear tabs (3 x 5 x 2.4) sit under the top cover's front end. No screw (no frame within reach for an insert); the motor itself is held by its shaft in both couplers")
cbot = build_cover(False)
add("cover_belly", cbot, "hull", "#a9c7e8", material="PETG", print_dir="x", explode=(0, 0, -40),
    orient="standing on its tail end (prismatic, no supports), translucent PETG",
    note="Belly cover (PETG, not structural): the launcher running surface x %.0f..%.0f (one smooth arc |y| <= %.1f), resting on the keel flat, hooked over the rails' bottom lips; slides on from the tail, stops on the nose bulkhead lip, locked by the tail cover" % (X_NOSE + 0.15, X_TP, WY))
nose = build_nose()
add("nose", nose, "hull", "#f0a04b", material="TPU", print_dir="x", explode=(-40, 0, 0),
    orient="tip down on the bed (flat Ø22), TPU 95A",
    note="TPU nose (impact): Ø22 blunt tip with the Ø9.8 lens window and the Caddx Ant pocket (lip and lens recess hold it), sleeve over the frame's camera tube; the lower hollow is the optional putty pocket; the far-rest flute for the leg (clear, the frame's flute is the rest)")
for nm, s in (("cap_L", 1), ("cap_R", -1)):
    add(nm, build_cap(s), "legs", "#555d6b", material="PPA-CF", print_dir="y", explode=(0, s * 24, 0),
        orient="outer face down (layers in x-z: the bearing load is in the layer plane)",
        note="Pod cap (PPA-CF): the outer axle bearing (blind Ø%.1f bore on the coupler's Ø8 end) and the arm head's outer retainer; two bosses sit in pockets in the lobe (they carry the load in shear), one M3 x 8 into a heat-set insert only clamps it (its seat takes a countersunk head, 0.45 under the face, or a cap head, 1.75 proud). Round 9: its long finger lies in the front block's groove and keeps the leg's coupler in. Undo it to slide the pod off or to take the leg off (no glue)" % (P["CPL_END_D"] + FIT["run"]))
carrier = build_carrier()
add("leg_carrier", carrier, "hull", "#5f6876", material="PPA-CF", print_dir="z", explode=(0, 0, -24),
    orient="flat bottom on the bed (layers in x-y)",
    note="Leg N20 holder (PPA-CF): the leg N20 sits in it (worm box on top, can in the box, leads out of its back slot); it slides up into its well in the front block from below so the trimmed stubs rise into their slots, one M3 x 8 cap screw up through its foot into an insert holds it (it drops out with the motor when that screw is out: the leg comes off after the couplers and this)")
deck = build_deck()
add("deck", deck, "hull", "#5f6876", material="PPA-CF", print_dir="z", explode=(0, 0, 22),
    orient="flat on the bed (layers in x-y)",
    note="Deck 1 (PPA-CF plate 1.2, v37): over the cells with the VTX, BNO085 (flat) and INA219; slides in from the tail 0.3 under the rail lips (x %.1f..%.1f), riding over the two TPU cell clamps, front tongue into the front bulkhead's slot (the stop), two tail tongues into the tail cover's pockets. No click, no hook: the clamps push it up 0.3 against the lips" % (D1_LIP[0], D1_LIP[1]))
for i_, (xm, s) in enumerate(CELL_PADS):
    add("cell_pad_%d" % (i_ + 1), build_cell_pad(s, xm), "hull", "#2b2b2b", material="TPU", print_dir="y", explode=(0, s * 8, 14),
        orient="on its flat inner side (the base and the blade share it), TPU 95A, no supports",
        note="TPU cell clamp (v37, the builder: batteries must not rattle), cell %d, %s side: sits between two stops on the rail face under deck 1; its 1.5 blade's foot sits 0.80 into the cell's upper flank and bends out, pressing the cell down and across into its saddle (about 6 N, and still 3 N with 0.4 of print error). Boxed in: stops at both ends, the rail behind, deck 1 on top; it only stops the rattle, the cell itself cannot leave under deck 1. Fit after the cells, before deck 1" % (i_ + 1, "left" if s > 0 else "right"))
# round 11: the soft bridge, the two soft rings, the key of the ON plug, the camera's dummy (kedge/round11/shapes.py)
add("contact_bridge", R11.bridge(X_D2[0] + 0.8, R11.SQ), "hull", "#2b2b2b", material="TPU", print_dir="z", explode=(6, 0, 14),
    orient="standing on its lower end, brim 3 mm, no supports, TPU 95A",
    note="Soft bridge (round 11): two legs in a pocket in the rear wall, a leaf, a ridge the rear contact plate lies on, a collar round the plate. Squeezed %.1f (as drawn here) it pushes the plate after the cells, about 7 N; it follows them if they move, so the contact stays closed at launch and landing. Put in before the cells" % R11.SQ)
add("spring_collar", R11.collar(X_SEAT), "hull", "#2b2b2b", material="TPU", print_dir="x", explode=(0, 0, 20), orient="flat, four layers of 0.2, brim 3 mm, TPU 95A",
    note="Soft collar (round 11) over the battery spring: only the spring's thin front end comes through its 6 mm hole. A cell put in backwards touches the spring with its button only, never with its minus rim: no short through the spring")
for i_, x_ in enumerate((X_C1[1] - 0.72, X_C2[1] - 0.72)):
    add("cell_ring_%d" % (i_ + 1), R11.disc(x_), "hull", "#2b2b2b", material="TPU", print_dir="x", explode=(0, 0, 20), orient="flat, two layers of 0.2, brim 3 mm, TPU 95A",
        note="Soft ring (round 11) on cell %d's button: covers its whole rim (minus), so neither strip nor plate can touch it. The button stands through it and holds it, the cells hold it from both sides; its corner stands between the solder joint and the cell" % (i_ + 1))
add("on_key", R11.key(), "hull", "#f2c200", material="PLA", print_dir="z", explode=(22, 0, 0), orient="on its flat underside, 0.2 layers, no supports, a bright colour, NOT carbon filled",
    note="Key of the ON plug (round 11): the plug's own wire loop runs round its crossbar; the block covers the charge socket while the dart is on; the finger goes into the slot beside the ON socket. At the charge socket there is no slot: the plug stops before it goes in")
add("camera_dummy", R11.lens_dummy(P["CAM_Z"], (P["CAM_W"], P["CAM_H"]), P["NOSE_LIP"] + P["CAM_LENS"], 19.8), "hull", "#2b2b2b", material="TPU", print_dir="x", explode=(-22, 0, 0), orient="open end down, brim 3 mm, no supports, TPU 95A",
    note="Soft dummy (round 11) in the camera's place for the first throws: closes the nose's hole. Either the dummy or the camera, never both")
deck2 = build_deck2()
add("deck2", deck2, "hull", "#5f6876", material="PPA-CF", print_dir="z", explode=(0, 0, 36),
    orient="flat on the bed (layers in x-y)",
    note="Deck 2 (PPA-CF plate 1.2, 21.7 wide, v37): rides on the rails' ledges under their lips (no grooves); pushed in from the tail it jams in the front wedge seat (firm, whatever the print), 1.6 short of the tail cover, and its two tail tongues run through slots in the cover (open-ended: the cover never pushes it). MP1584, two DRV8833 (flat), XIAO (USB-C at the tail cover's window)")

# ================================================================== RIGHTING LEG part + its couplers
add("righting_leg", LEG_BODY, "legs", "#e07b39", pos=(LX, 0, LZ), axis="y", deg=(0, P["LEG_DEG"]), sgn=-1, joint="leg", material="PPA-CF",
    print_dir="z", explode=(0, 0, 68),
    orient="upside down (the blade crown on the bed, cheeks up), brim 5 mm, tree supports under the ends of the pad arch only (2 mm thick there: snap the supports off sideways, not up)",
    note="Righting leg (PPA-CF since round 4: its cheeks carry the held righting torque through six-flat bores; v35 mechanism, 10 mm longer: the pad now rests on the tail end, x %.1f..%.1f): blade flush in the top cover's groove, cheeks on the two Ø6 couplers in the front block's side pockets, bridge over the knuckle and the deploy worm box" % (P["PAD_X0"], P["PAD_X1"]))
# v37 round 3 (review B1: the plugs were solid 0.05 presses with the puller hole where the plug has no material, so the leg, its
# couplers and its N20 were trapped). Now: the coupler is a KEY fit on the stub (it slides off by hand; the D flat drives), its socket
# is blind (stubs trimmed to 10.0) and its outer end has a Ø2.5 pull hole. Round 9: the pod cap's finger keeps it in (no TPU plug). To take
# it out: the pod cap off (one screw), that M3 screw a few turns into the coupler's pull hole, pull.
for nm, s in (("leg_coupler_L", 1), ("leg_coupler_R", -1)):
    y0, y1 = sorted((s * LEG_CPL_YA, s * LEG_CPL_Y1))
    c = cyly(P["LEG_CPL_D"], y1 - y0, y0) - cpl_flats(LEG_CPL_HF, y0 - 1, y1 + 1)              # round 5: six even flats, no D
    sock = D_bore_y(P["SHAFT_D"] + 0.10, *sorted((s * (LEG_CPL_YA - 0.05), s * (P["LEG_STUB"] + 0.4))), flat=1.00 + FIT["snug"])   # blind, 0.4 past the stub; round 4 (review N2): SNUG (flat 0.03 over the stub's flat at 1.00, round +0.10): about 1.5 deg of play, was 5
    pull = cyly(2.5, LEG_CPL_Y1 - P["LEG_STUB"] + 0.01, *sorted((s * (P["LEG_STUB"] + 0.3), s * (LEG_CPL_Y1 + 0.31)))[:1])   # M3 pull hole into the socket on BOTH sides (round 4: the right one left a 0.1 skin)
    c = c - sock - pull
    c = c - Solid.make_cone(P["SHAFT_D"] / 2 + 0.43, P["SHAFT_D"] / 2 + 0.03, 0.31, Plane(origin=(0, s * (LEG_CPL_YA - 0.01), 0), z_dir=(0, s, 0)))   # round 7: lead-in at the socket's mouth, 0.4 wide, 0.3 deep
    yi_ = s * LEG_CPL_YA                                                                  # round 4: a 45 deg lead-in on the inner end (it goes in first;
    cone_ = Solid.make_cone(2.65, 3.06, 0.41, Plane(origin=(0, yi_ - s * 0.01, 0), z_dir=(0, s, 0)))   # the six-flat ends took no kernel fillet or chamfer)
    c = c - (cyly(9.0, 0.4, min(yi_ - s * 0.02, yi_ + s * 0.38)) - cone_)
    add(nm, c, "legs", "#444", parent="righting_leg", material="PPA-CF", print_dir="y", orient="lying on one of its six flats, the hole for the motor stub sideways, PPA-CF",
        note="Ø6 leg coupler (PPA-CF, v37 round 5): a SNUG D socket on the leg N20's stub (blind, stubs trimmed to %.1f; the stub's D flat drives it), six even flats at %.2f round its outside: it goes into the leg cheek in any of six turns, where four side flats drive (two opposite pairs; no backlash); its round corners run in the knuckle wall's bore; a Ø2.5 pull hole in its outer end. The finger on the screwed-on pod cap keeps it in (round 9). At a hard landing its socket on the steel stub gives first (a 0.1 g part to reprint), not the motor" % (P["LEG_STUB"], LEG_CPL_HF))

# ================================================================== DRILL ARMS + AUGERS
def taper_auger(lefthand):
    """20 Dec 2026, the builder's wish: a sharp point, because getting into the ground is the first problem, and once the tip is in
    the drill pulls itself on. So the end is a SHARP cone again (Ø6 at XT0 to a Ø0.6 point over 14 mm, as v35: the spine bore
    keeps its 0.8 wall at SPINE_END) and the buttress thread no longer stops 6 mm short of a round dome: it runs on down the point to
    D_FLIGHT_GAP from the tip, its height above the core falling from full at XC0 to D_TIP_FLIGHT_H at the end, so the first turn bites
    as soon as the point is in. Same length (TIP), same full flight, hub, neck, spine and nut: nothing else changes."""
    hr, rc0, rc1 = HUB_D / 2, P["D_CORE0"] / 2, P["D_CORE1"] / 2
    rd = P["D_TIP_R"]
    neck = lambda z: rc0 + (hr - rc0) * (1 + math.cos(math.pi * (z - XE0) / (XR - XE0))) / 2
    prof = [(0.0, S0), (HUB_M / 2 - 0.3, S0), (HUB_M / 2, S0 + 0.3), (HUB_M / 2, HUB_MX), (hr, HUB_MX + hr - HUB_M / 2)] + [(neck(z_), z_) for z_ in np.linspace(XE0, XR, 25)] + [(rc1, XT0), (rd, TIP), (0.0, TIP)]
    body = revolve(round_poly(prof, {len(prof) - 3: 25.0}))
    def r_body(z):
        if z <= XE0: return hr
        if z <= XR: return neck(z)
        if z <= XT0: return rc0 + (rc1 - rc0) * (z - XR) / (XT0 - XR)
        return max(rc1 + (rd - rc1) * (z - XT0) / (TIP - XT0), 0.2)
    rf = P["FLIGHT_D"] / 2
    zf1 = TIP - P["D_FLIGHT_GAP"]
    h0 = rf - r_body(XC0)
    def r_out(z):                                            # full crest to XC0, then the height over the core falls to D_TIP_FLIGHT_H at zf1
        if z <= XC0: return rf
        return r_body(z) + h0 + (P["D_TIP_FLIGHT_H"] - h0) * min(1.0, (z - XC0) / (zf1 - XC0))
    z0 = XE0 + (XR - XE0) * math.acos(2 * (rf - 0.5 - rc0) / (hr - rc0) - 1) / math.pi + P["D_LAND"]
    fl = buttress_flight(z0, zf1, P["D_PITCH"], r_body, r_out, P["D_LOAD_DEG"], P["D_LEAD_DEG"], P["D_LAND"], lefthand=lefthand)
    cav = revolve([(0.0, S0 - 1.0), (R_BORE + 0.35, S0 - 1.0), (R_BORE + 0.35, S0), (R_BORE, S0 + 0.7), (R_BORE, LW_XH[0]), (LW_RH, LW_XH[0]), (LW_RH, LW_XH[1]), (R_BORE, LW_XH[1] + LW_RH - R_BORE),   # (lock wire groove; its ceiling as printed is a 45 deg cone now: no support in it. The wire pulls on its other side)
                   *[(R_BORE - R_CONE * (1 - math.cos(a_)), X_CONE - R_CONE * math.tan(math.pi / 8) + R_CONE * math.sin(a_)) for a_ in np.linspace(0, math.pi / 4, 10)], (P["D_SPINE_BORE"] / 2, X_CONE + R_BORE - P["D_SPINE_BORE"] / 2),   # the roof over the gearbox: one 45 deg cone from the bore on (the flat ring asked for a tree of support 27 deep in the hub)
                   (P["D_SPINE_BORE"] / 2, SPINE_END), (0.0, SPINE_END + P["D_SPINE_BORE"] / 2)], 72)
    xna = X_NA if lefthand else X_NA_R                       # round 4: the right-hand auger's hex is RH_SHIFT longer (its insert sits behind the nut)
    hexp = m3.CrossSection.circle(HEX_R, 6).extrude(xna[1] - xna[0] + 0.5).translate([0, 0, xna[0] - 0.5])
    rj = P["JAM_BORE"] / 2 if lefthand else P["D_SPINE_BORE"] / 2 + 0.01   # round 3: the hex ends in a 45 deg cone (no flat ceiling as printed, point up)
    hexp = hexp + (m3.CrossSection.circle(HEX_R, 6).extrude(HEX_R - rj + 0.01).translate([0, 0, xna[1] - 0.005]) ^
                   revolve([(0.0, xna[1] - 0.01), (HEX_R + 0.02, xna[1] - 0.01), (rj - 0.01, xna[1] + HEX_R - rj + 0.01), (0.0, xna[1] + HEX_R - rj + 0.01)], 48))
    au = (body + fl) - cav - hexp - lock_wire_hole(right=not lefthand)
    if lefthand:                                             # the left auger's insert sits past the nut, in a round bore
        jam = revolve([(0.0, X_JB[0] - 0.5), (P["JAM_BORE"] / 2, X_JB[0] - 0.5), (P["JAM_BORE"] / 2, X_JB[1]), (P["D_SPINE_BORE"] / 2 - 0.01, X_JB[1] + P["JAM_BORE"] / 2 - P["D_SPINE_BORE"] / 2 + 0.01),
                       (0.0, X_JB[1] + P["JAM_BORE"] / 2 - P["D_SPINE_BORE"] / 2 + 0.01)], 48)   # the jam insert's round bore, 45 deg cone into the spine bore
        au = au - jam
    for k_ in range(1 if lefthand else 2):                   # round 8: ONE dimple = LEFT, TWO = RIGHT (as the nut gauges' notches); Ø3 x 0.45 in the hub's outside
        rs_ = (1.5 ** 2 + 0.45 ** 2) / 0.9
        au = au - m3.Manifold.sphere(rs_, 48).translate([0.0, HUB_D / 2 + rs_ - 0.45, S0 + 12.0 + 5.0 * k_])
    au = MK.drill(au, r_body, lefthand)                      # round 11: L or R beside the dimples and 11 opposite, on the cone (3 to 4 mm of plastic there, the sleeve has only 1.2)
    assert str(au.status()).endswith("NoError"), au.status()
    m = tm_of(au); m.apply_transform(Z2X); return m

LW_MOUTH = math.degrees(math.atan2(math.sqrt((HUB_M / 2) ** 2 - LW_RC ** 2), LW_RC))      # the mouth's angle on the hub (from the chord's tangent point)
LW_TAIL = 25.0                                                                         # the tail slot's length (deg) along the hub from the mouth
def lock_wire_hole(right):
    """the lock wire's way in (auger frame, axis z, the base on the bed): ONE mouth (v37 round 3), a chord tangent to the wire's circle at
    (LW_RC, 0, LW_XC), from the mouth on the hub's outside to 1.0 past the tangent point; a teardrop (point up as printed: a horizontal
    Ø1.3 hole). Round 3 (review S4): the chord is mirrored per hand so the wire goes in AGAINST the drilling rotation: when the auger
    drills, the steel groove's drag pushes the wire tail-in (the right-hand auger turns + about its axis drilling, so its wire runs -;
    the left-hand one the other way). At the mouth a slot LW_TAIL deg long, tangential, takes the bent tail below the hub's outside
    (the hub runs 0.5 from the rail: nothing may stand proud)"""
    r_ = LW_D / 2 + LW_C
    pts = [(r_ * math.cos(a), r_ * math.sin(a)) for a in np.linspace(math.radians(-225), math.radians(45), 28)] + [(0.0, r_ * math.sqrt(2))]
    L_ = 7.0
    h = m3.CrossSection([pts]).extrude(L_).rotate([90, 0, 0])                # section (x, z), along y over [-L_, 0]
    lo_, hi_ = np.asarray(h.bounding_box()[:3]), np.asarray(h.bounding_box()[3:])
    assert h.volume() > 5.0 and abs(hi_[1] - lo_[1] - L_) < 0.01, "lock wire hole"
    sg = 1 if right else -1                                                  # the mouth's side (+y for the right-hand auger)
    h = h.translate([LW_RC, (L_ - 1.0) if right else 1.0, LW_XC])             # right: y -1 .. 6 (mouth at +y); left: y -6 .. 1
    a0, a1 = sg * (LW_MOUTH - 4.0), sg * (LW_MOUTH + LW_TAIL)
    ra, rb = LW_RH - 0.55, HUB_D / 2 + 0.5                                   # the slot: r 8.2 .. outside, 1.3 wide (axial), over the channel
    arc = [(rb * math.cos(math.radians(a)), rb * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 12)]
    arc += [(ra * math.cos(math.radians(a)), ra * math.sin(math.radians(a))) for a in np.linspace(a1, a0, 12)]
    if not right: arc = arc[::-1]
    sl = m3.CrossSection([arc]).extrude(LW_D + 2 * LW_C).translate([0, 0, LW_XC - (LW_D + 2 * LW_C) / 2])
    return h + sl

def lock_wire_mesh(right, turn_deg=300.0):
    """the wire as fitted: the tail in the tail slot (bent 30 deg at the mouth, under the hub's outside), in through the chord, round the
    channel AGAINST the drilling rotation"""
    sg = 1 if right else -1
    rt = HUB_M / 2 - 0.15 - LW_D / 2                                         # the tail's centre radius (0.15 under the hub's outside)
    ym = math.sqrt((HUB_M / 2) ** 2 - LW_RC ** 2)
    pts = [np.array([rt * math.cos(math.radians(a)), rt * math.sin(math.radians(a)), LW_XC]) for a in sg * np.linspace(LW_MOUTH + LW_TAIL - 3.0, LW_MOUTH + 2.0, 6)]
    pts += [np.array([LW_RC, sg * (ym - 0.6), LW_XC]), np.array([LW_RC, 0.0, LW_XC])]
    pts += [np.array([LW_RC * math.cos(a), LW_RC * math.sin(a), LW_XC]) for a in np.linspace(0, -sg * math.radians(turn_deg), 40)[1:]]
    M = None
    for a_, b_ in zip(pts[:-1], pts[1:]):
        d = b_ - a_; ln = float(np.linalg.norm(d))
        c = trimesh.creation.cylinder(radius=LW_D / 2, height=ln, sections=12)
        z_ = np.array([0, 0, 1.0]); ax = np.cross(z_, d / ln); an = math.acos(max(-1, min(1, float(np.dot(z_, d / ln)))))
        if np.linalg.norm(ax) > 1e-9: c.apply_transform(RM(an, ax / np.linalg.norm(ax)))
        c.apply_translation((a_ + b_) / 2)
        sph = trimesh.creation.icosphere(subdivisions=1, radius=LW_D / 2); sph.apply_translation(b_)
        for m_ in (c, sph):
            mm = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m_.vertices, np.float32), tri_verts=np.asarray(m_.faces, np.uint32)))
            M = mm if M is None else M + mm
    o = M.to_mesh(); m = trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)
    m.apply_transform(Z2X); return m

def poly_tube(pts, r, sections=12):
    """a tube of radius r along a polyline (manifold union of cylinders and balls): wires, leads"""
    M = None
    pts = [np.asarray(p, float) for p in pts]
    for a_, b_ in zip(pts[:-1], pts[1:]):
        d = b_ - a_; ln = float(np.linalg.norm(d))
        if ln < 1e-6: continue
        c = trimesh.creation.cylinder(radius=r, height=ln, sections=sections)
        z_ = np.array([0, 0, 1.0]); ax = np.cross(z_, d / ln); an = math.acos(max(-1, min(1, float(np.dot(z_, d / ln)))))
        if np.linalg.norm(ax) > 1e-9: c.apply_transform(RM(an, ax / np.linalg.norm(ax)))
        c.apply_translation((a_ + b_) / 2)
        sph = trimesh.creation.icosphere(subdivisions=1, radius=r); sph.apply_translation(b_)
        for m_ in (c, sph) if M is not None else (c, sph, trimesh.creation.icosphere(subdivisions=1, radius=r).apply_translation(a_)):
            mm = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m_.vertices, np.float32), tri_verts=np.asarray(m_.faces, np.uint32)))
            M = mm if M is None else M + mm
    o = M.to_mesh(); return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=False)   # round 4: process=True merged float32 vertices and broke short tubes (not a volume)

def drill(prefix, side, color):
    arm = safe_sub(build_arm(side), MK.arm(side), "11 on the arm")
    pos = (DX, side * Y_C, DZ); on_ = (0.0, side * POD_OFF, POD_OFF)
    add(prefix, arm, "legs", color, pos=pos, axis="y", deg=(0, P["DEPLOY_DEG"]), sgn=1, joint="deploy", material="PPA-CF", print_dir="y",
        explode=(0, side * 44, 0),
        orient="on the head's inner (horn side) face, flat on the bed (v37: v36 stood it on the round shoulder, 2 mm2 of bed contact, the head on supports): layers in the swing plane, so the horn, head and neck loads are in the layers; small tree supports under the bushing's underside only",
        note="Drill arm (PPA-CF): round head on the Ø9 D coupler between the rail journal and the cap (no glue: the cap retains it, the D flat keys it), keel HORN on the inner %.1f mm (its leading face is the deploy stop face, radial, %.0f mm long; bears on the lobe about 11 to 18.5 from the pivot), fold lug (fold stop), thrust shoulder, bushing that holds the drill gearmotor by its can; the motor leads leave by a Ø2.8 hole from behind the can to the shoulder's top (round 3)" % (P["HORN_Y1"] - POD_FACE, P["HORN_R"]))
    want_right = side < 0
    au = taper_auger(lefthand=not want_right)
    add(prefix + "_auger", au, "legs", "#b23a48", pos=on_, parent=prefix, material="PPA-CF", print_dir="x", explode=(0, 0, 0),
        orient="standing on its base (point up), brim 5 mm",
        note="Tapered drill auger, %s-hand (v35 flights), SHARP point (Ø%.1f) with the thread running down the point to %.1f mm from the tip (the builder 20 Dec 2026: getting the tip into the dirt is the hard part; once the first turn bites, the screw pulls the pod in). Round 3: driven by one M3 nut (locked by a brass insert as a jam nut) in a hex pocket with %.1f of float each way, the shaft in a Ø%.1f clearance bore; lock wire hole mirrored per hand" % ("right" if want_right else "left", 2 * P["D_TIP_R"], P["D_FLIGHT_GAP"], P["NUT_FLOAT"], P["D_SPINE_BORE"]))
    can = cylx(P["MOTOR_W"], GB0 - MB, MB) & bx(MB - 1, GB0 + 1, -10, 10, -P["MOTOR_H"] / 2, P["MOTOR_H"] / 2)
    gbx = bx(GB0, XS, -P["MOTOR_W"] / 2, P["MOTOR_W"] / 2, -P["MOTOR_H"] / 2, P["MOTOR_H"] / 2)
    add(prefix + "_motor", can + gbx, "electronics", "#6c757d", pos=on_, parent=prefix, printable=False, note="Drill gearmotor 12 x 10, gearbox 11.95, 24.27 face to back (measured)")
    add(prefix + "_shaft", cylx(P["DSHAFT_D"], P["DSHAFT_L"], XS), "electronics", "#d0d4d8", pos=on_, parent=prefix, printable=False, note="M3 threaded motor shaft Ø2.84 x 56.03: the auger's steel spine")
    nut = trimesh.creation.cylinder(radius=P["NUT_AF"] / math.sqrt(3), height=P["NUT_T"], sections=6); nut.apply_transform(RM(math.pi / 2, [0, 1, 0]))
    xn_ = X_NUT_R if want_right else X_NUT
    nut.apply_transform(TM([sum(xn_) / 2, 0, 0]))                                         # round 3: one nut, centred in the hex
    xj_ = X_JAM_GB if want_right else X_JAM_TIP                                           # and the brass insert jammed against it (side per hand)
    jam = tcylx(JAM_D, JAM_L - 0.02, xj_[0] + 0.01)
    nut = tD(tU([nut, jam]), [tcylx(2.9, 16, min(xj_[0], xn_[0]) - 1)])
    add(prefix + "_nut", nut, "electronics", "#777", pos=on_, parent=prefix, printable=False, mass_g=0.5,
        note="One M3 nut on the motor's threaded shaft (round 3), %.1f from the gearbox face (the nut gauge, %s side), with an M3 x 4 x 5 brass insert tightened against it as a jam nut (not heat-set; the coupon's insert wrench on its knurl, a 5.5 spanner on the nut), on its %s side so drilling in pushes the nut into it. The nut drives the auger's hex pocket with %.1f of float each way; the insert floats free and only locks the nut (no thrust through the gearbox)" % (NUT_SET_R if want_right else NUT_SET, "R" if want_right else "L", "gearbox" if want_right else "tip", P["NUT_FLOAT"]))
    add(prefix + "_wire", lock_wire_mesh(right=want_right), "electronics", "#9aa0a6", pos=on_, parent=prefix, printable=False, mass_g=0.3,
        note="Lock wire (v37 round 2, round 3 per hand): Ø%.1f steel (a standard paperclip, 0.9 to 1.0; jumbo clips 1.2+ do not fit), pre-curved on a Ø15 rod, tip rounded, pushed in through the one hole near the auger's base, about 300 deg round the channel AGAINST the drilling rotation (the drag pushes it in), its tail bent 30 deg into the tail slot (under the hub's outside). It keeps the auger on the arm when the screw pulls (more than 100 N), the auger still turns freely. Out: lift the tail, pull it with pliers" % LW_D)
    # round 3 (review B2): the motor leads as fitted (two Ø1.1 silicone leads): inside the arm (hole -> terminals), the free span from the
    # rail slot to the arm's hole (drawn as laid with the pod folded; check37 checks the span taut over the swing), and (frame side) the
    # run on deck 2 with the service slack (about 34 mm, an aft loop beside the boards: pull it out through the slot to take a pod off)
    a_, kk_, b_ = np.array(ARM_LEAD_IN), np.array(ARM_LEAD_K), np.array(ARM_LEAD_OUT); d_ = (b_ - kk_) / np.linalg.norm(b_ - kk_)
    d1_ = (kk_ - a_) / np.linalg.norm(kk_ - a_)
    e_ = np.cross(d_, [1, 0, 0]) / np.linalg.norm(np.cross(d_, [1, 0, 0])) + np.cross(d1_, [1, 0, 0]) / np.linalg.norm(np.cross(d1_, [1, 0, 0]))
    e_ /= np.linalg.norm(e_)                                                               # (across the hole, no x part: clear of the motor)
    sy = 1 if side > 0 else -1
    arm_pts, span_pts, frm_pts, wpts = [], [], [], []
    xk = sum(LEAD_SLOT[:2]) / 2; zk = sum(LEAD_SLOT[2:]) / 2
    def arm_world(p, th, vec=False):                                                      # pod-local (left frame) -> world, deploy angle th
        x, y, z = p; xw, zw = x * math.cos(th) + z * math.sin(th), -x * math.sin(th) + z * math.cos(th)
        return np.array([xw, sy * y, zw]) if vec else np.array([DX + xw, sy * (Y_C + y), DZ + zw])
    t_a = np.array([0.0, sy * 0.309, 0.951])                                                # leaving the grip: up and out (72 deg; round 6: closer to the rail, the folded hub is 1.5 higher)
    for k_ in (-1, 1):
        ex_ = b_ + 1.2 * d_ + 0.6 * k_ * e_
        loc = [ex_, b_ + 0.6 * k_ * e_, kk_ + 0.6 * k_ * e_, a_ + 0.6 * k_ * e_, np.array([10.6, -3.5 + POD_OFF + 0.7 * k_, 1.2 + POD_OFF])]
        arm_pts.append([np.array([p[0], sy * p[1], p[2]]) for p in loc])
        zl = zk + 0.6 * k_                                                                  # the two leads one above the other in the slot
        a_w = np.array([xk, sy * (WY + 0.1), zl])
        b0, t0 = arm_world(ex_, 0.0), arm_world(d_, 0.0, vec=True)                         # folded is the LONGEST chord (7.6; deployed 4.9, 4.5 at 25 deg):
        pts0, L0 = lead_bezier(a_w, t_a, b0, t0, 0.45)                                     # the fixed length is an easy curve folded; deploying, the slack
                                                                                           # bows up and out (check37 solves that shape at every angle)
        span_pts.append([a_w - np.array([0, sy * 0.4, 0])] + list(pts0))
        wpts.append(dict(A=[float(v) for v in a_w], tA=[float(v) for v in t_a], B_local=[float(ex_[0]), float(sy * ex_[1]), float(ex_[2])],
                         tB_local=[float(d_[0]), float(sy * d_[1]), float(d_[2])], L0=round(L0, 2)))
        yi, yd = 9.85 + 0.6 * k_, 7.65 + 0.55 * k_
        yn_, zn_ = 10.225 + 0.225 * k_, 11.875 + 0.575 * k_                                   # round 7: beside the MP1584 (0.5 to the left now) one a little over the other
        frm_pts.append([np.array(p) * np.array([1, sy, 1]) for p in ([101.0, yd, 9.75], [84.2, yd, 9.75], [83.2, yi, 11.3], [100.0, yi, 11.3], [100.8, yi, 11.9],
                                                                      [100.0, yi, 12.45], [84.4, yi, 12.45], [82.9, yn_, zn_], [61.6, yn_, zn_], [xk, 10.3, zl], [xk, WY - 0.2, zl])])   # round 4: up inside the lid's notch
    add(prefix + "_lead", tU([poly_tube(p, 0.55) for p in arm_pts]), "electronics", "#c0392b", parent=prefix, printable=False, step=False, mass_g=0.0,
        note="Drill motor leads inside the arm (2 x 26 AWG silicone, Ø1.1): from the motor's terminals behind the can up the Ø2.8 lead hole to the shoulder's top")
    span_name = "drill_lead_%s_span" % ("L" if side > 0 else "R")
    add(span_name, tU([poly_tube(p, 0.55) for p in span_pts]), "electronics", "#c0392b", printable=False, step=False, mass_g=0.0, flex="lead",
        note="Drill motor leads, the free span from the rail's lead slot (x %.1f..%.1f, z %.1f..%.1f: it grips them) to the arm's lead hole, as it lies with the pod folded: a fixed length (set at step 9), an easy curve folded (the longest reach), bowed up and out as the pod deploys (check37 solves that shape at every angle)" % LEAD_SLOT)
    add("drill_lead_%s" % ("L" if side > 0 else "R"), tU([poly_tube(p, 0.55) for p in frm_pts]), "electronics", "#c0392b", printable=False, step=False, mass_g=0.0,
        note="Drill motor leads inside the bay: from DRV#2 forward on deck 2, a service loop aft beside the boards (about 34 mm: pull it out through the slot to take the pod off without cutting), up past the lid's notch and out of the rail's lead slot")
    in_arm = [float(sum(np.linalg.norm(q - p) for p, q in zip(pp[:-1], pp[1:]))) for pp in arm_pts]
    P.setdefault("LEADS", {})["L" if side > 0 else "R"] = dict(path=wpts, r=0.55, in_arm_len=[round(v, 1) for v in in_arm],
        out_of_slot=[round(w["L0"] + v + 0.6, 0) for w, v in zip(wpts, in_arm)])

print("drills ...", flush=True)
drill("drill_leg_L", +1, "#d9534f")
drill("drill_leg_R", -1, "#c0392b")

def D_bore(d, depth, y0, flat=None):
    c = cyly(d, depth, y0)
    return c - bx(-3, 3, y0 - 1, y0 + depth + 1, d / 2 - 0.5 if flat is None else flat, 4)
CPL_YA = P["N20_BOXW"] / 2 + P["N20_SHLD"][1] + 0.18                      # inner end, 0.18 off the shoulder round the stub's root (round 6)
def coupler(s):
    ya, yb = CPL_YA, CAP_Y0 - 0.05                                      # Ø9 D (stub socket, journals, arm head), Ø8 round end in the cap
    lo, hi = sorted((s * ya, s * yb))
    c = cyly(P["CPL_D"], hi - lo, lo) - bx(-5, 5, lo - 1, hi + 1, P["CPL_D"] / 2 - 0.6, 5)
    lo2, hi2 = sorted((s * (yb - 0.01), s * CPL_OUT))
    c = c + cyly(P["CPL_END_D"], hi2 - lo2, lo2)
    lo, hi = sorted((s * ya, s * CPL_OUT))
    c = c - bx(-5, 5, lo - 1, hi + 1, P["CPL_D"] / 2 - 0.6, 5)                   # the D flat runs through: the Ø8 end passes the head's D bore
    # round 6: the pivot is 1.5 higher, the lid's underside 4.05 over it: between the worm box and the rail the coupler is r 3.9 (as its D
    # flat) over the arc that faces up anywhere in the swing; it clears the lid by 0.15 (2.4 of wall left over the Ø3 stub). Round 8: the same on both sides of the flat, so LEFT and RIGHT are ONE part (swapped, the old ones would have jammed under the lid)
    sec = [(0.0, 0.0)] + [(12.0 * math.sin(math.radians(a)), 12.0 * math.cos(math.radians(a))) for a in np.linspace(P["DEPLOY_DEG"] + 32.0, -P["DEPLOY_DEG"] - 32.0, 48)]
    c = c - ((cyly(12.0, 6.0, s * 5.0 if s > 0 else -11.0) - cyly(2 * 3.9, 8.0, 4.0 if s > 0 else -12.0)) & prism_xz(sec, -12.0, 12.0))
    yi = s * CPL_YA; dep = P["STUB_TRIM"] - abs(yi) + 0.5
    c = c - D_bore(P["SHAFT_D"] - FIT["press"], dep, yi if s > 0 else yi - dep, flat=1.03 - FIT["press"] / 2)
    c = c - Solid.make_cone(P["SHAFT_D"] / 2 + 0.52, P["SHAFT_D"] / 2 - 0.10, 0.62, Plane(origin=(0, yi - s * 0.02, 0), z_dir=(0, s, 0)))   # round 7: 0.5 x 45 deg lead-in at the mouth (the motor lies up to 0.3 low until the couplers lift it)
    c = safe_fillet(c, c.edges().group_by(Axis.Y)[-1 if s > 0 else 0], 0.5, "cpl outer")
    return c
for nm, s in (("coupler_L", 1), ("coupler_R", -1)):
    add(nm, coupler(s), "legs", "#444", pos=(DX, 0, DZ), axis="y", deg=(0, P["DEPLOY_DEG"]), sgn=1, joint="deploy", material="PPA-CF", print_dir="y",
        explode=(0, s * 33, 0), orient="lying on its D flat (layers along the axle), PPA-CF",
        note="Ø9 D coupler (PPA-CF): press-fit D socket (no glue) on the deploy N20's full-length stub; runs in the frame's U-slot journal and rail bore, through the arm head's D bore (key fit, no glue), its Ø8 outer end in the cap's blind bore: the pod sits on an axle held on both sides, the N20 stub only drives it")

# ================================================================== ENVELOPES (not printed)
def env(name, solid, color, note, parent=None):
    add(name, solid, "electronics", color, note=note, printable=False, parent=parent, step=False)
cz = P["CELL_Z"]
for i, (xa, xb) in enumerate((X_C1, X_C2)):
    env("cell_%d" % (i + 1), cylx(P["CELL_D"], P["CELL_L"] - 0.72, xa, z=cz) + cylx(6, 0.72, xb - 0.72, z=cz),
        "#f4d35e", "18350 Ø18.66 x 36.87 incl. button (measured); in line in the keel saddles, pressed down by the TPU cell clamps")
def n20_vertical(xc, zc, stub=None):
    """the worm N20 as it is (round 6), output shaft along y at (xc, zc), motor pointing down: gear box, round-sided can, the bump and the two
    solder tabs behind it (tabs trimmed and folded flat, with their joints: 1.2 tall), the shoulders round the stubs"""
    bxh, byw = P["N20_BOXH"] / 2, P["N20_BOXW"] / 2; z1 = zc + P["N20_SH"]; zg = z1 - P["N20_GB"]; ze = z1 - P["N20_L"]
    m = bx(xc - bxh, xc + bxh, -byw, byw, zg, z1)
    m = m + (cylz(P["N20_CAN_D"], zg - ze + 0.01, ze, x=xc) & bx(0, 200, -P["N20_CAN_W"] / 2, P["N20_CAN_W"] / 2, -40, 40))
    m = m + cylz(P["N20_BUMP"][0], P["N20_BUMP"][1] + 0.01, ze - P["N20_BUMP"][1], x=xc)
    for t in (1, -1):
        m = m + bx(xc + t * P["N20_TAB"] - 1.25, xc + t * P["N20_TAB"] + 1.25, -1.25, 1.25, ze - 1.2, ze + 0.01)
        m = m + cyly(P["N20_SHLD"][0], P["N20_SHLD"][1] + 0.01, byw - 0.01 if t > 0 else -byw - P["N20_SHLD"][1], x=xc, z=zc)
    return m
env("n20_leg", n20_vertical(LX, LZ), "#8e9aaf", "LEG worm N20, motor pointing down in the carrier, worm box in the knuckle; stubs trimmed to |y| %.1f" % P["LEG_STUB"])
add("leg_shaft", D_bore_y(P["SHAFT_D"], -P["LEG_STUB"], P["LEG_STUB"]), "electronics", "#d0d4d8", parent="righting_leg", printable=False, step=False, note="leg N20 output shaft")
env("n20_deploy", n20_vertical(DX, DZ), "#8e9aaf", "DEPLOY worm N20 on the pod axle, motor pointing down in the frame's cradle; stubs trimmed to |y| %.1f" % P["STUB_TRIM"])
add("deploy_shaft", D_bore_y(P["SHAFT_D"], -P["STUB_TRIM"], P["STUB_TRIM"]), "electronics", "#d0d4d8", pos=(DX, 0, DZ), axis="y", deg=(0, P["DEPLOY_DEG"]), sgn=1, joint="deploy",
    printable=False, step=False, note="deploy N20 output shaft, stubs trimmed to |y| %.1f, both in the couplers" % P["STUB_TRIM"])
for name in ("drv8833_1", "drv8833_2", "ina219", "bno085", "mp1584", "vtx", "bms_2s"):
    lx_, ly_, lz_ = BOARD[name]; x, y, z = LAY[name]
    sol_ = prism_xy([(x + a, y + b) for a, b in VTX_PTS], z, z + lz_) if name == "vtx" else bx(x, x + lx_, y - ly_ / 2, y + ly_ / 2, z, z + lz_)
    env(name, sol_, {"ina219": "#f3722c", "bno085": "#f8961e", "mp1584": "#577590", "vtx": "#9b5de5", "bms_2s": "#90be6d"}.get(name, "#43aa8b"),
        "%s %.2f x %.2f x %.2f (measured)" % (name, *BOARD[name]))
xx0, xy0, xz0 = LAY["xiao"]
env("xiao", bx(xx0, xx0 + 21.45, -17.74 / 2, 17.74 / 2, xz0, xz0 + 1.0) + bx(xx0 + 21.45 - 7.3 + 1.3, xx0 + 22.75, -4.47, 4.47, xz0 + 1.0, xz0 + 1.0 + 3.26)
    + bx(xx0 + 1.0, xx0 + 14.0, -6.5, 6.5, xz0 + 1.0, xz0 + 4.49), "#2a9d8f", "XIAO ESP32S3 on deck 2 (shield can about 13 wide), USB-C to the tail plate window (reachable on the bench with the pods on)")
cx0 = P["NOSE_LIP"] + P["CAM_LENS"]; czc = P["CAM_Z"]
env("camera", bx(cx0, cx0 + P["CAM_D"] - P["CAM_LENS"], -P["CAM_W"] / 2, P["CAM_W"] / 2, czc - P["CAM_H"] / 2, czc + P["CAM_H"] / 2) + cylx(P["CAM_LENS_D"], P["CAM_LENS"], cx0 - P["CAM_LENS"], z=czc),
    "#1d3557", "Caddx Ant (optional for the MVP: fit, do not wire yet)")
def hw(name, solid, color, note, parent=None, pos=(0, 0, 0), axis=None, deg=(0, 0), **kw):
    add(name, solid, "electronics", color, note=note, printable=False, parent=parent, step=False, pos=pos, axis=axis, deg=deg, **kw)
spr = cylx(9.0, R11.SPRING_ROOM - 0.9, X_SEAT - R11.SPRING_ROOM + 0.01, z=cz) + cylx(5.4, R11.SPRING_ROOM - 0.02, X_SEAT - R11.SPRING_ROOM + 0.01, z=cz)      # its wide coils behind the soft collar, its thin end through the hole
hw("contacts_front_spring", spr, "#c0c0c0", "battery spring (B-) in its round pocket in the hard seat (3.5 deep, no glue)")
hw("contacts_mid_strip", cylx(9.0, 0.3, X_MID[0], z=cz) + bx(X_MID[0], X_MID[1], -1.5, 1.5, cz + 4.3, cz + 8.8), "#c0c0c0", "BM tap strip between the cells (clamped between them; its tab 0.4 under the cell tops)")
hw("contacts_rear_plate", cylx(9.0, R11.PLATE_T - 0.01, X_C2[1] + 0.005, z=cz), "#c0c0c0", "flat contact plate (B+, 0.3 to 0.8 thick) on the soft bridge, between its raised edges (no glue)")
for nm, txt in (("jst_loop", "JST-XH 2-pin power loop socket (shorting plug = ON): 5.75 x 7.4 x 7.0, its pins forward; the side with the two slots toward the middle"),
                ("jst_charge", "JST-XH 3-pin charge socket (bench only): 5.75 x 9.9 x 7.0, its pins forward; the side with the two slots toward the middle")):
    y0, y1, z0, z1 = JST[nm]; yp_ = math.copysign(JST_PIN_Y, y0 + y1)
    b_ = bx(JST_X[0], JST_X[1], y0, y1, z0, z1)
    for i_ in range(2 if nm == "jst_loop" else 3):
        b_ = b_ + bx(JST_X[0] - 3.4, JST_X[0] + 0.01, yp_ - 0.32, yp_ + 0.32, z0 + 2.45 + 2.5 * i_ - 0.32, z0 + 2.45 + 2.5 * i_ + 0.32)
    hw(nm, b_, "#f5f5f5", txt)
# round 11: the shorting plug with its wire loop round the crossbar of the key
hw("jst_plug", R11.plug_loop(), "#e9e4d4", "the ON switch: a JST-XH 2-pin plug, its two contacts joined by a loop of wire that runs round the crossbar of the key; pull it out by the key", mass_g=0.4)
hw("antenna", cylx(3.0, 22, 102.0, y=-7.95, z=10.8), "#222222", "VTX u.FL 5.8 GHz antenna under the PETG top cover (keep it out of the carbon frame's shadow; optional for the MVP)")
hw("xiao_antenna", bx(134.0, 154.0, 9.0, 9.3, 9.4, 13.0), "#c8a000", "XIAO 2.4 GHz FPC antenna standing on deck 2 beside the XIAO, under the PETG top cover (v37: the cover slides past it)")
hw("capacitor", cylz(P["CAP_D"], P["CAP_L"], -14.0, x=CAP_X, y=0.0), "#334488",
   "470 to 1000 uF electrolytic in the tail bay, on the XIAO side of the Schottky (diode cathode to GND): rides the XIAO through a cell-contact bounce at landing")
TIE_KX = L + 3.5                                                    # the bowline's knot as tied (3.5 behind the tail face, in the pusher's hole)
TIE_KY = P["TIE_KNOT_Y"]                                            # (the loop runs free in the tunnel: the knot sits where the line pulls it)
TIE_RL = TIE_RP + 0.6 + 0.05                                        # the line's centre round the post (0.05 off it in the model)
def _strand_yz(x, side):                                            # a strand's (y, z) where it crosses x (straight from its mouth to the knot)
    y0 = TIE_YC + side * TIE_RL
    return (y0 + (TIE_KY - y0) * (x - X_TP) / (TIE_KX - X_TP), TIE_ZB)
def line_mesh():
    """the tow line (Ø1.2) as tied (round 4): from the knot behind the tail face in through the cover's window into one mouth, round the
    post (tight on its inner wall), out of the other mouth and back to the knot (a bowline). For the collision check and the view"""
    r_ = 0.6
    pts = [(TIE_KX, TIE_KY + 0.9, TIE_ZB), (X_TP + 0.3, TIE_YC + TIE_RL, TIE_ZB)]
    pts += [(X_TP + TIE_RL * math.cos(a), TIE_YC + TIE_RL * math.sin(a), TIE_ZB) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 41)]
    pts += [(X_TP + 0.3, TIE_YC - TIE_RL, TIE_ZB), (TIE_KX, TIE_KY - 0.9, TIE_ZB)]
    m = poly_tube(pts, r_, sections=16)
    kn = trimesh.creation.icosphere(subdivisions=2, radius=2.0); kn.apply_translation((TIE_KX, TIE_KY, TIE_ZB))
    return trimesh.boolean.union([m, kn], engine="manifold")

INS = []
def insert_at(x, y, z, axis):
    d_, l_ = P["INS_OD"], P["INS_LEN"]
    c = cylx(d_, l_, x, y=y, z=z) if axis == "x" else (cyly(d_, l_, y, x=x, z=z) if axis == "y" else cylz(d_, l_, z, x=x, y=y))
    INS.append(c)
for s in (1, -1):
    for (xc, zc) in CAP_HOLES:
        insert_at(xc, s * (CAP_Y0 - 2.0) - (P["INS_LEN"] if s > 0 else 0.0), zc, "y")
    insert_at(X_TP - P["INS_LEN"], s * TP_SCREW_Y, TP_SCREW_Z, "x")
insert_at(HOLD_SCREW[0], HOLD_SCREW[1], HOLD_FZ[1] + FIT["slide"], "z")                  # v37: the leg N20 holder's insert
SCR = []
def screw_along(p0, d, L_, head="csk"):
    """M3 screw: head at p0 (on the surface), shank L_ along unit vector d"""
    d = np.array(d, float); p0 = np.array(p0, float)
    pl = Plane(origin=tuple(p0), z_dir=tuple(d))
    sh = pl * Pos(0, 0, L_ / 2) * Cylinder(1.45, L_)
    hd = (pl * Solid.make_cone(2.75, 1.45, 1.6)) if head == "csk" else (pl * Pos(0, 0, -1.5) * Cylinder(2.75, 3.0))   # (round 3: cap heads 3.0 tall, as bought)
    return sh + hd
for s in (1, -1):
    for (xc, zc) in CAP_HOLES:
        SCR.append(screw_along((xc, s * (CAP_Y1 - 1.25), zc), (0, -s, 0), 8.0, head="cap"))      # round 3: modelled as a cap head (the worst case: 1.75 proud)
    SCR.append(screw_along((L - 3.1, s * TP_SCREW_Y, TP_SCREW_Z), (-1, 0, 0), 8.0, head="cap"))  # round 3: M3 x 8 cap in the tail cover's counterbores (0.1 under the face)
SCR.append(screw_along((HOLD_SCREW[0], HOLD_SCREW[1], KZ + 3.2), (0, 0, 1), 8.0, head="cap"))   # v37: holds the leg N20 holder up in its well
hw("screws", union_all(SCR), "#8a9099", "M3 x 8 screws, 5 (round 3, the builder: no buying; nothing else): every seat takes a cap head or a countersunk one (2 pod caps: a countersunk head sits 0.45 under the face, a cap head 1.75 proud, as modelled; 2 for the tail cover; 1 up through the leg N20 holder's foot); each into a brass heat-set insert; none carries the tow, the stops or the launch push")
hw("inserts", union_all(INS), "#c9a227", "M3 x 4 x 5 brass heat-set inserts in the frame (5 long; holes Ø4.0 x 6 deep as base's): 2 for the caps, 2 for the tail cover (in the tail blocks), 1 for the holder = 5 (two more are used as the drills' jam nuts, not heat-set)")
HARDWARE = {"M3 x 8 screw": len(SCR), "M3 x 4 x 5 insert": len(INS) + 2, "M3 nut": 2, "paperclip": 4}   # round 3: everything bought that holds the dart together; round 4: paperclips 2 lock wires + 1 coupon row G + 1 for the line (bent on the coupon former; the printed threader does the same)
bp_v = P["BALLAST_G"] / P["BAL_RHO"] * 1000
ball = (Solid.make_cone(nose_ri(6.0) - 0.15, nose_ri(14.8) - 0.15, 8.8, Plane.YZ.offset(6.0)) & bx(6, 14.8, -30, 30, -30, -9.8))   # round 4: 0.15 inside the nose's hollow (the shared face overlapped 2 mm3 as meshes) - rrect_x(P["CAM_W"] + 2 * FIT["camera"] + 2.8, P["CAM_H"] + 2 * FIT["camera"] + 2.8, 12, 4, z=P["CAM_Z"], r=1.5)
ball = ball - nose                                                                         # round 4 (review): only the nose's hollow (it overlapped the TPU by 8 mm3)
ball = max(ball.solids(), key=lambda s_: s_.volume)                                        # round 4b: 0.15 inside the hollow left a 12 mm3 sliver on its own: one lump
hw("ballast", ball, "#7a6a55", "OPTIONAL nose putty: the lower TPU nose hollow under the camera holds about %.1f g (%.2f cm3 at %g g/cm3), pressed in before the nose goes on" % (ball.volume / 1000 * P["BAL_RHO"], ball.volume / 1000, P["BAL_RHO"]), mass_g=0.0)

P.update(LAY={k: [round(float(c), 2) for c in v] for k, v in LAY.items()}, DECK1=DECK1, DECK2=DECK2, ZU=round(ZU, 2),
         CAP_HOLES=CAP_HOLES, CAP_PINS=CAP_PINS, TP_SCREW=[TP_SCREW_Y, TP_SCREW_Z], RING_XS=RING_XS, JST=JST, JST_X=JST_X, CAP_X=CAP_X,
         LINE_TIE=dict(axis=[X_TP, TIE_YC, TIE_ZB], r_centre=TIE_R, bore=P["TIE_BORE"], post_d=round(2 * TIE_RP, 2), mouths_y=[TIE_YC - TIE_R, TIE_YC + TIE_R],
                       block=[round(JST_BLK[0], 2), X_TP, TIE_YC - TIE_W, TIE_YC + TIE_W, JST_BLK[1], round(TIE_TOP, 2)], window=list(P["TIE_WIN"]), mouth_r=P["TIE_MOUTH_R"],
                       root_fillet=3.0, post_root_r=TIE_RT), HARDWARE=HARDWARE, LEAD_SLOT=list(LEAD_SLOT),
         D1_UP=D1_UP, D2_WEDGE=D2_WEDGE, CAM_TUBE_X0=CAM_TUBE_X0,
         CPL_OUT=CPL_OUT)
P["TIE"] = dict(holes=[[L, round(_strand_yz(L, s_)[0], 2), TIE_ZB] for s_ in (1, -1)], knot=[round(TIE_KX, 2), TIE_KY, TIE_ZB],
                line_d=1.2, knot_r=2.0, u=dict(axis=[X_TP, TIE_YC, TIE_ZB], r=TIE_R, bore=P["TIE_BORE"]), line_z=TIE_ZB, line_y=TIE_KY)
add("tow_line", line_mesh(), "electronics", "#e9c46a", printable=False, step=False,
    note="Tow line Ø1.2 (v37 round 4): round the post in the FRAME's tie block: in through the tail cover's window into one mouth of the U tunnel (r %.1f, bore %.1f, z %.1f), round the post, out of the other mouth, and a bowline with a stopper about 3 mm behind the tail face (inside the pusher's Ø14 hole). Threaded from outside at any time with the curved threader; the cover never touches it" % (TIE_R, P["TIE_BORE"], TIE_ZB))
P["EDGE_FIX"] = EDGE_LOG
json.dump(dict(version=os.environ.get("KV", "v36"), P=P, ground=GROUND, parts=parts), open(os.path.join(OUT, "parts.json"), "w"), indent=1)
print("parts:", len(parts), "L =", L, "t =", round(time.time() - T0), "s")
