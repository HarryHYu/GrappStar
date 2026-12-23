"""Places in the print meshes that wait for a bought part nobody has measured: how much room is really there?"""
from common import *
def W(n): return T(np.array(PART[n]["place"], float), model(n))
def inside(s, z, x=None, y=None, start=0.0):
    """free width at height z along x (y given) or along y (x given), starting from a free point"""
    cs = s.slice(z); L = 400; e = 0.02
    if y is not None: line = CrossSection.square((L, e)).translate((-L / 2, y)); k = 0
    else: line = CrossSection.square((e, L)).translate((x, -L / 2 + 50)); k = 1
    iv = sorted((p[:, k].min(), p[:, k].max()) for p in (cs ^ line).to_polygons())
    lo = max([b for a, b in iv if b <= start], default=None); hi = min([a for a, b in iv if a >= start], default=None)
    return lo, hi, (None if lo is None or hi is None else round(hi - lo, 2))
d = W("frame_deck_1"); print("deck tile box", np.round(d.bounding_box(), 1)); top = -165
for z in (0.3, 1.5, 2.5, 5.5, 8): print(f"Jetson rim, {z} above the deck: along y at x -30, 25:", inside(d, top + z, x=-30, start=0), inside(d, top + z, x=25, start=0), "| along x at y -54, 0, 47:", inside(d, top + z, y=-54, start=0), inside(d, top + z, y=0, start=0), inside(d, top + z, y=47, start=0))
print("\nJetson as a plain box 90.5 x 103, different heights: what does it touch?")
main = {j["name"]: j["origin"] for j in ASM["joints"]}
def world(n):
    if PART[n]["joint"] == "launch_rail":
        c, s_ = np.cos(np.radians(34)), np.sin(np.radians(34)); R = np.array([[c, 0, -s_, 0], [0, 1, 0, 140.], [s_, 0, c, 0], [0, 0, 0, 1]])
        return T(R @ np.array(PART[n]["place"], float), model(n))
    if n in ("drum_coupler", "motor_pinion"):
        o = main["motor_pinion"] if n == "motor_pinion" else (0, 0, 0)
        return T(np.array([[1, 0, 0, o[0]], [0, 0, 1, 0], [0, -1, 0, o[2]], [0, 0, 0, 1.]]), model(n))
    return W(n)
near = {n: world(n) for n in ("motor_plate", "winch_bracket", "drum_coupler", "launch_side_r", "launch_side_l", "motor_pinion", "frame_ebay")}
box = lambda h, i=0: Manifold.cube((90.5 - 2 * i, 103.0 - 2 * i, h)).translate((-43.2 + i, -55.0 + i, top + 0.01))
for h in (20, 22, 24, 26, 28, 30, 35, 38): print(f"  {h} mm high:", {n: round((box(h) ^ s).volume(), 1) for n, s in near.items() if (box(h) ^ s).volume() > .5} or "free")
b = near["motor_plate"] ^ box(35); print("  motor plate inside a 35 mm high box: x, y, z above deck", np.round(np.array(b.bounding_box()) - np.array([0, 0, top, 0, 0, top]), 1) if b.volume() else None)
print("check of the places, height above the deck of the lowest point over the Jetson's area:")
area = Manifold.cube((90.5, 103.0, 300)).translate((-43.2, -55.0, top + 0.01))
for n, s in near.items():
    q = s ^ area
    if q.volume() > 1: print(f"  {n:16s} {q.bounding_box()[2] - top:6.1f} mm")
