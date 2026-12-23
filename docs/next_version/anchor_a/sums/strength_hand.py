"""Hand sums beside strength_joint.py: 1. the thin blade where the arm's web ends, nose hit flat with 102 N. 2. my own two heads, line 15 degrees to the side, 8 kg."""
import sys, os, math, numpy as np; ME = os.path.dirname(os.path.abspath(__file__)); NX = os.environ.get("NEXT", os.path.join(ME, "..", "..")); sys.path.insert(0, NX+"/one_scoop")
from scoop_cad import *; from shapely.geometry import LineString
p = par(); b = parts(p)[0]
for x in (97, 103, 110, 116, 120):
    v = b.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).vertices; P = Polygon(trimesh.points.PointCloud(v[:, 1:]).convex_hull.vertices) if 0 else __import__("shapely").MultiPoint(v[:, 1:]).convex_hull
    cz, (y0, z0, y1, z1) = P.centroid.y, P.bounds; z = np.linspace(z0, z1, 801); w = np.array([P.intersection(LineString([(-200, t), (200, t)])).length for t in z]); I = np.trapezoid(w*(z-cz)**2, z); M = 102*(p["L"]-6-x)
    print(f"{x} mm from the rear: {y1-y0:.0f} mm wide, {z1-z0:.1f} thick, {M/1000:.1f} N m, top {M*(z1-cz)/I:.0f} MPa, keel side {M*(cz-z0)/I:.0f} MPa")
sys.path.insert(0, ME+"/../cad"); import importlib; 
for n, t, S in (("wide", 5, 235), ("narrow", 5, 315)):
    for g in (6, 15):
        for F in (78.5, 100): hh = 13*.9; s = F*math.sin(math.radians(g))*(S-65)/(hh*t*t/6); print(f"my {n} head, {g} degrees to the side, {F:.0f} N: arm {s:.0f} MPa")
