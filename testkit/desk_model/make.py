"""GrappStar desk model: draws the 12 printed parts, checks them and writes the print files.
    python make.py            (needs: manifold3d trimesh numpy scipy lxml networkx)
Scale 1:3 for dart and launcher. Units mm. Model frame: +X = where the launcher throws, -Y = the side you look at, Z up, deck top = 0.
Nothing throws: no spring, no motor. Only the dart lifts out, its drills swing out, its leg unfolds, and the rail tilts.
"""
import os, sys, math, json
import numpy as np, trimesh
import manifold3d as mf
from manifold3d import Manifold as M, CrossSection as CS

HERE = os.path.dirname(os.path.abspath(__file__))
C = 0.25                                   # clearance per side between parts that slide or slot
SEG = 72
COL = dict(black="#1c1d20", orange="#E8622C", blue="#2353c4", grey="#b9bdc2")

# ------------------------------------------------------------------ small helpers
def box(x0, x1, y0, y1, z0, z1): return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def cylz(r, z0, z1, x=0, y=0, r2=None): return M.cylinder(z1 - z0, r, r if r2 is None else r2, SEG).translate((x, y, z0))
def cyly(r, y0, y1, x=0, z=0, r2=None): return M.cylinder(y1 - y0, r, r if r2 is None else r2, SEG).rotate((-90, 0, 0)).translate((x, y0, z))
def cylx(r, x0, x1, y=0, z=0, r2=None): return M.cylinder(x1 - x0, r, r if r2 is None else r2, SEG).rotate((0, 90, 0)).translate((x0, y, z))
def poly(pts, h):
    pts = [(float(a), float(b)) for a, b in pts]
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return M.extrude(CS([pts if a > 0 else pts[::-1]]), h)
def xz(pts, y0, y1): return poly(pts, y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))      # outline in (x,z), thickness along y
def union(a): return M.batch_boolean(list(a), mf.OpType.Add)
def hull(a): return union(a).hull()
def capsule(p, q, r, h): return hull([cylz(r, 0, h, *p), cylz(r, 0, h, *q)])
def rbox(x0, x1, y0, y1, z0, z1, r): return hull([cylz(r, z0, z1, x, y) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)])

# ------------------------------------------------------------------ launcher geometry
PIV = np.array([0.0, 0.0, 55.0]); TILT = 38.0                        # rail pivot and the angle it is shown at
def on_rail(m, tilt=TILT): return m.rotate((0, -tilt, 0)).translate(tuple(PIV))          # rail frame: s along +x, n up, pivot at 0
def rail_pt(s, n, tilt=TILT):
    a = math.radians(tilt); return PIV + np.array([s * math.cos(a) - n * math.sin(a), 0, s * math.sin(a) + n * math.cos(a)])
WEB = 8.0                                   # half width of the rail beam
FY0, FY1 = WEB + C, WEB + C + 3.0           # the two side plates of the A-frame
SLAB0, SLAB1 = 8.0, 11.6                    # the rail's top plate (n)
DART_N = SLAB1 + 4.75                       # axis of the dart above the pivot
DART_S = 58.0                               # s of the joint between nose and body
DETENT_R, DETENTS = 12.0, (24.0, 38.0, 50.0)
DECK = (-66.0, 70.0, -36.0, 24.0, -9.0)     # x0 x1 y0 y1 bottom

