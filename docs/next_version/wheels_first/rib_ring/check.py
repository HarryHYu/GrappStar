"""Does it fit, does it hold, what does it cost? Hand sums, drawn shapes, nothing printed.   python check.py > check.txt"""
from rib_ring import *
sys.path.insert(0, HERE+"/../../test_cart"); sys.path.insert(0, HERE+"/.."); import cart as C
G = 9.81; PLA, ACROSS, MU = 50., 25., .3                                # MPa along and across the layers (guessed, careful); plastic on wheel (guessed)
CLAMP = 100.                                                             # N for one M3 screw turned by hand into plastic (guessed: 0.1 N m, half lost by friction)
v = lambda m: float(m.volume) if len(m.faces) else 0.
print("1. EVERY SIZE CLOSED? one body, no hole in the skin, pieces and wheel do not cut into each other (mm3, skin of the round shapes left out)")
n = bad = 0
for D in (() if "fast" in sys.argv else (60, 63, 65, 70, 80, 90, 95, 100, 110, 119, 120, 125, 135, 150, 175, 200, 225, 250)):
    for b in (10, 21, 22, 39, 40, 80):
        for soft in (False, True):
            s = Ring(D, b, soft); p = s.piece(); n += 1; w = trimesh.creation.cylinder(s.r-.12, b, sections=200); w.apply_translation((0, 0, s.lip+.3+b/2)); q = spin(p, -360/s.parts)
            o = v(both(p, w)), v(both(p, q)); tool = trimesh.boolean.union([s.rod(s.gap/2+FLANGE+3, 4*s.rb, s.tool-.2, z) for z in s.zs], engine="manifold"); o += (v(both(p, tool)), v(both(q, tool)))
            if not p.is_watertight or p.body_count != 1 or max(o) > .5 or 2*s.ro > 290: bad += 1; print("   BAD", s.name(), p.is_watertight, p.body_count, [round(x, 2) for x in o])
print(f"   {n} rings, {bad} bad. The way for the screw driver is free in all others")
print("\n2. THE CART RING ON THE CART: overlap in mm3 with everything near it, in 24 positions of the wheel; the gap in the ring stands over the thick spoke")
s = SIZES[0][1]; cw = C.wheel(); parts = s.all(); worst = {}
def on_cart(m, flip):
    m = m.copy()
    if flip: m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])); m.apply_translation((0, 0, s.H)); m.apply_translation((0, 0, 14-(s.H-s.lip-.3)))      # flat side to the cart
    else: m.apply_translation((0, 0, -s.lip-.3))
    return m
for flip in (True, False):
    full = add(*[on_cart(m, flip) for m in parts]); d = C.deck(); worst = {"wheel": v(both(full, cut(cw, trimesh.creation.annulus(46.5, 48, 40))) )}
    for sx, sy in ((1, 1), (-1, -1)):
        for k in range(12):
            m = C.place(spin(full, 15*k), sx, sy)
            for nm, o in (("deck", d), ("axle", C.put_axle(sx, sy)))+((("pin", C.put_pin(sx, sy)), ("pin going in", C.put_pin(sx, sy, False))) if k == 0 else ()): worst[nm] = max(worst.get(nm, 0), v(both(m, o)))
    lo = C.place(full, 1, 1).bounds; print(f"   flat side to the {'cart ' if flip else 'outside'}: ", {k: round(x, 1) for k, x in worst.items()}, f"free between ring and deck {lo[0][1]-C.HALF:.1f} mm")
