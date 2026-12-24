"""Round 11: the new small shapes of the dart, in dart coordinates (mm: x nose 0 to tail 160, y left +, z up). Used by kedge_v37.py (the dart) and by
small_plate.py (the plate he can print today), so both are the same shape. No glue, nothing held by a tight fit alone, nothing bought."""
import math
from build123d import *
def bx(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1)); return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)
def cx(d, x0, x1, y=0, z=0): return Pos((x0 + x1) / 2, y, z) * Cylinder(d / 2, x1 - x0, rotation=(0, 90, 0))
def pyz(pts, x0, x1): return Pos(x0, 0, 0) * extrude(Plane.YZ * Polygon(*pts, align=None), amount=x1 - x0, dir=(1, 0, 0))
def pxz(pts, y0, y1): return Pos(0, y0, 0) * extrude(Plane.XZ * Polygon(*pts, align=None), amount=y1 - y0, dir=(0, 1, 0))
def pxy(pts, z0, z1): return Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=z1 - z0, dir=(0, 0, 1))
def cham(s, f, d, tag=""):
    e = [q for q in s.edges() if f(q)]
    try:
        o = chamfer(e, d); return o if o.is_valid else s
    except Exception: print("   round 11: chamfer left out", tag); return s
def rnd(s, f, d):
    e = [q for q in s.edges() if f(q)]
    try:
        o = fillet(e, d); return o if o.is_valid else s
    except Exception: print("   round 11: round left out"); return s

# ---------------------------------------------------------------- battery bay. ZC = the cells' axis. Measured cell: 18.66 x 36.87, button 0.72 proud
ZC = -9.0; CELL_D, CELL_L, BTN = 18.66, 36.87, .72
SPRING_ROOM = 3.5                                    # the spring's pocket is this deep behind the hard seat (it was squeezed to 4.4 before)
REAR_ROOM = 3.0                                      # from the last button to the floor of the rear pocket: plate 0.5 + soft bridge, squeezed
PLATE_T, STRIP_T, SQ = .5, .3, 1.0                   # thin plate (AA holder, 0.3 to 0.8), strip, how far the bridge is squeezed
def seat_fill(xw, xs, ztop):
    """the hard seat at the nose end: the wall is filled up to the cell's flat end (xs), so a landing presses the cell on a wide thick ring, not on the spring"""
    s = bx(xw - .01, xs, -8.0, 8.0, -19.6, ZC + 5.5)                       # 8.0 wide and no higher than 5.5 over the cells' axis: over and beside it the wires climb over the front wall (wirepath37: higher, they did not all get through)
    return cham(s, lambda e: abs(e.center().X - xs) < 1e-3 and abs(e.center().Z - ZC - 5.5) < 1e-3, .8)
def seat_cuts(xw, xs, ztop, mirror=False):
    """the spring's round pocket (its floor SPRING_ROOM behind the seat), open upward so that the spring goes in from above, and its wire's way out to the left"""
    f = xs - SPRING_ROOM; o = cx(9.8, f, xs + 1, z=ZC) + bx(xw, xs + 1, -4.9, 8.9, ZC, ztop + 1) + bx(f, xw + .1, 0.0, 8.9, -7.0, -2.0)
    return o + Solid.make_cone(4.9 - .01, 4.9 + .6, .61, Plane(origin=(xs - .6, 0, ZC), z_dir=(1, 0, 0)))
def rear_cuts(xw):
    """the soft bridge's place in the rear wall, 0.8 deep"""
    return bx(xw - 1, xw + .8, -6.8, 6.8, ZC - 7.1, ZC - .3) + bx(xw - 1, xw + .8, -7.1, 7.1, ZC - .31, ZC + 4.3)
BR = dict(w=12.6, z0=ZC - 6.8, z1=ZC + 4.0, leaf=1.2, side=1.6, ridge=.5, collar=.8)
BR["leg"] = REAR_ROOM + SQ - PLATE_T - BR["ridge"] - BR["leaf"]       # free height of the legs: 1.8
def bridge(xf, squeezed=0.0):
    """SOFT BRIDGE (TPU) behind the rear battery plate; xf = the pocket's floor, it stands to -x. Two legs, a leaf, a ridge the plate lies on, a collar
    left, right and below round the plate. squeezed: legs drawn shorter by that much (as it sits in the dart, for the collision check)"""
    b = BR; h = b["leg"] - squeezed; w = b["w"] / 2; s = lambda u: xf - u
    o = bx(s(h), s(h + b["leaf"]), -w, w, b["z0"], b["z1"])
    for q in (1, -1):
        o = o + bx(s(0), s(h + .1), q * (w - b["side"]), q * w, b["z0"], b["z1"])
        o = o + pxy([(s(h - .7), q * (w - b["side"] + .01)), (s(h + .05), q * (w - b["side"] + .01)), (s(h + .05), q * (w - b["side"] - .7))], b["z0"], b["z1"])      # inside corners
        o = o + bx(s(h + b["leaf"] - .01), s(h + b["leaf"] + b["collar"]), q * 4.8, q * w, b["z0"], b["z1"])
    o = o + bx(s(h + b["leaf"] - .01), s(h + b["leaf"] + b["collar"]), -w, w, b["z0"], ZC - 4.8) + bx(s(h + b["leaf"] - .01), s(h + b["leaf"] + b["ridge"]), -2, 2, b["z0"], b["z1"])
    return o
