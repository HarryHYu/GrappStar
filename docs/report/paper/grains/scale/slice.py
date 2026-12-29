"""fig4: cut through one screw at the end of the pull; colour = how far each grain has moved. Simulated."""
import numpy as np, json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import EllipseCollection
f, ax = plt.subplots(1, 3, figsize=(11, 3.5), sharey=True)
for a, (k, t) in zip(ax, (("M1_0", "dry, today's size"), ("M1_9", "garden soil, today's size"), ("M4_9", "garden soil, 4 times as big"))):
    o = json.load(open(k + ".json")); z = np.load(k + "_end.npz"); s = o["size"] / 1000; x = z["x"] / s; r = z["r"] / s; ty = z["t"]; m = np.linalg.norm(z["x"] - z["x0"], axis=1) / s if len(z["x"]) == len(z["x0"]) else np.zeros(len(x))
    g = (ty == 1) & (abs(x[:, 1] - 23) < 4); b = (ty == 2); q = (abs(x[:, 1] - 23) < 7) | (x[:, 2] > 25); q = b
    e = EllipseCollection(2 * r[g], 2 * r[g], 0, units="x", offsets=x[g][:, [0, 2]], transOffset=a.transData, array=m[g], cmap="YlOrBr", lw=0.2, ec="#7a6a50"); e.set_clim(0, 12); a.add_collection(e)
    a.add_collection(EllipseCollection(2 * r[q], 2 * r[q], 0, units="x", offsets=x[q][:, [0, 2]], transOffset=a.transData, fc="#2a6f97", lw=0)); a.set(xlim=(-55, 125), ylim=(-75, 55), aspect="equal", title=t, xlabel="mm" + ("" if s < .002 else " / 4")); a.grid(False)
ax[2].annotate("rope", (118, 32), ha="right"); f.colorbar(e, ax=ax, shrink=.85, label="moved (mm)"); f.suptitle("Cut through one screw after the pull. The rope pulls to the right. Simulated", fontsize=11, y=0.97); f.savefig("fig4_cut.png", dpi=110, bbox_inches="tight")
