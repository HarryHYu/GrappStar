#!/usr/bin/env python3
"""figures.py -> fig_slope_map.png, fig_leg.png, fig_rough.png from ground_check.json and validate.json. Plain, black Liberation Sans, numbers in every mark."""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f"{HERE}/ground_check.json"))["cases"]; V = json.load(open(f"{HERE}/validate.json"))
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 10, "text.color": "black", "axes.labelcolor": "black", "xtick.color": "black", "ytick.color": "black", "axes.edgecolor": "#888888", "axes.linewidth": 0.8, "savefig.facecolor": "white"})
BLUE = LinearSegmentedColormap.from_list("b", ["#f2f7fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#1b64be", "#0f4a96"]); C1, C2 = "#257de0", "#f47230"
S, DIR = [0, 5, 7, 8, 10, 12, 15, 20, 25, 30, 35], [0, 45, 90, 135, 180]; NAME = ["uphill", "half\nuphill", "across", "half\ndownhill", "downhill"]


def slope_map():
    fig, ax = plt.subplots(1, 2, figsize=(8.2, 5.4), sharey=True)
    for a, pre, title in ((ax[0], "slope_loam", "Dart program 4.7"), (ax[1], "v48_slope_loam", "Dart program 4.8")):
        for i, s in enumerate(S):
            for j, d in enumerate(DIR):
                c = D.get(f"{pre}_{s}_{0 if s == 0 else d}"); w = 5 if s == 0 else 1
                if not c or (s == 0 and j): continue
                a.add_patch(plt.Rectangle((j + 0.02, i + 0.03), w - 0.04, 0.94, fc=BLUE(c["pct"] / 100), ec="none")); a.text(j + w / 2, i + 0.5, f"{c['pct']:.0f}" + (" (any direction)" if s == 0 else ""), ha="center", va="center", color="white" if c["pct"] > 62 else "black", fontsize=11)
        a.set(xlim=(0, 5), ylim=(0, len(S)), xticks=np.arange(5) + 0.5, xticklabels=NAME, yticks=np.arange(len(S)) + 0.5, yticklabels=[f"{s}°" for s in S], xlabel="where the nose points"); a.set_title(title, fontsize=11, loc="left"); a.tick_params(length=0); [x.set_visible(False) for x in a.spines.values()]
    ax[0].set_ylabel("slope of the ground"); fig.suptitle("Out of 100 simulated landings: upright, and both drills in the soil", x=0.012, ha="left", fontsize=12, fontweight="bold"); fig.text(0.012, 0.893, "Laid down on loam, loose line, 10 to 60 landings a box (level: 200 and 60).\nA dart that slides or rolls more than 1 m counts as lost: at 30° and 35° that is the main reason.", fontsize=9.5); fig.tight_layout(rect=(0, 0, 1, 0.935)); fig.savefig(f"{HERE}/fig_slope_map.png", dpi=170)


def leg():
    fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.6)); a = ax[0]
    for (k, h), col, m, lab, xy in zip(V["hand"].items(), ("black", C1, C2), ("o", "s", "^"), ("level", "30°, nose uphill", "30°, nose downhill"), [(60, .107), (30, .160), (3, .018)]):
        q = V["hand"][k]; c = np.array(q["curve"]); a.plot(c[:, 0], c[:, 1], color=col, lw=2); r = [x for x in q["rows"] if x["hand"] is not None and abs(x["pitch_sim"] - x["pitch_hand"]) < 4]; a.plot([x["leg"] for x in r], [x["sim"] for x in r], m, color=col, ms=7, mec="white", mew=1); a.text(*xy, lab, fontsize=10, ha="left")
    for y, t in ((0.21, "motor, full strength at 7.4 V (0.21)"), (0.147, "30 % weaker (0.147)")): a.axhline(y, color="#555555", lw=1, ls=(0, (5, 3))); a.text(99, y + 0.003, t, ha="right", va="bottom", fontsize=9)
    a.set(xlim=(0, 100), ylim=(0, 0.24), xlabel="leg angle from folded (degrees)", ylabel="turning force at the leg's hinge (N m)"); a.set_title("Dart on its back: what the leg needs\nlines = by hand, marks = simulator", fontsize=10.5, loc="left")
    a = ax[1]; k = [0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1, 1.25]
    for pre, col, m, lab, w in (("motor_flat_", "#777777", "D", "4.7, level", 8), ("v48_motor_flat_", "black", "o", "4.8, level", 10), ("v48_motor_slope15_0_", C1, "s", "4.8, 15°, nose uphill", 6), ("v48_motor_slope15_180_", C2, "^", "4.8, 15°, nose downhill", 7)):
        c = [D.get(f"{pre}{x:g}") for x in k]; x = [0.21 * v for v, q in zip(k, c) if q]; y = [q["pct"] for q in c if q]; a.plot(x, y, color=col, lw=2, ls="--" if pre[0] == "m" else "-", marker=m, ms=w, mec="white", mew=1, label=lab)
    a.set(xlabel="strength of the leg motor (N m)", ylabel="upright and drilled in (of 100)", ylim=(-4, 104)); a.legend(frameon=False, fontsize=9, loc="lower right", bbox_to_anchor=(1, 0.05)); a.set_title("Landings on the back:\nhow strong must the motor be?", fontsize=10.5, loc="left")
    for a in ax: [a.spines[s].set_visible(False) for s in ("top", "right")]; a.grid(axis="y", color="#e6e6e6", lw=0.7); a.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(f"{HERE}/fig_leg.png", dpi=170)


