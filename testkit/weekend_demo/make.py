"""Draws the parts of the weekend demo (mm) and writes the two print plates.  python make.py   (needs numpy, manifold3d, trimesh, networkx, lxml)
Cart: deck with rails, 4 lugged wheels that cannot turn, 2 square axles, a hand-cranked drum. Anchors: A stick, B dart shape, C plate (optional) pushed 50 mm in (80 mm only with cable plans); D blade dragged 60 cm (does it dive?)."""
import math, os
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection

HERE = os.path.dirname(os.path.abspath(__file__))
box = lambda x, y, z, at=(0, 0, 0): Manifold.cube((x, y, z), True).translate(at)
cyl = lambda d, h, at=(0, 0, 0), d2=None, n=64: Manifold.cylinder(h, d / 2, (d if d2 is None else d2) / 2, n).translate(at)      # stands on z = at
along_y = lambda m: m.rotate((-90, 0, 0))                     # a z cylinder turned to lie along +y
along_x = lambda m: m.rotate((0, 90, 0))


def octa(flats, length):
    """eight-sided bar along z, `flats` across, standing on z = 0"""
    return Manifold.cylinder(length, flats / 2 / math.cos(math.pi / 8), -1, 8).rotate((0, 0, 22.5))


# ------------------------------------------------------------------ cart, in driving position: x forward, z up, top of deck plate at z = 0
AX, AXZ, RAIL_Y, RAIL_H = 55, -19, 42, 22          # axle places, axle height under the deck top, rail middle, rail depth
UP_Y, DRUM_X, DRUM_Z = 22, -10, 40                 # winch uprights, drum
CRANK = 30                                          # crank, middle to middle: turns freely above the deck and the wheels


def deck():
    d = box(164, 90, 5, (0, 0, -2.5))
    for s in (1, -1):
        d += box(144, 6, RAIL_H, (-4, s * RAIL_Y, -5 - RAIL_H / 2))
        for x in (-AX, AX): d -= box(8.5, 8, 8.5, (x, s * RAIL_Y, AXZ))                     # square: the axle, and so the wheel, cannot turn
    d += box(4, 78, RAIL_H, (74, 0, -5 - RAIL_H / 2)) + box(12, 6, RAIL_H, (70, RAIL_Y, -5 - RAIL_H / 2)) + box(12, 6, RAIL_H, (70, -RAIL_Y, -5 - RAIL_H / 2))      # front web with the line hole
    d -= along_x(cyl(4.5, 12, (0, 0, -6))).translate((74, 0, -18))
    d -= box(8, 14, 12, (64, 0, -2))                                                          # the line goes down through the deck
    for s in (1, -1):
        d -= box(16.4, 6.4, 12, (DRUM_X, s * UP_Y, -2))                                       # slots for the winch uprights
        for x in (-70, -32): d -= box(6, 8, 12, (x, s * 45, -2))                             # notches for two rubber bands that hold a bag of sand
    return d


def upright():
    """winch side, drawn standing: tongue goes through the deck, one M3 screw from below"""
    u = box(20, 6, DRUM_Z, (0, 0, DRUM_Z / 2)) + along_y(cyl(20, 6, (0, 0, -3))).translate((0, 0, DRUM_Z)) + box(16, 6, 4.8, (0, 0, -2.4))
    u -= along_y(cyl(8.9, 10, (0, 0, -5))).translate((0, 0, DRUM_Z))
    u -= cyl(2.6, 12, (0, 0, -6))                                                             # the screw cuts its own thread
    return u


def washer():
    """big washer under the screw head, from below the deck"""
    return cyl(14, 2.4) - cyl(3.4, 4, (0, 0, -1))


