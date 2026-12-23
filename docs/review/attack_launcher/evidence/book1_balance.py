"""BOOK_1: where is the balance point without the deck? Feet of the side plates: is it between front and rear edge, how hard may one push?"""
from book1_order import *
c, s = np.cos(np.radians(34)), np.sin(np.radians(34)); RW = np.array([[c, 0, -s, 0], [0, 1, 0, 0], [s, 0, c, 0], [0, 0, 0, 1.]])
def cm(sol, rho=1.24e-6):
    g = sol.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts)); return t.volume * rho, t.center_mass
def total(items): 
    ms = [cm(x) if not isinstance(x, tuple) else x for x in items]; m = sum(a for a, _ in ms); return m, sum(a * np.array(b) for a, b in ms) / m
foot = T(RW, sr); z0 = foot.bounding_box()[2]; f = foot ^ Manifold.cube((600, 200, 6)).translate((-300, -100, z0)); fb = f.bounding_box()
Wd = np.array(np.linalg.inv(RW))
wf = M("winch_frame") if False else T(np.linalg.inv(RW) @ tr(0, -140, 0) @ np.array(PART["winch_frame"]["place"]), model("winch_frame"))
def win(n): j = J[PART[n]["joint"]]; m = np.array(j["base"], float); m[:3, 3] = j["origin"]; return T(np.linalg.inv(RW) @ tr(0, -140, 0) @ m, model(n))
winch = [wf] + [win(n) for n in ("winch_drum", "winch_collar", "winch_shaft")]
brg = [(0.11, (82.75, -1.5, 0)), (0.11, (0, 9.5, 0))]
core = [sr, sl, rr, stub, big(0), drive, sleeve, *sp, *brg]
sled = lambda d: [M("launch_carriage").translate((-d, 0, 0)), M("launch_carriage_yoke").translate((-d, 0, 0))]
crank = [(0.10, (0, 100, 0))]
print("feet touch from x", round(fb[0]), "to", round(fb[3]), "mm")
for nm, it in (("plate 6, no sled", core + crank), ("plate 6, sled drawn right back, no yoke", core + crank + [sled(241)[0]]), ("plate 6 with the winch on", core + crank + winch), ("plate 7, sled at the front", core + crank + winch + [rf] + sled(0)),
               ("plate 7, sled drawn back", core + crank + winch + [rf] + sled(241)), ("plate 7, before the winch", core + [rf] + sled(0)), ("plate 7, right plate + rails + gears, left plate off", [sr, rr, rf, stub, big(0), drive, sleeve, *brg])):
    m, p = total(it); q = RW[:3, :3] @ p; h = q[2] - z0
    print(f"  {nm:52s} {m:4.2f} kg, balance x {q[0]:5.0f}, y {q[1]:4.0f}: {q[0]-fb[0]:4.0f} mm to the rear edge, {fb[3]-q[0]:4.0f} to the front; push at the crank handle's lowest point (level) that tips it {min(q[0]-fb[0], fb[3]-q[0])*m*9.81/max(1,-z0-110):4.1f} N")
print("feet y:", [round(v) for v in (fb[1], fb[4])], "(right plate only; the left one mirrored)")
