#!/usr/bin/env python3
"""PLAN.md's events and frozen 'half lost, 50 %' rule, unchanged (imported from ../study.py), on the Argo J8 field set
(Zenodo 10.5281/zenodo.24167489, CC BY 4.0). Only the reading of the files is new.
    python3 argo.py FOLDER     (FOLDER holds exp*_sensors.txt and exp*_plano.txt / exp*_cuesta.txt)"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import study as S  # noqa: E402

runs = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "exp*_sensors.txt"))):
    n = os.path.basename(f)[:-len("_sensors.txt")]
    pos = [p for p in (f.replace("_sensors", "_plano"), f.replace("_sensors", "_cuesta")) if os.path.exists(p)]
    if not pos:
        print(n, "no continuous position, left out")
        continue
    W, P = np.loadtxt(f, delimiter=","), np.loadtxt(pos[0], delimiter=",")
    t = np.arange(max(W[0, 0], P[0, 0]), min(W[-1, 0], P[-1, 0]), .1)
    last = lambda tt: np.clip(np.searchsorted(tt, t, "right") - 1, 0, None)
    wheel = (W[last(W[:, 0]), 1] + W[last(W[:, 0]), 2]) / 2        # forward speed of the two sides, m/s
    xy = P[last(P[:, 0]), 1:3]
    way = np.r_[np.zeros(10), np.linalg.norm(xy[10:] - xy[:-10], axis=1)]
    runs.append(S.signals(n, wheel, way, np.full(len(t), np.nan), np.r_[np.zeros(10, bool), np.ones(len(t) - 10, bool)]))
runs = S.prepare(runs)
j = S.judge(runs, "half", {"L": .5})
lost = np.concatenate([d["lost"][np.isfinite(d["lost"])] for d in runs])
print(f"runs {len(runs)}, forward driving {j['minutes']} min, events {j['events']}, calls with slip {j['false_slip']}/10 min, calls for nothing {j['false_nothing']}/10 min")
print(f"lost: median {np.median(lost):.3f}, 5th..95th {np.percentile(lost, 5):.3f} .. {np.percentile(lost, 95):.3f}, share over 0.5 {np.mean(lost > .5):.4f}, {len(lost)} samples")
for d in runs:
    on = S.calls(d, "half", {"L": .5})
    if len(on):
        print(d["name"], "calls at", [(round(i / 10, 1), round(float(d["lost"][i]), 2), round(float(d["wheel"][i]), 2)) for i in on])
