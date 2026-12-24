"""How much twist the launcher's crank extension can take with a groove for the crank's tongue. CALCULATED: the soap film sum (Prandtl) on the cross section, 0.1 mm cells,
sharp steps smeared over 0.3 mm. 36 N at the handle x 110 mm = 4.0 N m: three springs, the hardest push (ATTACK_LAUNCHER_2).  /tmp/v2/bin/python extension_twist.py > out/extension_twist.txt"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
h = .1; g = np.arange(-11, 11 + h/2, h); X, Y = np.meshgrid(g, g); T = 36*110.
AF = 17.0
hexa = np.all([X*np.cos(a) + Y*np.sin(a) <= AF/2 + 1e-9 for a in np.radians(np.arange(6)*60 + 30.)], 0)
def notch(deg, wide, r):                                       # a pocket in one flat: from x -wide to +0.6 beside the flat's middle, down to r
    a = np.radians(deg); d, t = X*np.cos(a) + Y*np.sin(a), -X*np.sin(a) + Y*np.cos(a)
    return (d > r) & (t > -wide) & (t < .6)
def stress(m):
    n = -np.ones(m.shape, int); n[m] = np.arange(m.sum()); N = m.sum(); I, J, V = [np.arange(N)], [np.arange(N)], [np.full(N, 4.)]
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        q = np.roll(n, s, ax)[m]; k = q >= 0; I.append(np.arange(N)[k]); J.append(q[k]); V.append(-np.ones(k.sum()))
    f = np.zeros(m.shape); f[m] = sl.spsolve(sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J)))), np.full(N, 2*h*h))
    K = 2*f.sum()*h*h; gy, gx = np.gradient(f, h); s = np.hypot(gx, gy); s[~m] = 0
    from scipy.ndimage import uniform_filter, binary_erosion
    s = uniform_filter(s, 3)*binary_erosion(m, iterations=1)
    return s.max()/K*T
print("cross section of the extension's six sided end            twist MPa   x 1.73 = pull MPa   factor of 15 MPa across the layers")
six = np.arange(6)*60 + 30.
for nm, m in (("six sides, 17 mm, no groove (today)", hexa),
              ("groove all round to 7.25 (like the winch shaft)", X**2 + Y**2 <= 7.25**2),
              ("pocket in each of the six flats, down to 7.45", hexa & ~np.any([notch(a, 5.6, 7.45) for a in six], 0)),
              ("pocket in two opposite flats, down to 7.45", hexa & ~np.any([notch(a, 5.6, 7.45) for a in (90, 270)], 0)),
              ("one pocket", hexa & ~notch(90, 5.6, 7.45))):
    s = stress(m); print(f"{nm:55s} {s:7.1f} {1.73*s:14.1f} {15/1.73/s:18.1f}")
