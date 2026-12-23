"""Parametric CAD of the light launcher.  python cad.py  -> ../stl/*.stl and masses.json (needs cadquery)."""
import os, json, math, sys
import cadquery as cq
from params import *
HERE = os.path.dirname(os.path.abspath(__file__)); STL = os.path.join(HERE, "..", "stl")
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cyl(axis, r, a, b, u=0.0, v=0.0):
    """round bar along x (u=y, v=z), y (u=x, v=z) or z (u=x, v=y) from a to b"""
    d = dict(x=(1,0,0), y=(0,1,0), z=(0,0,1))[axis]
    p = dict(x=(a,u,v), y=(u,a,v), z=(u,v,a))[axis]
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, b-a, cq.Vector(*p), cq.Vector(*d)))
def poly_y(pts, y0, y1):
    """outline in the x-z plane, thick from y0 to y1"""
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(y1-y0)).translate((0, y0, 0))
def hexbar(af, y0, y1, x, z):
    return cq.Workplane("XZ").polygon(6, af/math.cos(math.pi/6)).extrude(-(y1-y0)).translate((x, y0, z))
DX, DZ, RY = DRUM_X, DRUM_Z, RAIL_Y

def breech():
    b = box(34, 44, -37, 37, -24, 12)                                    # front wall
    b = b.union(box(-10, 34, -21, -17, -26, 12)).union(box(-10, 34, 18, 22, -26, 12))   # side plates
    b = b.union(box(-10, 44, -21, 60, -26, -23))                         # floor
    b = b.union(box(-2, 44, 56, 60, -26, 8)).union(box(34, 44, 37, 60, -26, 0))          # motor plate and its web
    for s in (-1, 1): b = b.union(cyl("x", 8.5, 34, 58, s*RY, 0))
    b = b.union(box(31, 44, -9, -5.4, 8, 17)).union(box(31, 44, 5.4, 9, 8, 17))            # ears of the sear
    b = b.union(box(-10, 16, -21, -17, 10, 36)).union(box(-10, 34, -21, -17, 10, 13))       # servo wall, trigger
    b = b.union(box(-1, 3, 18, 31, 8, 18)).union(box(33, 37, 18, 31, 8, 18))               # ears of the clutch fork
    b = b.union(box(-6, 24, 42, 60, 8, 11)).union(box(-2, 24, 56, 60, 6, 11))               # shelf, clutch servo
    b = b.union(box(33, 44, -21, 22, -30, -24)).cut(box(-11, -2, 55, 61, -27, -22))      # pad on the "flat" stop
    b = b.union(box(-24, -10, -21, 22, -26, -21))                        # heel, meets the "up" stop
    for y0, y1 in ((-21, -15), (16, 22)):                                # hinge lugs
        b = b.union(poly_y([(PIV_X-10, -24), (PIV_X+10, -24), (PIV_X+7.5, -39), (PIV_X-7.5, -39)], y0, y1))
    b = b.union(cyl("z", 4, 11, 26, 39, 14)).union(cyl("z", 5.5, 26, 28.5, 39, 14))        # horn for the lifting strap
    for s in (-1, 1): b = b.union(box(52, 58, *sorted((s*36, s*46)), -5, 5))                # lugs for the red bar
    # cuts
    for s in (-1, 1): b = b.cut(cyl("x", RAIL_OD/2+.1, RAIL_X0, 60, s*RY, 0))
    b = b.cut(box(33, 45, -14, 14, -7, 4.5)).cut(box(33, 45, -5.4, 5.4, 4, 13))
    b = b.cut(cyl("y", 1.6, -10, 10, 37, 10))                             # sear pin
    b = b.cut(cyl("y", 5.2, -22, -16, DX, DZ)).cut(cyl("y", 10.2, 17, 23, DX, DZ))          # drum journals
    b = b.cut(cyl("y", 4.2, 55, 61, DX, DZ))
    for s in (-1, 1): b = b.cut(cyl("y", 1.65, 55, 61, DX+s*8.5, DZ))
    b = b.cut(box(-8, 4.0, -22, -16, 13, 35.8))                          # servo window, trigger
    b = b.cut(box(-2, 20.8, 44, 55.9, 7, 12))                           # servo window, clutch
    b = b.cut(cyl("x", 1.6, -2, 38, 27, 14))                             # fork pin
    b = b.cut(cyl("y", 1.6, 17, 23, 13.3, 9.0))                          # pawl pin
    b = b.cut(cyl("y", RAIL_OD/2+.15, -40, 40, PIV_X, PIV_Z))
    for x0, x1, y0, y1 in ((-4, 26, -12, 14), (-11, 33, 22.5, 55.9)): b = b.cut(box(x0, x1, y0, y1, -27, -22))
    b = b.cut(box(-7, 6, -22, -16, -20, 4))
    return b