def rough():
    R = [(f"bumps {A} mm high, one every {L} mm", f"rough_bumps_{L}_{A}") for L in (50, 100, 200) for A in (5, 10, 20, 40)] + [(f"stone of {d} mm under or beside it", f"rough_stone_{d}") for d in (20, 40, 60)]
    for n, k in (("ruts 40 mm deep, one every 150 mm", "rut_40_deep__150_apart"), ("furrows 60 mm deep, one every 250 mm", "furrow_60_deep__250_apart"), ("furrows 100 mm deep, one every 400 mm", "furrow_100_deep__400_apart")): R += [(n, "rough_furrow_" + k)]
    R += [("wall close behind the tail", "rough_wall_tail_30"), ("wall touching the tail", "rough_wall_tail_0"), ("wall touching the side", "rough_wall_flank_0"), ("wall below its side, 15° slope", "rough_wall15_0")]
    R = [r for r in R if r[1] in D and "v48_" + r[1] in D]; fig, a = plt.subplots(figsize=(9.2, 6.4)); n = len(R); X = (109, 121, 138, 150)
    for i, (t, k) in enumerate(R):
        q = D[k]; c = D["v48_" + k]; y = n - 1 - i
        a.plot(c["upright_wilson95"], [y + 0.16] * 2, color="black", lw=1.3); a.plot(c["upright_pct"], y + 0.16, "o", mfc="white", mec="black", ms=7, mew=1.4); a.plot(c["wilson95"], [y - 0.16] * 2, color=C1, lw=1.8); a.plot(c["pct"], y - 0.16, "D", color=C1, ms=6.5, mec="white", mew=0.7)
        for x, v in zip(X, (q["upright_pct"], q["pct"], c["upright_pct"], c["pct"])): a.text(x, y, f"{v:.0f}", va="center", ha="center", fontsize=10)
    a.set(yticks=range(n), yticklabels=[r[0] for r in R][::-1], xlim=(0, 156), xticks=range(0, 101, 20), ylim=(-0.7, n + 1.5)); a.set_xlabel("of 100 simulated landings (line: 95 % range)", x=0.32)
    for x, t in zip(X, ("upright", "drilled\nin") * 2): a.text(x, n - 0.25, t, ha="center", va="bottom", fontsize=9.5, linespacing=0.95)
    a.text(115, n + 1.0, "program 4.7", ha="center", fontsize=9.5, fontweight="bold"); a.text(144, n + 1.0, "program 4.8", ha="center", fontsize=9.5, fontweight="bold")
    a.plot([], [], "o", mfc="white", mec="black", mew=1.4, ms=7, label="upright"); a.plot([], [], "D", color=C1, ms=6.5, label="upright and both drills 25 mm deep or more"); a.legend(frameon=False, loc="upper left", fontsize=9.5, bbox_to_anchor=(-0.01, 1.03), title="Marks: program 4.8", title_fontsize=9.5, alignment="left"); [a.spines[s].set_visible(False) for s in ("top", "right", "left", "bottom")]; a.tick_params(axis="y", length=0); a.vlines(range(0, 101, 20), -0.7, n - 0.4, color="#e6e6e6", lw=0.7, zorder=0); a.plot([0, 100], [-0.7, -0.7], color="black", lw=1.2, clip_on=False)
    a.set_title("Uneven ground, level on average, soil as firm as loam", fontsize=12, loc="left", fontweight="bold", x=-0.42); fig.tight_layout(); fig.savefig(f"{HERE}/fig_rough.png", dpi=170)


if __name__ == "__main__": slope_map(); leg(); rough()
