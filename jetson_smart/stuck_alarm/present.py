"""The project's own early warning (smart_rover/early.py, DigInWatch) on the simulated drives and on the real ones.
    python3 present.py          SIMULATED; before (as set) and after (half=.5). The real drives: ../tools/real_slip.py"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "tools")]
import sim  # noqa: E402
import study as S  # noqa: E402
from smart_rover.camera_motion import Motion  # noqa: E402
from smart_rover.early import DigInWatch, EarlyConfig  # noqa: E402


def one(cfg, row):
    cmd, wheel, cam, cur = row
    w, out = DigInWatch(cfg), np.zeros(len(cmd), np.int8)
    for i in range(len(cmd)):
        m = Motion(float(cam[i]), 0.0, sigma_v=.02, ok=True) if np.isfinite(cam[i]) else None
        out[i] = w.update(i / sim.HZ, float(cmd[i]), 0.0, m, float(wheel[i]) if cmd[i] > 0 else 0.0, 0.0, current=float(cur[i])).warn
    return out


def states(d, cfg, pool):
    rows = [(d["cmd"][i], d["wheel"][i], d["camera"][i], d["current"][i]) for i in range(len(d["cmd"]))]
    return np.stack(list(pool.map(partial(one, cfg), rows, chunksize=20)))


def on_sim(cfg, sets, pool):
    out = {}
    for name, d in sets.items():
        St = states(d, cfg, pool)
        person = S.states(d, lambda F: np.where((F[:, 0] > .9) & (F[:, 1] > .8), 1, 0))
        out[name] = dict(S.measure(d, St), backing_frees=S.decide(d, np.where(St > 0, 1, person), 1)["reverse_frees"])
    return out


def sets():
    return {"trained_soils": S.drives(1500, sim.TRAIN_SOILS, 3), "new_soils": S.drives(1500, sim.NEW_SOILS, 4)}


if __name__ == "__main__":
    out, data = {}, sets()
    with ProcessPoolExecutor(4) as pool:
        for name, cfg in (("before", EarlyConfig()), ("after", EarlyConfig(half=.5)), ("after_with_current", EarlyConfig(half=.5, amps_more=1.3))):
            out[name] = on_sim(cfg, data, pool)
            print(name, json.dumps(out[name]), flush=True)
    with open(os.path.join(HERE, "results_present.json"), "w") as f:
        json.dump(out, f, indent=1)
