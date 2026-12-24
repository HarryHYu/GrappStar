"""How long may a driver spin before going back stops working?   python3 tools/spin_back.py FOLDER [--json F] [--picture F]     (folder: tools/fetch_slip.py)

A CASE: going forward at least half of the way was lost for 0.5 s or more, then the driver ordered back.
SPIN: metres the rim ran for nothing, from the first slip (20 % lost) to the order back. With tyres one turn is 1.8 m, with tracks there are no turns.
BACK WORKS: the way won is at least a third of what the rim ran backward, until the driver orders something else, 10 s at most. Rim under 0.5 m: too short to tell.
SAME PLACE: the next case within 30 s belongs to the same place, only its first try is "first". Limits (half, a third, 30 s) were set by hand; --json also tries others.
Data: "FoMo", Norlab, Universite Laval, CC BY 4.0, https://registry.opendata.aws/fomo-norlab/"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real_slip import HZ, load  # noqa: E402

BACK = -.2


def cases(name, q, lose=.5):
    w, v, o, ok = q["wheel"], q["v"], q["order"], q["ok"]
    on = ok & (w > .3)
    lost = 1 - v / np.maximum(w, .3)
    out = []
    for i in range(1, len(o)):
        if not (o[i] < BACK <= o[i - 1]):
            continue
        j = i
        while j > 0 and w[j - 1] < .05 and i - j < 30:                               # the wheels stood before the order
            j -= 1
        a, gap = j, 0
        while a > 1 and gap < 5 and j - a < 300:
            a -= 1
            gap = 0 if on[a] and lost[a] >= .2 else gap + 1
        a += gap
        hard = (on & (lost > lose))[a:j + 1]
        if len(hard) < 5 or np.convolve(hard, np.ones(5), "same").max() < 5 or on[max(0, a - 10):a].mean() <= .3:
            continue
        run = (w[a:j + 1] > 0) & ok[a:j + 1]
        spin = float(np.where(run, np.maximum(w[a:j + 1] - v[a:j + 1], 0), 0).sum() / HZ)
        won = rim = 0.0
        for k in range(i, min(i + 100, len(o))):
            if o[k] > -BACK:
                break
            if w[k] < -.1 and ok[k]:
                won, rim = won + v[k] / HZ, rim - w[k] / HZ
        first = not out or q["t"][i] - out[-1]["at"] > 30
        out.append({"drive": name, "at": round(float(q["t"][i]), 1), "tyres": bool(q["rad"] > .24), "first": bool(first), "seconds": (j - a) / HZ, "spin m": round(spin, 2),
                    "spin turns": round(spin / (2 * math.pi * q["rad"]), 2) if q["rad"] > .24 else None, "won m": round(float(won), 2), "rim back m": round(float(rim), 2)})
    return out


def verdict(c, part=1 / 3):
    return None if c["rim back m"] < .5 else c["won m"] >= part * c["rim back m"]


def at_most(k, n):
    """k failed of n: the highest true share that is not absurd (95 %, Clopper and Pearson, one side)"""
    lo, hi = k / n, 1.0
    for _ in range(50):
        p = (lo + hi) / 2
        s = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1))
        lo, hi = (p, hi) if s > .05 else (lo, p)
    return hi


def how_many(n, mid=1.5, spread=.7, runs=400, seed=1):
    """n tries on purpose, spin 0.1 to 10 turns; truth: half fail at `mid` turns. How exactly do we find mid?   (guess: spread 0.7 = a factor of 2)"""
    r, grid, out = np.random.default_rng(seed), np.linspace(math.log(.05), math.log(20), 60), []
    for _ in range(runs):
        x = np.linspace(math.log(.1), math.log(10), n)
        y = r.random(n) < 1 / (1 + np.exp(-(x - math.log(mid)) / spread))
        best = max((float(np.sum(np.log(np.clip(np.where(y, p, 1 - p), 1e-9, 1)))), g) for g in grid for s in (.3, .7, 1.4) for p in [1 / (1 + np.exp(-(x - g) / s))])
        out.append(math.exp(best[1]))
    return [round(float(z), 1) for z in np.percentile(out, (5, 95))]


def main():
    folder = os.path.join(sys.argv[1], "drives")
    C = []
    Q = {}
    for n in sorted(os.listdir(folder)):
        q = load(os.path.join(folder, n))
        if q is not None and q["order"] is not None:
            Q[n] = q
            C += cases(n, q)
    F = [c for c in C if c["first"]]
    good, bad, short = ([c for c in F if verdict(c) is x] for x in (True, False, None))
    print(len(C), "cases,", len(F), "places. First try back:", len(good), "work,", len(bad), "fail,", len(short), "too short to tell")
    res = {"cases": C, "first try": {"work": len(good), "fail": len(bad), "too short": len(short)}, "by spin": {}}
    for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 99)):
        z = [c for c in good + bad if lo <= c["spin m"] < hi]
        k = sum(verdict(c) is False for c in z)
        res["by spin"][f"{lo} to {hi} m"] = [len(z), k, round(at_most(k, len(z)), 2)]
        print(f"   spin {lo} to {hi} m: {len(z)} places, {k} fail, true share of failures at most {at_most(k, len(z)):.0%}")
    x, y = np.array([c["spin m"] for c in good + bad]), np.array([1] * len(good) + [0] * len(bad))
    if len(bad):
        d = float(np.median(x[y == 0]) - np.median(x[y == 1]))
        r = np.random.default_rng(0)
        p = float(np.mean([abs(np.median(x[z == 0]) - np.median(x[z == 1])) >= abs(d) for z in (r.permutation(y) for _ in range(5000))]))
        res["median spin"] = {"works": float(np.median(x[y == 1])), "fails": float(np.median(x[y == 0])), "by luck": round(p, 2)}
        print("   middle spin where it works / fails:", res["median spin"])
    for t in (True, False):
        z = [c for c in good + bad if c["tyres"] == t]
        print("   ", "tyres" if t else "tracks", len(z), "fail", sum(verdict(c) is False for c in z), "spin up to", max(c["spin m"] for c in good if c["tyres"] == t), "m still worked")
    for c in C:
        if verdict(c) is False:
            print("   FAILED", c)
    res["other limits"] = {}
    for lose in (.35, .5, .7):
        for part in (.25, 1 / 3, .5):
            z = [verdict(c, part) for n, q in Q.items() for c in cases(n, q, lose) if c["first"]]
            res["other limits"][f"{lose} lost, {part:.2f} won"] = [z.count(True), z.count(False)]
    print("   other limits, [work, fail]:", res["other limits"])
    res["tries on purpose, 5 to 95 % of the answers when the truth is 1.5 turns"] = {n: how_many(n) for n in (10, 20, 40, 80, 160)}
    print("  ", res["tries on purpose, 5 to 95 % of the answers when the truth is 1.5 turns"])
    if "--json" in sys.argv:
        json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    if "--picture" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        f, a = plt.subplots(figsize=(9, 4.6))
        for tyres, m, lab in ((True, "o", "tyres"), (False, "s", "tracks")):
            for g, col, w in ((good, "#1d7d3c", "going back worked"), (bad, "#c0392b", "failed"), (short, "#999999", "too short to tell")):
                z = [c for c in g if c["tyres"] == tyres]
                if z:
                    a.scatter([c["spin m"] for c in z], [min(1.1, c["won m"] / max(c["rim back m"], .01)) for c in z], c=col, marker=m, s=60, alpha=.8, edgecolors="k", linewidths=.6, label=f"{lab}, {w} ({len(z)})")
        a.axhline(1 / 3, color="#555", lw=1, ls="--")
        a.set_xscale("log")
        a.set_xticks([.2, .5, 1, 2, 5, 10, 20], ["0.2", "0.5", "1", "2", "5", "10", "20"])
        a.set_xlabel("metres the rim ran for nothing before the driver went back (one turn of a tyre = 1.8 m)", fontsize=11)
        a.set_ylabel("way won back, as a share of\nwhat the wheels ran back", fontsize=11)
        a.set_ylim(0, 1.15)
        a.legend(fontsize=9, loc="upper center", bbox_to_anchor=(.5, 1.27), ncol=3, frameon=False)
        a.spines[["top", "right"]].set_visible(False)
        f.tight_layout()
        f.savefig(sys.argv[sys.argv.index("--picture") + 1], dpi=130)


if __name__ == "__main__":
    main()
