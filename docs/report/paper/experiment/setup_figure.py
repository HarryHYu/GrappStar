"""Figure 1 of the paper: three pins and one strip, drawn from design.py. Writes ../paper/fig_setup.pdf"""
import os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle, Polygon
from design import *
from draw import plan
B, O, I, I2 = "#257de0", "#f47230", "#191919", "#222222"; plt.rcParams.update({"font.size": 8.6, "pdf.fonttype": 42})
f, (a, b) = plt.subplots(1, 2, figsize=(7, 2.3), width_ratios=(1.12, 1)); w, L = 24, DEPTH; rc = CORE[w] / 2
a.add_patch(Rectangle((-60, -112), 300, 112, color="#efe9e1", lw=0)); a.plot([-60, 240], [0, 0], color=I2, lw=1)
for x0, c, n, W in ((-20, "white", "thin peg", CORE[w]), (80, O, "screw", w), (180, B, "full peg", w)):
    z = np.linspace(0, L, 900); k = np.minimum(1, z / (.9 * W)); r = np.full(900, W / 2); e = B if n == "thin peg" else c
    if n == "screw": s = lambda p: rc + (w / 2 - rc) * np.clip((.21 - abs(((z / PITCH[w] + p) % 1) - .5)) / .11, 0, 1)
    l, q = (s(0), s(.5)) if n == "screw" else (r, r); a.add_patch(Polygon(np.r_[np.c_[x0 - l * k, z - L], np.c_[x0 + q * k, z - L][::-1]], facecolor=c, edgecolor=e, lw=1))
    a.add_patch(Rectangle((x0 - NECK_D / 2, 0), NECK_D, NECK, facecolor=c, edgecolor=e, lw=1)); a.add_patch(Rectangle((x0 - HEX / 2, NECK), HEX, HEX_L, facecolor=c, edgecolor=e, lw=1)); a.annotate("", (x0 + 42, CORD), (x0 + 6, CORD), arrowprops=dict(arrowstyle="-|>", color=I, lw=1.2)); a.text(x0, 40, n, ha="center", color=I, fontsize=8.5)
for x, d in ((-CORE[w] / 2 - 20, 0), (CORE[w] / 2 - 20, 0), (80 - rc, 0), (80 + rc, 0)): a.plot([x, x], [-L - 12, -20], color=I2, lw=.6, ls=(0, (3, 2)))
a.text(30, -L - 24, "same thickness", ha="center", color=I2); a.annotate("", (-20 + rc, -L - 9), (80 - rc, -L - 9), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8))
a.text(130, -L + 26, "same outside\nwidth", ha="center", va="center", color=I2); a.annotate("", (80 + w / 2 + 1, -L + 42), (180 - w / 2 - 1, -L + 42), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); a.text(30, 11, "pull", ha="center", color=I); a.annotate("", (212, 0), (212, -L), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); a.text(216, -40, f"{L}\nmm", va="center", color=I2)
a.set_xlim(-60, 240); a.set_ylim(-114, 54); a.set_aspect("equal"); a.axis("off")
P = [p for p in plan([1, 2, 3, 4, 5, 6]) if p["strip"] == 1]; N = SPOTS[0]; S = {12: 14, 16: 28, 24: 62}; K = dict(peg=("o", B), screw=("^", O))
for i, h in enumerate(("west", "east")):
    q = [p for p in P if p["half"] == h]; d = q[0]["state"] == "dug"; X = i * 1.7; b.add_patch(Rectangle((X, 0), 1.6, .8, facecolor="#d9c8b4" if d else "#f1f5ee", hatch="///" if d else None, edgecolor="#b49c80", lw=0)); b.text(X + .8, .86, "dug over" if d else "left alone", ha="center", color=I, fontsize=8.5)
    for n in range(8):
        x, y = X + .2 + .4 * (n % N), .64 - .37 * (n // N); p = [p for p in q if p["spot"] == n + 1]
        if not p: b.text(x, y, "x", ha="center", va="center", color=I2); continue
        p = p[0]; m, c = K[p["shape"]]; b.scatter(x, y, s=S[p["width_mm"]], marker=m, color=c, lw=0); b.text(x, y - .185, f"{p['width_mm']}" + (" up" if p["direction"] == "up" else ""), fontsize=8, color=I2, ha="center")
b.annotate("", (0, -.09), (1.6, -.09), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); b.text(.8, -.25, "1.6 m", ha="center", color=I2); b.annotate("", (1.9, -.09), (2.3, -.09), arrowprops=dict(arrowstyle="<->", color=I2, lw=.8)); b.text(2.1, -.25, "0.4 m", ha="center", color=I2)
for x, n in ((.06, "peg"), (.62, "screw")): b.scatter(x, -.43, s=38, marker=K[n][0], color=K[n][1], lw=0); b.text(x + .09, -.475, n, color=I)
b.text(1.32, -.475, "Number: outside width. x: spare", color=I2)
b.set_xlim(-.05, 3.35); b.set_ylim(-.6, 1.05); b.set_aspect("equal"); b.axis("off"); f.subplots_adjust(left=0, right=1, top=1, bottom=0, wspace=.03)
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paper"); os.makedirs(o, exist_ok=True); f.savefig(os.path.join(o, "fig_setup.pdf"))