COL = dict(t=.8, hole=6.0, d=9.4)
def collar(xs):
    """SOFT COLLAR (TPU, 0.8) over the battery spring, in the mouth of its pocket. Only the spring's thin front end comes through the hole; its wide coils stay behind.
    A cell put in backwards then meets the spring with its button only, never with the rim (minus) round it. The upper part fills the way in from above, so nothing
    is open there either; the seat holds it left, right and below, the cell in front, the spring behind"""
    a, b = xs - .05 - COL["t"], xs - .05; o = cx(COL["d"], a, b, z=ZC) + bx(a, b, -4.65, 8.6, ZC + .25, ZC + 5.2)
    return o - cx(COL["hole"], a - 1, b + 1, z=ZC)
DISC = dict(d=18.2, hole=8.0, t=.4)
def disc(x0):
    """SOFT RING (TPU, 0.4) round a cell's button, on both cells: it covers the whole rim (minus). The button (0.72) stands through its hole and holds it in place;
    the cells hold it from both sides. Its corner, up and to the left, stands between the solder joint and the cell"""
    r = DISC["d"] / 2; a = math.radians(4); ear = pyz([(0, ZC), (0, ZC + r), (8.6, ZC + r), (8.6, ZC)], x0, x0 + DISC["t"])
    ear = rnd(ear, lambda e: abs(e.center().Y - 8.6) < 1e-3 and abs(e.center().Z - ZC - r) < 1e-3, 1.5)
    return cx(DISC["d"], x0, x0 + DISC["t"], z=ZC) + ear - cx(DISC["hole"], x0 - 1, x0 + 2, z=ZC)

# ---------------------------------------------------------------- the ON plug's key. The plug is JST XH, 2 pins; its flange's back at x 159.8
KZ0 = -15.9                                          # its flat underside = the print bed
FINGER_X = 150.5
def key():
    """KEY for the ON plug: the plug's own wire loop goes round its CROSSBAR (the loop is closed after that, so it can not come off). Its BLOCK covers the charge
    socket. Its FINGER goes into the empty slot at the left beside the ON socket; at the charge socket there is no slot, so there the finger stops the
    plug before it reaches the socket"""
    block = bx(157.2, 159.6, -6.7, -.4, KZ0, -8.4)
    right = bx(159.95, 165.0, -6.6, 3.3, KZ0, -13.75) + bx(158.5, 160.0, -6.6, -.1, KZ0, -13.75)
    left = bx(159.95, 163.0, 5.6, 9.2, KZ0, -12.95) + bx(157.4, 159.6, 7.1, 9.55, KZ0, -12.95) + bx(159.5, 160.0, 7.1, 9.2, KZ0, -12.95)
    bar = bx(159.95, 165.0, 3.2, 5.7, -13.9, -13.1) + bx(162.3, 165.0, 3.2, 5.7, -14.7, -13.1) + bx(162.3, 165.0, 5.6, 7.4, KZ0, -13.1)
    right = right + pxz([(165.0, -13.75), (162.3, -13.75), (162.3, -13.45), (165.0, -13.45)], 2.0, 3.3)
    fing = bx(FINGER_X, 157.5, 8.35, 9.55, KZ0, -12.95) + pyz([(9.5, -14.25), (10.85, -12.95), (9.5, -12.95)], FINGER_X, 159.3) + bx(156.5, 157.6, 7.1, 9.55, KZ0, -12.95)          # a thicker foot where the finger grows out
    k = block + right + left + bar + fing
    k = cham(k, lambda e: abs(e.center().X - FINGER_X) < 1e-3, .4)
    k = cham(k, lambda e: abs(e.center().X - 159.6) < 1e-3 and e.center().Z > -13.7 and e.center().Y < 0, .5)          # the block's back, where the finger pulls
    k = cham(k, lambda e: abs(e.center().Z + 12.95) < 1e-3 and e.center().X > 161 and e.center().Y > 7, .4)
    k = cham(k, lambda e: abs(e.center().Y + 6.6) < 1e-3 and abs(e.center().Z + 13.75) < 1e-3, .4)
    k = cham(k, lambda e: abs(e.center().X - 165.0) < 1e-3 and e.center().Y < 2.0 and e.center().Z > KZ0 + .1, .5)
    return k
