"""KEDGE v37 FIT COUPON: one small PLA print (plus one tiny TPU ring) that tries every critical v37 joint at three clearances, so the
big parts get fits that work on Harry's printer. python3 coupon37.py OUT PACK
Read the numbers as 1 / 2 / 3 notches cut in the edge next to each feature (1 = tightest). Each row uses the same clearance names as
kedge_v37.py's fit table (FIT), so the result goes straight back into the generator (KOV_FIT='{"run": 0.5}' etc.).
Rows (all holes vertical, the part flat on the bed, no supports):
  A  run    Ø9 axle pin in its journal and Ø6 leg pin in the knuckle bore: holes Ø9 / Ø6 + 0.3 / 0.4 / 0.5 (v37 default 0.4)
  B  key    D bores for the arm head on the Ø9 D coupler and the leg cheek on the Ø6 D coupler: + 0.1 / 0.2 / 0.3 (default 0.2)
  C  insert M3 x 4 x 5 heat-set insert holes Ø3.9 / 4.0 / 4.1 x 6 deep (default 4.0, as base)
  D  pocket the holder in its well (a 12 x 10 plug in 12 x 10 pockets + 0.2 / 0.3 / 0.4 a side, default 0.3) and the drill can in its
            tube (the real motor in 12 x 10 D tubes + 0.1 / 0.15 / 0.25 a side, v36 0.15)
  E  slide  the tray channel (a 1.2 strip between a ledge and a lip, gap 1.4 / 1.6 / 1.8, default 1.6) and the cover hook (a 1.2 hook
            under a lip, + 0.2 / 0.3 / 0.4 a side, default 0.3)
  F  snap   the nose: three spigot ring segments with the groove 0.3 / 0.45 / 0.6 deep (default 0.45); the TPU test ring (printed with
            the TPU parts) snaps into each: pick the one that holds by hand and still comes off
  G  wire   the drill's lock wire (v37 round 2): two bushing stubs (the arm's Ø15.8 end with the wire groove, channel play 0.10 / 0.20
            a side, default 0.10) and two hub rings (the auger's base: bore 16.3, OD 18.7, its groove and the tangential hole). Slide a
            ring on its stub, push a straightened paperclip (Ø1.0) in through the hole round the groove, bend the tail into the hole's
            mouth: the ring must spin freely and not come off when you pull hard. Use the 0.10 pair unless the wire jams
Pins (the male halves, nominal size, printed standing): Ø9 D pin, Ø6 D pin, 12 x 10 plug, 1.2 test strip, hook, TPU ring."""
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
# --- bar 1: rows A (run), B (key), C (inserts): 3 x 3 + 3 x 3 + 3 holes
holes, cuts = [], []
bar1 = bx(0, 98, 0, 16, 0, T)
cols = [0.3, 0.4, 0.5]
x = 6.5
for k, c in enumerate(cols):                            # A: Ø9 and Ø6 + run
    cuts += [cylz(9.0 + c, T + 2, -1, x=x, y=5.0), cylz(6.0 + c, T + 2, -1, x=x, y=12.0)] + notches(x, 16.0, k + 1, T)
    x += 11.0
for k, c in enumerate([0.1, 0.2, 0.3]):                 # B: D bores + key (flat gap half of it)
    cuts += [dz(9.0 + c, T + 2, -1, x=x, y=5.0, flat=(9.0 / 2 - 0.5) + c / 2), dz(6.0 + c, T + 2, -1, x=x, y=12.0, flat=1.9 + c / 2)] + notches(x, 16.0, k + 1, T)
    x += 11.0
for k, d in enumerate([3.9, 4.0, 4.1]):                 # C: insert holes 6 deep
    cuts += [cylz(d, 6.0, T - 6.0 + 0.01, x=x, y=8.0)] + notches(x, 16.0, k + 1, T)
    x += 6.5
bar1 = bx(0, x + 1.0, 0, 16, 0, T)
for c in cuts:
    bar1 = bar1 - c
parts["coupon_bar_A_B_C"] = bar1

# --- bar 2: rows D (holder pocket, drill can tube)
cuts = []; x = 9.0
for k, c in enumerate([0.2, 0.3, 0.4]):                 # holder: 12 x 10 pockets, 4 deep (a plug 12 x 10 goes in)
    cuts += [bx(x - 6 - c, x + 6 + c, 3.0 - c, 13.0 + c, T - 4.0, T + 1)] + notches(x, 17.0, k + 1, T)
    x += 16.5
