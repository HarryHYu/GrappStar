"""Second look, state 79a9d97e: does the pin start in the air, a wider foot block, a thinner pin, tray heads, line held by a hand."""
from lib import *
m = tri("hook_pin"); p = trimesh.load(f"{B}/print/hook_pin.stl"); z0 = p.bounds[0][2]
print("1 hook_pin as it lies in print/: area of the layer at height", {float(z): round(sum(q.area for q in p.section((0, 0, 1), (0, 0, z0+z)).to_2D()[0].polygons_full), 1) for z in (.1, .5, .7, .9, 1.1, 2, 3.8)}, "mm2")
for z in (.7, .9, 1.1): print(f"   at {z}: ", [np.round(np.array(q.bounds).reshape(2, 2).ptp(0) if hasattr(np.ndarray, 'ptp') else np.ptp(np.array(q.bounds).reshape(2, 2), 0), 1).tolist() for q in p.section((0, 0, 1), (0, 0, z0+z)).to_2D()[0].polygons_full])
for n in ("splice", "hook", "rear_foot", "hook_block", "line_tray", "red_bar"):          # new islands above the bed
    q = trimesh.load(f"{B}/print/{n}.stl"); s = man(q); b = s.bounding_box(); prev = None; isl = []
    for z in np.arange(b[2]+.1, b[5], .2):
        c = s.slice(float(z))
        if prev is not None:
            for k in c.decompose():
                if (k ^ prev).area() < .01 and k.area() > .3: isl.append((round(float(z-b[2]), 1), round(k.area(), 1)))
        prev = c
    print("  ", n, "starts in the air at (height, mm2):", isl[:5] or "nothing")
print("2 foot block 22.4 wide down to the plate instead of 12: clash with the rail", end=" ")
w = Manifold.cube((23, 22.4, 51.7)).translate((-24, -11.2, -60)); print({n: round((w ^ s).volume(), 1) for n, s in (("rail", S("rail_rear")), ("sled", S("sled")), ("sled 0.9 back", S("sled").translate((-.9, 0, 0))), ("spring room", Manifold.cylinder(160, 8, 8).rotate((0, 90, 0)).translate((16, 0, -13.5))))}, "mm3; stress falls from 28.7 to about", round(28.7*12/22.4, 1), "MPa at 1000 N")
def fat(s, d): return s.minkowski_sum(Manifold.cube((2*d,)*3, True)) if d else s
print("3 pin with other thicknesses, printed d too fat on every face, in holes printed as much too fat:", end=" ")
A = lambda d: fat(S("hook_block"), d)+fat(S("hook"), d)+fat(S("hook", True), d)
for r in (3.0, 2.8, 2.7): print(f"d {2*r}:", {d: round((Manifold.cylinder(51, r+d, r+d, 48, True).rotate((90, 0, 0)).translate((-20, 0, 6.5)) ^ A(d)).volume(), 1) for d in (.1, .15, .2)}, end="  ")
print("\n4 tray, screw heads:", {x: round((Manifold.cylinder(3, 2.75, 2.75, 32).translate((x, 10, 27.45)) ^ S("line_tray")).volume(), 2) for x in (-21.5, 31.0)}, "mm3 in the way for a head at x")
print("5 loose end held in the hand when the sled leaves: sled + scoop after s mm of free cord (cord runs 2 mm for 1 mm of sled)")
for s in (0, 50, 100, 200): x = s/2; W = 1e-3*((4+.057*2*(163+23.8))*x-.057*x*x)*.85; print(f"   {s} mm slack in the cord: sled jerks after {x:.0f} mm at {math.sqrt(2*W/(.104+.057+.0177)):.1f} m/s, the cord in the hand runs {2*math.sqrt(2*W/(.104+.057+.0177)):.1f} m/s")
