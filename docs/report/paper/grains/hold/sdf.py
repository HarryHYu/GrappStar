"""The drill's true shape (kedge/out37/drill_leg_L_auger.stl) as a table of distances for hold.cpp. x along the drill from the pivot, mm."""
import trimesh, numpy as np, sys
from scipy.ndimage import distance_transform_edt as edt, binary_fill_holes
m = trimesh.load(sys.argv[1]); h = 0.4; lo = np.array([8.0, -13, -13.0]); n = np.array([248, 65, 65])
xs, ys, zs = [lo[k] + h * np.arange(n[k]) for k in range(3)]; S = np.zeros(n, bool)
Y, Z = np.meshgrid(ys, zs, indexing="ij"); P = np.c_[Y.ravel(), Z.ravel()]
for i, x in enumerate(xs):
    s = m.section(plane_origin=[x + .013, 0, 0], plane_normal=[1, 0, 0])
    if s is None: continue
    T = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -(x + .013)], [0, 0, 0, 1.0]]); p, _ = s.to_2D(to_2D=T); q = np.zeros(len(P), bool)
    for poly in p.polygons_full:
        from matplotlib.path import Path
        q |= Path(np.array(poly.exterior.coords)).contains_points(P)
    S[i] = binary_fill_holes(q.reshape(n[1], n[2]))
d = (edt(~S) - edt(S)) * h; d = np.where(d > 0, d - h / 2, d + h / 2)
print("volume of drill from 40 mm on, cm3", S[xs > 40].sum() * h ** 3 / 1e3, "widest radius", max(np.hypot(Y, Z)[s].max() for s in S if s.any()), "tip", xs[S.any((1, 2))].max())
with open("drill.sdf", "wb") as f: np.array(n, np.int32).tofile(f); np.array([*lo, h], np.float64).tofile(f); d.astype(np.float32).tofile(f)
