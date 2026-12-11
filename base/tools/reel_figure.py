"""D51 build sheet figure: how the D52 self-clutching winch drum works (DECISIONS D52).

    GRAPPSTAR_BUILD=D51 python -m tools.reel_figure OUT  ->  OUT/shots/reel_how.png

Three panels drawn from the CAD numbers in cad/parts/winch.py: the line (side view in the rail plane: the line leaves
the top of the drum tangentially ON the line axis, straight through the yoke post hole and the pusher hole to the dart's
tail knot), the clutch (half sections along the drum shaft: BACKWARD the screw draws the collar into the drum's dog
teeth, FORWARD it draws the collar out against the mid cheek and the drum is free), and the drive and the fire in
three stages (no slack at the shot). Plain black, Liberation Sans.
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


def _rect(ax, x0, x1, y0, y1, lw=0.9, fill=None, hatch=None):
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0), fill=fill is not None,
                           facecolor=fill or "none", edgecolor="black", lw=lw, hatch=hatch))


def _label(ax, text, xy, xytext, ha="left"):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=6.6, ha=ha, va="center", color="black",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="black", shrinkA=0, shrinkB=0))


def _clutch(ax, WN, y, z0, clutch_in, title, text, top=36.8):
    """Half section along the drum shaft (x = world y, up = radius), offset z0."""
    out = 0.0 if clutch_in else -WN.TRAVEL
    g0, g1 = WN.GEAR_Y
    sh = y["shaft_end"]
    # shaft: d18 to the thread, the screw (zigzag), d24 journal, shoulder, far journal
    pts = [(g0 - 0.5, 0), (g0 - 0.5, WN.SHAFT_R), (y["thread"][0], WN.SHAFT_R)]
    s = y["thread"][0]
    p = WN.LEAD / WN.STARTS
    while s < y["thread"][1] - p / 2:
        pts += [(s + 3.0, WN.R_MIN), (s + 6.0, WN.R_MIN), (s + 9.0, WN.R_MAJ), (s + 15.0, WN.R_MAJ)]
        s += p
    pts += [(y["thread"][1], WN.R_MAJ), (y["shoulder"][0], WN.R_MAJ), (y["shoulder"][0], WN.SHOULDER_R),
            (y["shoulder"][1], WN.SHOULDER_R), (y["cone"][1], WN.FAR_R), (sh, WN.FAR_R), (sh, 0)]
    from matplotlib.patches import Polygon
    ax.add_patch(Polygon([(a, b + z0) for a, b in pts], closed=True, fill=True, facecolor="#d8d8d8", edgecolor="black", lw=0.8))
    # gear, cheeks
    _rect(ax, g0, g1, z0 + WN.SHAFT_R, z0 + 22.5, fill="#bdbdbd")
    for k in ("gear_cheek", "mid"):
        _rect(ax, y[k][0], y[k][1], z0 + WN.SHAFT_R + 0.3, z0 + 36.0, fill="#efefef", hatch="////")
    _rect(ax, y["far"][0], y["far"][1], z0 + 17.5, z0 + 36.0, fill="#efefef", hatch="////")
    _rect(ax, y["far"][0], y["far"][1], z0 + WN.FAR_R + 0.2, z0 + 17.4, fill="#bdbdbd")
    # drum: dog ring (disk, dogs), the core, flanges, pack
    _rect(ax, y["dtip"], y["droot"], z0 + WN.DOG_R[0], z0 + WN.DOG_R[1], fill="white")
    _rect(ax, y["droot"], y["fl_near"][0], z0 + 14.2, z0 + WN.DOG_R[1] + 1.2, fill="white")
    _rect(ax, y["fl_near"][0], y["fl_near"][1], z0 + 14.2, z0 + WN.R_FL, fill="white")
    _rect(ax, y["groove"][0], y["groove"][1], z0 + WN.HUB_RI, z0 + WN.R0, fill="white")
    _rect(ax, y["groove"][0], y["groove"][1], z0 + WN.R0, z0 + WN.R_MID, fill="white", hatch="....")
    _rect(ax, y["fl_far"][0], y["fl_far"][1], z0 + WN.HUB_RI, z0 + WN.R_FL, fill="white")
    # collar with its dogs (drawn over the drum's dogs: in, they overlap)
    c0, c1 = y["c_in"] - WN.COLLAR_L + out, y["c_in"] + out
    _rect(ax, c0, c1, z0 + WN.R_MAJ + 0.4, z0 + WN.COLLAR_R, fill="#8c8c8c")
    _rect(ax, c1, c1 + WN.DOG_H, z0 + WN.DOG_R[0], z0 + WN.DOG_R[1], fill="#8c8c8c")
    # finger under the collar (shown above for clarity) and the drag pad on the far flange rim
    yc = 0.5 * (y["c_in"] - WN.COLLAR_L + 3.0 + y["c_out"] - 3.0)
    _rect(ax, yc - 3.0, yc + 3.0, z0 + WN.COLLAR_R, z0 + WN.COLLAR_R + 2.5, fill="black")
    yf = 0.5 * (y["fl_far"][0] + y["fl_far"][1])
    _rect(ax, yf - 0.9, yf + 0.9, z0 + WN.R_FL, z0 + WN.R_FL + 2.5, fill="black")
    ax.text(g0 - 2.0, z0 + top + 4.2, title, fontsize=8.0, weight="bold")
    ax.text(g0 - 2.0, z0 + top, text, fontsize=6.4)
    return yc, yf


def make(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    _font()
    import winch as WN
    from tools.params import load_params
    P = load_params()
    n = WN.N(P)
    y = n["y"]
    ud = WN.U_D
    # three panels stacked at one scale per panel, each axes box sized to its data (equal aspect, no dead space)
    PAN = [((ud - 95.0, 82.0), (-4.0, 132.0)), ((WN.GEAR_Y[0] - 40.0, y["shaft_end"] + 50.0), (-14.0, 134.0)),
           ((-2.0, 112.0), (5.0, 33.0))]
    W_, G_, M_ = 6.8, 0.3, 0.1
    hs = [W_ * (yl[1] - yl[0]) / (xl[1] - xl[0]) for xl, yl in PAN]
    H_ = sum(hs) + G_ * (len(hs) - 1) + 2 * M_
    fig = plt.figure(figsize=(W_ + 2 * M_, H_), dpi=200)
    axs, top_ = [], H_ - M_
    for h_ in hs:
        top_ -= h_
        axs.append(fig.add_axes([M_ / (W_ + 2 * M_), top_ / H_, W_ / (W_ + 2 * M_), h_ / H_]))
        top_ -= G_
    lk = dict(color="black", lw=1.4, solid_capstyle="round")
    # ---- 1: the line, side view in the rail plane (u along the rail, w up)
    ax = axs[0]
    wd = n["w_d"]
    ub = n["u_block"]
    ax.add_patch(Circle((ud, wd), WN.R_FL, fill=False, lw=1.0))
    ax.add_patch(Circle((ud, wd), WN.R_MID, fill=True, facecolor="white", hatch="....", lw=0.6))
    ax.add_patch(Circle((ud, wd), WN.R0, fill=True, facecolor="#e6e6e6", lw=0.8))
    ax.add_patch(Circle((ud, wd), WN.SHAFT_R, fill=True, facecolor="#bdbdbd", lw=0.8))
    _rect(ax, ub, ub + 12.0, 24.0, 58.0, fill="#efefef", hatch="////")          # rail-rear block
    _rect(ax, ub - 5.0, ub, 24.0, 58.0, fill="#d0d0d0")                          # frame rear plate
    _rect(ax, ub + 12.0, 60.0, 14.0, 24.0, fill="#efefef")                       # rail track (schematic)
    wl = n["w_axis"]
    post = -165.0
    ax.plot([ud, 70.0], [wl, wl], **lk)
    ax.annotate("", xy=(78.0, wl), xytext=(62.0, wl), arrowprops=dict(arrowstyle="-|>", color="black", lw=1.0))
    _rect(ax, post - 4.0, post + 4.0, wl - 9.0, wl + 9.0, fill="#d0d0d0")
    ax.plot([ud - 40.0, 80.0], [wl, wl], color="black", lw=0.4, ls=(0, (6, 3, 1, 3)))
    ax.text(ud - 40.0, 126.0, "THE LINE: it leaves the TOP of the drum tangentially, ON the line axis", fontsize=8.0,
            weight="bold")
    ax.text(ud - 40.0, 118.5, "Drum centre 24.5 mm under the line axis (rail y -3.5, w 82.2), 58 mm behind the rail's rear "
                              "end: the line runs dead straight through the", fontsize=6.4)
    ax.text(ud - 40.0, 112.5, "yoke post hole and the pusher hole to the dart's tail knot. No pulley, no bend; full or empty "
                             "the pack moves the exit 4.5 mm up or down (at most 4 deg).", fontsize=6.4)
    _label(ax, "drum, 12 m of line", (ud + 18.0, wd + 18.0), (ud - 60.0, wd + 34.0), ha="right")
    _label(ax, "drum shaft (world y)", (ud, wd), (ud - 60.0, wd), ha="right")
    _label(ax, "rail-rear block", (ub + 6.0, 40.0), (ub + 30.0, 4.0))
    _label(ax, "frame rear plate", (ub - 2.5, 30.0), (ub - 30.0, 4.0), ha="right")
    _label(ax, "yoke post hole (cocked)", (post, wl - 9.0), (post + 22.0, wl - 22.0))
    ax.text(40.0, wl + 2.5, "to the pusher hole and the dart", fontsize=6.2, ha="right")
    ax.set_xlim(ud - 95.0, 82.0)
    ax.set_ylim(-4.0, 132.0)
    ax.set_aspect("equal")
    ax.axis("off")
    # ---- 2: the clutch, two half sections
    ax = axs[1]
    Z1 = 70.0                                                # the BACKWARD section; labels sit in the band above the parts
    yc, yf = _clutch(ax, WN, y, Z1, True, "BACKWARD: the collar screws INTO the drum's dogs",
                     "The finger holds the collar, so the turning screw (2 starts, lead 36, 45 deg flanks) draws it 5.5 mm "
                     "into the 6 dog teeth: the drum winds. The line's pull drives it deeper.", top=55.0)
    _clutch(ax, WN, y, 0.0, False, "FORWARD: the collar screws OUT, the drum is free",
            f"In the first {WN.CLUTCH_DEG:.0f} wiper deg the collar backs out against the mid cheek; the sleeve's hex ring "
            f"has {WN.PLAY_DEG:g} deg of play, so the launcher only moves after that.", top=50.0)
    _label(ax, "finger", (yc, Z1 + WN.COLLAR_R + 2.5), (100.0, Z1 + 47.0), ha="right")
    _label(ax, "collar in the dogs", (y["c_in"] - WN.COLLAR_L + 1.5, Z1 + WN.COLLAR_R - 1.0), (98.0, Z1 + 41.0), ha="right")
    _label(ax, "dog ring", (0.5 * (y["droot"] + y["fl_near"][0]), Z1 + 20.0), (128.0, Z1 + 47.0), ha="right")
    _label(ax, "drag pad", (yf, Z1 + WN.R_FL + 2.5), (yf, Z1 + 47.0), ha="center")
    _label(ax, "line pack", (y["line"] + 1.0, Z1 + 21.5), (152.0, Z1 + 41.0))
    _label(ax, "mid cheek: the collar's stop", (y["mid"][0] + 3.0, 36.0), (88.0, 43.0), ha="right")
    _label(ax, "drum gear 16T", (WN.GEAR_Y[0], 15.0), (WN.GEAR_Y[0] - 6.0, 4.0), ha="right")
    _label(ax, "1 mm gap: the drum is free", (y["dtip"] - 0.5, WN.DOG_R[0] + 0.5), (116.0, -8.0), ha="right")
    _label(ax, "far bushing", (sum(y["far"]) / 2, 15.0), (y["far"][1] + 6.0, -8.0))
    ax.set_xlim(WN.GEAR_Y[0] - 40.0, y["shaft_end"] + 50.0)
    ax.set_ylim(-14.0, 134.0)
    ax.set_aspect("equal")
    ax.axis("off")
    # ---- 3: drive and the fire in three stages
    ax = axs[2]

    def gear(x, yy, z, name):
        r = 0.1 * z
        ax.add_patch(Circle((x, yy), r, fill=False, lw=1.0, ec="black"))
        ax.add_patch(Circle((x, yy), r * 0.9, fill=False, lw=0.4, ec="black", ls=":"))
        ax.text(x, yy, name, fontsize=6.2, ha="center", va="center")
        return r
    ax.text(0, 31.0, "DRIVE and the FIRE in three stages (no slack at the shot)", fontsize=8.0, weight="bold")
    gear(4.5, 17.0, 30, "")
    gear(4.5 + 3.0 + 7.6 + 0.2, 17.0, 76, "idler\n76T")
    gear(4.5 + 3.0 + 2 * 7.6 + 1.6 + 0.4, 17.0, 16, "")
    ax.text(4.5, 21.0, "bus 30T", fontsize=5.8, ha="center", va="bottom")
    ax.text(26.6, 19.4, "drum 16T", fontsize=5.8, ha="center", va="bottom")
    ax.text(3.6, 12.4, "on the wiper", fontsize=5.8, ha="center", va="top")
    ax.text(15.3, 8.6, "drum 30/16 = 1.875 x wiper", fontsize=5.8, ha="center", va="top")
    L = ["1. FORWARD from the cock stop (411): the collar screws out, the play ends, the carriage draws to full draw (424.8) and",
         "    on to the plateau middle (428.5): 7.8 mm of line hangs slack.",
         "2. BACKWARD at full draw (the backstop holds it): the collar screws in, the drum winds the 7.8 mm to the take-up",
         "    tension: the line is taut through the pusher hole.",
         "3. FORWARD through the play (36 deg, the sleeve stands): the collar screws out in 29 deg; the drag pad holds the free",
         "    drum with the line taut; then 4.2 deg more to the release (432.7): the drum spins up with the dart, no snatch."]
    for k, t in enumerate(L):
        ax.text(34.0, 26.5 - 3.4 * k, t, fontsize=5.9)
    ax.set_xlim(-2, 112)
    ax.set_ylim(5.0, 33.0)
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