def wheel():
    """axis = z, outer face up (as printed)"""
    W = 16
    w = cyl(64, W) - cyl(56, W + 2, (0, 0, -1)) + cyl(18, W)
    for k in range(5): w += box(21, 4, 6, (18.5, 0, 3)).rotate((0, 0, 72 * k))
    for k in range(12): w += box(6, 3, W, (34, 0, W / 2)).rotate((0, 0, 30 * k))             # lugs: they dig
    w -= box(8.3, 8.3, W + 2, (0, 0, W / 2))
    w -= cyl(12.5, 15, (0, 0, 4))                                                             # screw head sits deep inside: 4 mm floor under it
    return w


def axle():
    """square bar 8 x 8, lying, an M3 screw into each end"""
    L = 90 + 2 * (2 + 4) - 0.4
    a = box(L, 8, 8, (0, 0, 4))
    for s in (1, -1): a -= along_x(cyl(2.6, 14, (0, 0, -7))).translate((s * L / 2, 0, 4))
    return a


def drum():
    """tube with two rims, printed standing; thread the line through the small hole in the lower rim and knot it outside"""
    d = cyl(22, 2.5) + cyl(22, 3, (0, 0, 2.5), d2=16) + cyl(16, 29, (0, 0, 5.5)) + cyl(16, 3, (0, 0, 31.5), d2=22) + cyl(22, 2.5, (0, 0, 34.5))
    d -= octa(8.4, 40).translate((0, 0, -1))
    return d - cyl(2.5, 9, (9, 0, -1))


def spindle():
    """eight-sided, lying: head, then through upright, drum, upright, crank; M3 screw in the end"""
    L = 58
    a = octa(8, L) + cyl(13, 3, (0, 0, -3))
    a -= cyl(2.6, 14, (0, 0, L - 13))
    a = a.translate((0, 0, -L / 2)).rotate((0, 90, 0))
    a ^= box(200, 200, 100, (0, 0, -4 + 50))                                                   # flat bottom so that it lies well
    return a.translate((0, 0, 4))


def crank():
    """arm with knob, printed flat, knob up"""
    c = box(CRANK, 10, 6, (CRANK / 2, 0, 3)) + cyl(16, 6) + cyl(12, 6, (CRANK, 0, 0)) + cyl(10, 24, (CRANK, 0, 6))
    return c - octa(8.2, 8).translate((0, 0, -1))


# ------------------------------------------------------------------ anchors, drawn as pushed in: tip at z = 0, sand surface at z = 80
def stick():
    point = Manifold.extrude(CrossSection([[(-2, 0), (2, 0), (6.6, 10), (6.6, 121), (-6.6, 121), (-6.6, 10)]]), 14).rotate((90, 0, 90)).translate((-7, 0, 0))     # pointed from two sides only: the third side stays flat on the bed
    s = octa(12, 120) ^ point
    for z in (50, 80): s -= along_x(cyl(4.5, 30, (0, 0, -15))).translate((0, 0, z))              # holes for the line at 5 and 8 cm
    return s


def dart():
    """the SHAPE of our dart (body, nose, two screws at the sides). It is pushed in here, it does not drill"""
    b = Manifold.cylinder(26, 2, 13) + cyl(26, 70, (0, 0, 26))
    for s in (1, -1):
        rib = Manifold.extrude(CrossSection([[(-1, -1.2), (6.5, -1.2), (6.5, 1.2), (-1, 1.2)]]), 40, n_divisions=40, twist_degrees=720 * s).translate((s * 15, 0, 40))
        b += cyl(8, 72, (s * 15, 0, 24)) + rib + Manifold.cylinder(8, 0.6, 4).translate((s * 15, 0, 16)) + box(5, 6, 66, (s * 12.5, 0, 63))      # up to the tail: printed tail down, nothing hangs
    for z in (50, 80): b -= along_y(cyl(5, 40, (0, 0, -20))).translate((0, 0, z))               # holes for the line at 5 and 8 cm
    return b


