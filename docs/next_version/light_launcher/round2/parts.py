"""Light launcher, round 2: every printed part, worked by hand and crank, one steel spring.  python parts.py -> stl/, parts.step, parts.json
Rail frame: x forward along the rail, y left, z up; z = 0 is the top of the rail, x = 0 the rear of the drawn sled.  Sizes in mm.  Only M3 x 8 screws and M3 x 4 x 5 inserts."""
import json, math, os, sys
import cadquery as cq
H = os.path.dirname(os.path.abspath(__file__))
STROKE = float(os.environ.get("STROKE", 212)); D = 241-STROKE; TAG = {212: "", 241: "_long", 163: "_short"}[STROKE]      # 212 mm draw: 3.0 m.  STROKE=163: 2.1 m, 241: 3.6 m
SP_FREE, SP_HOME = 165.0, 189.0                     # spring: hook to hook, free and at home
TILT = 27.0
FW, FT, WO, WT, WZ = 26.0, 3.5, 14.5, 3.0, -24.0    # rail: half width and thickness of the top, outer face, thickness and lower end of the two walls
X0, X1, XJ = -44.0, 450.0-D, 203.0                    # rail ends and joint
SL, SLOT = 90.0, 3.2                                # sled length, half width of the slot
TAB_X, SP_Z = 8.0, -13.5                            # the spring's hook on the sled, its height
PIN_X = TAB_X+STROKE+SP_HOME                        # front spring pin
HOME = STROKE; RING_D = 24.0; STOP_X = HOME+SL+RING_D
FLOOR = 4.0                                         # top of the sled, the scoop's keel lies on it
FACE_X = 48.0                                       # where the pusher touches the scoop's arm web
BAR_X = (143.0,)                                    # red bar: just in front of the scoop
LIP = -10.0; BLK = (-28.5, -14.0)                   # the rail pushes with this edge against the step of the rear foot; screws of the hook block
KEY = 16.0                                          # keys of the joint, this far from its middle
INS, FREE, TAP = 2.0, 1.7, 1.35                     # radii: hole for an insert, free hole, hole that an M3 screw cuts its thread into
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cyl(ax, r, a, b, u=0., v=0.):
    d = dict(x=(1,0,0), y=(0,1,0), z=(0,0,1))[ax]; p = dict(x=(a,u,v), y=(u,a,v), z=(u,v,a))[ax]
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, b-a, cq.Vector(*p), cq.Vector(*d)))
def prof(pts, y0, y1): return cq.Workplane("XZ").polyline(pts).close().extrude(-(y1-y0)).translate((0, y0, 0))
def pair(f):
    a = f(-1); return a.union(f(1))
def sy(k, a, b): return (min(k*a, k*b), max(k*a, k*b))
FOOT_X, LEG_X = -39.0, 394.0-D                        # screws of the rear foot and of the front leg

