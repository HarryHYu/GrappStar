#!/usr/bin/env python3
"""Make the drawings and the PDF of the study guide. The text is KNOW_YOUR_MACHINE.md, the PDF is only a print of it.

    kedge/.venv/bin/python docs/learn/make_learn.py           drawings, check of all sums, PDF
    kedge/.venv/bin/python docs/learn/make_learn.py --text    only the check and the PDF
"""
import importlib.util, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIG = os.path.join(HERE, "fig")
TITLE = "Know your machine"
K, A, GREY, SOIL = "#000000", "#c8420a", "#d9d9d9", "#efe9df"        # black, ONE accent colour, two quiet fills
MM = 1 / 25.4


def setup():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for d in ("/usr/share/fonts/truetype/liberation", "/System/Library/Fonts/Supplemental", "/Library/Fonts"):
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.startswith(("LiberationSans-", "Arial")) and f.endswith(".ttf"):
                    font_manager.fontManager.addfont(os.path.join(d, f))
    have = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({"font.family": "Liberation Sans" if "Liberation Sans" in have else "Arial", "font.size": 8.5, "axes.linewidth": .8, "text.color": K, "axes.edgecolor": K,
                         "axes.labelcolor": K, "xtick.color": K, "ytick.color": K, "savefig.dpi": 200})
    return plt


def sheet(plt, w, h, n=1, equal=True, **kw):
    """a sheet of w x h mm; the drawing unit is the millimetre when there is one panel"""
    fig, axs = plt.subplots(1, n, figsize=(w * MM, h * MM), **kw)
    for a in ([axs] if n == 1 else axs):
        a.axis("off")
        if equal:
            a.set_aspect("equal")
    if n == 1:
        fig.subplots_adjust(0, 0, 1, 1)
        axs.set_xlim(0, w), axs.set_ylim(0, h)
    return fig, axs


def save(plt, fig, name):
    fig.savefig(os.path.join(FIG, name), facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, text, fc="white", ec=K, lw=.9, tc=K, fs=8, bold=False):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, weight="bold" if bold else "normal", linespacing=1.15)


def arr(ax, a, b, c=K, lw=1.1, style="-|>", ls="-", ms=8, cs=None, z=3):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle=style, color=c, lw=lw, ls=ls, mutation_scale=ms, shrinkA=0, shrinkB=0, connectionstyle=cs), zorder=z)


def rot(p, deg, o=(0, 0)):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(o[0] + x * c - y * s, o[1] + x * s + y * c) for x, y in p]


