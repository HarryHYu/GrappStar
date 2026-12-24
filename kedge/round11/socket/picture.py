"""socket.png: the drill's socket before and after, cut open, and the drill on its arm from four sides.   kedge/.venv/bin/python kedge/round11/socket/picture.py [old folder] [new folder]"""
import sys, os, json, numpy as np, trimesh; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import Polygon; from shapely.ops import unary_union; from matplotlib.path import Path; from matplotlib.patches import PathPatch
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H, "../.."); OLD, NEW = (sys.argv[1:] + [H + "/before", K + "/out39"][len(sys.argv) - 1:])[:2]
COL = {"": ("#8fb8de", "arm"), "_auger": ("#e58a5b", "drill"), "_motor": ("#8a8d91", "motor"), "_shaft": ("#55585c", None), "_nut": ("#d4b13f", None), "_wire": ("#222222", None)}
def load(D):
    P = json.load(open(D + "/parts.json")); P = {p["name"]: p for p in P["parts"]}; o = {}
    for n in COL:
        z = np.load(f"{D}/drill_leg_L{n}.npz"); v = z["v"].astype(float) + (np.array(P["drill_leg_L" + n]["pos"]) if n else 0); o[n] = trimesh.Trimesh(v, z["f"], process=False)
    return o, np.array(P["drill_leg_L_auger"]["pos"], float)
def cut(ax, m, o, nrm, u, w, **k):
    s = m.section(plane_origin=o, plane_normal=nrm)
    if s is None: return
    rings = [Polygon(np.c_[(d - o) @ u, (d - o) @ w]).buffer(0) for d in s.discrete if len(d) > 3]; g = None
    for r in sorted(rings, key=lambda r: -r.area): g = r if g is None else g.symmetric_difference(r)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty: continue
        V, C = [], []
        for r in (p.exterior, *p.interiors): c = np.array(r.coords); V += list(c); C += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(V, C), **k))
def side(ax, M, view, title):
    d, u, w = [np.array(q, float) for q in view]; T, C, Z = [], [], []
    for n, m in M.items():
        nn = m.face_normals; k = nn @ d > 0; tri = m.vertices[m.faces[k]]; L = np.array([.35, -.25, .9]); L = L / np.linalg.norm(L); sh = .45 + .55 * np.clip(nn[k] @ (d * .8 + L * .4) / 1.1, 0, 1); T.append(np.stack([tri @ u, tri @ w], -1)); C.append(np.array(matplotlib.colors.to_rgb(COL[n][0])) * sh[:, None]); Z.append((tri @ d).mean(1))
    T, C, Z = np.concatenate(T), np.clip(np.concatenate(C), 0, 1), np.concatenate(Z); i = np.argsort(Z); ax.add_collection(matplotlib.collections.PolyCollection(T[i], facecolors=C[i], edgecolors=C[i], linewidths=.2)); ax.autoscale_view(); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10)
if __name__ == "__main__":
    import matplotlib.collections
    F = plt.figure(figsize=(14, 11.4)); G = F.add_gridspec(4, 4, height_ratios=[1.45, 1.45, .75, .6], width_ratios=[1, 1, 1, .95], hspace=.22, wspace=.08); X, Y, Z = np.eye(3)
    for row, (D, t) in enumerate(((OLD, "Before: thin sleeve, short neck. 40 N on one drill alone: 27 to 37 MPa between the layers"), (NEW, "Now: thicker sleeve, two long tongues, round roof. 40 N on one drill alone: 11 to 14 MPa"))):
        M, off = load(D); a = F.add_subplot(G[row, :3])
        for n, (c, l) in COL.items(): cut(a, M[n], off, Y, X, Z, fc=c, ec="#222", lw=.6)
        a.set_xlim(-7, 62); a.set_ylim(-11.5, 14); a.set_aspect("equal"); a.axis("off"); a.set_title(t, fontsize=11.5, loc="left"); y = 9.4 if not row else 10
        for tx, xy, at in (((("drill's sleeve, 1.2 mm" if not row else "sleeve, 1.8 mm"), (14, y - .6), (8, 12.6)), (("end of the arm's neck: here it broke first" if not row else "tongue of the arm, beside the gearbox"), ((26, 7.6) if not row else (31, 6.7)), (36, 12.6)), ("motor", (18, 0), (18, 0)), ("arm", (6.6, 2.5), (6.6, 2.5)), ("drill", (50, 3), (54, 7)))):
            a.annotate(tx, xy, at, fontsize=10, ha="center", va="center", arrowprops=None if xy == at else dict(arrowstyle="-", lw=.8))
        b = F.add_subplot(G[row, 3]); o = off + X * 31
        for n, (c, l) in COL.items(): cut(b, M[n], o, X, Y, Z, fc=c, ec="#222", lw=.6)
        b.set_xlim(-11, 11); b.set_ylim(-11, 11); b.set_aspect("equal"); b.axis("off"); b.set_title("cut across, 31 mm from the hinge", fontsize=10)
    M, off = load(NEW)
    for q, (v, t) in enumerate((((Y, -X, Z), "from outside"), ((-Y, X, Z), "from the body's side"), ((Z, X, Y), "from above"), ((-Z, X, -Y), "from below"))): side(F.add_subplot(G[2 + q // 2, (q % 2) * 2:(q % 2) * 2 + 2]), M, v, "Now, " + t)
    F.text(.01, .06, "Left drill, cut in the plane in which the rope pulls. Calculated, nothing printed or tested. Good black layers hold about 30 MPa (one maker's number).", fontsize=9.5); F.savefig(H + "/socket.png", dpi=110, bbox_inches="tight")
