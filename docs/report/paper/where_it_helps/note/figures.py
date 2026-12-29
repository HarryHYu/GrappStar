"""The figures of the paper, readable in black and white. Numbers from paper_numbers.json. CALCULATED, NOT TESTED.  python figures.py"""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+"/paper_numbers.json")); INK = "#111111"; NAME = {1: "set 1, our guesses", 2: "set 2, grain simulation", 3: "set 3, published drag"}; LOOK = {1: ("#1c5cab", "-", "o"), 2: ("#c2501a", "--", "s"), 3: ("#111111", ":", "^")}
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "svg.fonttype": "none"})
def out(f, n): [f.savefig(H+f"/{n}."+e, dpi=200) for e in ("svg", "png")]


def height():
    f, ax = plt.subplots(figsize=(7.1, 2.75)); X = (6, 8, 11, 14, 18, 22, 28, 35, 45, 55); ax.axvspan(8.4, 12.6, color="#dddddd", lw=0); ax.text(10.5, 34.6, "a third of\nthe wheelbase", ha="center", va="top", size=8.3)
    for c in (1, 2, 3): col, ls, mk = LOOK[c]; ax.plot(X, [D[f"high{x}_{c}"] for x in X], color=col, ls=ls, marker=mk, ms=4.5, lw=1.7, label=NAME[c])
    ax.annotate("today's launcher", (55, 13.7), (55, 21), ha="center", size=8.3, arrowprops=dict(arrowstyle="-", lw=.7)); ax.set_xlabel("height at which the line leaves the rover, cm above hard ground"); ax.set_ylabel("saved by the anchor, of 100"); ax.set_xlim(4, 59); ax.set_ylim(0, 35); ax.legend(frameon=False, loc="lower left", fontsize=8.6); [ax.spines[s].set_visible(False) for s in ("top", "right")]; f.tight_layout(pad=.4); out(f, "height")


def changes():
    R = [("wheels stand still", "still_"), ("anchor sits in 15 of 100", "sits15_"), ("line at 55 cm", "line55_"), ("anchor half as strong", "hold27_"), ("no alarm before", "noalarm_"), ("AS IT IS: line 18 cm, 55 N, sits 60", "base"), ("line at 8 cm", "line8_"), ("anchor twice as strong", "hold110_"), ("nothing jams or breaks", "nobreak_"), ("anchor sits in 90 of 100", "sits90_"), ("sits 90 and line at 8 cm", "best_")]
    f, ax = plt.subplots(figsize=(7.1, 2.9))
    for i, (n, k) in enumerate(R[::-1]):
        v = [D[k+str(c)] for c in (1, 2, 3)]; ax.plot([min(v), max(v)], [i, i], color="#888888", lw=3, solid_capstyle="round", zorder=1); [ax.scatter(v[c-1], i, color=LOOK[c][0], marker=LOOK[c][2], s=24, zorder=2, label=NAME[c] if not i else None) for c in (1, 2, 3)]
        if n.startswith("AS"): ax.axhspan(i-.45, i+.45, color="#e4e4e4", lw=0, zorder=0)
    ax.set_yticks(range(len(R)), [r[0] for r in R[::-1]], size=8.6); ax.set_xlim(-1, 35); ax.set_xlabel("saved by the anchor, of 100"); ax.tick_params(axis="y", length=0); ax.legend(frameon=False, loc="upper right", fontsize=8.3); ax.grid(axis="x", color="#dddddd", lw=.6); ax.set_axisbelow(True); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; f.tight_layout(pad=.4); out(f, "changes")


def ways():
    R = [("today's launcher (test bench, 6.3 kg)", "today"), ("only drive back", "rev"), ("alarm, then drive back", "revalarm"), ("alarm + light launcher, one throw", "hand"), ("alarm + arm, sets every 4 m", "arm"), ("alarm + a person lays the anchor", "person")]; f, ax = plt.subplots(figsize=(7.1, 1.85))
    for i, (n, k) in enumerate(R[::-1]):
        v = [D[k+str(c)] for c in (1, 2, 3)]; ax.barh(i, max(v)-min(v), left=min(v), height=.55, color="#b9cde6", ec="#333333", lw=.6); ax.plot([v[2]]*2, [i-.275, i+.275], color=INK, lw=1.8); ax.text(max(v)+.8, i, f"{min(v):.0f} to {max(v):.0f}", va="center", size=8.6)
    ax.set_yticks(range(len(R)), [r[0] for r in R[::-1]], size=8.6); ax.set_xlim(0, 65); ax.set_xlabel("out of the sand, of 100 that cannot go on forward"); ax.tick_params(axis="y", length=0); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; f.tight_layout(pad=.4); out(f, "ways")


height(); changes(); ways()