# ------------------------------------------------------------------ 5x7 letters, strokes of 1.4 mm
GLYPH = dict(G=[((4, 6), (3, 7), (1, 7), (0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (2.3, 3))], R=[((0, 0), (0, 7), (3, 7), (4, 6), (4, 4.5), (3, 3.5), (0, 3.5)), ((2, 3.5), (4, 0))],
             A=[((0, 0), (0, 5), (2, 7), (4, 5), (4, 0)), ((0, 2.6), (4, 2.6))], P=[((0, 0), (0, 7), (3, 7), (4, 6), (4, 4.5), (3, 3.5), (0, 3.5))],
             S=[((4, 6), (3, 7), (1, 7), (0, 6), (0, 4.6), (1, 3.6), (3, 3.4), (4, 2.4), (4, 1), (3, 0), (1, 0), (0, 1))], T=[((0, 7), (4, 7)), ((2, 7), (2, 0))])
def word(text, unit, stroke, gap, h):
    out, x = [], 0.0
    for ch in text:
        for line in GLYPH[ch]:
            out += [capsule((x + a[0] * unit, a[1] * unit), (x + b[0] * unit, b[1] * unit), stroke / 2, h) for a, b in zip(line, line[1:])]
        x += 4 * unit + gap
    return union(out).translate((-(x - gap) / 2, -3.5 * unit, 0)), x - gap

# The front edge of the deck is a 45 degree face; the letters sit in a pocket in it.
CH = 11.0                                   # size of the chamfer
def on_front(m):                            # from flat (letters in x,y, height +z) onto the sloped face
    cz = -4.4; cy = DECK[2] + CH + cz                    # a point on the sloped face; nothing may reach under the deck
    return m.rotate((45, 0, 0)).translate((2.0, cy, cz))

LU, LS, LZ = 1.08, 1.5, 2.6                 # letter unit, stroke, height
def letters():
    """flat: a narrow bar at the back (z 0..0.8) holds the letters, their faces are on top"""
    txt, w = word("GRAPPSTAR", LU, LS, 3.0, LZ)
    bar = box(-w / 2 + 0.3, w / 2 - 0.3, -0.9, 0.9, 0, 0.8)
    for x in LB:                                                 # two pairs of click bumps
        for s in (-1, 1): bar += M.sphere(0.6, 24).translate((x, s * 0.6, 0.4)) ^ box(x - 2, x + 2, -3, 3, 0, 0.8)
    return bar + txt.translate((0, 0, 0.8)), w
LB = (-23.0, 23.0)                          # where the letters click
SINK = 2.0                                  # the part sits this deep: bar and the letters' feet are inside the deck, only the letters show
def letter_seat():
    """cut out of the sloped face: every letter with clearance, and the bar under them"""
    _, w = letters()
    holes, _ = word("GRAPPSTAR", LU, LS + 2 * C, 3.0 - 0.0, 4.0)
    for x in LB:
        for s in (-1, 1): holes += M.sphere(0.65, 24).translate((x, s * (0.9 + C), -0.4))      # (-0.4 + 0.8 - SINK = the bumps' height)
    return holes.translate((0, 0, 0.8 - SINK)) + box(-w / 2 + 0.3 - C, w / 2 - 0.3 + C, -0.9 - C, 0.9 + C, -SINK, 0.8 - SINK + 0.05)

def deck():
    x0, x1, y0, y1, zb = DECK
    prof = [(y0, zb), (y1, zb), (y1, -1.0), (y1 - 1.0, 0), (y0 + CH, 0), (y0, -CH)] if -CH > zb else [(y0, zb), (y1, zb), (y1, -1), (y1 - 1, 0), (y0 + CH, 0), (y0 + CH + zb, zb)]
    b = poly([(p[0], p[1]) for p in prof], x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))
    b = b ^ rbox(x0, x1, y0 - 2, y1, zb - 1, 1, 4.0)
    b -= on_front(letter_seat())
    # a dovetail channel from the back end: the A-frame slides in, its flanges are held under the lips
    b -= dovetail(AF_X0 - C, x1 + 1, FY1 + DT + C, FY1 + C, -2.0, 0.0) + box(AF_X0 - C, x1 + 1, -FY1 - C, FY1 + C, -0.01, 1)
    # socket of the motor post
    b -= box(MT_X - 5 - C, MT_X + 5 + C, MT_Y0 - C, MT_Y1 + C, -4.5, 1)
    for sx in (-1, 1): b -= M.sphere(1.15, 32).translate((MT_X + sx * (5 + C), (MT_Y0 + MT_Y1) / 2, -2.3))
    # solar cells: a grid of shallow grooves behind the frame
    gy = FY1 + DT + C + 1.0                                     # the cells lie behind the dovetail channel
    for x in np.arange(34.0, x1 - 6, 6.0): b -= box(x - 0.4, x + 0.4, gy, y1 - 1.6, -0.6, 1)
    b -= box(34.0, x1 - 8, (gy + y1 - 1.6) / 2 - 0.4, (gy + y1 - 1.6) / 2 + 0.4, -0.6, 1)
    for x in (x0 + 5, x1 - 5):                                  # four screw heads
        for y in (y0 + CH + 3.5, y1 - 4.5): b += cylz(2.2, -0.1, 0.9, x, y) - cylz(0.9, 0.2, 2, x, y)
    b += M.sphere(1.2, 32).translate((AF_X0 + 6, 0, -2.75))     # the click that stops the A-frame sliding back
    for x in WHEEL_X:
        for s in (-1, 1): b += wheel(x, s)
    return b