# ------------------------------------------------------------------------------------------------ the drawings
def mission(plt):
    from matplotlib.patches import Circle, Polygon
    fig, axs = sheet(plt, 174, 54, 3)
    fig.subplots_adjust(.005, .0, .995, .90, wspace=.03)
    SL = 18

    def up(x):
        return x * math.tan(math.radians(SL))

    def rover(ax, x):
        o = (x, up(x))
        ax.add_patch(Polygon(rot([(-7, 4), (7, 4), (7, 8), (-7, 8)], SL, o), fc=GREY, ec=K, lw=.9))
        for q in (-4.5, 4.5):
            ax.add_patch(Circle(rot([(q, 2.6)], SL, o)[0], 2.6, fc="white", ec=K, lw=.9))
        ax.add_patch(Polygon(rot([(-5, 8), (4, 14.5), (5, 13), (-4, 7)], SL, o), fc="white", ec=K, lw=.9))
        return rot([(4.6, 13.8)], SL, o)[0]

    def dart(ax, x, y, deg, drills=False):
        ax.add_patch(Polygon(rot([(-4, -1.3), (3, -1.3), (5, 0), (3, 1.3), (-4, 1.3)], deg, (x, y)), fc=K, ec=K, lw=.6, zorder=5))
        if drills:
            for q in ((2.2, -1), (1.2, -1)):
                p = rot([q, (q[0] - 4.6, q[1] - 5.4)], deg, (x, y))
                ax.plot(*zip(*p), color=A, lw=2.0, zorder=4)
        return rot([(-4, 0)], deg, (x, y))[0]

    for i, ax in enumerate(axs):
        ax.set_xlim(-1, 57), ax.set_ylim(-3, 41)
        ax.add_patch(Polygon([(-1, up(-1)), (57, up(57)), (57, -3), (-1, -3)], fc=SOIL, ec="none"))
        ax.plot([-1, 57], [up(-1), up(57)], color=K, lw=1)
    ax = axs[0]
    m = rover(ax, 10)
    xs = [m[0] + 1 + t for t in range(0, 27)]
    f = lambda x: m[1] + .8 + .95 * (x - m[0] - 1) - .022 * (x - m[0] - 1) ** 2
    ax.plot(xs, [f(x) for x in xs], color=A, lw=1.2)
    dart(ax, xs[-1] + 3, f(xs[-1]) + .1, -8)
    ax.set_title("1  Throw: springs throw the dart,\nthe line runs out behind it", fontsize=8.5, loc="left", pad=1)
    ax = axs[1]
    m = rover(ax, 18)
    t = dart(ax, 46, up(46) + 1.5, SL, True)
    ax.plot([m[0], t[0]], [m[1], t[1]], color=A, lw=1.2)
    arr(ax, rot([(10, 3)], SL, (18, up(18)))[0], rot([(20, 3)], SL, (18, up(18)))[0], lw=1.6)
    ax.set_title("2  Hold and pull: drills go in,\nthe winch pulls the rover up", fontsize=8.5, loc="left", pad=1)
    ax = axs[2]
    m = rover(ax, 24)
    t = dart(ax, 48, up(48) + 1.5, SL)
    ax.plot([m[0], t[0]], [m[1], t[1]], color=A, lw=1.2)
    arr(ax, rot([(25, 11.5)], SL, (24, up(24)))[0], rot([(14, 11.5)], SL, (24, up(24)))[0], lw=1.6)
    ax.set_title("3  Let go: drills turn out,\nthe dart is reeled home", fontsize=8.5, loc="left", pad=1)
    save(plt, fig, "mission.png")


def two_ways(plt):
    fig, ax = sheet(plt, 174, 66)
    ax.text(2, 61.5, "Motor turns FORWARD", weight="bold", fontsize=9)
    ax.text(2, 26.5, "Motor turns BACKWARD", weight="bold", fontsize=9)
    for y, f in ((36, 1), (1, 0)):
        on, off = dict(fc="#fbe9e1", ec=A, lw=1.4), dict(fc="white", ec="#777777", tc="#555555")
        box(ax, 2, y + 5, 27, 13, "wiper motor\nand gears", **on)
        box(ax, 37, y + 5, 24, 13, "main shaft", **on)
        arr(ax, (29, y + 11.5), (37, y + 11.5), A)
        box(ax, 70, y + 12.5, 43, 9.5, "one-way bearing 1 GRIPS" if f else "bearing 1 SLIPS,\nbearing 2 locks the big gear", fs=7.8, **(on if f else off))
        box(ax, 70, y + 1, 43, 9.5, "collar screws itself OUT:\ndrum is free" if f else "collar screws itself IN:\ndrum must turn", fs=7.8, **(off if f else on))
        box(ax, 121, y + 12.5, 51, 9.5, "big gear pulls the sled back,\nthen its gap lets it go" if f else "sled stays at rest", fs=7.8, **(on if f else off))
        box(ax, 121, y + 1, 51, 9.5, "line can run out with the dart" if f else "line is wound in:\npull the rover, fetch the dart", fs=7.8, **(off if f else on))
        for yy, act in ((y + 17.2, f), (y + 5.7, not f)):
            c = A if act else "#777777"
            arr(ax, (61, y + 11.5), (70, yy), c)
            arr(ax, (113, yy), (121, yy), c)
    ax.plot([2, 172], [31.5, 31.5], color="#999999", lw=.6)
    save(plt, fig, "two_ways.png")


