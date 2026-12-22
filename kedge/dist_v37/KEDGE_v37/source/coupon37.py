"""KEDGE v37 FIT COUPON: one small PLA print (plus a few TPU pieces) that tries every critical v37 joint at three clearances, so the
big parts get fits that work on Harry's printer. python3 coupon37.py OUT PACK
Read the numbers as 1 / 2 / 3 notches cut in the edge next to each feature (1 = tightest). Each row uses the same clearance names as
kedge_v37.py's fit table (FIT), so the result goes straight back into the generator (KOV_FIT='{"run": 0.5}' etc.).
v37 round 3 (review S3): every feature is printed the way it prints in the real part: the frame's journals, coupler and plug bores and
four of the five insert holes are HORIZONTAL (the frame prints belly down), the leg cheek's D bore is horizontal (the leg prints crown
down), the arm's can tube lies on its side with its bridged top and its lock-wire groove (the arm prints on its side), the arm head's
D bore and the holder's well stay vertical. Plus a PRESS row (the 0.05 press fits) and the TPU leg plug.
Rows:
  A  run    the pod axle journal (Ø9 + 0.3 / 0.4 / 0.5, horizontal, round as the frame's) and the leg coupler bore (Ø6 + the same,
            horizontal teardrop as the frame's): the Ø9 and Ø6 D pins must turn freely, no wobble
  B  key    the arm head's D bore on the Ø9 D pin (vertical, as the arm prints): + 0.1 / 0.2 / 0.3, slides on by hand, no turning
            play; and (round 4) the leg cheek's SIX-FLAT bore on the six-flat Ø6 pin (horizontal, as the leg prints): the flats 0.02 /
            0.03 / 0.05 over the pin's, round + 0.10: slides on by hand, no turning play (snug, like the stub sockets)
  C  insert heat-set insert holes Ø3.8 / 4.0 / 4.5 x 6 (round 7: his 'M3 x 4 x 5' may be 4 wide and 5 long or 5 wide and 4 long), HORIZONTAL (four of the five are: caps, tail cover) and one
            vertical set (the holder's)
  D  pocket the holder's 12 x 10 well (+ 0.2 / 0.3 / 0.4 a side, vertical) and the drill can's D tube LYING DOWN with its round top
            bridged as on the arm (+ 0.1 / 0.15 / 0.25 a side): the real motor slides in by hand, no play
  E  slide  the tray channel (gap 1.4 / 1.6 / 1.8) and the cover hook (+ 0.2 / 0.3 / 0.4 a side)
  F  snap   the nose: three spigot rings, groove 0.3 / 0.45 / 0.6; the TPU test rings snap in
  G  wire   the lock wire: two bushing stubs LYING DOWN (as the arm prints) with the groove, radial play 0.10 / 0.15 a side (v37 round 3
            default 0.15), two hub rings (standing, as the auger prints) with the one-mouth hole and its tail slot
  H  press  0.00 / 0.05 / 0.10 under nominal: the deploy coupler's D socket (horizontal, on the real N20's stub), the capacitor's cup
            (Ø8, on the real capacitor): it must hold by itself, go on by hand
  M jst     0.10 / 0.20 / 0.30 over the size: the white 2-pin socket's pocket (5.75 x 7.4, 6.0 deep, its pins out through the window; round 8)
  I  grip   three TPU leg plugs (+ 0.10 / 0.15 / 0.20 over the frame's Ø6.35 D bore) and the PLA bore block (horizontal): it must stay
            in when shaken and come out with an M3 screw threaded in and pulled
  J  snug   the leg coupler's stub socket (round 4, review N2): three horizontal D holes (flat down, as the coupler prints) Ø3.1 with the
            flat 0.02 / 0.03 / 0.05 over the N20 stub's: it slides on by hand, no turning play you can feel, and pulls off
  K  grip   the drill leads' slot in the rail (round 4 review): an upright 2.0 wall with three 2.4 tall stadium slots 0.9 / 1.0 / 1.1
            wide (the dart has 1.0), standing as the rail prints: two real Ø1.1 silicone leads one above the other must pull through
            with a firm pull and stay put when the wire is waved
  L  motor  the MOTOR GAUGE (round 6): the frame's pocket for the right-angle worm motors as a small open tower: the real motor drops in with
            its back end down, its shaft sits in the middle of the two round slots, its top is level with the rim
Also: the NUT GAUGES L and R (the drills: the M3 nut's distance from the gearbox face, 1 / 2 notches; their C slot passes the jam insert;
L has the auger's hex pocket and the insert's round bore to try the nut and the insert in), the INSERT WRENCH (round 4, review N7: a
split Ø4.1 bore squeezed round the insert's knurl with pliers, so the knurl is not crushed), two LINE THREADERS (round 4, review N1:
curved needles on the tie tunnel's radius, the line's end taped along the thin tail strip) and the paperclip FORMER (a Ø6.6 post: a paperclip
wrapped round it has the threader's radius), PLA.
Pins (the male halves, nominal size): Ø9 D pin, Ø6 D pin, 12 x 10 plug, 1.2 test strip, hook."""
import sys, os, json, math
from build123d import *
import trimesh, numpy as np
OUT, PK = sys.argv[1], sys.argv[2]; os.makedirs(PK, exist_ok=True)
P = json.load(open(f"{OUT}/parts.json"))["P"]
FIT = P.get("FIT", {})