# C the plate (optional third print)
def plate():
    """flat plate 90 wide with a pointed end and a stem; line hole at 80 mm"""
    p = CrossSection([[(0, 0), (45, 22), (45, 96), (-45, 96), (-45, 22)]])
    p = Manifold.extrude(p, 4).rotate((90, 0, 0)).translate((0, 2, 0))                        # x wide, z up, y thick
    p += box(12, 8.9, 108, (0, 2.45, 62)) + box(40, 8.9, 8, (0, 2.45, 110))                         # stem on the back, grip bar to pull it out
    for z in (50, 80): p -= along_y(cyl(5, 20, (0, 0, -10))).translate((0, 0, z))
    return p


# ------------------------------------------------------------------ D the dragged blade: keel along x (point forward, +x), keel underside at z = 0
V = math.tan(math.radians(18))                      # each wing rises 18 degrees from the keel
T = 2.2                                             # blade thickness
PIVOT, LINK, ANGLES, SHANK = (20, 15), 35, (30, 22), 236


def along(pts, length):
    """a shape drawn in (y, z), pulled along +x from x = 0"""
    return Manifold.extrude(CrossSection([pts]), length).rotate((90, 0, 90))


def across(pts, width):
    """a shape drawn in (x, z), `width` thick across y, in the middle"""
    return Manifold.extrude(CrossSection([pts]), width).rotate((90, 0, 0)).translate((0, width / 2, 0))


def blade():
    """nothing flat under it, point 2 mm, 30 or 22 degrees to the shank, line 20 cm from the middle of the blade
    pointed V blade 130 x 110, half ring over the back (it rolls the plough upright), two cheeks for the shank; printed standing on its back"""
    plan = Manifold.extrude(CrossSection([[(0, -55), (45, -55), (130, -1), (130, 1), (45, 55), (0, 55)]]), 60).translate((0, 0, -10))
    b = along([(-55, 55 * V), (0, 0), (55, 55 * V), (55, 55 * V + T), (0, T), (-55, 55 * V + T)], 130) ^ plan
    ring = [(55 * math.cos(math.radians(a)), 55 * V + 55 * math.sin(math.radians(a))) for a in range(0, 181, 5)]
    ring += [(50 * math.cos(math.radians(a)), 55 * V + 50 * math.sin(math.radians(a))) for a in range(180, -1, -5)]
    b += along(ring, 5) + along([(-55, 55 * V), (-50, 50 * V), (-50, 55 * V + T), (-55, 55 * V + T)], 5) + along([(55, 55 * V), (55, 55 * V + T), (50, 55 * V + T), (50, 50 * V)], 5)
    for s in (1, -1):
        b += across([(0, 1.5), (66, 1.5), (59, 39), (41, 39), (0, 23)], 3).translate((0, s * 4.8, 0))
    for ang in (None,) + ANGLES:                                                          # pivot hole, then one hole for each angle
        x, z = PIVOT if ang is None else (PIVOT[0] + LINK * math.cos(math.radians(ang)), PIVOT[1] + LINK * math.sin(math.radians(ang)))
        b -= along_y(cyl(3.4, 24, (0, 0, -12))).translate((x, 0, z))
    for x in (CUP_X - 19, CUP_X + 19): b -= cyl(3.4, 14, (x, 0, -5))
    return b


def shank():
    """from the pivot along +x, printed flat"""
    s = across([(-6, -3), (-3, -6), (45, -6), (SHANK, -4.5), (SHANK + 6, -2), (SHANK + 6, 2), (SHANK, 4.5), (45, 6), (-3, 6), (-6, 3)], 6)
    for x, d in ((0, 3.4), (LINK, 3.4), (SHANK, 4.5)): s -= along_y(cyl(d, 20, (0, 0, -10))).translate((x, 0, 0))
    return s


CUP_X = 94


