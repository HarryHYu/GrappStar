"""img/bucket.png: planter from the side and from above, and how to stand. The pieces are the real print files.   python picture.py"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/../../anchor_tests/strip", H + "/../../anchor_tests"]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Circle, Polygon, Ellipse
from make_strip import K, D, M, L, W, line, box, arrow, say, real, scale
f, A = plt.subplots(1, 3, figsize=(15, 5), dpi=130, gridspec_kw=dict(width_ratios=[1.25, 1, .95]))
a = A[0]; k = 2.0; s = lambda cm: cm * k; x0, x1 = 12, 12 + s(37); g = 48                                            # 1 cm = 2 units; soil level g
a.add_patch(Polygon([(x0 - 1.5, g + s(3)), (x0 + 4, 6), (x1 - 4, 6), (x1 + 1.5, g + s(3)), (x1, g + s(3)), (x1 - 5.5, 7.5), (x0 + 5.5, 7.5), (x0, g + s(3))], fc=D, ec=K, zorder=3))
a.add_patch(Polygon([(x0 + .5, g), (x0 + 5.4, 7.5), (x1 - 5.4, 7.5), (x1 - .5, g)], fc=L, ec="none", zorder=0)); line(a, [x0 + .5, x1 - .5], [g, g], 1.6, z=2)
for i, d in enumerate((4, 8, 12)): line(a, [x0 + 1.5 + i, x1 - 1.5 - i], [g - s(d)] * 2, 1, D, z=1, ls=(0, (5, 3)))
[say(a, x1 - 9, g - s(2 + 4 * i), str(3 - i), 12, b=True) for i in range(3)]; say(a, (x0 + x1) / 2, 13, "bottom, stays in, 5 cm or more", 13)
for n, x in (("thick_stick", x0 + s(8.5)), ("long_screw", x0 + s(18.5)), ("middle_stick", x0 + s(28.5))): real(a, n, x, g + 2.15 * k, .1 * k)
arrow(a, (4, g), (4, g - s(8)), 1.2, st="<|-|>"); say(a, 3, g - s(4), "8 cm", 13, "right", True); arrow(a, (x1 + 5, g), (x1 + 5, g - s(12)), 1.2, st="<|-|>"); say(a, x1 + 6.5, g - s(6), "3 layers\n12 cm", 13, "left", True); say(a, (x0 + x1) / 2, 66, "from the side", 13, b=True); a.set_xlim(-8, 104); a.set_ylim(2, 70)
a = A[1]; a.add_patch(Circle((0, 0), 18.5, fc=L, ec=K, lw=3)); P = [(10 * np.cos(t), 10 * np.sin(t)) for t in np.radians((90, 210, 330))]; [a.add_patch(Circle(p, r / 2, fc=M, ec=K, zorder=4)) for p, r in zip(P, (2.2,) * 3)]
for p, n in zip(P, "123"): say(a, p[0] + (3 if n == "1" else 0), p[1] + (0 if n == "1" else -3.3), n, 17, b=True)
arrow(a, (P[1][0], P[1][1]), (P[2][0], P[2][1]), 1.2, st="<|-|>"); say(a, 0, P[1][1] + 1.7, "17 cm", 14, b=True); arrow(a, (P[0][0], P[0][1]), (0, 18.3), 1.2, st="<|-|>"); say(a, -1, 14.6, "8 cm or\nmore from\nthe middle", 11, "right"); arrow(a, (-18.5, -21), (18.5, -21), 1.2, st="<|-|>"); say(a, 0, -23.3, "36 to 40 cm", 14, b=True); say(a, 0, 21.5, "from above: places 1, 2, 3", 13, b=True); a.set_xlim(-22, 22); a.set_ylim(-26, 24)
a = A[2]; a.add_patch(Polygon([(8, 14), (10, 0), (28, 0), (30, 14)], fc=M, ec=K, lw=1.2, zorder=2)); line(a, [19, 19], [14, 25], 1.4); box(a, 15.5, 25, 7, 11, D, K, 1, 5, 1); box(a, 16.6, 28, 4.8, 4, W, K, .6, 6); a.add_patch(Circle((19, 38), 1.7, fc="none", ec=K, lw=2.4, zorder=5)); line(a, [19, 40], [39, 47], 6); line(a, [19, 40], [39, 47], 4, W, 4)
for q in (-1, 1): line(a, [41 + q * 1.6, 41 + q * 3], [28, 0], 8); line(a, [41 + q * 1.6, 41 + q * 3], [28, 0], 6, W, 4)
a.add_patch(Ellipse((41, 38), 10, 24, fc=W, ec=K, lw=1.2, zorder=5)); a.add_patch(Circle((42, 55), 5, fc=W, ec=K, lw=1.2, zorder=5)); box(a, 37.2, 55, 5, 2.6, D, K, .6, 6); arrow(a, (9, 24), (9, 40), 3, s=20); say(a, 9, 44, "straight\nup", 12, b=True); line(a, [19, 19], [44, 60], 1, D, ls=(0, (3, 3))); say(a, 19, 63.5, "no face\nover here", 11.5, b=True); say(a, 28, -4, "stop at 5 kg", 12, b=True); line(a, [0, 52], [0, 0], 1.4); a.set_xlim(0, 53); a.set_ylim(-7, 68)
for a in A: a.set_aspect("equal"); a.axis("off")
f.tight_layout(w_pad=1); f.savefig(H + "/../img/bucket.png"); plt.close(f)
