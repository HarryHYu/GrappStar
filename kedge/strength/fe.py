"""Shared pipeline: gmsh 10-node tetrahedra -> CalculiX linear static -> stresses along and across the printed layers. Units mm, N, MPa."""
import os, sys, subprocess, numpy as np
ROOT = os.environ.get("DART", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # the kedge/ folder
OUT = os.path.join(ROOT, "out39"); WORK = os.environ.get("WORK", "/tmp/dartfe"); os.makedirs(WORK, exist_ok=True)
# Published values (dry specimens, 100 % infill, ISO 527): E_xy, E_z, strength_xy, strength_z
MAT = {"PPA-CF": (11800., 4300., 168., 57.), "PLA": (2680., 2160., 39., 35.), "PETG": (1810., 1540., 34., 23.)}
# print direction (normal of the layers) in the part's own coordinates, from pack37.py ORI
NORMAL = {"frame": (0, 0, 1), "righting_leg": (0, 0, 1), "drill_leg_L": (0, 1, 0), "drill_leg_L_auger": (1, 0, 0), "cap_L": (0, 1, 0), "leg_carrier": (0, 0, 1),
          "cover_top": (1, 0, 0), "cover_belly": (1, 0, 0), "hatch": (0, 0, 1), "tail_plate": (1, 0, 0), "leg_coupler_L": (0, 0, 1)}


if os.environ.get("NORM"): NORMAL = {k: tuple(map(float, os.environ["NORM"].split(","))) for k in NORMAL}          # "what if it were printed standing another way"


def mesh(part, h, fine=()):
    """fine: list of (x, y, z, radius, size). Cached."""
    f = f"{WORK}/{part}_{h:g}_{abs(hash(str(fine))) % 10**6 if fine else 0}.npz"
    if os.path.exists(f): z = np.load(f); return z["X"], z["T"]
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 1); gmsh.option.setNumber("General.NumThreads", 4)
    step = f"{OUT}/{part}.step"
    if os.path.exists(step):
        gmsh.model.occ.importShapes(step); gmsh.model.occ.synchronize(); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 14)
    else:
        gmsh.merge(f"{OUT}/{part}.stl"); gmsh.model.mesh.classifySurfaces(np.radians(35), True, True, np.pi); gmsh.model.mesh.createGeometry()
        gmsh.model.geo.addVolume([gmsh.model.geo.addSurfaceLoop([s[1] for s in gmsh.model.getEntities(2)])]); gmsh.model.geo.synchronize()
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", h); gmsh.option.setNumber("Mesh.CharacteristicLengthMin", h / 4)
    if fine:
        def size(dim, tag, x, y, z, lc):
            for a, b, c, r, s in fine:
                if (x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 < r * r: lc = min(lc, s)
            return lc
        gmsh.model.mesh.setSizeCallback(size)
    gmsh.option.setNumber("Mesh.Algorithm3D", int(os.environ.get("ALG", "1"))); gmsh.model.mesh.generate(3); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1); gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes(); X = np.zeros((int(tags.max()) + 1, 3)); X[tags.astype(int)] = xyz.reshape(-1, 3)
    T = gmsh.model.mesh.getElementsByType(11)[1].astype(int).reshape(-1, 10); gmsh.finalize()
    used, inv = np.unique(T, return_inverse=True); X = X[used]; T = inv.reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]      # CalculiX C3D10 node order
    v = np.einsum("ij,ij->i", np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), X[T[:, 3]] - X[T[:, 0]]); assert (v > 0).mean() > .999 or (v < 0).mean() > .999, "mixed orientation"
    if (v < 0).mean() > .5: T = T[:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]]
    np.savez_compressed(f, X=X, T=T); return X, T


