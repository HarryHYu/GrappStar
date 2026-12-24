"""validate.txt -> validate.png: calculated force divided by measured force"""
import re, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = []; 
for l in open("validate.txt"):
    if l[0] == "#": S.append((l[2:].strip(), {})); continue
    n = [float(x) for x in re.findall(r"[-+]?\d+\.\d+", l)]
    if "down:" in l and "nose" not in l: S[-1][1]["pushed\nstraight down"] = n[0] / n[2]
    else:
        k = "upright" if "upright" in l else "nose up 30°" if "up:" in l.split("drag 30 nose ")[-1][:4] else "nose down 30°"; S[-1][1][f"dragged {k},\nforce back"] = n[1] / n[3]
        if k != "upright": S[-1][1][f"dragged {k},\nforce up or down"] = n[0] / n[2]
K = list(S[0][1]); fig, ax = plt.subplots(figsize=(10, 4.8)); ax.axhspan(.7, 1.3, color="#d9ead3", zorder=0); ax.axhline(1, color=".3", lw=1)
for (n, d), c, m, o in zip(S, ("#1f5fa8", "#d97706", "#7c3aed", "#888888"), "osD^", (-.18, -.06, .06, .18)): q = [(i + o, d[k]) for i, k in enumerate(K) if k in d]; ax.plot(*zip(*q), m, color=c, ms=9, label=n[0].upper() + n[1:])
ax.set_xticks(range(len(K)), K, fontsize=9); ax.set_ylim(0, 3); ax.set_ylabel("calculated / measured"); ax.set_xlim(-.5, len(K) - .5); ax.text(len(K) - .55, .73, "green: within 30 %", ha="right", fontsize=9); ax.legend(fontsize=8.5, loc="upper right"); ax.set_title("Plate in 3.2 mm glass balls: no friction value gets pushing and dragging right together", loc="left", fontsize=11); fig.tight_layout(); fig.savefig("validate.png", dpi=110)