def gear_gap(plt):
    from matplotlib.patches import Circle, Polygon, Rectangle
    fig, axs = sheet(plt, 174, 52, 3)
    fig.subplots_adjust(.0, .0, 1, .84, wspace=.0)
    m, z, R = 2.5, 40, 50.0
    p = math.pi * m

    def gear(ax, first):
        """27 teeth, counted against the clock from the angle `first` of the first tooth; the gear turns clockwise, the sled goes to the right"""
        pts = []
        for i in range(40):
            a = first + 9 * i
            if i < 27:
                for da, r in ((-2.6, 47), (-1.3, 52.5), (1.3, 52.5), (2.6, 47)):
                    pts.append((r * math.cos(math.radians(a + da)), r * math.sin(math.radians(a + da))))
            else:
                pts.append((47 * math.cos(math.radians(a)), 47 * math.sin(math.radians(a))))
        ax.add_patch(Polygon(pts, fc=GREY, ec=K, lw=.8))
        g0, g1 = first + 27 * 9 - 4.5, first + 360 - 4.5
        q = [(55 * math.cos(math.radians(a)), 55 * math.sin(math.radians(a))) for a in [g0 + (g1 - g0) * i / 40 for i in range(41)]]
        ax.plot(*zip(*q), color=A, lw=2)
        ax.add_patch(Circle((0, 0), 9, fc="white", ec=K, lw=.8))

    def sled(ax, x0):
        pts = [(x0, 63), (x0, 54)]
        for i in range(27):
            c = x0 + 6 + p * i
            pts += [(c - 3, 54), (c - 1.4, 47.8), (c + 1.4, 47.8), (c + 3, 54)]
        pts += [(x0 + 12 + 26 * p, 54), (x0 + 12 + 26 * p, 63)]
        ax.add_patch(Polygon(pts, fc="white", ec=K, lw=.8))

    rack0 = -6.0                                         # a tooth of the sled at x = 0 mod p, a gap of the gear at the top
    for ax, (t, first, x0) in zip(axs, (("Drawing: the teeth pull\nthe sled back (to the right)", 90 - 4.5 - 9 * 9, rack0 - p * 10 - p / 2 + p / 2),
                                       ("Fully drawn: only the\nlast tooth still holds", 90 + 4.5 - 9 * 27, rack0 - p * 0 + 0.0),
                                       ("Gap on top: nothing holds,\nthe springs pull the sled", 90 + 4.5 - 9 * 27 - 40, rack0 - p * 14))):
        ax.set_xlim(-97, 97), ax.set_ylim(-57, 78)
        gear(ax, first)
        sled(ax, x0)
        for q in (-98, 84):                               # the sled goes on: cut it off before the next picture
            ax.add_patch(Rectangle((q, 44), 14, 22, fc="white", ec="none", zorder=5))
        ax.set_title(t, fontsize=8.5, loc="left", x=.04, pad=1)
        if "nothing" not in t:
            ax.annotate("", xy=(22, 33), xytext=(-22, 33), arrowprops=dict(arrowstyle="-|>", color=K, lw=1.3, mutation_scale=9, connectionstyle="arc3,rad=-.35"))
    axs[0].text(0, -20, "big gear", ha="center", fontsize=8), axs[0].text(6, 66, "sled with teeth", ha="center", fontsize=8)
    axs[1].text(-58, 4, "gap", ha="right", va="center", color=A, fontsize=8.5, weight="bold")
    arr(axs[0], (58, 71), (82, 71), lw=1.6)
    arr(axs[2], (0, 71), (-40, 71), A, lw=2.2)
    save(plt, fig, "gear_gap.png")


