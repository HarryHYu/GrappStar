#!/usr/bin/env python3
"""BLIND.md, run once. Events from ../study.py, unchanged.      python3 blind.py FOLDER   -> blind.txt"""
import glob
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import study as S  # noqa: E402
import curve as C  # noqa: E402

RADIUS = 0.138


def read(folder, d):
    """study.py's signals for one run, and its positions at 10 Hz"""
    r = S.artemis_run(d)
    if isinstance(r, str):
        return r
    t, om, ef, way = r
    P, ts = S.table(os.path.join(d, "gnss.solution.csv"))
    lat, lon = np.array([float(x["latitude"]) for x in P]), np.array([float(x["longitude"]) for x in P])
    xy = np.c_[(lat - lat[0]) * 111320, (lon - lon[0]) * 111320 * np.cos(np.radians(lat[0]))]
    xy = xy[np.clip(np.searchsorted(ts, t, "right") - 1, 0, None)]
    d_ = S.signals(os.path.relpath(d, folder), RADIUS * om, way, ef, np.r_[np.zeros(10, bool), np.ones(len(t) - 10, bool)])
    return d_, xy


def main(folder):
    runs, pos, out = [], {}, []
    for d in sorted(glob.glob(os.path.join(folder, "*", "artemis", "*"))):
        name = os.path.relpath(d, folder)
        r = "marked INVALID by its makers" if d.endswith("INVALID") else read(folder, d)
        if isinstance(r, str):
            out.append(f"left out  {name}: {r}")
            continue
        runs.append(r[0])
        pos[name] = r[1]
    runs = S.prepare(runs) if runs else []
    out.append(f"runs used {len(runs)}")
    for label, n, quiet in (("fixed rule (0.3 s, quiet 3 s)", 3, 30), ("old plan rule (1 s, no quiet)", None, 0)):
        hit = late = missed = other = 0
        minutes = 0.0
        for d in runs:
            v = d if n is None else C.look(d, pos[d["name"]], n)
            on = S.calls(v, "half", {"L": .5})
            since, k = [], 0
            for g in d["going"]:
                k = k + 1 if g else 0
                since.append(k)
            on = [i for i in on if since[i] > quiet]
            for s in d["events"]:
                a = any(s - 100 <= i <= s - 10 for i in on)
                b = not a and any(s - 10 < i <= s + 50 for i in on)
                hit, late, missed = hit + a, late + b, missed + (not a and not b)
            mine = [i for i in on if not any(s - 100 <= i <= s + 50 for s in d["events"])]
            other += len(mine)
            minutes += d["going"].sum() / 600
            out.append(f"  {label[:5]}  {d['name']}: forward {d['going'].sum() / 10:.0f} s, events {[s / 10 for s in d['events']]}, calls at {[int(i) / 10 for i in on]}")
        rate = f"{10 * other / minutes:.1f}" if minutes else "-"
        out.append(f"{label}: events {hit + late + missed}: in time {hit}, late {late}, missed {missed}; other calls {other} in {minutes:.1f} min = {rate} per 10 min")
    open(os.path.join(HERE, "blind.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
