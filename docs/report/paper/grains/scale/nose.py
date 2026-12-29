"""nose.csv, fig5 (soil: free, held) and fig6 (what each single change does). Simulated."""
import json, glob, csv, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import EllipseCollection
R = {f[:-5]: json.load(open(f)) for f in sorted(glob.glob("[ds]_*.json"))}
N = dict(long="body 80 mm longer behind", low20="rope tied 20 mm lower", low10="rope tied 10 mm lower", foot="flat foot 60 x 60 mm under the tail", nose="100 g more at the nose", up15="rope 15 degrees up (not 6)", up0="rope level (not 6 degrees up)", base="today's dart", baseX="today's dart, second box", mid="rope tied at the middle", mid10="middle, 10 mm lower", mid20="middle, 20 mm lower", piv="rope tied at the drill pivots", piv10="pivots, 10 mm lower", piv20="pivots, 20 mm lower", held="held straight by force")
with open("nose.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["change", "soil", "best_pull_N", "at_way_mm", "late_pull_N", "nose_up_deg_after_10_mm", "middle_risen_mm_after_10_mm", "rope_back_of_entry_mm", "rope_height_mm", "rope_angle_deg", "tail_back_of_entry_mm", "way_mm", "stick_k_Pa", "grain_mm", "friction", "rolling"])
    for k, o in R.items(): w.writerow([N[k[2:]], "dry" if k[0] == "d" else "garden soil", round(o["peak_N"], 2), round(o["peak_way_mm"], 1), round(o["late_N"], 2), *([round(o["tilt"][2], 1), round(o["rise"][2], 1)] if "tilt" in o else ["", ""]), o["ropex"], o["ropez"], o["up"], o["tail"], o["way"], round(np.pi * o["gamma"] / o["d"] * 1000), o["d"], o["mu"], o["roll"]])
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
f, ax = plt.subplots(1, 2, figsize=(9, 3.7), sharey=True, layout="constrained")
for a, k, t in zip(ax, ("s_base", "s_held"), ("Free: the nose lifts", "Held straight")):
    z = np.load(k + "_end.npz"); x, r, ty = z["x"] * 1000, z["r"] * 1000, z["t"]; m = np.linalg.norm(z["x"] - z["x0"], axis=1) * 1000; g = (ty == 1) & (abs(x[:, 1] - 23) < 4); b = ty == 2
    e = EllipseCollection(2 * r[g], 2 * r[g], 0, units="x", offsets=x[g][:, [0, 2]], transOffset=a.transData, array=m[g], cmap="YlOrBr", lw=.2, ec="#7a6a50"); e.set_clim(0, 14); a.add_collection(e); a.add_collection(EllipseCollection(2 * r[b], 2 * r[b], 0, units="x", offsets=x[b][:, [0, 2]], transOffset=a.transData, fc="#2a6f97", lw=0))
    a.set(xlim=(-55, 140), ylim=(-75, 50), aspect="equal", xlabel="mm", title=f"{t}: best pull {int(R[k]['peak_N'])} N")
ax[0].set_ylabel("mm"); f.colorbar(e, ax=ax, shrink=.8, label="soil moved (mm)"); f.suptitle("Garden soil after 14 mm of pull to the right, cut through one drill (simulated)", fontsize=11); f.savefig("fig5_nose_free_held.png", dpi=92)
f, a = plt.subplots(figsize=(7.4, 4.4)); K = [k for k in ("piv", "mid", "up0", "base", "up15", "nose", "foot", "low10", "long", "low20", "held")]
for i, k in enumerate(K): v = R["s_" + k]["peak_N"]; a.barh(i, v, color="#999" if k == "base" else "#444" if k == "held" else "#d1793a"); a.text(v + 1, i, f"{int(v)}", va="center")
a.axvspan(36, 44, color="#2a6f97", alpha=.15, lw=0); a.set_yticks(range(len(K)), [N[k] for k in K]); a.set(xlabel="best pull (N), garden soil, simulated", title="One change at a time (blue: spread of today's dart)"); f.tight_layout(); f.savefig("fig6_nose_changes.png", dpi=110)