def cup():
    """the weight in the point (6 one-dollar coins, 54 g): a cup upside down over them, two M3 screws with nuts"""
    c = cyl(30, 26, (CUP_X, 0, 0))
    for s in (1, -1):
        ear = box(10, 10, 9, (CUP_X + s * 19, 0, 4.5)); gusset = box(1, 10, 1, (CUP_X + s * 14.2, 0, 17))
        c += Manifold.batch_hull([ear, gusset])
    c -= cyl(26.5, 24, (CUP_X, 0, 0))
    for s in (1, -1): c -= cyl(3.4, 40, (CUP_X + s * 19, 0, -5))
    for s in (1, -1): c -= cyl(6.5, 30, (CUP_X + s * 19.8, 0, 7))                        # room for the screw head
    return c - along([(-40, -20), (40, -20), (40, 40 * V + T), (0, T), (-40, 40 * V + T)], 140)


def plough(angle):
    """blade and shank put together"""
    return blade() + shank().rotate((0, -angle, 0)).translate((PIVOT[0], 0, PIVOT[1])), cup()


# ------------------------------------------------------------------ print layout: every part as it lies on the bed
def lay(m, rot=None):
    if rot: m = m.rotate(rot)
    x0, y0, z0, x1, y1, z1 = m.bounding_box(); return m.translate((-x0, -y0, -z0))


def parts():
    up = lay(upright(), (90, 0, 0))
    return dict(deck=lay(deck(), (180, 0, 0)), wheel=lay(wheel()), axle=lay(axle()), upright=up, washer=lay(washer()), drum=lay(drum()), spindle=lay(spindle()), crank=lay(crank()),
                stick=lay(stick(), (0, 90, 0)), dart=lay(dart(), (180, 0, 0)), blade=lay(blade(), (0, -90, 0)), shank=lay(shank(), (90, 0, 0)), cup=lay(cup(), (180, 0, 0)), plate=lay(plate(), (90, 0, 0)))


PLATES = {"plate_1_cart": [("deck", 1, [(5, 5)]), ("wheel", 4, [(175, 5), (175, 85), (5, 100), (85, 100)]), ("axle", 2, [(5, 180), (5, 193)]), ("upright", 2, [(170, 170), (195, 170)]),
                           ("washer", 3, [(170, 232), (187, 232), (204, 232)]), ("drum", 1, [(222, 170)]), ("spindle", 1, [(5, 207)]), ("crank", 1, [(80, 210)])],
          "plate_2_anchors": [("blade", 1, [(5, 5)]), ("dart", 1, [(125, 5)]), ("cup", 1, [(185, 5)]), ("stick", 1, [(5, 130)]), ("shank", 1, [(5, 150)])],
          "plate_3_optional": [("plate", 1, [(5, 5)])]}


def mesh(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts))


if __name__ == "__main__":
    P = parts(); os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    for k, m in P.items():
        t = mesh(m); assert t.is_watertight and len(m.decompose()) == 1, (k, t.is_watertight, len(m.decompose())); t.export(os.path.join(HERE, "stl", k + ".stl"))
        print(f"{k:8s} {np.round(t.extents, 1)}  {t.volume / 1000:6.1f} cm3 solid")
    for name, items in PLATES.items():
        placed = []
        for k, n, at in items:
            assert len(at) == n, k
            for x, y in at: placed.append((k, P[k].translate((x + 2, y + 2, 0))))
        for i, (a, ma) in enumerate(placed):
            x0, y0, _, x1, y1, z1 = ma.bounding_box(); assert x1 <= 256 and y1 <= 256 and z1 <= 250, (name, a, "off the bed", x1, y1)
            for b, mb in placed[i + 1:]:
                u0, v0, _, u1, v1, _ = mb.bounding_box(); assert x1 + 1 < u0 or u1 + 1 < x0 or y1 + 1 < v0 or v1 + 1 < y0, (name, a, b, "too close")
        sc = trimesh.Scene()
        for i, (k, m) in enumerate(placed): sc.add_geometry(mesh(m), node_name=f"{k}_{i}", geom_name=f"{k}_{i}")
        sc.export(os.path.join(HERE, name + ".3mf"))
        print(name, len(placed), "pieces")
