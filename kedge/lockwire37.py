"""v37 round 2: section render of the left drill pod (folded) through its axis and the lock wire's plane: python3 lockwire37.py OUT png"""
import sys, json, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
OUT, png = sys.argv[1], sys.argv[2]
J = json.load(open(f"{OUT}/parts.json")); PP = {p["name"]: p for p in J["parts"]}
names = ["drill_leg_L", "drill_leg_L_auger", "drill_leg_L_motor", "drill_leg_L_shaft", "drill_leg_L_nut", "drill_leg_L_wire", "frame"]
cols = {"drill_leg_L": "#d9534f", "drill_leg_L_auger": "#e9a3ab", "drill_leg_L_motor": "#6c757d", "drill_leg_L_shaft": "#adb5bd", "drill_leg_L_nut": "#555", "drill_leg_L_wire": "#1f4e79", "frame": "#9aa0aa"}
def world(n):
    z = np.load(f"{OUT}/{n}.npz"); m = trimesh.Trimesh(z["v"], z["f"], process=False); q = PP[n]; t = np.zeros(3)
    while True:
        t += np.array(q.get("pos", [0, 0, 0]), float)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    m.apply_translation(t); return m
M = {n: world(n) for n in names if n in PP}
def draw(ax, axis, v, lim, title):
    n_ = np.zeros(3); n_[axis] = 1; o = np.zeros(3); o[axis] = v
    other = [k for k in range(3) if k != axis]
    for nm, m in M.items():
        s = m.section(plane_origin=o, plane_normal=n_)
        if s is None: continue
        T = np.zeros((4, 4)); T[0, other[0]] = 1; T[1, other[1]] = 1; T[2, axis] = 1; T[2, 3] = -v; T[3, 3] = 1
        p2, _ = s.to_planar(to_2D=T, check=False)
        for poly in p2.polygons_full:
            verts, codes = [], []
            for ring in [poly.exterior] + list(poly.interiors):
                c = np.asarray(ring.coords)[:, :2]; verts += list(c); codes += [MPath.MOVETO] + [MPath.LINETO] * (len(c) - 2) + [MPath.CLOSEPOLY]
            ax.add_patch(PathPatch(MPath(verts, codes), facecolor=cols[nm], edgecolor="k", lw=0.4, alpha=0.95))
    ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3]); ax.set_aspect("equal"); ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
P = J["P"]; LW = P["LOCK_WIRE"]; xw = 50.0 + LW["x"]
fig, axs = plt.subplots(1, 3, figsize=(19, 6.5))
draw(axs[0], 1, 23.0, (54, 66, -1, 20), "y = 23 (through the drill axis): arm (red), auger hub (pink), wire (blue), motor (grey)")
draw(axs[1], 1, 23.0, (58.0, 63.0, 15.5, 19.5), "zoom: the ring channel (bushing groove + hub groove) and the wire")
draw(axs[2], 0, xw, (12, 34, -2, 21), "x = %.2f (the wire's plane): the wire round the bushing, the chord hole" % xw)
for a in axs[:2]: a.set_xlabel("x"); a.set_ylabel("z")
axs[2].set_xlabel("y"); axs[2].set_ylabel("z")
plt.tight_layout(); plt.savefig(png, dpi=80)