class Model:
    def __init__(s, part, h, fine=()):
        s.part = part; s.X, s.T = clean(*mesh(part, h, fine)); T = s.T; X = s.X
        # boundary faces: corners + the three midside nodes (C3D10)
        F = np.concatenate([T[:, [0, 1, 2, 4, 5, 6]], T[:, [0, 3, 1, 7, 8, 4]], T[:, [1, 3, 2, 8, 9, 5]], T[:, [2, 3, 0, 9, 7, 6]]])
        key = np.sort(F[:, :3], 1); _, i, c = np.unique(key, axis=0, return_index=True, return_counts=True); s.F = F[i[c == 1]]
        a, b, d = X[s.F[:, 0]], X[s.F[:, 1]], X[s.F[:, 2]]; n = np.cross(b - a, d - a); s.A = np.linalg.norm(n, axis=1) / 2; s.N = n / (2 * s.A[:, None] + 1e-30); s.C = (a + b + d) / 3
        v = np.einsum("ij,ij->i", np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), X[T[:, 3]] - X[T[:, 0]]) / 6; s.vol = np.abs(v)
        # make normals point outwards
        t4 = np.concatenate([T[:, [3]], T[:, [2]], T[:, [0]], T[:, [1]]])[:, 0][i[c == 1]]
        flip = np.einsum("ij,ij->i", s.N, X[t4] - a) > 0; s.N[flip] *= -1

    def faces(s, pred):
        idx = np.flatnonzero(pred(s.C, s.N)); assert len(idx), "no faces selected"; return idx

    def nodes(s, faces): return np.unique(s.F[faces])

    def load(s, faces, force, weight=None):
        """force (N) spread over the faces as a uniform (or weighted) traction; consistent nodal loads of a 6-node face: a third to each midside node"""
        w = s.A[faces] * (1 if weight is None else np.maximum(weight(s.C[faces], s.N[faces]), 0)); assert w.sum() > 0
        P = np.zeros_like(s.X); f = np.outer(w / w.sum(), force)
        for k in (3, 4, 5): np.add.at(P, s.F[faces, k], f / 3)
        return P

    def solve(s, name, P, mat, fix, radial=None):
        """fix: list of (nodes, dofs). radial: (nodes, point, axis): cylindrical supports, radial and axial held, turning free. -> Result"""
        E1, E3, _, _ = MAT[mat]; nu = .35; n = np.array(NORMAL[s.part], float); n /= np.linalg.norm(n); a = np.array([1., 0, 0]) if abs(n[0]) < .9 else np.array([0, 1., 0]); a -= a @ n * n; a /= np.linalg.norm(a); b = np.cross(n, a)
        d = f"{WORK}/run_{name}"; os.makedirs(d, exist_ok=True)
        with open(d + "/job.inp", "w") as f:
            f.write("*NODE, NSET=ALL\n" + "".join(f"{i+1}, {p[0]:.9f}, {p[1]:.9f}, {p[2]:.9f}\n" for i, p in enumerate(s.X)))
            f.write("*ELEMENT, TYPE=C3D10, ELSET=E\n" + "".join(f"{i+1}, " + ", ".join(map(str, t + 1)) + "\n" for i, t in enumerate(s.T)))
            f.write(f"*ORIENTATION, NAME=LAY, SYSTEM=RECTANGULAR\n{a[0]:.6f},{a[1]:.6f},{a[2]:.6f},{b[0]:.6f},{b[1]:.6f},{b[2]:.6f}\n")
            f.write(f"*MATERIAL, NAME=M\n*ELASTIC, TYPE=ENGINEERING CONSTANTS\n{E1},{E1},{E3},{nu},{0.3},{0.3},{E1/(2*(1+nu))},{E3/2.6},\n{E3/2.6},293\n*SOLID SECTION, ELSET=E, MATERIAL=M, ORIENTATION=LAY\n")
            if radial is not None:
                nodes, p0, ax = radial; p1 = np.array(p0, float) + np.array(ax, float)
                f.write("*NSET, NSET=CYL\n" + "".join(f"{i+1},\n" for i in nodes)); f.write("*TRANSFORM, NSET=CYL, TYPE=C\n" + ",".join(map(str, list(p0) + list(p1))) + "\n")
            f.write("*BOUNDARY\n")
            if radial is not None: f.write("".join(f"{i+1},1,1\n{i+1},3,3\n" for i in radial[0]))
            done = set() if radial is None else set(radial[0])
            for nodes, dofs in fix:
                for i in nodes:
                    if i in done: continue
                    for k in dofs: f.write(f"{i+1},{k},{k}\n")
            f.write("*STEP\n*STATIC, SOLVER=SPOOLES\n*CLOAD\n")
            for i in np.flatnonzero(np.abs(P).sum(1) > 0):
                v = P[i]
                if radial is not None and i in set(radial[0]): continue
                for k in range(3):
                    if v[k]: f.write(f"{i+1},{k+1},{v[k]:.8g}\n")
            f.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
        r = subprocess.run(["ccx", "-i", "job"], cwd=d, capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS=os.environ.get("CCX_THREADS", "4")))
        assert os.path.exists(d + "/job.frd") and "*ERROR" not in r.stdout, r.stdout[-2000:]
        U = np.zeros_like(s.X); S = np.zeros((len(s.X), 6)); cur = None
        with open(d + "/job.frd") as f:
            for l in f:
                if l.startswith(" -4"): cur = l.split()[1]
                elif l.startswith(" -1") and cur in ("DISP", "STRESS"):
                    i = int(l[3:13]) - 1; k = 3 if cur == "DISP" else 6; v = [float(l[13 + 12 * q:25 + 12 * q]) for q in range(k)]
                    (U if cur == "DISP" else S)[i] = v
                elif l.startswith(" -3"): cur = None
        assert np.abs(S).max() > 0 or not np.abs(P).sum(), "empty result: the solver was stopped (memory?)"
        for x in ("job.frd", "job.inp", "job.dat", "job.cvg", "job.sta", "job.12d"):
            if os.path.exists(f"{d}/{x}"): os.remove(f"{d}/{x}")
        return Result(s, U, S, n)


