"""Figure 1 of the paper: the two pins and one strip, drawn from design.py. Writes ../paper/fig_setup.pdf"""
import os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle, Polygon
from design import *
from draw import plan
B, O, I, I2 = "#257de0", "#f47230", "#191919", "#666666"; plt.rcParams.update({"font.size": 7.5, "pdf.fonttype": 42})
f, (a, b) = plt.subplots(1, 2, figsize=(7, 2.35), width_ratios=(1, 1.55)); w, L = 24, 100; rc = CORE[w] / 2
a.add_patch(Rectangle((-70, -135), 260, 135, color="#efe9e1", lw=0)); a.plot([-70, 190], [0, 0], color=I2, lw=1)
for x0, c, n in ((-15, B, "peg"), (100, O, "screw")):
    z = np.linspace(0, L, 900); k = np.minimum(1, z / (.9 * w)); r = np.full(900, w / 2)
    if n == "screw": s = lambda p: rc + (w / 2 - rc) * np.clip((.21 - abs(((z / PITCH[w] + p) % 1) - .5)) / .11, 0, 1)
    l, q = (r, r) if n == "peg" else (s(0), s(.5)); a.add_patch(Polygon(np.r_[np.c_[x0 - l * k, z - L], np.c_[x0 + q * k, z - L][::-1]], color=c, lw=0))
    a.add_patch(Rectangle((x0 - NECK_D / 2, 0), NECK_D, NECK, color=c, lw=0)); a.add_patch(Rectangle((x0 - HEX / 2, NECK), HEX, HEX_L, color=c, lw=0)); a.annotate("", (x0 + 52, CORD), (x0 + 5, CORD), arrowprops=dict(arrowstyle="-|>", color=I, lw=1.2)); a.text(x0, 40, n, ha="center", color=I, fontsize=8.5)
a.text(39, 11, "pull", ha="center", color=I); a.annotate("", (-27, -118), (-3, -118), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); a.text(-15, -131, "same outside width", ha="center", color=I2); a.annotate("", (55, 0), (55, -L), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); a.text(58, -55, "same\ndepth", color=I2)
a.annotate("", (88, -118), (112, -118), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); a.set_xlim(-70, 190); a.set_ylim(-137, 54); a.set_aspect("equal"); a.axis("off")
P = [p for p in plan([1, 2, 3, 4, 5, 6]) if p["strip"] == 1]
for i, h in enumerate(("west", "east")):
    q = [p for p in P if p["half"] == h]; d = q[0]["state"] == "dug"; X = i * 2.5; b.add_patch(Rectangle((X, 0), 2.4, .8, facecolor="#d9c8b4" if d else "#dfe8d8", lw=0)); b.text(X + 1.2, .87, "dug over" if d else "left alone", ha="center", color=I, fontsize=8.5)
    for n in range(12):
        x, y = X + .2 + .4 * (n % 6), .6 - .4 * (n // 6); p = [p for p in q if p["spot"] == n + 1]
        if not p: b.scatter(x, y, s=34, facecolor="none", edgecolor=I2, lw=.8); continue
        p = p[0]; b.scatter(x, y, s=15 + 45 * (p["width_mm"] == 24), marker="o" if p["shape"] == "peg" else "^", color=B if p["shape"] == "peg" else O, lw=0); b.text(x, y - .19, f"{p['depth_mm']}" + ("up" if p["direction"] == "up" else ""), fontsize=6, color=I2, ha="center")
b.annotate("", (0, -.1), (2.4, -.1), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); b.text(1.2, -.27, "2.4 m", ha="center", color=I2); b.annotate("", (2.7, -.1), (3.1, -.1), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); b.text(2.9, -.27, "0.4 m", ha="center", color=I2)
for x, m, c, t in ((0.1, "o", B, "peg"), (.85, "^", O, "screw")): b.scatter(x, -.55, s=40, marker=m, color=c, lw=0); b.text(x + .12, -.6, t, color=I)
b.scatter(1.7, -.55, s=34, facecolor="none", edgecolor=I2, lw=.8); b.text(1.82, -.6, "spare. Big: 24 mm, small: 16 mm. Number: depth", color=I2)
b.set_xlim(-.05, 5.0); b.set_ylim(-.75, 1.1); b.set_aspect("equal"); b.axis("off"); f.subplots_adjust(left=0, right=1, top=1, bottom=0, wspace=.03)
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paper"); os.makedirs(o, exist_ok=True); f.savefig(os.path.join(o, "fig_setup.pdf"))
