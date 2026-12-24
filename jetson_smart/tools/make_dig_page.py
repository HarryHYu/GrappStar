"""The paper dots (DIG_IN_DOTS.pdf, true size) and the sketch for DIG_IN.md.   python tools/make_dig_page.py   (needs matplotlib)"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RED, BLUE, GREEN = "#dc1e28", "#145ad2", "#14a03c"


def dots():
    f = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
    a = f.add_axes([0, 0, 1, 1])
    a.set_xlim(0, 210)
    a.set_ylim(0, 297)
    a.axis("off")
    a.text(20, 275, "Paper dots for DIG_IN.md. Print at 100 %, not \"fit to page\".", fontsize=13)
    a.plot([20, 120], [262, 262], "k", lw=1)
    for x in (20, 120):
        a.plot([x, x], [259, 265], "k", lw=1)
    a.text(125, 260, "must be 10 cm long", fontsize=11)
    a.text(20, 246, "For the 4 cm wheel: cut along the black circle, glue it flat on the wheel. One is enough, the others are spare.", fontsize=10)
    for i in range(4):
        x, y = 40 + 42 * i, 218
        a.add_patch(Circle((x, y), 17, fill=False, ec="k", lw=.6))
        a.add_patch(Circle((x, y), 4.5, color=BLUE, lw=0))
        a.add_patch(Circle((x + 11, y), 4, color=RED, lw=0))
    a.text(20, 186, "For the tin: two of these on its side wall, level, about 17 cm apart. The others are spare.", fontsize=10)
    for i in range(6):
        a.add_patch(Circle((30 + 28 * i, 170), 5, color=GREEN, lw=0))
        a.add_patch(Rectangle((20 + 28 * i, 160), 20, 20, fill=False, ec="k", lw=.6))
    a.text(20, 143, "For a bigger wheel, for example the 9.5 cm wheels of the big cart: add   --wheel 95 --dot 32", fontsize=10)
    a.add_patch(Circle((65, 95), 42, fill=False, ec="k", lw=.6))
    a.add_patch(Circle((65, 95), 9, color=BLUE, lw=0))
    a.add_patch(Circle((97, 95), 8, color=RED, lw=0))
    for x in (140, 175):
        a.add_patch(Circle((x, 95), 9, color=GREEN, lw=0))
        a.add_patch(Rectangle((x - 13, 82), 26, 26, fill=False, ec="k", lw=.6))
    a.text(20, 35, "Middle of blue to middle of red: 11 mm on the small ones, 32 mm on the big one. Measure it on the paper.", fontsize=10)
    f.savefig(os.path.join(HERE, "DIG_IN_DOTS.pdf"), metadata={"CreationDate": None})
    f.savefig("/tmp/dots.png" if not os.environ.get("OUT") else os.environ["OUT"] + "/dots.png", dpi=60)


def sketch():
    f, (a, g) = plt.subplots(1, 2, figsize=(14.5, 4.6), gridspec_kw=dict(width_ratios=[440, 200], wspace=.02))
    a.set_xlim(-95, 345)
    a.set_ylim(-88, 108)
    a.set_aspect("equal")
    a.axis("off")
    a.add_patch(Rectangle((0, -50), 300, 45, color="#f1ece0"))                                   # salt
    a.plot([0, 0, 300, 300], [0, -52, -52, 0], color="#555", lw=4)                                # tin
    a.plot([-95, 345], [-55, -55], color="#a98", lw=3)
    a.plot([-28, -28], [-55, -88], color="#a98", lw=3)
    wx, wy = 150, 11
    a.add_patch(Circle((wx, wy), 20, color="#555"))
    a.add_patch(Circle((wx, wy), 17, color="white"))
    a.add_patch(Circle((wx, wy), 4.5, color=BLUE))
    a.add_patch(Circle((wx + 7.8, wy + 7.8), 4, color=RED))
    a.add_patch(Rectangle((0, -5.4), 300, .8, color="#d8d0bd"))
    a.add_patch(Polygon([[-60, 1], [-60, 4], [wx + 26, 21], [wx + 26, 18]], color="#d9b44a", zorder=0))     # ruler
    a.add_patch(Circle((wx, wy + 25), 4, color="#e0a030"))                                         # the pencil, seen from its end
    a.add_patch(Rectangle((wx - 11, wy + 29), 22, 6, color="#b87333"))                             # coins
    a.plot([0, -8, -20, -28], [2, 4, 0, -8], color="#777", lw=3)                                   # guide
    a.plot([wx - 10, -8, -28, -36], [8, 5, 0, -12], color="#222", lw=1.2, zorder=0)
    a.plot([-36, -36], [-12, -58], color="#222", lw=1.2)
    a.add_patch(Polygon([[-46, -58], [-26, -58], [-29, -82], [-43, -82]], color="#e8e8e8", ec="#555"))
    for x in (65, 235):
        a.add_patch(Circle((x, -38), 5, color=GREEN))
    a.add_patch(FancyArrowPatch((190, 14), (235, 14), arrowstyle="-|>", mutation_scale=18, color="#222"))
    a.add_patch(Arc((wx, wy), 52, 52, theta1=25, theta2=85, color="#222", lw=1.5))
    a.add_patch(FancyArrowPatch((wx + 22.8, wy + 12.5), (wx + 24.8, wy + 7.5), arrowstyle="-|>", mutation_scale=12, color="#222"))

    def say(s, p, q, ha="center"):
        a.annotate(s, p, q, fontsize=11, ha=ha, va="center", arrowprops=dict(arrowstyle="-", color="#999", lw=.8))
    say("coins on a pencil", (wx - 8, 40), (75, 74))
    say("the drill motor is hidden behind the wheel,\ntaped across under the ruler. Wheel on its shaft", (wx + 14, wy + 14), (238, 92))
    say("ruler, its end\nslides on the rim", (-40, 5), (-45, 55))
    say("paper dots", (wx + 13, wy + 4), (205, 45), "left")
    say("two green dots", (235, -38), (305, -70), "left")
    say("cup with salt\npulls back", (-46, -70), (-92, -30), "left")
    a.text(20, -72, "tin with loose salt, seen by the phone", fontsize=11)
    # from the front, along the ruler: why it does not tip over
    g.set_xlim(-60, 140)
    g.set_ylim(-88, 108)
    g.set_aspect("equal")
    g.axis("off")
    g.add_patch(Rectangle((-40, -50), 140, 45, color="#f1ece0"))
    g.plot([-40, -40, 100, 100], [0, -52, -52, 0], color="#555", lw=4)
    g.add_patch(Rectangle((-9, wy - 20), 18, 40, color="#555"))
    g.plot([9, 38], [wy, wy], color="#888", lw=3)
    g.add_patch(Rectangle((38, wy - 5), 24, 10, color="#9a9a9a"))
    g.add_patch(Rectangle((35, wy + 5), 30, 3, color="#d9b44a"))
    g.add_patch(Rectangle((37, wy + 8), 9, 4, color="#e58fa0"))
    g.plot([-14, 106], [wy + 32, 3], color="#e0a030", lw=6, solid_capstyle="butt")
    g.add_patch(Rectangle((-11, wy + 33), 20, 7, color="#b87333"))

    def tell(s, p, q, ha="center"):
        g.annotate(s, p, q, fontsize=11, ha=ha, va="center", arrowprops=dict(arrowstyle="-", color="#999", lw=.8))
    tell("coins right above the wheel", (-4, wy + 40), (-58, 76), "left")
    tell("pencil, slides on\nthe side rim", (92, 7), (108, 52))
    tell("motor under the ruler", (48, wy - 5), (30, -30))
    tell("bit of eraser", (43, wy + 10), (84, 90))
    g.text(30, -72, "the same from the front", fontsize=11, ha="center")
    f.savefig(os.path.join(HERE, "pictures", "7_dig_in.png"), dpi=130, bbox_inches="tight")


dots()
sketch()
