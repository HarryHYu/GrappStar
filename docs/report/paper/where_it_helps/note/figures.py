"""The figures of the paper, readable in black and white. Numbers from ../system/chain.py, map_two.csv, unknowns.csv. CALCULATED, NOT TESTED.  python figures.py"""
import csv, os, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../system"); from chain import rovers, play, pc, P, M
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "hatch.linewidth": .7, "svg.fonttype": "none"}); INK = "#111111"
# name, columns of the sum, fill, sign inside the square
KIND = [("only had to reverse", ("backs out, also without the alarm",), "#1c5cab", "", "w"), ("reverses in time because of the alarm", ("backs out because of the alarm",), "#1c5cab", "o", "w"), ("pulled out with the anchor", ("anchor",), "#7ed0b8", "+", INK), ("stays out of the hole", ("stays out, safe",), "#ffe3a3", "-", INK),
        ("lost: would tip over", ("would tip over",), "#ffffff", "/", INK), ("lost: line, blade, arm or anchor fails", ("breaks or line jams", "gives up, no anchor passed the test", "anchor does not sit", "pull too weak"), "#ffffff", "x", INK), ("lost: no anchor here", ("no anchor there", "stuck"), "#ffffff", "", INK)]
SHOW = [("today", "Today's launcher"), ("none", "Alarm, no anchor"), ("light launcher, cocked by hand", "Light launcher"), ("arm, sets every 4 m", "Arm, sets every 4 m"), ("arm, camera chooses where", "Arm, camera chooses")]


def whole(v):
    """whole rovers that add up to 100, and the first three (all that come out) to their own rounded sum"""
    def share(x, n): f = np.floor(x).astype(int); [f.__setitem__(i, f[i]+1) for i in np.argsort(f-x)[:max(0, n-f.sum())]]; return f
    out = int(round(v[:3].sum())); return np.concatenate([share(v[:3], out), share(v[3:], 100-out)])


def square(ax, x, y, k, s=.84):
    _, _, c, h, e = KIND[k]; ax.add_patch(Rectangle((x, y), s, s, facecolor=c, edgecolor="#333333", lw=.45)); m = x+s/2, y+s/2
    if h == "/": ax.plot([x+.1, x+s-.1], [y+.1, y+s-.1], color="#333333", lw=.7)
    elif h: ax.plot(*m, marker={"o": "o", "+": "P", "-": "_", "x": "x"}[h], ms=2.6 if h != "-" else 4.5, mew=.7 if h != "-" else 1.2, color=e)


