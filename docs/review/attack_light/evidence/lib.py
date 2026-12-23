"""Light launcher round 2 in its rail frame, from the STL files in docs/next_version/light_launcher/round2/stl. Set LIGHT to that folder's parent if the branch does not hold it."""
import os, math, numpy as np, trimesh
from manifold3d import Manifold, Mesh
B = os.environ.get("LIGHT") or os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../next_version/light_launcher/round2"))
def man(m): m.merge_vertices(); return Manifold(Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def tri(n): return trimesh.load(f"{B}/stl/{n}.stl")
def S(n, mirror=False): s = man(tri(n)); return s.mirror((0, 1, 0)) if mirror else s
def rot(s, deg, c):                                             # about y through c = (x, z); positive lifts what lies in front (+x)
    return s.translate((-c[0], 0, -c[1])).rotate((0, -deg, 0)).translate((c[0], 0, c[1]))
T = math.radians(27); X0, WZ, ZR = -44., -24., 6.
def to_rail(s): return s.translate((0, 0, -ZR)).rotate((0, 27, 0)).translate((X0, 0, WZ))     # deck frame -> rail frame
def deck_xyz(x, y, z): X, Z = x-X0, z-WZ; return X*math.cos(T)-Z*math.sin(T), y, X*math.sin(T)+Z*math.cos(T)+ZR
PIN = (-20., 6.5)
STROKE = float(os.environ.get("STROKE", 163)); D = 241-STROKE        # 163: the short one (newest drawing); 241: the long one
F_SP = 4+.114*(STROKE+23.8)
