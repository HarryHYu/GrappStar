"""Draws img/hold.png, img/steps.png, img/model.png from hold.json and flight.json. Run hold.py and flight.py first."""
import json, os, math
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle, Circle, Polygon
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(H, "..", "img"); h = json.load(open(H + "/hold.json"))
INK, INK2, GR, BL, SURF = "#0b0b0b", "#52514e", "#d9d8d3", "#2a78d6", "#fcfcfb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "text.color": INK, "axes.edgecolor": GR, "xtick.color": INK2, "ytick.color": INK})
mean = lambda v: math.sqrt(v[0] * v[1]); k = list(h)
dart = h["present dart (258 g)"]; full = h[[x for x in k if x.startswith("plough 0.5")][0]]; half = h["the same, but only half as deep"]; scr = h["screw 45 mm, 300 deep, set by the rover"]
W = [("Earth, dry sand", "Earth, dry sand", "Earth"), ("Mars, usual soil", "Mars, loose drift", "Mars"), ("Moon, usual top soil", "Moon, soft crater rim", "Moon")]
fig, ax = plt.subplots(1, 3, figsize=(12.4, 3.9), sharey=True)
for a, (u, soft, w) in zip(ax, W):
    n = h["need"][w + " 20"]; a.axvspan(n[1], n[4], color="#e4e3de", zorder=0, lw=0)
    rows = [(min(dart[soft]), mean(dart[u]), max(dart[u])), (min(half[soft]), mean(full[u]), max(full[u])), (min(scr[soft]), mean(scr[u]), max(scr[u]))]
    for y, (lo, m, hi) in zip((2, 1, 0), rows):
        a.plot([lo, max(hi, lo * 1.02)], [y, y], color=BL, lw=5, alpha=.4, solid_capstyle="round"); a.plot(m, y, "o", ms=11, color=BL, mec=SURF, mew=2)
        a.text(m, y + .2, "%.0f N" % m, ha="center", va="bottom", fontsize=11)
    a.set_xscale("log"); a.set_xlim(1, 1000); a.set_ylim(-.5, 3.05); a.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1000 N"]); a.minorticks_off(); a.grid(axis="x", color=GR, lw=.7); a.set_axisbelow(True)
    a.text(math.sqrt(n[1] * n[4]), 2.92, "needed\n%.0f to %.0f N" % (n[1], n[4]), ha="center", va="top", fontsize=9.5, color=INK2)
    a.set_title(u, loc="left", fontsize=12, weight="bold"); [a.spines[s].set_visible(False) for s in ("top", "right", "left")]; a.tick_params(length=0)
ax[0].set_yticks([2, 1, 0], ["Present dart\n258 g, two short drills", "Thrown plough\n500 g", "Screw 30 cm deep\nset by the rover first"])
fig.text(.01, .02, "Grey: pull for a 20 kg rover, from a soft 20 degree slope with slowly turning wheels to dug in with locked wheels. Dot: best sum (plough: if it digs as deep as in beach sand). \nBar: likely range (softer soil, plough half as deep, two formulas). "
         "Calculated.\nOnly the 250 g plough in dry sand on Earth (75 N) was ever measured, by its makers. Whether a plough digs in on the Moon is not known.", fontsize=9, color=INK2)
fig.tight_layout(rect=(0, .13, 1, 1)); fig.savefig(I + "/hold.png", dpi=150); plt.close()

# ---- the sequence
def ground(a, sl, x0, x1): a.fill_between([x0, x1], [math.tan(sl) * x0, math.tan(sl) * x1], -3, color="#cfcdc6", lw=0)
def rover(a, x, sl, sink=0.):
    c, s = math.cos(sl), math.sin(sl); T = lambda u, v: (x + u * c - v * s, x * math.tan(sl) + u * s + v * c)
    for u in (-.45, 0, .45): a.add_patch(Circle(T(u, .19 - sink), .19, fc="#52514e", ec=SURF, lw=1, zorder=4))
    a.add_patch(Polygon([T(-.6, .36 - sink), T(.6, .36 - sink), T(.6, .62 - sink), T(-.6, .62 - sink)], fc="#eda100", ec=INK, lw=.8, zorder=5)); a.plot(*zip(T(-.3, .62 - sink), T(-.3, 1.05 - sink)), color=INK, lw=2); return T
def plough(a, x, sl, depth, sc=.5, rot=0., col=BL):
    c, s = math.cos(sl + rot), math.sin(sl + rot); y0 = x * math.tan(sl) - depth; T = lambda u, v: (x + sc * (u * c - v * s), y0 + sc * (u * s + v * c))
    a.plot(*zip(T(-1, .35), T(0, .35)), color=col, lw=2.5, zorder=6); a.plot(*zip(T(0, .35), T(-.1, 0)), color=col, lw=2.5, zorder=6); a.add_patch(Polygon([T(.05, .42), T(-.75, -.12), T(-.68, -.22), T(.12, .3)], fc=col, ec=SURF, lw=.8, zorder=7)); return T(-1, .35)
