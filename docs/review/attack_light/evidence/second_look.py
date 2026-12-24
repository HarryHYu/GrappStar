"""Second look, state 79a9d97e: only the repaired places. LIGHT=... python second_look.py"""
from lib import *
rf = to_rail(S("rear_foot")); rr = S("rail_rear"); bl = S("hook_block"); h = S("hook"); h2 = S("hook", True); sl = S("sled"); pu = S("pusher"); pin = S("hook_pin"); sp = S("splice")
def fat(s, d):                                                 # every face d outwards, sharp corners kept, small d
    return s.minkowski_sum(Manifold.cube((2*d,)*3, True)) if d else s
print("1 SNAP IN: angle the hook needs while the sled comes back, and what stops it")
for tag, k in (("as drawn", 0), ("each face 0.1 too fat", .1), ("0.2 too fat", .2)):
    H, L = fat(h, k), fat(sl, k); need = []
    for d in np.arange(16, -1.01, -.5): need.append(next((float(a) for a in np.arange(0, 20, .5) if (rot(H, float(a), PIN) ^ L.translate((float(d), 0, 0))).volume() < .05), 99.))
    down = next((float(d) for d in np.arange(1, -3, -.1) if (H ^ L.translate((float(d), 0, 0))).volume() < .05), None)
    hold = next((float(d) for d in np.arange(-1, 9, .1) if (H ^ L.translate((float(d), 0, 0))).volume() > .5), None)
    print(f"   {tag}: most {max(need)} deg; the hook is fully down when the sled is at x {down:.1f}; stops the leaving sled at x {hold}")
print("   how far back can the sled go before it meets something:", next((float(-d) for d in np.arange(0, 6, .1) if (sl.translate((float(-d), 0, 0)) ^ (rr+bl+rf)).volume() > .5), "over 6"))
print("2 RUBBER BAND at x -2: what stands in the plane of the band (y from/to, z from/to)")
for n, s in (("rail", rr), ("hook block", bl), ("rear foot", rf), ("hooks", h+h2), ("sled", sl), ("pin", pin)):
    c = s ^ Manifold.cube((1.6, 200, 300)).translate((-2.8, -100, -200))
    for q in c.decompose():
        b = q.bounding_box(); print(f"   {n:10s} y {b[1]:6.1f} to {b[4]:6.1f}   z {b[2]:6.1f} to {b[5]:6.1f}")
print("   deck under the band is at z", round(((0-ZR)-0)/math.cos(T)+0, 1), "(rail corner frame) -> height of the rail's lower edge over the deck at x -2:", round(deck_xyz(-2, 0, -24)[2], 1), "mm")
print("3 PIN AND KEYS with print error (every face d too fat)")
for d in (0, .05, .1, .15, .2):
    v = (fat(pin, d) ^ (fat(bl, d)+fat(h, d)+fat(h2, d))).volume(); w = (fat(sp, d) ^ fat(rr, d)).volume(); print(f"   {d:.2f}: pin against holders and hooks {v:6.1f} mm3; joining plate against the rail {w:6.1f} mm3")
print("4 SAFETY CORD, 1 mm, both sides of the pusher's hole to the hole at the rail's end")
W = dict(rail=rr, block=bl, pin=pin, hooks_shut=h+h2, hooks_open=rot(h, 14, PIN)+rot(h2, 14, PIN), foot=rf)
def rod(a, b, r=.5):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); M = np.column_stack([x, np.cross(d, x), d, a]); return Manifold.cylinder(L, r, r, 12).transform(M)
for d in (0, 5, 20, 80, 163):
    P = pu.translate((float(d), 0, 0)); out = {}
    for y in (-9.6, 9.6):
        for n, s in {**W, "pusher": P}.items():
            r = next((q for q in (.5, 1, 1.5, 2, 3, 4) if (rod((11+d, y, 21.5), (-38.5, 0, 1.2), q) ^ s).volume() > .01), 9); out[n] = min(out.get(n, 9), r-.5 if r < 9 else 9)
    print(f"   sled at {d}: room round the straight cord (0 = touches, 9 = more than 3.5 mm)", out)
print("   one side of the loop is", round(math.dist((11, 9.6, 21.5), (-38.5, 0, 1)), 0), "mm; when the sled has gone 163 mm it is", round(math.dist((174, 9.6, 21.5), (-38.5, 0, 1)), 0), "mm")
print("   hole at the rail's end, what is under it:", {n: round((Manifold.cylinder(30, 2, 2, 24).translate((-38.5, 0, -40)) ^ s).volume(), 1) for n, s in (("foot", rf), ("rail", rr))}, " deck", round(deck_xyz(-38.5, 0, -10)[2], 1), "mm under the hole's lower end")
