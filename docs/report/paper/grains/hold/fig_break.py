"""How the soil breaks: a slice of grains around one drill, coloured by how far each has moved. fig_break.py OUT name:way ..."""
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import EllipseCollection
T = dict(moist="Moist soil", sand="Dry sand"); it = sys.argv[2:]; fig, ax = plt.subplots(len(it) // 2, 2, figsize=(12, 3.55 * (len(it) // 2)), dpi=95, layout="constrained", squeeze=False)
for a, q in zip(ax.ravel(), it):
    n, w = q.split(":"); f = f"runs/snap_{n}_{w}.txt"; px, pz, th, sh = map(float, open(f).readline()[1:].split()); D = np.loadtxt(f); m = np.abs(D[:, 1] - .023) < .006; D = D[m]; u = np.hypot(D[:, 0] - D[:, 4], D[:, 2] - D[:, 6]) * 1e3; o = np.argsort(u); D, u = D[o], u[o]
    c = EllipseCollection(D[:, 3] * 2e3, D[:, 3] * 2e3, 0, units="xy", offsets=np.c_[D[:, 0], D[:, 2]] * 1e3, transOffset=a.transData, array=u, cmap="YlOrRd", clim=(0, 12), ec="#777", lw=.25); a.add_collection(c)
    an = np.radians(float(n.split("_")[1][1:])); co, si = np.cos(th), np.sin(th); W = lambda x, z: ((px + (x - .0801) * co + (z - .0178) * si) * 1e3, (pz - (x - .0801) * si + (z - .0178) * co) * 1e3)
    s = np.array([.0367, .0885, .1026]) - sh; r = np.array([.0062, .0062, .0006]); A = np.array([np.cos(an), -np.sin(an)]); B = np.array([np.sin(an), np.cos(an)]); P = np.array([.05, .032]); p = [P + A * x + B * y for x, y in zip(s, r)] + [P + A * x - B * y for x, y in zip(s[::-1], r[::-1])]
    a.fill(*W(*np.array(p).T), fc="#2b5fd9", ec="k", lw=.8, zorder=5); b = np.array([[.021, 0], [.156, 0], [.156, .042], [.021, .042]]); a.fill(*W(*b.T), fc="#ddd", ec="k", lw=.8, zorder=4, alpha=.85)
    rx, rz = W(.16, .018); a.annotate("", (rx + 28, rz + 28 * np.tan(np.radians(5))), (rx, rz), arrowprops=dict(arrowstyle="-|>", color="#c60", lw=2.2), zorder=6)
    a.set(xlim=(20, 225), ylim=(-75, 62), aspect="equal", title=f"{T[n.split('_')[0]]}, rope pulled {w} mm" + (", dart held flat" if "lock" in n else ""), xlabel="mm along the ground, the rover is on the right"); a.set_facecolor("#fbfbfb")
fig.colorbar(c, ax=ax, label="this grain has moved (mm)", shrink=.6); fig.savefig(sys.argv[1]); 