def collar(plt):
    from matplotlib.patches import Polygon, Rectangle
    fig, axs = sheet(plt, 174, 56, 2)
    fig.subplots_adjust(.0, .0, 1, .87, wspace=.0)
    for ax, inn in zip(axs, (0, 1)):
        ax.set_xlim(0, 87), ax.set_ylim(0, 47)
        ax.add_patch(Rectangle((3, 19), 80, 8, fc="white", ec=K, lw=.9))                 # shaft
        for i in range(9):
            ax.plot([44 + 3.6 * i, 46.4 + 3.6 * i], [19, 27], color=K, lw=.8)            # its screw thread
        for s in (1, -1):                                                                # drum: cut above and below the shaft
            y = lambda v: 23 + s * v
            ax.add_patch(Polygon([(12, y(4.6)), (12, y(19)), (15, y(19)), (15, y(11)), (31, y(11)), (31, y(19)), (34, y(19)), (34, y(4.6))], fc=GREY, ec=K, lw=.9))
            for r in range(3):
                for c in range(7):
                    ax.plot([16.2 + 2.25 * c], [y(12.2 + 2.1 * r)], "o", ms=3.6, mfc="white", mec=K, mew=.6)
            ax.add_patch(Polygon([(34, y(6)), (39, y(6)), (39, y(11)), (34, y(11))], fc=GREY, ec=K, lw=.9))          # claw of the drum
            x = 39 if inn else 48
            ax.add_patch(Polygon([(x, y(4.3)), (x + 14, y(4.3)), (x + 14, y(14)), (x, y(14)), (x, y(11.4)), (x - (4.6 if inn else 5), y(11.4)), (x - (4.6 if inn else 5), y(14)), (x - (4.6 if inn else 5), y(14.0)), (x, y(14))], fc=A, ec=K, lw=.9, alpha=.9))
            ax.add_patch(Rectangle((x - 5, min(y(11.4), y(14))), 5, 2.6, fc=A, ec=K, lw=.9))
        ax.set_title("Backward: the collar has walked IN. Its teeth grip,\nthe shaft turns the drum: winding" if inn else "Forward: the collar has walked OUT.\nThe drum is free: the line can fly out", fontsize=8.5, loc="left", x=.03, pad=1)
        arr(ax, (52 if inn else 41, 44.5), (41 if inn else 52, 44.5), A, lw=2)
        ax.text(23, 1.2, "drum with line", ha="center", fontsize=8)
        ax.text(60, 5.8, "screw collar", fontsize=8, color=A)
        ax.text(64.5, 29, "shaft with a\ncoarse thread", fontsize=8)
    save(plt, fig, "collar.png")


def energy(plt):
    fig, ax = plt.subplots(figsize=(84 * MM, 58 * MM))
    fig.subplots_adjust(.14, .17, .98, .97)
    x1, x2, f = 24, 265, lambda x: 4 + .114 * x
    ax.fill([x1, x1, x2, x2], [0, f(x1), f(x2), 0], fc="#f6d8ca", ec="none")
    ax.plot([0, x1], [4, f(x1)], color=K, lw=1, ls="--"), ax.plot([x1, x2], [f(x1), f(x2)], color=A, lw=2)
    for x in (x1, x2):
        ax.plot([x, x], [0, f(x)], color=K, lw=.8)
    ax.text(8, 9.4, "6.7 N", fontsize=8.5), ax.text(214, 35.4, "34.2 N", fontsize=8.5)
    ax.text(150, 10, "area = work\n= 4.9 J", ha="center", va="center", fontsize=9.5, weight="bold")
    ax.set_xlim(0, 285), ax.set_ylim(0, 40), ax.set_xticks([0, 24, 100, 200, 265]), ax.set_xticklabels(["0", "24", "100", "200", "265"])
    ax.set_xlabel("how far one spring is stretched (mm)"), ax.set_ylabel("its force (N)")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(plt, fig, "energy.png")