for k, c in enumerate([0.1, 0.15, 0.25]):               # drill can: Ø12 round with 10 flats, through (the real motor slides in)
    can = cylz(12.0 + 2 * c, T + 2, -1, x=x, y=8.0) & bx(x - 7, x + 7, 8.0 - 5.0 - c, 8.0 + 5.0 + c, -2, T + 2)
    cuts += [can] + notches(x, 17.0, k + 1, T)
    x += 16.5
bar2 = bx(0, x - 6.0, 0, 17, 0, T)
for c in cuts:
    bar2 = bar2 - c
parts["coupon_bar_D"] = bar2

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
# --- row G: the lock wire. Stub = the arm's bushing (Ø15.8) on a Ø22 flange (its top is the arm's shoulder face); ring = the auger's
# base (bore 16.3, OD 18.7, from 0.2 over the shoulder); grooves and hole as the generator (P["LOCK_WIRE"])
LW = P.get("LOCK_WIRE", dict(d=1.0, bushing_groove=[7.45, 10.05, 11.25], hub_groove=[8.65, 9.925, 11.375], r_centre=8.05, x=10.65))
SH = 8.5                                                # the shoulder face (arm frame x)
for k, play in enumerate([0.10, 0.20]):
    rb = LW["bushing_groove"][0] - 2 * (play - 0.10)
    stub = Cylinder(11.0, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) + Pos(0, 0, 2.0) * Cylinder(7.9, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    g0, g1 = LW["bushing_groove"][1] - SH + 2.0, LW["bushing_groove"][2] - SH + 2.0
    stub = stub - (Pos(0, 0, g0) * (Cylinder(9.0, g1 - g0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(rb, g1 - g0, align=(Align.CENTER, Align.CENTER, Align.MIN))))
    stub = stub - Cylinder(5.0, 30)                     # (hollow: less plastic)
    for j in range(k + 1):
        stub = stub - bx(9.6, 11.1, -0.3 + 1.4 * j, 0.3 + 1.4 * j, 1.0, 2.1)
    parts["coupon_G_stub_%d" % (k + 1)] = stub
    rh = LW["hub_groove"][0] + 2 * (play - 0.10) * 0.0
    ring = Cylinder(9.35, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(8.15, 7.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    h0, h1 = LW["hub_groove"][1] - SH - 0.2, LW["hub_groove"][2] - SH - 0.2
    ring = ring - (Pos(0, 0, h0) * (Cylinder(rh, h1 - h0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(8.0, h1 - h0, align=(Align.CENTER, Align.CENTER, Align.MIN))))
    rr = LW["d"] / 2 + 0.10; zc = LW["x"] - SH - 0.2
    td = [(rr * math.cos(a), rr * math.sin(a)) for a in np.linspace(math.radians(-225), math.radians(45), 28)] + [(0.0, rr * math.sqrt(2))]
    hole = extrude(Plane.XZ.offset(-8.0) * Polygon(*td, align=None), amount=16.0)     # a through chord, y -8..8 (teardrop point up)
    ring = ring - Pos(LW["r_centre"], 0, zc) * hole
    for j in range(k + 1):
        ring = ring - bx(-9.6, -8.6, -0.3 + 1.4 * j, 0.3 + 1.4 * j, 4.5, 6.01)
    parts["coupon_G_ring_%d" % (k + 1)] = ring
# --- pins (nominal, like the real parts)
parts["coupon_pin_D9"] = dz(9.0, 14.0, 0.0, flat=9.0 / 2 - 0.5)
parts["coupon_pin_D6"] = dz(6.0, 14.0, 0.0, flat=1.9)
parts["coupon_plug_12x10"] = bx(-6, 6, -5, 5, 0, 8)
parts["coupon_strip_1p2"] = bx(0, 40, 0, 6, 0, 1.2)
parts["coupon_hook"] = bx(0, 12, 0, 1.2, 0, 8) + bx(0, 12, 0, 4.0, 8, 9.2)        # stem + toe 1.2 (the cover's hook, nominal)

rep = {}
for n, sol in parts.items():
    p = os.path.join(PK, n + ".stl"); export_stl(sol, p, tolerance=0.01, angular_tolerance=0.1)
    m = trimesh.load(p); rep[n] = dict(vol_mm3=round(float(m.volume), 1), watertight=bool(m.is_watertight), bbox=[round(float(v), 1) for v in m.extents],
                                    material="TPU" if "tpu" in n else "PLA")
    print("%-24s %7.1f mm3  wt=%s  %s" % (n, m.volume, m.is_watertight, np.round(m.extents, 1)))
json.dump(dict(parts=rep, rows=__doc__), open(os.path.join(PK, "coupon37.json"), "w"), indent=1)