WHEEL_X, WHEEL_R = (-53.0, 57.0), 8.6
def wheel(x, s):
    """half sunk into the side of the deck; flat where it meets the bed (45 degrees, no support)"""
    ya, yb = (DECK[2] - 4.0, DECK[2] + 10.0) if s < 0 else (DECK[3] - 0.5, DECK[3] + 5.0)
    zc = -3.0; zb = DECK[4]
    w = cyly(WHEEL_R - 1.0, ya, yb, x, zc)
    for i in range(16):
        w += box(-1.0, 1.0, 0, yb - ya, WHEEL_R - 1.6, WHEEL_R).rotate((0, i * 22.5 + 11.25, 0)).translate((x, ya, zc))
    yo = ya if s < 0 else yb
    w -= cyly(5.0, yo - 0.9, yo + 0.9, x, zc) - cyly(2.4, yo - 2, yo + 2, x, zc)
    return w ^ box(x - 20, x + 20, ya - 1, yb + 1, zb, 30)

AF_X0, AF_X1 = -20.0, 30.0
DT = 1.9                                    # how far the dovetail's flanges reach out
def dovetail(x0, x1, wide, narrow, z0, z1):
    return hull([box(x0, x1, -wide, wide, z0, z0 + 0.01), box(x0, x1, -narrow, narrow, z1 - 0.01, z1)])
def aframe():
    out = []
    floor = dovetail(AF_X0, AF_X1, FY1 + DT, FY1, -1.9, 0.0) + box(AF_X0, AF_X1, -FY1, FY1, -0.01, 1.4)
    for s in (-1, 1):
        y0, y1 = sorted((s * FY0, s * FY1))
        side = hull([xz([(AF_X0, 0), (AF_X1, 0), (AF_X1, 1.4), (AF_X0, 1.4)], y0, y1), cyly(6.2, y0, y1, PIV[0], PIV[2])])
        inner = [(-12.5, 7), (21.0, 7), (4.2, 41.0)]
        side -= xz(inner, y0 - 1, y1 + 1)
        side += xz([(-9.0, 6.0), (-5.5, 6.0), (10.5, 30.0), (8.5, 33.0)], y0, y1)          # a brace, steep enough to print without a bridge
        out.append(side)
        for a in DETENTS:                                        # three clicks for the rail tilt, inside faces
            r = math.radians(a); p = (PIV[0] + DETENT_R * math.cos(r), PIV[2] + DETENT_R * math.sin(r))
    f = floor + union(out)
    for s in (-1, 1):                                            # support bosses for the click dimples
        y0, y1 = sorted((s * FY0, s * FY1))
        arc = [cyly(2.6, y0, y1, PIV[0] + DETENT_R * math.cos(math.radians(a)), PIV[2] + DETENT_R * math.sin(math.radians(a))) for a in (20, 31, 38, 44, 54)]
        web = [hull([a, b]) for a, b in zip(arc, arc[1:])] + [hull([arc[0], cyly(3.0, y0, y1, 3.0, 42.0)]), hull([arc[1], cyly(3.0, y0, y1, 1.0, 46.0)])]
        f += union(web)
        for a in DETENTS:
            r = math.radians(a)
            f -= M.sphere(1.15, 32).translate((PIV[0] + DETENT_R * math.cos(r), s * FY0, PIV[2] + DETENT_R * math.sin(r)))
    f -= cyly(2.5 + 0.15, -20, 20, PIV[0], PIV[2])
    f -= cyly(1.6 + 0.12, -FY1 - 1, -FY0 + 0.1, -4.0, 45.0)
    f -= M.sphere(1.25, 32).translate((AF_X0 + 6, 0, -2.65))
    f += box(AF_X0 + 2, AF_X0 + 9, -5, 5, 1.3, 4.0) + box(AF_X1 - 14, AF_X1 - 4, -6, 6, 1.3, 3.4)      # small boxes on the floor
    return f

def spring(y, s0, s1, n):
    """a spring as a ribbed round bar, flat above and below so it prints on the rail"""
    core = cylx(1.25, s0, s1, y, n)
    rings, s = [], s0 + 0.4
    while s + 1.3 < s1:
        rings.append(cylx(1.35, s, s + 0.4, y, n, r2=2.05) + cylx(2.05, s + 0.4, s + 0.9, y, n) + cylx(2.05, s + 0.9, s + 1.3, y, n, r2=1.35)); s += 1.9
    return (core + union(rings)) ^ box(s0 - 1, s1 + 1, y - 3, y + 3, n - 1.8, n + 1.8)

