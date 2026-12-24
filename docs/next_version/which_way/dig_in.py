"""Does it dig in?  The strict sum weighed with the measured plough, what it does to 58 / 32 / 10, honest coins for the small scoop, and the picture.   python dig_in.py > dig_in.txt   (half a minute; needs ../scoop_checked/bite.json)"""
import json, os, sys; import numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from one_rule import rule, line; from scoop_ship import A
B = json.load(open(H + "/../scoop_checked/bite.json")); K = np.array([1., .7, .5, .35, .25, .15]); lg = np.log(K)[::-1]
f = lambda nm, k: np.interp(np.log(k), lg, np.array(B[nm])[::-1]) / 100
rng = np.random.default_rng(5); n = 200000; k = np.exp(rng.uniform(np.log(.2), 0, n)); e = rng.integers(0, 4, n); E = (.5, 1., 1.5, 2.)
p = np.choose(e, [f(f"plough {x}", k) for x in E]); L, M = [x.rsplit(" ", 1)[0] for x in list(B)[4:8:2]]
W = {"before": np.ones(n), "after, if the 20 pulls count as ONE sand": 1 - p, "after, if they count as 20 sands": (1 - p)**20}
if __name__ == "__main__":
    print("How much of the hardness does an edge meet? Before: 0.2 to 1, all equally likely (log). The plough's edge: 0.5, 1, 1.5 or 2 mm, equally likely (nobody told us)"); R = {}
    for nm, w in W.items():
        w = w / w.sum(); R[nm] = {q: float((w * f(q, k)).sum()) for q in (f"{L} 0.3", f"{L} 0.5", f"{M} 0.3", f"{M} 0.5")}; print(f"  {nm:42s} share, mean {float((w*k).sum()):.2f} | slides, of 100: " + ", ".join(f"{q} mm: {100*v:.0f}" for q, v in R[nm].items()))
    print("\n3 kg rover, of 100 places: screw / thrown / laid out / none")
    for nm, s in (("as it is, slides in 15", .15), ("slides in 0", 0.), ("slides in 5", .05), ("slides in 30", .3), ("slides in 50", .5), ("slides in 75 (strict sum, edge as printed)", .75)): y = rule(3, skate=s)[0]; print(f"  {nm:44s}{line(y)}  scoop {y[1]+y[2]:.0f}")
    print("\nSMALL SCOOP (its first print left the plan): 0.25 against 0.8125, so 3.25 times smaller"); s = .8125 / .25; a = 1e4 * A["140 g"] / s**2
    print(f"  weighs 5.3 g printed. A true copy of the 141 g one would weigh {141/s**3:.1f} g, of the 104 g one (at 0.70, {.7/.25:.1f} times) {104/(.7/.25)**3:.1f} g | blade {a:.1f} cm2: {5.31/a:.2f} g/cm2, the big one 1.14: to reach that {1.14*a - 5.31:.1f} g more | an edge of 0.5 mm here is like {.5*s:.1f} mm on the big one")
    from math import comb; T = lambda q, m, n=10: sum(comb(n, i) * q**i * (1 - q)**(n - i) for i in range(m, n + 1)); print("\nTEST, 8 of 10: passes with true rate 50 / 70 / 85 / 95 %:", [round(100 * T(q, 8)) for q in (.5, .7, .85, .95)])
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.rcParams.update({"font.size": 10, "font.family": ["Liberation Sans", "DejaVu Sans"]})
    fig, ax = plt.subplots(figsize=(7.2, 4.1)); Y, N, O = "#1f7a4d", "#b0531f", "#1f5fa8"
    ax.scatter([2.2], [22], s=90, color=Y, zorder=3); ax.annotate("thrown plough, 250 g:\nwent under in 20 of 20", (2.2, 22), xytext=(-58, -40), textcoords="offset points"); ax.plot([5.4, 5.4], [11, 31], color=Y, lw=3, zorder=2, solid_capstyle="round"); ax.scatter([5.4], [24], s=90, color=Y, zorder=3); ax.annotate("ship's anchor, model, 350 g:\ndug in, loose to dense sand.\nIts blade opens by itself", (5.4, 24), xytext=(11, -14), textcoords="offset points")
    ax.scatter([33], [45], s=90, color=Y, zorder=3); ax.annotate("steel spike, 700 g,\n12 mm thick:\ndug in, dry and moist", (33, 45), xytext=(-122, -8), textcoords="offset points"); ax.scatter([2.9], [63], s=90, marker="X", color=N, zorder=3); ax.annotate("box with a curved bulldozer blade, over 600 g\n(angle not given): stays on top, on purpose.\nPushes a heap, holds 10 to 11 N on flat sand", (2.9, 63), xytext=(11, -12), textcoords="offset points")
    ax.scatter([1.13, 1.14], [28, 28], s=100, marker="D", facecolor="white", edgecolor=O, lw=2.2, zorder=3); ax.annotate("OUR SCOOPS\n104 g and 140 g:\nnobody knows", (1.13, 28), xytext=(-20, 15), textcoords="offset points", color=O, fontweight="bold"); ax.scatter([5.31 / a], [28], s=60, marker="D", facecolor="white", edgecolor=O, lw=1.6, zorder=3); ax.annotate("small scoop\nfor the tray", (5.31 / a, 28), xytext=(-14, -34), textcoords="offset points", color=O)
    ax.set_xscale("log"); ax.set_xlim(.3, 60); ax.set_ylim(0, 75); ax.set_xticks([.5, 1, 2, 5, 10, 20, 50], ["0.5", "1", "2", "5", "10", "20", "50"]); ax.minorticks_off(); ax.set_xlabel("weight for each cm² of blade, grams"); ax.set_ylabel("angle of the blade, degrees"); [ax.spines[q].set_visible(False) for q in ("top", "right")]; ax.scatter([], [], s=70, color=Y, label="dug in (measured)"); ax.scatter([], [], s=70, marker="X", color=N, label="stayed on top (measured)"); ax.legend(frameon=False, loc="upper left", fontsize=9.5); fig.tight_layout(); fig.savefig(H + "/dig_in.png", dpi=190)