def throw(plt):
    from matplotlib.patches import Rectangle
    fig, ax = plt.subplots(figsize=(130 * MM, 47 * MM))
    fig.subplots_adjust(.095, .20, .99, .98)
    d = json.load(open(os.path.join(ROOT, "base/out/d51/physics/d51_physics.json"), encoding="utf-8"))      # speed and brake from the simulation, never typed here
    v, h, g, m, th = d["at_34"]["v_muzzle"], .47, 9.81, d["cad"]["dart_kg"], math.radians(34)

    def path(F):
        x, y, vx, vy, P = 0, h, v * math.cos(th), v * math.sin(th), []
        while y >= 0:
            P.append((x, y))
            s = math.hypot(vx, vy)
            vx -= F / m * vx / s * 1e-3
            vy -= (g + F / m * vy / s) * 1e-3
            x, y = x + vx * 1e-3, y + vy * 1e-3
        return P
    a, b = path(0), path(d["spin_up"]["drag_n"])
    ax.plot(*zip(*a), color=K, lw=1.1, ls="--"), ax.plot(*zip(*b), color=A, lw=2)
    ax.plot([0, 7.6], [0, 0], color=K, lw=1)
    ax.plot([-.35, 0], [h - .35 * math.tan(th), h], color=K, lw=4)
    ax.annotate("", xy=(0, h), xytext=(0, 0), arrowprops=dict(arrowstyle="<->", lw=.8, shrinkA=0, shrinkB=0)), ax.text(.06, .16, "0.47 m", fontsize=8.5)
    ax.plot([0, 1.1], [h, h], color=K, lw=.6), ax.text(.62, h + .09, "34°", fontsize=8.5)
    ax.text(4.35, 1.05, f"without the line: {a[-1][0]:.1f} m", fontsize=8.5), ax.text(1.25, .62, f"with the line braking: {b[-1][0]:.1f} m", fontsize=8.5, color=A)
    ax.set_xlim(-.45, 7.6), ax.set_ylim(-.02, 1.75), ax.set_aspect("equal"), ax.set_xlabel("distance (m)"), ax.set_ylabel("height (m)")
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    save(plt, fig, "throw.png")
    return a[-1][0], b[-1][0]


def slope(plt):
    from matplotlib.patches import Circle, Polygon
    fig, ax = sheet(plt, 84, 62)
    ax.add_patch(Polygon([(2, 4), (82, 4), (82, 4 + 80 * math.tan(math.radians(30)))], fc=SOIL, ec=K, lw=.9))
    o = (38, 4 + 36 * math.tan(math.radians(30)))
    ax.add_patch(Polygon(rot([(-8, 4), (8, 4), (8, 10), (-8, 10)], 30, o), fc=GREY, ec=K, lw=.9))
    for q in (-5, 5):
        ax.add_patch(Circle(rot([(q, 2.6)], 30, o)[0], 2.6, fc="white", ec=K, lw=.9))
    c = rot([(0, 7)], 30, o)[0]
    L = 24.0
    arr(ax, c, (c[0], c[1] - L), lw=1.6, ms=9)
    d = rot([(-L * .5, 0)], 30, c)[0]
    arr(ax, c, d, lw=1.6, ms=9)
    n = rot([(0, -L * .866)], 30, c)[0]
    arr(ax, c, n, lw=1.0, ms=8)
    ax.plot([d[0], c[0], n[0]], [d[1], c[1] - L, n[1]], color=K, lw=.6, ls=":")
    s = rot([(9, 0)], 30, c)[0]
    arr(ax, s, rot([(28, 0)], 30, c)[0], A, lw=2.2, ms=11)
    ax.text(34, 46.5, "pull of the line", color=A, fontsize=8.5, weight="bold")
    ax.text(c[0] - 1.4, c[1] - L + 4.5, "weight", ha="right", va="top", fontsize=8.5)
    ax.text(d[0] - 1, d[1] + 1.2, "weight x sin 30°", ha="right", fontsize=8.5)
    ax.text(n[0] + 1.4, n[1] - 2.6, "weight x cos 30°", fontsize=8.5)
    ax.text(11.5, 5.1, "30°", fontsize=8.5)
    save(plt, fig, "slope.png")


def torque(plt):
    fig, ax = sheet(plt, 144, 46)
    rows = ((26, "Draw with three springs", ("springs pull\n103 N", "big gear\n5.1 N m", "main shaft\n3.9 N m", "white wheel\n2.0 N m"),
             ("x 0.050 m", "x 26 / 40\nand friction", "x 16 / 44\nand friction")),
            (2, "Tow with 50 N", ("line pulls\n54.5 N", "drum\n1.47 N m", "main shaft\n3.4 N m", "white wheel\n1.72 N m"),
             ("x 0.027 m", "x 30 / 20\nand friction", "x 16 / 44\nand friction")))
    for y, t, bx, st in rows:
        ax.text(1, y + 14.5, t, weight="bold", fontsize=8.5)
        for i, b in enumerate(bx):
            x = 1 + i * 39.6
            box(ax, x, y, 22, 11, b, fc="#fbe9e1" if i == 3 else "white", ec=A if i == 3 else K, lw=1.4 if i == 3 else .9, fs=8)
            if i < 3:
                arr(ax, (x + 22, y + 5.5), (x + 39.6, y + 5.5))
                ax.text(x + 30.2, y + 6.4, st[i], ha="center", va="bottom", fontsize=7.5)
    save(plt, fig, "torque.png")