def bx(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)
def cylz(d, l, z0, x=0, y=0):
    return Pos(x, y, z0 + l / 2) * Cylinder(d / 2, l)
def dz(d, l, z0, x=0, y=0, flat=None):                 # D hole / pin along z: flat at +flat on the y side
    f = d / 2 - 0.5 if flat is None else flat
    return cylz(d, l, z0, x, y) - bx(x - d, x + d, y + f, y + d, z0 - 1, z0 + l + 1)
def notches(x, y, n, z1):                               # n notches on the bar edge at y (count = which clearance)
    return [bx(x - 1.6 + 1.4 * k, x - 1.0 + 1.4 * k, y - 0.6, y + 0.01, z1 - 1.0, z1 + 0.01) for k in range(n)]

T = 6.0                                                 # bar height
parts = {}
def cyly_(d, l, y0, x=0, z=0):
    return Pos(x, y0 + l / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, l)
def tear_y_(d, l, y0, x=0, z=0):                        # horizontal teardrop hole along y (point up), as the frame's
    r = d / 2; a = r / math.sqrt(2)
    sk = Circle(r) + Polygon((-a, a), (a, a), (0, r * math.sqrt(2)), align=None)
    return Pos(x, y0, z) * extrude(Plane.XZ * sk, amount=-l)
def dy_(d, l, y0, x=0, z=0, flat=None):                  # horizontal D hole along y, flat on top
    f = d / 2 - 0.5 if flat is None else flat
    return cyly_(d, l, y0, x, z) - bx(x - d, x + d, y0 - 1, y0 + l + 1, z + f, z + d)

T = 6.0                                                 # bar height
parts = {}
# --- bar 1: A (run, horizontal), B (key: the arm head's D bore vertical, the leg cheek's D bore horizontal), C (inserts horizontal + vertical)
W1 = 8.0                                                # bar depth (y): the horizontal holes run through it
cuts = []; x = 6.5
for k, c in enumerate([0.3, 0.4, 0.5]):                 # A: Ø9 journal (round) and Ø6 leg coupler bore (teardrop), horizontal
    cuts += [cyly_(9.0 + c, W1 + 2, -1, x=x, z=7.0), tear_y_(6.0 + c, W1 + 2, -1, x=x + 11.0, z=6.0)] + notches(x + 5.5, W1, k + 1, 14.0)
    x += 22.0
CHF, CROT, CTOP = P.get("LEG_CPL_HF", 2.8), P.get("LEG_CPL_ROT", 0.0), P.get("LEG_CPL_FLAT", 2.28)
def six_cut(f, y0, y1, degs=None):                     # the slabs beyond the leg coupler's six flats (or those at degs), along y
    cut = None
    for a_ in ([CROT + 60.0 * i_ for i_ in range(6)] if degs is None else degs):
        sl = Rot(0, -a_, 0) * bx(f, f + 6, y0, y1, -6, 6)
        cut = sl if cut is None else cut + sl
    return cut
