"""Picture of the four ends, from the finished files."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "anchor_tests"))
from pictures import draw, plt, DOWN, BLUE, GREEN, GOLD; import trimesh, numpy as np
fig, ax = plt.subplots(figsize=(8, 4.2)); GREY = np.array([150, 150, 150]) / 255
for i, (n, t, c) in enumerate((("today", "TODAY\nthe end we have", GREY), ("thin", "THIN\nthin core, the thread\ngrows slowly", BLUE), ("lips", "LIPS\ntwo cutting edges", GREEN), ("wire", "WIRE\nhole for a 1 mm\nsteel wire", GOLD))):
    m = trimesh.load(f"{HERE}/stl/{n}_knob.stl"); m = trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 1.5), process=False); draw(ax, m, c, -60, 12, (45 * i, 0), DOWN); ax.text(45 * i, 8, t, ha="center", va="bottom", fontsize=11)
ax.set_xlim(-24, 160); ax.set_ylim(-90, 30); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(HERE + "/ends.png", dpi=170, bbox_inches="tight", pad_inches=.03)
