"""Printable test cart for the sand test: a small rover without motors.  python cart.py   writes STL files as printed, weights, fit check, strength sums.
mm. x = forward, y = to the side, z = up, hard ground at z = 0. Only screws M3 x 8 (4, they cut their own thread into 2.6 mm holes)."""
import sys, os, json, math, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "set_before")); from kit import cyl, box, hole, drop, add, cut, both, RHO
from shapely.geometry import Polygon, Point, box as rect; from shapely.ops import unary_union; from shapely import affinity
D, WW, HUBH = 95., 14., 16.; R = D/2; RIM = 2.6; HUB = 9.6; AX = 11.6; PLAY = .35; SEAT = .30        # wheel: diameter, width, hub height; axle; play each side
BASE, HALF, TOP, T, SKIRT, LONG = 196., 88., 60., 1.96, 8., 232.                          # axle to axle; half width of the deck; height of its top; thickness; rib height; length
EAR, PR, PS = 10., 28., 8.; TIE = (106., 50.)                                            # ear thickness; pin: distance from the axle, thickness; tie hole x, z
BELLY = TOP-T-SKIRT; XA = BASE/2; YW = HALF+2.                                            # inner face of the wheel's hub
def both_(a, b): return trimesh.boolean.intersection([a, b], engine='manifold')
def ext(p, h): return trimesh.creation.extrude_polygon(p, h)
def up_y(p, y0, y1):
    """flat shape in x,z made thick along y"""
    m = ext(p, y1-y0); m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1.]])); m.fix_normals(); m.invert() if m.volume < 0 else None; return m
PIN = 4.9; HR = PIN+.35; SLOT = 9.5                                                        # pin: radius of its rounded edges, hole for it, reach of the slot for the nose
key_hole = lambda: unary_union([Point(0, 0).buffer(HR), rect(0, -PS/2-.4, SLOT, PS/2+.4)])     # slot toward +x for the nose of the pin
def ear_hole(sx):
    """slot points away from the axle, as in the wheel; its lower side is one flat bridge for the print"""
    p = unary_union([key_hole(), rect(-2.9, -HR, SLOT, 0)]); return affinity.scale(p, -sx, 1, origin=(0, 0))
def deck():
    o = [box(-LONG/2, LONG/2, -HALF, HALF, TOP-T, TOP)]+[box(-LONG/2, LONG/2, s*HALF-(3.2 if s > 0 else 0), s*HALF+(0 if s > 0 else 3.2), BELLY, TOP-1) for s in (-1, 1)]+[box(x-1.5, x+1.5, -HALF, HALF, BELLY, TOP-1) for x in (-LONG/2+1.5, -48, 0, 48, LONG/2-1.5)]
    for sx in (-1, 1):
        a, q = (sx*XA, R), (sx*(XA-PR), R); p = unary_union([Point(*a).buffer(11), Point(*q).buffer(11), rect(min(a[0], q[0]), R-10, max(a[0], q[0]), R+10), rect(*sorted((q[0], q[0]-sx*13.5))[:1], R-11, sorted((q[0], q[0]-sx*13.5))[1], R+5), rect(min(a[0]+sx*11, q[0]-sx*13.5), R, max(a[0]+sx*11, q[0]-sx*13.5), TOP-1)]).buffer(0)
        p = p.difference(Point(*a).buffer(AX/2+SEAT, 48)).difference(affinity.translate(ear_hole(sx), *q))
        for sy in (-1, 1): o.append(up_y(p, *sorted((sy*HALF, sy*(HALF-EAR)))))
    o += [up_y(unary_union([Point(*TIE).buffer(10), rect(TIE[0]-10, TIE[1], LONG/2, TOP-1), Polygon([(TIE[0]-9, TIE[1]-4), (TIE[0], TIE[1]), (LONG/2-1, TOP-1), (62, TOP-1), (66, BELLY)])]), -5, 5), box(0, LONG/2-1, -2, 2, BELLY, TOP-1)]      # eye for the cord on a spine that runs back to the middle rib
    o.append(up_y(unary_union([Point(LONG/2-4, 51).buffer(4, 24), rect(LONG/2-8, 51, LONG/2, TOP-1)]), 4, 20))      # round lip for the line of the hand winch, lowest point 47 mm above the ground
    h = []
    for sx in (-1, 1): h += [up_y(affinity.translate(Point(0, 0).buffer(AX/2+SEAT, 48), sx*XA, R), *y) for y in ((74, 99), (-99, -74))]+[ up_y(affinity.translate(ear_hole(sx), sx*(XA-PR), R), 74, 99), up_y(affinity.translate(ear_hole(sx), sx*(XA-PR), R), -99, -74)]
    c = h+[hole(4, (TIE[0], -20, TIE[1]), (TIE[0], 20, TIE[1]))]
    for x0, x1 in ((-LONG/2+10, -54), (-42, -6), (6, 42), (54, LONG/2-10)):
        if x1-x0 > 30:
            for s in (-1, 1): c += [box(x0, x1, *sorted((s*6, s*36)), TOP-T-1, TOP+1), box(x0, x1, *sorted((s*52, s*77)), TOP-T-1, TOP+1)]
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx*XA, sy*(HALF-EAR/2); c += [cyl(1.7, R-14, R-3, x, y), cyl(3.2, R-14, R-11+1.6, x, y)]
    W_ = [(-63, y) for y in (-40, -20, 20, 40)]                                                                        # four screws of the winch's foot, 6 mm of plastic
    return cut(add(cut(add(*o), *c), box(-69, -57, -40, 40, TOP-T, TOP), *[cyl(5, TOP-7, TOP, x, y) for x, y in W_]), *[cyl(1.3, TOP-9, TOP+1, x, y) for x, y in W_])