def drum():
    d = cyl("y", CORE_R, -13, 13, DX, DZ).union(cyl("y", FLANGE_R, -15, -13, DX, DZ)).union(cyl("y", 5, -21, -15, DX, DZ))
    n, pts = 12, []
    for i in range(n):                                                   # ratchet teeth: steep side catches the pull
        a = 2*math.pi*i/n + math.radians(7)
        pts += [(DX+(FLANGE_R-2.5)*math.cos(a-.04), DZ+(FLANGE_R-2.5)*math.sin(a-.04)), (DX+FLANGE_R*math.cos(a), DZ+FLANGE_R*math.sin(a))]
    d = d.union(poly_y(pts, 13, 17)).union(cyl("y", 10, 16.9, 22, DX, DZ))
    d = d.cut(cyl("y", 5.8, 16.5, 23, DX, DZ))
    for k in range(4):
        s = box(-1.9, 1.9, 16.5, 23, 0, 8.1).rotate((0,0,0), (0,1,0), 90*k+45).translate((DX, 0, DZ)); d = d.cut(s)
    d = d.cut(cyl("z", .8, -40, 40, DX, -10).translate((0, 0, DZ)))      # hole for the line's knot
    return d.cut(cyl("y", 3, -22, 12, DX, DZ))

def hub():
    h = hexbar(HEX, 17.5, 41, DX, DZ).union(cyl("y", 9.5, 40.9, 44, DX, DZ))
    for k in range(4):
        a = math.pi/2*k+math.pi/4; h = h.cut(cyl("y", 1.6, 40, 45, DX+6.35*math.cos(a), DZ+6.35*math.sin(a)))
    return h

def collar():
    c = cyl("y", 5.5, 17.2, 23, DX, DZ).union(cyl("y", 8.5, 22.4, 31, DX, DZ))
    c = c.union(cyl("y", 10.5, 22.4, 23.8, DX, DZ)).union(cyl("y", 10.5, 28.6, 30.5, DX, DZ))
    for k in range(4):
        c = c.union(box(-1.7, 1.7, 17.2, 23, 0, 7.8).rotate((0,0,0), (0,1,0), 90*k+45).translate((DX, 0, DZ)))
    return c.cut(hexbar(HEX+.3, 16, 32, DX, DZ))

def fork():
    f = box(DX-14, DX+14, 25.3, 28.3, 6, 17)
    for s in (-1, 1):
        a, b = sorted((DX+s*11, DX+s*14)); f = f.union(box(a, b, 25.3, 28.3, -12, 8))
        a, b = sorted((DX+s*9, DX+s*12)); f = f.union(cyl("x", 1.5, a, b, 26.4, DZ))
    f = f.union(box(DX-4, DX+4, 25.3, 28.3, 16, 30)).union(cyl("x", 3.4, DX-14, DX+14, 27, 14))
    return f.cut(cyl("x", 1.6, 0, 40, 27, 14)).cut(cyl("y", 1.0, 24, 30, DX, 27))

def pawl():
    p = poly_y([(5.2, -1.6), (7.6, -3.6), (10.0, 2.6), (16.6, 7.4), (16.6, 12.6), (10, 12.6), (-2, 14.0), (-2, 11.0), (9.4, 8.2)], 13.2, 16.8)
    return p.cut(cyl("y", 1.6, 12, 18, 13.3, 9.0)).cut(cyl("y", .7, 12, 18, 0, 12.5))

def sear():
    """hook lever; its nose stands in front of the sled's catch bar, pin at x 37 z 10"""
    s = poly_y([(50.3, 6.5), (55, 6.5), (55, 17), (33, 17), (28, 17), (-6, 17), (-6, 13), (30, 12), (33, 6.6), (41, 6.6), (43, 11.6), (50.3, 11.6)], -5, 5)
    s = s.cut(box(-7, 26, -6, -3, 5, 20)).cut(box(-7, 26, 3, 6, 5, 20))
    return s.cut(cyl("y", 1.6, -10, 10, 37, 10))

