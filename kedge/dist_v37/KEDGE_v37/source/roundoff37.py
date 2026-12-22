"""v37 round 4 (review N8): round off a few acute outer edges on a part's PRINT MESH where neither the kernel's chamfer (it failed on the
faceted CAD there) nor edgefix37's mesh chamfer (one side face under 0.25 wide) can reach them.

Method: a local morphological OPENING of the solid with a ball of radius r inside a small box round each spot: erode by r, dilate by r
(exact Euclidean distance transforms on a voxel grid, voxel h). Every convex edge sharper than the ball becomes a round of radius r,
every fin thinner than 2r goes; flat and concave surfaces are untouched (within h). What the opening removes (plus the air next to
it) becomes a cutter mesh (manifold's level set of its signed distance) that is subtracted from the print mesh, so the rest of the
mesh is left exactly as it was. Like edgefix37, the STL / 3MF / npz carry it, the STEP (CAD solid) does not.

  round_spots(mesh, spots, r=0.5, half=2.2, h=0.04) -> (mesh, report)      spots: [(x, y, z), ...] in the part's own frame"""
import numpy as np, trimesh, manifold3d as mf, shapely
from scipy import ndimage

def _man(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
def _tm(M):
    o = M.to_mesh(); return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=False)

def _voxels(M, lo, n, h):
    """inside/outside of manifold M on the grid lo + (i + 0.5) h, by slicing it at each z and testing the xy points in the section"""
    xs = lo[0] + (np.arange(n[0]) + 0.5) * h; ys = lo[1] + (np.arange(n[1]) + 0.5) * h
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    V = np.zeros(n, bool)
    for k in range(n[2]):
        z = lo[2] + (k + 0.5) * h
        cs = M.slice(z)
        polys = cs.to_polygons()
        if not polys: continue
        # even-odd fill of all the loops (the section's contours, holes included)
        inside = np.zeros(X.shape, bool)
        for p in polys:
            if len(p) < 3: continue
            inside ^= shapely.contains_xy(shapely.Polygon(p), X, Y)
        V[:, :, k] = inside
    return V

def _lookup(sd, lo, h, i0, i1, n):
    """trilinear lookup of the distance grid sd, written out (round 6: the level set asks for one point at a time, a few 100 000 of them;
    scipy's interpolator took about 100 us a point, this 1)"""
    a0 = np.maximum(i0 - 3, 0); a1 = np.minimum(i1 + 5, n); sub = sd[a0[0]:a1[0], a0[1]:a1[1], a0[2]:a1[2]]
    n0, n1, n2 = sub.shape; D = sub.ravel().tolist(); s0, s1 = n1 * n2, n2; ih = 1.0 / h
    ox, oy, oz = (float(lo[k] + (a0[k] + 0.5) * h) for k in range(3))
    def f(x, y, z):
        u = (x - ox) * ih; v = (y - oy) * ih; w = (z - oz) * ih
        a = int(u); b = int(v); c_ = int(w)
        if u < 0 or v < 0 or w < 0 or a >= n0 - 1 or b >= n1 - 1 or c_ >= n2 - 1: return -1.0
        u -= a; v -= b; w -= c_; q = a * s0 + b * s1 + c_; w1 = 1.0 - w
        return ((1 - u) * ((1 - v) * (D[q] * w1 + D[q + 1] * w) + v * (D[q + s1] * w1 + D[q + s1 + 1] * w))
                + u * ((1 - v) * (D[q + s0] * w1 + D[q + s0 + 1] * w) + v * (D[q + s0 + s1] * w1 + D[q + s0 + s1 + 1] * w)))
    return f

