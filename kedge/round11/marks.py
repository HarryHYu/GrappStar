"""Small sunk marks on the parts of round 11 that look alike (docs/review/attack_dart11/LOOK_ALIKES.md). Rules: on a face that carries nothing and fits nothing, 0.4 deep, at least 1.0 of plastic
left behind it, readable as printed without supports. The trays are only 1.2 thick: their arrow is 0.2 deep, one layer. The belly cover is 1.2 thick and gets none (its bed end is the tail)."""
import math, numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from shapely import affinity as AF
DEEP, TRAY = 0.4, 0.2
def letter(c, h, w=1.0):
    """outline of one letter, h high, strokes w wide, its middle at 0, 0"""
    a, b = h / 2 - w / 2, .32 * h; bow = lambda cx, cy, rx, ry, t0, t1: [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.radians(np.linspace(t0, t1, 15))]
    S = {"L": [[(-b, a), (-b, -a), (b, -a)]], "S": [[*bow(0, a / 2, b, a / 2, 25, 270), *bow(0, -a / 2, b, a / 2, 90, -155)]], "1": [[(0, a), (0, -a)]], "T": [[(-b, a), (b, a)], [(0, a), (0, -a)]], "E": [[(b, a), (-b, a), (-b, -a), (b, -a)], [(-b, 0), (.7 * b, 0)]],
         "R": [[(-b, -a), (-b, a), *bow(b - a / 2, a / 2, a / 2, a / 2, 90, -90), (-b, 0)], [(b - a / 2, 0), (b, -a)]], "D": [[(-b, -a), (-b, a), *bow(b - a, 0, a, a, 90, -90), (-b, -a)]],
         "U": [[(-b, a), (-b, b - a), *bow(0, b - a, b, b, 180, 360), (b, a)]], "M": [[(-1.2 * b, -a), (-1.2 * b, a), (0, -.2 * a), (1.2 * b, a), (1.2 * b, -a)]], "Y": [[(-b, a), (0, 0), (b, a)], [(0, 0), (0, -a)]]}[c]
    return unary_union([LineString(s).buffer(w / 2, 6) for s in S])
def word(t, h, w=1.0, step=None):
    step = step or .64 * h + 2 * w; n = len(t); return unary_union([AF.translate(letter(c, h, w), (i - (n - 1) / 2) * step) for i, c in enumerate(t)])
def prism(sh, z0, z1):
    """shapely outline -> manifold, z0 to z1"""
    import manifold3d as m3
    P = [sh] if sh.geom_type == "Polygon" else list(sh.geoms); rings = [np.asarray(r.coords)[:-1].tolist() for p in P for r in (p.exterior, *p.interiors)]
    return m3.CrossSection(rings, m3.FillRule.EvenOdd).extrude(z1 - z0).translate([0, 0, z0])
def on_round(solid, profile, sh, az, z, deep=DEEP):
    """sinks an outline into a turned body (axis z). profile: the body's (r, z) line from bottom to top; the outline looks out at the angle az, its middle at the height z, its top to +z"""
    import manifold3d as m3
    core = Polygon([(0, profile[0][1] - 5), (profile[0][0], profile[0][1] - 5), *profile, (0, profile[-1][1])]).buffer(-deep); core = core.union(box(0, core.bounds[1], 2, core.bounds[3]))
    c = m3.Manifold.revolve(m3.CrossSection([np.asarray(core.exterior.coords)[:-1].tolist()], m3.FillRule.NonZero), 128)
    m = prism(sh, 2.0, 30.0).rotate([90, 0, 90]).rotate([0, 0, az]).translate([0, 0, z]) - c                                      # outline's x to the side, y up, looks along +x, then turned
    out = solid - m; assert out.volume() < solid.volume() - .5 * sh.area * deep, "mark not cut"; return out
def drill(au, r_body, left):
    """L or R on the cone over the thick end, beside the dimples; 11 (round 11: thin thread, only for the new body) on the other side"""
    prof = [(r_body(z), z) for z in np.linspace(33.0, 44.0, 45)]
    return on_round(on_round(au, prof, letter("L" if left else "R", 5.0), 90, 39.6), prof, word("11", 4.6, step=2.4), -90, 39.6)
def dummy(m):
    """the word DUMMY along the printed battery"""
    return on_round(m, [(9.3, z) for z in np.linspace(1.0, 35.0, 10)], AF.rotate(word("DUMMY", 5.5), 90, origin=(0, 0)), 0, 18.0)
def arrow(x_nose, z):
    """an arrow to the nose in the top of a tray (build123d), 9 long; it lies under a board: seen while the tray is still empty"""
    from build123d import extrude, Plane, Polygon as P3
    p = [(0, 0), (3.6, 3.2), (3.6, .8), (9, .8), (9, -.8), (3.6, -.8), (3.6, -3.2)]
    return extrude(Plane(origin=(0, 0, z - TRAY)) * P3(*[(x_nose + a, b) for a, b in p], align=None), amount=2, dir=(0, 0, 1))
def arm(side):
    """11 on the narrow face over the arm's head (arm's own frame), two bars"""
    from round11.shapes import bx
    return bx(.9, 4.9, -2.7 * side, -1.7 * side, 6.4 - DEEP, 9) + bx(.9, 4.9, .1 * side, 1.1 * side, 6.4 - DEEP, 9)
