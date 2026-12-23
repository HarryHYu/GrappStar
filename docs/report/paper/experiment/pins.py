"""Prints for the test: 4 plain pegs and 4 screws, as STL, lying on their flat side. Needs numpy, trimesh, manifold3d.
Every pin: point at x = 0, ground line where the thick part ends, 12 mm free neck for the cord, six sided end for the handle."""
import math, os, sys
import numpy as np, trimesh, manifold3d as m3
from design import *
HERE = os.path.dirname(os.path.abspath(__file__)); TIP = 0.9                # the point is TIP x outside width long
def body(shape, w, L):
    ro, rc, p, tip = w / 2, CORE[w] / 2, PITCH[w], TIP * w; crest, root = .20 * p, .42 * p; n = 18; xs = np.r_[np.linspace(0, L, int(L / p * n) + 1)]; rows = []
    for x in xs:
        k = min(1, .04 + .96 * x / tip); R, r = ro * k, (rc if shape == "screw" else ro) * k; h = R - r
        if shape == "peg": s = np.linspace(-p / 2, p / 2, 49)[:-1]; q = np.full(48, R)
        else: s = np.linspace(-p / 2, p / 2, 49)[:-1]; q = r + h * np.clip((root / 2 - abs(s)) / (root / 2 - crest / 2), 0, 1)   # thread seen along the pin
        th = (x + s) / p * 2 * math.pi; rows.append(np.c_[np.full(48, x), q * np.cos(th), q * np.sin(th)])
    V = np.array(rows); a, c, _ = V.shape; F = []; i = np.arange(c); j = np.roll(i, -1)
    for t in range(a - 1): F += [np.c_[i, j, j + c] + t * c, np.c_[i, j + c, i + c] + t * c]
    V = np.vstack([V.reshape(-1, 3), [(0, 0, 0), (L, 0, 0)]]); e = (a - 1) * c; F += [np.c_[np.full(c, a * c), j, i], np.c_[np.full(c, a * c + 1), i + e, j + e]]
    t = trimesh.Trimesh(V, np.vstack(F), process=False); t.invert() if t.volume < 0 else None
    return m3.Manifold(m3.Mesh64(np.asarray(t.vertices, np.float64), np.asarray(t.faces, np.uint64)))
def pin(shape, w, L):
    X = lambda m: m.rotate((0, 90, 0)); rc = NECK_D / 2
    s = body(shape, w, L) + X(m3.Manifold.cylinder(NECK + 1, rc, rc, 96)).translate((L - .5, 0, 0)) + X(m3.CrossSection.circle(HEX / math.sqrt(3), 6).rotate(30).extrude(HEX_L)).translate((L + NECK, 0, 0))
    s = s.trim_by_plane((0, 0, 1), -FLAT[w]); return s.translate((0, 0, FLAT[w]))
def on_plate(k, L, w):
    """place of pin number k on the bed: two columns, four rows"""
    return (18 if L == 100 else 162, 60 + 36 * k)
if __name__ == "__main__":
    sys.path.insert(0, os.path.join(HERE, *[".."] * 4, "kedge")); from cleanmesh import write_3mf; plate = {}
    os.makedirs(os.path.join(HERE, "pins"), exist_ok=True)
    for shape in SHAPES:
        for w in WIDTHS:
            for L in DEPTHS:
                m = pin(shape, w, L); assert m.status() == m3.Error.NoError; g = m.to_mesh64() if hasattr(m, "to_mesh64") else m.to_mesh()
                t = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts); v = t.vertices; v = v[v[:, 0] <= L + .01]; b = np.array([v.min(0), v.max(0)])
                name = f"{shape}_{w}x{L}"; k = 2 * SHAPES.index(shape) + WIDTHS.index(w); u = t.copy(); u.apply_translation((*on_plate(k, L, w), 0)); plate[name] = u; t.export(os.path.join(HERE, "pins", name + ".stl"))
                print(f"{name:14s} watertight {t.is_watertight}  parts {len(m.decompose())}  thick part {b[0][0]:.1f} to {b[1][0]:.1f} long, {b[1][1]-b[0][1]:.2f} wide, {b[1][2]:.2f} high; whole {t.extents.round(1)}  {t.volume*1.24e-3:.0f} g PLA solid")
    write_3mf(plate, os.path.join(HERE, "pins", "ALL_EIGHT_PINS_plate_PLA.3mf"))