def rail():
    nm = (SLAB0 + SLAB1) / 2
    beam = xz([(-52, 2), (-44, -4), (16, -4), (30, 4), (66, SLAB0 - 0.0), (66, SLAB1), (-52, SLAB1)], -WEB, WEB)
    beam -= xz([(-35, 5.0), (-28, -2.0), (-21, 5.0)], -WEB - 1, WEB + 1)
    b = beam
    for s in (-1, 1):
        b -= xz([(-34, -0.6), (-28, -0.6), (-28, 0.6), (-34, 0.6)], *sorted((s * (WEB - 0.7), s * (WEB + 1))))
        for x in (30.0, 36.0, 42.0): b -= xz([(x, 5.0), (x + 3.0, 5.0), (x + 5.0, 7.0), (x + 2.0, 7.0)], *sorted((s * (WEB - 0.7), s * (WEB + 1))))
    # wings that carry the springs: only ahead of the frame and the gears
    b += box(13, 18, -19.8, 19.8, SLAB0, SLAB1) + box(64, 70, -19.8, 19.8, SLAB0, SLAB1)
    for s in (-1, 1):
        b += spring(s * 17.6, 17.5, 64.5, nm)
    b += box(66, 70, -WEB, WEB, SLAB0, SLAB1)
    # groove for the dart (axis DART_N), slot behind it for the line, and a pin that holds the dart
    half = lambda n: 7.0 * math.sqrt(2) + C * math.sqrt(2) - (DART_N - n)          # 45 degree faces that touch the dart
    n0, n1 = SLAB1 - 2.5, SLAB1 + 0.6
    b -= poly([(-half(n0), n0), (half(n0), n0), (half(n1), n1), (-half(n1), n1)], 59.6).rotate((90, 0, 90)).translate((DART_S - 46.6, 0, 0))
    b -= box(-46, 4, -1.0, 1.0, SLAB1 - 1.2, SLAB1 + 2)
    nib = DART_S - 26.0
    b += cylz(1.45, SLAB1 - 3.2, SLAB1 - 1.6, nib, 0) + cylz(1.45, SLAB1 - 1.6, SLAB1 - 0.9, nib, 0, r2=1.85) + cylz(1.85, SLAB1 - 0.9, SLAB1, nib, 0, r2=1.3)
    b -= cyly(2.5 + C, -20, 20, 0, 0)
    for s in (-1, 1):                                             # click bumps
        b += M.sphere(1.0, 32).translate((DETENT_R, s * (WEB - 0.5), 0))     # 0.25 into the frame: a soft click
    return b

def gear(x, z, r, n, y0, y1, hub=True):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; da = 2 * math.pi / n
        for f, rr in ((0.00, r - 1.5), (0.14, r + 0.3), (0.55, r + 0.3), (0.72, r - 1.5)):
            pts.append((x + rr * math.cos(a + f * da), z + rr * math.sin(a + f * da)))
    g = xz(pts, y0, y1)
    if hub:
        g -= cyly(r - 2.8, y0 - 0.01, y0 + 0.8, x, z) - cyly(r - 4.2, y0 - 1, y0 + 1, x, z)
    return g

GY0, GY1 = -FY1 - C - 3.2, -FY1 - C
def gears():
    c = [(-12.0, 37.0, 12.5, 26), (-28.0, 28.5, 6.6, 13), (-39.0, 22.0, 6.6, 13), (-49.0, 17.0, 5.4, 11)]
    g = union([gear(x, z, r, n, GY0, GY1) for x, z, r, n in c])
    pts = [(PIV[0], PIV[2])] + [(x, z) for x, z, _, _ in c]
    dx, dz = c[-1][0], c[-1][1]
    for (a, b), (d, e) in zip(pts, pts[1:]):
        g += hull([cyly(3.0, GY0, GY1, a, b), cyly(3.0, GY0, GY1, d, e)])
    g += cyly(5.0, GY0, GY1, PIV[0], PIV[2])
    g -= cyly(3.6, GY0 - 1, GY0 + 0.8, dx, dz) - cyly(2.2, GY0 - 2, GY0 + 2, dx, dz)
    g -= cyly(2.5 + 0.15, GY0 - 1, GY1 + 1, PIV[0], PIV[2])
    for s in (cyly(1.6, GY1 - 0.1, -FY0 - 0.6, -4.0, 45.0),): g += s               # second peg: the gear arm cannot turn
    return g

PIN_FLAT = 1.9
def pivot():
    """head, shaft, and a split end with two barbs. Printed lying on its flat: the two prongs bend within the layers"""
    tip = FY1 + 0.25
    p = cyly(4.0, GY0 - 1.8, GY0, PIV[0], PIV[2]) + cyly(2.5, GY0 - 0.1, tip + 0.1, PIV[0], PIV[2])
    p += cyly(2.5, tip, tip + 0.8, PIV[0], PIV[2], r2=2.9) + cyly(2.9, tip + 0.8, tip + 2.0, PIV[0], PIV[2], r2=2.2)
    p -= box(-0.55, 0.55, tip - 10, tip + 3, PIV[2] - 6, PIV[2] + 6)
    return p ^ box(-10, 10, -40, 40, PIV[2] - PIN_FLAT, PIV[2] + 6)

