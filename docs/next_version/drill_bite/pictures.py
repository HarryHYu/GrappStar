import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tips import *; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
def shade(ax, m, M, col, off=(0, 0)):
    v = m.vertices @ M.T; n = m.face_normals @ M.T; k = n[:, 2] > 0; q = v[m.faces[k]]; b = np.clip(n[k] @ np.array([-.45, .55, .7]), 0, 1); o = np.argsort(q[:, :, 2].mean(1)); c = np.clip(np.array(to_rgb(col)) * (.42 + .68 * b[:, None]), 0, 1)[o]
    ax.add_collection(PolyCollection(q[o][:, :, :2] + np.array(off), facecolors=c, edgecolors=c, linewidths=.2))
L = lambda f: trimesh.load(os.path.join(STL, f))
if __name__ == "__main__":
    t = tm_of(old(False)); A = [("today's point\n(control)", [(t, "#b23a48")]), ("c  thin core,\nthread from the point on", [(L("c_thin_core_right.stl"), "#2a78d6")]), ("d  two cutting lips", [(L("d_cutting_lips_right.stl"), "#1f9a6d")]), ("e  steel wire bent\ninto a double corkscrew", [(L("e_wire_hole_right.stl"), "#d98a1f"), (tm_of(wire(False)), "#8d99a6")])]
    f, ax = plt.subplots(figsize=(11, 7.4), dpi=150); side = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); a, b = np.radians(35), np.radians(38); Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); top = np.array([[1, 0, 0], [0, np.sin(b), np.cos(b)], [0, -np.cos(b), np.sin(b)]]) @ Rz
    for i, (nm, ms) in enumerate(A):
        x = 34 * i
        for m, c in ms:
            shade(ax, m.slice_plane([0, 0, 62], [0, 0, 1], cap=False), side, c, (x, 0))
        w = [(m.slice_plane([0, 0, 84], [0, 0, 1], cap=False), c) for m, c in ms]; w = [(q, c) for q, c in w]; T_ = np.diag([1.35] * 3)
        for q, c in w: q = q.copy(); q.apply_translation([0, 0, -95]); shade(ax, q, T_ @ top, c, (x, 40))
        ax.text(x, 111, nm, ha="center", va="bottom", fontsize=12)
    ax.annotate("", (-13, 106.6), (-13, 66.6), arrowprops=dict(arrowstyle="<->", color="#52514e")); ax.text(-15, 86, "last 40 mm: new", rotation=90, ha="right", va="center", fontsize=11); ax.text(-15, 40, "the same ends\nfrom the front", ha="right", va="center", fontsize=11)
    ax.set_xlim(-36, 122); ax.set_ylim(18, 124); ax.set_aspect("equal"); ax.axis("off"); f.tight_layout(); f.savefig(os.path.join(HERE, "tips.png"))
