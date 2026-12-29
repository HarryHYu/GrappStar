"""Printable drill of a candidate shape: today's motor sleeve and shaft hole (cut from the print file of today's drill, up to 36 mm from its base) with the new thread on top.
python make_stl.py NAME today_left.stl OUT_L.stl OUT_R.stl     (right drill = mirror image)"""
import sys, numpy as np, manifold3d as m3, fast_simplification
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt
import drill as D

def read(fn):
    d = open(fn, "rb").read(); n = int(np.frombuffer(d[80:84], "<u4")[0]); t = np.frombuffer(d[84:84 + 50 * n], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])["v"].astype(float)
    v, i = np.unique(t.reshape(-1, 3).round(4), axis=0, return_inverse=True); return v, i.reshape(-1, 3)
def solid(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
def write(fn, v, f):
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]); rec["n"] = n; rec["v"] = t
    open(fn, "wb").write(b"drill".ljust(80) + np.uint32(len(t)).tobytes() + rec.tobytes())
def bore(s): return np.where(s >= 57, 3.4, np.where(s >= 51.4, 2.5, np.where(s >= 10.4, 1.55, np.clip(1.55 * (s - 9.0) / 1.4, 0, None))))     # today's hole for shaft, nut and insert

if __name__ == "__main__":
    name, today, outL, outR = sys.argv[1:5]; p = D.params(name); p["shank_at"] = 200.0
    bv, bf = read(today); c = (bv.min(0) + bv.max(0)) / 2; bv = bv - [c[0], c[1], 0]; H_ = bv[:, 2].max()                      # base at z = 0, point up
    base = solid(bv, bf); assert base.status() == m3.Error.NoError, base.status()
    base = base ^ m3.Manifold.cube((40, 40, 36.0)).translate((-20, -20, -1e-3))
    h = 0.2; x = np.arange(-12, 12 + h / 2, h); s = np.arange(-1.0, 60.0 + h / 2, h); X, Y, S = np.meshgrid(x, x, s, indexing="ij")
    m = D.inside(p, X, Y, S); r = np.hypot(X, Y); core = np.hypot(X, Y) <= bore(S) + 1.6
    m |= core & (S >= 10.4) & (S <= 58.2); m &= S <= 58.2; m &= ~((r < bore(S)) & (S >= 9.0)); m[0] = m[-1] = False; m[:, 0] = m[:, -1] = False; m[:, :, 0] = m[:, :, -1] = False
    d = (distance_transform_edt(~m) - distance_transform_edt(m) + np.where(m, 0.5, -0.5)) * h      # a signed distance gives smooth faces
    v, f, _, _ = marching_cubes(d.astype(np.float32), 0.0, spacing=(h, h, h)); v += [x[0], x[0], s[0]]; v[:, 2] = H_ - v[:, 2]
    t = v[f]; vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    if vol < 0: f = f[:, ::-1]
    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), 1 - 9000 / len(f))
    new = solid(v, f); assert new.status() == m3.Error.NoError, new.status()
    u = base + new; parts = u.decompose(); u = max(parts, key=lambda q: q.volume()); print("pieces", len(parts), "volumes", [round(q.volume(), 1) for q in parts][:5])
    me = u.to_mesh(); V = np.asarray(me.vert_properties)[:, :3].astype(float); F = np.asarray(me.tri_verts).astype(int)
    write(outL, V, F); R = V.copy(); R[:, 1] = -R[:, 1]; write(outR, R, F[:, ::-1]); b = V.max(0) - V.min(0); print("size mm", b.round(2), "triangles", len(F), "volume cm3", round(u.volume() / 1000, 2))
