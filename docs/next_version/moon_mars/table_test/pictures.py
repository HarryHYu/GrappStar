"""img/rig.png, img/column.png, img/pieces.png. Run parts.py first (needs stl/)."""
import os, numpy as np, trimesh, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Circle as C, Polygon as P
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H = os.path.dirname(os.path.abspath(__file__)); BL, OR, INK, G1, G2, PW = "#2a78d6", "#eb6834", "#0b0b0b", "#8a8984", "#d9d8d3", "#e9dcbd"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
def lab(a, t, xy, at, ha="center"): a.annotate(t, xy, at, ha=ha, va="center", fontsize=10, arrowprops=dict(arrowstyle="-", color=G1, lw=.9, shrinkA=1, shrinkB=1))
# ---- the rig, seen from the side; table edge on the left, x in mm
f, a = plt.subplots(figsize=(11, 5.0)); a.set_xlim(-175, 640); a.set_ylim(-262, 160); a.set_aspect("equal"); a.axis("off")
a.add_patch(R((0, -14), 640, 14, fc="#c9a878")); a.add_patch(R((-150, -232), 190, 10, fc="#c9a878")); a.text(-155, -249, "chair or stool", fontsize=10); a.text(560, -30, "table", fontsize=10)
X = lambda x: -x                                             # the wheel stand's own x runs toward the edge
a.add_patch(R((0, 0), 80, 3, fc=BL)); a.add_patch(P([(32, 0), (0, 0), (-22, 22), (-22, 48), (0, 48), (32, 16)], fc=BL)); a.add_patch(C((-12, 38), 19, fc=OR, ec="w", lw=1)); a.add_patch(C((-12, 38), 1.6, fc=INK)); a.add_patch(R((36, 3), 44, 22, fc=G2, ec=G1)); a.text(58, 14, "book", ha="center", va="center", fontsize=9)
a.add_patch(R((-80, -222), 100, 14, fc=G1)); a.add_patch(R((-56, -208), 52, 88, fc="#a9c9ee", ec=G1)); a.text(-30, -164, "1 kg", ha="center", va="center"); a.plot([-28, -28], [38, -120], color=INK, lw=1.3)
a.add_patch(R((150, 0), 262, 54, fc="none", ec=G1, lw=2.5)); a.add_patch(R((151.5, 1.5), 259, 52, fc=PW, lw=0))
a.plot([-12, 150, 262], [57, 55.5, 45], color=INK, lw=1.3); a.add_patch(P([(262, 45), (257, 43), (279, 20), (285, 26)], fc=BL)); a.add_patch(P([(258, 14), (261, 11), (296, 27), (293, 31)], fc=BL))
a.add_patch(R((496, 0), 88, 3, fc=BL)); a.add_patch(P([(504, 0), (556, 0), (542, 40), (518, 40)], fc=BL)); a.add_patch(C((530, 30), 26, fc=OR, ec="w")); a.add_patch(C((530, 30), 6, fc="w")); a.add_patch(C((530, 47), 5, fc=INK)); a.add_patch(R((588, 0), 40, 22, fc=G2, ec=G1)); a.add_patch(R((560, 3), 24, 22, fc=G2, ec=G1))
a.plot([412, 527], [30, 36], color=INK, lw=1.3); a.annotate("", (478, 98), (410, 98), arrowprops=dict(arrowstyle="-|>", color=OR, lw=2.5)); a.text(444, 112, "the tray moves", ha="center", color=INK)
lab(a, "wheel over the edge", (-12, 57), (-90, 100)); lab(a, "sewing thread, doubled", (90, 56), (95, 100)); lab(a, "small plough,\nstays where it is", (277, 24), (255, 115)); lab(a, "crank", (545, 50), (590, 95)); lab(a, "baking paper under the tray", (330, 0), (330, -45)); lab(a, "kitchen scale:\nit shows LESS\nwhile you pull", (20, -215), (120, -170), "left"); lab(a, "powder, filled to the rim", (390, 20), (470, -75))
f.subplots_adjust(0, 0, 1, 1); f.savefig(H + "/img/rig.png", dpi=170); plt.close(f)
# ---- the column
f, a = plt.subplots(figsize=(11, 2.7)); a.set_xlim(0, 1100); a.set_ylim(-52, 215); a.set_aspect("equal"); a.axis("off")
def col(x, h=90): a.add_patch(R((x, 0), 42, h, fc=PW, ec="#b9a878", lw=1))
for x, t in ((20, "1  Slit a toilet roll,\ntape it shut, fill, tap"), (300, "2  Open the tape,\ntake the roll away"), (580, "3  Light cup on top, pour in\nsugar slowly until it falls"), (860, "4  Weigh cup with sugar\n(load) and the powder (column)")): a.text(x, 208, t, va="top", fontsize=10)
col(75); a.add_patch(R((70, 0), 5, 95, fc="#a07850")); a.add_patch(R((117, 0), 5, 95, fc="#a07850")); col(345); a.annotate("", (420, 45), (392, 45), arrowprops=dict(arrowstyle="->", color=INK)); a.add_patch(R((425, 0), 5, 95, fc="#a07850")); a.add_patch(R((334, 0), 5, 95, fc="#a07850")); a.annotate("", (308, 45), (332, 45), arrowprops=dict(arrowstyle="->", color=INK))
col(635); a.add_patch(R((622, 90), 68, 3, fc=G1)); a.add_patch(P([(636, 93), (676, 93), (684, 140), (628, 140)], fc="w", ec=G1, lw=1.5)); a.add_patch(P([(636, 94), (676, 94), (680, 118), (632, 118)], fc=G2)); a.plot([612, 612], [0, 90], color=INK, lw=1); a.text(606, 45, "height", rotation=90, ha="right", va="center")
a.add_patch(P([(870, 0), (985, 0), (950, 28), (915, 36), (893, 22)], fc=PW, ec="#b9a878")); a.add_patch(P([(1010, 0), (1050, 0), (1058, 47), (1002, 47)], fc="w", ec=G1, lw=1.5)); a.add_patch(P([(1010, 1), (1050, 1), (1054, 25), (1006, 25)], fc=G2))
a.plot([10, 1090], [0, 0], color=INK, lw=1); a.text(20, -38, "Do it 5 times, take the middle value. The same number of taps every time, and later the same in the tray.", fontsize=10)
f.subplots_adjust(0, 0, 1, 1); f.savefig(H + "/img/column.png", dpi=170); plt.close(f)
# ---- the pieces
N = [("plough_4", "plough 4\n25 mm wide"), ("plough_6", "plough 6 (two)\n17 mm wide"), ("plough_8", "plough 8 (two)\n13 mm wide"), ("screw", "screw\n50 mm deep"), ("mini_dart", "mini dart\n(belly up)"), ("wheel_stand", "wheel stand"), ("wheel", "wheel"), ("winch_stand", "winch stand"), ("crank", "crank and drum"), ("knob", "knob")]
f = plt.figure(figsize=(11, 3.9)); L = np.array([.35, -.6, .72])
for i, (n, t) in enumerate(N):
    m = trimesh.load(f"{H}/stl/{n}.stl"); m = m.subdivide_to_size(6) if n not in ("wheel", "crank", "knob", "screw") else m.subdivide_to_size(4); e, z = np.radians([24, -50]); m.update_faces(m.face_normals @ [np.cos(e) * np.cos(z), np.cos(e) * np.sin(z), np.sin(e)] > 0); a = f.add_subplot(2, 5, i + 1, projection="3d"); s = np.clip(.45 + .5 * (m.face_normals @ L), .15, 1)[:, None]; col3 = np.array([.16, .47, .84] if i < 5 else [.92, .41, .2]); fc = s * col3 + (1 - s) * col3 * .35 + s * .12
    a.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.clip(fc, 0, 1), edgecolors=np.clip(fc, 0, 1), linewidths=.2)); b = m.bounds; c = b.mean(0); r = (b[1] - b[0]).max() / 2 * .78; a.set_xlim(c[0] - r, c[0] + r); a.set_ylim(c[1] - r, c[1] + r); a.set_zlim(c[2] - r, c[2] + r); a.set_box_aspect((1, 1, 1)); a.view_init(24, -50); a.set_axis_off(); a.set_title(t, fontsize=10, y=.98)
f.subplots_adjust(0, 0, 1, .9, 0, .3); f.savefig(H + "/img/pieces.png", dpi=150)