for k, g in enumerate([0.02, 0.03, 0.05]):              # B (round 4): the leg cheek's SIX-FLAT bore, horizontal, its D flat DOWN (the leg prints
    hole = Pos(x, 0, 6.0) * (cyly_(6.10, W1 + 2, -1) - six_cut(CHF + g, -2, W1 + 3, P["LEG_DRIVE_DEG"]))   # crown down); round 5: four side flats
    cuts += [hole] + notches(x, W1, k + 1, 14.0)
    x += 10.0
for k, d in enumerate([3.8, 4.0, 4.5]):                 # C: insert holes 6 deep, horizontal (from the front face)
    cuts += [cyly_(d, 6.0, -0.01, x=x, z=6.0)] + notches(x, W1, k + 1, 14.0)
    x += 7.0
bar1 = bx(0, x, 0, W1, 0, 14.0)
for c in cuts:
    bar1 = bar1 - c
parts["coupon_bar_A_B_C"] = bar1
# vertical: the arm head's D bore (B) and the holder's insert hole (C), on a flat plate
cuts = []; x = 7.0
for k, c in enumerate([0.1, 0.2, 0.3]):
    cuts += [dz(9.0 + c, T + 2, -1, x=x, y=6.5, flat=(9.0 / 2 - 0.5) + c / 2)] + notches(x, 14.0, k + 1, T)
    x += 12.0
for k, d in enumerate([3.8, 4.0, 4.5]):
    cuts += [cylz(d, 6.0, T - 6.0 + 0.01, x=x, y=7.0)] + notches(x, 14.0, k + 1, T)
    x += 7.0
bar1v = bx(0, x - 2.0, 0, 14, 0, T)
for c in cuts:
    bar1v = bar1v - c
parts["coupon_bar_B_C_vertical"] = bar1v

# --- bar 2: D: the holder's well (vertical) and the drill can's D tube LYING DOWN (axis y, flats at the sides, round top bridged)
cuts = []; x = 9.0
for k, c in enumerate([0.2, 0.3, 0.4]):
    cuts += [bx(x - 6 - c, x + 6 + c, 3.0 - c, 13.0 + c, T - 4.0, T + 1)] + notches(x, 17.0, k + 1, T)
    x += 16.5
bar2 = bx(0, x - 6.0, 0, 17, 0, T)
for c in cuts:
    bar2 = bar2 - c
parts["coupon_bar_D_well"] = bar2
cuts = []; x = 9.0; WT = 10.0
for k, c in enumerate([0.1, 0.15, 0.25]):               # the can: Ø12 round with 10 flats; the arm prints with the flats top and bottom
    can = cyly_(12.0 + 2 * c, WT + 2, -1, x=x, z=6.75) & bx(x - 7.0, x + 7.0, -2, WT + 2, 6.75 - 5.0 - c, 6.75 + 5.0 + c)   # (the top flat is bridged)
    cuts += [can] + notches(x, WT, k + 1, 13.5)
    x += 16.0
bar2b = bx(0, x - 7.0, 0, WT, 0, 13.5)
for c in cuts:
    bar2b = bar2b - c
parts["coupon_bar_D_can_tube"] = bar2b

# --- bar 3: row E (tray channel, cover hook): profiles extruded along x (short), standing on the bed
bar3 = bx(0, 60, 0, 14, 0, 2.0)
x = 4.0
for k, g in enumerate([1.4, 1.6, 1.8]):                 # tray channel: ledge top at z 3.0, lip underside at 3.0 + g, 12 long
    bar3 = bar3 + bx(x, x + 12, 0, 3.0, 2.0, 3.0 + g + 1.2) - bx(x - 1, x + 13, 1.2, 3.1, 3.0, 3.0 + g)
    for n_ in notches(x + 6, 14.0, k + 1, 2.0): bar3 = bar3 - n_
    x += 14.0