def rail():
    r = box(X0, X1, -FW, FW, -FT, 0).union(pair(lambda k: box(X0, X1, *sy(k, WO-WT, WO), WZ, 0)))
    r = r.union(box(-33, LIP, -WO, WO, -8, 0))                                                   # thick place for the inserts of the hook block
    r = r.union(pair(lambda k: box(STOP_X, STOP_X+10, *sy(k, WO-1, 40), -18, 0)))               # stops for the two soft rings
    r = r.union(pair(lambda k: prof([(STOP_X+10, 0), (STOP_X+26, 0), (STOP_X+10, -16)], *sy(k, 30, 34))))
    r = r.union(box(PIN_X-7, PIN_X+9, WO-1, 23, -22, 0))                                        # block that holds the spring pin
    r = r.cut(box(-1, max(HOME+38, XJ+2), -SLOT, SLOT, -10, 1))                                            # slot for the sled's tab
    for x in BLK:
        for y in (-3.8, 3.8): r = r.cut(cyl("z", INS, -6, 1, x, y)).cut(cyl("z", TAP, -9, 1, x, y))
    r = r.cut(cyl("z", 2.2, -10, 1, -38.5, 0))                                                    # hole for the safety cord
    for k in (-1, 1):
        r = r.cut(box(-3.2, -.8, *sy(k, FW-1.5, FW+1), -5, 1))                                      # notch for the rubber band
        for x in (XJ-KEY, XJ+KEY): r = r.cut(box(x-3.5, x+3.5, *sy(k, 5, 20), -20.5, -11.5))         # pockets for the keys of the joint
        r = r.cut(cyl("z", FREE, -10, 1, FOOT_X, k*20)).cut(cyl("z", FREE, -30, 1, LEG_X, k*20))
        for bx in BAR_X: r = r.cut(box(bx-.3, bx+8.3, *sy(k, 16.7, 22.3), -5, 1))                # sockets of the red bar
        r = r.cut(cyl("x", FREE, STOP_X-1, STOP_X+30, k*27, -11)).cut(cyl("x", 3.2, STOP_X+4, STOP_X+40, k*27, -11))
        for x in (XJ-24, XJ-8, XJ+8, XJ+24): r = r.cut(cyl("y", TAP, *sy(k, 5, 20), x, -16))
        for a, b in ((20, 49), (52, 81), (104, 132), *(((238, 270),) if D > 50 else ((243, 270), (276, 303)) if D else ((245, 285), (290, 330))), (406-D, 430-D)): r = r.cut(prof([(a, -9), (b, -9), (b-9, -18), (a+9, -18)], *sy(k, 5, 20)))   # windows, lighter
    r = r.cut(box(STOP_X+12, X1+1, -10.5, 10.5, -1.6, 1))                                              # shallow groove: the scoop's keel sinks a little while it leaves
    r = r.cut(cyl("y", 5.15, -20, 30, PIN_X, SP_Z))
    return r.cut(cyl("y", INS, 17.5, 24, PIN_X+4, -19.2)).cut(cyl("y", TAP, 13, 24, PIN_X+4, -19.2))
def rail_rear(): return rail().intersect(box(X0-1, XJ, -60, 60, -60, 60))
def rail_front(): return rail().intersect(box(XJ, X1+1, -60, 60, -60, 60))
def splice(k=1):
    """joins the two rail halves, outside on each wall; two keys carry the blow, the screws only hold it on"""
    s = box(XJ-32, XJ+32, *sy(k, WO+.1, WO+4.1), -23, -9.5)
    for x in (XJ-KEY, XJ+KEY): s = s.union(box(x-3.27, x+3.27, *sy(k, WO-WT+.2, WO+1), -20.2, -11.8))
    for x in (XJ-24, XJ-8, XJ+8, XJ+24): s = s.cut(cyl("y", FREE, *sy(k, 5, 30), x, -16))
    return s
def sled(x=0.):
    top, side = FLOOR, FW+.5
    s = box(0, SL, -side-3.5, side+3.5, .5, top).union(pair(lambda k: box(0, SL, *sy(k, side, side+3.5), -13, top)))
    s = s.union(pair(lambda k: cq.Workplane("YZ").polyline([(k*(side+.1), -FT-.5), (k*20.2, -FT-.5), (k*20.2, -FT-2.2), (k*(side+.1), -FT-5.5)]).close().extrude(SL)))
    s = s.union(pair(lambda k: box(0, SL, *sy(k, 21, 29), top-.1, top+.4)))                       # ribs that steady the blade
    s = s.union(box(0, 20, -2.5, 2.5, -20, 1)).cut(cyl("y", 3.6, -5, 5, TAB_X, SP_Z))             # tab with the hole for the spring's hook
    s = s.union(box(0, 19.4, -11, 11, .5, top+4.5))                                              # seat of the pusher
    for x_ in (6, 16): s = s.cut(cyl("z", INS, 3.5, 20, x_, 0))
    s = s.cut(pair(lambda k: prof([(6-LEAN*(4-0), 0), (6+LEAN*1, 5), (15.5, 5), (15.5, 0)], *sy(k, 11.2, 20.4))))    # two windows; their rear edge is the catch and leans, so the spring presses the hooks shut
    s = s.cut(pair(lambda k: box(34, 78, *sy(k, 7, 19), -1, 12)))                                # lighter
    return s.translate((x, 0, 0))