MT_X, MT_Y0, MT_Y1 = -8.0, -23.6, -FY1 - C - 3.2 - 1.6      # MT_Y1 = the motor's flat back
def motor():
    y0, y1 = MT_Y0, GY0 - 1.6
    post = xz([(MT_X - 5, -4.3), (MT_X + 5, -4.3), (MT_X + 5, 1), (MT_X + 4, 15), (MT_X - 4, 15), (MT_X - 5, 1)], y0, MT_Y1)
    flat = y1
    disc = cyly(7.0, y0 - 1.0, flat, MT_X + 1, 16.0)
    can = M.cylinder(26.0, 5.0, 5.0, SEG).rotate((0, 90, 0)).translate((MT_X - 22.0, flat - 3.2, 20.5))
    can += M.cylinder(3.0, 4.2, 4.2, SEG).rotate((0, 90, 0)).translate((MT_X - 25.0, flat - 3.2, 20.5))
    cap = cyly(3.8, y0 - 2.0, y0 - 0.9, MT_X + 1, 16.0)
    m = (post + disc + cap + can) ^ box(-60, 40, -40, flat, -10, 60)
    for a in (35, 155, 275):
        m -= cyly(1.0, y0 - 3, y0 - 0.4, MT_X + 1 + 5.0 * math.cos(math.radians(a)), 16 + 5.0 * math.sin(math.radians(a)))
    for sx in (-1, 1): m += M.sphere(1.0, 32).translate((MT_X + sx * (5 - 0.6), (MT_Y0 + MT_Y1) / 2, -2.3))
    m += box(MT_X - 9, MT_X + 9, y0, flat, 0.15, 6.0)                                  # electronics box at the foot
    return m

# ------------------------------------------------------------------ the dart (own frame: +x to the tail, x = 0 at the nose joint, axis = x)
AX, AZ = 8.0, 2.0                           # axle of drills and leg
R = 7.0
def dart_body():
    b = cylx(R, 0, 43, 0, 0) + cylx(R, 43, 46, 0, 0, r2=5.6)
    for s in (-1, 1): b -= box(3.0, 41.0, *sorted((s * 6.6, s * 12)), -3.4, 9)           # flats where the drills lie
    b -= cylx(3.4 + C, -0.1, 4.3, 0, 0) + cylx(3.9, 2.3, 4.3, 0, 0)                       # socket of the nose, with a groove for the click
    # slot of the leg
    b -= cyly(3.3, -1.65, 1.65, AX, AZ)
    b -= box(AX - 3.3, AX + 3.0, -1.65, 1.65, AZ, 9)
    b -= box(AX - 5.0, AX - 3.0, -1.65, 1.65, AZ + 1.2, 9)                               # room for the knee when the leg opens
    b -= box(AX - 1.0, 44.0, -1.65, 1.65, 4.6, 9)
    b -= box(37.0, 44.0, -1.65, 1.65, 3.0, 9)
    b -= cyly(1.6, -12, 12, AX, AZ)                                                       # snug on the 3.0 pin: the drills stay where you put them
    b -= cylz(1.65, -9, -3.9, 26.0, 0) + cylz(1.95, -6.0, -4.6, 26.0, 0)               # hole for the pin of the rail, with a groove: a click
    for x in (30.0, 33.0, 36.0): b -= cylx(R + 1, x, x + 0.8, 0, 0) - cylx(R - 0.6, x - 1, x + 2, 0, 0)
    b -= cyly(1.0, -1.0, 1.0, 46.0, -2.0)                                                 # eye for a thread
    return b

def nose():
    n = cylx(3.0, -9.0, -6.0, 0, 0, r2=5.2) + cylx(5.2, -6.0, -2.0, 0, 0, r2=R) + cylx(R, -2.0, 0, 0, 0)
    n -= cylx(1.8, -10, -7.0, 0, 0)
    pl = cylx(3.4, -0.1, 4.0, 0, 0) - box(0.8, 5, -0.6, 0.6, -5, 5)                       # split spigot: clicks in
    pl += cylx(3.4, 2.4, 3.2, 0, 0, r2=3.75) + cylx(3.75, 3.2, 4.0, 0, 0, r2=3.2) - box(0.8, 5, -0.6, 0.6, -5, 5)
    return n + pl

