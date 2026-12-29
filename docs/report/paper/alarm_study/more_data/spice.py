#!/usr/bin/env python3
"""PLAN.md's events and frozen 'half lost, 50 %' rule, unchanged (imported from ../study.py), on the SPICE-HL3 wheel
odometry and motion capture (Zenodo 10.5281/zenodo.13970077, record 13970078, CC BY 4.0). Only the reading is new.
    python3 spice.py FOLDER     (FOLDER holds <trajectory>_<speed>_spad_wodo_data.csv and ..._mocap_data.csv)"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import study as S  # noqa: E402

runs, spread = [], []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*_wodo_data.csv"))):
    W = np.loadtxt(f, delimiter=",", skiprows=1, usecols=(0, 1))                       # time, forward speed of the wheels
    P = np.loadtxt(f.replace("wodo", "mocap"), delimiter=",", skiprows=1, usecols=(0, 1, 2, 3))
    W, P = W[np.argsort(W[:, 0])], P[np.argsort(P[:, 0])]
    up = 1                                                                             # motion capture: Y is up (it stays near the camera height)
    xy = np.delete(P[:, 1:], up, axis=1)
    t = np.arange(max(W[0, 0], P[0, 0]), min(W[-1, 0], P[-1, 0]), .1)
    last = lambda tt: np.clip(np.searchsorted(tt, t, "right") - 1, 0, None)
    p = xy[last(P[:, 0])]
    seen = t - P[last(P[:, 0]), 0] < .25                                               # no camera fix, no judgement
    way = np.r_[np.zeros(10), np.linalg.norm(p[10:] - p[:-10], axis=1)]
    ok = np.r_[np.zeros(10, bool), seen[10:] & seen[:-10]]
    name = os.path.basename(f)[:-len("_spad_wodo_data.csv")]
    runs.append(S.signals(name, W[last(W[:, 0]), 1], way, np.full(len(t), np.nan), ok))
    spread.append((name, up, float(np.max(W[:, 1])), float(np.mean(seen))))
runs = S.prepare(runs)
j = S.judge(runs, "half", {"L": .5})
lost = np.concatenate([d["lost"][np.isfinite(d["lost"])] for d in runs])
for n, up, top, seen in spread:
    d = next(d for d in runs if d["name"] == n)
    x = d["lost"][np.isfinite(d["lost"])]
    print(f"{n:8s} up axis {'XYZ'[up]}  top wheel {top:.2f} m/s  fix {seen:.0%}  forward {d['going'].sum() / 10:5.0f} s  lost median {np.median(x) if len(x) else np.nan:.2f}"
          f"  events {len(d['events'])}  calls {len(S.calls(d, 'half', {'L': .5}))}")
print(f"\nruns {len(runs)}, forward driving {j['minutes']} min, events {j['events']}: in time {j['in_time']}, late {j['late']}, missed {j['missed']}; "
      f"calls with slip {j['false_slip']}/10 min, for nothing {j['false_nothing']}/10 min")
print(f"lost: median {np.median(lost):.3f}, 5th..95th {np.percentile(lost, 5):.3f} .. {np.percentile(lost, 95):.3f}, share over 0.5 {np.mean(lost > .5):.4f}, {len(lost)} samples")
for e, m in zip(j["each"], S.margins(runs)):
    print(e, m)
