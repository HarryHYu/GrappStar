"""Where can two thin wires leave the plastic dart?  Free room between body and belly cover, from the motor holder's slot to the tail.  python cable.py -> cable.txt
A ball of 1.7 mm (one wire of 1.2 with play) is moved in steps of 0.4 mm; parts of the drawing kedge/out37."""
import sys, os, numpy as np, trimesh; from scipy import ndimage as nd; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dart_one_evening")); from paths import M
from shapely.geometry import Polygon; import shapely
H = .4; X = np.arange(16, 168, H); Y = np.arange(-24, 24, H); Z = np.arange(-24, 22, H); V = np.zeros((len(X), len(Y), len(Z)), bool); yy, zz = np.meshgrid(Y, Z, indexing="ij")
def fill(n):
    m = M(n)
    for i, x in enumerate(X):
        if not m.bounds[0][0] < x+1e-3 < m.bounds[1][0]: continue
        s = m.section([1, 0, 0], [x+1e-3, 0, 0])
        if s is None: continue
        p = Polygon()
        for q in sorted((Polygon(d[:, 1:]).buffer(0) for d in s.discrete if len(d) > 3), key=lambda q: -q.area): p = p.symmetric_difference(q)
        V[i] |= shapely.contains_xy(p, yy, zz)
for n in ("frame", "leg_carrier", "n20_leg", "deck", "deck2", "hatch", "cover_top", "cover_belly", "tail_plate", "coupler_L", "coupler_R"): fill(n)
o = []
for d in (1.3, 1.7, 2.6):
    r = d/2/H; k = np.ceil(r).astype(int); g = np.mgrid[-k:k+1, -k:k+1, -k:k+1]; free = ~nd.binary_dilation(V, structure=(g**2).sum(0) <= r*r); lab, n = nd.label(free, structure=np.ones((3, 3, 3)))
    ix = lambda x, y, z: (np.abs(X-x).argmin(), np.abs(Y-y).argmin(), np.abs(Z-z).argmin()); out = lab[ix(166.5, 0, -10)]
    sl = [(x, y, z) for x in np.arange(33, 46, .8) for y in np.arange(-6, 6.1, .8) for z in np.arange(-19, -8, .8) if free[ix(x, y, z)]]; ok = {lab[ix(*p)] for p in sl}; o.append(f"ball {d} mm: room at the holder {len(sl)} points, joined to the outside at the tail: {out in ok}")
    if out in ok:
        from collections import deque; tail = lab == out; belly = tail.copy(); belly[:, :, Z > -4] = False; l2, _ = nd.label(belly, structure=np.ones((3, 3, 3))); a = {l2[ix(*p)] for p in sl if belly[ix(*p)]}-{0}; b = l2[ix(158., 0, -10)] if belly[ix(158., 0, -10)] else -1; o.append(f"   and only through the battery bay, below z = -4: {b in a or l2[ix(166.5, 0, -10)] in a}")
print("\n".join(o)); open("cable.txt", "w").write("\n".join(o)+"\n")
# two wires at the same time: lay the first (1.3 mm) on its shortest way, block it, look for a second way
from collections import deque
r = 1.3/2/H; k = np.ceil(r).astype(int); g = np.mgrid[-k:k+1, -k:k+1, -k:k+1]; ball = (g**2).sum(0) <= r*r; free = ~nd.binary_dilation(V, structure=ball); free[:, :, Z > -4] = False
def way(fr):
    st = [ix(*p) for p in sl if fr[ix(*p)]]; prev = {s: None for s in st}; q = deque(st); goal = np.abs(X-166).argmin()
    while q:
        c = q.popleft()
        if c[0] >= goal: p = []; [p.append(c) or None]; 
        if c[0] >= goal:
            while prev[c] is not None: c = prev[c]; p.append(c)
            return p[::-1]
        for d in ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0)):
            n = (c[0]+d[0], c[1]+d[1], c[2]+d[2])
            if 0 <= n[0] < fr.shape[0] and 0 <= n[1] < fr.shape[1] and 0 <= n[2] < fr.shape[2] and fr[n] and n not in prev: prev[n] = c; q.append(n)
a = way(free); B = np.zeros_like(free); [B.__setitem__(c, True) for c in a]; k2 = np.ceil(2*r).astype(int); g = np.mgrid[-k2:k2+1, -k2:k2+1, -k2:k2+1]; b = way(free & ~nd.binary_dilation(B, structure=(g**2).sum(0) <= 4*r*r)); t = f"first wire: way of {len(a)*H:.0f} mm; second wire beside it: {'way of %.0f mm' % (len(b)*H) if b else 'NO ROOM'}"
for n, p in (("first", a), ("second", b or [])): t += f"\n   {n}: "+", ".join(f"x {X[c[0]]:.0f} y {Y[c[1]]:.0f} z {Z[c[2]]:.0f}" for c in p[::max(1, len(p)//9)])
print(t); open("cable.txt", "a").write(t+"\n")