def helix(r0, r1, z0, z1, pitch, root, tip, hand, step=10):
    """a screw flight with faces at about 45 degrees, so it prints standing without support"""
    n = int((z1 - z0 - root) / pitch * 360 / step)
    V, F = [], []
    for i in range(n + 1):
        a = math.radians(i * step) * hand; z = z0 + i * step / 360 * pitch
        k = min(1.0, i / 8, (n - i) / 8); ro = r0 + 0.02 + (r1 - r0) * k
        ca, sa = math.cos(a), math.sin(a)
        for r, dz in ((r0 - 0.4, 0), (ro, (root - tip) / 2), (ro, (root + tip) / 2), (r0 - 0.4, root)):
            V.append((r * ca, r * sa, z + dz))
    q = lambda i, j: i * 4 + j
    for i in range(n):
        for j in range(4):
            a, b, c, d = q(i, j), q(i + 1, j), q(i + 1, (j + 1) % 4), q(i, (j + 1) % 4)
            F += [(a, b, c), (a, c, d)] if hand > 0 else [(a, c, b), (a, d, c)]
    s = [(q(0, 0), q(0, 1), q(0, 2)), (q(0, 0), q(0, 2), q(0, 3))]; e = [(q(n, 0), q(n, 2), q(n, 1)), (q(n, 0), q(n, 3), q(n, 2))]
    F += s + e if hand > 0 else [(a, c, b) for a, b, c in s + e]
    t = trimesh.Trimesh(np.array(V), np.array(F), process=False)
    if t.volume < 0: t.invert()
    return M(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))

DFLAT = 1.4                                  # the drill's flat side, this far from its axis
DY = 6.6 + C + DFLAT                         # |y| of a drill's axis in the dart
def drill(side):
    """drawn standing: axis z, hub at the bottom with its bore along y, tip up. side = -1 left, +1 right"""
    hub = cyly(3.6, -3.3, 3.3) ^ box(-5, 5, -5, 5, -3.3, 5)
    body = cylz(3.3, 0, 9.0) + cylz(3.3, 9.0, 10.6, r2=2.1)
    core = cylz(2.1, 10.0, 30.0) + cylz(2.1, 30.0, 34.5, r2=0.5)
    fl = helix(2.1, 3.4, 10.0, 30.5, 6.0, 3.4, 1.2, side)
    d = union([hub, body, core, fl]) ^ box(-6, 6, *sorted((-side * DFLAT, side * 6)), -6, 40)
    d -= cyly(1.58, -5, 5)                                                               # snug on the axle
    d -= cyly(2.05, *sorted((side * 1.5, side * 3.4)))                                   # outside: room for the head or the barbs
    return d
def drill_in_dart(side): return drill(side).rotate((0, 90, 0)).translate((AX, side * DY, AZ))

def axle():
    y0, end = -DY - 3.3 + 0.1, DY + 1.55
    a = cyly(1.95, y0, y0 + 1.3, AX, AZ) + cyly(1.5, y0 + 1.2, end + 0.1, AX, AZ)
    a += cyly(1.5, end, end + 0.5, AX, AZ, r2=1.85) + cyly(1.85, end + 0.5, end + 1.5, AX, AZ, r2=1.3)
    a -= box(AX - 0.3, AX + 0.3, end - 6.5, end + 3, AZ - 5, AZ + 5)
    return a ^ box(-20, 40, -30, 30, AZ - 1.25, 20)

def leg():
    t = 3.3 / 2 - 0.2
    eye = cyly(3.0, -t, t, AX, AZ)
    arm = xz([(AX - 2.2, AZ), (AX - 1.6, 4.8), (AX + 1.2, 7.4), (AX + 6, 8.0), (AX + 6, 5.2), (AX + 2.6, 4.6), (AX + 2.6, AZ)], -t, t)
    bar = box(AX + 5, 41.0, -t, t, 5.2, 8.0) + xz([(38.0, 8.0), (38.0, 5.2), (41.0, 3.4), (43.4, 3.4), (43.4, 5.0), (42.0, 8.0)], -t, t)
    l = eye + arm + bar - cyly(1.58, -5, 5, AX, AZ)
    return l

