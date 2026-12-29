"""The figures of RESULT.md, black and white:   python figures.py CSV_FOLDER OUT_FOLDER"""
import sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import evaluate as E
OUT = sys.argv[2]; S = E.START; G = lambda v: [r for r in E.load(v).values() if r["n"] >= S]
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "ytick.left": False, "axes.edgecolor": "0.6"})
NAME = {"leg105": "leg 105 mm (today 125)", "leg145": "leg 145 mm", "leg90": "leg 90 mm", "leg105_top": "leg 105 mm and eye on top", "square": "flat sides on the round rings", "eye_top": "rope's eye on top of the tail", "eye_belly": "rope's eye at the belly", "brake3": "rope brake 3 N, last 0.1 s", "brake3long": "rope brake 3 N, last 0.25 s", "brake8": "rope brake 8 N, last 0.1 s"}


def dots(ax, y, L, key, full, dy=0.0, text=True):
    p, a, b = E.wilson(sum(r[key] for r in L), len(L)); ax.plot([100 * a, 100 * b], [y + dy] * 2, color="0.35", lw=2, zorder=2); ax.plot(100 * p, y + dy, "o", ms=8, mfc="black" if full else "white", mec="black", mew=1.5, zorder=3)
    if text: ax.text(100.8, y + dy, f"{E.fl(p):.1f} %", va="center", fontsize=9, color="0.15")


def save(f, n): f.savefig(f"{OUT}/{n}", dpi=150, facecolor="white"); plt.close(f)


T, B = G("today"), G("leg105")
f, ax = plt.subplots(figsize=(7.6, 3.6)); ax.set_position([0.22, 0.17, 0.66, 0.62])
for c in range(5):
    dots(ax, 4 - c, [r for r in T if r["cls"] == c], "ok", True, 0.15)
    if B: dots(ax, 4 - c, [r for r in B if r["cls"] == c], "ok", False, -0.17)
ax.set_yticks([4, 3, 2, 1, 0], ["flat", "bumps 1 to 5 cm", "slope 5 to 25°", "loose stones", "all together"]); ax.set_xlim(70, 100.5); ax.grid(axis="x", color="0.88", lw=0.8); ax.set_axisbelow(True); ax.set_xlabel("of 100 simulated landings, good ones (axis starts at 70)")
ax.plot([], [], "o", ms=8, mfc="black", mec="black", label=f"today's dart, {len(T)} landings"); ax.plot([], [], "o", ms=8, mfc="white", mec="black", mew=1.5, label=f"leg 105 mm, {len(B)} landings, same throws"); ax.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.3, 1.0), fontsize=9)
f.suptitle("Simulated: both drills reach the ground, rope not round the body", x=0.02, ha="left", fontsize=11, weight="bold"); save(f, "fig1_ground.png")

f, ax = plt.subplots(figsize=(7.6, 4.1)); ax.set_position([0.33, 0.15, 0.6, 0.69]); A = E.load("today"); R = []
for v in NAME: q = E.paired(A, E.load(v), "ok", lambda r: r["n"] < S); R.append((q[3], q[4], q[5], v))
for i, (d, a, b, v) in enumerate(sorted(R)): ax.plot([a, b], [i, i], color="0.35", lw=2); ax.plot(d, i, "o", ms=8, color="black"); ax.text(b + 0.4, i, f"{E.down(d):+.1f}", va="center", fontsize=9)
ax.axvline(0, color="0.2", lw=1); ax.set_yticks(range(len(R)), [NAME[r[3]] for r in sorted(R)]); ax.set_xlim(-15, 7.5); ax.grid(axis="x", color="0.88", lw=0.8); ax.set_axisbelow(True); ax.set_xlabel("change in points against today's dart (95 % range)")
f.suptitle("Simulated trial: ten small changes, each on the same 460 throws", x=0.02, ha="left", fontsize=11, weight="bold"); save(f, "fig2_changes.png")

f, ax = plt.subplots(figsize=(7.6, 3.4)); ax.set_position([0.13, 0.17, 0.83, 0.55]); K = ["back", "side", "belly"]; col = ["0.9", "0.65", "0.35", "0.0"]; hat = ["", "", "", ""]
W = [("no move needed", lambda r: r["ok"] and r["moves"] == 0), ("1 move", lambda r: r["ok"] and r["moves"] == 1), ("2 moves", lambda r: r["ok"] and r["moves"] == 2), ("3 to 6 moves", lambda r: r["ok"] and r["moves"] > 2), ("not good", lambda r: not r["ok"])]; col = ["white", "0.85", "0.6", "0.35", "black"]
L = [r for r in T if r["rest"] in K]
for i, k in enumerate(K):
    x = 0
    for (n, w), c in zip(W, col):
        q = 100 * sum(r["rest"] == k and w(r) for r in L) / len(L)
        if q: ax.barh(2 - i, q, left=x, color=c, edgecolor="black", lw=0.8, height=0.55, label=n if False else None)
        if q > 3: ax.text(x + q / 2, 2 - i, f"{q:.0f}", ha="center", va="center", color="white" if c in ("0.35", "black") else "black", fontsize=9)
        x += q
for (n, w), c in zip(W, col): ax.barh(0, 0, color=c, edgecolor="black", lw=0.8, label=n)
ax.set_yticks([2, 1, 0], ["back", "side", "belly"]); ax.grid(axis="x", color="0.88", lw=0.8); ax.set_axisbelow(True); ax.set_xlabel("of 100 simulated landings, all kinds of ground"); ax.legend(frameon=False, ncols=5, loc="lower left", bbox_to_anchor=(-0.13, 1.0), fontsize=8.5, columnspacing=1.2, handlelength=1.2)
f.suptitle("Simulated: how today's dart comes to rest, and the moves it needs to stand up", x=0.02, ha="left", fontsize=11, weight="bold"); save(f, "fig3_rest.png")

f, axs = plt.subplots(1, 2, figsize=(7.6, 3.2), sharey=True); f.subplots_adjust(left=0.1, right=0.97, top=0.78, bottom=0.18, wspace=0.12)
for ax, c, k, e, t in ((axs[0], 1, "A", (10, 15, 20, 25, 30, 35, 40, 45, 50.1), "height of the bumps, mm"), (axs[1], 2, "slope", (5, 7.5, 10, 12.5, 15, 17.5, 20, 22.5, 25.1), "smooth slope, degrees")):
    for a, b in zip(e, e[1:]): q = [r for r in T if r["cls"] == c and a <= r[k] < b]; p, l, h = E.wilson(sum(r["ok"] for r in q), len(q)); ax.plot([(a + b) / 2] * 2, [100 * l, 100 * h], color="0.35", lw=2); ax.plot((a + b) / 2, 100 * p, "o", ms=8, color="black")
    ax.set_xlabel(t); ax.set_ylim(60, 101); ax.grid(axis="y", color="0.88", lw=0.8); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
axs[0].set_ylabel("good, of 100"); f.suptitle("Simulated: today's dart gets worse with higher bumps and steeper slopes\n(axis starts at 60, bars are 95 % ranges)", x=0.02, ha="left", fontsize=11, weight="bold"); save(f, "fig4_limits.png")