def cover_cut(x0, x1):
    """the slot for the finger: the tail cover's opening goes further to the left on the ON side only"""
    return bx(x0, x1, 0.5, 11.5, -30, -12.65)                          # 0.3 round the finger
def test_mark(x1):
    """the word TEST, 0.6 deep in the outer face of the small plate's tail cover: that cover has the slot of the real one and must never be taken for it"""
    return extrude(Plane(origin=(x1 - .6, 0, 4.2), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Text("TEST", font_size=6.5, font_style=FontStyle.BOLD), amount=2)
def plug_loop():
    """the ON plug as it sits (body, flange) and its wire loop round the key's bar (22 AWG, 1.6 thick)"""
    p = bx(157.01, 159.8, 1.07, 6.15, -16.35, -10.65) + bx(159.0, 159.8, 1.95, 6.78, -17.15, -9.85)
    path = [(159.7, -12.25), (166.0, -12.25), (166.4, -13.0), (166.4, -15.4), (165.8, -15.6), (162.2, -15.6), (161.4, -14.75), (159.7, -14.75)]
    for (a, b), (c, d) in zip(path, path[1:]):
        L = math.hypot(c - a, d - b); p = p + Pos((a + c) / 2, 4.45, (b + d) / 2) * Rot(0, 90 - math.degrees(math.atan2(d - b, c - a)), 0) * Cylinder(.8, L)
    for a, b in path[1:-1]: p = p + Pos(a, 4.45, b) * Sphere(.8)
    return p

# ---------------------------------------------------------------- dummy in the camera's place
def lens_dummy(cz=-2.4, cam=(13.99, 14.59), front=3.9, back=19.8):
    """SOFT DUMMY (TPU) in the camera's place: closes the hole in the nose; the nose holds it in front, the body behind, like the camera. Open at the back"""
    w, h = cam[0] / 2 - .2, cam[1] / 2 - .2; x0, x1 = front + .2, back - .4
    b = bx(x0, x1, -w, w, cz - h, cz + h); b = rnd(b, lambda e: abs(e.position_at(0).X - e.position_at(1).X) > 5, 1.0)
    iw, ih = w - 1.8, h - 1.8; xi = x0 + 6.4
    cav = bx(xi, x1 + 1, -iw, iw, cz - ih, cz + ih) + loft([Plane(origin=(xi + .01, 0, cz), z_dir=(1, 0, 0), x_dir=(0, 1, 0)) * Rectangle(2 * iw, 2 * ih), Plane(origin=(xi - 3.6, 0, cz), z_dir=(1, 0, 0), x_dir=(0, 1, 0)) * Rectangle(2 * iw - 7.2, 2 * ih - 7.2)])
    stub = cx(9.2, .4, x0 + .1, z=cz); stub = cham(stub, lambda e: abs(e.center().X - .4) < 1e-3, .5)
    return b + stub - cav

# ---------------------------------------------------------------- the test box for ONE battery cell: the same seat, spring pocket, rear pocket as in the dart
def test_box():
    xs = 61.0; xw = 58.6; tip = xs + CELL_L; xr = tip + REAR_ROOM - .8; zt = -.4                # xr = the rear wall's face
    r = CELL_D / 2 + .27; b = bx(xw - 2.3, xs, -10.9, 10.9, -19.6, zt) + bx(xr, xr + 2.0, -10.9, 10.9, -19.6, zt) + bx(xw, xr + .1, -10.9, 10.9, -19.6, ZC)
    b = b - cx(2 * r, xs, xr, z=ZC) - bx(xs + 8, xr - 9, -4.5, 4.5, -30, -15) - bx(xs + 7, xr - 9, -20, 20, -14.0, 0)          # windows: see the cell, push it from below
    b = b - seat_cuts(xw, xs, zt) - rear_cuts(xr) - bx(xr - 1, xr + 3, 1.5, 12, -4.7, zt + 1) - bx(xw - 1, xs + 1, 8.6, 12, -7.0, zt + 1)
    return b, dict(xs=xs, xw=xw, tip=tip, xr=xr)
