"""BOOK_1: ways and balance in the order of the BOOK (rear rail and gears first, front rail a night later). Print meshes, rail frame (u forward, y left, w up)."""
from common import *
def M(n):
    return T(np.array(PART[n]["place"], float), model(n))
J = {j["name"]: j for j in ASM["joints"]}
def R(n, base): return T(base @ np.array(PART[n]["place"], float), model(n))
def tr(u=0, y=0, w=0): m = np.eye(4); m[:3, 3] = u, y, w; return m
def ry(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); m = np.eye(4); m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c; return m
def big(a): return R("launch_big_gear", tr(82.75) @ ry(a))
drive, sleeve = M("launch_drive_gear"), M("launch_sleeve")
stub, sr, sl, rr, rf = (M(n) for n in ("launch_gear_stub", "launch_side_r", "launch_side_l", "launch_rail_rear", "launch_rail_front"))
sp = [M("launch_spacer_big"), M("launch_spacer_drive")]
def sweep(mov, fixed, path, n=60):
    """largest overlap on the way; path: points (u, y, w) from the place outwards"""
    worst = (0, None)
    for a, b in zip(path, path[1:]):
        for t in np.linspace(0, 1, n):
            p = np.array(a) * (1 - t) + np.array(b) * t; m = mov.translate(tuple(map(float, p)))
            for k, f in fixed.items():
                v = (m ^ f).volume()
                if v > worst[0]: worst = (v, (k, np.round(p, 1).tolist()))
    return "free" if worst[0] < 1 else f"BLOCKED, {worst[0]:.0f} mm3 by {worst[1][0]} at u, y, w {worst[1][1]}"
if __name__ == "__main__":
    print("angle of the big gear with its gap up into the rail:")
    best = min(range(0, 360, 4), key=lambda a: (big(a) ^ Manifold.cube((60, 14, 20)).translate((53, -7, 46.5))).volume())
    print("  ", best)
    F = {"right plate": sr, "rear rail": rr, "gear axle": stub, "big gear": big(best), "drive gear": drive, "sleeve": sleeve}
    nogear = {k: F[k] for k in ("right plate", "rear rail")}
    print("page 17, step 2: front rail into the right plate")
    print("   straight from the left, gears in:   ", sweep(rf, F, [(0, 0, 0), (0, 70, 0)]))
    print("   straight from the left, no gears:   ", sweep(rf, nogear, [(0, 0, 0), (0, 70, 0)]))
    for off in (5.6, 6.0, 7.0, 8.0): print(f"   {off} mm to the left, then straight up: ", sweep(rf, F, [(0, 0, 0), (0, off, 0), (0, off, 90)]))
    for off in (5.6, 7.0): print(f"   {off} mm to the left, then forward:     ", sweep(rf, F, [(0, 0, 0), (0, off, 0), (140, off, 0)]))
    F2 = dict(F); F2["front rail"] = rf; F2["big ring"] = sp[0]; F2["drive ring"] = sp[1]
    print("   left plate on again afterwards:     ", sweep(sl, F2, [(0, 0, 0), (0, 70, 0)]))
