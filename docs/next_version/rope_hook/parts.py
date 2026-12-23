"""A wide low bar for a small rover and a hook that snaps over it: a rope can be put on from 2 m away, by a person with a stick or by a second rover.

    cd base; ../kedge/.venv/bin/python ../docs/next_version/rope_hook/parts.py            checks, sums, print file, pictures, sheet

Frame: x forward as the hook moves (towards the stuck rover), y to the side, z up. 0 = middle of the bar, where the hook holds it.
The width sits in the BAR, not in the hook's mouth: a funnel 110 mm wide would reach 7 cm past the bar when it is hooked on, into the wheels."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "base")
os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]

import numpy as np                                                # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box as rect   # noqa: E402
from shapely.ops import unary_union                                # noqa: E402

from cad.lib import fasteners as FF, fits, prim, tf                # noqa: E402

# ---- the bar ("eye"): flat U, 9 thick, prints as it lies
FREE, BAR_X, THICK, ARM_W = 136.0, 16.0, 9.0, 11.0       # free width between the arms; the bar's depth along x; thickness; the arms' width
REACH, TONGUE = 50.0, 30.0                               # the bar stands this far in front of the rover's edge (the hook's nose needs the room); the arms' length on the rover
SCREWS = (6.0, 24.0)                                     # M3 x 8 from the rover's side, this far behind its edge
# ---- the hook: one flat outline in x and z, 14 wide, prints lying on its side
WIDE = 14.0
GAP, OVER = 9.0, 1.0                                     # play along x (with 5 a hook that comes 10 degrees askew falls behind the bar only by luck) and above the bar
ROOF, TOOTH, DEEP = 8.0, 11.0, 11.0                      # thickness over the bar, the tooth's thickness, how far it reaches under the bar's middle plane
RAMP, TIP = 45.0, 20.0                                   # slope of the nose; how high its tip stands above the bar's middle plane (a hook that comes too low still climbs)
LEAF, LEAF_T = 140.0, 3.0                                # the springy arm
TAIL, TAIL_H = 40.0, 10.0
STRING = (29.0, 11.0)                                    # x, z of the hole for the let-go string


def bar():
    w = FREE / 2 + ARM_W
    x0, x1 = BAR_X / 2, BAR_X / 2 + REACH + TONGUE
    p = unary_union([rect(-BAR_X / 2, -w, BAR_X / 2, w)] + [rect(-BAR_X / 2, min(s * FREE / 2, s * w), x1, max(s * FREE / 2, s * w)) for s in (1, -1)])
    p = p.buffer(-3.0, 16).buffer(6.0, 16).buffer(-3.0, 16)                   # round corners inside and outside
    s = prim.extrude(prim.shapely_cs(p), THICK, z=-THICK / 2)
    # the bar's edges are round where hook and rope touch it
    ch = 2.0
    for sx in (1, -1):
        for sz in (1, -1):
            q = [(sx * BAR_X / 2, sz * (THICK / 2 - ch)), (sx * (BAR_X / 2 + 1), sz * (THICK / 2 - ch)), (sx * (BAR_X / 2 + 1), sz * (THICK / 2 + 1)), (sx * (BAR_X / 2 - ch), sz * (THICK / 2 + 1)), (sx * (BAR_X / 2 - ch), sz * THICK / 2)]
            s = s - along_y(Polygon(q), -FREE / 2 + 2.0, FREE / 2 - 2.0)
    for sy in (1, -1):
        for d in SCREWS:
            s = s - prim.cyl(fits.M3_TAP_D / 2, 30.0, x=x0 + REACH + d, y=sy * (FREE + ARM_W) / 2, z=-15.0)
        for d in (13.0, 17.0):                                               # grooves for a cord or a cable tie round a square tube
            s = s - prim.box(x0 + REACH + d - 1.5, x0 + REACH + d + 1.5, sy * w - 1.2, sy * w + 1.2, -10, 10)
    return prim.tidy(s)


def along_y(poly, y0, y1):
    """(x, z) outline -> solid between y0 and y1"""
    M = np.array([[1, 0, 0, 0], [0, 0, 1, min(y0, y1)], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    return prim.place(prim.extrude(prim.shapely_cs(poly if poly.exterior.is_ccw else Polygon(list(poly.exterior.coords)[::-1])), abs(y1 - y0)), M)


def outline():
    """The hook in x and z, holding the bar (the tooth touches the bar's far side)."""
    top, und = THICK / 2 + OVER, 0.18                                        # underside of the roof; the tooth leans 10 degrees over the bar: a pull draws it down
    face = lambda z: BAR_X / 2 + und * (z + THICK / 2 - 2.0) + 0.05          # tooth's face: touches the bar at the lower end of its flat side
    xr, low = -BAR_X / 2 - GAP, -DEEP                                        # rear wall of the throat, the tooth's lower end
    xn, tip = BAR_X / 2 + TOOTH - 4.0, TIP
    x1 = xn + (tip - low) / math.tan(math.radians(RAMP))
    head = Polygon([(xr - 10.0, -4.0), (xr, -4.0), (xr, top), (face(top), top), (face(low), low), (xn, low), (x1, tip), (x1, tip + 3.0), (xn + 6.0, top + ROOF), (xr - 2.0, top + ROOF), (xr - 10.0, 5.0)])
    leaf = rect(xr - 10.0 - LEAF, -LEAF_T / 2, xr - 8.0, LEAF_T / 2)
    tail = rect(xr - 10.0 - LEAF - TAIL, -TAIL_H / 2, xr - 10.0 - LEAF, TAIL_H / 2)
    p = unary_union([head, leaf, tail])
    p = p.buffer(2.5, 16).buffer(-2.5, 16)                                   # round inner corners: leaf, throat
    return p.buffer(-0.8, 16).buffer(0.8, 16).simplify(0.01)


def tail_x():
    a = -BAR_X / 2 - GAP - 10.0 - LEAF
    return a - TAIL, a


def hook():
    s = along_y(outline(), -WIDE / 2, WIDE / 2)
    a, b = tail_x()
    s = s - prim.cylY(3.0, -20, 20, x=a + 7.0, z=0.0)                        # the rope: 5 mm at most
    s = s - prim.cylY(1.6, -20, 20, x=STRING[0], z=STRING[1])                # the let-go string, in the nose, where no pull goes through
    for d in (17.0, 33.0):                                                   # M3 x 8 into a rover's plate or a stick's flat side
        s = s - prim.cyl((fits.M3_TAP_D + fits.HOLE_HORIZ_EXTRA) / 2, 30.0, x=a + d, z=-15.0)
    for d in (12.0, 38.0):                                                   # grooves: string or tape holds a stick here
        s = s - prim.box(a + d - 1.2, a + d + 1.2, -20, 20, TAIL_H / 2 - 1.0, 20)
    return prim.tidy(s)


# ------------------------------------------------------------------------------------------------ hooking on, played through in the shapes
def lift_way(dz=0.0, step=0.5):
    """The hook comes from far with its middle dz too high (minus: too low) and rides over the bar. Returns (caught, highest lift in mm, how deep the tooth is
    behind the bar at the end). The arm lets the head move up and brings it back to dz, never lower."""
    c = 2.0
    a, t = BAR_X / 2, THICK / 2
    b = Polygon([(-a, -t + c), (-a + c, -t), (a - c, -t), (a, -t + c), (a, t - c), (a - c, t), (-a + c, t), (-a, t - c)])
    from shapely.affinity import translate
    o = outline()
    z, top_, x, best = dz, 0.0, -80.0, None
    while x < GAP + 0.01:                                                    # at GAP the rear wall of the throat stands at the bar
        z1 = dz
        while z1 < dz + 60.0 and translate(o, x, z1).intersection(b).area > 0.02:
            z1 += 0.25
        if z1 - z > step * 1.6 + 0.3:                                        # steeper than the ramp: it runs its nose against the bar
            return False, z - dz, 0.0
        z, x = z1, x + step
        top_ = max(top_, z - dz)
        if x > 0:
            best = z if best is None else min(z, best)
    deep = t - (best - DEEP)
    return deep > THICK, top_, deep                                          # caught: the tooth reaches past the whole thickness of the bar


def arm(d):
    """The springy arm lifted by d mm at its end: (force N, stress MPa)"""
    E, I = 3000.0, WIDE * LEAF_T ** 3 / 12
    return 3 * E * I * d / LEAF ** 3, 3 * E * d * LEAF_T / (2 * LEAF ** 2)


def strength(F=150.0):
    """[(what, MPa, allowed)] PLA 50 along the layers, 15 across them (GUESSED, on the careful side). In both parts the main pull runs along the layers."""
    ok, L = 50.0, FREE + ARM_W
    wx, wz, wa = THICK * BAR_X ** 2 / 6, BAR_X * THICK ** 2 / 6, THICK * ARM_W ** 2 / 6
    s20, c30, s30 = math.sin(math.radians(20)), math.cos(math.radians(30)), 0.5
    e = THICK / 2 + OVER + ROOF / 2
    return [("bar: rope in the middle, ends counted as loose", F * L / 4 / wx, ok),
            ("bar: the same, rope 20 degrees up", F * math.cos(math.radians(20)) * L / 4 / wx + F * s20 * L / 4 / wz, ok),
            ("bar's arm at the corner, ends counted as stiff", F * L / 8 / wa + F / 2 / (THICK * ARM_W), ok),
            ("bar's arm, rope 30 degrees to the side, in the corner", F * s30 * (REACH + BAR_X / 2) / 2 / wa + F * c30 / (THICK * ARM_W), ok),
            ("plastic beside the screws, 1 screw a side, 5 mm deep", F / 2 / (2.9 * 5.0), ok),
            ("hook's roof, bent and pulled", F * e / (WIDE * ROOF ** 2 / 6) + F / (WIDE * ROOF), ok),
            ("hook's roof, bar touches one edge only (askew)", F * e / (WIDE * ROOF ** 2 / 6) + F / (WIDE * ROOF) + F * WIDE / 2 / (ROOF * WIDE ** 2 / 6), ok),
            ("hook's tooth at its root", F * (THICK / 2 + OVER + 2.0) / (WIDE * TOOTH ** 2 / 6), ok),
            ("hook, layers pushed over each other (askew), ACROSS", 1.5 * F / (ROOF * TOOTH), 15.0),
            ("springy arm, pulled 2 mm out of line", F / (WIDE * LEAF_T) + F * 2.0 / (WIDE * LEAF_T ** 2 / 6), ok),
            ("plastic behind the rope's hole", 1.5 * F / (2 * 4.0 * WIDE), ok)]


# ------------------------------------------------------------------------------------------------ on the printed test cart
EDGE, DECK_TOP = 116.0, 60.0
ON_CART = tf.mul(tf.T(EDGE + REACH + BAR_X / 2, 0.0, DECK_TOP + THICK / 2), tf.Rz(180))          # hook's and bar's frame -> cart (x forward, z 0 = ground)


def cart():
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "test_cart"))
    import cart as C
    m = prim.from_trimesh
    out = [("deck", m(C.deck()), "#c9b48a")]
    for sx in (1, -1):
        for sy in (1, -1):
            out += [(f"wheel{sx}{sy}", m(C.place(C.wheel(), sx, sy)), "#5a5f65"), (f"axle{sx}{sy}", m(C.put_axle(sx, sy)), "#8b939b")]
    return out


