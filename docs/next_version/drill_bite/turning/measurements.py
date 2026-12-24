"""What others measured: push left over when the tip turns, against u = speed of its surface / speed downwards. how: T = number in the text or a table, F = the paper's own fitted curve, P = read off a picture by eye (plus or minus 0.02).
Run: python measurements.py -> turning.png"""
import os, json, math
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); pi = math.pi
h = lambda c, k: (lambda u: c + (1 - c) / (1 + k * u)); e = lambda A, B, C: (lambda u: (A * np.exp(-B * u / pi) + C) / (A + C))
M = [  # ground, group, what, how, u, left over
 ("sand", 1, "cone, whole rod turns, dry loose sand", "P", (.9, 1.8, 4, 10, 20, 40), (.84, .64, .48, .27, .22, .19)),
 ("sand", 1, "only the cone turns", "P", (.9, 1.8, 4, 10, 20, 40), (.76, .69, .54, .44, .37, .32)),
 ("sand", 1, "cone swings to and fro", "P", (.9, 1.8, 4, 10, 20, 40), (.83, .70, .57, .44, .36, .36)),
 ("sand", 2, "SCREW, right way, dry sand and glass beads", "T", (133,), (.01,)), ("sand", 2, "screw, wrong way", "T", (133,), (.32,)),
 ("sand", 3, "cone, loose sand", "F", (2, 5, 15, 60, 100), [h(.11, .38)(u) for u in (2, 5, 15, 60, 100)]), ("sand", 3, "cone, dense sand", "F", (2, 5, 15, 40), [h(.23, .63)(u) for u in (2, 5, 15, 40)]),
 ("sand", 4, "bent tip, loose sand", "F", (.785, 1.57, 3.14, 6.28), [e(13.88, 2.66, 1.15)(u) for u in (.785, 1.57, 3.14, 6.28)]), ("sand", 4, "bent tip, dense sand", "F", (.785, 1.57, 3.14, 6.28), [e(40.44, 2.09, 3.32)(u) for u in (.785, 1.57, 3.14, 6.28)]),
 ("sand", 5, "bent tip, dry sand", "T", (.785, 1.57, 12.57), (.453, .35, .039)), ("sand", 6, "bent tip, four sands", "T", (.785,) * 4, (.46, .65, .61, .52)),
 ("clay", 7, "bent tip, stiff wet clay", "F", (.39, .785, .94, 1.57, 3.14, 4.93), [(8.3 * math.exp(-2.28 * u / pi) + 1) / 9.3 for u in (.39, .785, .94, 1.57, 3.14, 4.93)]), ("sand", 7, "the same tip, loose sand", "F", (.785, 1.57, 3.14, 6.28), [(10 * math.exp(-2.91 * u / pi) + 1) / 11 for u in (.785, 1.57, 3.14, 6.28)]),
 ("loam", 8, "moist silt loam, the cone circles 0.75 mm wide, does not spin", "T", (.47, 2.4, 4.7), (.90, .90, .85))]
if __name__ == "__main__":
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666", "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False})
    f, a = plt.subplots(figsize=(11.6, 7.4)); f.subplots_adjust(left=.075, right=.975, top=.835, bottom=.2); ST = {"sand": ("#257de0", "o"), "clay": ("#f47230", "s"), "loam": ("#00b894", "D")}
    U = np.geomspace(.3, 300, 200); a.set_xscale("log"); a.set_xlim(.3, 300); a.set_ylim(0, 1.03); a.grid(axis="y", color="#eeeeee"); a.set_axisbelow(True); a.tick_params(length=0); a.set_xticks([.3, 1, 3, 10, 30, 100, 300], ["0.3", "1", "3", "10", "30", "100", "300"]); a.set_yticks([0, .2, .4, .6, .8, 1], ["0", "20 %", "40 %", "60 %", "80 %", "100 %"]); a.minorticks_off()
    a.fill_between(U, h(.13, 1.1)(U), h(.5, .3)(U), color=ST["loam"][0], alpha=.13, lw=0); a.fill_between(U, h(.08, .63)(U), h(.23, .17)(U), color=ST["sand"][0], alpha=.13, lw=0)
    for g, n, w, how, u, y in M: c, m = ST[g]; hollow = "SCREW" in w or "screw" in w; a.plot(u, y, m, ms=9 if hollow else 7.5, color=c, mec="white", mew=1, alpha=.9)
    a.annotate("screw, right way: 1 %", (133, .01), (55, .055), fontsize=9, color="#666666", bbox=dict(fc="white", ec="none", alpha=.8, pad=1)); a.annotate("screw, wrong way", (133, .32), (110, .345), fontsize=9, color="#666666", bbox=dict(fc="white", ec="none", alpha=.8, pad=1))
    for n, lo, hi, t in ((9, .5, None, "five real soils, slim turning cone:\nless than half left (15 of 16 cases)"), (10, .13, .22, "two sandy loams, slim point,\nall rubbing taken off")):
        if hi: a.plot([215, 215], [lo, hi], color=ST["loam"][0], lw=6, solid_capstyle="round"); a.text(195, .245, t, ha="right", va="center", fontsize=9, color="#666666", bbox=dict(fc="white", ec="none", alpha=.8, pad=1))
        else: a.annotate("", (150, .40), (150, .5), arrowprops=dict(arrowstyle="-|>", color=ST["loam"][0], lw=2)); a.plot([90, 240], [.5, .5], color=ST["loam"][0], lw=2); a.text(150, .52, t, ha="center", fontsize=9, color="#666666", bbox=dict(fc="white", ec="none", alpha=.8, pad=1))
    a.text(5.4, .86, "moist silt loam, cone only circles, does not spin", fontsize=9, color="#666666", va="center", bbox=dict(fc="white", ec="none", alpha=.8, pad=1))
    for u, t in ((1.5, "our drill at\nfull speed"), (23, "2 cm\nin 25 s"), (82, "2 cm\nin 90 s")): a.axvline(u, color="#191919", lw=1, ls=":"); a.text(u * 1.05, 1.02, t, fontsize=9.5, va="top")
    a.set_xlabel("speed of the turning surface, divided by the speed downwards (our drill: core 5.8 mm thick)"); a.set_ylabel("push left over, against the same tip without turning")
    f.text(.075, .945, "Turning makes the push much smaller, but not zero", fontsize=16, fontweight="bold"); f.text(.075, .895, "Measured by others. No screw of our size has been measured in garden soil: the green band is partly our reading.", fontsize=10.5, color="#666666")
    from matplotlib.lines import Line2D
    f.legend(handles=[Line2D([], [], color=c, marker=m, ls="", ms=8, label=n) for n, (c, m) in (("dry sand and glass beads", ST["sand"]), ("stiff wet clay", ST["clay"]), ("real loam and other field soils", ST["loam"]))] + [plt.Rectangle((0, 0), 1, 1, color=ST["sand"][0], alpha=.25, label="band we use for sand"), plt.Rectangle((0, 0), 1, 1, color=ST["loam"][0], alpha=.25, label="band we use for moist loam")], loc="lower left", bbox_to_anchor=(.065, .015), ncol=3, frameon=False, fontsize=9.5)
    f.savefig(H + "/turning.png", dpi=170)
