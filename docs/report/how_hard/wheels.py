"""Wheel size times weight, wheels that do not turn: pull divided by weight, by the sum behind the page (which_ground/pull_check/own_pull.py). Makes wheels.png and wheels.txt.
python wheels.py   (numpy, matplotlib).  Middle: the same guesses as the page. Low and high: the same soft end and hard end as the page's range.
Wheel width 0.45 of its height (low 0.35, high 0.6), wheels in to the axles, level, dry loose sand. CALCULATED, nothing here is measured."""
import os, sys; sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../../next_version/which_ground/pull_check"); import own_pull as O
SIZE, KG, N = (8, 10, 12, 15, 20), (3, 5, 10), (4, 6); END = {"middle": {}, "low": dict(zeta=.25, wr=.35, belly=.4), "high": dict(zeta=.7, wr=.6, belly=.2)}
f = lambda m, d, n=4, **k: O.need(m, n=n, D=d/100, **k)[0]/m/O_G; O_G = 9.81
T = {(n, m, d): [f(m, d, n, **END[e]) for e in ("middle", "low", "high")] for n in N for m in KG for d in SIZE}
o = ["| Wheels | Rover | "+" | ".join(f"{d} cm" for d in SIZE)+" |", "|---|---|"+"---|"*5]
o += [f"| {n} | {m} kg | "+" | ".join("%.1f (%.1f to %.1f)" % tuple(T[n, m, d]) for d in SIZE)+" |" for n in N for m in KG]
o += ["", "One 5 kg cart, four wheels, belly free, by the same sum (soft, middle, hard sand):"]
for d, w in ((9.5, 1.4), (9.5, 4.3), (15, 1.4), (15, 4), (15, 6.75)): o.append(f"wheel {d:g} cm high, {w:g} cm wide: "+" / ".join("%.2f" % f(5, d, wr=w/d, belly=0, zeta=z) for z in (.25, .45, .7)))
open(H+"/wheels.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11}); fig, ax = plt.subplots(2, 3, figsize=(9.6, 6), sharex=True, sharey=True)
for i, n in enumerate(N):
    for j, m in enumerate(KG):
        a = ax[i, j]; v = [T[n, m, d] for d in SIZE]; a.axhspan(0, .8, color="#eb6834", alpha=.16, lw=0); a.plot((8, 20), (.3, .3), color="#c9501f", lw=2)
        a.fill_between(SIZE, [x[1] for x in v], [x[2] for x in v], color="#2a78d6", alpha=.18, lw=0); a.plot(SIZE, [x[0] for x in v], color="#2a78d6", lw=2, marker="o", ms=5)
        a.axhline(3, color="#777", lw=1, ls=(0, (4, 3))); a.set(xlim=(7.5, 20.5), ylim=(0, 5), xticks=SIZE, title=f"{m} kg, {n} wheels"); a.title.set_fontsize(11); a.grid(axis="y", color="#e6e6e6", lw=.7); a.set_axisbelow(True)
        [a.spines[s].set_visible(False) for s in ("top", "right")]
a = ax[0, 1]; a.plot([9.5], [1.0], marker="D", ms=9, mfc="white", mec="#111", mew=1.8, ls=""); a.annotate("our cart, guess\nfor the sand morning", (9.5, 1.08), (7.9, 2.1), fontsize=9.5, arrowprops=dict(arrowstyle="-", color="#111", lw=.8))
ax[0, 2].text(20.3, 3.08, "stop: 3 x the weight", ha="right", fontsize=9.5, color="#555"); ax[1, 2].text(8, 4.0, "do not turn", color="#1c5cab", fontsize=10.5); ax[1, 2].text(20.2, .46, "turn (a judgement, no sum)", color="#9c3d16", fontsize=9.5, ha="right")
fig.supxlabel("Height of the wheel, cm", fontsize=11); fig.supylabel("Pull divided by the weight of the rover", fontsize=11); fig.suptitle("Wheels in to the axles in dry sand: calculated, not measured", fontsize=13); fig.tight_layout(); fig.savefig(H+"/wheels.png", dpi=150)
