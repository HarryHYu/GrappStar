"""Does the warning come before the point of no return?   python3 -m smart_rover.sim.time_left [--json F]

The point of no return is not ours: docs/next_version/who_gets_stuck/point_of_no_return (calculated there, never tested): after about 1.2 turns of
a smooth wheel of 95 mm on the spot, 0.17 turns with ribs. As way of the rim that slips: 36 cm and 5 cm.
Here: how much rim slips until the warning, at each speed, when the rover suddenly stands still, and when the slip grows in 2 s (measured by others)."""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

from ..camera_motion import Motion
from ..early import DigInWatch

RIM = {"smooth": 1.2 * math.pi * .095, "ribbed": .17 * math.pi * .095}          # m of slipping rim that are left
STOP_S, PERSON_S = .25, 1.0                      # camera delay, sums and motor together (guess); a person needs a second (guess)


def one(seed, v, grow, hz=10):
    """(seconds from the begin to the warning, m of rim slipped by then)"""
    r = np.random.default_rng(seed)
    w, T0, waste = DigInWatch(), float(r.uniform(6, 9)), 0.0
    base, k, sd = float(r.uniform(0, .3)), float(r.uniform(.85, 1.15)), float(r.uniform(.10, .35))       # 10 % scatter indoors, 35 % outdoors (real videos)
    for i in range(int(20 * hz)):
        t = i / hz + float(r.uniform(-.01, .01))
        d = float(np.clip((t - T0) / grow, 0, 1)) if grow else float(t >= T0)
        m = Motion(v * k * (1 - base) * (1 - d) * (1 + sd * r.normal()) + .012 * r.normal(), 0.0, sigma_v=.02, ok=bool(r.random() > .03))
        waste += v * d / hz
        if w.update(t, v, 0.0, m).warn:
            return (t - T0, waste) if t >= T0 else (-1.0, 0.0)
    return 99.0, 9.0


def table(n=300):
    out = []
    for v in (.05, .10, .20, .30):
        s, g = np.array([one(i, v, 0) for i in range(n)]), np.array([one(5000 + i, v, 2.0) for i in range(n)])
        need, rim_g = float(np.percentile(s[s[:, 0] >= 0, 0], 90)), float(np.percentile(g[g[:, 0] >= 0, 1], 90))
        for wheel, rim in RIM.items():
            left = rim / v
            out.append({"speed m/s": v, "wheel": wheel, "seconds left": round(left, 2), "warning needs s (9 of 10)": round(need, 2),
                        "program stops the wheels": need + STOP_S < left, "person stops them": need + PERSON_S < left,
                        "slip grows in 2 s: rim used cm": round(100 * (rim_g + v * STOP_S), 1), "rim left cm": round(100 * rim),
                        "then in time": rim_g + v * STOP_S < rim, "false before": int((s[:, 0] < 0).sum() + (g[:, 0] < 0).sum()), "of": 2 * n})
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--json")
    a = p.parse_args()
    T = table()
    for q in T:
        print(*q.values(), sep="\t")
    if a.json:
        json.dump(T, open(a.json, "w"), indent=1)