def screws():
    """M3 x 8 from below through the deck's front edge: head 3 high, 5.5 wide"""
    return [prim.cyl(2.75, 3.0, x=EDGE - SCREWS[0], y=s * (FREE + ARM_W) / 2, z=DECK_TOP - 1.96 - 3.0) for s in (1, -1)]


def catches(world, y, yaw, dz=-5.0):
    """The solid hook drives straight at the bar, y beside the middle, turned by yaw degrees, dz too high; it may only rise. True: the tooth ends behind the bar."""
    h = hook()
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    z0, x0 = dz, -60.0
    for x in list(np.arange(-60.0, -2.0, 4.0)) + list(np.arange(-2.0, GAP + 0.6, 0.5)):
        z = max(dz, z0 - 2.0)                                                # try to sink first, then rise
        free = lambda z: (prim.place(h, tf.mul(tf.T(x * c, y + x * s_, z), tf.Rz(yaw))) ^ world).volume() <= 0.05
        while z > dz and free(z):
            z = max(dz, z - 1.0)
        while z < z0 + 12.0 and not free(z):
            z += 1.0
        if z - z0 > (x - x0) * 1.6 + 2.0:
            return False                                                     # runs its nose against something steeper than its ramp
        z0, x0 = z, x
        if x > 0 and THICK / 2 - (z - DEEP) > THICK:
            return True                                                      # it has dropped behind the bar; from here on the throat's rear wall stops it
    return False


