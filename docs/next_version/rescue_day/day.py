"""The rescue day on one page: who holds what, where nobody stands.  cd base; ../kedge/.venv/bin/python ../docs/next_version/rescue_day/day.py
Shapes: ../winch_rescue/parts.py and ../test_cart/cart.py. No new part."""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "winch_rescue"))
import parts as W                                                 # noqa: E402
from cad.lib import prim                                          # noqa: E402
from tools import stage_kit as K, stages as S                     # noqa: E402

IMG = lambda n: os.path.join(HERE, "img", n)
RED = "#d01818"


def plan():
    """from above, true scale: solids of cart and winch projected on the ground"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Ellipse, Rectangle
    plt.rcParams["font.family"] = "Liberation Sans"
    f, a = plt.subplots(figsize=(13, 5.6))
    a.add_patch(Rectangle((-1000, -300), 3700, 600, fc="#f6c9c4", ec="none"))
    for n, s, c in W.cart() + W.winch(S._P()):
        for p in s.project().to_polygons():
            a.fill(p[:, 0], p[:, 1], fc=c if n != "pencil" else "none", ec="k" if n != "pencil" else "none", lw=.4, zorder=3)
    y = -W.SHIFT
    a.plot([-60, 1000], [y, y], color=RED, lw=2.5, zorder=4)
    a.plot([1230, 1600], [y, y], color=RED, lw=2.5, zorder=4)
    a.add_patch(Rectangle((1000, y - 45), 230, 90, fc="#ffffff", ec="k", zorder=5))
    a.add_patch(Circle((1600, y), 28, fc="#7a5a34", ec="k", zorder=5))
    T = lambda x, q, t, **k: a.text(x, q, t, fontsize=k.pop("fs", 15), ha=k.pop("ha", "center"), va="center", zorder=9, **k)
    T(1115, y - 110, "scale on a lid"); T(1640, y - 110, "stick"); T(620, y - 70, "line")
    for x, q, t, c in ((-130, 560, "A", "#2a6fb0"), (1050, 720, "B", "#2f8f4e"), (-560, 800, "adult", "#777777")):
        a.add_patch(Ellipse((x, q), 330, 230, fc=c, ec="k", zorder=6)); T(x, q, t, fs=19 if len(t) == 1 else 15, color="w", weight="bold")
    a.plot([-190, -118], [450, 160], color="#2a6fb0", lw=6, zorder=6); a.plot([-60, 60], [450, 60], color="#2a6fb0", lw=6, zorder=6)
    T(-300, 370, "right hand:\ncrank", ha="right"); T(110, 400, "left hand: presses\nthe front sand bag", ha="left")
    T(1240, 720, "reads the scale aloud,\n70 cm beside the line", ha="left")
    a.annotate("", (150, 700), (860, 760), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#2f8f4e", connectionstyle="arc3,rad=0.12", mutation_scale=22)); T(500, 890, "only for a pause: B brings the pencil", fs=14)
    T(2150, 0, "NOBODY HERE", weight="bold", color=RED, fs=18); T(-700, 0, "NOBODY\nHERE", weight="bold", color=RED, fs=18)
    T(850, -420, "nobody on this side, nobody steps over the line", color=RED)
    a.set_xlim(-1000, 2700); a.set_ylim(-500, 1000); a.set_aspect("equal"); a.axis("off")
    f.subplots_adjust(0, 0, 1, 1)
    f.savefig(IMG("plan.png"), dpi=110)
    plt.close(f)


def dug_in():
    P, y, z = S._P(), -W.SHIFT, -35.0                              # sand's surface 25 above the wheels' foot; the deck's top is 60. At the axles (47.5) the crank would dip 20 mm into it
    sand = prim.box(-230, 560, -210, 230, -110, z) - prim.box(-20, 520, 122, 180, z - 25, z + 1)                     # hollow for the knuckles
    ms = W.cart() + W.winch(P, 354.0) + [("sand", sand, "#d9c391"), ("back", prim.box(-114, -73, -80, 80, 0.2, 95), "#8fc4ea"), ("front", prim.box(48, 112, -84, -4, 0.2, 80), "#8fc4ea"),
                                         ("line", prim.union(W.line(P, r_line=1.4, far=480.0)), RED), ("lid", prim.box(415, 540, y - 55, y + 55, z + 0.1, z + 3), "#5f7f5f"), ("scale", prim.box(425, 530, y - 30, y + 30, z + 3, z + 22), "#eeeeee")]
    v = K.view(IMG("dug_in.jpg"), (130, 20, 0), 1500, 52, 27, w=1400, h=720, fov=19)
    K.shots(ms, [v])
    K.label_view(v, [("line, 2 cm above the sand", (330, 90), (300, y, -16)), ("scale on a lid", (180, 420), (470, y, z + 22)), ("groove for the knuckles", (1120, 670), (150, 165, z - 10)), ("arm level to the back: only here a pause", (930, 60), (-100, 140, 40))], size=34)


def sheet():
    d = tempfile.mkdtemp()
    K.sheet(os.path.join(d, "RESCUE_DAY.pdf"), "Rescue day: who holds what", [
        ("p", "Two people and an adult, glasses on. A dry run on paper, nobody has done it. First WINCH_RESCUE.pdf, it has the stop rules and the form. **Stop at 5 kg on the scale.**"),
        ("img", IMG("plan.png"), 160),
        ("img", IMG("dug_in.jpg"), 112),
        ("t", [["Moment", "A, left of the cart, kneels", "B, left of the line, stands"],
               ["1  Anchor", "presses the stick in until it stands, then hammers", "hands off, 1 m away, checks: upright?"],
               ["2  Dig in", "wiggles the cart 2.5 cm into the sand, no deeper. Scoops a groove under the handle, half a metre forward", "measures with the ruler, lays the lid"],
               ["3  Line", "turns the crank backward: the drum is free", "pulls the line out, hooks in the scale, cloth over the line"],
               ["4  Slack out", "right: crank. Left: a finger on the orange collar", "keeps the line out of the sand, brushes it, lets go, steps back"],
               ["5  Line tight", "right: crank, slowly. Left: on the front bag, straight down", "both hands free. Calls every kilo, says STOP"],
               ["6  Pause, under 3 kg", "right: holds the arm level to the back. Left: stays on the bag", "walks round behind A, pencil in, hand away. Then A lowers the crank"],
               ["7  End", "pencil out, crank slowly back until the line is loose", "says LOOSE. Only now somebody goes to the anchor"]], [30, 70, 74]),
        ("p", "**What goes wrong first, we think:** (1) The crank or the knuckles hit the sand: the cart sits too deep. Lift it, 2.5 cm only. (2) The front bag slides forward: 2 cm bring tipping down from 6.3 to 5 kg. Tie both bags, the heavy one at the back. (3) The stick leans over: stop, 5 cm further in, or a second stick behind it. **From the house, on no list yet:** hammer, plastic lid, brush, ruler, two spare pencils."),
    ])
    shutil.copy(os.path.join(d, "RESCUE_DAY.pdf"), HERE)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    plan()
    dug_in()
    sheet()
