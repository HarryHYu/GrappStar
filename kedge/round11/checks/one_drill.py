"""One drill alone: numbers and picture for ONE_DRILL_ALONE.md from the runs of sim_righting/v37_check/weak_pull/one_drill.mjs (simulated).
   python one_drill.py FOLDER_WITH_RUNS   first makes one_drill.json;   python one_drill.py   only the picture"""
import sys, os, json, glob, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); J = H + "/one_drill.json"; PULL = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15]
if len(sys.argv) > 1:
    D = {}
    for f in sorted(glob.glob(sys.argv[1] + "/odr_*.json")):
        _, soil, k, _ = os.path.basename(f)[:-5].split("_")
        for r in json.load(open(f))["out"][0]["res"]:
            T = np.array(r["tr"]); row = []
            for p in PULL + [20, 30, 40]: i = np.flatnonzero(T[:, 0] >= p); row.append([float(v) for v in T[i[0]][[1, 2, 3, 6, 7]]] if len(i) else None)
            D.setdefault(f"{soil} {k}", []).append(dict(seed=r["seed"], tail_off=round(r["head0"], 1), at=row))
    json.dump(dict(what="simulated. at = for each pull: turn (+ nose toward the L drill), lean (+ L side down), nose up, force on drill L, R. L / R = only that drill holds, half = L holds 40 %, uneven = R holds 70 %", pull_N=PULL + [20, 30, 40], runs=D), open(J, "w"), separators=(",", ":"))
Q = json.load(open(J)); R = Q["runs"]; turn = lambda ks: np.array([[abs(r["at"][i][0]) for i in range(len(PULL))] for k in ks for r in R[k]])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import FancyArrow, Polygon, Circle; from matplotlib.transforms import Affine2D
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11}); INK, SOFT, A, B = "#1a1a1a", "#666666", "#2a78d6", "#eb6834"
f, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw=dict(width_ratios=[1, 1.25]))
def dart(y, ang, left, right, words):
    # from above: nose to the left, rope to the right; the LEFT drill (your left when the nose points at you) is the upper one
    c = np.array([100.4, 23. if left and not right else -23. if right and not left else 0]); t = Affine2D().rotate_deg_around(*c, ang).translate(0, y - (0 if left and right else 0)) + a.transData
    a.add_patch(Polygon([(0, -9), (18, -19), (160, -19), (160, 19), (18, 19), (0, 9)], closed=True, fc="#e8e8e6", ec=INK, lw=1.2, transform=t))
    for s, on in ((23, left), (-23, right)): a.plot([50, 118], [s, s], color=INK if on else "#bdbdbd", lw=4, solid_capstyle="round", transform=t); a.add_patch(Circle((100.4, s), 5, fc=INK if on else "white", ec=INK if on else "#bdbdbd", lw=1.2, transform=t, zorder=5))
    e = Affine2D().rotate_deg_around(*c, ang).transform((160, 0)); a.annotate("", (e[0] + 62, e[1] + y), (e[0], e[1] + y), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6)); a.text(-8, y + 41, words, color=INK, fontsize=10.5)
dart(230, 0, 1, 1, "Both hold: it stays in line"); dart(110, 14, 1, 0, "Only the LEFT one holds: turns anticlockwise"); dart(-10, -14, 0, 1, "Only the RIGHT one holds: turns clockwise")
a.text(-8, -62, "Seen from above, nose to the left, rope pulls to the right. LEFT = your left when the\nnose points at you. Black dot: this drill holds. Turn drawn larger than usual.", color=SOFT, fontsize=9, va="top"); a.set_xlim(-12, 260); a.set_ylim(-95, 285); a.set_aspect("equal"); a.axis("off")
for ks, col, w in ((["loam L", "loam R"], B, "one drill alone, 48 landings"), (["loam both"], A, "both drills hold, 24 landings")):
    t = turn(ks); b.fill_between(PULL, t.min(0), t.max(0), color=col, alpha=.18, lw=0); b.plot(PULL, np.median(t, 0), color=col, lw=2, label=w)
b.axhline(2, color=INK, lw=1, ls=(0, (4, 3))); b.text(1.1, 2.25, "limit 2°", color=INK, fontsize=10); b.text(15.2, float(np.median(turn(["loam L", "loam R"]), 0)[-1]), "one alone", color=INK, va="center"); b.text(15.2, .75, "both", color=INK, va="center")
b.set_xlim(1, 17.6); b.set_ylim(0, None); b.set_xticks([1, 5, 10, 15]); b.set_xlabel("rope pull in N", color=SOFT); b.set_title("How far the dart turns when the rope starts to pull (degrees, simulated, loam)", loc="left", fontsize=11, color=INK); b.grid(axis="y", color="#e6e6e3", lw=.8); b.set_axisbelow(True); [b.spines[s].set_visible(False) for s in ("top", "right", "left")]; b.tick_params(length=0, colors=SOFT)
b.legend(frameon=False, loc="upper left", fontsize=10); b.text(1, -0.2, "Line: middle value. Band: smallest to largest.", transform=b.get_xaxis_transform(), color=SOFT, fontsize=9)
plt.tight_layout(); plt.savefig(H + "/one_drill.png", dpi=130); print("ok")
