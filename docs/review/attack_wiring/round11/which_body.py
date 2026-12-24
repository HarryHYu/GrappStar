"""Picture for "Which body do you have?": the plastic test body (kedge/out37, the printed one) and the new body (round 11, out39) side by side.
python which_body.py OUT_OLD OUT_NEW  -> docs/build/electronics/which_body.png   (needs trimesh, manifold3d, matplotlib)"""
import os, sys, numpy as np, trimesh, manifold3d as m3, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../../.."); plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 12})
def part(o, n, box):
    z = np.load(f"{o}/{n}.npz"); t = trimesh.Trimesh(z["v"], z["f"], process=True); M = m3.Manifold(m3.Mesh(t.vertices.astype(np.float32), t.faces.astype(np.uint32)))
    a, b = np.array(box[0], float), np.array(box[1], float); return M ^ m3.Manifold.cube((b - a).tolist()).translate(a.tolist())
def tris(M, e=1.2):
    m = M.to_mesh(); v, f = trimesh.remesh.subdivide_to_size(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), e, max_iter=14); return v[f]
def show(ax, items, view, zoom):
    T, C = [], []; L = np.array([.5, .25, .83]); L /= np.linalg.norm(L)
    for M, col in items:
        t = tris(M); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; s = .45 + .55 * np.clip(np.abs(n @ L), 0, 1)
        T.append(t); C += [(*(np.array(matplotlib.colors.to_rgb(col)) * q), 1) for q in s]
    T = np.concatenate(T); ax.add_collection3d(Poly3DCollection(T, facecolors=C, edgecolors=C, linewidths=.25)); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * zoom
    for f, q in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), c): f(q - r, q + r)
    ax.view_init(*view); ax.set_proj_type("ortho"); ax.set_axis_off(); ax.set_box_aspect((1, 1, 1))
OLD, NEW = (os.path.abspath(p) for p in sys.argv[1:3]); fig = plt.figure(figsize=(9.6, 5.0)); TB = ((150, -22, -22), (161, 22, 21))
for i, (o, col) in enumerate(((OLD, "#b9c0c8"), (NEW, "#5b636b"))):
    ax = fig.add_axes([.02 + .49 * i, .06, .47, .78], projection="3d"); show(ax, [(part(o, "tail_plate", TB), col), (part(o, "jst_loop", TB), "#f4f4ee"), (part(o, "jst_charge", TB), "#f4f4ee")], (0, 0), .64)
fig.text(.255, .93, "PLASTIC TEST BODY", ha="center", weight="bold", size=15); fig.text(.745, .93, "NEW BODY (round 11)", ha="center", weight="bold", size=15)
fig.text(.5, .875, "The round cover at the tail, seen from behind, belly down", ha="center"); fig.add_artist(plt.Line2D((.5, .5), (.03, .85), color="black", lw=.8))
for x, y, tx, t in ((.336, .21, .40, "no slot here"), (.842, .20, .905, "a slot here")): fig.add_artist(plt.annotate(t, (x, y), (tx, .10), xycoords="figure fraction", textcoords="figure fraction", ha="center", weight="bold", color="#b00000", arrowprops=dict(arrowstyle="->", color="#b00000", lw=2)))
fig.savefig(ROOT + "/docs/build/electronics/which_body.png", dpi=130); print("ok")
