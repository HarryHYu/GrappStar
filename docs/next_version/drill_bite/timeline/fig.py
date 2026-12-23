"""The picture of LIFE_OF_THE_HOLE.md from life.json. Run: python fig.py"""
import json, os
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(H, "life.json"))); t = np.array(J["t"]); INK, SOFT = "#191919", "#666666"
GR = ("dug bed", "settled loam", "damp sand"); WHO = (("careful", "#257de0", "first team, careful"), ("kind", "#00b894", "first team, kind"), ("second", "#f47230", "second team")); CASE = (("4.8 today", "Today: 25 s, slack rope"), ("90 s", "Up to 90 s, slack rope"), ("90 s and rope", "Up to 90 s, rope 1 N, then 2 N"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False})
f, A = plt.subplots(3, 4, figsize=(13.6, 9.6), sharex=True, gridspec_kw=dict(wspace=.17, hspace=.2, left=.075, right=.985, top=.845, bottom=.115)); X = np.sqrt
def ax_time(a): a.set_xticks([X(x) for x in (0, 4, 10, 25, 50, 90)], ["0", "4", "10", "25", "50", "90"]); a.set_xlim(0, X(95)); a.grid(axis="y", color="#eeeeee", lw=.8); a.set_axisbelow(True); a.tick_params(length=0)
for r, g in enumerate(GR):
    Ls, v = J["hold"][g]; mid = [x[1] for x in v]
    for c, (k, title) in enumerate(CASE):
        a = A[r, c]; ax_time(a); a.set_ylim(82, 0); a.set_yticks([0, 20, 40, 60])
        for F in (10, 20, 38):
            if max(mid) >= F: L = np.interp(F, mid, Ls); a.axhline(L, color=SOFT, lw=.8, ls=(0, (4, 3))); a.text(X(.1), L - .8, f"{F} N", fontsize=8, color=SOFT)
        for w, col, _ in WHO:
            q = np.array(J["data"][f"{g}|{w}|{k}"]["q"]); a.fill_between(X(t), q[0], q[2], color=col, alpha=.13, lw=0)
        for w, col, _ in WHO:
            d = J["data"][f"{g}|{w}|{k}"]; q = np.array(d["q"]); a.plot(X(t), q[1], color=col, lw=2, solid_capstyle="round")
        E = [1000 * J["data"][f"{g}|{w}|{k}"]["E"][0] for w, *_ in WHO]; P = [100 * J["data"][f"{g}|{w}|{k}"]["past20"] for w, *_ in WHO]; S = [100 * J["data"][f"{g}|{w}|{k}"]["slid"] for w, *_ in WHO]
        s = "past 20 mm: %.0f / %.0f / %.0f %%   battery: %.0f / %.0f / %.0f mWh" % (*P, *E)
        a.set_title((title + "\n" if r == 0 else "") + "", fontsize=10.5, loc="left", fontweight="bold", pad=17); a.text(0, 1.02, s, transform=a.transAxes, fontsize=7.8, color=INK)
        if k.endswith("rope"): a.axvline(X(4), color=INK, lw=.8, ls=":"); a.text(X(4.3), 80.5, "1 N from 4 s, 2 N once 18 mm in\nslides: %.0f / %.0f / %.0f %%" % tuple(S), fontsize=7.8, color=INK, va="bottom", bbox=dict(fc="white", ec="none", alpha=.75, pad=1))
        if c == 0: a.set_ylabel(f"{g}\n\ndepth along the drill, mm", color=INK)
    a = A[r, 3]; ax_time(a); a.set_ylim(0, 520); a.set_yticks([0, 200, 400]); a.axhline(435, color=SOFT, lw=.8, ls=(0, (4, 3))); a.text(X(94), 443, "the program stops here", ha="right", fontsize=8, color=SOFT)
    for w, col, _ in WHO:
        d = J["data"][f"{g}|{w}|90 s and rope"]; I = np.array(d["I"]); on = d["on"][1]; m = (t >= 1.1) & (t <= on); a.fill_between(X(t[m]), I[0][m], I[2][m], color=col, alpha=.13, lw=0); a.plot(X(t[m]), I[1][m], color=col, lw=2); a.plot(X(t[m][-1]), I[1][m][-1], "o", ms=7, color=col, mec="white", mew=1.5)
    a.text(0, 1.02, "dot: half of the holes have ended", transform=a.transAxes, fontsize=7.8, color=INK)
    if r == 0: a.set_title("Both drills, mA (with rope)\n", fontsize=10.5, loc="left", fontweight="bold", pad=17)
for a in A[2]: a.set_xlabel("seconds since the arms start (start is stretched)")
f.text(.075, .965, "How deep do the drills get, second by second?", fontsize=16, fontweight="bold"); f.text(.075, .94, "Calculated, never tried in soil. The answers disagree because nobody knows how much slow turning helps in real earth.", fontsize=10, color=SOFT)
from matplotlib.lines import Line2D
f.legend(handles=[Line2D([], [], color=c, lw=3, label=n) for _, c, n in WHO], loc="lower left", bbox_to_anchor=(.07, .015), ncol=3, frameon=False, fontsize=9.5)
f.text(.47, .024, "Line: middle soil. Band: 8 of 10 soils. Dashed: depth where the middle hold passes 10, 20, 38 N.\nThree numbers above a picture: in the order of the legend.", fontsize=8.6, color=SOFT, va="bottom")
f.savefig(os.path.join(H, "life_of_the_hole.png"), dpi=170)