class Result:
    def __init__(s, m, U, S, n):
        s.m, s.U, s.S, s.n = m, U, S, n
        T = np.zeros((len(S), 3, 3)); T[:, 0, 0], T[:, 1, 1], T[:, 2, 2] = S[:, 0], S[:, 1], S[:, 2]; T[:, 0, 1] = T[:, 1, 0] = S[:, 3]; T[:, 1, 2] = T[:, 2, 1] = S[:, 4]; T[:, 0, 2] = T[:, 2, 0] = S[:, 5]
        t = T @ n; sn = t @ n; tau = np.linalg.norm(t - sn[:, None] * n, axis=1)
        a = np.array([1., 0, 0]) if abs(n[0]) < .9 else np.array([0, 1., 0]); a -= a @ n * n; a /= np.linalg.norm(a); b = np.cross(n, a)
        saa = np.einsum("i,kij,j->k", a, T, a); sbb = np.einsum("i,kij,j->k", b, T, b); sab = np.einsum("i,kij,j->k", a, T, b)
        s.along = np.sqrt(np.maximum(saa ** 2 - saa * sbb + sbb ** 2 + 3 * sab ** 2, 0))            # von Mises of the stresses lying in a layer
        s.across = np.sqrt(np.maximum(sn, 0) ** 2 + 3 * tau ** 2)                                     # pulling layers apart + sliding them (shear strength taken as Z / sqrt 3)
        s.sn, s.tau = sn, tau

    def peak(s, skip_nodes=(), d=0.7):
        """largest value away (d mm) from the nodes where loads and supports are put in"""
        from scipy.spatial import cKDTree
        ok = np.zeros(len(s.along), bool); ok[s.m.T] = True
        if len(skip_nodes): ok &= cKDTree(s.m.X[skip_nodes]).query(s.m.X)[0] > d
        out = {}; tree = cKDTree(s.m.X)
        for k in ("along", "across"):
            v = np.where(ok, getattr(s, k), -1); i = int(v.argmax()); out[k + "_peak"] = float(v[i])
            # the value that counts: the mean over a ball of 1 mm radius (a sharp inside corner has no finite peak in a linear sum)
            cand = np.argsort(-v)[:1500]; val = getattr(s, k); mean = np.array([val[q].mean() for q in tree.query_ball_point(s.m.X[cand], 1.0)]); j = int(mean.argmax())
            out[k] = float(mean[j]); out[k + "_at"] = [round(float(c), 1) for c in s.m.X[cand[j]]]
        return out

    def picture(s, path, at, which="across", title="", r=14, limit=None):
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        m = s.m; v = getattr(s, which); at = np.array(at)
        fig = plt.figure(figsize=(9, 3.6))
        tri = m.X[m.F[:, :3]]; val = v[m.F].max(1); vmax = limit or np.percentile(val[np.linalg.norm(m.C - at, axis=1) < r], 99.7)
        nb = m.N[np.linalg.norm(m.C - at, axis=1) < 2.5].mean(0) if (np.linalg.norm(m.C - at, axis=1) < 2.5).any() else np.array([1, -1, 1.])
        nb = nb / (np.linalg.norm(nb) + 1e-9) + np.array([.3, -.3, .3]); az = np.degrees(np.arctan2(nb[1], nb[0])); el = np.clip(np.degrees(np.arcsin(nb[2] / np.linalg.norm(nb))), -70, 70)
        light = np.array([.4, -.5, .75]); light /= np.linalg.norm(light)
        for k, (rad, elv, azv) in enumerate(((None, 28, -55), (r, el, az))):
            ax = fig.add_subplot(1, 2, k + 1, projection="3d"); sel = np.ones(len(tri), bool) if rad is None else np.linalg.norm(m.C - at, axis=1) < rad
            col = plt.cm.turbo(np.clip(val[sel] / vmax, 0, 1)); sh = .55 + .45 * np.abs(m.N[sel] @ light); col[:, :3] *= sh[:, None]
            ax.add_collection3d(Poly3DCollection(tri[sel], facecolors=col, edgecolors="none"))
            lo, hi = tri[sel].reshape(-1, 3).min(0), tri[sel].reshape(-1, 3).max(0); ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2]); ax.set_box_aspect(np.maximum(hi - lo, 1), zoom=1.15); ax.view_init(elv, azv); ax.set_axis_off()
            if rad is None: ax.scatter(*at, s=90, marker="o", facecolors="none", edgecolors="red", linewidths=1.6, depthshade=False, zorder=10)
        fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0, vmax), cmap="turbo"), ax=fig.axes, shrink=.7, label=f"MPa {which} layers")
        fig.suptitle(title, fontsize=9); fig.savefig(path, dpi=85); plt.close(fig)


