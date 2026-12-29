"""map.csv -> map.png. Big: the best of the five anchors in every box, its size written small. Below: each anchor alone. Needs matplotlib."""
import csv, os, sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np; from matplotlib.colors import LinearSegmentedColormap
H = os.path.dirname(os.path.abspath(__file__)); R = list(csv.DictReader(open(H+"/map.csv"))); KG = sorted({int(r["kg"]) for r in R}); S = sorted({int(r["anchor_N"]) for r in R}); BLIND = ("moist sand", "garden soil", "mud"); GR = list(dict.fromkeys(r["ground"] for r in R))
V = np.array([[[float(next(r["only_because_of_anchor"] for r in R if r["ground"] == g and int(r["kg"]) == k and int(r["anchor_N"]) == s)) for k in KG] for g in GR] for s in S])
C = LinearSegmentedColormap.from_list("one blue", ["#f3f2ee", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]); TOP = 60; INK, SOFT = "#0b0b0b", "#52514e"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 13, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
f = plt.figure(figsize=(12.5, 9.6), facecolor="#fcfcfb"); a = f.add_axes([.125, .40, .86, .455]); best = V.max(0); arg = V.argmax(0)
def tiles(a, Z, gap):
    m = a.imshow(Z, cmap=C, vmin=0, vmax=TOP, aspect="auto"); a.set_xticks(np.arange(-.5, len(KG)), minor=True); a.set_yticks(np.arange(-.5, len(GR)), minor=True); a.grid(which="minor", color="#fcfcfb", lw=gap); a.tick_params(which="both", length=0); [q.set_visible(False) for q in a.spines.values()]; return m
m = tiles(a, best, 3); a.set_xticks(range(len(KG)), KG, fontsize=15); a.set_yticks(range(len(GR)), [g+(' *' if g in BLIND else '') for g in GR], fontsize=15); a.set_xlabel("weight of the rover, kg", fontsize=14)
for i in range(len(GR)):
    for j in range(len(KG)): c = "white" if best[i, j] > 36 else INK; a.text(j, i-.09, f"{best[i, j]:.0f}", ha="center", va="center", fontsize=20, fontweight="bold", color=c); a.text(j, i+.29, f"{S[arg[i, j]]} N", ha="center", va="center", fontsize=11, color=c)
f.text(.012, .962, "Where an anchor and a winch help", fontsize=23, fontweight="bold"); f.text(.012, .926, "Of 100 stuck rovers: so many come out only because of the anchor. Small: which of the five anchors does it best.", fontsize=14.5, color=SOFT)
f.text(.012, .893, "Calculated from guesses, not tested. "+(sys.argv[1] if len(sys.argv) > 1 else ""), fontsize=14.5, color=SOFT)
for n, s in enumerate(S):
    b = f.add_axes([.125+n*.1745, .10, .162, .19]); tiles(b, V[n], 1.2); b.set_title(f"anchor holds {s} N", fontsize=13, loc="left", pad=5); b.set_xticks([KG.index(k) for k in (2, 5, 10, 20, 60)], [2, 5, 10, 20, 60], fontsize=11); b.set_yticks(range(len(GR)), GR if n == 0 else [""]*len(GR), fontsize=11.5)
    i, j = np.unravel_index(V[n].argmax(), V[n].shape); b.text(j, i, f"{V[n][i, j]:.0f}", ha="center", va="center", fontsize=11, fontweight="bold", color="white" if V[n][i, j] > 30 else INK)
f.text(.012, .036, "* Nearly blind: almost nothing was measured there that fits a small stuck rover.  N = what the anchor holds in THAT ground, not the same piece of metal.", fontsize=11.5, color=SOFT)
f.text(.012, .012, "Below: each anchor alone, same colours, the number marks its best box. 10 N is about 1 kg on a luggage scale. The whole set may weigh a third of the rover.", fontsize=11.5, color=SOFT)
f.savefig(H+"/map.png", dpi=110, facecolor=f.get_facecolor()); print(os.path.getsize(H+"/map.png")//1000, "kB")
