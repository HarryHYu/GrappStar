#!/usr/bin/env python3
"""Draws docs/safety/img/who_stands_where.png, the test place seen from above. Run: kedge/.venv/bin/python docs/safety/img/make_stand.py
All distances are calculated (docs/safety/HAZARD_ANALYSIS.md, part 5). Nothing has been fired yet."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
for p in ("/usr/share/fonts/truetype/liberation", "/System/Library/Fonts/Supplemental"):
    if os.path.isdir(p):
        for f in os.listdir(p):
            if f.startswith(("LiberationSans-", "Arial")) and f.endswith(".ttf") and "Narrow" not in f:
                fm.fontManager.addfont(os.path.join(p, f))
names = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = "Liberation Sans" if "Liberation Sans" in names else "Arial"
F = 9
fig = plt.figure(figsize=(174 / 25.4, 93 / 25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-8.1, 20.4); ax.set_ylim(-7.0, 5.6); ax.set_aspect("equal"); ax.axis("off")
T = lambda x, y, s, **k: ax.text(x, y, s, fontsize=k.pop("fs", F), ha=k.pop("ha", "center"), va=k.pop("va", "center"), **k)
# the free zone
ax.add_patch(Rectangle((0, -5), 20, 10, fill=False, lw=2.2, ec="k"))
ax.add_patch(Rectangle((-3, -5), 3, 10, fill=False, lw=1.2, ec="k", ls=(0, (5, 3))))
T(7.5, 4.3, "NOBODY IN HERE, from the first push or click until it is empty", weight="bold", fs=10)
# where it lands
for x, n in ((2, "1"), (4.35, "2"), (6, "3")):
    ax.plot([x], [0], marker="x", color="k", ms=8, mew=2); T(x, 0.95, n, weight="bold")
T(4.1, 1.85, "should land here with 1, 2 or 3 springs")
ax.add_patch(Rectangle((8.2, -1.2), 1.6, 2.4, fill=False, lw=1.2, ec="k", hatch="//")); T(10.05, 0, "box with blanket,\njust behind the place\nwhere it should land", ha="left")
# the launcher and the line of people
ax.add_patch(Rectangle((-0.8, -0.3), 0.8, 0.6, fc="0.75", ec="k", lw=1.4)); ax.annotate("", (1.45, 0), (0, 0), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="k"))
T(1.0, -0.8, "launcher", ha="left")
ax.add_patch(Circle((-0.75, 1.0), 0.3, fc="k")); T(0.35, 2.75, "by hand: one person at the\ncrank, on the left, low", ha="left"); ax.plot([-0.5, 0.3], [1.15, 2.5], color="k", lw=.8)
ax.add_patch(Circle((-4.3, 0.9), 0.3, fc="k")); T(-4.3, 1.6, "adult", weight="bold"); ax.plot([-4.1, -0.8], [0.75, 0.05], color="k", lw=1.2, ls=(0, (2, 2)))
T(-5.35, -0.55, "string to the\nyellow plug,\n3 m or more", fs=F)
for y in (-2.6, -3.4, -4.2): ax.add_patch(Circle((-4.3, y), 0.3, fill=False, lw=1.6, ec="k"))
T(-6.35, -3.4, "everybody else,\nand the one at\nthe computer")
T(-5.0, 4.0, "stand behind\nthis line", fs=F); ax.annotate("", (-3.05, 3.9), (-3.65, 3.9), arrowprops=dict(arrowstyle="-|>", lw=1, color="k"))
# the camera
ax.add_patch(Rectangle((3.0, -4.75), .5, .35, fc="k")); T(3.8, -4.55, "phone on a stand, nobody with it", ha="left")
# measures
def dim(x0, y0, x1, y1, s, **k):
    ax.annotate("", (x0, y0), (x1, y1), arrowprops=dict(arrowstyle="<|-|>", lw=1.1, color="k", shrinkA=0, shrinkB=0)); T((x0 + x1) / 2 + k.pop("dx", 0), (y0 + y1) / 2 + k.pop("dy", 0), s, weight="bold", backgroundcolor="w", fs=10, **k)
dim(0, -5.7, 20, -5.7, "20 m   (15 m only in front of a solid end, 2 m high)")
dim(-3, -5.7, 0, -5.7, "3 m")
dim(19.2, 0, 19.2, 3.9, "5 m"); dim(19.2, -5, 19.2, 0, "5 m"); ax.plot([1.5, 8.2], [0, 0], color="k", lw=.7, ls=(0, (6, 4)), zorder=0)
T(6.0, -6.6, "seen from above, all distances calculated", fs=8)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "who_stands_where.png")
fig.savefig(out, dpi=300); print(out)