def drill(plt):
    from matplotlib.patches import Polygon, Rectangle
    fig, ax = sheet(plt, 174, 70)
    s, gx, gz = .62, 24, 42                                # scale, x of the tail, ground line
    X, Z = (lambda x: gx + x * s), (lambda z: gz + z * s)  # x from the TAIL toward the nose, z above the ground, mm of the dart
    ax.add_patch(Rectangle((0, 0), 174, gz, fc=SOIL, ec="none"))
    px, pz, a = 110, 32, math.radians(49.75)               # axle of the arms
    ex, ez = px - 102.63 * math.cos(a), pz - 102.63 * math.sin(a)
    nx, nz = -math.sin(a), math.cos(a)

    def P(t, o):
        return (X(px - t * math.cos(a) + o * nx), Z(pz - t * math.sin(a) + o * nz))
    tx, tz = X(ex), Z(ez)
    slip = tx - (gz - tz) / math.tan(math.radians(58))      # where the wedge of soil breaks out in front of the tail side
    ax.add_patch(Polygon([(tx, tz), (slip, gz), P(41.9, 0)], fc="#dccfb8", ec="none"))
    ax.plot([tx, slip], [tz, gz], color=K, lw=1, ls="--")
    ax.plot([0, 174], [gz, gz], color=K, lw=1)
    ax.add_patch(Polygon([(X(0), Z(2)), (X(118), Z(2)), (X(158), Z(14)), (X(158), Z(28)), (X(118), Z(42)), (X(0), Z(42))], fc=GREY, ec=K, lw=.9))
    ax.add_patch(Polygon([P(0, 6), P(38, 7), P(38, -7), P(0, -6)], fc="white", ec=A, lw=1.4, zorder=4))
    ax.add_patch(Polygon([P(38, 4.5), P(88, 3.2), P(102.6, 0), P(88, -3.2), P(38, -4.5)], fc="white", ec=A, lw=1.2, zorder=4))
    for i in range(5):
        t = 41 + 12 * i
        ax.plot(*zip(P(t, 8 - .7 * i), P(t + 5, -8 + .7 * i)), color=A, lw=2.4, zorder=5, solid_capstyle="round")
    ax.plot([X(px)], [Z(pz)], "o", ms=5, mfc="white", mec=K, zorder=6)
    ax.annotate("axle of the arm", xy=(X(px), Z(pz)), xytext=(X(px) + 14, 66), fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=.7))
    arr(ax, (X(0), Z(18)), (3, Z(18) + 2.5), K, lw=2.2, ms=11), ax.text(3, Z(18) + 5.5, "pull of the\nline", fontsize=8.5, weight="bold")
    for t in (58, 71, 84):                                  # the soil presses forward and down on the drill
        q = P(t, 9)
        arr(ax, (q[0] + 9 * nx, q[1] + 9 * nz), q, K, lw=1.4, ms=8)
    ax.text(3, 24, "this wedge of soil\nmust be pushed out", fontsize=8.5, va="center")
    ax.plot([31, slip + 7], [25, 31], color=K, lw=.7)
    ax.plot([tx + 2, 128], [tz, tz], color=K, lw=.6, ls=":")
    ax.annotate("", xy=(126, tz), xytext=(126, gz), arrowprops=dict(arrowstyle="<->", lw=.8, shrinkA=0, shrinkB=0)), ax.text(128, (tz + gz) / 2, "46.5 mm deep", va="center", fontsize=8.5)
    q, b = P(41.9, -13), P(102.6, -13)
    ax.annotate("", xy=b, xytext=q, arrowprops=dict(arrowstyle="<->", lw=.8, shrinkA=0, shrinkB=0)), ax.text(q[0] - 8, (q[1] + b[1]) / 2 - 6, "61 mm of drill in the soil", fontsize=8.5)
    arr(ax, (131, Z(8)), (128, Z(40)), A, lw=2.2, ms=11, cs="arc3,rad=.35"), ax.text(137, Z(22), "the nose wants\nto tip up", fontsize=8.5, color=A, weight="bold", va="center")
    ax.text(3, 3.5, "Side view. The rover is far away on the left. Black arrows: the soil presses back.", fontsize=8.5)
    save(plt, fig, "drill.png")


