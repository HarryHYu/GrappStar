"""100 stuck rovers going in: where each one gets out or is lost -> chain.png. CALCULATED, NOT TESTED.  python picture.py (needs matplotlib)"""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from chain import *
INK, SUB = "#191919", "#666666"
KIND = [("out", "Backs out by itself", "#257de0", ("backs out, also without the alarm",)), ("out", "Backs out because of the alarm", "#8dbcf0", ("backs out because of the alarm",)), ("out", "Pulled out with the anchor", "#00b894", ("anchor",)), ("safe", "Stays out of the hole: no good anchor", "#f2a600", ("stays out, safe",)),
        ("lost", "Lost: would tip over first", "#8a8a8a", ("would tip over",)), ("lost", "Lost: breaks, jams, does not sit, too weak", "#bdbdbd", ("breaks or line jams", "gives up, no anchor passed the test", "anchor does not sit", "pull too weak")), ("lost", "Lost: no anchor was set here", "#e3e3e3", ("no anchor there",))]
SHOW = [("today", "Today's launcher", "test bench, 6.3 kg, too heavy"), ("light launcher, cocks itself", "Light launcher + blade", "1.1 kg, up to 3 throws"), ("arm, sets every 4 m", "Arm, sets every 4 m", "1.7 kg, presses blade in"), ("arm, camera chooses where", "Arm, camera chooses", "1.7 kg, often not set")]


def whole(v):
    """whole rovers that add up to 100, and the first three (all that come out) to their own rounded sum"""
    def share(x, n): f = np.floor(x).astype(int); [f.__setitem__(i, f[i]+1) for i in np.argsort(f-x)[:max(0, n-f.sum())]]; return f
    out = int(round(v[:3].sum())); return np.concatenate([share(v[:3], out), share(v[3:], 100-out)])


fig = plt.figure(figsize=(11, 8.6), dpi=110, facecolor="white"); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 110); ax.set_ylim(0, 86); ax.axis("off")
ax.text(4, 82, "100 stuck rovers go in. Where does each one get out?", size=19, weight="bold", color=INK, va="center"); ax.text(4, 78.6, "Rovers of 5 to 10 kg in dry sand, stuck for good if nobody acts. All but today's launcher: alarm, back out, then the anchor.", size=10.5, color=SUB, va="center")
for j, two in enumerate((False, True)):
    w = rovers(40000, 1, P, two=two); y0 = 48.5-j*28; ax.text(4, y0+23.6, ("Needed pull: our guesses", "Needed pull: rough grain simulation (about twice as hard)")[j], size=11.5, weight="bold", color=INK, va="center")
    for i, (k, nm, sub) in enumerate(SHOW):
        t = pc(play(w, P, **M[k])); v = whole(np.array([sum(t.get(a, 0) for a in q[3]) for q in KIND])); x0 = 4+i*26.6; cells = np.repeat(np.arange(len(KIND)), v); s = 1.62
        for c, g in enumerate(cells): ax.add_patch(Rectangle((x0+(c % 10)*s, y0+16-(c//10)*s), s*.84, s*.84, color=KIND[g][2], lw=0))
        out, safe = v[:3].sum(), v[3]; ax.text(x0, y0+20.9, nm, size=10.5, weight="bold", color=INK, va="center"); ax.text(x0, y0+19, sub, size=8.5, color=SUB, va="center")
        ax.text(x0+17.1, y0+14.9, f"{out}", size=21, weight="bold", color=INK, va="center"); ax.text(x0+17.1, y0+12.1, "out", size=9, color=SUB, va="center"); ax.text(x0+17.1, y0+9.4, f"{v[2]} by the\nanchor", size=8.5, color=SUB, va="center")
        if safe: ax.text(x0+17.1, y0+5.6, f"{safe} stay\nout", size=8.5, color=SUB, va="center")
        print(two, k, dict(zip([q[1] for q in KIND], v.tolist())))
for n, (_, nm, col, _) in enumerate(KIND): x, y = 4+(n % 3)*35, 13.2-(n//3)*2.6; ax.add_patch(Rectangle((x, y-.7), 1.4, 1.4, color=col, lw=0)); ax.text(x+2.1, y, nm, size=9.3, color=INK, va="center")
ax.text(4, 3.3, "Calculated from guesses, not tested. One square = 1 of 100 rovers. Rules, ranges and a second program: RESULT.md, RULES.md, RULES2.md", size=8.8, color=SUB, va="center"); fig.savefig(H+"/chain.png")
