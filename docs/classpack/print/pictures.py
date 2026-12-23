#!/usr/bin/env python3
"""Computer pictures of the parts and of the anchors in the ground, from the STL files, with the project's own renderer. Also: does the stick fit the guide?
    cd <repo>; nice -n 10 kedge/.venv/bin/python -B -W ignore docs/classpack/print/pictures.py"""
import math, os, sys
import numpy as np, trimesh, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(HERE, "..", "img")
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "base")); os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
from tools.stage_kit import shots, view, label_view, project, trim            # read only
import anchors as A
C = {"stick": "#d9822b", "short_stick": "#e2b04a", "screw": "#3f7fb5", "plough": "#4c9a62", "angle_guide": "#b9bec5"}
P = {n: trimesh.load(os.path.join(HERE, n + ".stl")) for n in C}
b = math.radians(30); sb, cb = math.sin(b), math.cos(b)


def T(rows, t=(0, 0, 0)):
    M = np.eye(4); M[:3, :3] = rows; M[:3, 3] = t
    assert abs(np.linalg.det(M[:3, :3]) - 1) < 1e-9
    return M


UP = lambda deep: T([(1, 0, 0), (0, 0, -1), (0, 1, 0)], (0, 5, -deep))         # print frame -> standing in the ground. x = toward the puller, z = up, ground z = 0
BACK = T([(cb, 0, -sb), (0, 1, 0), (sb, 0, cb)])                               # top 30 degrees away from the puller
PL = T([(0, -sb, cb), (1, 0, 0), (0, cb, sb)], (0, 0, -A.DEEP))
GD = T([(1, 0, 0), (0, 0, -1), (0, 1, 0)], (-(A.GUIDE[0] - A.CH / cb) - 5 / cb, A.GUIDE[2] / 2, 0))
TURN = T([(-1, 0, 0), (0, -1, 0), (0, 0, 1)])


def put(n, *M):
    m = P[n].copy()
    for q in M: m.apply_transform(q)
    return m


def move(m, x, y=0): m = m.copy(); m.apply_translation((x, y, 0)); return m
def sol(m): return A.solid(m)
def bar(a, b_, r=1.2): return trimesh.creation.cylinder(r, segment=[a, b_], sections=16)


def fits():
    g = put("angle_guide", GD); s = put("stick", UP(50), BACK)
    print("leaning stick inside its guide: common volume %.2f mm3, nearest distance %.2f mm" % ((sol(s) ^ sol(g)).volume(), sol(s).min_gap(sol(g), 20)))
    g = put("angle_guide", T([(1, 0, 0), (0, 0, -1), (0, 1, 0)], (-A.CH + 5, A.GUIDE[2] / 2, 0)))                  # upright end: the stick stands in front of x = 0 and is pulled to -x
    s = put("stick", UP(50), TURN)
    print("upright stick inside its guide: common volume %.2f mm3, nearest distance %.2f mm" % ((sol(s) ^ sol(g)).volume(), sol(s).min_gap(sol(g), 20)))
    p = put("plough", PL)
    print("plough: lowest point %.1f mm, under side of the foot %.2f mm, eye %.1f mm above the ground" % (p.bounds[0][2], min(v[2] for v in p.vertices if v[0] > -5), A.EYE_H))
    for n in ("stick", "screw", "short_stick"): print(n, "lowest point", round(float(put(n, UP(30 if "short" in n else 50)).bounds[0][2]), 1))