parts["coupon_bar_E_tray"] = bar3
# cover hook: a lip on a wall (the frame's rail lip); the hook's 1.2 toe slides in under it along x with + c a side (gap 1.2 + 2c)
bar4 = bx(0, 50, 0, 12, 0, 2.0)
x = 3.0
for k, c in enumerate([0.2, 0.3, 0.4]):
    g = 1.2 + 2 * c
    bar4 = bar4 + bx(x, x + 12, 0, 2.5, 2.0, 2.0 + g + 1.2) + bx(x, x + 12, 2.5, 5.0, 2.0 + g, 2.0 + g + 1.2)
    for n_ in notches(x + 6, 12.0, k + 1, 2.0): bar4 = bar4 - n_
    x += 15.0
parts["coupon_bar_E_hook"] = bar4
# --- row F: the nose snap. Three PLA spigot rings (r 19, 5 long) with the groove for a bead 0.3 / 0.45 / 0.6 deep (groove = bead
# circle + 0.05, as the generator), and three TPU rings (the nose's rear 5 mm, 1.3 wall) with the matching bead (r = depth + 0.25)
R1 = 19.0
for k, dpt in enumerate([0.3, 0.45, 0.6]):
    ring = Cylinder(R1, 5.0) - Cylinder(R1 - 2.0, 6.0)
    ring = ring - Solid.make_torus(R1 + 0.25, dpt + 0.3, plane=Plane.XY)
    for n_ in [bx(R1 - 2.5, R1 + 0.5, -0.4 + 1.4 * j - 1.4 * k / 2, 0.2 + 1.4 * j - 1.4 * k / 2, 1.5, 3.0) for j in range(k + 1)]:
        ring = ring - n_                                  # notches on the inside edge
    parts["coupon_F_spigot_%d" % (k + 1)] = Pos(0, 0, 2.5) * ring
    tr = Cylinder(R1 + 0.2 + 1.3, 5.0) - Cylinder(R1 + 0.2, 6.0)
    tr = (tr + Solid.make_torus(R1 + 0.25, dpt + 0.25, plane=Plane.XY)) & Cylinder(R1 + 0.2 + 1.3, 5.0)
    for j in range(k + 1):
        tr = tr - bx(R1 + 0.6, R1 + 2.0, -0.4 + 1.4 * j, 0.2 + 1.4 * j, 1.5, 3.0)
    parts["coupon_F_tpu_ring_%d" % (k + 1)] = Pos(0, 0, 2.5) * tr