def pusher(x=0.):
    z0 = FLOOR+4.5; f = FACE_X
    p = prof([(0, z0), (22, z0), (22, z0+5), (17, z0+11), (f+6, z0+11), (f+6, z0+27), (f-8, z0+27), (6, z0+19), (0, z0+12)], -9, 9)
    p = p.cut(box(f, f+10, -5.9, 5.9, 0, 80))                                                    # fork: the arm's web stands in it
    for x_ in (6, 16): p = p.cut(cyl("z", FREE, 0, 60, x_, 0)).cut(cyl("z", 3.1, z0+4, 60, x_, 0))
    return p.cut(cyl("y", 2.4, -20, 20, 11, z0+13)).translate((x, 0, 0))   # hole for the draw cord
HX, HZ = -20.0, 1.0+FLOOR-3.0                        # pin of the hooks
def hook_block():
    b = box(-33, -5, -FW, FW, 0, 3)
    b = b.union(pair(lambda k: box(-30, -5, *sy(k, 21, 26), 0, 12))).union(pair(lambda k: box(-30, -8, *sy(k, 7.4, 11), 0, 12)))
    for x in BLK:
        for y in (-3.8, 3.8): b = b.cut(cyl("z", FREE, -1, 5, x, y))
    b = b.cut(pair(lambda k: box(-31, -3, *sy(k, 11, 21), .8, 20)))
    return b.cut(cyl("y", 3.15, -30, 30, HX, 6.5)).cut(cyl("y", INS, 20, 27, HX+PS, 6.5)).cut(cyl("y", TAP, 15, 27, HX+PS, 6.5))
PS = 10.5
def hook_pin():
    """one smooth 5.6 mm pin, flat below so that it lies on the bed, through both hooks and all four holders; a screw at its flat head keeps it in"""
    p = cyl("y", 2.8, -25.5, 26.5, HX, 6.5).cut(box(HX-5, HX+5, -30, 30, 0, 4.1)).union(box(HX-4, HX+PS+4, 26.2, 29.2, 4.1, 10.3)); return p.cut(cyl("y", FREE, 20, 40, HX+PS, 6.5))
LEAN = math.tan(math.radians(15))
def CATCH(z): return 6+LEAN*(z-4)+.6                    # rear face of the hook's nose, 0.6 mm from the sled's edge
def hook(k=1, deg=0.):
    """flat lever, printed lying; the nose stands in front of the catch, the upright arm gets the cord"""
    p = prof([(-26, 2.0), (-14, 2.0), (-10, 4.8), (CATCH(4.8), 4.8), (CATCH(.9), .9), (8.3, .9), (12.0, 5.7), (12.0, 11.5), (-.4, 11.5), (-.4, 10.3), (-3.6, 10.3), (-3.6, 11.5), (-11, 12.5), (3, 44), (-6, 46), (-22, 13), (-26, 10)], *sy(k, 11.7, 20.0))
    p = p.cut(cyl("y", 3.15, -30, 30, HX, 6.5)).cut(cyl("y", 1.6, -30, 30, -3, 40))
    return p.rotate((HX, 0, 6.5), (HX, 1, 6.5), -deg)
def spring_pin():
    p = cyl("y", 5, -WO, 23.2, PIN_X, SP_Z).union(box(PIN_X-6, PIN_X+9, 23.2, 27.2, -23.5, -7))
    return p.cut(cyl("y", FREE, 20, 30, PIN_X+4, -19.2)).cut(box(PIN_X-6, PIN_X+6, -20, 23, -30, SP_Z-4.4))     # flat below: prints lying
def bumper(k=1, squeeze=0.):
    c = cq.Workplane("XY").center(HOME+SL+RING_D/2, k*28).circle(RING_D/2).circle(RING_D/2-3.2).extrude(12).translate((0, 0, -17))
    c = c.union(box(STOP_X-6, STOP_X, k*27-6, k*27+6, -17, -5)); return c.cut(cyl("x", TAP, STOP_X-5, STOP_X+5, k*27, -11))
def red_bar(i=0):
    x = BAR_X[i]; b = box(x, x+8, -26, 70, .4, 9).union(pair(lambda k: box(x, x+8, *sy(k, 17, 22), -20, 3))).union(box(x, x+8, -26, 26, 0.4, 26))
    b = b.union(box(x, x+8, 66, 150, .4, 20)).cut(box(x-1, x+9, 82, 142, 5.5, 15)).cut(cyl("x", 2, x-1, x+9, 74, 13))
    return b
