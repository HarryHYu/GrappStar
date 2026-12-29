#!/usr/bin/env python3
"""Numbers of REPAIRS.md, counted again.      python3 check4.py FOMO ARTEMIS  -> check4.json"""
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import study as S  # noqa: E402
import study2 as T  # noqa: E402
import check3b as B  # noqa: E402


def cp(k, n):
    """exact 95 % range of a share"""
    cdf = lambda x, p: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(x + 1))
    def solve(x, t):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if cdf(x, m) > t else (lo, m)
        return lo
    return [round(100 * (solve(k - 1, .975) if k else 0)), round(100 * (solve(k, .025) if k < n else 1))]


def main(fomo, artemis):
    F = S.prepare(S.fomo(fomo))
    A, radius, left = S.artemis(artemis)
    A = S.prepare(A)
    pulls = [d for d in A if d["name"].startswith("tensile")]
    runs = {d["name"]: d for d in F + pulls}
    R1 = json.load(open(os.path.join(HERE, "..", "numbers.json")))
    R = {"artemis_left": left, "cp_5_of_12": cp(5, 12)}
    b = np.array([x["from_05"] for k in ("tune", "count", "artemis") for x in R1["margins"][k]])
    rng = np.random.default_rng(1)
    R["median_range"] = [float(np.percentile([np.median(rng.choice(b, 12)) for _ in range(20000)], q)) for q in (2.5, 97.5)]
    V = {n: B.speed_around(fomo, artemis, n) for n in runs}
    real = {}
    for n, d in runs.items():
        lost = 1 - V[n] / np.maximum(np.convolve(d["wheel"], np.ones(5) / 5, "same"), .03)
        for s in d["events"]:
            near = [i for i in range(max(0, s - 30), min(len(lost), s + 6)) if lost[i] >= .85]
            i = max([k for k in near if k <= s] or near[:1])
            while i > 0 and lost[i - 1] >= .85:
                i -= 1
            real[n, s] = i
    R["limit"] = {}
    for L in (.3, .4, .5, .7):
        hit = real1 = 0
        beside = {"tune": [0, 0.0], "count": [0, 0.0]}
        for n, d in runs.items():
            on = S.calls(d, "half", {"L": L})
            for s in d["events"]:
                hit += any(s - 100 <= i <= s - 10 for i in on)
                first = next((i for i in on if s - 100 <= i <= s + 50), None)
                if first is None:                                  # on since before the 10 s: C2
                    older = [i for i in on if s - 300 <= i < s - 100]
                    first = older[-1] if older else None
                real1 += first is not None and real[n, s] - first >= 10
            if not n.startswith("tensile"):
                k = "tune" if S.RS.tuned(n) else "count"
                beside[k][0] += sum(1 for i in on if not any(s - 100 <= i <= s + 50 for s in d["events"]))
                beside[k][1] += d["going"].sum() / 600
        R["limit"][str(L)] = dict(in_time=int(hit), real=int(real1), tune=round(10 * beside["tune"][0] / beside["tune"][1], 1), count=round(10 * beside["count"][0] / beside["count"][1], 1))
    # what came in the 5 s after a call beside the events (first of these that happens)
    fate = dict(stopped_or_back=0, came_along=0, went_on_slipping=0, beside_uncounted_stop=0)
    for n, d in runs.items():
        if n.startswith("tensile"):
            continue
        for i in S.calls(d, "half", {"L": .5}):
            if any(s - 100 <= i <= s + 50 for s in d["events"]):
                continue
            lost, going = d["lost"][i:i + 50], d["going"][i:i + 50]
            if any(np.all(lost[k:k + 5] >= .85) for k in range(len(lost) - 4)):
                fate["beside_uncounted_stop"] += 1
            elif not np.all(going):
                fate["stopped_or_back"] += 1
            elif any(np.all(lost[k:k + 10] < .2) for k in range(len(lost) - 9)):
                fate["came_along"] += 1
            else:
                fate["went_on_slipping"] += 1
    R["fate"] = fate
    # A1: larger wheel radius
    a1 = next(d for d in pulls if d["events"])
    R["a1"] = dict(events_by_radius={}, lost_before=None)
    s = a1["events"][0]
    g, k = a1["lost"], s                        # the best 2 s of "came along" before the event
    R["a1"]["lost_before"] = round(float(min(np.max(g[i:i + 20]) for i in range(0, s - 20) if np.all(np.isfinite(g[i:i + 20])))), 3)
    for r in (.138, .140, .142, .144, .145, .146, .148, .150):
        d = S.signals(a1["name"], a1["wheel"] * r / radius, (1 - a1["lost"]) * S.last_second(a1["wheel"] * .1), a1["cur"], np.r_[np.zeros(10, bool), np.ones(len(a1["lost"]) - 10, bool)])
        R["a1"]["events_by_radius"][str(r)] = len(S.events(d))
    R["shift_s"] = {n: S.RS.load(os.path.join(fomo, "drives", n))["shift"] for n, d in runs.items() if d["events"] and not n.startswith("tensile")}
    R["pull_loss"] = []
    for d in pulls:
        if d["events"]:
            continue
        lost = d["lost"]
        best = min((np.nanmax(lost[i:i + 20]) for i in range(len(lost) - 20) if np.all(np.isfinite(lost[i:i + 20]))), default=None)
        R["pull_loss"].append(None if best is None else round(float(best), 2))
    half = json.load(open(os.path.join(HERE, "..", "..", "..", "..", "..", "jetson_smart", "results", "real_slip.json")))
    R["older"] = half["all: half of the way lost, alone"]["all"]
    # look back 0.3 s, counted from the moment found with the speed around it
    import curve as C
    hit = n_call = 0
    for n, d in runs.items():
        on = S.calls(C.look(d, C.positions(fomo, artemis, n), 3), "half", {"L": .5})
        for s in d["events"]:
            first = next((i for i in on if s - 100 <= i <= s + 50), None)
            n_call += first is not None
            hit += first is not None and real[n, s] - first >= 10
    R["look03_real"] = [int(hit), int(n_call)]
    t3, s3 = next((d, d["events"][0]) for n, d in runs.items() if n == "magenta_2025-01-10-11-05")
    R["t3_under_half_after_s"] = next((i - s3) / 10 for i in range(s3, len(t3["lost"])) if t3["lost"][i] < .5)
    # Figure 2: T9 in place of the middle case
    d = runs["yellow_2024-11-28-09-44"]
    s = d["events"][-1]
    u = d["usual"][s - 100] if np.isfinite(d["usual"][s - 100]) else np.nanmedian(d["cur"][s - 100:s])
    f = lambda x: [None if not np.isfinite(v) else round(float(v), 3) for v in x[s - 100:s + 30]]
    R["trace_T9"] = dict(stop=s, lost=f(d["lost"]), wheel=f(d["wheel"]), current=f(d["cur"] / u))
    json.dump(R, open(os.path.join(HERE, "check4.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in R.items() if k not in ("trace_T9", "shift_s")}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
