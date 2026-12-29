"""fig4: today's print file and the new one, cut along the axis. python section.py today_left.stl new_left.stl"""
import sys, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(2, 1, figsize=(11, 5))
for ax, fn, lab in zip(axs, sys.argv[1:3], ("today's drill (print file)", "P3: 18 mm wide, pitch 20 mm (new, never printed)")):
    d = open(fn, "rb").read(); n = int(np.frombuffer(d[80:84], "<u4")[0]); T = np.frombuffer(d[84:84 + 50 * n], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])["v"].astype(float)
    V = T.reshape(-1, 3); c = (V.min(0) + V.max(0)) / 2
    for tri in T - [c[0], c[1], 0]:
        s = tri[:, 1] + 1e-7; pts = [tri[a] + s[a] / (s[a] - s[b]) * (tri[b] - tri[a]) for a, b in ((0, 1), (1, 2), (2, 0)) if (s[a] > 0) != (s[b] > 0)]
        if len(pts) == 2: ax.plot([pts[0][2], pts[1][2]], [pts[0][0], pts[1][0]], "k", lw=0.7)
    ax.set_aspect("equal"); ax.grid(alpha=0.3); ax.set_xticks(range(0, 97, 4)); ax.tick_params(labelsize=7); ax.set_title(lab + ", cut along the axis, mm (motor end left, point right)", fontsize=9)
plt.tight_layout(); plt.savefig(os.path.dirname(os.path.abspath(__file__)) + "/fig4_section.png", dpi=100)
