"""bite_salt.png for page 9: the piece, laid down, bites, slides. From the real shapes.   python bite_salt.py"""
import os, sys, math, trimesh; H = os.path.dirname(os.path.abspath(__file__)); T = H + "/../../next_version/table_test"; os.environ.setdefault("MPLBACKEND", "Agg"); sys.path[:0] = [T]
from pieces import *; import importlib.util, matplotlib.patches as mp; from shapely import affinity as af
import types; sys.modules.setdefault("numba", types.SimpleNamespace(njit=lambda *a, **k: a[0] if a and callable(a[0]) else (lambda f: f), prange=range))          # only the drawing is used
s = importlib.util.spec_from_file_location("pc", T + "/../anchor_c/pictures.py"); pc = importlib.util.module_from_spec(s); s.loader.exec_module(pc); plt = pc.plt; plt.rcParams["font.family"] = ["Liberation Sans"]
BL = "#257de0"; p = par(.25); b, a, h = parts(p); e = eye(p); th = math.degrees(-math.atan2(e[2], e[0] - p["L"]))
sil = lambda m: unary_union([Polygon(t).buffer(.01) for t in m.triangles[:, :, [0, 2]] if Polygon(t).area > 1e-6]); P = unary_union([sil(b), sil(a), *[sil(x) for x in h[:-1]]])
f = plt.figure(figsize=(13, 3.1)); g = f.add_axes([0, .02, .25, .8], projection="3d"); m = trimesh.load(T + "/../scoop_edge/small_scoop_sharp.stl"); m.apply_transform(np.linalg.inv(piece(par(.25))[1])); pc.draw(g, [(m, BL)], view=(28, -50), z=1.35); f.text(.125, .9, "the piece, 7 cm long", ha="center", fontsize=17, weight="bold")
for t, x, y, i, j in (("thread", .205, .62, .19, .47), ("nose", .19, .12, .148, .25), ("front edge", .05, .12, .09, .26)): f.text(x, y, t, ha="center", fontsize=14); f.add_artist(plt.Line2D([x, i], [y + (.09 if y < .3 else -.02), j], color="k", lw=1))
for i, (t, al, dz) in enumerate((("laid down by hand", th + 7, -5), ("it bites", -14, -24), ("it slides: no", th + 3, 1.5))):
    x = f.add_axes([.26 + i * .247, .02, .24, .96]); x.set_aspect("equal"); x.set_axis_off(); x.add_patch(mp.Rectangle((0, 0), 120, 45, color="#efe4cf", lw=0)); q = af.translate(af.rotate(P, al, origin=(p["L"], 0)), 45 - p["L"], 45 + dz); E = af.translate(af.rotate(Point(e[0], e[2]), al, origin=(p["L"], 0)), 45 - p["L"], 45 + dz)
    x.fill(*q.exterior.xy, color=BL, lw=0); dry = q.intersection(box(0, 0, 120, 45)); [x.fill(*k.exterior.xy, color="#8fb6e2", lw=0) for k in getattr(dry, "geoms", [dry]) if k.geom_type == "Polygon" and not k.is_empty]; x.plot([0, 120], [45, 45], color="#b59b66", lw=1.5)
    x.annotate("", (119, max(E.y, 47) + 1), (E.x, E.y), arrowprops=dict(arrowstyle="->", lw=1.6)); x.text(60, 92, t, ha="center", fontsize=17, weight="bold"); x.text(118, 53, "pull", ha="right", fontsize=14); x.set_xlim(0, 120); x.set_ylim(0, 100)
    x.annotate(("nose just in", "nose and both front edges under", "nose on top")[i], (45, 45 + dz), (60, 8), ha="center", fontsize=14, arrowprops=dict(arrowstyle="-", lw=1))
f.savefig(os.path.dirname(os.path.abspath(__file__)) + "/bite_salt.png", dpi=130)