def echo(plt):
    fig, ax = sheet(plt, 144, 15)
    box(ax, 1, 1.5, 40, 12, "PUT IN, a guess:\none drill holds 25 N in loam", fs=7.8)
    box(ax, 52, 1.5, 40, 12, "simulation of the tow:\n25 + 25 + rubbing belly", fc="#eeeeee", fs=7.8)
    box(ax, 103, 1.5, 40, 12, "CAME OUT:\nthe dart holds about 49 N", fc="#fbe9e1", ec=A, lw=1.4, fs=7.8)
    arr(ax, (41, 7.5), (52, 7.5)), arr(ax, (92, 7.5), (103, 7.5))
    save(plt, fig, "echo.png")


def bar(plt):
    """the report's picture of the red bar, with bigger labels that cover the old ones"""
    from PIL import Image, ImageDraw, ImageFont
    from matplotlib import font_manager
    im = Image.open(os.path.join(ROOT, "docs/report/fig/fig14_bar.jpg")).convert("RGB")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(family=plt.rcParams["font.family"], weight="bold")), 38)
    for t, cx, cy in (("front window", 880, 106), ("yoke, drawn back", 1012, 203), ("red safety bar", 890, 784)):
        w = d.textlength(t, font=f)
        d.rectangle((cx - w / 2 - 20, cy - 28, cx + w / 2 + 20, cy + 28), fill="white", outline="black", width=2)
        d.text((cx, cy), t, font=f, fill="black", anchor="mm")
    im.save(os.path.join(FIG, "bar.jpg"), quality=88)


def talk(plt):
    fig, ax = sheet(plt, 174, 70)
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((1, 1), 112, 62), ), ax.patches[-1].set(fc="white", ec="#999999", lw=.8)
    ax.add_patch(Rectangle((129, 1), 44, 62), ), ax.patches[-1].set(fc="white", ec="#999999", lw=.8)
    ax.text(1, 65.5, "On the rover", weight="bold", fontsize=9), ax.text(129, 65.5, "In the dart", weight="bold", fontsize=9)
    box(ax, 5, 44, 30, 13, "person with a\nphone or laptop")
    box(ax, 66, 40, 42, 18, "rover computer (Jetson)\nlooks, plans, asks", fc="#fbe9e1", ec=A, lw=1.4)
    box(ax, 5, 24, 30, 12, "rover camera,\nvideo receiver")
    box(ax, 66, 17, 42, 13, "launcher board\nruns the motor safely", fc="#fbe9e1", ec=A, lw=1.4)
    box(ax, 5, 5, 46, 13, "motor driver, current,\nthree contacts, battery volts")
    box(ax, 132, 27, 38, 15, "dart board\nturns upright, drills", fc="#fbe9e1", ec=A, lw=1.4)
    box(ax, 132, 47, 38, 11, "camera and\nvideo sender")
    box(ax, 132, 5, 38, 15, "4 small motors,\ntilt and current\nsensor")
    arr(ax, (35, 52), (66, 52), style="<|-|>", ls="-"), ax.text(50.5, 53, "web page", ha="center", fontsize=8)
    arr(ax, (35, 31), (66, 43)), ax.text(41, 38.7, "pictures", fontsize=8)
    arr(ax, (87, 40), (87, 30), style="<|-|>"), ax.text(88.5, 33.7, "USB cable", fontsize=8)
    arr(ax, (66, 21), (51, 13), style="<|-|>")
    arr(ax, (108, 44), (132, 36), A, style="<|-|>", ls="--"), ax.text(121, 35, "WiFi", ha="center", fontsize=8.5, color=A, weight="bold")
    arr(ax, (132, 53), (108, 53), A, ls="--"), ax.text(121, 54.5, "video\n5.8 GHz", ha="center", fontsize=8.5, color=A, weight="bold")
    arr(ax, (151, 27), (151, 20), style="<|-|>")
    save(plt, fig, "talk.png")