print("\n3. DOES IT HOLD? 5 kg rover. One rib stands on a stone with its whole wheel load; worst: only two wheels carry and it comes down with a bump of 3")
one = 5*G/4; worst_f = 5*G/2*3; print(f"   wheel load standing {one:.0f} N, worst {worst_f:.0f} N. PLA {PLA:.0f} MPa along the layers, all bending here is along them. Times = how many times more it holds")
for tag, s, _ in SIZES:
    p = s.piece(); h = s.h; be = min(s.H, 2*h+5); stub = (s.H-2*s.tool*len(s.zs))/(len(s.zs)+1) if len(s.zs) == 1 else min(s.zs[0]-s.tool, s.zs[1]-s.zs[0]-2*s.tool)
    sg = lambda F, w: F*h/(w*3.6**2/6)                                   # all the force sideways on the tip: harder than any real stone
    # wall with its two lips as one beam, wheel gives way over two rib steps
    A = [(s.H-2*s.lip, s.t, s.t/2)]+[(s.lip, s.t+s.deep, (s.t+s.deep)/2)]*2; a = sum(w*k for w, k, _ in A); c = sum(w*k*y for w, k, y in A)/a; I = sum(w*k**3/12+w*k*(y-c)**2 for w, k, y in A); L = 2*math.pi*2*s.ro/24; wall = worst_f*L/4*max(c, s.t+s.deep-c)/I
    grip = 2*math.pi*MU*CLAMP*len(s.zs); eng = 8-FLANGE-s.gap; hold = math.pi*3*eng*.6*15; fl = CLAMP*3.2*6/(min(s.H/len(s.zs), 20)*FLANGE**2)
    print(f"   {tag:6s} {s.name():18s} rib {sg(one, be):4.1f} / {sg(worst_f, be):4.1f} MPa (times {PLA/sg(worst_f, be):.1f}); rib beside the driver's way, {stub:.1f} mm left: {sg(worst_f, min(stub, be)):4.1f} (times {PLA/sg(worst_f, min(stub, be)):.1f}); ring over a hollow {wall:4.1f} (times {PLA/wall:.1f})")
    print(f"          screw holds {eng:.1f} mm in the plastic: about {hold:.0f} N, pulled by {CLAMP:.0f}. Plastic under the head {fl:.0f} MPa. Grip on the wheel {grip:.0f} N, a quarter left after months {grip/4:.0f} N. A 5 kg rover pushes with {.4*one:.0f} N a wheel, worst {.4*worst_f:.0f}")
print("\n4. WHAT IT COSTS, 3 kg rover")
for tag, s, _ in SIZES:
    p = s.piece(); g = p.volume*RHO*s.parts; ang = sorted([a for a in s.rib_angles() if s.r*math.radians(a) >= s.la+3.5 and s.r*math.radians(360/s.parts-a) >= s.lb+3.5]); q = 360/s.parts
    e0, e1 = math.degrees(s.la/s.rb), q-math.degrees(s.lb/s.rb); gaps = [ang[0]-e0, e1-ang[-1]]+list(np.diff(ang)); hop = s.ro*(1-math.cos(math.radians(max(gaps)/2))); lift = max(0, s.rb-s.ro); knocks = .2/(math.pi*2*s.ro/1000)*24
    kp = math.tan(math.radians(45+35/2))**2; z0 = 15.; L = lambda R, z: 2*math.sqrt(2*R*z-z*z); side = lambda R, z: .5*1.55e-5*kp*z*z*L(R, z)*.67
    print(f"   {tag:6s} {4*g:4.0f} g for four wheels ({4*g/30:.0f} % of 3 kg). Rover {s.ro-s.D/2:.1f} mm higher; motor must turn {100*(2*s.ro/s.D-1):.0f} % harder for the same push and drives {100*(2*s.ro/s.D-1):.0f} % faster. Hard floor: hops {hop:.1f} mm between ribs{f', screw blocks stand out {lift:.1f} mm' if lift > .05 else ''}, about {knocks:.0f} knocks a second at 0.2 m/s")
    print(f"          turning on the spot in dry sand: ribs run along their own length, the sand pushes on the ring's side: {side(s.D/2, z0):.1f} N smooth, {side(s.ro, z0+s.h+s.t):.1f} N with ring (sunk 15 mm). Rubbing under the wheel, both: {.6*3*G/4:.1f} N")
