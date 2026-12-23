"""Round 11: how hard does the soft bridge behind the rear battery plate push? 2D elastic finite elements of its cut (x along the dart, y across),
large bending ignored (so it is a little on the hard side). CALCULATED. Soft plastic 95A: 10 to 50 MPa in the makers' sheets, 26 used so far.
The bridge: two legs on the wall, a leaf between them, a ridge in the middle of the leaf that the metal plate lies on, a collar at both sides of the plate.
kedge/.venv/bin/python kedge/round11/checks/cushion_fe.py"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
def k_of(tf=1.0, leg=2.2, W=13.2, side=1.6, ridge=(4.0, .5), depth=11.2, E=26., nu=.45, h=.1, coll=(9.6, .8), push=1.):
    H = leg + tf + max(ridge[1], coll[1]); nx, ny = int(round(H / h)), int(round(W / h)); X = (np.arange(nx) + .5) * h; Y = (np.arange(ny) + .5) * h - W / 2; x0 = leg + tf
    S = np.array([[(x < leg and abs(y) > W / 2 - side) or leg < x < x0 or (x0 < x < x0 + ridge[1] and abs(y) < ridge[0] / 2) or (x0 < x < x0 + coll[1] and abs(y) > coll[0] / 2) for y in Y] for x in X])
    n = lambda i, j: i * (ny + 1) + j; e = np.argwhere(S); el = np.array([[n(i, j), n(i + 1, j), n(i + 1, j + 1), n(i, j + 1)] for i, j in e])
    C = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]); K = np.zeros((8, 8)); q = 1 / 3 ** .5; Bs = []
    for a in (-q, q):
        for b in (-q, q):
            dN = np.array([[-(1 - b), (1 - b), (1 + b), -(1 + b)], [-(1 - a), -(1 + a), (1 + a), (1 - a)]]) / 4 * 2 / h; B = np.zeros((3, 8)); B[0, ::2] = dN[0]; B[1, 1::2] = dN[1]; B[2, ::2] = dN[1]; B[2, 1::2] = dN[0]
            K += B.T @ C @ B * h * h / 4 * depth; Bs.append(B)
    d = np.stack([2 * el, 2 * el + 1], 2).reshape(len(el), 8); N = 2 * (nx + 1) * (ny + 1)
    A = sp.coo_matrix((np.tile(K.ravel(), len(el)), (np.repeat(d, 8, 1).ravel(), np.tile(d, (1, 8)).ravel())), (N, N)).tocsr(); u = np.zeros(N); fix = np.ones(N, bool); fix[np.unique(d)] = False
    legs = [j for j in range(ny + 1) if abs(j * h - W / 2) >= W / 2 - side - 1e-6]
    for j in legs: fix[2 * n(0, j)] = True                          # the feet stand on the wall and may slide sideways
    it = int(round((leg + tf + ridge[1]) / h)); L = [j for j in range(ny + 1) if abs(j * h - W / 2) <= ridge[0] / 2 + 1e-6]
    for j in L: fix[2 * n(it, j)] = True; u[2 * n(it, j)] = -push
    fix[2 * n(it, ny // 2) + 1] = True
    fr = ~fix; u[fr] = sl.spsolve(A[fr][:, fr].tocsc(), -(A[fr][:, fix] @ u[fix])); F = -(A @ u)[[2 * n(it, j) for j in L]].sum()
    eps = max(np.abs(np.einsum('ij,ej->ei', B, u[d])[:, :2]).max() for B in Bs); splay = abs(u[2 * n(0, 0) + 1]); return F, eps, splay
if __name__ == "__main__":
    print("leaf | push per mm, soft plastic 10 / 26 / 50 MPa | squeezed 0.6 / 1.2 / 1.8 mm at 26 MPa | 1.2 at 50 MPa | stretch at 1.2 | feet spread at 1.2")
    for tf in (.8, 1.0, 1.2, 1.4, 1.6):
        k, s, sp_ = k_of(tf); print(" %.1f | %5.1f %5.1f %5.1f N/mm | %5.1f %5.1f %5.1f N | %5.1f N | %2.0f %% | %.2f mm" % (tf, k * 10 / 26, k, k * 50 / 26, .6 * k, 1.2 * k, 1.8 * k, 1.2 * k * 50 / 26, 120 * s, 1.2 * sp_))
