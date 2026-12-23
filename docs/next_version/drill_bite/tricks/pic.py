"""Three poses of the printed dart from its real files: python pic.py -> poses.png"""
import os, sys; os.environ.setdefault("DART", "out37"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sit import *; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection; from matplotlib.colors import to_rgb
SKIP = {"tow_line", "tether"}
def part(n, th):
    v = np.array(trimesh.load(K + n + ".stl").vertices, float); f = trimesh.load(K + n + ".stl").faces; q = n
    while PP[q].get("parent"): v = v + PP[q]["pos"]; q = PP[q]["parent"]
    if PP[q].get("axis") and PP[q].get("joint") != "leg": a = R(PP[q].get("sgn", 1) * th); c, s = math.cos(a), math.sin(a); v = np.c_[v[:, 0] * c + v[:, 2] * s, v[:, 1], -v[:, 0] * s + v[:, 2] * c]
    return v + PP[q]["pos"], f, q
def draw(ax, th, g, sink, ox):
    T, C, D = [], [], []; h = rot(H2, g)[:, 1].min(); 
    for n, p in PP.items():
        if not p["printable"] or not os.path.exists(K + n + ".stl"): continue
        v, f, q = part(n, th); xz = rot(v[:, [0, 2]], g); P3 = np.c_[-xz[:, 0], xz[:, 1] - h, v[:, 1]]; t = P3[f]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
        t = t[:, :, :]; b = np.abs(nn @ np.array([-.4, .6, .7])); col = "#b23a48" if "auger" in n else "#5b6470" if "drill_leg" in n else "#aebccb"; T.append(t); C.append(np.clip(np.array(to_rgb(col)) * (.5 + .55 * b[:, None]), 0, 1)); D.append(t[:, :, 2].mean(1) + (60 if "drill" in n else 0))
    T, C, D = np.concatenate(T), np.concatenate(C), np.concatenate(D); o = np.argsort(D); ax.add_collection(PolyCollection(T[o][:, :, :2] + [ox, 0], facecolors=C[o], edgecolors=C[o], linewidths=.2))
    r = rot(ROPE, g); return np.array([ox - r[0], r[1] - h])
if __name__ == "__main__":
    f, ax = plt.subplots(figsize=(13.5, 3.4), dpi=150); g0, g1 = pose(STOP, False), pose(STOP, True, 4.); XS = (60, 300, 545)
    ax.fill_between([-190, 600], -20, 0, color="#dcc9a6", lw=0); ax.plot([-190, 600], [0, 0], color="#7a5c33", lw=1.5)
    for ox, (g, s, pull, t) in zip(XS, ((g0, 0, 0, "Now, rope slack\n0.2 N on each drill"), (g0, 0, 2, "Rope pulls steadily, 2 N\n1.3 N on each drill"), (g1, 4, 0, "It sits on its tail, rope slack\n0.7 to 1.2 N on each drill"))):
        q = draw(ax, STOP, g, s, ox); ax.text(ox - 90, 156, t, ha="center", va="center", fontsize=13)
        if pull: ax.annotate("", (q[0] - 62, q[1] + 8), q, arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=3, mutation_scale=20)); ax.text(q[0] - 58, q[1] + 17, "rope", fontsize=11)
        else: x = np.linspace(q[0], q[0] - 62, 30); ax.plot(x, 2 + (q[1] - 2) * ((x - x[-1]) / 62) ** 4, color="#c0392b", lw=1.8)
    ax.set_xlim(-190, 600); ax.set_ylim(-20, 170); ax.set_aspect("equal"); ax.axis("off"); f.tight_layout(pad=.2); f.savefig(HERE + "/poses.png")
