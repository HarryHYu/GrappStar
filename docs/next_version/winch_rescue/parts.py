"""The two small extra prints that turn the winch of plate 1 into a rescue winch on a low cart or a board.

    cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python ../docs/next_version/winch_rescue/parts.py          checks, print file, pictures

foot    screwed to the winch's front wall and to the deck. The winch stands TURNED ROUND: its front wall at the back, its open side to the front. The
        line comes in from the front at the BOTTOM of the drum, about 14 mm above the deck, straight, no bend. (The drum's top would be wrong: the
        collar winds only when the top of the drum goes towards the open side. From the top to a low hole the line would also cut the front wall.)
crank   the hand crank with a 60 mm arm instead of 110, with a hole for a pencil that stops it from spinning back

Foot's own frame: x away from the winch (0 = the winch's front wall), y as the rail's, 0 = the line, z up (0 = the deck's top).
Cart frame: x forward (0 = the winch's front wall, the winch reaches to 82), y to the left, z as above. No part of the launcher is changed."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "base")
os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]

import numpy as np                                                # noqa: E402
from shapely.geometry import LineString, Point                     # noqa: E402
from shapely.ops import unary_union                                # noqa: E402

import launch_d54 as D                                             # noqa: E402
import winch as W                                                  # noqa: E402
from cad.lib import fasteners as FF, fits, prim, tf                # noqa: E402
from tools import stage_kit as K, stages as S                      # noqa: E402

LINE_Y = -1.5                              # rail y of the line
FLOOR_W, FACE_U = W.FR_W0, -178.0          # the winch's underside and front wall in the rail frame
LONG = 30.0                                # the foot reaches this far behind the winch
SHIFT = -12.0                              # on the test cart the line runs 12 mm to the LEFT of the middle: through a window of the deck, and the crank clears wheel, axle and pin
DECK_X, DECK_H = 21.0, (-40.0, -20.0, 20.0, 40.0)      # screws into the deck: 21 mm behind the winch, these places to the left of the cart's middle
DECK_Y = tuple(-(h + SHIFT) for h in DECK_H)           # the same in the foot's own frame
AHEAD, ON_CART = 42.0, tf.T(-42.0, -SHIFT, 0.0)        # the winch's front wall stands 42 behind the cart's middle
ARM, PEN_R, PEN_D = 60.0, 38.0, 8.5
WIDE = fits.M3_HEAD_WIDE_D
HEX_PLAY = 0.35                            # a side, crank on the winch's shaft, which is 16.8 across flats (the launcher's own end is 17.0). The long crank has 17.4: 0.30 here


def turned():
    """foot's frame -> cart frame"""
    return tf.Rz(180)


def to_cart():
    """rail frame -> cart frame"""
    return tf.mul(turned(), tf.T(-FACE_U, -LINE_Y, -FLOOR_W))


T = 6.0                                    # thickness of the flat part: head 3 deep, 3 mm under it, 5 mm of screw in the deck