# --- parts that stand on the rover's deck.  They are drawn in the deck frame: X forward, Z up, origin = rear lower corner of the rail turned by TILT ---
T = math.radians(TILT); ZR = 6.0                      # the rail's lowest corner is this far above the deck
def to_deck(w):
    """rail frame -> deck frame"""
    return w.translate((-X0, 0, -WZ)).rotate((0, 0, 0), (0, 1, 0), -TILT).translate((0, 0, ZR))
def pt(x, z): X, Z = x-X0, z-WZ; return X*math.cos(T)-Z*math.sin(T), X*math.sin(T)+Z*math.cos(T)+ZR
def saddle(x, L, y1, zlow):
    """two posts under the rail's top, cut to its slope, with inserts for screws from above"""
    c = pt(x, -FT); out = None
    for k in (-1, 1):
        p = box(c[0]-L/2, c[0]+L/2, *sy(k, WO+.3, y1), zlow, c[1]+20); out = p if out is None else out.union(p)
    out = out.cut(to_deck(box(X0-80, X1+80, -80, 80, -FT, 200)))
    for k in (-1, 1): out = out.cut(to_deck(cyl("z", INS, -FT-6, 5, x, k*20))).cut(to_deck(cyl("z", TAP, -FT-9, 5, x, k*20)))
    return out
def rear_foot():
    c = pt(FOOT_X, 0); f = saddle(FOOT_X, 9.5, 27, 0).union(pair(lambda k: box(c[0], c[0]+14, *sy(k, WO+.3, 27), 0, 60)).cut(to_deck(box(X0-80, X1+80, -80, 80, -FT, 200)))).union(box(c[0]-14, c[0]+22, -40, 40, 0, 4)).cut(to_deck(box(X0-20, 60, -WO-.3, WO+.3, WZ-.3, 40)))
    w = to_deck(box(-24, -1, -11.2, 11.2, -60, -8.3).union(box(LIP+.2, -1, -11.2, 11.2, -9, -FT-.3)))                  # stands inside the rail; its step takes the blow
    f = f.union(w.intersect(box(-100, 200, -60, 60, 0, 200))).union(box(c[0], 53, -12, 12, 0, 4))
    for x in (c[0]-8, c[0]+16):
        for y in (-34, 34): f = f.cut(cyl("z", FREE, -1, 6, x, y))
    return f
def front_leg():
    c = pt(LEG_X, 0); xm = pt(LEG_X, -FT)[0]; x0, x1 = xm-4, xm+4; s = saddle(LEG_X, 8, 27, c[1]-40)
    s = s.union(box(x0, x1, -27, 27, c[1]-40, c[1]-32)); zt = c[1]-34
    for k in (-1, 1):
        s = s.union(cq.Workplane("YZ").polyline([(k*27, zt), (k*17, zt), (k*34, 0), (k*46, 0)]).close().extrude(8).translate((x0, 0, 0)))
    s = s.union(box(x0, x1, -36, 36, zt*.45-4, zt*.45+4)).union(box(x0, x1, -46, 46, 0, 8))
    for y in (-38, 38): s = s.union(box(x0-16, x0+.1, y-8, y+8, 0, 5)).cut(cyl("z", FREE, -1, 9, x0-9, y))
    return s
# --- winch: hangs on the rover's front edge.  Own frame: drum axis along y at (0, 0); line leaves forward, level, at the top of the drum
CORE, DW, FL = 8.0, 24.0, 18.0
BX = -28.0
WP = ((-24, -16), (-24, 18), (32, 18), (32, -18))     # four posts that carry the right cheek
def winch_box():
    """printed lying on its left cheek; its floor runs back as a tongue on the rover's deck, three screws from above"""
    b = box(BX, 40, 14, 18, -28, 24).union(box(36, 40, -14, 18, -4, 24)).union(box(BX-28, 40, -14, 18, -28, -22)).union(box(BX-4, BX, -14, 18, -28, 24))
    b = b.union(prof([(BX-3.9, -22.1), (BX-12, -22.1), (BX-3.9, -8)], 14, 18)).union(prof([(BX-3.9, -22.1), (BX-12, -22.1), (BX-3.9, -8)], -14, -10))
    for x, z in WP: b = b.union(box(x-4, x+4, -14, 14.1, z-5 if z > 0 else -23, 24 if z > 0 else z+5))
    b = b.union(box(BX, BX+10.5, -14, 14.1, 13, 24)).union(box(28, 36.1, -14, 14.1, 13, 24)).cut(cyl("y", 7.25, 10, 20, 0, 0)).cut(cyl("x", 6.0, 20, 45, 0, 9))   # drum bearing; the line's hole, straight ahead of the drum's top
    for x, z in WP: b = b.cut(cyl("y", INS, -15, -8.5, x, z)).cut(cyl("y", TAP, -15, -7, x, z))
    for y in (-8, 2, 12): b = b.cut(cyl("z", FREE, -30, -20, BX-20, y)).cut(cyl("z", 3.1, -25, -20, BX-20, y))
    for x in TRX: b = b.cut(cyl("z", INS, 18.5, 25, x, 10)).cut(cyl("z", TAP, 15.5, 25, x, 10))
    return b