def scene(which, out, w=1500, h=900, labels=True):
    """anchors in a block of soil that is cut open in front of them"""
    ms, x, marks = [], 0, []
    pitch = 120
    for n, name in which:
        if n == "lean": m = put("stick", UP(50), BACK); e = np.array([0, 0, 0]) + BACK[:3, :3] @ (A.THICK / 2 + 1.5 + A.EYE_R, 0, A.EYE_H)
        elif n == "plough": m = put("plough", PL); e = np.array([-50 * sb / cb + A.BLADE_T / cb + A.FOOT, 0, A.EYE_H])
        else: m = put(n, UP(30 if n == "short_stick" else 50)); e = np.array([A.THICK / 2 + 1.5 + A.EYE_R, 0, A.EYE_H])
        off = 30 if n == "plough" else 0
        ms.append((n, (move(m, x + off).vertices, m.faces), C["stick" if n == "lean" else n]))
        if n == "lean": g = move(put("angle_guide", GD), x - 1); ms.append(("guide", (g.vertices, g.faces), C["angle_guide"], dict(alpha=.55)))
        c = e + (x + off, 0, 0); cord = bar(c + (1.5, 0, 0), c + (34, 0, 0)); ms.append((n + "cord", (cord.vertices, cord.faces), "#202020", dict(edges=False)))
        tip = trimesh.creation.cone(4, 11, sections=24); tip.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (0, 1, 0))); tip.apply_translation(c + (34, 0, 0)); ms.append((n + "arrow", (tip.vertices, tip.faces), "#202020", dict(edges=False)))
        marks.append((name, x + (off + 10 if n == "plough" else -6 if n == "lean" else 0))); x += pitch
    x0, x1 = -65, x - pitch + 90
    soil = trimesh.creation.box(bounds=[(x0, 0, -72), (x1, 70, 0)])
    s = sol(soil)
    for q in list(ms):
        if q[0] in ("stick", "screw", "plough", "short_stick", "lean"): s = s - sol(trimesh.Trimesh(*q[1], process=False))
    s = A.back(s); ms.append(("soil", (s.vertices, s.faces), "#b08a5e", dict(edges=False)))
    five = bar((x0, -.3, -50), (x1, -.3, -50), .35); ms.append(("five", (five.vertices, five.faces), "#202020", dict(edges=False)))
    f = os.path.join(IMG, out); mid = (x0 + x1) / 2
    v = view(f, (mid, 0, -8), (x1 - x0) * 2.45 * (1500 / 900) / (w / h), -90, 12, w=w, h=h, fov=20, shadow=260)
    shots(ms, [v])
    if labels: label_view(v, [(nm, tuple(np.add(project(v, [(xx, 0, -72)])[0], (0, 34))), (xx, 0, -60)) for nm, xx in marks] + [("5 cm", tuple(np.add(project(v, [(x0 + 22, 0, -50)])[0], (0, 34))), (x0 + 8, 0, -50))], size=24)
    trim(f)


if __name__ == "__main__":
    fits()
    if "fit" in sys.argv: sys.exit()
    scene([("stick", "stick"), ("screw", "screw"), ("plough", "plough")], "in_the_ground.png")
    scene([("lean", "leaning stick with its guide"), ("short_stick", "short stick, 3 cm")], "extras.png", w=1300, h=900)
    sc = trimesh.load(os.path.join(HERE, "plate_one_kit.3mf")); f = os.path.join(IMG, "plate_one_kit.png")
    ms = [("bed", (lambda q: (q.vertices, q.faces))(trimesh.creation.box(bounds=[(0, 0, -1.2), (256, 256, -.05)])), "#f2efe6", dict(edges=False))]
    for nm in sc.graph.nodes_geometry:
        M, g = sc.graph[nm]; m = sc.geometry[g].copy(); m.apply_transform(M); ms.append((nm, (m.vertices, m.faces), next(c for k, c in C.items() if g.startswith(k))))
    v = view(f, (128, 128, 0), 900, -90, 90, w=700, h=700, shadow=200, ortho=256, light=[-200, 0, 700]); v["up"] = [0, 1, 0]; shots(ms, [v])
    ms, x, mk = [], 0, []
    for n, t in (("stick", "stick"), ("screw", "screw"), ("plough", "plough"), ("short_stick", "short stick"), ("angle_guide", "angle guide")):
        m = P[n].copy(); m.apply_translation((x - m.bounds[0][0], -m.bounds[0][1], 0)); ms.append((n, (m.vertices, m.faces), C[n])); mk.append((t, (m.bounds[0][0] + m.bounds[1][0]) / 2, m.bounds[1][1])); x = m.bounds[1][0] + 16
    f = os.path.join(IMG, "parts.png"); v = view(f, (x / 2 - 6, 48, 0), 640, -90, 48, w=1700, h=900, fov=22, shadow=200); shots(ms, [v])
    label_view(v, [(t, tuple(np.add(project(v, [(xx, 0, 0)])[0], (0, 40))), (xx, 4, 5)) for t, xx, y in mk], size=26); trim(f)