def fit():
    """[faults]; the table of what is caught"""
    cs, bad = cart(), []
    b = prim.place(bar(), ON_CART)
    bad += [f"bar cuts {n}" for n, q, _ in cs if (b ^ q).volume() > 0.01]
    bad += [f"screw head cuts {n}" for k in screws() for n, q, _ in cs if (k ^ q).volume() > 0.01]
    inv = tf.inv(ON_CART)
    world = prim.union([bar()] + [prim.place(q, inv) for _, q, _ in cs])
    ys, yaws = (0, 50, 55, 60, 65), (-15, -10, 0, 10, 15)
    world = world ^ prim.box(-100, 130, -130, 130, -40, 90)
    t = {(y, a): catches(world, y, a) for y in ys for a in yaws}
    lines = ["Hook driven straight at the bar in the shapes, bar on the test cart, hook 5 mm low. Yes: the tooth ends behind the bar. (CALCULATED, no friction, no bending to the side)",
             "sideways mm   " + "".join(f"{a:>7}" for a in yaws) + "   degrees askew (plus: nose points further out)"]
    lines += [f"{y:>8}      " + "".join(f"{'yes' if t[y, a] else 'no':>7}" for a in yaws) for y in ys]
    must = all(t[y, a] for y in (0, 50) for a in (-10, 0, 10))
    print("\n".join(lines), "\nfaults:", bad or "none", "| 5 cm and 10 degrees:", must)
    return bad + ([] if must else ["does not catch 5 cm and 10 degrees"]), lines, t


