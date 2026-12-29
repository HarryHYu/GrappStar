import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, glob, os, csv
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
def T(n, k=5): r = np.genfromtxt(f"cyc/{n}.csv", delimiter=",", names=True); return r["way_mm"][k:-k], np.convolve(r["rope_N"], np.ones(2*k+1)/(2*k+1), "valid")
f, ax = plt.subplots(1, 3, figsize=(12, 4.1), dpi=90, layout="constrained")
for a, h, t in ((ax[0], "heal", "Same spot, broken soil sticks again"), (ax[1], "noheal", "Same spot, broken soil stays loose")):
    for s in (1, 2, 3):
        for c, col, l in ((1, "#999", "first pull, stopped"), (2, "#d1495b", "after drilling in again")): x, y = T(f"moist_same_{h}_s{s}_{c}"); a.plot(x, y, c=col, lw=1.8, label=l if s == 1 else None)
    a.set(title=t, ylabel="pull in the rope (N)" if h == "heal" else ""); a.legend(frameon=False, fontsize=9, loc="lower right")
x, y = T("moist_move50_noheal_s1_1"); ax[2].plot(x, y, c="#999", lw=1.8, label="first pull, stopped")
for m, col in ((50, "#7fb2e5"), (100, "#3d87c9"), (150, "#1d3f66")): x, y = T(f"moist_move{m}_noheal_s1_2"); ax[2].plot(x, y, c=col, lw=1.8, label=f"moved {m // 10} cm")
ax[2].set(title="Moved, broken soil stays loose"); ax[2].legend(frameon=False, fontsize=9, loc="lower right")
for a in ax: a.set(ylim=(0, 48), xlim=(0, 22), xlabel="way of the rope (mm)")
f.suptitle("Moist soil, 50° drills, before and after drilling in again, simulated"); f.savefig("after.png")
from PIL import Image; Image.open("after.png").convert("RGB").quantize(128).save("after.png", optimize=True)
N = sorted(os.path.basename(p)[:-4] for p in glob.glob("cyc/*.csv")); w = np.arange(.5, 21.6, .5); C = [np.round(np.interp(w, *T(n), left=np.nan, right=np.nan), 2) for n in N]
with open("after_curves.csv", "w", newline="") as g: q = csv.writer(g); q.writerow(["way_mm (SIMULATED rope pull in N, mean over 1 mm). _1 first pull, _2 second pull"] + N); q.writerows([[v] + [c[i] for c in C] for i, v in enumerate(w)])