def decide(plt):
    fig, ax = sheet(plt, 174, 78)
    box(ax, 2, 56, 38, 15, "sharp pictures from\nthe dart's flight")
    box(ax, 50, 56, 38, 15, "measure colour,\nbrightness, texture,\nedges")
    box(ax, 98, 56, 34, 15, "compare with\nlearned examples")
    box(ax, 142, 56, 30, 15, "score\n0 to 100", fc="#fbe9e1", ec=A, lw=1.4, bold=True)
    for a, b in ((40, 50), (88, 98), (132, 142)):
        arr(ax, (a, 63.5), (b, 63.5))
    for x, t, s in ((8, "GO", "60 and more"), (66, "UNSURE", "40 to 59"), (124, "NO GO", "under 40, or too dark")):
        box(ax, x, 34, 42, 12, f"{t}\n{s}", fc="#fbe9e1", ec=A)
        arr(ax, (157, 56), (x + 21, 46), lw=.9)
    box(ax, 8, 16, 114, 10, "A PERSON looks and decides: drill here, or bring it home and throw again", lw=1.8, bold=True, fs=8.2)
    arr(ax, (29, 34), (29, 26)), arr(ax, (87, 34), (87, 26)), arr(ax, (145, 34), (122, 21), cs="arc3,rad=-.2")
    box(ax, 8, 1, 30, 9.5, "drill in"), box(ax, 48, 1, 60, 9.5, "test pull 15 N for 2 s:\ndoes the line stay still?"), box(ax, 118, 1, 54, 9.5, "tow with 40 N, watch if\nthe dart starts to slip")
    arr(ax, (23, 16), (23, 10.5)), arr(ax, (38, 5.7), (48, 5.7)), arr(ax, (108, 5.7), (118, 5.7))
    save(plt, fig, "decide.png")


DRAW = [mission, two_ways, gear_gap, collar, energy, throw, slope, torque, drill, talk, decide, echo, bar]


# ------------------------------------------------------------------------------------------------ the PDF
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def pdf():
    guide = module("make_guide", os.path.join(ROOT, "docs/build/make_guide.py"))
    md = open(os.path.join(HERE, "KNOW_YOUR_MACHINE.md"), encoding="utf-8").read()
    if "\u2014" in md or "\u2013" in md:
        sys.exit("a long dash is in the text")
    rel = os.path.relpath(HERE, ROOT)
    md = re.sub(r"!\[([^\]]*)\]\((\S+?)((?: \"\d+ mm\")?)\)", lambda m: f"![{m.group(1)}]({os.path.normpath(os.path.join(rel, m.group(2)))}{m.group(3)})", md)
    for p in re.findall(r"!\[[^\]]*\]\((\S+?)[ )]", md):
        if not os.path.exists(os.path.join(ROOT, p)):
            sys.exit("picture missing: " + p)
    out = os.path.join(HERE, "KNOW_YOUR_MACHINE.pdf")
    guide.build_pdf(md, out=out, doc_title=TITLE)
    from pypdf import PdfReader
    print(out, len(PdfReader(out).pages), "pages")


def main():
    if "--text" not in sys.argv:
        os.makedirs(FIG, exist_ok=True)
        plt = setup()
        only = [a for a in sys.argv[1:] if not a.startswith("-")]
        for f in DRAW:
            if not only or f.__name__ in only:
                print(f.__name__, f(plt) or "")
        if only:
            return
    if module("sums", os.path.join(HERE, "sums.py")).main():
        sys.exit("a sum in the text does not fit")
    pdf()


if __name__ == "__main__":
    main()
