"""Deck as 1 mm cubes, half of it (y > 0, mirrored), stub axles in the ears held at the middle of the wheel.  python deck_fe.py
Cube corners and holes are stepped, so the peak at a corner is not exact: the table gives the peak and the value that 99.9 % of the part stays under."""
import shapely, scipy.sparse as sp, pypardiso
from cart import *
E, NU = 3000., .35
def solid():
    m = add(deck(), *[hole(5.9, (sx*XA, 77, R), (sx*XA, 103, R)) for sx in (-1, 1)]); x = np.arange(-LONG/2+.5, LONG/2); y = np.arange(.5, 103); z = np.arange(36.5, 60); V = np.zeros((len(x), len(y), len(z)), bool); X, Y = np.meshgrid(x, y, indexing="ij")
    for k, h in enumerate(z):
        p, _ = m.section([0, 0, 1], [0, 0, min(h, 59.4)+1e-3]).to_2D(to_2D=np.eye(4)); r = Polygon()
        for q in sorted((q for q in p.polygons_closed if q is not None), key=lambda q: -q.area): r = r.symmetric_difference(q.buffer(0))
        V[:, :, k] = shapely.contains_xy(r, X, Y)
    return V
def element():
    C = np.zeros((6, 6)); l, g = E*NU/(1+NU)/(1-2*NU), E/2/(1+NU); C[:3, :3] = l; C[range(3), range(3)] += 2*g; C[range(3, 6), range(3, 6)] = g; c = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); s = c*2-1
    def B(p):
        d = np.array([[s[a, i]*np.prod([(1+s[a, j]*p[j])/2 for j in range(3) if j != i]) for i in range(3)] for a in range(8)]); b = np.zeros((6, 24))
        for a in range(8): x, y, z = d[a]; b[:, 3*a:3*a+3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
        return b
    g_ = 3**-.5; P = [(a, b, c_) for a in (-g_, g_) for b in (-g_, g_) for c_ in (-g_, g_)]
    # inner bubble shapes (Wilson) so that one cube bends softly enough
    def G(p):
        b = np.zeros((6, 9))
        for i in range(3): d = [0, 0, 0]; d[i] = -4*p[i]; x, y, z = d; b[:, 3*i:3*i+3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
        return b
    K = sum(B(p).T@C@B(p) for p in P)/8; L = sum(G(p).T@C@B(p) for p in P)/8; H = sum(G(p).T@C@G(p) for p in P)/8; Q = -np.linalg.solve(H, L); return c, K+L.T@Q, [C@(B(p)+G(p)@Q) for p in s*1.]
V = solid(); c, K, S8 = element(); I = np.argwhere(V); n = np.array(V.shape)+1; ID = np.ravel_multi_index((I[:, None]+c[None]).transpose(2, 0, 1), n); u, ID = np.unique(ID, return_inverse=True); ID = ID.reshape(-1, 8); N = np.c_[np.unravel_index(u, n)]+np.array([-LONG/2, 0, 36]); D3 = (3*ID[:, :, None]+np.arange(3)).reshape(len(I), 24)
A = sp.coo_matrix((np.tile(K.ravel(), len(I)), (np.repeat(D3, 24, 1).ravel(), np.tile(D3, 24).ravel()))).tocsr()
wheel_ = np.abs(N[:, 1]-(HALF+.8+HUBH-WW/2-3)) < 6; low = wheel_ & (N[:, 1] == 95); fix = np.zeros(3*len(N), bool); fix[3*np.where(N[:, 1] == 0)[0]+1] = 1; fix[3*np.where(low)[0]+2] = 1; fix[3*np.where(low)[0]] = 1
F = np.zeros((3*len(N), 2)); top = (N[:, 2] == 60) & (np.abs(N[:, 1]-44) <= 4); F[3*np.where(top)[0]+2, 0] = -5*9.81*3/2/top.sum(); eye = (np.hypot(N[:, 0]-TIE[0], N[:, 2]-TIE[1]) < 5) & (N[:, 0] > TIE[0]+1.5) & (N[:, 1] <= 5); F[3*np.where(eye)[0], 1] = 147/2/eye.sum()
f = np.where(~fix)[0]; Kf = A[f][:, f].tocsr(); U = np.zeros_like(F); U[f] = pypardiso.spsolve(Kf, F[f]); print(f"{len(I)} cubes, {len(f)} unknowns, rest {abs(Kf@U[f]-F[f]).max():.1e} N")
cen = I+.5+np.array([-LONG/2, 0, 36])
for j, t in enumerate(("5 kg with a jerk of 3 (147 N) on the deck", "147 N (15 kg, the stop of the sand test) at the eye, no load")):
    s = np.stack([U[D3, j]@M.T for M in S8], 1); T_ = s[..., [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(len(I), 8, 3, 3); p = np.linalg.eigvalsh(T_)[..., 2].max(1); zz = s[..., 2].max(1); ok = cen[:, 1] < 86; o = np.argmax(np.where(ok, p, 0)); a = np.argmax(np.where(ok, zz, 0))
    print(f"{t}: moves {np.linalg.norm(U.reshape(-1, 3, 2)[..., j], axis=1).max():.2f} mm; pull along the layers at most {p[o]:.0f} MPa at {cen[o]}, 99.9 % under {np.quantile(p[ok], .999):.0f}; across the layers at most {zz[a]:.0f} MPa at {cen[a]}, 99.9 % under {np.quantile(zz[ok], .999):.0f}")
