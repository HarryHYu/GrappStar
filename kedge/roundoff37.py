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

def round_spot(M, c, r=0.5, half=2.2, h=0.04, pad=None):
    pad = pad if pad is not None else r * 2 + 3 * h
    lo = np.asarray(c, float) - half - pad; n = np.ceil((2 * (half + pad)) / h).astype(int) * np.ones(3, int)
    S = _voxels(M, lo, n, h)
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
    from scipy.interpolate import RegularGridInterpolator
    ax = [lo[i] + (np.arange(n[i]) + 0.5) * h for i in range(3)]
    f = RegularGridInterpolator(ax, sdO, bounds_error=False, fill_value=-1.0)
    bb = [float(lo[k] + (i0[k] + 0.5) * h) for k in range(3)] + [float(lo[k] + (i1[k] + 0.5) * h) for k in range(3)]
    cutter = mf.Manifold.level_set(lambda x, y, z: float(f((x, y, z))) - EPS, bb, h * 1.25, 0.0)
    if cutter.is_empty():
        return M, dict(at=[round(float(v), 2) for v in c], removed_mm3=0.0, note="empty cutter")
    M2 = M - cutter
    return M2, dict(at=[round(float(v), 2) for v in c], removed_mm3=round(float(M.volume() - M2.volume()), 3), voxel_estimate_mm3=round(vol, 3))

def round_spots(m, spots, r=0.5, half=2.2, h=0.04):
    M = _man(m); rep = []
    for c in spots:
        M, rr = round_spot(M, c, r, half, h); rep.append(rr)
    return _tm(M), dict(r=r, half=half, h=h, spots=rep, removed_mm3=round(sum(x["removed_mm3"] for x in rep), 3))
