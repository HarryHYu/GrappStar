"""img/rig.png, img/bank.png, img/pieces.png, img/result.png"""
import json, os, numpy as np, trimesh, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Polygon as P, Circle as C
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H = os.path.dirname(os.path.abspath(__file__)); BL, OR, INK, GR, G2, SO = "#2a78d6", "#eb6834", "#0b0b0b", "#8a8984", "#d9d8d3", "#cbb48f"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
def lab(a, t, xy, at, ha="left"): a.annotate(t, xy, at, ha=ha, va="center", fontsize=10, arrowprops=dict(arrowstyle="-", color=GR, lw=.9))
def body(a, x, z, k=1.):
    a.add_patch(R((x - 9 * k, z + 34 * k), 18 * k, 36 * k, fc=OR)); [a.add_patch(R((x + s * 14 * k - 5 * k, z + q * k), 10 * k, 5 * k, fc=OR)) for s in (-1, 1) for q in (36, 64)]; a.add_patch(P([(x - 3 * k, z + 34 * k), (x + 3 * k, z + 34 * k), (x + 3 * k, z + 8 * k), (x, z), (x - 3 * k, z + 8 * k)], fc=BL))
f, a = plt.subplots(figsize=(6.4, 6.2)); a.set_xlim(-150, 330); a.set_ylim(-45, 420); a.set_aspect("equal"); a.axis("off")
a.add_patch(R((-150, -45), 480, 45, fc=SO)); a.add_patch(R((-120, 385), 330, 12, fc="#8a6a45")); a.plot([0, 0], [360, 385], color=INK, lw=2); a.add_patch(R((-22, 354), 44, 6, fc=BL))
for s in (-14, 14): a.plot([s, s], [3, 354], color=INK, lw=1)
a.add_patch(R((-75, 0), 150, 3, fc=BL)); [a.add_patch(R((x, 3), 34, 14, fc="#b5523b")) for x in (-74, 40)]; body(a, 0, 265, 1.); a.plot([0, 0], [335, 354], color=GR, lw=1.3); a.plot([0, 4], [354, 360], color=GR, lw=1.3); a.plot([4, 285], [360, 62], color=GR, lw=1.3)
a.add_patch(C((290, 92), 10, fc=G2, ec=GR)); a.plot([290, 290], [82, 40], color=GR, lw=5); a.plot([290, 280], [40, 0], color=GR, lw=4); a.plot([290, 300], [40, 0], color=GR, lw=4); a.plot([290, 284], [72, 62], color=GR, lw=4)
a.annotate("", (-40, 3), (-40, 265), arrowprops=dict(arrowstyle="<->", color=INK)); a.text(-111, 134, "2.65 m\nor 1.5 m with\nmore coins", ha="right", va="center", fontsize=9.5) if False else a.text(-52, 110, "2.65 m, or\n1.5 m with\nmore coins", fontsize=9.5, va="center", ha="right", bbox=dict(fc="w", ec="none", pad=1))
lab(a, "strong branch,\nswing frame", (150, 390), (225, 408)); lab(a, "body with coins", (-12, 318), (-60, 330), "right"); lab(a, "two tight\nstrings", (-14, 215), (-60, 240), "right"); lab(a, "frame, held by\ntwo bricks", (60, 12), (95, 60)); a.text(290, 118, "3 m away,\nlets the cord go", ha="center", fontsize=9.5); a.text(180, -25, "nobody inside 3 m", ha="center", fontsize=10, weight="bold")
f.subplots_adjust(0, 0, 1, 1); f.savefig(H + "/img/rig.png", dpi=170); plt.close(f)
f, ax = plt.subplots(1, 2, figsize=(9.2, 3.1)); 
for a, t in zip(ax, ("A  Upright, level ground", "B  On a bank of 45 degrees")): a.set_aspect("equal"); a.axis("off"); a.text(-130, 128, t, fontsize=11, weight="bold"); a.set_xlim(-130, 150); a.set_ylim(-60, 140)
a = ax[0]; a.add_patch(R((-130, -60), 280, 60, fc=SO)); body(a, 0, -28); a.plot([4, 95], [2, 8], color=INK, lw=1.4); a.add_patch(R((95, 2), 26, 13, fc=GR)); a.annotate("", (148, 10), (123, 9), arrowprops=dict(arrowstyle="-|>", color=OR, lw=2)); a.text(70, 24, "cord at the ground,\nluggage scale, level", fontsize=9.5)
a = ax[1]; a.add_patch(P([(-60, -60), (150, -60), (150, 70), (70, 70)], fc=SO)); body(a, 0, -22); a.plot([3, 66], [6, 72], color=INK, lw=1.4); a.annotate("", (92, 100), (64, 71), arrowprops=dict(arrowstyle="-|>", color=OR, lw=2)); a.text(82, 118, "pull UP along the slope:\nthere the rover would be", fontsize=9.5, ha="right", va="top"); a.text(66, 5, "cut with a spade", fontsize=9.5)
f.subplots_adjust(0, 0, 1, 1, .02); f.savefig(H + "/img/bank.png", dpi=170); plt.close(f)
N = [("spike_8", "spike 8 mm"), ("spike_10", "spike 10 mm"), ("spike_14", "spike 14 mm"), ("spike_barbs", "10 mm with barbs"), ("blade", "blade 26 x 4.4"), ("body", "body for coins"), ("frame", "frame"), ("top_bar", "top bar")]
f = plt.figure(figsize=(11, 2.0)); e, z = np.radians([28, -60]); V = np.array([np.cos(e) * np.cos(z), np.cos(e) * np.sin(z), np.sin(e)])
for i, (n, t) in enumerate(N):
    m = trimesh.load(f"{H}/stl/{n}.stl"); m = m.subdivide_to_size(7); m.update_faces(m.face_normals @ V > 0); a = f.add_subplot(1, 8, i + 1, projection="3d"); s = np.clip(.45 + .5 * (m.face_normals @ [.35, -.6, .72]), .15, 1)[:, None]; c = np.array([.16, .47, .84] if i < 5 else [.92, .41, .2]); fc = np.clip(s * c + (1 - s) * c * .35 + s * .12, 0, 1)
    a.add_collection3d(Poly3DCollection(m.triangles, facecolors=fc, edgecolors=fc, linewidths=.2)); b = m.bounds; q = b.mean(0); r = (b[1] - b[0]).max() / 2 * (.72 if n != 'body' else .92); a.set_xlim(q[0] - r, q[0] + r); a.set_ylim(q[1] - r, q[1] + r); a.set_zlim(q[2] - r, q[2] + r); a.set_box_aspect((1, 1, 1)); a.view_init(28, -60); a.set_axis_off(); a.set_title(t, fontsize=10, y=1.0)