def luck(sy, sa, sz, aim=-5.0, n=200000):
    """Share of hits when the errors are bell shaped with these widths (mm, degrees, mm). Limits: from fit() and lift_way()."""
    r = np.random.default_rng(1)
    y, a, z = np.abs(r.normal(0, sy, n)), r.normal(0, sa, n), aim + r.normal(0, sz, n)
    lim = FREE / 2 - WIDE / 2 - 45.0 * np.tan(np.radians(np.clip(np.abs(a), 0, 40)))
    return float(np.mean((y < lim) & (np.abs(a) < 15.0) & (z > -16.0) & (z < 6.5)))


def tip(m, h):
    return m * 9.81 * 98.0 / h


def sums(table):
    o = ["All CALCULATED from the drawing. GUESSED: strength of PLA (50 MPa along, 15 across the layers), its stiffness 3000 MPa, friction 0.3, all errors of the hand.", ""]
    q = strength()
    o += ["PULL 150 N (15 kg on the scale)                          MPa   times more it could take"]
    o += [f"  {n:<54} {v:5.1f}   {a / v:4.1f}" for n, v, a in q]
    f = min(a / v for _, v, a in q)
    o += [f"  weakest: factor {f:.1f}, so it breaks at about {f * 150:.0f} N = {f * 150 / 9.81:.0f} kg", "", "HOOKING ON: hook too low or too high, mm -> lift of the head, force of the arm, stress in it, push needed"]
    for dz in (-16, -10, -5, 0, 5, 6):
        ok, l, d = lift_way(float(dz))
        F, s = arm(l)
        o.append(f"  {dz:>4}  {'caught' if ok else 'missed'}  {l:4.0f} mm  {F:4.1f} N  {s:4.0f} MPa  {(F + 0.2) * math.tan(math.radians(RAMP) + math.atan(0.3)):4.1f} N")
    o += [f"  arm buckles at about {math.pi ** 2 * 3000 * WIDE * LEAF_T ** 3 / 12 / (4 * LEAF ** 2):.0f} N of push", "  window: 16 mm too low to 6 mm too high, so aim 5 mm low", ""] + table
    o += ["", "TIPPING on hard ground, level pull, wheels locked: pull at which the rear wheels lift"]
    o += [f"  cart {m} kg: bar 40 mm high {tip(m, 40):3.0f} N, 54 mm (under the deck of a flat rover) {tip(m, 54):3.0f} N, 64 mm (on the test cart) {tip(m, 64):3.0f} N = {tip(m, 64) / 9.81:.1f} kg" for m in (2, 3, 5)]
    o += ["", "HITS OUT OF TEN (errors GUESSED: sideways mm, degrees, height mm, one spread each)"]
    for n, a in (("person, stick 2 m, careful", (15, 4, 6)), ("person, stick 2 m, usual", (25, 5, 9)), ("person, stick 2 m, clumsy", (35, 8, 14)), ("second rover, flat floor", (25, 4, 3)), ("second rover, rough ground", (35, 7, 12))):
        o.append(f"  {n:<30} {a}   {10 * luck(*a):.1f}")
    open(os.path.join(HERE, "sums.txt"), "w").write("\n".join(o) + "\n")
    print("\n".join(o))


# ------------------------------------------------------------------------------------------------ pictures, print file, sheet
IMG = lambda n: os.path.join(HERE, "img", n)
ORANGE, GREEN = "#d97a00", "#2f9e6e"


