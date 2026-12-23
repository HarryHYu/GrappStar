"""Pictures of the finished pieces, from the files in stl/ (run pieces.py first)."""
import os, sys, math, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon, FancyArrowPatch, Rectangle, Circle
from matplotlib.collections import PolyCollection
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = HERE + "/img/"; plt.rcParams["font.family"] = "Liberation Sans"
import pieces as Q
NAMES = dict(thick_stick="thick stick", long_screw="long screw", wide_screw="wide screw", thin_stick="thin stick", dart_drill="dart's drill", plate="plate", flat_plough="flat plough", folded_plough="folded plough")
BLUE, GREEN, GOLD = np.array([95, 143, 196]) / 255, np.array([106, 168, 79]) / 255, np.array([215, 154, 43]) / 255
COL = dict(thick_stick=BLUE, long_screw=BLUE, wide_screw=BLUE, thin_stick=GREEN, dart_drill=GREEN, plate=GOLD, flat_plough=GOLD, folded_plough=GOLD)
def cam(az, el):
    a, e = math.radians(az), math.radians(el); f = -np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); return np.array([r, np.cross(r, f), -f])
def draw(ax, m, col, az=-60, el=18, at=(0, 0), T=None):
    """back to front, flat shading"""
    v = np.asarray(m.vertices); v = v if T is None else v @ np.asarray(T).T; C = cam(az, el); p = v @ C.T; F = np.asarray(m.faces); n = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); L = np.linalg.norm(n, axis=1); k = (n[:, 2] > 0) & (L > 1e-9)
    F, n = F[k], n[k] / L[k][:, None]; o = np.argsort(p[F][:, :, 2].mean(1)); F, n = F[o], n[o]; s = np.clip(.38 + .62 * (n @ (np.array([-.45, .6, .66]) / .9995)), .2, 1.08)
    c = np.clip(np.asarray(col)[None] * s[:, None], 0, 1); ax.add_collection(PolyCollection(p[F][:, :, :2] + np.array(at), facecolors=c, edgecolors=c, linewidths=.25)); q = p[:, :2] + np.array(at); return q.min(0), q.max(0)
def load(n): m = trimesh.load(f"{HERE}/stl/{n}.stl"); return trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 2.5), process=False)      # small triangles: the drawing order is then right
DOWN = np.diag([1, -1, -1])                                    # point down, as in the ground
def ready(n):
    if n == "folded_plough":
        m = load(n); s = trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, Q.FOOT[1] + .01], cap=True); return s
    return load(n)

def all_pieces():
    fig, ax = plt.subplots(figsize=(12, 5.2)); x = 0
    for n in NAMES:
        m = ready(n); T = DOWN if n in Q.UP else np.eye(3) if n != "folded_plough" else np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]) @ np.eye(3)
        az, el = (-60, 14) if n in Q.UP else (-50, 32); lo, hi = draw(ax, m, COL[n], az, el, (0, 0), T); ax.collections[-1].remove()
        w = max(hi[0] - lo[0], 26); top = 118 if n in Q.UP else 100; lo, hi = draw(ax, m, COL[n], az, el, (x - lo[0] + (w - hi[0] + lo[0]) / 2, (118 - hi[1]) if n in Q.UP else 70 - hi[1] + 20), T); ax.text(x + w / 2, 124, NAMES[n], ha="center", va="bottom", fontsize=12); x += w + 22
        if n in Q.UP: y = 118 - (Q.GROUND) * math.cos(math.radians(14)) - 2; ax.plot([x - w - 25, x - 19], [y, y], color="#8a5a2b", lw=1.2, ls=(0, (4, 3)))
    ax.text(-4, 118 - Q.GROUND - 1, "ground", ha="right", va="center", color="#8a5a2b", fontsize=11); ax.plot([x - 22 - 50, x - 22], [2, 2], color="k", lw=2); ax.text(x - 47, -3, "5 cm", ha="center", va="top", fontsize=11)
    ax.set_xlim(-32, x - 8); ax.set_ylim(-10, 134); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(IMG + "pieces.png", dpi=170, bbox_inches="tight", pad_inches=.05); plt.close(fig)

def plate_picture():
    fig, ax = plt.subplots(figsize=(6.6, 5)); C = cam(-90, 62); b = np.array([[40, 5, 0], [205, 5, 0], [205, 200, 0], [40, 200, 0]]) @ C.T; ax.add_patch(Polygon(b[:, :2], fc="#e9e9e9", ec="#888"))
    for n in sorted(NAMES, key=lambda n: -Q.PLACE[n][1]): m = load(n); m.apply_translation((*Q.PLACE[n], 0)); draw(ax, m, COL[n], -90, 62)
    for n in NAMES:
        m = load(n); m.apply_translation((*Q.PLACE[n], 0)); lo = (m.bounds[0] * [0, 1, 0] + m.bounds.mean(0) * [1, 0, 0]) @ C.T; ax.text(lo[0], lo[1] - 3, NAMES[n], ha="center", va="top", fontsize=9.5, zorder=9, bbox=dict(fc="white", ec="none", pad=1, alpha=.85))
    ax.autoscale_view(); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(IMG + "plate.png", dpi=170, bbox_inches="tight", pad_inches=.05); plt.close(fig)
if __name__ == "__main__": all_pieces(); plate_picture()
