"""Figures and results.csv from runs/*.csv. python figures.py"""
import json, os, glob, csv, numpy as np, trimesh as tm, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import run as R
H = R.H; COL = dict(a="#7b7b7b", b="#8a5a2b", c="#1f6fb4", d="#d9480f", e="#6b4fb3"); NAME = dict(a="(a) two screws, dart", b="(b) one big screw", c="(c) scoop", d="(d) turning plate", e="(e) three small claws")
def load(n):
    a = np.genfromtxt(f"{H}/runs/{n}.csv", delimiter=",", names=True); k = sum(q.startswith("line") for q in a.dtype.names); F = sum(a[f"line{i}"] for i in range(k)); F = np.convolve(F, np.ones(9) / 9, "same"); x = sum(a[f"x{i}"] for i in range(k)) / k; z = sum(a[f"z{i}"] for i in range(k)) / k; i0 = int(np.argmax(a["t"] >= .14)); return a, x - x[i0], F, z - z[i0]
def pulls(fig, soils=("dry", "moist"), names="abcde"):
    f, A = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True)
    for j, s in enumerate(soils):
        for n in names:
            if not os.path.exists(f"{H}/runs/{n}_{s}.csv"): continue
            a, x, F, z = load(f"{n}_{s}"); A[0, j].plot(x * 100, F, color=COL[n], lw=1.8, label=NAME[n]); A[1, j].plot(x * 100, -z * 1000, color=COL[n], lw=1.8)
        A[0, j].set_title({"dry": "Dry sand", "moist": "Moist soil"}[s] + " (simulated)"); A[0, j].set_ylabel("pull on the rope, N"); A[1, j].set_ylabel("deeper than at the start, mm"); A[1, j].set_xlabel("dragged, cm"); A[1, j].axhline(0, color="k", lw=.6); [q.grid(alpha=.25) for q in A[:, j]]
    A[0, 0].legend(fontsize=8); f.tight_layout(); f.savefig(fig, dpi=110); print(fig, os.path.getsize(fig) // 1000, "kB")
def shapes_picture(fig, L):
    f = plt.figure(figsize=(10, 5.6)); from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    for i, (n, sh, ti) in enumerate(L):
        m = tm.load(f"{H}/stl/{sh}.stl"); ax = f.add_subplot(2, (len(L) + 1) // 2, i + 1, projection="3d"); l = np.array([-.35, -.55, .75]); sh_ = .45 + .55 * np.clip(m.face_normals @ l, 0, 1); c = matplotlib.colors.to_rgb(COL[n]); ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=[tuple(q * k for q in c) for k in sh_], linewidths=0)); lo, hi = m.bounds; r = (hi - lo).max() / 2; q = (hi + lo) / 2; ax.set_xlim(q[0] - r, q[0] + r); ax.set_ylim(q[1] - r, q[1] + r); ax.set_zlim(q[2] - r, q[2] + r); ax.set_box_aspect((1, 1, 1), zoom=1.45); ax.view_init(22, -62); ax.set_axis_off(); s = R.J()[sh]; ax.set_title(ti, fontsize=9)
    f.tight_layout(); f.savefig(fig, dpi=110); print(fig, os.path.getsize(fig) // 1000, "kB")
def slice_picture(fig, L):
    """cut through the middle: grains and the outline of the head"""
    f, A = plt.subplots(len(L), 1, figsize=(9, 2.5 * len(L)))
    for ax, (n, k, sh, ti) in zip(np.atleast_1d(A), L):
        p = f"{H}/runs/{n}_{k:03d}.txt"; g = np.loadtxt(p, skiprows=1); Ly = float(open(p).readline().split()[2]); g = g[np.abs(g[:, 1] - Ly / 2) < g[:, 3]]; from matplotlib.collections import PatchCollection; from matplotlib.patches import Circle
        ax.add_collection(PatchCollection([Circle((a, c), r * .97) for a, _, c, r in g], facecolor="#d9b77a", edgecolor="#a98949", lw=.3))
        for l in open(p + ".pose"):
            x, y, z, w, a, b, c = map(float, l.split()); M = np.array(tm.transformations.quaternion_matrix([w, a, b, c])); m = tm.load(f"{H}/stl/{sh}.stl"); m.apply_scale(1e-3); m.apply_transform(M); m.apply_translation((x, y, z)); T = m.triangles[:, :, [0, 2]]; from matplotlib.collections import PolyCollection; ax.add_collection(PolyCollection(T, facecolor=COL[n[0]], edgecolor="none", alpha=.9)); cx = x
        ax.set_xlim(cx - .22, cx + .26); ax.set_ylim(.09, .27); ax.set_aspect("equal"); ax.set_axis_off(); ax.set_title(ti, fontsize=9, loc="left")
    f.tight_layout(); f.savefig(fig, dpi=100); print(fig, os.path.getsize(fig) // 1000, "kB")
def table(out):
    cfg = {}; [cfg.update({c["name"]: c for c in json.load(open(p))}) for p in glob.glob(H + "/*.json") if "name" in open(p).read()[:40]]; J = R.J(); W = csv.writer(open(out, "w")); W.writerow("run,shape,soil,pose,mass_g,size_mm,grain_mm,highest_N,after_cm,middle_first_5cm_N,middle_20_to_30cm_N,highest_N_per_100g,deeper_mm,pitch_end,roll_end,dragged_cm,mu,mur,bond_N,mu_body,k,dt,speed_m_s,rope_deg,bed".split(",")); n = 0
    for name, c in sorted(cfg.items()):
        p = f"{H}/runs/{name}.csv"
        if not os.path.exists(p): continue
        s = R.summary(name)
        if s == "short": continue
        q = dict(l.split(" ", 1) for l in open(f"{H}/runs/{name}.txt").read().split("\n")); m = J[c["shape"]]["mass"] * 1e3 * int(q["bodies"]); W.writerow([name, c["shape"], c.get("soil", "dry"), c.get("pose", "on the ground") + (" as it falls" if c.get("thrown") else "") + f" roll {c.get('roll', 0)}", round(m, 1), "x".join(map(str, J[c["shape"]]["size"])), float(q["d"]) * 1e3, s["peak"], round(s["at"] * 100, 1), s["early"], s["end"], round(s["peak"] / m * 100, 1), s["deeper_mm"], s["pitch"], s["roll"], round(s["way"] * 100, 1), q["mu"], q["mur"], q["bond"], q["mu_body"], q["k"], q["dt"], q["hv"], q["rope"], q["in"]]); n += 1
    print(out, n, "runs")