def squares():
    f = plt.figure(figsize=(7.1, 4.05)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 71); a.set_ylim(0, 40.5); a.axis("off")
    for j, two in enumerate((False, True)):
        w = rovers(40000, 1, P, two=two); y0 = 25.4-j*16.8; a.text(.6, y0+5.3, ("Set 1: our guesses", "Set 2: grain simulation")[j], rotation=90, va="center", ha="center", size=9, weight="bold")
        for i, (k, nm) in enumerate(SHOW):
            t = pc(play(w, P, **M[k])) if k != "none" else pc(play(w, P, "B2", (0, 0), 80., 3, True, anchor=False)); v = whole(np.array([sum(t.get(c, 0) for c in q[1]) for q in KIND])); x0 = 3+i*13.9
            for n, g in enumerate(np.repeat(np.arange(7), v)): square(a, x0+(n % 10)*1.08, y0+9.7-(n//10)*1.08, g)
            if not j: a.text(x0, y0+13.6, nm, size=8, weight="bold")
            a.text(x0, y0+11.5, f"{v[:3].sum()} out"+(f", {v[3]} stay out" if v[3] else ""), size=9)
    for n, q in enumerate(KIND): x, y = (3, 24, 49)[n % 3], 5.6-(n//3)*2; square(a, x, y-.4, n); a.text(x+1.5, y, q[0], size=8.4, va="center")
    [f.savefig(H+"/squares."+e, dpi=200) for e in ("svg", "png")]


def maps():
    R = list(csv.DictReader(open(H+"/../system/map_two.csv"))); KG = sorted({int(r["kg"]) for r in R}); N = (40, 75, 200, 1000); f, ax = plt.subplots(1, 2, figsize=(7.1, 2.35), sharey=True)
    for a, col, nm in zip(ax, ("set1_level", "set2_level"), ("Set 1: our guesses", "Set 2: grain simulation")):
        Z = np.array([[float(next(r[col] for r in R if int(r["kg"]) == k and int(r["anchor_N"]) == n)) for k in KG] for n in N]); a.imshow(Z, cmap="Greys", vmin=0, vmax=75, aspect="auto", origin="lower"); a.set_title(nm, size=9, weight="bold", loc="left"); a.set_xticks(range(len(KG)), KG); a.set_yticks(range(4), [f"{n} N" for n in N]); a.set_xlabel("mass of the rover, kg"); a.tick_params(length=0); [s.set_visible(False) for s in a.spines.values()]
        for i in range(4):
            for j in range(len(KG)): a.text(j, i, f"{Z[i, j]:.0f}", ha="center", va="center", size=10, color="white" if Z[i, j] > 38 else INK, weight="bold" if i == 1 and KG[j] in (7, 10) else None)
        a.add_patch(Rectangle((.52, .52), 1.96, .96, fill=False, ec=INK, lw=1.8))
    ax[0].set_ylabel("the anchor holds"); f.tight_layout(pad=.4); [f.savefig(H+"/map."+e, dpi=200) for e in ("svg", "png")]


def moves():
    R = [r for r in csv.DictReader(open(H+"/../system/unknowns.csv"))]; one = {r["unknown"]: r for r in R if r["set"] == "1"}; two = {r["unknown"]: r for r in R if r["set"] == "2"}; g = lambda r, k: float(r["launcher"+k])
    NM = {"drag of a dug in rover with turning wheels": "drag of the dug in rover, x 1.5 / x 0.67", "own push of the wheels": "push of its own wheels, x 0.5 / x 1.3", "all uphill / all downhill": "slopes: all down / all up", "motors dead": "motors dead, 30 / 5 of 100", "how often the alarm comes in time": "alarm in time, 35 / 90 of 100", "drag of the own track going back": "drag going back, k 0.7 to 1.3 / 0.4 to 0.9", "how often one try sits: nose 0.35 to 0.80, arm 0.30 to 0.85": "blade sits, 35 / 80 of 100", "what the blade holds (30 or 75 N, not 50)": "blade holds x 0.6 / x 1.5", "blade stays whole": "blade stays whole, 62 / 98 of 100"}
    K = sorted(NM, key=lambda k: abs(g(one[k], "_high")-g(one[k], "_low"))+abs(g(two[k], "_high")-g(two[k], "_low"))); f, ax = plt.subplots(1, 2, figsize=(7.1, 2.75), sharey=True)
    for a, D, nm in zip(ax, (one, two), ("Set 1: our guesses", "Set 2: grain simulation")):
        for i, k in enumerate(K):
            l, h = sorted((g(D[k], "_low"), g(D[k], "_high"))); a.barh(i, h-l, left=l, height=.58, color="#9db8d9", ec="#333333", lw=.6); a.text(l-.8, i, f"{l:.0f}", ha="right", va="center", size=8); a.text(h+.8, i, f"{h:.0f}", ha="left", va="center", size=8)
        a.axvline(g(D[K[0]], ""), color=INK, lw=1); a.set_title(nm, size=9, weight="bold", loc="left"); a.set_xlim(0, 60); a.set_yticks(range(len(K)), [NM[k] for k in K], size=8.3); a.set_xlabel("rovers out, of 100"); a.tick_params(length=2); [a.spines[s].set_visible(False) for s in ("top", "right", "left")]
    f.tight_layout(pad=.4); [f.savefig(H+"/moves."+e, dpi=200) for e in ("svg", "png")]


squares(); maps(); moves()
