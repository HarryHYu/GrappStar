"""Screws: can a 3 mm hex key / 6 mm driver get to the head in the building order? Bodies already there at that step, rail frame. Straight room behind the head and swing of an L key (short arm 20 in the head, long arm 63)."""
from lib import *
XJ = 203.; LEG = 394.-D; FOOT = -39.; PX = 438.; STOP = 355.-D; WX, WZ0 = 455.-D*math.cos(T), 28.
R = dict(rail_rear=S("rail_rear"), rail_front=S("rail_front"), splice=S("splice")+S("splice", True), sled=S("sled").translate((STROKE, 0, 0)), pusher=S("pusher").translate((STROKE, 0, 0)), block=S("hook_block"),
         hooks=S("hook")+S("hook", True), rings=S("bumper_TPU")+S("bumper_TPU", True), pin=S("spring_pin"), foot=to_rail(S("rear_foot")), leg=to_rail(S("front_leg")))
win = lambda n: to_rail(S(n).translate((WX, 0, WZ0)))
for n in ("winch_box", "winch_cheek", "drum", "crank", "pawl", "line_tray"): R[n] = win(n)
R["deck"] = to_rail(Manifold.cube((484, 300, 8)).translate((-60, -150, -8.1)))
def zto(d):
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.array([0, 1, 0]) if abs(d[1]) < .9 else np.array([1, 0, 0]); x = np.cross(a, d); x /= np.linalg.norm(x); return np.column_stack([x, np.cross(d, x), d])
def put(s, p, d): M = np.eye(4); M[:3, :3] = zto(d); M[:3, 3] = p; return s.transform(M[:3, :4])
def test(nm, p, d, there):
    B_ = {k: R[k] for k in there}
    def free(s): return [k for k, b in B_.items() if (s ^ b).volume() > .3]
    head = put(Manifold.cylinder(3, 2.75, 2.75, 24), p, d); hb = free(head)
    room = next((L for L in range(120, 0, -4) if not free(put(Manifold.cylinder(L, 3.0, 3.0, 20).translate((0, 0, 3.0)), p, d))), 0)
    def key(s_, l_, a): return put((Manifold.cylinder(s_, 1.45, 1.45, 12).translate((0, 0, 1.5)) + Manifold.cube((l_, 2.9, 2.9)).translate((0, -1.45, 1.5+s_-2.9))).rotate((0, 0, a)), p, d)
    n1 = sum(not free(key(20, 63, a)) for a in range(0, 360, 15))*15; n2 = sum(not free(key(63, 20, a)) for a in range(0, 360, 15))*15
    fing = not free(put(Manifold.cylinder(12, 8, 8, 24).translate((0, 0, 3.2)), p, d))
    print(f"{nm:44s} head {'free' if not hb else 'BLOCKED by '+','.join(hb):22s} driver {room:3d} mm, L key short end in {n1:3d} deg, long end in {n2:3d} deg, two fingers {'yes' if fing else 'no'}{'' if room >= 60 or max(n1, n2) >= 75 else '   <-- NO TOOL'}")
tl = lambda q: tuple(np.array(to_rail(Manifold.cube((.002, .002, .002)).translate(tuple(np.array(q)-.001))).bounding_box()[:3]))
up = np.array(tl((0, 0, 1)))-np.array(tl((0, 0, 0))); right = (0, -1, 0); fwd = np.array(tl((1, 0, 0)))-np.array(tl((0, 0, 0)))
rail = ["rail_rear"]; both = rail+["rail_front"]
for y in (-8.5, 8.5): test(f"pusher on sled x {6 if y<0 else 16}", (STROKE+(6 if y < 0 else 16), 0, 12.5), (0, 0, 1), ["sled", "pusher"])
for x in (-28, -11): test(f"hook block on rail, x {x}", (x, -3.8, 3), (0, 0, 1), rail+["block"]); test("   the same with the hooks on", (x, -3.8, 3), (0, 0, 1), rail+["block", "hooks"])
for k in (1, -1): test(f"pin screw of a hook, y {k*25}", (-20, k*25, 6.5), (0, k, 0), rail+["block", "hooks"])
for x in (179, 195, 211, 227): test(f"joint x {x}, sled at the joint", (x, -18.7, -16), (0, -1, 0), both+["splice"]);
R["sledj"] = S("sled").translate((158, 0, 0)); test("joint x 195, sled over it", (195, -18.7, -16), (0, -1, 0), both+["splice", "sledj"])
test("soft ring, from the front", (359-D, -27, -11), (1, 0, 0), both+["rings"]); test("   the same, front leg on", (359-D, -27, -11), (1, 0, 0), both+["rings", "leg"])
test("spring pin", (442-D, 27.2, -19.2), (0, 1, 0), both+["pin"]); test("   the same, all standing", (442-D, 27.2, -19.2), (0, 1, 0), both+["pin", "leg", "winch_box", "line_tray", "deck"])
A = both+["block", "hooks", "splice", "rings", "pin", "foot", "leg", "sled", "pusher", "deck"]
test("rail on rear foot", (FOOT, -20, 0), (0, 0, 1), A); test("rail on front leg", (LEG, -20, 0), (0, 0, 1), A)
c = deck_xyz(FOOT, 0, 0)
for x in (-8, 16):
    for y in (34, ): test(f"rear foot on deck x {x}", tl((c[0]+x, y, 4)), up, A); test("   the same before the rail is on", tl((c[0]+x, y, 4)), up, ["foot", "deck"])
xm = deck_xyz(LEG, 0, -3.5)[0]
for y in (38, -38): test(f"front leg on deck y {y}", tl((xm-13, y, 5)), up, A); test("   the same with the winch", tl((xm-13, y, 5)), up, A+["winch_box", "winch_cheek", "line_tray"])
Wp = lambda x, y, z: tl((WX+x, y, WZ0+z)); W = ["winch_box", "winch_cheek", "drum"]
for y in (-8, 2, 12): test(f"winch tongue on deck y {y}", Wp(-48, y, -25), up, A+W)
for x, z in ((-24, -16), (-24, 18), (32, 18), (32, -18)): test(f"cheek {x} {z}", Wp(x, -18, z), right, W); test("   the same with the crank", Wp(x, -18, z), right, W+["crank"])
test("pawl's pin", Wp(22, -18, 20), right, W+["pawl"]); test("crank's screw", Wp(0, -29.9, 0), right, W+["crank"])
for x in (-24, 32): test(f"tray {x}", Wp(x, 10, 27.2), up, W+["line_tray"]); test("   the same, all standing", Wp(x, 10, 27.2), up, A+W+["line_tray"])