def fill_spot(M, c, r=0.6, half=2.6, h=0.05):
    """a local CLOSING (round 6): notches and steps narrower than 2 r inside the box are filled flush (a chewed corner); round_spot after it"""
    pad = r * 2 + 3 * h
    lo = np.asarray(c, float) - half - pad; n = np.ceil((2 * (half + pad)) / h).astype(int) * np.ones(3, int)
    crop = mf.Manifold.cube([float(v) * h + 2.0 for v in n], False).translate([float(v) - 1.0 for v in lo])
    S = _voxels(M ^ crop, lo, n, h)
    G = ndimage.distance_transform_edt(~S) * h <= r
    C = ndimage.distance_transform_edt(G) * h > r
    inner = np.zeros(n, bool); k0 = int(round(pad / h)); inner[k0:-k0, k0:-k0, k0:-k0] = True
    add = ndimage.binary_opening(C & ~S & inner, structure=np.ones((2, 2, 2), bool))
    if add.sum() < 4: return M, 0.0
    sdC = (ndimage.distance_transform_edt(~C) - ndimage.distance_transform_edt(C)) * h
    ii = np.argwhere(add); m_ = int(np.ceil(0.5 / h)); i0 = np.maximum(ii.min(0) - m_, k0); i1 = np.minimum(ii.max(0) + m_, n - k0 - 1)
    f = _lookup(sdC, lo, h, i0, i1, n)
    bb = [float(lo[k] + (i0[k] + 0.5) * h) for k in range(3)] + [float(lo[k] + (i1[k] + 0.5) * h) for k in range(3)]
    plug = mf.Manifold.level_set(lambda x, y, z: -f(x, y, z) - 1.0 * h, bb, h * 1.25, 0.0)
    M2 = M + plug
    return M2, float(M2.volume() - M.volume())

def round_spot(M, c, r=0.5, half=2.2, h=0.04, pad=None):
    pad = pad if pad is not None else r * 2 + 3 * h
    lo = np.asarray(c, float) - half - pad; n = np.ceil((2 * (half + pad)) / h).astype(int) * np.ones(3, int)
    crop = mf.Manifold.cube([float(v) * h + 2.0 for v in n], False).translate([float(v) - 1.0 for v in lo])   # only the material round the spot (round 6: 10 x faster)
    S = _voxels(M ^ crop, lo, n, h)
    din = ndimage.distance_transform_edt(S) * h
    E = din > r
    dout = ndimage.distance_transform_edt(~E) * h
    O = dout <= r                                                     # the opened solid
    inner = np.zeros(n, bool); k0 = int(round(pad / h)); inner[k0:-k0, k0:-k0, k0:-k0] = True
    rem = S & ~O & inner
    rem = ndimage.binary_opening(rem, structure=np.ones((2, 2, 2), bool))  # no single-voxel speckle (surface noise)
    vol = float(rem.sum()) * h ** 3
    if vol < 4 * h ** 3:
        return M, dict(at=[round(float(v), 2) for v in c], removed_mm3=0.0)
    # the cutter: inside a box round what the opening removes, everything more than EPS outside the opened solid. Where the opening
    # changed nothing, the grown solid contains the part's own surface (EPS > the grid's error), so nothing else is touched; the round
    # meets the untouched faces at a shallow angle (about 30 deg at EPS 0.075)
    EPS = 1.5 * h
    sdO = (ndimage.distance_transform_edt(~O) - ndimage.distance_transform_edt(O)) * h          # + outside the opened solid
    ii = np.argwhere(rem); i0, i1 = ii.min(0), ii.max(0)
    m_ = int(np.ceil(0.5 / h))
    i0 = np.maximum(i0 - m_, k0); i1 = np.minimum(i1 + m_, n - k0 - 1)
    f = _lookup(sdO, lo, h, i0, i1, n)
    bb = [float(lo[k] + (i0[k] + 0.5) * h) for k in range(3)] + [float(lo[k] + (i1[k] + 0.5) * h) for k in range(3)]
    cutter = mf.Manifold.level_set(lambda x, y, z: f(x, y, z) - EPS, bb, h * 1.25, 0.0)
    if cutter.is_empty():
        return M, dict(at=[round(float(v), 2) for v in c], removed_mm3=0.0, note="empty cutter")
    M2 = M - cutter
    return M2, dict(at=[round(float(v), 2) for v in c], removed_mm3=round(float(M.volume() - M2.volume()), 3), voxel_estimate_mm3=round(vol, 3))

def round_spots(m, spots, r=0.5, half=2.2, h=0.04, fill=()):
    M = _man(m); rep = []; filled = 0.0
    for c in fill:
        M, v = fill_spot(M, c); filled += v
    for c in spots:
        M, rr = round_spot(M, c, r, half, h); rep.append(rr)
    return _tm(M), dict(r=r, half=half, h=h, spots=rep, filled_mm3=round(filled, 3), removed_mm3=round(sum(x["removed_mm3"] for x in rep), 3))
