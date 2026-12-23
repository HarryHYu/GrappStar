"""Pictures for WEEKEND_TEST.md, drawn from the finished parts. Run after parts.py:
    cd <repo>; OMP_NUM_THREADS=1 nice -n 10 kedge/.venv/bin/python -B -W ignore docs/next_version/tests/pictures.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
sys.path[:0] = [os.path.join(HERE, "..", "..", "..", "base"), HERE]
import numpy as np, trimesh, manifold3d as m3
from PIL import Image
from tools.stage_kit import shots, view, label_view, trim              # read only: the project's picture tools
import parts as Q
import checks
IMG = os.path.join(HERE, "img"); os.makedirs(IMG, exist_ok=True)
BLUE, LIGHT, GOLD, GREEN, DARK, WOOD, SOIL = "#5f8fc4", "#a9c6e3", "#d79a2b", "#6aa84f", "#333333", "#c8a878", "#a98d6d"
P = lambda n: os.path.join(IMG, n)


def mesh(s): q = s.to_mesh64(); return np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts)
def cube(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def print_plate():
    """the plate the way it is in the file, with plain names"""
    sc = trimesh.load(os.path.join(HERE, checks.FILE)); col = dict(big_screw=BLUE, handle=GOLD, rope_ring_for_screw=GREEN, ground_ring_for_stick=GREEN, plough=BLUE, plough_lid=LIGHT, plough_arm=GOLD); M, at = [("bed", mesh(cube(0, Q.BED, 0, Q.BED, -1, -.1)), "#eeeeee")], {}
    for n in sc.graph.nodes_geometry:
        T, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(T); b = m.bounds; at[n] = b; M.append((n, (m.vertices, m.faces), col[n], dict(edges=n != "big_screw")))
    v = view(P("plate.png"), (128, 124, 10), 770, -90, 52, w=1300, h=1000); mid = lambda n, z=None: tuple((at[n][0] + at[n][1]) / 2 * (1, 1, 0) + (0, 0, at[n][1][2] if z is None else z))
    shots(M, [v])
    label_view(v, [("the plough", (150, 130), (20, 143, 70)), ("the big screw", (1090, 840), (190, 66, 18)), ("arm of the plough", (450, 60), (100, 198, 14)), ("handle", (850, 60), mid("handle", 54)), ("ring for the stick", (1130, 130), (225, 190, 10)),
                   ("ring for the rope", (170, 790), (49, 50, 12)), ("lid of the plough", (650, 930), (140, 20, 3)), ("break this off", (170, 230), (30, 226, 1))], size=32); trim(v["out"])


def stick():
    d = 22; g = cube(-150, 90, -60, 60, -170, 0) - Q.cyl(d / 2 + .1, -100, 1); w = Q.cyl(d / 2, -100, 170); x = -(Q.STICK[1] / 2 + .7) * 2 ** .5 + d / 2 * 2 ** .5
    r = Q.ground_ring().translate((-x, 0, 0)); hx = -x + Q.STICK[1] / 2 + .7 + 9 + 7; rope = Q.on_x(Q.cyl(2, 0, 110)).translate((hx, 0, 5))
    mark = lambda z: (Q.cyl(d / 2 + .25, z - .9, z + .9))
    v = view(P("_a.png"), (10, 0, -10), 900, -65, 16, w=760, h=1000)
    g = g.trim_by_plane((0, 1, 0), 0); w0 = w - cube(-50, 50, -50, 50, -101, -101)
    shots([("g", mesh(g), SOIL, dict(alpha=1.0)), ("w", mesh(w0), WOOD), ("r", mesh(r), GREEN), ("rope", mesh(rope), DARK)] + [(f"m{z}", mesh(mark(z)), "#111111") for z in (-40, 10, 60)], [v])
    label_view(v, [("broom handle", (160, 130), (-4, -9, 130)), ("ring for the stick", (175, 330), (-hx + 26, -16, 10)), ("pull level", (650, 330), (100, 0, 6)), ("marks at 6, 11, 16 cm", (545, 200), (8, -9, 60)), ("here 10 cm deep", (380, 940), (0, -11, -98))], size=36)
    return v["out"]


def screw():
    o = Q.screw_together(); up = dict(ring=22, handle=62, bolt=62); M = []
    for i, (n, s) in enumerate(o):
        s = s.translate((0, 26 if n == "bolt" else 0, up.get(n, 0))); M.append((f"{n}{i}", mesh(s), dict(screw=BLUE, ring=GREEN, handle=GOLD, bolt=DARK)[n], dict(edges=n != "screw")))
    v = view(P("_b.png"), (0, 10, -65), 1130, -35, 14, w=760, h=1000); shots(M, [v]); H = Q.X_HEX - Q.DEEP + 62
    label_view(v, [("3. handle", (130, 80), (0, -60, H + 10)), ("screw M3 x 8", (600, 70), (0, 40, H + Q.CROSS_Z)), ("hook the scale in here", (560, 238), (0, 102, H)), ("2. ring for the rope", (185, 400), (0, -14, 30)), ("1. big screw", (590, 620), (8, 0, -100)), ("point", (560, 900), (0, 0, -246))], size=36)
    return v["out"]


def plough_picture():
    M = []; o = Q.plough_together(25)
    for i, (n, s) in enumerate(o):
        k = 0
        if n == "lid": s = s.translate((-45, 0, 0))
        if n == "bolt" and i in (2, 3, 4): s = s.translate((-75, 0, 0))
        if n == "bolt" and i > 5: b = s.bounding_box(); s = s.translate((0, -22 if b[1] < 0 else 22, 0))
        M.append((f"{n}{i}", mesh(s), dict(body=BLUE, lid=LIGHT, arm=GOLD, bolt=DARK)[n]))
    v = view(P("_c.png"), (-18, 0, 38), 830, -62, 24, w=1180, h=1000); shots(M, [v]); t = np.radians(Q.arm_angle(25)); c, s = np.cos(t), np.sin(t)
    label_view(v, [("lid, 3 screws", (180, 330), (-Q.P_L - 48, 0, 25)), ("coins, then wet sand, in here", (400, 860), (-Q.P_L - 1, -30, 10)), ("arm", (640, 200), (0, 0, Q.PIV[1] + 100 * s)), ("rope in this eye", (1010, 160), (-Q.PIV[0] + Q.ARM_L * c, 0, Q.PIV[1] + Q.ARM_L * s + 9)),
                   ("2 screws each side", (330, 160), (-Q.lock_at(25)[0], -36, Q.lock_at(25)[1])), ("angle 15, 25 or 35", (980, 560), (-Q.lock_at(25)[0] + 10, -12.5, Q.lock_at(25)[1] + 2)), ("point", (900, 740), (0, 0, 2))], size=36)
    return v["out"]


if __name__ == "__main__":
    what = sys.argv[1:] or ["plate", "together"]
    if "plate" in what: print_plate()
    if "together" in what:
        f = [stick(), screw(), plough_picture()]; ims = [Image.open(q).convert("RGB") for q in f]; W = Image.new("RGB", (sum(i.size[0] for i in ims), 1000), "white"); x = 0
        for i in ims: W.paste(i, (x, 0)); x += i.size[0]
        W.save(P("together.png")); trim(P("together.png")); [os.remove(q) for q in f]
