"""Two drawings for the page: what corners do to a pull, and how a line gets into the wheels.  python picture.py"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib.transforms import Affine2D

HERE = os.path.dirname(os.path.abspath(__file__))
RED, BODY, WHEEL, TREE = "#c81818", "#c9b48a", "#454b52", "#7a5a34"
plt.rcParams["font.family"] = "Liberation Sans"


def rover(ax, x, y, deg, s=1.0):
    t = Affine2D().scale(s).rotate_deg(deg).translate(x, y) + ax.transData
    ax.add_patch(Rectangle((-1.16, -.88), 2.32, 1.76, fc=BODY, ec="k", lw=1, transform=t, zorder=3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(Rectangle((sx * .98 - .47, sy * .97 - .08), .94, .16, fc=WHEEL, ec="k", lw=.6, transform=t, zorder=4))
    ax.annotate("", (x + 1.0 * s * math.cos(math.radians(deg)), y + 1.0 * s * math.sin(math.radians(deg))), (x - .6 * s * math.cos(math.radians(deg)), y - .6 * s * math.sin(math.radians(deg))), arrowprops=dict(arrowstyle="-|>", lw=1.6), zorder=5)


def main():
    f, ax = plt.subplots(1, 2, figsize=(13, 4.3), width_ratios=(1.15, 1))
    a = ax[0]
    a.plot([0, 5.0, 5.0, 10], [0, 0, 4.0, 4.0], color=RED, lw=3, zorder=1)
    a.add_patch(Circle((4.72, .3), .3, fc=TREE)); a.add_patch(Circle((5.28, 3.7), .3, fc=TREE))
    a.add_patch(Circle((-.35, 0), .35, fc="#2a6fb0"))
    a.text(-.7, -.95, "You pull 10 kg", fontsize=15); a.text(5.3, 1.6, "after one corner\n5.5 kg", fontsize=15); a.text(5.3, 4.45, "after two corners 3 kg", fontsize=15)
    rover(a, 11.0, 4.0, 0, .75)
    a.text(9.2, 2.6, "stuck rover", fontsize=13)
    a.set_xlim(-1, 12.4); a.set_ylim(-1.3, 5.2)
    b = ax[1]
    # left: line tied to the edge, rover turned by 110 degrees: the tight line runs over a wheel
    def line(cx, deg, back):
        r = math.radians(deg)
        p = (cx - back * math.cos(r), 2.6 - back * math.sin(r))
        rover(b, cx, 2.6, deg)
        if back > 1.3:
            b.plot([cx - 1.16 * math.cos(r), p[0]], [2.6 - 1.16 * math.sin(r), p[1]], color="#d97a00", lw=5, zorder=5)
        b.plot([p[0], p[0] - 4.2 if cx > 5 else p[0] - 2.6], [p[1], p[1]], color=RED, lw=3, zorder=6)
    line(2.7, 110, 1.16)
    line(9.6, 110, 3.4)
    b.text(.2, 5.0, "Tied to the edge:\nline lies on the wheel", fontsize=14); b.text(6.7, 5.0, "With a tail (orange):\nit stays clear", fontsize=14)
    b.set_xlim(-.2, 12); b.set_ylim(-1.1, 6.3)
    for q in ax:
        q.set_aspect("equal"); q.axis("off")
    f.subplots_adjust(.01, .01, .99, .99, .03)
    f.savefig(os.path.join(HERE, "img", "rope.png"), dpi=120)


if __name__ == "__main__":
    main()
