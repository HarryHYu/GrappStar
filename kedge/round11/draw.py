"""small shaded pictures of meshes (z-buffer by hand, no graphics card): shade([(mesh, colour), ...], view=(turn, tilt), cut=("y", at)) -> image array"""
import numpy as np, trimesh
from matplotlib.colors import to_rgb
def shade(items, view=(35, 25), size=(900, 700), cut=None, box=None, edges=True, ss=2, keep=1):
    W, H = size[0] * ss, size[1] * ss; a, b = np.radians(view); d = np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); rt = np.array([-np.sin(a), np.cos(a), 0]); up = np.cross(d, rt)
    M = []
    for m, c in items:
        if cut is not None:
            n = np.zeros(3); k = "xyz".index(cut[0]); n[k] = keep; o = np.zeros(3); o[k] = cut[1]; m = trimesh.intersections.slice_mesh_plane(m, n, o, cap=True) if (m.bounds[0][k] < cut[1] < m.bounds[1][k]) else (m if (m.bounds.mean(0)[k] - cut[1]) * keep > 0 else None)
        if m is not None and len(m.faces): M.append((m, np.array(to_rgb(c))))
    V = np.vstack([m.vertices for m, _ in M]) if box is None else np.array([[box[k >> i & 1][i] for i in range(3)] for k in range(8)]); P = np.c_[V @ rt, V @ up]; lo, hi = P.min(0), P.max(0); sc = min(W / (hi - lo)[0], H / (hi - lo)[1]) * .92; ce = (lo + hi) / 2
    Z = np.full((H, W), -1e9); I = np.ones((H, W, 3)); N = np.zeros((H, W, 3)); ID = np.zeros((H, W), int); L = d + .5 * up - .45 * rt; L /= np.linalg.norm(L)
    for q, (m, c) in enumerate(M):
        T = m.triangles; fn = m.face_normals; x = (T @ rt - ce[0]) * sc + W / 2; y = H / 2 - (T @ up - ce[1]) * sc; z = T @ d
        for t in np.flatnonzero(fn @ d > 1e-4):
            X, Y, Zt = x[t], y[t], z[t]; x0, x1 = max(int(X.min()), 0), min(int(X.max()) + 2, W); y0, y1 = max(int(Y.min()), 0), min(int(Y.max()) + 2, H)
            if x0 >= x1 or y0 >= y1: continue
            D = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if abs(D) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); u = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / D; v = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / D; w = 1 - u - v
            zz = u * Zt[0] + v * Zt[1] + w * Zt[2]; k = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (zz > Z[y0:y1, x0:x1])
            Z[y0:y1, x0:x1][k] = zz[k]; I[y0:y1, x0:x1][k] = c * (.42 + .58 * max(fn[t] @ L, 0)); N[y0:y1, x0:x1][k] = fn[t]; ID[y0:y1, x0:x1][k] = q + 1
    if edges:
        e = np.zeros((H, W), bool)
        for ax in (0, 1):
            j = (np.abs(np.diff(N, axis=ax)).sum(2) > .35) | (np.diff(ID, axis=ax) != 0) | (np.abs(np.diff(Z, axis=ax)) > 14 / sc * 1.2); e[:-1] |= j if ax == 0 else False; 
            if ax == 1: e[:, :-1] |= j
        I[e] = I[e] * .25
    return I[:H // ss * ss, :W // ss * ss].reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3)).clip(0, 1)
