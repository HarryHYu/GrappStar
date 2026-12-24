"""When should the rover set its anchor? 100 random courses, four habits.   python3 -m smart_rover.sim.evening [--json F] [--picture F]

Measured on real photos: how often the picture sees a change. Calculated by others in this project, never tested: how much slipping rim is left
(point_of_no_return), how often the small screw holds (set_before/machine). EVERYTHING ELSE IS GUESSED and stands in the class Guess."""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, replace

import numpy as np

HABITS = (("never", "Never set"), ("always", "Always, every 4 m"), ("probe", "Picture, then probe"), ("person", "Person, one button"))


@dataclass
class Guess:
    course_m: float = 20.0
    patches: float = 3.0                 # soft patches on a course, on average
    traps: float = .4                    # share of them in which the wheels dig in; the others only slip
    looks: tuple = (1 / 3, 1 / 3, 1 / 3)     # share: bare in green, another ground without green, looks the same
    seen: tuple = (91 / 106, 5 / 16, 13 / 287)     # the picture sees it: counted on real photos (results/change_photos.json)
    false_per_m: float = .2              # 17 alarms in 84 m of real drives
    person_sees: tuple = (.95, .6, .05)
    person_awake: float = .85
    person_false_per_m: float = .05
    holds: float = .23                   # 3 kg rover, settled soil, corrected sums of set_before/machine/holds.txt: in 23 of 100 soils
    line_m: float = 4.0
    set_s: float = 40.0
    probe_s: float = 10.0
    probe_m: float = .15
    limit: float = .20                   # slip on the probe from which on it sets the screw: 3 of 15 cm
    stop_at_m: float = .04               # it stops as soon as 3 cm are missing, 1 cm more until the wheels stand
    detour_s: float = 30.0
    wind_s: float = 60.0
    rescue_s: float = 300.0              # a person walks there and frees it


WHEEL = {"smooth": (.36, 1.0, .186, .20), "ribbed": (.05, 1.03, .049, .05)}        # rim left (middle, spread), rim used until the wheels stop, speed


def course(seed, g: Guess):
    r = np.random.default_rng(seed)
    out, x = [], 1.0
    for _ in range(int(r.poisson(g.patches))):
        x += float(r.exponential(g.course_m / (g.patches + 1)))
        n = float(r.uniform(.5, 2.5))
        if x + n > g.course_m:
            break
        trap = bool(r.random() < g.traps)
        out.append({"at": x, "long": n, "trap": trap, "look": int(r.choice(3, p=g.looks)), "slip": float(r.uniform(.25, .9) if trap else r.uniform(.0, .35))})
        x += n
    return out


def evening(patches, habit, wheel, r, g: Guess):
    """(times stuck, seconds lost, screws set)"""
    mid, sd, used, _ = WHEEL[wheel]
    stuck = lost = sets = 0
    anchor = None                                                # where the last screw stands, and whether it holds
    soil = bool(r.random() < g.holds)                            # the same soil all evening: another screw is no new chance
    soft = lambda x: any(p["at"] <= x <= p["at"] + p["long"] for p in patches)             # noqa: E731

    def put(x):
        nonlocal lost, sets, anchor
        lost, sets = lost + g.set_s, sets + 1
        anchor = (x, soil and not soft(x))

    if habit == "probe":
        lost += g.probe_s * r.poisson(g.false_per_m * g.course_m)
    if habit == "person":
        for _ in range(r.poisson(g.person_false_per_m * g.course_m)):
            lost, sets = lost + g.set_s, sets + 1
    grid = 0.0
    for p in patches:
        if habit == "always":
            while grid < p["at"]:
                put(grid)
                grid += g.line_m
        left = mid * math.exp(sd * r.normal())                   # rim that may slip here before there is no way back
        if habit == "person" and r.random() < g.person_sees[p["look"]] * g.person_awake:
            put(p["at"] - .4)
        if habit == "probe" and r.random() < g.seen[p["look"]]:
            lost += g.probe_s
            if min(p["slip"] * g.probe_m, g.stop_at_m) > 2 * left:                 # only the front wheels are in: twice as much is left
                stuck, lost = stuck + 1, lost + g.rescue_s
                continue
            if p["slip"] + r.normal(0, .04) > g.limit:
                put(p["at"] - .4)
        if not p["trap"]:
            continue
        if used < left:                                          # the early warning, wheels off, back out
            lost += g.detour_s
        elif anchor and anchor[1] and p["at"] - anchor[0] < g.line_m:
            lost += g.wind_s + g.detour_s
        else:
            stuck, lost = stuck + 1, lost + g.rescue_s
    if habit == "always":
        while grid < g.course_m:
            put(grid)
            grid += g.line_m
    return stuck, lost, sets


