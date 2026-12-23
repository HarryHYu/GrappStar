import math
from build123d import *
from params import *
MIN = (Align.CENTER, Align.CENTER, Align.MIN)
def cyl(r, z0, z1, x=0, y=0): return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=MIN)
def ycyl(r, y0, y1, x, z): return Pos(x, (y0 + y1)/2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)
def box(x0, x1, y0, y1, z0, z1): return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
def cone(r0, r1, z0, z1): return Pos(0, 0, z0) * Cone(r0, r1, z1 - z0, align=MIN)
def prism_xz(pts, y0, y1):
    """polygon in the x-z plane, from y0 to y1"""
    f = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * Polygon(*pts, align=None)
    return extrude(f, y1 - y0, dir=(0, -1, 0))
def gear(z, m, h, turn=0.):
    """straight teeth, involute 20 degrees"""
    rp, pa = m*z/2, math.radians(20); rb, ra, rf = rp*math.cos(pa), rp + m*.95, rp - 1.2*m; inv = lambda a: math.tan(a) - a
    half = math.pi/(2*z) + inv(pa) - .035/m; pts = []
    for i in range(z):
        c = 2*math.pi*i/z + math.radians(turn); s = []
        for k in range(5):
            r = max(rb, rf) + (ra - max(rb, rf))*k/4; s.append((r, half - inv(math.acos(min(1, rb/r)))))
        s = [(rf, s[0][1])] + s
        pts += [(r*math.cos(c - a), r*math.sin(c - a)) for r, a in s] + [(r*math.cos(c + a), r*math.sin(c + a)) for r, a in s[::-1]]
    return extrude(Polygon(*pts, align=None), h)
def motor():
    """37 mm gear motor with encoder as a dummy: front face at z = 0, body up, shaft down at the origin. Boss and shaft length from memory"""
    o = M_OFF
    gb = cyl(M_D/2, 0, M_GB, 0, o); mo = cyl(34.5/2, M_GB, M_GB + 30.8, 0, o); en = cyl(33/2, M_GB + 30.8, M_LEN, 0, o)
    return dict(gearbox=(gb + cyl(6, -6, 0) + cyl(M_SHAFT/2, -21, -6), "metal"), can=(mo, "dark"), encoder=(en, "black"))
def pulley(r, w, bore):
    """runs on the y axis, line at radius r"""
    p = Rot(90, 0, 0) * (Cylinder(r + 2, w) - Cylinder(bore, w + 1)); g = Rot(90, 0, 0) * Torus(r + 1.2, 1.9)
    return p - g
