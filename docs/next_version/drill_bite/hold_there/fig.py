"""Picture of HOLD_THERE.md from hold.json. Run: python fig.py"""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(H + "/hold.json")); D = (10, 20, 30, 50, 60); INK, SOFT, A, B, C = "#191919", "#666666", "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False})
f, X = plt.subplots(1, 4, figsize=(13.6, 5.9)); f.subplots_adjust(left=.055, right=.985, top=.74, bottom=.25, wspace=.22)
for a, (g, n, top) in zip(X, (("settled loam", "Settled garden soil", 80), ("dug bed", "Dug bed", 40), ("damp sand", "Damp sand", 40), ("dry sand", "Dry sand", 40))):
    v = [np.array(J[f"{g}|dart|{s}"]) for s in (0, 1)]; a.grid(axis="y", color="#eeeeee"); a.set_axisbelow(True); a.tick_params(length=0); a.set_xlim(0, 64); a.set_ylim(0, top); a.set_xticks([10, 20, 30, 50])
    for q, c in zip(v, (A, B)): a.fill_between(D, q[:, 0], q[:, 2], color=c, alpha=.11, lw=0)
    for q, c in zip(v, (A, B)): a.plot(D, q[:, 1], color=c, lw=2)
    p = np.array(J[f"{g}|steel peg 10 mm|0"]); a.plot(D, p[:, 1], color=C, lw=2)
    r = [J[f"{g}|reached|{s}"] for s in (0, 1)]
    for q, c in zip(r, (A, B)): a.plot(q[0][1], q[1][1], "o", ms=10, color=c, mec="white", mew=1.6, zorder=5, clip_on=False)
    a.set_title(n, fontsize=11.5, fontweight="bold", loc="left", pad=36); a.text(0, 1.02, "stops at %.0f / %.0f mm\nholds %.0f / %.0f N there" % (r[0][0][1], r[1][0][1], r[0][1][1], r[1][1][1]), transform=a.transAxes, fontsize=9.5, va="bottom"); a.set_xlabel("depth along the drill, mm")
X[0].set_ylabel("level pull it holds, N")
f.text(.055, .94, "The dart holds little, because it stops early", fontsize=16, fontweight="bold"); f.text(.055, .89, "Calculated, never pulled. The top 0 to 2 cm count as loose (guessed). The scale of the first picture is twice as high.", fontsize=10.5, color=SOFT)
f.legend(handles=[Line2D([], [], color=A, lw=3, label="today's dart, 255 g, first sum"), Line2D([], [], color=B, lw=3, label="today's dart, second sum"), Line2D([], [], color=C, lw=3, label="one steel peg, 10 mm thick, at the same depth"), Line2D([], [], color=SOFT, marker="o", ls="", ms=9, label="where the dart really stops (middle)")], loc="lower left", bbox_to_anchor=(.045, .0), ncol=2, frameon=False)
f.text(.985, .045, "Bands: 8 of 10 soils", ha="right", fontsize=9.5, color=SOFT); f.savefig(H + "/hold_there.png", dpi=170)