def wheel():
    """printed flat; the higher side of the hub looks to the cart. Local: axis = z, pin hole at -x"""
    k = affinity.translate(affinity.scale(key_hole(), -1, 1, origin=(0, 0)), -PR, 0); s = [rect(0, -2.3, R-1, 2.3)]; sp = [Point(0, 0).buffer(HUB)]+ [affinity.rotate(s[0], q, origin=(0, 0)) for q in (0, 62, 121, -62, -121)]
    m = add(ext(Point(0, 0).buffer(R, 96).difference(Point(0, 0).buffer(R-RIM, 96)), WW), ext(unary_union(sp), 9.), cyl(HUB, 0, HUBH), ext(unary_union([k.buffer(4.6), rect(-R+1, -3, -PR-12, 3), rect(-PR+6, -4.5, 0, 4.5)]), WW))
    q = ext(k, 40); q.apply_translation((0, 0, -10)); return cut(m, cyl(AX/2+PLAY, -5, 30, n=96), q)
def place(m, sx, sy):
    """wheel on its axle: +y side as it is turned, pin hole toward the middle of the cart"""
    T_ = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) if sy > 0 else np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); m = m.copy(); m.apply_transform(T_)
    if sx < 0: m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0]))
    m.apply_translation((sx*XA, sy*(HALF+.8+HUBH), R)); return m
AL = .8+HUBH+.6+EAR-.5                                                                      # axle: gap, hub, gap, ear
def axle():
    """head at z < 0, flat side at +x (looks up in the cart)"""
    m = add(cyl(10, -4.5, 0, n=96), cyl(AX/2, -1, AL, n=96)); m = cut(m, box(4.6, 50, -50, 50, -50, 99)); return cut(m, hole(1.3, (-10, 0, AL-EAR/2+.5), (0, 0, AL-EAR/2+.5)))
PL = .8+HUBH+EAR+1.2                                                                        # pin: from the outside of the wheel's boss to behind the ear
def pin():
    """flat piece 8 mm thick: lever, shaft, nose. Local: along x, nose at +y"""
    p = unary_union([rect(-9, -4, PL+6, 4), rect(PL, -4, PL+6, 9), rect(-9, -PS/2, 0, 30)]).buffer(-.8).buffer(.8).union(rect(0, -4, PL+6, 4)); m = ext(p, PS); q = cyl(PIN, 0, PL+6, n=64); q.apply_transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, PS/2], [0, 0, 0, 1.]])); return add(cut(m, box(0, PL+9, -5, 0, -1, 9), box(0, PL, -.1, 5, -1, 9)), both_(q, box(-1, PL+6, -9, 9, 0, PS)))
