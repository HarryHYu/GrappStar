"""D51 build sheet figure: how the in-line spincast reel works (DECISIONS D51g).

    GRAPPSTAR_BUILD=D51 python -m tools.reel_figure OUT  ->  OUT/shots/reel_how.png

Three panels drawn from the CAD numbers in cad/parts/spincast.py (half sections in the reel frame: the line axis
horizontal, the eye on the right, the dart further right): firing (wiper FORWARD, pin IN: the line peels off the front of
the stationary spool, over the rotor edge and out of the eye on the axis), reeling (wiper BACKWARD, pin OUT: the pin
carries the line round and lays it on the spool), and the drive (one bevel pair turns the drive, never the line).
Plain black, Liberation Sans.
"""
from __future__ import annotations

import math
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
_PARTS = os.path.join(BASE, "cad", "parts")
if _PARTS not in sys.path:
    sys.path.insert(0, _PARTS)


def _font():
    import matplotlib
    from matplotlib import font_manager
    for fam in ("Liberation Sans", "Arial", "DejaVu Sans"):
        try:
            font_manager.findfont(fam, fallback_to_default=False)
            matplotlib.rcParams["font.family"] = fam
            return fam
        except Exception:                                   # noqa: BLE001
            continue
    return None


def _rect(ax, z0, z1, r0, r1, lw=0.9, fill=None, hatch=None):
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((min(z0, z1), r0), abs(z1 - z0), r1 - r0, fill=fill is not None, facecolor=fill or "none",
                           edgecolor="black", lw=lw, hatch=hatch))


def _poly(ax, pts, lw=0.9, fill=None, hatch=None, closed=True):
    from matplotlib.patches import Polygon
    ax.add_patch(Polygon(pts, closed=closed, fill=fill is not None, facecolor=fill or "none", edgecolor="black", lw=lw,
                         hatch=hatch))


def _label(ax, text, xy, xytext, ha="left"):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=6.6, ha=ha, va="center", color="black",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="black", shrinkA=0, shrinkB=0))


def _section(ax, SC, pin_out):
    """Half section r >= 0 of the reel (z horizontal: rear left, eye right)."""
    R, ZF = SC.R_ROT, SC.ZF
    # cover: cylinder, cone, nose with the eye
    zr = SC.PL[1]
    t = SC.COV_T
    _poly(ax, [(zr, SC.R_COV), (SC.Z_CONE, SC.R_COV), (SC.Z_NOSE, SC.R_NOSE), (0.0, SC.R_NOSE), (0.0, SC.R_EYE),
               (-t, SC.R_EYE), (-t, SC.R_NOSE - t), (SC.Z_CONE - 1.0, SC.R_COV - t), (zr, SC.R_COV - t)], fill="#e6e6e6")
    # frame plate (plain stub bushing), rotor gear, gear cap, stub
    _rect(ax, SC.PL[0], SC.PL[1], 4.15, SC.TAB_R + 4.5, fill="#d0d0d0")
    _rect(ax, SC.GZ[0], SC.GZ[1], 4.0, 25.5, fill="#bdbdbd")
    rc = 25.5 + 6.0
    _poly(ax, [(SC.CAP[0], 0.0), (SC.CAP[0], rc), (SC.PL[0], rc), (SC.PL[0], rc - 2.0), (SC.CAP[1], rc - 2.0), (SC.CAP[1], 0.0)],
          fill="#e6e6e6")
    _rect(ax, SC.GZ[0] - 0.5, ZF - 1.4, 0.0, 4.0, fill="#9e9e9e")
    # spool: rear flange, core, front flange, boss; the line pack
    f0, f1 = SC.SP_REAR
    a0, a1 = SC.SP_FRONT
    _rect(ax, f0, f1, 4.15, 24.0, fill="#f4f4f4")
    _poly(ax, [(f1, 4.15), (f1, SC.CORE_R), (a0, SC.CORE_R + (a0 - f1) * math.tan(math.radians(4.0))), (a0, 4.15)], fill="#f4f4f4")
    _rect(ax, a0, a1, 4.15, R - 3.0, fill="#f4f4f4")
    _rect(ax, a1, SC.BOSS_Z1, 4.15, 10.0, fill="#f4f4f4")
    _poly(ax, [(f1, SC.CORE_R), (f1, SC.PACK_R), (a0, SC.PACK_R),
               (a0, SC.CORE_R + (a0 - f1) * math.tan(math.radians(4.0)))], fill="white", hatch="....")
    # drag disc
    _rect(ax, SC.DISC_Z[0], SC.DISC_Z[1], 12.6, R - 3.0, fill="#cfcfcf")
    # rotor: face, skirt, hub
    zs = SC.SKIRT_Z0
    _poly(ax, [(zs, R - 2.5), (zs, R), (ZF, R), (ZF, 4.05), (ZF - 5.5, 4.05), (ZF - 5.5, 8.0), (ZF - 3.0, 8.0),
               (ZF - 3.0, R - 2.5)], fill="#dadada")
    # pickup pin (radial post at the pin plane)
    top = R + (SC.PIN_OUT if pin_out else 0.0)
    _rect(ax, SC.PIN_Z - 2.45, SC.PIN_Z + 2.45, R - 5.7, top, fill="black")
    ax.plot([SC.CAP[0] - 6.0, 40], [0, 0], color="black", lw=0.5, ls=(0, (6, 3, 1, 3)))


