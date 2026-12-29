#!/usr/bin/env python3
"""A reader's points, each recomputed. All of this was looked at AFTER the results, none of it is in PLAN.md.
    python3 check3.py FOMO ARTEMIS      -> check3.json"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import study as S  # noqa: E402
import study2 as T  # noqa: E402
import curve as C  # noqa: E402


def events(d, th=.85, hold=5, came_along=True):
    """study.events with the numbers open"""
    lost, going, out = d["lost"], d["going"], []
    came, good, armed = False, 0, True
    for i in range(len(lost)):
        if not going[i]:
            came, good, armed = False, 0, True
            continue
        good = good + 1 if lost[i] < .2 else 0
        came |= good >= 20
        if armed and (came or not came_along) and i + hold <= len(lost) and np.all(lost[i:i + hold] >= th):
            out.append(i)
            armed, came = False, False
        if lost[i] < .5:
            armed = True
    return out


def variant(d, way1, n=10, shift=0):
    """the run with 'lost' over n samples; shift = the position clock moved by this many samples"""
    if n == 10 and not shift:
        return d
    way = way1.copy()
    if shift:
        way = np.full(len(way1), np.nan)
        if shift > 0:
            way[:-shift] = way1[shift:]
        else:
            way[-shift:] = way1[:shift]
    c = np.cumsum(np.r_[0.0, np.nan_to_num(way)])       # way1: way per 0.1 s
    i = np.arange(1, len(way) + 1)
    wn = c[i] - c[np.maximum(i - n, 0)]
    r = np.cumsum(np.r_[0.0, d["wheel"] * .1])
    roll = r[i] - r[np.maximum(i - n, 0)]
    run, since = 0, np.zeros(len(i), int)
    for k, g in enumerate(d["going"]):
        run = run + 1 if g else 0
        since[k] = run
    ok = np.isfinite(d["lost"]) & (since >= n)
    if shift:
        ok[:abs(shift) + n] = False
        ok[len(ok) - abs(shift):] = False
    return dict(d, lost=np.where(ok, np.clip(1 - wn / np.maximum(roll, 1e-6), -1, 1.5), np.nan))


def steps(fomo, artemis, runs):
    """run -> way over ground in each 0.1 s, built as the plan's 1 s way is (their sum over 10 gives it back)"""
    out = {}
    for d in runs:
        if d["name"].startswith("tensile"):
            P = C.positions(fomo, artemis, d["name"])
            out[d["name"]] = np.r_[0.0, np.linalg.norm(np.diff(P, axis=0), axis=1)]
        else:
            out[d["name"]] = S.RS.load(os.path.join(fomo, "drives", d["name"]))["seen"] * .1
    return out


def score(runs, L=.5):
    hit = late = missed = older = 0
    margins, other, minutes = [], 0, 0.0
    for d in runs:
        on = S.calls(d, "half", {"L": L})
        for s in d["events"]:
            a = any(s - 100 <= i <= s - 10 for i in on)
            b = not a and any(s - 10 < i <= s + 50 for i in on)
            hit, late, missed = hit + a, late + b, missed + (not a and not b)
            older += not a and not b and any(s - 300 <= i < s - 100 for i in on)
            i = s
            while i > 0 and d["going"][i - 1] and d["lost"][i - 1] > .5:
                i -= 1
            margins.append((s - i) / 10)
        other += sum(1 for i in on if not any(s - 100 <= i <= s + 50 for s in d["events"]))
        minutes += d["going"].sum() / 600
    n = hit + late + missed
    return dict(events=n, in_time=hit, late=late, missed=missed, also_older=older, median_from_half=float(np.median(margins)) if margins else None, other=other, per10=round(10 * other / minutes, 1))


def main(fomo, artemis):
    runs = T.load(fomo, artemis)
    st = steps(fomo, artemis, runs)

    def make(n=10, shift=0, **ev):
        v = [variant(d, st[d["name"]], n, shift) for d in runs]
        # the plan's own run keeps the plan's own signal (n = 10, no shift)
        return [dict(d, events=events(d, **ev)) for d in v]

    R = {"plan": score(make())}
    R["one at a time"] = {label: score(make(**kw)) for label, kw in (
        ("standing means 80 % lost", dict(th=.80)), ("standing means 90 % lost", dict(th=.90)),
        ("held 0.3 s", dict(hold=3)), ("held 1.0 s", dict(hold=10)),
        ("look-back 0.5 s", dict(n=5)), ("look-back 1.5 s", dict(n=15)), ("look-back 2.0 s", dict(n=20)),
        ("position clock 0.2 s earlier", dict(shift=2)), ("position clock 0.2 s later", dict(shift=-2)),
        ("without 'came along for 2 s'", dict(came_along=False)))}
    grid = [score(make(n=n, shift=c, th=t, hold=h)) for n, c, t, h in itertools.product((5, 10, 15, 20), (-2, 0, 2), (.8, .85, .9), (3, 5, 10))]
    share = [100 * g["in_time"] / g["events"] for g in grid if g["events"]]
    meds = [g["median_from_half"] for g in grid if g["events"]]
    R["all together"] = dict(cases=len(grid), share_lo=min(share), share_hi=max(share), median_lo=min(meds), median_hi=max(meds),
                             events_lo=min(g["events"] for g in grid), events_hi=max(g["events"] for g in grid))
    R["limit 0.3"] = score(make(), L=.3)
    json.dump(R, open(os.path.join(HERE, "check3.json"), "w"), indent=1)
    for k, v in R.items():
        if k == "one at a time":
            for a, b in v.items():
                print(f"{a:32s}", b)
        else:
            print(k, v)


if __name__ == "__main__":
    main(*sys.argv[1:3])