def clean(X, T):
    """merge nodes that lie on each other, drop elements that have collapsed"""
    from scipy.spatial import cKDTree
    root = np.arange(len(X))
    for i, j in sorted(cKDTree(X).query_pairs(1e-6)):
        a, b = root[i], root[j]
        if a != b: root[root == max(a, b)] = min(a, b)
    T = root[T]; c = np.sort(T[:, :4], 1); ok = (np.diff(c, axis=1) != 0).all(1)
    v = np.einsum("ij,ij->i", np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), X[T[:, 3]] - X[T[:, 0]]) / 6; T = T[ok & (v > 1e-13)]
    # middle nodes afresh, one for each edge
    C = T[:, :4]; E = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)); ed = np.sort(np.concatenate([C[:, list(e)] for e in E]), 1); u, inv = np.unique(ed, axis=0, return_inverse=True)
    T = np.c_[C, (len(X) + inv.reshape(6, -1)).T]; X = np.r_[X, (X[u[:, 0]] + X[u[:, 1]]) / 2]
    used, inv = np.unique(T, return_inverse=True); return X[used], inv.reshape(-1, 10)


def combine(rs, ws):
    """linear: stresses and displacements of a weighted sum of load cases"""
    return Result(rs[0].m, sum(w * r.U for r, w in zip(rs, ws)), sum(w * r.S for r, w in zip(rs, ws)), rs[0].n)


def keep(name, r, skip, forces=None):
    np.savez_compressed(f"{WORK}/res_{name}.npz", U=r.U, S=r.S, skip=np.asarray(skip, int))


def get(name, m):
    z = np.load(f"{WORK}/res_{name}.npz"); return Result(m, z["U"], z["S"], np.array(NORMAL[m.part], float) / np.linalg.norm(NORMAL[m.part])), z["skip"]
