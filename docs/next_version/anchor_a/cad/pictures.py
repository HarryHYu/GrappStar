"""The pictures of the report."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../sums")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from launcher_cad import *; from from_cad import anchor, S as SOILS, run
C = {"fluke": "#e07b39", "steel nose": "#6b7280", "shank": "#2f6f9f", "hoop": "#3c9d6b", "eye weight": "#6b7280", "front": "#444b55", "ring": "#444b55", "rear": "#444b55", "sled": "#c9a227", "tubes": "#22262b", "foot": "#444b55"}
def draw(ax, ms, lim, view, ground=None, zm=1.0):
    L = np.array([.3, -.5, .8]); L /= np.linalg.norm(L); F, K = [], []
    for k, m in ms.items():
        m = m.subdivide_to_size(9, max_iter=12) if hasattr(m, 'subdivide_to_size') else m; c = np.array(matplotlib.colors.to_rgb(C[k])); sh = .5+.5*np.clip(m.face_normals@L, 0, 1); F += list(m.triangles); K += [np.append(c*s, 1) for s in sh]
    ax.computed_zorder = False; ax.add_collection3d(Poly3DCollection(F, facecolors=K, edgecolors=K, linewidths=.3, zorder=5))
    if ground is not None: x0, x1, y0, y1 = ground; ax.add_collection3d(Poly3DCollection([[(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]], facecolors="#e9dfc6", zorder=1))
    ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_zlim(*lim[2]); ax.set_box_aspect([b-a for a, b in lim], zoom=zm); ax.view_init(*view); ax.set_axis_off(); ax.set_proj_type("ortho")
def biting(kind):
    """point and eye on the ground"""
    p = head(kind); o = assemble(p); b = math.radians(p.beta); tip = np.array([(p.L+4)*math.cos(b)-5*math.sin(b), -(p.L+4)*math.sin(b)-5*math.cos(b)]); eye = np.array([p.S, -4.5]); a = -math.atan2(eye[1]-tip[1], eye[0]-tip[0])
    R = trimesh.transformations.rotation_matrix(-a, [0, 1, 0]); r = {k: m.copy() for k, (m, _) in o.items()}
    for m in r.values(): m.apply_transform(R)
    z = min(m.bounds[0][2] for m in r.values())
    for m in r.values(): m.apply_translation((0, 0, -z))
    return r
def fig1():
    f = plt.figure(figsize=(13, 5.6))
    for i, (h, t) in enumerate((("wide", "Wide head, 148 g: for dry sand"), ("firm", "Narrow head, 112 g: only for a trial in the garden"))):
        ax = f.add_subplot(1, 2, i+1, projection="3d"); r = biting(h); lo = np.min([m.bounds[0] for m in r.values()], 0); hi = np.max([m.bounds[1] for m in r.values()], 0); pad = 12
        draw(ax, r, [(lo[0]-pad, hi[0]+pad), (lo[1]-pad, hi[1]+pad), (0, hi[2]+pad)], (24, -40), (lo[0]-pad, hi[0]+pad, lo[1]-pad, hi[1]+pad)); ax.set_title(t, fontsize=12, y=.98)
    f.legend(handles=[matplotlib.patches.Patch(color=C[k], label=n) for k, n in (("fluke", "blade (printed)"), ("shank", "arm (printed)"), ("hoop", "roll hoop (printed)"), ("steel nose", "steel nose under the blade, steel weight at the line end"))], loc="lower center", ncol=4, frameon=False, fontsize=10.5)
    f.suptitle("Biting pose: standing on the steel nose and the line end. The line pulls to the right.", fontsize=13); f.subplots_adjust(0, .06, 1, .92, 0, 0); f.savefig(HERE+"/../img/anchors.png", dpi=150); plt.close(f)
def fig2():
    f, axs = plt.subplots(1, 2, figsize=(13, 5)); col = {"dry sand": "#c9a227", "damp sand": "#a0622d", "dug bed": "#7a5c99", "settled loam": "#2f6f9f", "firm lawn": "#3c9d6b"}
    for ax, h in zip(axs, ("wide", "firm")):
        a, _ = anchor(head(h))
        for n, L in SOILS.items():
            r = np.array([run(a, s, .8, .002, line0=3.5, start=st)[:, 1] for s in L for st in (.0005, .002)]); x = np.arange(r.shape[1])*.2
            md = np.median(r, 0); k = 12; md = np.convolve(np.pad(md, (k, k), "edge"), np.ones(2*k+1)/(2*k+1), "valid"); ax.plot(x, md, color=col[n], lw=2.2, label=n)
            if n == "dry sand": ax.fill_between(x, np.quantile(r, .1, 0), np.quantile(r, .9, 0), color=col[n], alpha=.2, lw=0, label="dry sand, 8 of 10 cases")
        ax.axhline(75, color="#b03030", ls="--", lw=1.3, label="75 N, measured rival after 60 cm"); ax.set_ylim(0, 300); ax.set_xlim(0, 80); ax.set_xlabel("dragged distance, cm"); ax.set_title(f"{dict(wide="Wide", firm="Narrow")[h]} head, biting pose, SOFT ground"); ax.grid(alpha=.25)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    axs[0].set_ylabel("pull, N (middle of the soil family, calculated)"); hd, lb = axs[0].get_legend_handles_labels(); f.legend(hd, lb, loc="lower center", ncol=4, frameon=False)
    f.subplots_adjust(.06, .23, .98, .92, .1); f.savefig(HERE+"/../img/pull.png", dpi=150); plt.close(f)
def fig3():
    f = plt.figure(figsize=(13, 6)); ax = f.add_subplot(111, projection="3d"); m = {**fixed(), "sled": sled(0), **loaded("wide", 0)}; draw(ax, m, [(-85, 370), (-115, 115), (-110, 125)], (20, -62), zm=1.3); f.subplots_adjust(-.15, -.05, 1.15, 1.0)
    f.suptitle("Loaded launcher with the wide head (first layout). It shoots to the right. The two tubes run through the hoop.", fontsize=13)
    f.legend(handles=[matplotlib.patches.Patch(color=c, label=n) for c, n in ((C["tubes"], "carbon tubes"), (C["rear"], "printed blocks: motor at the back, guide ring, spring hooks in front"), (C["sled"], "sled"), (C["fluke"], "blade"), (C["shank"], "arm"), (C["hoop"], "roll hoop"))], loc="lower center", ncol=6, frameon=False, fontsize=10)
    f.savefig(HERE+"/../img/launcher.png", dpi=150); plt.close(f)
{"1": fig1, "2": fig2, "3": fig3}[sys.argv[1]]()
