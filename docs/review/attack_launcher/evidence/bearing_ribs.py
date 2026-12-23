"""How wide and how tall are the four ribs that must go into the slots of the steel one-way bearings? Measured in the print meshes."""
from common import *
import shapely
from shapely.geometry import Polygon
MAKER = dict(outer=(3.0, 1.5), inner=(6.0, 1.6))   # width, depth. outer: Stieber CSK..PP manual, size 20. inner: seller's table (Wych), DIN 6885 sheet 3
def region(n, z):
    g = Polygon()
    for p in printed(n).slice(z).to_polygons(): g = g.symmetric_difference(Polygon(p).buffer(0))
    return g
for n, z, c, kind in (("launch_drive_gear", 7.4, (35.0, 34.83), "outer"), ("launch_big_gear", 18.0, (52.49, 52.49), "outer"),
                      ("launch_gear_stub", 36.2, (30, 30), "inner"), ("launch_sleeve", 55.0, (24, 24), "inner")):
    for zz in np.arange(z - 6, z + 12, 1.0):
        g = region(n, zz)
        ring = shapely.Point(c).buffer(23.4, 256).difference(shapely.Point(c).buffer(20.0, 256)) if kind == "outer" else shapely.Point(c).buffer(16, 256).difference(shapely.Point(c).buffer(9.95, 256))
        r = g.intersection(ring)
        r = [q for q in getattr(r, "geoms", [r]) if q.area > 2]
        if len(r) != 1 or r[0].area > 60: continue
        x0, y0, x1, y1 = r[0].bounds; w = y1 - y0; far = r[0].hausdorff_distance(shapely.Point(c)); near = r[0].distance(shapely.Point(c))
        tall = 23.5 - near if kind == "outer" else np.max(np.abs(np.array(r[0].exterior.coords)[:, 0] - c[0])) - 10.0
        W, D = MAKER[kind]
        print(f"{n:18s} {kind} rib: {w:.2f} wide, {tall:.2f} tall into the ring. Real slot {W} x {D}. Too wide by {w-W:+.2f}, too tall by {tall-D:+.2f} mm"); break
