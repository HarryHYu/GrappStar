"""Sums and picture for GENTLE_PULL.md: how steady is the pull on the dart while it drills?   python3 tools/gentle_pull.py

CALCULATED from GUESSED ranges, drawn at random 400 times for each way. The dart: slides on its belly at 1 to 2 N until the points bite (after 1 to 6 s),
then the screws draw it 1 to 11 cm TOWARD the rover in 10 to 60 s. Rope 1 mm Dyneema."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W_ROPE = .0007 * 9.81        # N per metre (docs/rover/sums/model.py)
DT = .05


def rope_facts():
    out = {}
    for L in (1.7, 3.5, 4.8):
        out[L] = {"sag at 2.5 N, mm": round(1000 * W_ROPE * L * L / 8 / 2.5, 1), "line that lets 2.5 N fall to 1 N, by sag, mm": round(1000 * W_ROPE ** 2 * L ** 3 / 24 * (1 / 1 - 1 / 6.25), 3)}
    return out


def world(r):
    sign = 1 if r.random() < .9 else -1                               # one in ten: it goes the other way (nobody has seen it)
    return dict(T=r.uniform(10, 60), way=sign * r.uniform(.01, .11 if sign > 0 else .03), slide=r.uniform(1, 2), bite=r.uniform(1, 6), grow=r.uniform(.3, 2),
                k=r.uniform(500, 4700) * 3.5 / r.uniform(1.5, 5), grass=r.uniform(0, .5), mu=r.uniform(.10, .25), loose_err=r.uniform(-.3, .3))


def run(way, w, r):
    """pull at the dart over time"""
    n = int(w["T"] / DT)
    out, x, away = np.zeros(n), 0.0, 0.0                              # x: dart toward the rover, m
    wound, over, done, last, prev = 0.0, 0, False, 0.0, 0.0
    start = r.uniform(0, .25)                                         # line still loose when the slow part begins
    band = r.uniform(15, 60)
    f90 = math.exp(w["mu"] * math.pi / 2)
    man = 0.0
    for i in range(n):
        t = i * DT
        grip = w["slide"] + max(0, t - w["bite"]) * w["grow"]
        grip = min(grip, 12)
        xs = w["way"] * max(0, t - w["bite"]) / max(1, w["T"] - w["bite"]) if t > w["bite"] else 0
        dx = max(0, xs - prev) if w["way"] > 0 else min(0, xs - prev)
        prev = xs
        x += dx
        if way in ("winch", "band"):
            if not done and t - last >= .8 and wound < start + .15 + 1e-9:
                last = t
                wound += .010
            k = w["k"] if way == "winch" else 1 / (1 / w["k"] + 1 / band)
            s = wound - start - x
            if way == "band" and s > .20:                             # the rubber is bridged by a loop of rope, 20 cm longer
                p = k * .20 + w["k"] * (s - .20)
            else:
                p = max(0, k * s)
            if p > grip:                                              # more than the ground gives: the dart slides
                x += min((p - grip) / k, .02)
                p = grip
            if i % 16 == 0 and not done:                              # the base: two looks over 2.5 N or one over 5 N, felt badly
                felt = p + r.normal(0, .8)
                over = over + 1 if felt > 2.5 else 0
                done = over >= 2 or felt > 5
        elif way == "rover":                                          # a person moves the rover back in jerks of 1 to 3 cm
            if t - last > 3:
                last = t
                if man - x < .001:
                    man += r.uniform(.01, .03)
            p = max(0, w["k"] * (man - x))
            if p > grip:
                x += (p - grip) / w["k"]
                p = grip
        else:                                                         # sack over a round bar: 100 g, after 8 s 300 g; "at once": 300 g from the start
            pull = (.1 if way == "sack" and t < 8 else .3) * 9.81
            toward = max(0, pull / f90 - w["grass"])
            p = toward if dx >= 0 else pull * f90 + w["grass"]
            if x > .25:
                p = 0                                                 # the sack lies on the ground
            elif p > grip:
                x += .10 * DT
                p = grip
        out[i] = max(0, p)
    return out


def sketch(ax):
    """the sack, seen from the side; lengths along the ground are not to scale"""
    ink, rope = "#191919", "#257de0"
    ax.set_xlim(0, 100)
    ax.set_ylim(-9, 66)
    ax.axis("off")
    ax.plot([0, 100], [0, 0], color="#8a8a8a", lw=2)
    ax.add_patch(__import__("matplotlib").patches.Rectangle((4, 8), 16, 7, color="#c9c9c9"))
    for x in (7, 17):
        ax.add_patch(__import__("matplotlib").patches.Ellipse((x, 5), 5, 10, color="#666666"))
    ax.plot([7, 21], [22, 52], color="#8a8a8a", lw=7, solid_capstyle="round")
    ax.text(3, 58, "rover, launcher empty", fontsize=10, color=ink)
    t = np.linspace(0, 1, 60)
    ax.plot(22 + 14 * t, 52 * (1 - t) ** 2 * 1.0 + 2 * t * (1 - t) * -22 + 22 * t ** 2, color=rope, lw=2)
    ax.text(25, 41, "loose rope", fontsize=10, color=ink)
    ax.add_patch(__import__("matplotlib").patches.Rectangle((38, 43), 13, 3, color="#c9c9c9"))
    for x in (39, 50):
        ax.plot([x, x], [0, 43], color="#8a8a8a", lw=4)
    ax.add_patch(__import__("matplotlib").patches.Ellipse((41, 49), 4, 6, color="#666666"))
    ax.text(45, 55, "round glass jar, taped to a stool", fontsize=10, color=ink)
    ax.plot([36, 36, 37.2, 39, 41.5], [27, 43, 49, 52, 52.6], color=rope, lw=2)
    ax.add_patch(__import__("matplotlib").patches.Ellipse((36, 25), 5, 9, color="#eb6834"))
    ax.text(39.8, 24, "sack of sand", fontsize=10, color=ink)
    ax.annotate("", (37, 0), (37, 20), arrowprops=dict(arrowstyle="<->", color="#666666", lw=1))
    ax.text(39.8, 8, "25 cm of fall", fontsize=10, color=ink)
    ax.plot([41.5, 88], [52.6, 3], color=rope, lw=2)
    ax.plot([88, 97], [3, 3], color="#eb6834", lw=8, solid_capstyle="round")
    ax.plot([94, 91.5], [2, -5], color="#eb6834", lw=3)
    ax.text(86, 9, "dart, drilling", fontsize=10, color=ink)
    ax.annotate("", (80, -5), (89, -5), arrowprops=dict(arrowstyle="->", color="#666666", lw=1.5))
    ax.text(58, -6.5, "it comes 1 to 11 cm closer", fontsize=10, color=ink)


def main():
    names = {"sack": "1  Sack over a round bar: 100 g, after 8 s 300 g", "band": "2  Winch with a rubber band in the rope", "winch": "3  Winch alone, as today",
             "rover": "4  Rover moves back, 1 to 3 cm at a time"}
    res, curves = {"rope": rope_facts()}, {}
    for k in list(names) + ["sack at once"]:
        C, S = [], []
        for s in range(400):
            r = np.random.default_rng(s)
            w = world(r)
            p = run(k, w, r)
            j = int(w["bite"] / DT)
            q = p[j:]                                                 # from the moment the points bite
            S.append((np.mean((q >= 1.5) & (q <= 3.5)), np.mean(q < .5), np.mean(q > 5), q.max()))
            C.append(np.interp(np.linspace(0, 1, 200), np.linspace(0, 1, len(p)), p))
        S = np.array(S)
        res[k] = {"share of drilling time with 1.5 to 3.5 N, %": [round(100 * v) for v in np.percentile(S[:, 0], (10, 50, 90))],
                  "average share, %": round(100 * S[:, 0].mean()), "loose (under 0.5 N), average %": round(100 * S[:, 1].mean()),
                  "runs with a jerk over 5 N, %": round(100 * float(np.mean(S[:, 3] > 5)))}
        curves[k] = np.array(C)
    print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(HERE, "..", "results", "gentle_pull.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(11, 10), dpi=170)
    gs = fig.add_gridspec(3, 2, height_ratios=[1.05, 1, 1])
    sketch(fig.add_subplot(gs[0, :]))
    first = fig.add_subplot(gs[1, 0])
    axs = np.array([[first, fig.add_subplot(gs[1, 1], sharey=first)], [fig.add_subplot(gs[2, 0], sharey=first), fig.add_subplot(gs[2, 1], sharey=first)]])
    demo = dict(T=30, way=.07, slide=1.4, bite=3, grow=1, k=1500, grass=.2, mu=.17, loose_err=0)
    for ax, (k, name) in zip(axs.ravel(), names.items()):
        ax.axhspan(2, 3, color="#e6e6e6", lw=0)
        p = run(k, demo, np.random.default_rng(4))
        ax.plot(np.arange(len(p)) * DT, p, color="#257de0", lw=2)
        ax.set_title(f"{name}\n     right pull for {res[k]['average share, %']} % of the time", loc="left", fontsize=11, color="#191919")
        ax.set_ylim(0, 8)
        ax.set_xlim(0, 30)
        ax.grid(axis="y", color="#e6e6e6", lw=.7)
        ax.tick_params(length=0, colors="#666666")
        for s in ax.spines.values():
            s.set_visible(False)
    axs[0, 0].text(.4, 3.12, "wanted: 2 to 3 N", fontsize=9.5, color="#666666")
    for ax in axs[1]:
        ax.set_xlabel("seconds since the arms begin to swing", color="#666666")
    for ax in axs[:, 0]:
        ax.set_ylabel("pull on the dart, N", color="#666666")
    fig.suptitle("A gentle pull while the dart drills. Curves: one simulated drilling, the dart comes 7 cm toward the rover", x=.01, ha="left", fontsize=13)
    fig.text(.01, .012, "Calculated from guesses, nothing measured. The percentages: average of 400 simulated drillings of 10 to 60 s, counting 1.5 to 3.5 N as right.", fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, .035, 1, .97))
    fig.savefig(os.path.join(HERE, "..", "pictures", "5_gentle_pull.png"))


if __name__ == "__main__":
    sys.exit(main())