def sled(x=DRAWN_X):
    s = None
    for k in (-1, 1):
        t = cyl("x", 7, 0, SLED_L, k*RY, 0); s = t if s is None else s.union(t)
        for z in (-1, 1): s = s.union(box(0, 5, k*RY-4.5, k*RY+4.5, min(z*4, z*14), max(z*4, z*14)))
    s = s.union(box(0, 10, -RY, RY, -4, 4)).union(cyl("x", 7, 0, 34, 0, 0))
    for k in (-1, 1):                                                    # struts from the cup to the front of the guides
        s = s.union(cq.Workplane("XY").polyline([(8, k*4), (16, k*4), (54, k*(RY-4)), (46, k*(RY-4))]).close().extrude(5).translate((0, 0, -2.5)))
        s = s.union(box(-14, 4, *sorted((k*5.6, k*9)), 1.5, 10))
    s = s.union(box(-14, -10, -9, 9, 4.8, 10)).union(box(0, 4, -9, 9, 1.5, 7))
    for k in (-1, 1):
        s = s.cut(cyl("x", RAIL_OD/2+.2, -20, SLED_L+1, k*RY, 0)).cut(box(10, SLED_L-10, *sorted((k*(RY+4.6), k*(RY+8))), -4, 4))
        for z in (-10, 10): s = s.cut(cyl("x", 1.9, -1, 6, k*RY, z)).cut(box(-1, 6, *sorted((k*RY, k*(RY+6))), z-1.4, z+1.4))
    s = s.cut(cyl("x", ROD_D/2+.2, 12, 40, 0, 0)).cut(cyl("x", 1.5, -20, 20, 0, 0))
    return s.translate((x, 0, 0))

def bumper(k=1):
    return cyl("x", 7.0, MUZ_X0-BUMP_T, MUZ_X0, k*RY, 0).cut(cyl("x", 5.2, 300, 400, k*RY, 0))

def muzzle():
    X0, X1 = MUZ_X0, MUZ_X1
    m = box(X0, X0+12, -RY, RY, -5, 5).union(cyl("x", 9, X0, X1, 0, 0))
    funnel = cq.Workplane(obj=cq.Solid.makeCone(9, 17, 14, cq.Vector(X1-2, 0, 0), cq.Vector(1, 0, 0)))
    bore = cq.Workplane(obj=cq.Solid.makeCone(4.4, 15, 14.1, cq.Vector(X1-2, 0, 0), cq.Vector(1, 0, 0)))
    m = m.union(funnel).cut(cyl("x", 4.4, X0-1, X1+1, 0, 0)).cut(bore)
    for k in (-1, 1):
        m = m.union(cyl("x", 7.5, X0, X1+1, k*RY, 0))
        # saddle: the rubber loop runs round it, one strand above the tube, one below
        s = cyl("y", 7.5, k*RY-5, k*RY+5, X1, 0)
        for y in (-5, 3.6): s = s.union(cyl("y", 11.5, k*RY+y, k*RY+y+1.4, X1, 0))
        m = m.union(s.intersect(box(X1-1, X1+20, -60, 60, -30, 30)))
        m = m.cut(cyl("x", RAIL_OD/2+.1, X0-1, RAIL_X1, k*RY, 0))
    return m

def stirrup():
    """red transport bar, put on from above: two teeth stand in front of the drawn sled, two hooks hold behind the lugs of the breech"""
    x0 = DRAWN_X+50
    b = box(x0, x0+8, -53, 53, 14, 22)
    for k in (-1, 1):
        b = b.union(box(x0, x0+8, *sorted((k*14.5, k*22.5)), -4, 15))
        b = b.union(box(46, x0+8, *sorted((k*47, k*53)), -4, 4)).union(box(x0, x0+8, *sorted((k*47, k*53)), -4, 22))
        b = b.union(box(46, 51.6, *sorted((k*39.5, k*53)), -4, 4))
    return b

def stop_bar(theta, a):
    """centre (dx, dz) from the hinge of an 8 mm bar that touches the breech's floor at angle theta, a mm ahead of the hinge"""
    t = math.radians(theta); u = (math.cos(t), math.sin(t)); n = (-math.sin(t), math.cos(t)); d = -26-PIV_Z-4.0
    return a*u[0]+d*n[0], a*u[1]+d*n[1]
