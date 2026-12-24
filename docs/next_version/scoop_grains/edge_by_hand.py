"""How deep does the 140 g scoop press its own nose into dry sand, and what would a kitchen scale read? Push from below = K x weight of the pushed away sand. Law and K: Kang and others 2018 (123 for quartz sand of 36.5 degrees, about 58 for grains of 32 degrees). Also: does it stand by itself on nose and line end? python edge_by_hand.py"""
from scoop import *
from scipy.optimize import brentq
f, M, J, eye, V, p, c = body(.8125, .5, 1.); nose = (np.array([p["L"], 0, 0]) - c) * 1e-3; m0 = trimesh.load(f); m0.apply_scale(1e-3); near = np.linalg.norm(m0.vertices - eye, axis=1) < .02; tip = np.linalg.norm(m0.vertices - nose, axis=1) < .004
def pose(a): m = m0.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(a), [0, 1, 0])); v = m.vertices; return m, v[tip][:, 0].mean(), v[tip][:, 2].min(), v[near][:, 2].min()
def push(m, x, z, h):
    q = trimesh.intersections.slice_mesh_plane(m, [0, 0, -1], [0, 0, z + h], cap=True); k = [b for b in q.split(only_watertight=False) if abs(b.centroid[0] - x) < .05]; return sum(abs(b.volume) for b in k) * 1680 * 1e3
m, x, z, e = pose(52.); print(f"flat hard ground: blade {52} degrees steep, line end {1e3 * (e - z):.0f} mm higher than the nose, balance point {x * 1e3:.0f} mm behind the nose: {'falls back' if x > 0 else 'stands'}")
for h in (.005, .01, .02): g = push(m, x, z, h); print(f"nose {h * 1e3:.0f} mm in: {58 * g:.0f} to {123 * g:.0f} g")
for K in (58, 123): print(f"K {K}: its own {M * 1e3:.0f} g press the nose {1e3 * brentq(lambda h: K * push(m, x, z, h) - M * 1e3, .003, .035):.0f} mm in")