def keyring():
    """a dart for the key ring: one piece, lies on its flat belly, 64 mm"""
    Z0 = -4.6
    k = cylx(7.0, 0, 44, 0, 0) + cylx(7.0, 44, 47, 0, 0, r2=5.4) + cylx(2.6, -9, -6, 0, 0, r2=5.0) + cylx(5.0, -6, -2, 0, 0, r2=7.0) + cylx(7.0, -2.1, 0.1, 0, 0)
    for x in (31.0, 34.5, 38.0): k -= cylx(8.0, x, x + 1.0, 0, 0) - cylx(6.3, x - 1, x + 2, 0, 0)
    for s in (-1, 1):                                            # the two folded drills
        y, z = s * 8.0, -1.8
        d = cylx(3.0, 5, 16, y, z) + cylx(1.9, 15, 36, y, z) + cylx(1.9, 36, 41, y, z, r2=0.7)
        for i in range(4):
            x = 18.0 + i * 4.6
            d += cylx(1.9, x, x + 1.3, y, z, r2=3.1) + cylx(3.1, x + 1.3, x + 2.5, y, z, r2=1.9)
        k += d + box(5, 14, *sorted((s * 5.5, s * 8.0)), Z0, 0.0)
        k -= cyly(1.3, *sorted((s * 10.4, s * 14)), 8.0, z)        # the hinge
    k += rbox(6.0, 42.0, -1.3, 1.3, 5.5, 8.2, 1.2)                # the leg on its back
    eye = cylz(5.4, Z0, Z0 + 4.6, 50.5, 0) - cylz(2.7, Z0 - 1, 10, 50.5, 0)
    k += eye - cylx(5.4, -20, 46.0, 0, 0)
    return k ^ box(-20, 70, -20, 20, Z0, 20)

def dart_to_model(m, tilt=TILT):
    # dart x (towards tail) points down the rail
    return on_rail(m.rotate((0, 0, 0)).scale((1, 1, 1)).mirror((1, 0, 0)).translate((DART_S, 0, DART_N)), tilt)

# mirroring keeps manifold valid; the drills' hand is swapped by it, which does not matter for a model
def parts(tilt=TILT):
    L, _ = letters()
    P = {}
    P["deck"] = (deck(), "black")
    P["letters"] = (on_front(L.translate((0, 0, -SINK))), "orange")
    P["aframe"] = (aframe(), "blue")
    P["rail"] = (on_rail(rail(), tilt), "grey")
    P["gears"] = (gears(), "blue")
    P["pivot_pin"] = (pivot(), "blue")
    P["motor"] = (motor(), "grey")
    for name, m, col in (("dart_body", dart_body(), "black"), ("nose", nose(), "orange"), ("axle", axle(), "black"), ("drill_left", drill_in_dart(-1), "orange"), ("drill_right", drill_in_dart(1), "orange"), ("leg", leg(), "black")):
        P[name] = (dart_to_model(m, tilt), col)
    return P

# ------------------------------------------------------------------ print orientation
def printing(name):
    """the part as it lies on the plate (z = 0 is the bed)"""
    L, _ = letters()
    if name == "deck": m = deck()
    elif name == "letters": m = L.rotate((180, 0, 0))
    elif name == "aframe": m = aframe()
    elif name == "rail": m = rail().rotate((180, 0, 0))                       # top face on the bed
    elif name == "gears": m = gears().rotate((90, 0, 0))                      # front face on the bed, pin up
    elif name == "pivot_pin": m = pivot()
    elif name == "motor": m = motor().rotate((-90, 0, 0))                      # flat back on the bed
    elif name == "dart_body": m = dart_body().rotate((0, -90, 0))             # standing, nose socket down
    elif name == "nose": m = nose().rotate((0, 90, 0)).rotate((180, 0, 0))    # tip down
    elif name == "axle": m = axle()
    elif name == "drill_left": m = drill(-1).rotate((-90, 0, 0))
    elif name == "drill_right": m = drill(1).rotate((90, 0, 0))
    elif name == "leg": m = leg().rotate((90, 0, 0))
    b = m.bounding_box()
    return m.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))

def tm(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3].astype(float), np.asarray(g.tri_verts), process=False)

