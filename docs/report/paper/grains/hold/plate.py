"""box shaped tools as tables for hold.cpp. x = down from a point 32 mm above the ground"""
import numpy as np
def box(name, a0, a1, wy, wz, h=.5):
    lo = np.array([a0 - 8, -wy/2 - 8, -wz/2 - 8]); n = np.ceil((np.array([a1 + 8, wy/2 + 8, wz/2 + 8]) - lo) / h).astype(int) + 1; X = np.stack(np.meshgrid(*[lo[k] + h * np.arange(n[k]) for k in range(3)], indexing="ij"), -1)
    q = np.abs(X - [(a0 + a1) / 2, 0, 0]) - np.array([(a1 - a0) / 2, wy / 2, wz / 2]); d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0)
    with open(name, "wb") as f: np.array(n, np.int32).tofile(f); np.array([*lo, h], np.float64).tofile(f); d.astype(np.float32).tofile(f)
for z in (20, 30, 40): box(f"plate{z}.sdf", 10, 32 + z, 30, 3)       # upright plate 30 mm wide, dragged level
box("flat60.sdf", 32 + 60, 32 + 63, 30, 30); box("flat30.sdf", 32 + 30, 32 + 33, 30, 30)     # flat square plate 30 x 30, pulled up
