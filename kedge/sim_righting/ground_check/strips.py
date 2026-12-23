#!/usr/bin/env python3
"""strips.py TRACES.json OUT.png [name=t1,t2,t3,t4 ...]: rows of pictures drawn from the simulator's own positions (CAD shapes), down is always down."""
import json, sys, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from scipy.spatial import ConvexHull
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "text.color": "black", "savefig.facecolor": "white"})
HERE = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(f"{HERE}/geometry.json")); X0 = G["mass"]["hull"]["cg"][0]
b = lambda P: np.c_[X0 - np.array(P)[:, 0], np.array(P)[:, 2], np.array(P)[:, 1]]; bd = lambda P: np.c_[-np.array(P)[:, 0], np.array(P)[:, 2], np.array(P)[:, 1]]
PIV, HIN = b([G["pivot"]])[0], b([G["hinge"]])[0]


def tri(P): h = ConvexHull(P); return P[h.simplices], h.equations[:, :3]


PARTS = [(tri(b(v)), "#b9bdc4", 0) for v in G["hull"].values()] + [(tri(bd(v)), "#257de0", 1) for v in G["pods"].values()] + [(tri(bd(v)), "#f47230", 2) for v in G["leg"].values()]


def Rq(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def Rz(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def view(o, az, el):
    s, ph = np.radians(o.get("slope", 0)), np.radians(o.get("phi") or 0); up = np.array([np.sin(s) * np.cos(ph), np.cos(s), np.sin(s) * np.sin(ph)])
    h = np.array([np.cos(np.radians(az)), 0, np.sin(np.radians(az))]); h -= up * (h @ up); h /= np.linalg.norm(h); side = np.cross(h, up)   # h = looking direction level with the horizon
    f = h * np.cos(np.radians(el)) - up * np.sin(np.radians(el)); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); return r, u, f


def frame(ax, o, fr, H, az, el, c, half=(150, 105)):
    r, u, f = view(o, az, el); c = np.array(c); polys, cols, dep = [], [], []; pr = lambda P: np.c_[(P - c) @ r, (P - c) @ u]; light = u * 0.75 - f * 0.55 + r * 0.25; light /= np.linalg.norm(light)
    n = 110 if H else 9; g = np.linspace(-400, 400, n); hf = H if H else (lambda x, z: 0 * x); X, Z = np.meshgrid(c[0] + g, c[2] + g, indexing="ij"); Y = hf(X, Z); gp = []
    for i in range(n - 1):
        for j in range(n - 1):
            q = np.array([[X[a, k], Y[a, k], Z[a, k]] for a, k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]); nn = np.cross(q[3] - q[0], q[1] - q[0]); nn = nn / np.linalg.norm(nn); s = 0.55 + 0.45 * max(0, nn @ light); gp.append(((q.mean(0) - c) @ f, pr(q), np.clip(np.array([0.93, 0.89, 0.80]) * (s if H else 0.96), 0, 1)))
    gp.sort(key=lambda x: -x[0]); ax.add_collection(PolyCollection([p[1] for p in gp], facecolors=[p[2] for p in gp], edgecolors="#cfc7b4" if not H else [p[2] for p in gp], linewidths=0.4))
    R = Rq(fr["q"]); p = np.array(fr["p"]) * 1000
    items = [(T, N, col, k) for (T, N), col, k in PARTS] + ([(o["_stone"][0], o["_stone"][1], "#6f6a60", 3)] if "_stone" in o else [])
    for T, N, col, k in items:
        if k == 1: M, t = R @ Rz(fr["pods"]), p + R @ PIV
        elif k == 2: M, t = R @ Rz(-fr["leg"]), p + R @ HIN
        elif k == 3: M, t = np.eye(3), np.zeros(3)
        else: M, t = R, p
        base = np.array(matplotlib.colors.to_rgb(col))
        for q, nn in zip(T @ M.T + t, N @ M.T):
            if nn @ f > 0: continue
            polys.append(pr(q)); cols.append(np.clip(base * (0.5 + 0.6 * max(0, nn @ light)), 0, 1)); dep.append((q.mean(0) - c) @ f)
    k = np.argsort(dep)[::-1]; ax.add_collection(PolyCollection([polys[i] for i in k], facecolors=[cols[i] for i in k], edgecolors=[cols[i] for i in k], linewidths=0.3))
    ax.set_xlim(-half[0], half[0]); ax.set_ylim(-half[1] * 0.8, half[1] * 1.2); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); [s.set(color="#999999", linewidth=0.6) for s in ax.spines.values()]
    return lambda P: pr(np.array([P]))[0], R, p


def stone(o, s):   # egg shaped, a third of it in the ground
    if s: i = np.arange(120); t = np.arccos(1 - 2 * (i + 0.5) / 120); f = i * 2.39996; o["_stone"] = tri(1000 * np.c_[s["x"] + s["a"] * np.sin(t) * np.cos(f), s["y0"] + s["b"] * np.cos(t), s["z"] + s["c"] * np.sin(t) * np.sin(f)])


def heights(r):   # the ground of that run in mm
    if "grid" not in r: return None
    from scipy.interpolate import RegularGridInterpolator as I
    g = np.linspace(-600, 600, 121); it = I((g, g), np.array(r["grid"]).reshape(121, 121), bounds_error=False, fill_value=None); return lambda x, z: it(np.stack([np.asarray(x), np.asarray(z)], -1))


# row: run, heading, looking direction (deg round the vertical, from the nose's first direction towards its right), how far from above, frames (time s, text)
ROWS = json.load(open(f"{HERE}/strips.json"))
if __name__ == "__main__":
    D = json.load(open(sys.argv[1])); n = len(ROWS); m = max(len(r["frames"]) for r in ROWS)
    fig = plt.figure(figsize=(8.0, 2.02 * n)); H = 1 / n
    for i, row in enumerate(ROWS):
        d = D[row["run"]]; o, r = d["o"], d["r"]; stone(o, r.get("stoneAt")); hf = heights(r); y0 = 1 - (i + 1) * H
        fig.text(0.012, y0 + H * 0.93, f"{i + 1}. {row['head']}", fontsize=10.5, fontweight="bold", va="center")
        for j, (t, cap) in enumerate(row["frames"]):
            fr = min(r["trace"], key=lambda f: abs(f["t"] - t)); ax = fig.add_axes([0.012 + j * 0.247, y0 + H * 0.235, 0.237, H * 0.63]); c = np.array(fr["p"]) * 1000 + [0, 12, 0]; c = c if row.get("follow", True) else np.array(r["trace"][0]["p"]) * 1000 + [0, 12, 0]
            pr, R, p = frame(ax, o, fr, hf, row["az"], row["el"], c + np.array(row.get("shift", [0, 0, 0])), half=row.get("half", (130, 86)))
            ax.text(0.02, 0.97, f"{abs(fr['t'] - r['t0']):.0f} s", transform=ax.transAxes, va="top", fontsize=9)
            for name, q, off in row.get("labels", {}).get(str(j), []):
                a = pr(p + R @ np.array(q)); ax.annotate(name, a, a + np.array(off), fontsize=8.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=0.7, color="black", shrinkA=1, shrinkB=0))
            fig.text(0.012 + j * 0.247, y0 + H * 0.215, cap, fontsize=8.8, va="top", linespacing=1.1)
    fig.savefig(sys.argv[2], dpi=170); print(sys.argv[2])
