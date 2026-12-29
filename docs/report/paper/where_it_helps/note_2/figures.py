"""The figures of the paper, readable in black and white. Numbers from ../note/paper_numbers.json and new_numbers.json. CALCULATED, NOT TESTED.  python figures.py"""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
H = os.path.dirname(os.path.abspath(__file__)); D = {**json.load(open(H+"/../note/paper_numbers.json")), **json.load(open(H+"/new_numbers.json"))}; INK = "#111111"; NAME = {1: "set 1, our guesses", 2: "set 2, grain simulation", 3: "set 3, published drag"}; LOOK = {1: ("#1c5cab", "-", "o"), 2: ("#c2501a", "--", "s"), 3: ("#111111", ":", "^")}
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "svg.fonttype": "none"})
def out(f, n): [f.savefig(H+f"/{n}."+e, dpi=200) for e in ("svg", "png")]


def height():
    f, A = plt.subplots(1, 3, figsize=(7.1, 2.2), sharey=True); X = (8, 11, 14, 18, 22, 28, 35, 45, 55)
    for c, ax in zip((1, 2, 3), A):
        ax.axvspan(10., 12.6, color="#dddddd", lw=0); a, b = ([D[f"g{x}{k}_{c}"] for x in X] for k in ("", "x2")); ax.fill_between(X, a, b, color="#b9cde6", lw=0); ax.plot(X, a, color=INK, lw=1.6, marker="o", ms=3.6); ax.plot(X, b, color="#1c5cab", lw=1.6, ls="--", marker="s", ms=3.6); ax.set_title(NAME[c], size=9); ax.set_xlim(4, 59); ax.set_ylim(0, 30); ax.set_xticks((8, 18, 28, 45, 55)); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    A[0].text(25, 19.2, "anchor holds 110 N", color=INK, size=8.4); A[0].text(9, 11.6, "55 N", size=8.4); A[0].annotate("no gain", (50, 10.6), (50, 3.6), ha="center", size=8.4, arrowprops=dict(arrowstyle="-", lw=.7)); A[0].set_ylabel("saved by the anchor, of 100"); A[1].set_xlabel("height at which the line leaves the rover, cm above hard ground"); f.tight_layout(pad=.4, w_pad=1.2); out(f, "height")


def changes():
    R = [("wheels stand still", "still_"), ("anchor sits in 15 of 100", "sits15_"), ("line at 55 cm", "line55_"), ("anchor half as strong", "hold27_"), ("no alarm before", "noalarm_"), ("STARTING CASE: line 18 cm, 55 N, sits 60", "base"), ("line at 8 cm", "line8_"), ("anchor twice as strong", "hold110_"), ("nothing jams or breaks", "nobreak_"), ("anchor sits in 90 of 100", "sits90_"), ("sits 90 and line at 8 cm", "best_")]
    f, ax = plt.subplots(figsize=(7.1, 2.6))
    for i, (n, k) in enumerate(R[::-1]):
        v = [D[k+str(c)] for c in (1, 2, 3)]; ax.plot([min(v), max(v)], [i, i], color="#888888", lw=3, solid_capstyle="round", zorder=1); [ax.scatter(v[c-1], i, color=LOOK[c][0], marker=LOOK[c][2], s=24, zorder=2, label=NAME[c] if not i else None) for c in (1, 2, 3)]
        if n.startswith("STARTING"): ax.axhspan(i-.45, i+.45, color="#e4e4e4", lw=0, zorder=0)
    ax.set_yticks(range(len(R)), [r[0] for r in R[::-1]], size=8.6); ax.set_xlim(-1, 35); ax.set_xlabel("saved by the anchor, of 100"); ax.tick_params(axis="y", length=0); ax.legend(frameon=False, loc="upper right", fontsize=8.3); ax.grid(axis="x", color="#dddddd", lw=.6); ax.set_axisbelow(True); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; f.tight_layout(pad=.4); out(f, "changes")


def ways():
    R = [("today's launcher, no alarm, no reversing", "today"), ("only drive back", "rev"), ("alarm, then drive back", "revalarm"), ("alarm + light launcher, one throw", "hand"), ("alarm + arm, sets every 4 m", "arm"), ("alarm + a person lays the anchor", "person")]; f, ax = plt.subplots(figsize=(7.1, 1.6))
    for i, (n, k) in enumerate(R[::-1]):
        v = [D[k+str(c)] for c in (1, 2, 3)]; ax.barh(i, max(v)-min(v), left=min(v), height=.55, color="#b9cde6", ec="#333333", lw=.6); ax.plot([v[2]]*2, [i-.275, i+.275], color=INK, lw=1.8); ax.text(max(v)+.8, i, f"{min(v):.0f} to {max(v):.0f}", va="center", size=8.6)
    ax.set_yticks(range(len(R)), [r[0] for r in R[::-1]], size=8.6); ax.set_xlim(0, 65); ax.set_xlabel("out of the sand, of 100 that cannot go on forward"); ax.tick_params(axis="y", length=0); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; f.tight_layout(pad=.4); out(f, "ways")


height(); changes(); ways()