def main():
    P = parts(); os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    rep = dict(parts={}, overlaps={}, clearance={})
    total = 0.0
    for n, (m, col) in P.items():
        pm = printing(n); t = tm(pm)
        bodies = len(pm.decompose())
        area = float(t.area); vol = float(pm.volume())
        printed = min(vol, area * 0.9) + 0.12 * max(0.0, vol - area * 0.9)          # 2 walls + top/bottom, 12 % infill: estimate, no slicer
        g = printed * 1.24e-3; total += g
        bb = pm.bounding_box()
        down = (t.face_normals[:, 2] < -0.72) & (t.triangles_center[:, 2] > 0.4)
        rep["parts"][n] = dict(colour=col, closed=bool(t.is_watertight), bodies=bodies, size_mm=[round(bb[i + 3] - bb[i], 1) for i in range(3)], grams_est=round(g, 1), overhang_mm2=round(float(t.area_faces[down].sum()), 1))
        t.export(os.path.join(HERE, "stl", f"{n}.stl"))
    names = list(P)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = (P[a][0] ^ P[b][0]).volume()
            if v > 0.05: rep["overlaps"][f"{a}+{b}"] = round(v, 2)
    for tilt in (24.0, 50.0):
        Q = parts(tilt)
        moving = ["rail", "dart_body", "nose", "axle", "drill_left", "drill_right", "leg"]
        for a in moving:
            for b in names:
                if b in moving: continue
                v = (Q[a][0] ^ Q[b][0]).volume()
                if v > 0.05: rep["overlaps"][f"tilt{int(tilt)}:{a}+{b}"] = round(v, 2)
    # the moves of the dart off the rail: drills swing 90 degrees down, the leg opens 60 degrees up
    swing = lambda m, deg: m.translate((-AX, 0, -AZ)).rotate((0, deg, 0)).translate((AX, 0, AZ))
    body = dart_body() + nose()
    for what, m, angles in (("drill_left", drill_in_dart(-1), (20, 45, 70, 90)), ("drill_right", drill_in_dart(1), (20, 45, 70, 90)), ("leg", leg(), (-15, -30, -45, -60))):
        worst = max((swing(m, a) ^ body).volume() for a in angles)
        rep["clearance"][f"{what} swinging, overlap with the body mm3"] = round(float(worst), 2)
    # stands stable: centre of mass over the underside of the deck
    cm = sum(np.array(tm(m).center_mass) * m.volume() for m, _ in P.values()) / sum(m.volume() for m, _ in P.values())
    x0, x1, y0, y1, zb = DECK
    rep["centre_of_mass"] = [round(float(v), 1) for v in cm]
    rep["stand_margin_mm"] = round(float(min(cm[0] - x0, x1 - cm[0], cm[1] - (y0 + CH + zb if CH + zb > 0 else y0), y1 - cm[1])), 1)
    rep["grams_total_est"] = round(total, 1); rep["part_count"] = len(P)
    k = keyring(); rep["keyring"] = dict(closed=bool(tm(k).is_watertight), bodies=len(k.decompose()), size_mm=[round(k.bounding_box()[i + 3] - k.bounding_box()[i], 1) for i in range(3)])
    json.dump(rep, open(os.path.join(HERE, "check.json"), "w"), indent=1)
    plates(P)
    print(json.dumps(rep, indent=1))

def pack(items, width=236.0, gap=6.0):
    """simple shelves on a 256 x 256 bed, the largest first"""
    x = y = row = 0.0; out = []
    for n, t in sorted(items, key=lambda a: -a[1].extents[1]):
        w, d = t.extents[0], t.extents[1]
        if x + w > width: x, y, row = 0.0, y + row + gap, 0.0
        assert y + d < 236, "does not fit on one plate"
        out.append((n, t, 10 + x + w / 2, 10 + y + d / 2)); x += w + gap; row = max(row, d)
    return out

def plate_sets(P):
    sets = {col: [n for n, (_, c) in P.items() if c == col] for col in COL}
    sets["all_one_colour"] = list(P)
    return sets

def plates(P):
    for name, names in plate_sets(P).items():
        sc = trimesh.Scene()
        for n, t, x, y in pack([(n, tm(printing(n))) for n in names]):
            T = np.eye(4); T[0, 3], T[1, 3] = x, y; sc.add_geometry(t, node_name=n, geom_name=n, transform=T)
        sc.export(os.path.join(HERE, f"plate_{name}.3mf"))
    sc = trimesh.Scene(); sc.add_geometry(tm(keyring().translate((-20.0, 0, 4.6))), node_name="keyring", geom_name="keyring", transform=trimesh.transformations.translation_matrix((128, 128, 0)))
    sc.export(os.path.join(HERE, "keyring_dart.3mf")); tm(keyring().translate((-20.0, 0, 4.6))).export(os.path.join(HERE, "stl", "keyring_dart.stl"))

def dump(path):
    """the put together model for the pictures (render.py)"""
    out = {}
    for n, (m, col) in parts().items():
        t = tm(m); out[f"{n}|{col}|v"] = t.vertices; out[f"{n}|{col}|f"] = t.faces
        t = tm(printing(n)); out[f"print:{n}|{col}|v"] = t.vertices; out[f"print:{n}|{col}|f"] = t.faces
    t = tm(keyring().translate((-20.0, 0, 4.6))); out["print:keyring|orange|v"] = t.vertices; out["print:keyring|orange|f"] = t.faces
    np.savez(path, **out)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--dump": dump(sys.argv[2])
    else: main()
