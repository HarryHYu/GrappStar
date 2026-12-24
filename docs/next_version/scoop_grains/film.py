"""Six pictures and a film of the cut sand from the saved states of one run. python film.py NAME [slice half width in mm]"""
import sys, glob, io
from run import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import PatchCollection, EllipseCollection; from PIL import Image
from shapely.geometry import Polygon; from shapely.ops import unary_union
BANDS = np.array([[.87, .74, .50], [.72, .55, .33]])
def frames(name): return sorted(glob.glob(f"{DEM}/{name}_[0-9][0-9][0-9].txt"))
def draw(ax, name, f, a0, top, half, x0, stl, note=""):
    a = np.loadtxt(f, skiprows=1); p = np.loadtxt(f + ".pose"); X, q = p[:3], p[3:]; Ly = float(open(f).readline().split()[2]); m = trimesh.load(stl); m.apply_scale(1e-3); T = trimesh.transformations.quaternion_matrix(q); T[:3, 3] = X; m.apply_transform(T); s = abs(a[:, 1] - X[1]) < half
    c = BANDS[(np.floor((top - a0[s, 2]) / .015).astype(int)) % 2]; e = EllipseCollection(2e3 * a[s, 3], 2e3 * a[s, 3], 0, units="xy", offsets=np.c_[(a[s, 0] - x0) * 1e3, (a[s, 2] - top) * 1e3], transOffset=ax.transData, facecolors=c, edgecolors=(.35, .25, .12), linewidths=.25); ax.add_collection(e)
    sec = m.section(plane_origin=X, plane_normal=[0, 1, 0]); full = unary_union([Polygon(t[:, [0, 2]]).buffer(1e-6) for t in m.triangles if Polygon(t[:, [0, 2]]).area > 1e-10])
    for g in getattr(full, "geoms", [full]): xy = np.array(g.exterior.coords); ax.fill((xy[:, 0] - x0) * 1e3, (xy[:, 1] - top) * 1e3, fc=(.1, .35, .75, .30), ec=(.05, .2, .5), lw=1., zorder=5)
    if sec is not None:
        for d in sec.discrete: ax.fill((d[:, 0] - x0) * 1e3, (d[:, 2] - top) * 1e3, fc=(.05, .25, .6), ec="none", zorder=6)
    ax.axhline(0, color=".4", lw=.7, ls=":", zorder=1); ax.set_aspect("equal"); ax.set_title(note, fontsize=10, loc="left"); return X
def six(name, stl, half, want=(0, .05, .10, .20, .40, .66), png=None):
    F = frames(name); P = np.array([np.loadtxt(f + ".pose")[0] for f in F]); a0 = np.loadtxt(F[0], skiprows=1); d = 2 * a0[:, 3].mean(); top = np.percentile(a0[:, 2], 99) + d / 2; fig, ax = plt.subplots(3, 2, figsize=(12, 9.6)); r = read(name)
    for A, w in zip(ax.ravel(), want):
        i = int(np.argmin(abs(P - P[0] - w))); k = int(np.argmin(abs(r["x"] - P[i]))); L = np.median(r["line"][max(0, k - 5):k + 1]); X = draw(A, name, F[i], a0, top, half, P[0], stl, f"pulled {100*(P[i]-P[0]):.0f} cm" + (f", line {L:.0f} N" if w else ", laid down")); c = (P[i] - P[0]) * 1e3; A.set_xlim(c - 170, c + 210); A.set_ylim(-125, 105); A.set_xlabel("mm along the pull", fontsize=8); A.tick_params(labelsize=8)
    fig.suptitle(f"CALCULATED, not a photo: sand cut open in the middle, scoop pulled to the right. Balls of {d*1e3:.0f} mm stand for sand.", fontsize=12); fig.tight_layout(); fig.savefig(png or f"cut_{name}.png", dpi=110); plt.close(fig)
def film(name, stl, half, gif):
    F = frames(name); a0 = np.loadtxt(F[0], skiprows=1); d = 2 * a0[:, 3].mean(); top = np.percentile(a0[:, 2], 99) + d / 2; x0 = np.loadtxt(F[0] + ".pose")[0]; im = []
    for f in F:
        fig, A = plt.subplots(figsize=(7.6, 4.8)); X = draw(A, name, f, a0, top, half, x0, stl); c = (X[0] - x0) * 1e3; A.set_title(f"CALCULATED, not a photo. Pulled {c/10:.0f} cm", fontsize=11, loc="left"); A.set_xlim(c - 170, c + 210); A.set_ylim(-125, 105); fig.tight_layout(); b = io.BytesIO(); fig.savefig(b, dpi=80); plt.close(fig); im.append(Image.open(b).convert("P", palette=Image.ADAPTIVE, colors=32))
    im[0].save(gif, save_all=True, append_images=im[1:], duration=160, loop=0, optimize=True)
if __name__ == "__main__":
    n = sys.argv[1]; stl = [l.split()[1] for l in open(f"{DEM}/{n}.cfg") if l.startswith("stl ")][0]; h = float(sys.argv[2]) / 1e3 if len(sys.argv) > 2 else .006; six(n, stl, h); film(n, stl, h, f"cut_{n}.gif")
