#!/usr/bin/env python3
"""The student's own takes, scored with ../study.py as it is: same events, same frozen 'half lost, 50 %' rule.
    python3 bench_score.py FOLDER        (FOLDER holds the csv files of bench_film.py)
The current rules need a current and are not run."""
import csv
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import study as S  # noqa: E402


def take(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    num = lambda k: np.array([float(r[k]) if r[k] else np.nan for r in rows])
    wheel, x = num("wheel_m_s"), num("ground_m")
    way = np.r_[np.zeros(10), np.abs(x[10:] - x[:-10])]           # ground covered in the last 1.0 s
    ok = np.isfinite(way) & np.isfinite(wheel)
    ok[:10] = False
    return S.signals(os.path.basename(path)[:-4], np.nan_to_num(wheel), np.nan_to_num(way), num("current"), ok)


def main(folder):
    runs = S.prepare([take(p) for p in sorted(glob.glob(os.path.join(folder, "*.csv")))])
    if not runs:
        raise SystemExit("no csv files there")
    j = S.judge(runs, "half", {"L": .5})
    print(f"takes {len(runs)}, events {j['events']}: called in time {j['in_time']}, late {j['late']}, missed {j['missed']}")
    print(f"other calls per 10 min of driving: with slip {j['false_slip']}, for nothing {j['false_nothing']}   (driving {j['minutes']} min)")
    for d in runs:
        if not d["events"]:
            print(f"  {d['name']}: no event (it must first come along for 2 s, then stand with turning wheels for 0.5 s)")
    for e, m in zip(j["each"], S.margins(runs)):
        print(f"  {e['run']}: {e['result']}" + (f", {e['seconds']:.1f} s before" if "seconds" in e else "") +
              f"; from half lost to standstill {m['from_05']:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1])