def winch_cheek():
    c = box(BX, 40, -18, -14.2, -28, 24).cut(cyl("y", 7.25, -20, -10, 0, 0)).cut(cyl("y", FREE, -20, -10, PX, PZ))
    for x, z in WP: c = c.cut(cyl("y", FREE, -20, -10, x, z))
    return c
TRX = (-21.5, 31.0)
PX, PZ = 22.0, 20.0                                                                                          # pin of the pawl
def drum(deg=0.):
    d = cyl("y", CORE, -12, 12, 0, 0).union(cyl("y", FL, 10.5, 13.5, 0, 0)).union(cyl("y", 7, -21.7, 24, 0, 0)); n = 12; pts = []
    for i in range(n):
        a = 2*math.pi*i/n+math.radians(6); pts += [((FL-3.5)*math.cos(a+.03), (FL-3.5)*math.sin(a+.03)), (FL*math.cos(a), FL*math.sin(a))]
    d = d.union(prof(pts, -13.7, -8.7)).cut(cyl("z", 1.0, -20, 20, 0, 4))                          # hole for the line and its knot
    d = d.union(cq.Workplane("XZ").polygon(6, 13.6).extrude(6).translate((0, -21.6, 0)))
    return d.cut(cyl("y", INS, -30, -22.3, 0, 0)).cut(cyl("y", TAP, -30, -19.5, 0, 0)).rotate((0, 0, 0), (0, 1, 0), deg)
def crank():
    c = box(-10, 40, -29.9, -21.9, -10, 10).cut(cq.Workplane("XZ").polygon(6, 14.2).extrude(6.4).translate((0, -21.7, 0))).cut(cyl("y", FREE, -40, -10, 0, 0))
    return c.union(cyl("y", 6, -55, -29, 34, 0))
def pawl(deg=0.):
    """the teeth push it in, not out.  Falls in by its own weight; push the tab above the tray forward to lift it.  Pin = one screw through the right cheek"""
    p = prof([(.9, 15.3), (15, 15.6), (26, 17), (26, 23.5), (13, 23.5), (13, 40), (6, 40), (6, 23.5), (3, 21)], -13.4, -8.4).cut(cyl("y", TAP, -20, 0, PX, PZ))
    return p.rotate((PX, 0, PZ), (PX, 1, PZ), deg)
def handle(): return cyl("y", 7, -45, 45, 0, 0).cut(cyl("x", 2.2, -10, 10, 0, 0)).cut(cyl("y", 9, -5, 5, 0, 0).cut(cyl("y", 5, -5, 5, 0, 0))).cut(box(-10, 10, -50, 50, -10, -5.6))
def tray():
    """lid over the drum, and the open dish in which the loose line lies.  The pawl's tab stands up through the long hole"""
    a, b = -18, 44; t = box(BX, 40, a, b, 24.2, 27.2).union(box(BX, BX+2, a, b, 27, 43)).union(box(BX, 40, a, a+2, 27, 43)).union(box(BX, 40, b-2, b, 27, 43)).union(box(38, 40, a, b, 27, 32)).union(box(BX, 40, -6.4, -4.4, 27, 43)).cut(box(-2, 21, -14.6, -7.4, 20, 40))
    for x in TRX: t = t.union(cq.Workplane(obj=cq.Solid.makeCone(8.0, 4.6, 3.4, cq.Vector(x, 10, 27.1), cq.Vector(0, 0, 1))).intersect(box(BX, 40, a, b, 20, 50))).cut(cyl("z", FREE, 20, 40, x, 10)).cut(cyl("z", 3.1, 27.4, 40, x, 10))     # heads sunk in low cones: nothing for a loop to hang on
    return t
