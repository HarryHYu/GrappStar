"""One bar for each way of rescue, from the low to the high of the two numbers -> one_picture.svg, .png. CALCULATED, NOT TESTED.  python one_picture.py"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+"/../system", HERE+"/../target"]; from chain import *; from target import boost
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import FancyBboxPatch
B1, B2, L = "backs out, also without the alarm", "backs out because of the alarm", M["light launcher, cocked by hand"]; V = {}
for two in (False, True):
    w = rovers(40000, 1, P, two=two); t = {k: good(pc(play(w, P, **M[k]))) for k in ("today", "light launcher, cocked by hand", "arm, sets every 4 m", "person lays it")}; o = play(w, P, **L); own, al = 100*o[B1].mean(), 100*(o[B1] | o[B2]).mean()
    inch = [100*(o[B1] | (lambda z: z[B1] | z[B2])(play(boost(w, *x), P, **L))).mean() for x in ((.08,), (.10,), (0., 1.32), (0., 1.37))]
    for k, v in (("Today's test launcher, too heavy", [t["today"]]), ("Just drive back", [own]), ("Alarm, then drive back", [al]), ("Alarm + crawling wheels *", inch), ("Alarm + light thrown anchor", [t["light launcher, cocked by hand"]]), ("Alarm + arm sets anchors every 4 m", [t["arm, sets every 4 m"]]), ("Alarm + anchor laid by a person", [t["person lays it"]])): V.setdefault(k, []).extend(v)
MARK = [.3, 9.8, 18.9, 28.6, 33.0, 38.8, 51.6]     # third sum, from ../target/target_now.txt; crawling wheels: mean of its four readings
print({k: [round(x, 1) for x in v] for k, v in V.items()})
WORDS = ["Loose dry sand, rovers of 5 to 10 kg. The ends of a bar: two sets of", "guesses for the force of the sand, one from a computer model of grains.", "White line: a third sum, after measured wheels. Nothing is tested.", "Real numbers may lie outside. * Some wheels hold, others move: extra joints."]; print(len(" ".join(WORDS).replace("* ", "").split()), "words under it")
plt.rcParams.update({"font.family": "Liberation Sans", "svg.fonttype": "path"}); f = plt.figure(figsize=(7.8, 10.2), facecolor="white"); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 78); a.set_ylim(0, 102); a.axis("off"); INK, SUB = "#191919", "#555555"
a.text(3, 97, "100 rovers are stuck in sand.", size=25, weight="bold", color=INK, va="center"); a.text(3, 92.4, "How many get out?", size=25, weight="bold", color=INK, va="center"); X = lambda v: 4+v*1.02
for v in (0, 20, 40, 60): a.plot([X(v)]*2, [21.5, 87], color="#dddddd", lw=1, zorder=0); a.text(X(v), 19.4, f"{v}", size=17, color=SUB, ha="center", va="center")
a.text(77, 19.4, "of 100", size=17, color=SUB, ha="right", va="center")
for i, (k, v) in enumerate(V.items()):
    y = 80.5-i*9.2; lo, hi = round(min(v)), round(max(v)); wide = max(X(hi)-X(lo), 1.2); a.text(4, y+3.9, k, size=17.5, color=INK, va="center", bbox=dict(fc="white", ec="none", pad=1)); a.add_patch(FancyBboxPatch((X(lo), y-1.6), wide, 3.2, boxstyle="round,pad=0,rounding_size=.5", fc="#257de0" if i else "#9a9a9a", ec="none")); (a.plot([X(MARK[i])]*2, [y-1.6, y+1.6], color="white", lw=3.2, solid_capstyle="butt") if i else None); a.text(X(lo)+wide+1.2, y, f"{lo} to {hi}", size=18.5, weight="bold", color=INK, va="center", bbox=dict(fc="white", ec="none", pad=.6))
for i, s in enumerate(WORDS): a.text(3, 13.6-i*3.3, s, size=15.4, color=SUB, va="center")
f.savefig(HERE+"/one_picture.svg"); f.savefig(HERE+"/one_picture.png", dpi=100)