def bracket():
    """bolts to the rover's front edge; two ears carry the hinge, a printed bar stops it when up, a carbon tube when flat"""
    X, Z = PIV_X, PIV_Z; xr = X-46
    b = box(xr, xr+5, -45, 45, Z-22, Z+22)
    for y0, y1 in ((-29, -23), (24, 30)):
        b = b.union(poly_y([(xr, Z-22), (xr+10, Z-22), (X, Z-16), (X+25, Z-13), (X+43, Z-11), (X+43, Z+4.5), (X+14, Z+4.5), (X+8, Z+7), (X-8, Z+7), (X-22, Z+7), (xr+5, Z+16), (xr, Z+16)], y0, y1))
    dx, dz = stop_bar(UP_DEG, -23); b = b.union(cyl("y", 4, -29, 30, X+dx, Z+dz))
    b = b.cut(cyl("y", RAIL_OD/2+.1, -50, 50, X+STOP_A, -30-5))          # hole for the "flat" stop, a piece of the carbon tube
    b = b.cut(cyl("y", RAIL_OD/2+.1, -50, 50, X, Z)).cut(box(xr-1, xr+6, -18, 18, Z-15, Z+15))
    for y in (-37, 38):
        for z in (-14, 14): b = b.cut(cyl("x", 1.7, xr-1, xr+6, y, Z+z))
    return b

PARTS = {  # name: (maker, material, number)
 "breech": (breech, "PETG", 1), "bracket": (bracket, "PETG", 1), "muzzle": (muzzle, "PETG", 1), "sled": (sled, "PPA", 1),
 "drum": (drum, "PPA", 1), "hub": (hub, "PPA", 1), "collar": (collar, "PPA", 1), "fork": (fork, "PPA", 1), "pawl": (pawl, "PPA", 1),
 "sear": (sear, "PPA", 1), "bumper": (bumper, "TPU", 2), "stirrup_red": (stirrup, "PETG", 1)}
def bought():
    """simple bodies of the bought parts, for the picture and the clash check only"""
    o = {}
    for k in (-1, 1): o[f"rail{k}"] = cyl("x", 5, RAIL_X0, RAIL_X1, k*RY, 0).cut(cyl("x", 4, 0, 400, k*RY, 0))
    o["motor"] = cyl("y", 12.5, 60, 114, DX, DZ).union(cyl("y", 2, 47.5, 60, DX, DZ)).union(cyl("y", 3.5, 57, 60, DX, DZ))
    o["metal_hub"] = cyl("y", 9.5, 44, 48, DX, DZ).union(cyl("y", 6, 48, 54.5, DX, DZ)).cut(cyl("y", 2, 47.4, 60, DX, DZ))
    o["servo_trigger"] = box(-7.8, 3.8, -43, -17.5, 13.2, 35.6).union(cyl("y", 2.5, -17.5, -14, -2, 29))
    o["servo_clutch"] = box(-1.8, 20.6, 44.2, 55.7, -1+4.5, 25).union(cyl("z", 2.5, 25, 29, 4, 50))
    o["pivot"] = cyl("y", 5, -31, 32, PIV_X, PIV_Z)
    o["stop"] = cyl("y", 5, -31, 32, PIV_X+STOP_A, -35)
    return o
def main():
    os.makedirs(STL, exist_ok=True); out = {}
    for n, (f, mat, q) in PARTS.items():
        s = f(); v = s.val() if s.solids().size() == 1 else s.combine().val(); bb = s.combine().val().BoundingBox()
        vol = sum(x.Volume() for x in s.solids().vals()); ns = s.solids().size()
        cq.exporters.export(s, os.path.join(STL, n+".stl"), tolerance=.05, angularTolerance=.2)
        out[n] = dict(material=mat, number=q, grams=round(vol*RHO[mat], 1), solids=ns, size=[round(bb.xlen), round(bb.ylen), round(bb.zlen)])
        print(f"{n:12s} {mat:5s} x{q} {out[n]['grams']:6.1f} g  solids {ns}  {out[n]['size']}")
        assert ns == 1 and max(out[n]["size"]) < 250, n
    json.dump(out, open(os.path.join(HERE, "masses.json"), "w"), indent=1)
if __name__ == "__main__": main()
