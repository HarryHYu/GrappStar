"""The picture of FIRST_HOUR.md.  python first_hour_picture.py"""
import os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
f, a = plt.subplots(figsize=(11, 6), dpi=110); a.set_aspect("equal"); a.axis("off")
a.fill([-8, 62, 62, -8], [-1.2, -1.2, 0, 0], color="#d8ded8"); a.plot([0, 37.5], [3, 22], color="#b08d57", lw=9, solid_capstyle="butt")                       # table, strip
for k in range(3): a.add_patch(plt.Rectangle((26, k*4.6), 9, 4.3, fc="#cbd5dd", ec="#8fa3b5"))
a.add_patch(plt.Rectangle((44, 0), 8, 5, fc="#cbd5dd", ec="#8fa3b5")); a.plot([44, 44, 51, 51], [8.2, 5.4, 5.4, 6.4], color="#3b7dc4", lw=4)              # box and tray
u = np.array([37.5, 19])/np.hypot(37.5, 19); n = np.array([-u[1], u[0]]); p = lambda s, h: np.array([0, 3])+u*s+n*h
a.add_patch(plt.Polygon([p(11, .8), p(16, .8), p(16, 4.3), p(11, 4.3)], fc="#f0b060", ec="#8a5a10")); a.plot(*zip(p(4.5, .8), p(4.5, 6)), color="#c8372d", lw=5); a.plot(*p(31.5, -1.2), "o", color="#222", ms=15)
a.add_patch(plt.matplotlib.patches.Ellipse(p(20, 3.2), 7, 4.4, angle=27, fc="#6b8e4e", ec="#41592d"))
a.plot(*zip(p(25, 1.2), p(20.5, 8.6), p(18.5, 5)), color="#e6b800", lw=3); a.plot(*zip(p(16, .9), p(26, .9)), color="#7a5a2a", lw=3); L = [p(17, 3.2), p(20.4, 8.9), p(42.6, 1.2), (43, 12), (45.5, 6), (49.8, 6.2), (45.6, 6.7), (49.6, 7), (46, 7.4), (49, 7.7)]; a.plot(*zip(*L), color="#d11a8a", lw=2.2)
a.annotate("", (37, 31), (28, 26.5), arrowprops=dict(arrowstyle="->", lw=3, color="#41592d")); a.text(25, 32, "throw underarm, 2 m", fontsize=13, ha="center", color="#41592d")
def lab(t, q, at): a.annotate(t, q, at, fontsize=12.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#333"), bbox=dict(fc="white", ec="#888", pad=3))
lab("sock with 90 g of coins,\nline comes out at its rear end", p(19, 4.5), (6, 27)); lab("two straws,\nline over the peak", p(24, 2.8), (33, -5)); lab("two pencils\n(the hooks)", p(4.5, 5), (-5, 16)); lab("block or matchboxes, 3.5 cm\n(the pusher)", p(12.5, 2.5), (8, -5)); lab("cardboard strip,\n42 cm long, 5 cm wide", p(24, -.3), (20, 4.6))
lab("bottle cap on each side\n(the soft rings)", p(31.5, -1.2), (50, 28)); lab("printed tray, line loose in it", (51, 7), (56, 14)); lab("front end 19 cm higher", p(41, 0), (54, 21)); lab("line fixed under the tray", (47, 5), (54, -5))
a.set_xlim(-12, 66); a.set_ylim(-8, 34); f.savefig(os.path.dirname(os.path.abspath(__file__))+"/img/first_hour.png", bbox_inches="tight")