def steps():
    """Four small side views: comes, climbs, holds, let go"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from shapely.affinity import translate
    a, t = BAR_X / 2, THICK / 2
    b = Polygon([(-a, -t + 2), (-a + 2, -t), (a - 2, -t), (a, -t + 2), (a, t - 2), (a - 2, t), (-a + 2, t), (-a, t - 2)])
    f, ax = plt.subplots(1, 4, figsize=(13, 1.9))
    for q, (n, dx, dz, ar) in zip(ax, (("1  Push. The nose climbs.", -44, -4, (-95, 27, 32, 0)), ("2  The head rides over.", -12, 17, (-95, 36, 32, 0)), ("3  It drops. Pull.", 0, 0, (-58, 14, -32, 0)), ("4  Rope LOOSE: lift, back.", 4, 22, (-20, 40, 0, 20)))):
        q.fill(*translate(outline(), dx, dz).exterior.xy, color=ORANGE)
        q.fill(*b.exterior.xy, color=GREEN)
        q.fill([57, 80, 80, 57], [-t - 0, -t - 0, -t - 5, -t - 5], color="#c9b48a")
        q.annotate("", (ar[0] + ar[2], ar[1] + ar[3]), (ar[0], ar[1]), arrowprops=dict(arrowstyle="-|>", lw=3, color="#d01818", mutation_scale=22))
        q.set_xlim(-100, 78); q.set_ylim(-20, 64); q.set_aspect("equal"); q.axis("off"); q.set_title(n, fontsize=14)
    f.subplots_adjust(0.005, 0.01, 0.995, 0.88, 0.03)
    f.savefig(IMG("steps.png"), dpi=130)
    plt.close(f)


def rod(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    x, y, z = (b - a) / L
    return prim.place(prim.cyl(r, L), tf.mul(tf.T(*a), tf.Rz(math.degrees(math.atan2(y, x))), tf.Ry(math.degrees(math.acos(z)))))


def pictures():
    from tools import stage_kit as K
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    steps()
    a, b = tail_x()
    on = lambda s, dx=0.0, dz=0.0: prim.place(s, tf.mul(ON_CART, tf.T(dx, 0, dz)))
    c = cart() + [("bar", prim.place(bar(), ON_CART), GREEN), ("ground", prim.box(-150, 1150, -260, 260, -6, -0.2), "#b99a6b")]
    stick = lambda dx, dz: [("hook", on(hook(), dx, dz), ORANGE), ("stick", on(rod((b - 2, 0, TAIL_H / 2 + 10), (a - 700, 0, TAIL_H / 2 + 60), 10.0), dx, dz), "#8a5a2b"),
                            ("rope", on(rod((a + 7, 0, -4), (a - 700, 0, -30), 2.5), dx, dz), "#d01818")]
    v = K.view(IMG("cart.jpg"), (215, 0, 40), 1250, 48, 26, w=1400, h=760, fov=20)
    K.shots(c + stick(-75.0, -3.0), [v])
    K.label_view(v, [("bar on the cart", (330, 120), (172, -60, 68)), ("hook", (740, 150), (275, 0, 68)), ("stick, 2 m long", (150, 330), (520, 0, 95)), ("rope", (900, 700), (520, 0, 48))], size=36)


def plate():
    from tools import stage_kit as K
    its = [K.Item("rope_hook", hook(), tf.mul(tf.Rz(25), tf.Rx(90)), brim=True), K.Item("rope_bar", bar(), tf.Rz(90))]          # the hook is thin and long: a brim
    for i in its:
        r = K.print_checks(i)
        print(i.name, r["size"], f"{i.solid.volume() * 1.24 / 1000:.0f} g", r["fails"] or "prints without support")
        assert not r["fails"]
    pl = K.Plate("rope_hook_shapes", "PLA", its)
    K.arrange(pl, gap=8.0)
    K.write_plate(pl, HERE)
    if os.environ.get("BAMBU_STUDIO"):
        from tools import ready_to_print as R
        rel = os.path.relpath(HERE, R.REPO)
        j = R.Job(rel + "/rope_hook_shapes.3mf", "PLA", ["rope_hook"], brim_mm=5.0, out=rel + "/ready", more={"layer_height": "0.28"})
        R.make(j)
        q = R.check(j)
        print("Bambu Studio:", q["time_h"], "h", q["grams"], "g", q["warnings"], q["bad"] or "OK")
        assert not q["bad"]
        os.replace(R.outer(j), os.path.join(HERE, "rope_hook_PLA.3mf"))
        os.rmdir(os.path.join(HERE, "ready"))
        os.remove(os.path.join(HERE, "rope_hook_shapes.3mf"))


if __name__ == "__main__":
    import sheet
    faults, table, _ = fit()
    assert not faults
    sums(table)
    plate()
    pictures()
    sheet.sheet()