def put_axle(sx, sy):
    m = axle(); T_ = np.array([[0, sy, 0, 0], [0, 0, -sy, 0], [1, 0, 0, 0], [0, 0, 0, 1.]]); m.apply_transform(T_); m.apply_translation((sx*XA, sy*(HALF+.8+HUBH+.4), R)); return m
def put_pin(sx, sy, turned=True):
    m = pin(); m.apply_translation((0, 0, -PS/2)); m.apply_transform(np.array([[0, 1, 0, 0], [-sy, 0, 0, 0], [0, 0, sy, 0], [0, 0, 0, 1.]]))
    if turned: m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(-90), [0, 1, 0]))
    elif sx > 0: m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0]))
    m.apply_translation((sx*(XA-PR), sy*(HALF+.8+HUBH), R)); return m
TURN = lambda sx: 1 if sx > 0 else -1                                                       # way of the quarter turn that brings nose and lever up
def printed():
    d = deck(); d.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])); a = axle(); a.apply_transform(trimesh.geometry.align_vectors([1, 0, 0], [0, 0, -1])); r = dict(deck=d, wheel=wheel(), axle=a, pin=pin())
    for m in r.values(): m.apply_translation(-m.bounds[0])
    return r
COUNT = dict(deck=1, wheel=4, axle=4, pin=4)
def corner(c):
    bad, n = [], 0; d = deck()
    for sx in (c[0],):
        for sy in (c[1],):
            w, a, p, q = place(wheel(), sx, sy), put_axle(sx, sy), put_pin(sx, sy), put_pin(sx, sy, False)
            for k, x, y in (("wheel-deck", w, d), ("axle-deck", a, d), ("axle-wheel", a, w), ("pin-wheel", p, w), ("pin-deck", p, d), ("pin-axle", p, a), ("pin going in-wheel", q, w), ("pin going in-deck", q, d)): n += 1; v = both(x, y); bad.append((k, sx, sy, round(float(v), 1))) if v > .3 else None
            for out in np.arange(0, 38, 2.):                                                 # the pin on its whole way in, not only at the end
                t = q.copy(); t.apply_translation((0, sy*out, 0))
                for k, y in (("wheel", w), ("deck", d), ("axle", a)): n += 1; v = both(t, y); bad.append((f"pin {out:.0f} mm out-{k}", sx, sy, round(float(v), 1))) if v > .3 else None
            for deg in (30, 60):
                t = q.copy(); t.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg*TURN(sx)), [0, 1, 0], (sx*(XA-PR), 0, R)))
                for k, y in (("wheel", w), ("deck", d), ("axle", a)): n += 1; v = both(t, y); bad.append((f"pin turned {deg}-{k}", sx, sy, round(float(v), 1))) if v > .3 else None
            bot = [cyl(44, 0, 320, n=48) for _ in (0, 1)]
            for i, b in enumerate(bot): b.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0])); b.apply_translation((-160, (i*2-1)*44.1, TOP+44.1)); n += 1; v = both(b, w); bad.append(("bottle-wheel", sx, sy, round(float(v)))) if v > .3 else None
    return bad, n
def check():
    from multiprocessing import Pool
    with Pool(4) as p: r = p.map(corner, [(a, b) for a in (-1, 1) for b in (-1, 1)])
    return sum((x[0] for x in r), []), sum(x[1] for x in r)
if __name__ == "__main__":
    P = printed(); g = {k: m.volume*RHO for k, m in P.items()}; tot = sum(g[k]*COUNT[k] for k in g)
    for k, m in P.items(): m.export(f"{HERE}/stl/{k}.stl"); print(f"{k:6} x{COUNT[k]} {g[k]:6.1f} g {np.round(m.extents,1)} closed {m.is_watertight} pieces {len(m.split(only_watertight=False))}")
    b, n = check(); print(f"all {tot:.0f} g. pairs {n}, overlaps {b}. belly {BELLY:.1f} mm, deck top {TOP:.0f}, axle {R:.1f}, long {BASE+D:.0f}, wide {2*(HALF+.8+HUBH+4.9):.0f}"); json.dump(dict(wheel_cm=D/10, wheel_width_cm=WW/10, grams=round(tot, 1), each={k: round(float(v), 1) for k, v in g.items()}, overlaps=b, pairs=n), open(HERE+"/cart.json", "w"), indent=1)
