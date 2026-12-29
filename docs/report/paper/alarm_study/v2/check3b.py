#!/usr/bin/env python3
"""A reader's points 2, 3 and 5: each event looked at with the speed around each moment (not usable by an alarm).
    python3 check3b.py FOMO ARTEMIS      -> check3b.json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import study as S  # noqa: E402
import study2 as T  # noqa: E402
import curve as C  # noqa: E402


def speed_around(fomo, artemis, name):
    """ground speed from 0.25 s before to 0.25 s after each 10 Hz sample, m/s"""
    if name.startswith("tensile"):
        exp, n = name.split("/")
        f = os.path.join(artemis, exp, "artemis", n)
        _, tw = S.table(os.path.join(f, "bogie_dispatcher.motion_status.csv"))
        P, ts = S.table(os.path.join(f, "gnss.solution.csv"))
        lat, lon = np.array([float(r["latitude"]) for r in P]), np.array([float(r["longitude"]) for r in P])
        xy = np.c_[(lat - lat[0]) * 111320, (lon - lon[0]) * 111320 * np.cos(np.radians(lat[0]))]
        t = np.arange(max(tw[0], ts[0]), min(tw[-1], ts[-1]), .1)
        g = ts
    else:
        d = os.path.join(fomo, "drives", name)
        q = S.RS.load(d)
        G = np.loadtxt(os.path.join(d, "gt.txt"))[:, :4]
        t, g, xy = q["abs0"] + q["t"] + q["shift"], G[:, 0], G[:, 1:4]
    at = lambda tt: np.stack([np.interp(tt, g, xy[:, i]) for i in range(xy.shape[1])], 1)
    return np.linalg.norm(at(t + .25) - at(t - .25), axis=1) / .5


def main(fomo, artemis):
    runs = {d["name"]: d for d in T.load(fomo, artemis)}
    R1 = json.load(open(os.path.join(HERE, "..", "numbers.json")))
    V = {n: speed_around(fomo, artemis, n) for n in runs}
    marks = []
    for key, m in (("tune", "T"), ("count", "C"), ("artemis", "A")):
        marks += [(f"{m}{i + 1}", x["run"], e["stop"]) for i, (x, e) in enumerate(zip(R1["margins"][key], R1["rules"]["Half lost, 50 % as it stands"][key]["each"]))]
    R = {"events": []}
    for mark, name, s in marks:
        d, v = runs[name], V[name]
        w = np.convolve(d["wheel"], np.ones(5) / 5, "same")
        lost = 1 - v / np.maximum(w, .03)
        near = [i for i in range(max(0, s - 30), min(len(v), s + 6)) if lost[i] >= .85]
        real = None
        if near:                                                  # the start of the last stretch of 85 % lost at or before our moment
            i = max([k for k in near if k <= s] or near[:1])
            while i > 0 and lost[i - 1] >= .85:
                i -= 1
            real = i
        on = [i for i in S.calls(d, "half", {"L": .5}) if s - 300 <= i <= s + 50]
        first = next((i for i in on if i >= s - 100), on[-1] if on else None)
        lo, hi = max(0, s - 30), min(len(v), s + 50)
        slow, best = 0, 0
        for i in range(lo, hi):
            slow = slow + 1 if v[i] < .1 and d["going"][i] else 0
            best = max(best, slow)
        j = s
        while j < len(v) and d["going"][j]:
            j += 1
        R["events"].append(dict(mark=mark, stop=s, real=real, clock_late=None if real is None else (s - real) / 10,
                                lead=None if real is None or first is None else round((real - int(first)) / 10, 1), slowest=round(float(v[lo:hi].min()), 2),
                                under_01_s=best / 10, way_after_m=round(float(np.sum(v[s:j]) * .1), 1), wheels_on_s=(j - s) / 10))
    # the calls away from events: what came right after them
    n = dict(all=0, driver_stopped=0, nearly_stood=0, neither=0)
    for name, d in runs.items():
        v = V[name]
        w = np.convolve(d["wheel"], np.ones(5) / 5, "same")
        for i in S.calls(d, "half", {"L": .5}):
            if any(s - 100 <= i <= s + 50 for s in d["events"]):
                continue
            n["all"] += 1
            stand = (v[i:i + 30] < .1) & (w[i:i + 30] > .03)
            if any(np.convolve(stand, np.ones(5), "valid") >= 5) if len(stand) >= 5 else False:
                n["nearly_stood"] += 1
            elif not np.all(d["going"][i:i + 30]):
                n["driver_stopped"] += 1
            else:
                n["neither"] += 1
    R["other_calls"] = n
    # "also older": events counted as missed although the rule had called 10 to 30 s before
    R["older"] = {}
    rule_of = {"Half lost, 50 % as it stands": "half", "Half lost, tuned": "half", "Motor current, tuned": "current", "Half lost and current, tuned": "both", "Wheels and current up together, tuned": "up"}
    sets = {"tune": [d for n_, d in runs.items() if not n_.startswith("tensile") and S.RS.tuned(n_)],
            "count": [d for n_, d in runs.items() if not n_.startswith("tensile") and not S.RS.tuned(n_)], "artemis": [d for n_, d in runs.items() if n_.startswith("tensile")]}
    for label, r in R1["rules"].items():
        R["older"][label] = {}
        for k, v_ in sets.items():
            c = 0
            for d in v_:
                on = S.calls(d, rule_of[label], r["setting"])
                for s in d["events"]:
                    c += not any(s - 100 <= i <= s + 50 for i in on) and any(s - 300 <= i < s - 100 for i in on)
            R["older"][label][k] = int(c)
    json.dump(R, open(os.path.join(HERE, "check3b.json"), "w"), indent=1)
    for e in R["events"]:
        print(e)
    print(n)


if __name__ == "__main__":
    main(*sys.argv[1:3])
