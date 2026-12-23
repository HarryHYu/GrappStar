"""The sketch of NAIL_TEST.md"""
import os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as B, FancyBboxPatch as F
f, a = plt.subplots(figsize=(7.4, 3.6), dpi=160); a.add_patch(B((-60, -115), 130, 115, color="#d9c4a3")); a.plot([-60, 70], [0, 0], color="#7a5c33", lw=2)
a.add_patch(B((-3, -60), 6, 134, color="#7d8791")); a.fill([-3, 3, 0], [-60, -60, -68], color="#7d8791"); a.add_patch(B((-32, 66), 64, 14, color="#b98a4e")); a.add_patch(F((-28, 81), 56, 9, boxstyle="round,pad=1", color="#3a3f46")); a.text(0, 85.5, "1.10 kg", color="white", ha="center", va="center", fontsize=9)
a.annotate("", (0, 94), (0, 122), arrowprops=dict(arrowstyle="-|>", lw=3, color="#c0392b"))
for y in (-38, -8, 32): a.plot([-3.6, 3.6], [y, y], color="#c0392b", lw=2.5)
def l(t, p, y): a.annotate(t, p, (84, y), va="center", fontsize=12, arrowprops=dict(arrowstyle="-", color="#52514e", lw=.9))
l("press slowly, 1 to 2 cm a second", (3, 112), 116); l("kitchen scale, you read it from above", (30, 86), 92); l("board with a hole half way through", (32, 72), 68); l("steel rod, flat or blunt end, rings\nat 30, 60 and 100 mm", (4, 32), 34); l("read each time a ring\nreaches the ground", (4, -8), -8)
a.set_xlim(-64, 270); a.set_ylim(-116, 128); a.set_aspect("equal"); a.axis("off"); f.tight_layout(pad=.2); f.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nail_test.png"))