def play(g=Guess(), courses=100, again=20, first=0):
    out = {}
    for wheel in WHEEL:
        for h, _ in HABITS:
            R = np.array([[evening(course(first + i, g), h, wheel, np.random.default_rng([first, i, k]), g) for i in range(courses)] for k in range(again)], float)
            e = (R[:, :, 0] > 0).sum(1) * 100 / courses          # evenings out of 100 with at least one real "stuck"
            out[f"{wheel}, {h}"] = {"evenings of 100 with a rescue": round(float(e.mean()), 1), "from": float(np.percentile(e, 5)), "to": float(np.percentile(e, 95)),
                                    "minutes lost, average": round(float(R[:, :, 1].mean() / 60), 1), "minutes without rescues": round(float((R[:, :, 1] - 300 * R[:, :, 0]).mean() / 60), 1),
                                    "screws set": round(float(R[:, :, 2].mean()), 1)}
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--json")
    p.add_argument("--picture")
    a = p.parse_args()
    T = {"as guessed": play()}
    for name, kw in (("all patches look the same", {"looks": (0, 0, 1)}), ("all patches are bare in green", {"looks": (1, 0, 0)}), ("the screw always holds", {"holds": 1.0}), ("damp sand", {"holds": .94}), ("dug bed", {"holds": .56}),
                     ("twice as many traps", {"traps": .8}), ("the probe always runs its full 15 cm", {"stop_at_m": 9.}), ("probe limit 10 % slip", {"limit": .10}), ("probe limit 40 % slip", {"limit": .40})):
        T[name] = play(replace(Guess(), **kw), again=8)
    for n, t in T.items():
        print(n)
        for k, v in t.items():
            print("  ", k, list(v.values()))
    if a.json:
        json.dump(T, open(a.json, "w"), indent=1)
    if a.picture:
        picture(T["as guessed"], a.picture)


def picture(t, f):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.9), dpi=170, sharey=True, sharex=True)
    for ax, w in zip(axs, WHEEL):
        for h, name in HABITS:
            v = t[f"{w}, {h}"]
            x, y = v["minutes lost, average"], v["evenings of 100 with a rescue"]
            ax.plot([x, x], [v["from"], v["to"]], color="#9c9c9c", lw=1.5, zorder=1)
            ax.plot(x, y, "o", ms=11, color="#257de0", mec="white", mew=2, zorder=2)
            dx, dy, ha = {"never": (-10, 0, "right"), "always": (10, 0, "left"), "probe": (0, 14, "center"), "person": (0, -14, "center")}[h]
            end = {"probe": v["to"], "person": v["from"]}.get(h, y)            # above or below its own grey line
            ax.annotate(name, (x, end), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=10.5, color="#191919")
        ax.set_title(f"{w.capitalize()} wheels, {WHEEL[w][3]:g} m/s", loc="left", fontsize=12, color="#191919")
        ax.set_xlabel("minutes lost in an evening, rescues included", color="#666666")
        ax.grid(color="#e6e6e6", lw=.7)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors="#666666")
        for s in ax.spines.values():
            s.set_visible(False)
    axs[0].set_xlim(0, 7.8)
    axs[0].set_ylim(0, 60)
    axs[0].set_ylabel("evenings of 100 in which a\nperson had to rescue the rover", color="#666666")
    fig.suptitle("Lower left is best. 100 simulated courses of 20 m, played 20 times", x=.01, ha="left", fontsize=13)
    fig.text(.01, .012, "Mostly guesses, nothing measured on a rover. Grey line: 90 % of the 20 rounds. The early warning works in all four.", fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, .035, 1, .97))
    fig.savefig(f)


if __name__ == "__main__":
    main()