S = math.radians(16); fig, ax = plt.subplots(1, 5, figsize=(14.5, 3.7))
T5 = ["1  Test the ground", "2  Throw uphill", "3  Pull it in", "4  Wind and drive", "5  Lift it out"]
B5 = ["Wheels slip more than\nplanned. Stop early,\nbefore the hubs are under.", "4 m/s is enough for 10 m on\nthe Moon. No air: it does not\nturn itself like an arrow.", "Slow winch, about 1 m.\nPull rises: it digs. Pull stays\nlow: bring it back, throw again.", "Line low, wheels slow.\nStop at the pull limit.\nCameras watch the slip.", "Above the anchor the line\npulls up. It comes out and\ngoes back into its seat."]
for i, a in enumerate(ax):
    a.set_xlim(-1.2, 4.2); a.set_ylim(-1.1, 3.1); a.set_aspect("equal"); a.axis("off"); ground(a, S, -1.2, 4.2); a.set_title(T5[i], loc="left", fontsize=12, weight="bold")
    tan = math.tan(S)
    if i == 0: T = rover(a, 0, S, .14)
    if i == 1:
        T = rover(a, 0, S, .14); t = np.linspace(0, 1, 40); x0, y0 = T(.6, .5); xx = x0 + (3.3 - x0) * t; yy = y0 + (3.3 * tan + .3 - y0) * t + 3.6 * t * (1 - t); a.plot(xx, yy, color=INK2, lw=1.2, ls=(0, (4, 3))); plough(a, 2.5, S, -(np.interp(2.5, xx, yy) - 2.5 * tan), rot=-.35)
    if i == 2:
        T = rover(a, 0, S, .14); e = plough(a, 3.1, S, .38); a.plot([T(.6, .22)[0], e[0]], [T(.6, .22)[1], e[1]], color=INK, lw=1.3); a.annotate("", (2.35, 2.35 * tan + .55), (3.25, 3.25 * tan + .55), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.4))
    if i == 3:
        T = rover(a, 1.0, S, .02); e = plough(a, 3.1, S, .45); a.plot([T(.6, .22)[0], e[0]], [T(.6, .22)[1], e[1]], color=INK, lw=1.3); a.annotate("", (1.7, 1.7 * tan + 1.35), (.7, .7 * tan + 1.35), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.4))
    if i == 4:
        T = rover(a, 1.9, S, .0); e = plough(a, 3.15, S, .1, rot=-.95); a.plot([T(.6, .3)[0], e[0]], [T(.6, .3)[1], e[1]], color=INK, lw=1.3)
    a.text(-1.2, -1.3, B5[i], va="top", fontsize=9.6, color=INK)
fig.text(.01, .01, "Idea, not built. Sizes not to scale.", fontsize=9, color=INK2); fig.subplots_adjust(.01, .24, .99, .92, .06); fig.savefig(I + "/steps.png", dpi=150); plt.close()

# ---- the small model
fig, a = plt.subplots(figsize=(11.5, 4.1)); a.set_xlim(0, 11.5); a.set_ylim(0, 4.1); a.axis("off")
def box(x, w, d, t, col): a.add_patch(Rectangle((x, 1.9 - d), w, d, fc=col, lw=0)); a.text(x, 3.85, t, fontsize=12.5, weight="bold", va="top")
def pl(x, y, L, dep):
    a.add_patch(Polygon([(x, y - dep * .15), (x - L * .8, y - dep), (x - L * .72, y - dep * 1.06), (x + L * .09, y - dep * .25)], fc=BL, lw=0)); a.plot([x - L * 1.6, x - L * .1], [y + L * .05, y - dep * .3], color=INK, lw=1.4)
box(.3, 4.4, 1.35, "On the Moon", "#b9b8b2"); pl(3.3, 1.9, 1.35, 1.05); box(6.1, 4.4, 1.35, "In a tray on Earth, 6 times smaller", "#cfcdc6"); pl(8.4, 1.9, 1.35 / 6.06, 1.05 / 6.06)
f = full["Moon, usual top soil"]; m = mean(f); dep = h["plough_depth"] * 2 ** (1 / 3.) * 1e3; wd = 80 * 2 ** (1 / 3.); K = 9.81 / 1.62
a.text(.3, 3.4, "plough %.0f g, %.0f mm wide, %.0f mm deep\nholds %.0f N (calculated),\n78 N if the soil below were not firmer" % (500, wd, dep, m), va="top"); a.text(6.1, 3.4, "plough %.1f g, %.0f mm wide, %.0f mm deep\nmust then hold about 2.2 N, 220 g on a kitchen scale" % (500 / K ** 3, wd / K, dep / K), va="top")
a.annotate("", (5.95, 1.2), (4.85, 1.2), arrowprops=dict(arrowstyle="->", color=INK, lw=2)); a.text(5.4, 1.42, "÷ 6", ha="center", fontsize=13, weight="bold")
a.text(.3, .38, "Why it works: soil strength from sticking (cohesion) and from weight stay in the same proportion. Forces grow 37 times, throw speed stays the same.\nOnly true if the dust has the stickiness and density of Moon soil (0.5 kPa, 1.5 g/cm3). Check: a cut wall of this dust should fall only when it is 20 to 30 cm high.", fontsize=9.8, color=INK2, va="top")
fig.savefig(I + "/model.png", dpi=150, bbox_inches="tight"); print(m, 500 / K ** 3, m / K ** 2)