f.subplots_adjust(0, 0, 1, .86, 0); f.savefig(H + "/img/pieces.png", dpi=150); plt.close(f)
T = json.load(open(H + "/hammer.json"))["T"]; gs = ["dug bed, 0.4 MPa", "settled soil, 1.0 MPa", "under grass, 1.7 MPa"]; ns = ["spike 8 mm", "spike 10 mm", "spike 14 mm", "spike 10 mm, small barbs", "blade 26 x 4.4 mm"]
f, ax = plt.subplots(1, 3, figsize=(11, 3.3), sharey=True)
for a, g in zip(ax, gs):
    for y, n in enumerate(ns[::-1]):
        for k, c, d in (("hold 90", BL, .17), ("hold 135", OR, -.17)): v = T[g][n][k]; a.plot([max(v[0], 1), v[2]], [y + d] * 2, color=c, alpha=.35, lw=5, solid_capstyle="round"); a.plot(v[1], y + d, "o", ms=8, color=c, mec="w", mew=1.5); a.text(v[2] * 1.18, y + d, "%.0f" % v[1], va="center", fontsize=9)
    a.set_xscale("log"); a.set_xlim(1, 260); a.set_xticks([1, 10, 100], ["1", "10", "100 N"]); a.minorticks_off(); a.grid(axis="x", color=G2, lw=.7); a.set_axisbelow(True); a.set_title(g, loc="left", fontsize=11, weight="bold"); [a.spines[s].set_visible(False) for s in ("top", "right", "left")]; a.tick_params(length=0)
ax[0].set_yticks(range(5), ["blade 26 x 4.4", "10 mm with barbs", "spike 14 mm", "spike 10 mm", "spike 8 mm"]); f.legend(handles=[plt.Line2D([], [], color=c, marker="o", lw=4, alpha=.9, label=l) for c, l in ((BL, "landed upright"), (OR, "landed at 45 degrees, tail toward the rover"))], loc="lower center", ncol=2, frameon=False)
f.tight_layout(rect=(0, .08, 1, 1)); f.savefig(H + "/img/result.png", dpi=150)