P = {"rail_rear": (rail_rear, 1), "rail_front": (rail_front, 1), "splice": (splice, 2), "sled": (sled, 1), "pusher": (pusher, 1), "hook_block": (hook_block, 1), "hook": (hook, 2), "hook_pin": (hook_pin, 1), "spring_pin": (spring_pin, 1),
     "bumper_TPU": (bumper, 2), "red_bar": (red_bar, 1), "rear_foot": (rear_foot, 1), "front_leg": (front_leg, 1), "winch_box": (winch_box, 1), "winch_cheek": (winch_cheek, 1), "drum": (drum, 1), "crank": (crank, 1), "pawl": (pawl, 1), "line_tray": (tray, 1), "draw_handle": (handle, 1)}
WX, WZ0 = 455.0-D*math.cos(math.radians(TILT)), 28.0                                 # winch axis in the deck frame; the deck ends at WX+BX-4
REST = 8.0                                            # angle at which a tooth stands on the pawl (from check.py)
def screw_heads():
    """heads of the M3 x 8, 3 mm high, 5.5 across, in the rail frame and in the winch frame"""
    a = [cyl("z", 2.75, 3, 6, x, y) for x in BLK for y in (-3.8, 3.8)]+[cyl("z", 2.75, 0, 3, x, y) for x in (FOOT_X, LEG_X) for y in (-20, 20)]
    a += [cyl("y", 2.75, *sy(k, WO+4.1, WO+7.1), x, -16) for k in (-1, 1) for x in (XJ-24, XJ-8, XJ+8, XJ+24)]+[cyl("y", 2.75, 27.2, 30.2, PIN_X+4, -19.2), cyl("y", 2.75, 29.2, 32.2, HX+PS, 6.5)]
    return a, [cyl("y", 2.75, -21, -18, x, z) for x, z in WP+((PX, PZ),)]
def assembled():
    """name -> body in the deck frame: sled drawn, both hooks shut, red bar in"""
    o = {n: to_deck(w) for n, w in dict(rail_rear=rail_rear(), rail_front=rail_front(), splice_left=splice(1), splice_right=splice(-1), sled=sled(), pusher=pusher(), hook_block=hook_block(), hook_left=hook(1), hook_right=hook(-1), hook_pin=hook_pin(), spring_pin=spring_pin(), bumper_left=bumper(1), bumper_right=bumper(-1), red_bar=red_bar()).items()}
    o.update(rear_foot=rear_foot(), front_leg=front_leg()); o.update({n: w.translate((WX, 0, WZ0)) for n, w in dict(winch_box=winch_box(), winch_cheek=winch_cheek(), drum=drum(REST), crank=crank().rotate((0, 0, 0), (0, 1, 0), REST), pawl=pawl(), line_tray=tray()).items()}); return o
if __name__ == "__main__":
    out = {}; tot = 0; os.makedirs(f"{H}/stl{TAG}", exist_ok=True)
    for n, (f, q) in P.items():
        s = f(); k = s.solids().size(); bb = s.combine().val().BoundingBox(); g = sum(v.Volume() for v in s.solids().vals())*1.24e-3; tot += g*q
        out[n] = dict(number=q, grams=round(g, 1), size=[round(bb.xlen), round(bb.ylen), round(bb.zlen)], bodies=k); print(f"{n:12s} x{q} {g:6.1f} g {out[n]['size']} bodies {k}")
        cq.exporters.export(s, f"{H}/stl{TAG}/{n}.stl", tolerance=.05, angularTolerance=.2)
    A = cq.Assembly(name="light_launcher_round2")
    for n, w in assembled().items(): A.add(cq.Workplane(obj=w.combine().val()), name=n)
    A.export(f"{H}/parts{TAG}.step")
    print("printed", round(tot), "g"); json.dump(out, open(f"{H}/parts{TAG}.json", "w"), indent=1); assert all(v["bodies"] == 1 for v in out.values())