# --- row G: the lock wire. Stub = the arm's bushing (r BUSH) LYING DOWN on a 45 deg keel (as the arm prints), its groove; ring = the
# auger's base (bore 16.3, OD 18.7, standing as the auger prints) with the hub groove, the one-mouth hole and its tail slot (P["LOCK_WIRE"])
LW = P["LOCK_WIRE"]; SH = 8.5; RB = P.get("SLEEVE_BORE", 16.3) / 2 - FIT.get("run", 0.4) / 2
for k, play in enumerate([0.10, 0.15]):
    rb = LW["bushing_groove"][0] - 2 * (play - FIT.get("wire", 0.15))           # the groove bottom for this play (the hub groove stays)
    L0 = 8.0
    stub = Pos(0, 0, RB + 0.6) * Rot(0, 90, 0) * (Cylinder(RB, L0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(5.0, 30))
    stub = stub + Pos(L0 / 2, 0, 0) * (Box(L0, 1.8, RB + 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN)))          # keel to the bed
    g0, g1 = LW["bushing_groove"][1] - SH, LW["bushing_groove"][2] - SH
    stub = stub - Pos(g0, 0, RB + 0.6) * Rot(0, 90, 0) * (Cylinder(RB + 1, g1 - g0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(rb, g1 - g0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    stub = stub + bx(-2.0, 0.01, -RB - 1.5, RB + 1.5, 0, 2 * RB + 2.0)                        # a flange at x 0: the arm's shoulder face
    for j in range(k + 1):
        stub = stub - bx(-2.1, -0.5, -RB - 1.6, -RB - 0.9, 1.0 + 1.4 * j, 1.6 + 1.4 * j)
    parts["coupon_G_stub_%d" % (k + 1)] = stub
    ring = Cylinder(9.35, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(8.15, 7.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    h0, h1 = LW["hub_groove"][1] - SH - 0.2, LW["hub_groove"][2] - SH - 0.2
    ring = ring - (Pos(0, 0, h0) * (Cylinder(LW["hub_groove"][0], h1 - h0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(8.0, h1 - h0, align=(Align.CENTER, Align.CENTER, Align.MIN))))
    rr = LW["d"] / 2 + play; zc = LW["x"] - SH - 0.2
    td = [(rr * math.cos(a), rr * math.sin(a)) for a in np.linspace(math.radians(-225), math.radians(45), 28)] + [(0.0, rr * math.sqrt(2))]
    hole = extrude(Plane.XZ.offset(1.0) * Polygon(*td, align=None), amount=-7.0)       # one mouth (+y), to 1.0 past the tangent point
    ring = ring - Pos(LW["r_centre"], 0, zc) * hole
    ym = math.degrees(math.atan2(math.sqrt(9.35 ** 2 - LW["r_centre"] ** 2), LW["r_centre"]))
    arc = [(9.85 * math.cos(math.radians(a)), 9.85 * math.sin(math.radians(a))) for a in np.linspace(ym - 4, ym + 25, 10)]
    arc += [(LW["hub_groove"][0] - 0.55) * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) for a in np.linspace(ym + 25, ym - 4, 10)]
    ring = ring - Pos(0, 0, zc - (LW["d"] / 2 + play)) * extrude(Polygon(*[tuple(p) for p in arc], align=None), amount=LW["d"] + 2 * play)
    for j in range(k + 1):
        ring = ring - bx(-9.6, -8.6, -0.3 + 1.4 * j, 0.3 + 1.4 * j, 4.5, 6.01)
    parts["coupon_G_ring_%d" % (k + 1)] = ring
# --- row H: PRESS (0.00 / 0.05 / 0.10 under nominal): the deploy coupler's Ø3 D socket on the N20 stub (horizontal, as the coupler prints
# on its D flat: the crown unsupported), the capacitor's Ø8 cup (vertical, as the frame)
cuts = []; x = 5.0; WH = 10.0
for k, pr in enumerate([0.0, 0.05, 0.10]):
    cuts += [dy_(3.0 - pr, 7.0, WH - 7.0 + 0.01, x=x, z=3.0, flat=1.03 - pr / 2)] + notches(x, 0.6, k + 1, 9.0)
    cuts += [cylz(8.0 - pr, 5.0, 9.0 - 5.0 + 0.01, x=x + 10.0, y=5.0)]
    x += 17.5
barH = bx(0, x - 2.0, 0, WH, 0, 9.0)
for c in cuts:
    barH = barH - c
parts["coupon_bar_H_press"] = barH
# --- row M (round 8): the JST-XH 2-pin header's pocket as the frame has it (lying: 5.75 across, 7.4 up, 6.0 deep, 1.0 of the header stands out),
# +0.10 / 0.20 / 0.30 on the size, the pin window behind it. A piece of its own, so it can be printed alone
cuts = []; x = 1.5
for k, g in enumerate([0.10, 0.20, 0.30]):
    xc = x + 5.75 / 2; zc = 1.3 + 3.7
    cuts += [bx(xc - 2.875 - g / 2, xc + 2.875 + g / 2, 1.6, 7.7, zc - 3.7 - g / 2, zc + 3.7 + g / 2), bx(xc - 2.075, xc + 2.075, -1, 1.7, zc - 2.9, zc + 2.9)]
    cuts += [loft([Plane(origin=(xc, 7.2, zc), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Rectangle(5.75 + g, 7.4 + g), Plane(origin=(xc, 7.7, zc), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Rectangle(6.75 + g, 8.4 + g)])]
    cuts += notches(xc, 7.6, k + 1, 10.0)
    x += 5.75 + 2.6
barM = bx(0, x - 1.1, 0, 7.6, 0, 10.0)
for c in cuts:
    barM = barM - c
parts["coupon_bar_M_socket"] = barM
# --- row I: the TPU leg plugs (+0.10 / 0.15 / 0.20 over the bore) and the PLA block with three of the frame's Ø6.35 D bores (horizontal)
DB, FZ = 6.35, 2.33                                     # the bore and its flat (above the axis), as the frame's
cuts = []; x = 5.5
for k, g in enumerate([0.10, 0.15, 0.20]):
    cuts += [dy_(DB, 6.0, -0.01, x=x, z=4.5, flat=FZ)] + notches(x, 6.0, k + 1, 9.0)
    pl = Pos(0, 0, 0) * (Cylinder((DB + g) / 2, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Pos(0, FZ - 0.08, 0) * Box(10, 10, 10, align=(Align.CENTER, Align.MIN, Align.MIN)))
    pl = pl - Cylinder(1.25, 10)
    for j in range(k + 1):
        pl = pl - bx(-3.6, -2.6, -0.3 + 1.4 * j - 1.4, 0.3 + 1.4 * j - 1.4, 3.0, 4.01)
    parts["coupon_I_tpu_plug_%d" % (k + 1)] = pl
    x += 9.0
barI = bx(0, x - 3.5, 0, 6.0, 0, 9.0)
for c in cuts:
    barI = barI - c
parts["coupon_bar_I_plug_bores"] = barI
# --- the NUT GAUGES: a C block NUT_SET thick that slides round the drill shaft against the gearbox face; run the nut down onto it.
# Round 3 (one nut + a brass insert as its jam nut): the C slot is 4.6 wide so it also passes the insert (the right drill has its insert
# on the gearbox side); the L gauge also has the auger's hex pocket (5.5 + 0.35 across the flats: the nut drops in, turns a few degrees)
# and the insert's round bore (Ø JAM_BORE: the insert drops through), both standing as the auger prints. Round 4: the right drill's nut
# sits further out (its insert starts 2.5 from the gearbox face): gauge R, two notches
HXR = (P.get("NUT_AF", 5.5) + 0.35) / math.sqrt(3)
for tag, NS, nn in (("L", P.get("NUT_SET", 6.4), 1), ("R", P.get("NUT_SET_R", 7.5), 2)):
    g_ = bx(-12.5, 12.5, -5.0, 5.0, 0, NS) - bx(-2.3, 2.3, 0.0, 6.0, -1, NS + 1) - cylz(4.6, NS + 2, -1)
    if tag == "L":
        g_ = g_ - Pos(-7.6, 0, -1) * extrude(RegularPolygon(HXR, 6), amount=NS + 2) - cylz(P.get("JAM_BORE", 5.0), NS + 2, -1, x=7.6)
    for j in range(nn):
        g_ = g_ - bx(10.0 - 1.4 * j, 10.6 - 1.4 * j, -5.01, -4.4, NS - 1.0, NS + 0.01)
    parts["coupon_nut_gauge_" + tag] = g_
# --- INSERT WRENCH (round 4, review N7): a split Ø4.1 bore; slip it over the jam insert, squeeze the jaws with pliers, turn
wr = bx(0, 26, -4.5, 4.5, 0, 5.0) - cylz(4.1, 7, -1, x=5.0) - bx(-1, 5.0, -0.5, 0.5, -1, 6)
parts["coupon_insert_wrench"] = wr
# --- LINE THREADERS (round 4, review N1): a 180 deg arc on the tie tunnel's centreline radius: a 1.4 x 1.4 needle (rounded tip) for
# 125 deg, then a 0.8 x 1.4 tail strip on the inside of the arc; the line's end lies along the strip's outside and is taped to it (strip
# + line + tape 2.0 x 1.4 in the Ø3.0 tunnel). It is turned through the tunnel like a curved needle (threader37.py sweeps it)
LT = P.get("LINE_TIE", {}); RC = float(LT.get("r_centre", 4.0))
def sector(r0, r1, a0, a1, n=48):
    t = np.radians(np.linspace(a0, a1, n))
    return [(r1 * math.cos(a), r1 * math.sin(a)) for a in t] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in t[::-1]]
for k in range(2):
    ox = 8.0 + 16.0 * k
    nd = extrude(Polygon(*sector(RC - 0.7, RC + 0.7, 0.0, 125.0), align=None), amount=1.4)
    nd = nd + Pos(RC * math.cos(math.radians(125)), RC * math.sin(math.radians(125)), 0) * Cylinder(0.7, 1.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tl = extrude(Polygon(*sector(RC - 1.0, RC - 0.2, -55.0, 0.5), align=None), amount=1.4)
    parts["coupon_line_threader_%d" % (k + 1)] = Pos(ox, 0, 0) * (nd + tl)
# --- the paperclip FORMER: a paperclip (Ø1.0) wrapped round the post (Ø 2 (r_centre - 0.6) - 1.0) is a ring 0.6 inside the tunnel's
# centreline, so with the line taped along its outside the pair rides in the middle of the bore (threader37 sweeps it)
parts["coupon_paperclip_former"] = bx(-7, 7, -7, 7, 0, 2.0) + cylz(2 * (RC - 0.6) - 1.0, 9.0, 1.99)   # round 4: the ring 0.6 inside the tunnel's centreline (the taped line rides outside it)
# --- J snug (round 4, review N2): the leg coupler's stub socket, Ø SHAFT + 0.10, horizontal, its D flat DOWN (as the coupler prints on
# its own D flat), the flat 0.02 / 0.03 / 0.05 over the stub's (1.00 from the axis)
cuts = []; x = 5.5
SD = P.get("SHAFT_D", 3.0)
for k, g in enumerate([0.02, 0.03, 0.05]):
    hole = cyly_(SD + 0.10, W1 + 2, -1, x=x, z=4.0) - bx(x - 3, x + 3, -2, W1 + 3, 4.0 - 3, 4.0 - (1.00 + g))
    cuts += [hole] + notches(x, W1, k + 1, 8.0)
    x += 8.0
barJ = bx(0, x - 2.5, 0, W1, 0, 8.0)
for c in cuts:
    barJ = barJ - c
parts["coupon_bar_J_snug"] = barJ
# --- K lead grip (round 4 review): the rail's drill lead slot, an upright stadium 2.4 tall through a 2.0 wall, the wall standing as
# the frame's rail prints (the frame prints belly down), widths 0.9 / 1.0 / 1.1 (the dart has 1.0), mouths flared 45 deg as in the rail
LS_H = P.get("LEAD_SLOT", [60.65, 61.65, 13.1, 15.5]); LS_H = LS_H[3] - LS_H[2]
wallK = bx(0, 26.0, -3.0, 5.0, 0, 1.2) + bx(0, 26.0, 0, 2.0, 0, 9.0)
x = 5.0
for k, w in enumerate([0.9, 1.0, 1.1]):
    for (y0, zd, grow, amt) in ((-0.01, (0, 1, 0), 0.0, 2.02), (-0.01, (0, 1, 0), 0.7, 0.71), (2.01, (0, -1, 0), 0.5, 0.51)):
        pl_ = Plane(origin=(x, y0, 5.5), x_dir=(0, 0, 1), z_dir=zd)
        wallK = wallK - extrude(pl_ * SlotCenterToCenter(LS_H - w, w + 2 * grow), amount=amt, taper=45 if grow else 0)
    for c in notches(x, 2.0, k + 1, 9.0):
        wallK = wallK - c
    x += 8.0
parts["coupon_wall_K_lead_grip"] = wallK
# --- L the MOTOR GAUGE (round 6; round 7: it holds the motor as the dart does): the frame's own pocket for the right-angle worm motors, cut
# out as a small open tower. The motor HANGS on the two round collars at the roots of its shafts (Ø4 x 0.5), in two U notches at the shaft's
# height (in the dart the couplers hold it there), over the two floor ledges at their real distance (DM_GAP under the can: a strip of paper
# must pass), the table is the belly cover, the rim the lid's pocket. So it proves the outside shape AND the shaft's place in the motor
# (makers' sheets: 3.96 +-0.1 or 4.0 from the box end; box and motor 33.1 +-0.2 without the bump), which no photo can
MG_W, MG_R = 1.6, P["FIT"]["pocket"]                                                        # wall, clearance
MG_B = P["N20_L"] - P["N20_SH"]; mh = 1.75 + MG_B                                            # shaft to can back; the shaft's height (1.75: can back to belly cover)
MG_L = 1.75 - 0.3; mt = mh + P["N20_SH"] + 0.25                                              # the ledges (0.3 under the can), the lid's pocket (0.25 over the box)
mx, my = P["N20_CAN_D"] / 2 + MG_R, max(P["N20_CAN_W"], 9.94) / 2 + MG_R
mg = bx(-mx - MG_W, mx + MG_W, -my - MG_W, my + MG_W, 0, mt) - bx(-mx, mx, -my, my, MG_L, mt + 1) - bx(-mx, mx, -3.4, 3.4, -1, MG_L + 0.01)
for s_ in (1, -1):                                                                           # a pad 0.2 thick on each side wall takes the collar (0.13 off the box's side)
    mg = mg + bx(-3.6, 3.6, *sorted((s_ * (9.94 / 2 + 0.13), s_ * (my + 0.1))), mh - 5.0, mt)
mg = mg - cyly_(4.3, 2 * my + 10, -my - 5, z=mh + 0.15) - bx(-2.15, 2.15, -my - 5, my + 5, mh + 0.15, mt + 1)    # (the notch's floor 2.0 under the shaft's axis: the collar's radius)
mg = mg - extrude(Plane.YZ.offset(-mx - 5) * Pos(0, 0) * make_face(Polyline((-3.2, 7), (3.2, 7), (3.2, 20), (0, 23.2), (-3.2, 20), close=True)), 2 * mx + 10)   # windows to look in
parts["coupon_motor_gauge"] = mg
# --- TRAY RACKS (round 7, two alike): an open frame 10 long that holds deck 1 on its floor and deck 2 on two ledges, as far apart as in the
# dart, so both hands are free for the wires that run between the decks. A plain outline pulled along x: prints on its end face, no supports
RK_IN, RK_L, RK_W = 11.7, 9.7, 2.4                                                            # half width inside (the BNO085 is 22.8 wide), ledges' inner edge, wall
RK_Z = P["DECK2"] - P["DECK1"]                                                                 # deck to deck
rk = bx(-RK_IN - RK_W, RK_IN + RK_W, 0, 2.4 + RK_Z + 3.2, 0, 10.0) - bx(-RK_IN, RK_IN, 2.4, 2.4 + RK_Z + 5, -1, 11)
for s_ in (1, -1):
    rk = rk + bx(*sorted((s_ * RK_L, s_ * (RK_IN + 0.1))), 2.4 + RK_Z - 1.2, 2.4 + RK_Z, 0, 10.0)      # (6.4 of air under the ledges' level: over every board of deck 1)
for k in (1, 2): parts["coupon_tray_rack_%d" % k] = rk
# --- pins (nominal, like the real parts)
parts["coupon_pin_D9"] = dz(9.0, 14.0, 0.0, flat=9.0 / 2 - 0.5)
parts["coupon_pin_D6"] = Pos(0, 0, CTOP) * (cyly_(6.0, 14.0, 0.0) - six_cut(CHF, -1, 15))   # the leg coupler's six-flat Ø6, lying on a flat as it prints
parts["coupon_plug_12x10"] = bx(-6, 6, -5, 5, 0, 8)
parts["coupon_strip_1p2"] = bx(0, 40, 0, 6, 0, 1.2)
# the cover's hook, nominal (stem and toe 1.2), standing on its profile as the covers print (round 5: lying, its toe was a 2.8 overhang),
# with a grip to hold it by
parts["coupon_hook"] = bx(0, 8.1, 0, 1.2, 0, 12) + bx(8, 9.2, 0, 4.0, 0, 12) + bx(-4.0, 0.01, -4.8, 1.2, 0, 12)

rep = {}
for n, sol in parts.items():
    p = os.path.join(PK, n + ".stl"); export_stl(sol, p, tolerance=0.01, angular_tolerance=0.1)
    m = trimesh.load(p); rep[n] = dict(vol_mm3=round(float(m.volume), 1), watertight=bool(m.is_watertight), bbox=[round(float(v), 1) for v in m.extents],
                                    material="TPU" if "tpu" in n else "PLA")
    print("%-24s %7.1f mm3  wt=%s  %s" % (n, m.volume, m.is_watertight, np.round(m.extents, 1)))
json.dump(dict(parts=rep, rows=__doc__), open(os.path.join(PK, "coupon37.json"), "w"), indent=1)