def make(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _font()
    import spincast as SC
    R, ZF = SC.R_ROT, SC.ZF
    fig = plt.figure(figsize=(7.1, 9.6), dpi=200)
    gs = fig.add_gridspec(3, 1, height_ratios=[1.0, 1.0, 0.82], hspace=0.28)
    lk = dict(color="black", lw=1.6, solid_capstyle="round")
    # ---- firing
    ax = fig.add_subplot(gs[0])
    _section(ax, SC, pin_out=False)
    zp = SC.SP_FRONT[0] - 5.0
    zl = SC.SKIRT_Z0 - 0.6                                  # the line leaves the pack over the skirt lip
    line = [(zp, SC.PACK_R), (zl, R + 0.6), (ZF - 1.2, R + 0.6), (ZF + 0.6, R - 1.2), (-SC.COV_T - 0.1, 0.0),
            (0.0, 0.0), (36.0, 0.0)]
    ax.plot(*zip(*line), **lk)
    ax.annotate("", xy=(40.0, 0.0), xytext=(30.0, 0.0), arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2))
    ax.text(-110.0, 76.0, "FIRING: wiper FORWARD, pickup pin IN", fontsize=8.5, weight="bold")
    ax.text(-110.0, 70.0, "The spool never turns. The line peels off the front of the pack, over the rotor edge, and leaves "
                          "the eye ON the line axis,", fontsize=6.6)
    ax.text(-110.0, 65.5, "straight to the pusher hole and the dart's tail knot: no pulley, no bend. Drag about 0.8 N "
                          "(the peel).", fontsize=6.6)
    _label(ax, "eye on the axis", (0.0, SC.R_EYE + 0.5), (6.0, 14.0))
    _label(ax, "nose cone", (-18.0, SC.R_NOSE + 15.0 + 0.5), (-4.0, 34.0))
    _label(ax, "rotor", (ZF + 0.3, 12.0), (-22.0, 5.0))
    _label(ax, "pickup pin (in)", (SC.PIN_Z, R - 1.0), (-36.0, 54.0))
    _label(ax, "line peels off here", (zl, R + 0.6), (-58.0, 54.0), ha="right")
    _label(ax, "drag disc", (sum(SC.DISC_Z) / 2, 16.0), (-46.0, -6.0))
    _label(ax, "line pack", ((SC.SP_REAR[1] + SC.SP_FRONT[0]) / 2, 21.0), (-112.0, 30.0), ha="right")
    _label(ax, "stationary spool", (SC.SP_REAR[1] + 1.0, 12.0), (-112.0, 15.0), ha="right")
    _label(ax, "plain bushing (no ball bearing)", (sum(SC.PL) / 2, 5.0), (-112.0, 6.0), ha="right")
    _label(ax, "rotor gear 32T", (SC.GZ[0] + 1.0, 22.0), (-112.0, 23.0), ha="right")
    _label(ax, "frame plate", (SC.PL[0] + 1.0, 38.0), (-112.0, 44.0), ha="right")
    _label(ax, "gear cap", (SC.CAP[0], 29.0), (-112.0, 37.0), ha="right")
    _label(ax, "stub on the axis", (SC.GZ[0] + 2.0, 2.0), (-100.0, -6.0), ha="right")
    ax.text(16.0, 2.2, "to the dart", fontsize=6.6)
    ax.set_xlim(-140, 44)
    ax.set_ylim(-9, 80)
    ax.set_aspect("equal")
    ax.axis("off")
    # ---- reeling
    ax = fig.add_subplot(gs[1])
    _section(ax, SC, pin_out=True)
    rp = R + 1.6
    line = [(zp - 3.0, SC.PACK_R), (zp, SC.PACK_R + 0.3), (zl, R + 0.6), (SC.PIN_Z - 2.95, rp), (SC.PIN_Z, R + SC.PIN_OUT + 0.6),
            (SC.PIN_Z + 2.95, rp), (ZF - 1.2, R + 0.6), (ZF + 0.6, R - 1.2), (-SC.COV_T - 0.1, 0.0), (0.0, 0.0), (30.0, 0.0)]
    ax.plot(*zip(*line), **lk)
    ax.annotate("", xy=(4.0, 0.0), xytext=(18.0, 0.0), arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2))
    ax.text(-110.0, 76.0, "REELING: wiper BACKWARD, pickup pin OUT", fontsize=8.5, weight="bold")
    ax.text(-110.0, 70.0, "The rotor turns (1.25 x the wiper). Its pin stands 3 mm proud, catches the line coming in through "
                          "the eye and carries it", fontsize=6.6)
    ax.text(-110.0, 65.5, "round the stationary spool: the line is laid on the pack. The drag disc slot pushes the pin OUT "
                          "when winding, IN when unwinding.", fontsize=6.6)
    _label(ax, "pin OUT carries the line round", (SC.PIN_Z, R + SC.PIN_OUT + 0.6), (-30.0, 54.0))
    _label(ax, "line laid on the pack", (zp - 1.5, SC.PACK_R + 0.2), (-112.0, 30.0), ha="right")
    _label(ax, "line in through the eye", (-14.0, 13.0), (-2.0, 26.0))
    _label(ax, "rotor turns", (ZF + 0.3, 12.0), (-46.0, -6.0))
    ax.text(14.0, 2.2, "from the dart", fontsize=6.6)
    ax.set_xlim(-140, 44)
    ax.set_ylim(-9, 80)
    ax.set_aspect("equal")
    ax.axis("off")
    # ---- drive
    ax = fig.add_subplot(gs[2])
    from matplotlib.patches import Circle

    def gear(x, y, z, name):
        r = 0.2 * z
        ax.add_patch(Circle((x, y), r, fill=False, lw=1.0, ec="black"))
        ax.add_patch(Circle((x, y), r * 0.82, fill=False, lw=0.4, ec="black", ls=":"))
        ax.text(x, y, name, fontsize=6.2, ha="center", va="center")
        return r
    ax.text(0, 32.5, "DRIVE: the drive turns the corner, never the line", fontsize=8.5, weight="bold")
    gear(10, 20, 50, "coupler\n50T")
    gear(25, 20, 25, "cluster\n25T")
    ax.add_patch(plt.Polygon([(32, 15.5), (38, 15.5), (40, 24.5), (30, 24.5)], fill=False, lw=1.0, ec="black"))
    ax.text(35, 20, "bevel\n20T/20T", fontsize=6.2, ha="center", va="center")
    ax.plot([40.5, 70], [20, 20], color="black", lw=2.2)
    ax.text(55.0, 21.6, "lane d10 beside the rail", fontsize=6.2, ha="center")
    gear(74, 20, 20, "lane\n20T")
    gear(83.6, 20, 28, "idler\n28T")
    gear(95.6, 20, 32, "rotor\n32T")
    ax.text(10, 8.0, "on the wiper", fontsize=5.8, ha="center", va="top")
    ax.text(95.6, 12.0, "on the line axis", fontsize=5.8, ha="center", va="top")
    ax.text(0, 3.2, "Wiper shaft (world y) -> one bevel pair -> a lane parallel to the rail -> three spur gears behind the "
                    "reel -> the rotor about the LINE axis.", fontsize=6.6)
    ax.text(0, -0.6, "Rotor = 50/25 x 20/20 x 20/32 = 1.25 x wiper, both directions. The line itself never meets a pulley: "
                    "eye, pusher hole and tail knot are on one line.", fontsize=6.6)
    ax.set_xlim(-2, 110)
    ax.set_ylim(-2.5, 35)
    ax.set_aspect("equal")
    ax.axis("off")
    d = os.path.join(out, "shots")
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, "reel_how.png")
    fig.savefig(fn, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return fn


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    print(make(argv[0] if argv else os.path.join(BASE, "out", "d51")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
