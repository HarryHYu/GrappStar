"""Where the coins go: coins.png, from the real drawing (../one_scoop/scoop_cad.py).   python coins_pic.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); ONE = H + "/../one_scoop"; sys.path.insert(0, ONE); sys.path.insert(0, ONE + "/../anchor_c"); os.chdir(ONE); sys.dont_write_bytecode = True
from scoop_cad import *; import importlib.util
s = importlib.util.spec_from_file_location("pc", ONE + "/../anchor_c/pictures.py"); pc = importlib.util.module_from_spec(s); s.loader.exec_module(pc); plt = pc.plt; plt.rcParams["font.family"] = ["Liberation Sans"]
from matplotlib.patches import Circle, Polygon as Poly, Rectangle
p = par(edge=.3); m = solid(p); e = eye(p); BL, OR = "#257de0", "#f47230"; D, PL = 25., ((20, 21), (20, 47), (42, 33), (65, 21))
def disc(u, v, h=5.6): c = trimesh.creation.cylinder(D / 2, h, sections=36); c.apply_translation([u, v, h / 2 + .1]); return c
f = plt.figure(figsize=(11.5, 5.4)); a = f.add_axes([.0, .02, .5, .86]); a.set_aspect("equal"); a.axis("off")
a.add_patch(Poly([(v, u) for u, v in outline(p).exterior.coords], fc="#cfe2f8", ec=BL, lw=1.5)); w = p["W"] / 2; a.add_patch(Rectangle((-w + 1, 0), 2 * w - 2, 5, fc=BL)); a.add_patch(Rectangle((-p["ts"] / 2, 0), p["ts"], 97, fc=BL)); a.add_patch(Rectangle((-p["ts"] / 2 + 1, 97), p["ts"] - 2, 14, fc="#8ab8ec"))
for u, v in PL: [a.add_patch(Circle((k * v, u), D / 2 - .4, fc=OR, ec="k", lw=1)) for k in (1, -1)]
for k in (1, -1): a.plot([k * w, k * 2], [p["rear"] * p["L"], p["L"]], color="#c00000", lw=3)
a.annotate("bar at the rear edge:\ncoins go right against it", (-45, 2), (-104, -26), fontsize=12, arrowprops=dict(arrowstyle="-")); a.annotate("stacks of 2,\n60 g on each side", (47, 22), (52, -26), fontsize=12, arrowprops=dict(arrowstyle="-")); a.annotate("no coin and no tape\nat the red edges", (40, 85), (48, 108), fontsize=12, color="#c00000", arrowprops=dict(arrowstyle="-", color="#c00000")); a.text(0, 142, "nose", ha="center", fontsize=12); a.set(xlim=(-106, 112), ylim=(-32, 150))
b = f.add_axes([.5, .0, .5, .9], projection="3d"); tip = np.array([p["L"], 0, 0]); R = trimesh.transformations.rotation_matrix(math.atan2(e[2], e[0] - tip[0]), [0, 1, 0]); pc.draw(b, [(m, BL)] + [(disc(u, k * v), OR) for u, v in PL for k in (1, -1)], R, view=(32, -52), z=1.45)
f.text(.03, .93, "From above", fontsize=15, weight="bold"); f.text(.55, .93, "Laid down, ready to pull", fontsize=15, weight="bold"); f.savefig(H + "/coins.png", dpi=110)
