"""bite_salt.png for page 9: the piece, laid down, bites, slides. From the real shapes.   python bite_salt.py"""
import os, sys, math, trimesh; H = os.path.dirname(os.path.abspath(__file__)); T = H + "/../../next_version/table_test"; os.environ.setdefault("MPLBACKEND", "Agg"); sys.path[:0] = [T]
from pieces import *; import importlib.util, matplotlib.patches as mp; from shapely import affinity as af
import types; sys.modules.setdefault("numba", types.SimpleNamespace(njit=lambda *a, **k: a[0] if a and callable(a[0]) else (lambda f: f), prange=range))          # only the drawing is used
s = importlib.util.spec_from_file_location("pc", T + "/../anchor_c/pictures.py"); pc = importlib.util.module_from_spec(s); s.loader.exec_module(pc); plt = pc.plt; plt.rcParams["font.family"] = ["Liberation Sans"]
BL = "#257de0"; p = par(.25); b, a, h = parts(p); e = eye(p); th = math.degrees(-math.atan2(e[2], e[0] - p["L"]))
sil = lambda m: unary_union([Polygon(t).buffer(.01) for t in m.triangles[:, :, [0, 2]] if Polygon(t).area > 1e-6]); P = unary_union([sil(b), sil(a), *[sil(x) for x in h[:-1]]])
f = plt.figure(figsize=(13, 3.1)); g = f.add_axes([0, .02, .25, .8], projection="3d"); m = trimesh.load(T + "/../scoop_edge/small_scoop_sharp.stl"); m.apply_transform(np.linalg.inv(piece(par(.25))[1])); pc.draw(g, [(m, BL)], view=(28, -50), z=1.35); f.text(.125, .9, "the piece, 7 cm long", ha="center", fontsize=17, weight="bold")
for t, x, y, i, j in (("hoop", .05, .66, .085, .5), ("thread", .205, .62, .19, .47), ("nose", .19, .12, .148, .25), ("front edge", .05, .12, .09, .26)): f.text(x, y, t, ha="center", fontsize=14); f.add_artist(plt.Line2D([x, i], [y + (.09 if y < .3 else -.02), j], color="k", lw=1))
GR = "#555555"; put = lambda al, x, dz: (af.translate(af.rotate(P, al, origin=(p["L"], 0)), x - p["L"], 45 + dz), af.translate(af.rotate(Point(e[0], e[2]), al, origin=(p["L"], 0)), x - p["L"], 45 + dz))
def scoop(x, q):
    x.fill(*q.exterior.xy, color=BL, lw=0); d = q.intersection(box(-9, 0, 400, 45)); [x.fill(*k.exterior.xy, color="#8fb6e2", lw=0) for k in getattr(d, "geoms", [d]) if k.geom_type == "Polygon" and not k.is_empty]
def ax(r, w, h0, h1): x = f.add_axes(r); x.set_aspect("equal"); x.set_axis_off(); x.set_xlim(0, w); x.set_ylim(h0, h1); return x
x = ax([.255, .02, .22, .96], 120, 0, 100); x.add_patch(mp.Rectangle((0, 0), 120, 45, color="#efe4cf", lw=0)); q, E = put(th + 7, 45, -5); scoop(x, q); x.annotate("", (119, 50), (E.x, E.y), arrowprops=dict(arrowstyle="->", lw=1.6))
x.text(60, 92, "laid down by hand", ha="center", fontsize=17, weight="bold"); x.annotate("nose just in, blade below", (45, 40), (60, 8), ha="center", fontsize=14, arrowprops=dict(arrowstyle="-", lw=1))
x = ax([.485, .0, .515, 1.], 490, -125, 145); x.add_patch(mp.Rectangle((0, 0), 300, 45, color="#efe4cf", lw=0)); x.plot([-2, -2, 302, 302], [50, -2, -2, 50], color=GR, lw=4); x.add_patch(mp.Rectangle((0, -20), 304, 17, color="#d9c3a0", lw=0)); q, E = put(-14, 150, -24); scoop(x, q)
x.plot([E.x, 300], [E.y, 63], color="k", lw=1.5); x.add_patch(mp.Circle((302, 57), 5.5, color="#e08a1e")); x.plot([300, 305, 308.5, 308.5], [63, 62, 57, -45], color="k", lw=1.5); x.plot([303, 314], [38, 38], color="#c0392b", lw=4)
x.add_patch(mp.Polygon([(292, -45), (325, -45), (320, -85), (297, -85)], color="#f47230", lw=0)); x.add_patch(mp.Rectangle((270, -122), 78, 10, color="#bbbbbb", lw=0))
x.text(150, 125, "then the cup asks: did it bite?", ha="center", fontsize=17, weight="bold")
for t, X, Y in (("round stick, taped on the rim", 318, 64), ("tape mark on the thread", 322, 33), ("cup with salt, 50 g", 332, -68), ("towel on a stool", 354, -121)): x.text(X, Y, t, fontsize=14)
x.text(6, 6, "salt", fontsize=14); x.text(6, -16.5, "table", fontsize=14)
f.savefig(os.path.dirname(os.path.abspath(__file__)) + "/bite_salt.png", dpi=130)