def foot():
    ys = [q[0] - LINE_Y for q in D.WINCH_SCREWS]                       # the winch's two screws
    y0, y1 = min(ys[0] - 7.0, min(DECK_Y) - 6.0), max(ys[1] + 7.0, max(DECK_Y) + 6.0)
    b = prim.box(12.0, LONG, y0, y1, 0.0, T)
    for y in ys:                                                       # two posts behind the winch's front wall, 45 deg to the flat part (it prints standing on its rear edge)
        a = (max(y - 8.0, y0), min(y + 8.0, y1))
        M = np.array([[1, 0, 0, 0], [0, 0, 1, a[0]], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        b = b + prim.place(prim.extrude(prim.poly_cs([(0.0, 0.0), (12.1, 0.0), (22.0, T - 0.1), (10.0, 18.0), (0.0, 18.0)]), a[1] - a[0]), M)
    for y, w in D.WINCH_SCREWS:
        b = b - prim.place(FF.m3_tap(6.5), tf.mul(tf.T(0.0, y - LINE_Y, w - FLOOR_W), tf.Ry(-90)))
    for y in DECK_Y:
        b = b - prim.cyl(fits.M3_CLEAR_D / 2, 40.0, x=DECK_X, y=y, z=-5.0) - prim.cyl(WIDE / 2, 40.0, x=DECK_X, y=y, z=3.0)
    return prim.tidy(b)


def crank():
    """As launch_d54.crank_solid, short, and with the pencil hole. Local: axis z, arm along x, handle up."""
    af, hub = W.HEX_AF + 2 * HEX_PLAY, 17.0
    a = unary_union([Point(0, 0).buffer(hub, 64), LineString([(0, 0), (ARM, 0)]).buffer(8.5, 32), Point(ARM, 0).buffer(10.5, 48)])
    c = prim.extrude(prim.shapely_cs(a.buffer(-5.0, 16).buffer(10.0, 16).buffer(-5.0, 16)), D.CRANK_T)
    rc = af / math.sqrt(3)
    c = c + prim.cyl(8.5, 48.0, x=ARM) + prim.cyl(8.5, 2.0, x=ARM, z=48.0 - 0.01, r2=6.5) - prim.cyl(3.5, 60.0, x=ARM, z=3.0)
    c = c - D._LA()._hex_prism(af, -1.0, D.CRANK_T + 1.0) - prim.cyl(rc + 0.8, 0.81, z=-0.01, r2=rc + 0.05)
    c = c - prim.cyl(PEN_D / 2, 40.0, x=PEN_R, z=-1.0)
    return prim.tidy(c - prim.place(FF.m3_counterbore(12.0, head_depth=hub - af / 2 - 3.0, head_d=WIDE, horizontal=True), tf.mul(tf.T(0, hub, D.CRANK_PIN_Z), D._z_to((0, 1, 0)))))


def crank_place(P, deg=0.0):
    """Crank on the winch's six sided end -> cart frame. CRANK_FACE: the new shaft (D70) says itself where the crank stands, so that its screw meets the hole."""
    n = W.N(P)
    Md = tf.mul(tf.T(W.U_D, -n["Y0"], n["w_d"]), tf.Rx(-90))
    return tf.mul(to_cart(), Md, tf.T(0, 0, getattr(W, "CRANK_FACE", W.GEAR_SCR_Y + 6.0)), tf.Rx(180), tf.Rz(deg))


# ------------------------------------------------------------------------------------------------ print file, pictures
def cart():
    """The test cart of docs/next_version/test_cart -> [(name, solid, colour)], z 0 = its deck's top. CART_DIR: another place for its cart.py."""
    d = os.environ.get("CART_DIR") or os.path.join(os.path.dirname(HERE), "test_cart")
    sys.path.insert(0, d)
    import cart as C
    m = lambda t: prim.from_trimesh(t).translate((0, 0, -C.TOP))
    out = [("deck", m(C.deck()), "#c9b48a")]
    for sx in (1, -1):
        for sy in (1, -1):
            out += [(f"wheel{sx}{sy}", m(C.place(C.wheel(), sx, sy)), "#5a5f65"), (f"axle{sx}{sy}", m(C.put_axle(sx, sy)), "#8b939b")]
    return out


def winch(P, crank_deg=0.0, on=None):
    """Winch, foot, crank and pencil in the cart's frame."""
    on = ON_CART if on is None else on
    A, n = S.asm(P), W.N(P)
    w = A.world(dict(cock=0.0, clutch=1.0))
    inv = tf.mul(on, to_cart(), tf.inv(n["W"]))
    col = dict(winch_frame="#aab4be", winch_drum="#d8dde2", winch_collar="#ff7a2a", winch_shaft="#4a5058", winch_bushing="#4a5058")
    k = tf.mul(on, crank_place(P, crank_deg))
    return [(q, prim.place(A.parts[q].solid, tf.mul(inv, w[q])), c) for q, c in col.items()] + \
        [("foot", prim.place(foot(), tf.mul(on, turned())), "#2f9e6e"), ("crank", prim.place(crank(), k), "#d97a00"), ("pencil", prim.place(prim.cyl(3.5, 95.0, x=PEN_R, z=-25.0), k), "#e8c040")]


def rod(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    return prim.place(prim.cyl(r, L), tf.mul(tf.T(*a), D._z_to((b - a) / L)))


OUT_Z, LIP_X = -13.6, (111.0, 119.0)       # the line slides over the round lip under the deck's front edge; middle of the line there, 0.6 below the lip (47 mm above the ground)


def line(P, r=22.6, r_line=0.5, far=None):
    """From the bottom of the drum through the deck's window to the lowest place of the round lip, along it, then to the anchor."""
    y, az = -SHIFT, W.N(P)["w_d"] - FLOOR_W
    p = [(-(W.U_D - FACE_U) - AHEAD, y, az - r), (LIP_X[0], y, OUT_Z), (LIP_X[1], y, OUT_Z)] + ([(far, y, OUT_Z - 5.0)] if far else [])
    return [rod(a, b, r_line) for a, b in zip(p, p[1:])]


def fit(P):
    """On the real cart: [faults]"""
    ms, cs, bad = winch(P), cart(), []
    for n, s, _ in ms:
        if n in ("crank", "pencil"):
            continue
        bad += [f"{n} cuts {m}" for m, q, _ in cs if (s ^ q).volume() > 0.01]
    gap = min(prim.place(crank(), tf.mul(ON_CART, crank_place(P, a))).min_gap(q, 40.0) for a in range(0, 360, 10) for _, q, _ in cs)
    for r in (20.6, 24.0, 27.0):
        bad += [f"line at r {r} cuts {n}" for l in line(P, r) for n, q, _ in cs + ms if n not in ("winch_drum", "pencil", "crank") and (l ^ q).volume() > 0.01]
    print(f"on the cart: crank passes everything by {gap:.1f} mm; faults: {bad or 'none'}")
    return bad + ([] if gap > 5.0 else ["crank too near"])


def pictures(P):
    img = lambda n: os.path.join(HERE, "img", n)
    H = 60.0
    sand = [("back", prim.box(-114, -73, -80, 80, 0.2, 95), "#8fc4ea"), ("front", prim.box(48, 112, -84, -4, 0.2, 80), "#8fc4ea"), ("top", prim.box(-114, -73, -80, 80, 95.6, 150), "#8fc4ea")]
    ms = winch(P) + cart() + sand + [("line", prim.union(line(P, r_line=1.4, far=440.0)), "#d01818"), ("ground", prim.box(-190, 520, -190, 210, -H - 6, -H - 0.2), "#b99a6b"), ("stick", prim.cyl(10.0, 160.0, x=440.0, y=-SHIFT, z=-H - 100.0), "#8a5a2b")]
    v = K.view(img("cart.jpg"), (130, 0, -10), 1500, 62, 24, w=1400, h=760, fov=18)
    K.shots(ms, [v])
    K.label_view(v, [("winch of plate 1", (330, 50), (16, 12, 62)), ("short crank (new)", (1080, 50), (-58, 135, 38)), ("line", (250, 300), (300, 12, -16)), ("anchor, set by hand", (260, 700), (440, 12, 0)),
                     ("foot (new)", (690, 50), (-48, 52, 17)), ("bags of sand", (1230, 330), (-93, 70, 92))], size=46)
    v = K.view(img("pencil.jpg"), (-15, 90, 25), 760, 62, 20, w=1100, h=760, fov=22)
    K.shots(winch(P) + [q for q in cart() if q[0] == "deck"] + [("line", prim.union(line(P, r_line=1.2)), "#d01818")], [v])
    K.label_view(v, [("pencil through the hole in the crank", (640, 50), (-22, 140, 42)), ("it leans on the wall of the winch: stop", (480, 710), (-20, 100, 36))], size=46)


def sheet():
    """One sheet, two sides: who holds what (pictures: day.py), then building, stop rules and the form."""
    import shutil
    import tempfile
    img = lambda n: os.path.join(HERE, "img", n)
    d = tempfile.mkdtemp()
    K.sheet(os.path.join(d, "WINCH_RESCUE.pdf"), "Hand winch pulls a stuck cart: who holds what", [
        ("p", "One sheet, two sides. Two people, one of them an adult. Glasses on. All calculated, nothing tried. Times and packing: SAND_DAY_PLAN.pdf. **No pipe, no cable where we dig: the owner or byda.com.au says so. No answer yet: no pulls.**"),
        ("img", img("plan.png"), 148),
        ("img", img("in_sand.jpg"), 112),
        ("t", [["Moment", "A, left of the cart, kneels", "B, left of the line, stands"],
               ["1  Anchor", "presses the stick in until it stands, then hammers", "hands off, 1 m away, checks: upright?"],
               ["2  Sink it", "wiggles the cart 2.5 cm into the sand, no deeper. Scoops a groove under the handle, half a metre forward", "first searches the lane for glass with a stick. Measures with the ruler, lays the lid"],
               ["3  Line", "turns the crank backward: the drum is free", "pulls the line out, hooks in the scale, cloth over the line"],
               ["4  Slack out", "waits for HANDS OFF. Then right: crank. Left: a finger on the orange collar", "brushes the sand off the line, lets go, steps back, says HANDS OFF"],
               ["5  Line tight", "right: crank, slowly. Left: flat on the front LEFT corner of the deck, in front of the crank's circle. Press only when the left wheels get light (from about 2.5 kg)", "both hands free. Calls every kilo, says when to stop"],
               ["6  A pause", "right: holds the arm level to the back. Left: stays on the corner", "walks round behind A, pencil in, hand away. Then A lowers the crank"],
               ["7  End", "pencil out, crank slowly back until the line is loose", "says LOOSE. Only now somebody goes to the anchor"]], [30, 70, 74]),
        ("p", "**What goes wrong first, we think:** (1) The crank or the knuckles hit the sand: the cart sits too deep. (2) The bags slide forward: if all slide 2 cm, the cart tips at 5 kg and not at 6.3. Tie all three down, two at the back. (3) The stick leans over: 5 cm further in, or a second stick behind it."),
        ("pb",),
        ("h", "Build it, stop in time, write it down"),
        ("p", "**You need:** the winch of plate 1 with 3 m of line, the two new parts (winch_rescue_PLA, 1 h 55, 55 g), 7 screws M3 x 8, 3 pencils, a luggage scale, the printed test cart with three bags of sand. **Weigh it all together: 3 kg. Lighter? Do not start, it tips too early.** Also: hammer, a stick 2 cm thick and 40 cm long, plastic lid, ruler, brush, cloth, cord to tie the bags, pen, screwdriver, glasses for everybody. No gloves at the crank and the collar."),
        ("imgs", [(img("cart.jpg"), "The crank is on the left."), (img("pencil.jpg"), "The pencil, for a pause only.")], 125),
        ("n", ["**Build.** Foot to the winch's front wall, 2 screws from inside. Foot to the back of the cart, 4 screws. Short crank on until its hole shows the shaft's hole (not there? turn it one side on), 1 screw. The line leaves at the BOTTOM of the drum, goes through the left window of the deck and out over the round lip under its front edge. Pen mark on the line 40 cm from its knot: the mark never leaves the drum.",
               "**Anchor** 1.5 m in front, by hand: a stick 2 cm thick, 20 cm deep. Scale between line and anchor. **Pull the hook by hand, let go: the number must fall again.** Not? Hold function off.",
               "**Crank** slowly: down at the front, up at the back. The finger on the orange collar only until it takes the drum along, while the line is still LOOSE. Line tight: no finger near it. "]),
        ("box", "**STOP at 5 kg on the scale. Stop means: hold the crank, then turn it slowly BACK until the line is loose.** Also when a rear wheel lifts, the anchor moves or plastic turns white. (Pull 0: 2.5 kg.) "
                "**There is no ratchet: never let go of a tight crank on purpose.** It spins back and hits. Face never over the crank, no loose sleeve or string near it. **It slips out of your hand? Do not grab it, pull hand and face away.** **A pause: only up to 3 kg, above that no pencil.** Stop with the arm level to the back, the second person puts the pencil in, lower the crank on to it. Never let it run into the pencil, it snaps. "
                "**What gives way first** is the anchor or the cart: it tips at about 6 kg on hard ground."),
        ("t", [["Pull, wheels free", "Anchor", "Highest kg", "Moved cm", "Slipped cm", "Gave way"],
               ["0  line tied to the cart itself", "none", "no more than 2.5", "", "", ""], ["1  on the floor, at home", "heavy table", "", "", "", ""], *[[f"2  wheels 2.5 cm in sand, try {k}", "stick", "", "", "", ""] for k in range(1, 6)]], [58, 22, 30, 21, 23, 20]),
        ("p", "**Pull 0:** the cart must stay, else your hand pushes it. **Pull 1:** a loop of cord low round one leg of a heavy table, scale in the loop. The table moves? Stop. **You pressed on the corner? Write P beside the kilos.** **We expect** for 3 kg: 1 kg (0.3 to 2). **It works** when it comes out (40 cm) in 4 of 5 tries and the anchor slipped less than 10 cm. **Locked wheels:** see the sand test."),
    ])
    shutil.copy(os.path.join(d, "WINCH_RESCUE.pdf"), HERE)


def main():
    P = S._P()
    its = [K.Item("rescue_foot", foot(), tf.Ry(90), brim=True), K.Item("rescue_crank", crank(), tf.I4, brim=True)]
    for i in its:
        r = K.print_checks(i)
        print(i.name, r["size"], f"{i.solid.volume() * 1.24 / 1000:.0f} g", r["fails"] or "prints without support")
        assert not r["fails"]
    pl = K.Plate("winch_rescue_shapes", "PLA", its)
    K.arrange(pl, gap=20.0)
    K.write_plate(pl, HERE)
    if os.environ.get("BAMBU_STUDIO"):
        from tools import ready_to_print as R
        rel = os.path.relpath(HERE, R.REPO)
        j = R.Job(rel + "/winch_rescue_shapes.3mf", "PLA", "plate", out=rel + "/ready")
        R.make(j)
        q = R.check(j)
        print("Bambu Studio:", q["time_h"], "h", q["grams"], "g", q["warnings"], q["bad"] or "OK")
        assert not q["bad"]
        os.replace(R.outer(j), os.path.join(HERE, "winch_rescue_PLA.3mf"))
        os.rmdir(os.path.join(HERE, "ready"))
        os.remove(os.path.join(HERE, "winch_rescue_shapes.3mf"))
    assert not fit(P)
    pictures(P)
    sheet()


if __name__ == "__main__":
    main()
