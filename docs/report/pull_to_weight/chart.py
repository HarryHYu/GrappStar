"""python chart.py -> chart.png. Pull divided by weight: rules, measurements of others, our own ranges. Every number with its source: ../HOW_HARD_SOURCES.md"""
import os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.lines import Line2D; from matplotlib.patches import Patch
H = os.path.dirname(os.path.abspath(__file__))
R, M, O = "#1c5cab", "#c2410c", "#8a8a86"          # rule of thumb, measured, our own guess
# (text, low, middle, high, kind)
ROWS = [("STUCK, own wheels do not help, or nobody says", None),
 ("1  Army: up to the hub", 1, 1, 1, R), ("2  Army: over the hub", 2, 2, 2, R), ("3  Army: over the mudguard", 3, 3, 3, R),
 ("4  Tow trainers: mud on lower wheel / at the rim", .75, None, 1.0, R), ("5  Wheels can roll: winch maker / others", .5, None, 1.0, R), ("6  Winch maker: soft sand, all wheels dead", 1.25, 1.25, 1.25, R),
 ("7  Car 1.6 t in a sand trap, jerked", .8, .8, .8, M), ("8  The same car after 5 minutes of digging", .36, .36, .36, M),
 ("9  One locked wheel, dry sand, shallow", .78, .9, 1.07, M), ("10  One locked wheel, Moon-like soil, shallow", .51, .61, .68, M),
 ("11  Another locked wheel, sandy soil, shallow", .71, .77, .82, M),
 ("Our range, wheels dead, 5 kg, to the axles", .8, 1.3, 2.3, O), ("Our range, wheels roll freely, 5 kg cart", .25, .55, 1.1, O),
 ("OWN DRIVE HELPS", None),
 ("12  Car about 2.8 t, stuck in sand, jerked", .57, .57, .57, M), ("13  Army, tracks only: wheel deep in mud", .6, .6, .6, R), ("14  Wheel of 11, turning too slowly, not dug in", .27, .32, .37, M), ("Our range, wheels turn slowly", 0, .3, .8, O), ("Our careful line (our choice)", .6, .6, .6, O),
 ("NOT STUCK, just rolling (for comparison)", None),
 ("15  Army, winch maker: soft sand", .25, .25, .25, R), ("16  One tyre towed through firm sand", .12, .12, .12, M), ("17  Car on firm flat sand, once moving", .07, .07, .07, M)]
def draw():
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11.5}); INK = "#222"
    f, a = plt.subplots(figsize=(10.5, 8.5)); y = 0; tick = []
    for r in ROWS:
        if r[1] is None: y += .45; a.text(-1.93, y, r[0], fontweight="bold", va="center", color=INK, fontsize=11.5, clip_on=False); y += 1; continue
        t, lo, mid, hi, c = r
        if c == O: a.barh(y, hi-lo, left=lo, height=.5, color="#d9d8d3")
        elif hi > lo: a.plot((lo, hi), (y, y), color=c, lw=2.2, solid_capstyle="round")
        if c != O and mid is None: a.plot((lo, hi), (y, y), "o", ms=8, mfc="white", mec=c, mew=2)
        else: a.plot(mid, y, {R: "o", M: "o", O: "D"}[c], ms=8 if c != O else 7, mfc="white" if c == R else c if c == M else INK, mec=c if c != O else INK, mew=2)
        a.text(max(hi, mid or hi)+.07, y, f"{lo:g} to {hi:g}" if hi > lo else f"{lo:g}", va="center", color=INK, fontsize=10.5); a.text(-1.9, y, t, va="center", color=INK, clip_on=False); y += 1
    a.axvline(1, color="#777", lw=.8, ls=(0, (4, 3)), zorder=0); a.text(1.02, -.35, "pull = weight", color="#555", fontsize=10)
    a.set_xlim(0, 3.35); a.set_ylim(y-.3, -.8); a.set_yticks([]); a.set_xticks([0, .5, 1, 1.5, 2, 2.5, 3], ["0", "0.5", "1", "1.5", "2", "2.5", "3"]); a.tick_params(length=0, colors=INK)
    for s in a.spines.values(): s.set_visible(False)
    a.grid(axis="x", color="#e6e5e0", lw=.8); a.set_axisbelow(True); a.set_xlabel("pull divided by weight, level ground", color=INK)
    f.legend(handles=[Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=R, mew=2, label="rule of thumb of others"), Line2D([], [], marker="o", ls="", ms=8, color=M, label="measured by others"), Patch(fc="#d9d8d3", label="our own range, diamond = the number we use (guessed)")], loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(.5, .995))
    f.subplots_adjust(left=.375, right=.985, top=.93, bottom=.08); f.savefig(os.path.join(H, "chart.png"), dpi=130); plt.close(f)
if __name__ == "__main__": draw()
