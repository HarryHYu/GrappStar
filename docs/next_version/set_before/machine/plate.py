"""FIRST_HOUR_plate_PLA.3mf: the red screw and the hand key on one plate, every print setting inside.   python plate.py   (needs base/tools)"""
import math, os, sys, trimesh, parts as P
from kit import box, add, cut
R = os.path.abspath(P.H+"/../../../.."); sys.path[:0] = [R+"/base", R+"/docs/next_version/faster_print"]
from tools import ready_to_print as T; from settings_inside import add as settings
def lying():
    """screw on its flat side, on a stand of thin walls (0.5 mm) under the thin end, as in the kit.  They snap off"""
    m = P.ground(); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, (1, 0, 0))); m.apply_translation((0, 0, P.F)); W = [box(-2.2, 2.2, 98.3-3*i, 98.8-3*i, 0, P.F) for i in range(20)]+[box(-.6, .6, 41, 98.8, 0, .6), box(-3, 3, 41, 98.8, 0, .28)]
    st = trimesh.util.concatenate([p for p in cut(add(*W), m).split(only_watertight=False) if p.bounds[0][2] < .01]); return max(add(m, st).split(only_watertight=False), key=lambda q: abs(q.volume))
if __name__ == "__main__":
    s, k = lying(), P.key(); o = []
    for n, m, x, y in (("red_screw", s, 105, 128), ("hand_key", k, 155, 128)): m.apply_translation((x-m.bounds.mean(0)[0], y-m.bounds.mean(0)[1], -m.bounds[0][2])); m.export(f"{sys.argv[1]}/{n}.stl") if len(sys.argv) > 1 else None; o.append((n, m.vertices, m.faces))
    f = P.H+"/FIRST_HOUR_plate_PLA.3mf"; T.write(f, o, None); settings(f, layer=.28, walls=4, infill=100, brim=5)
