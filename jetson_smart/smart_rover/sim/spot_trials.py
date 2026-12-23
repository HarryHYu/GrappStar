"""Is the suggested spot really good? Drawn gardens, truth known.   python3 -m smart_rover.sim.spot_trials [--n 80] [--json F]

Beside it the present way: the dart lands straight ahead at 3.5 m (two springs), whatever lies there. The check for people is not part
of this (drawn pictures say nothing about it): it was counted on real photos."""
from __future__ import annotations

import argparse
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):       # one thread for each process, or they fight for the cores
    os.environ.setdefault(_k, "1")
import json
import multiprocessing as mp

import cv2
import numpy as np

from ..anchor_spot import SpotFinder
from ..ground_shape import measure
from ..seeing import Look
from .scene import Scene, rover_camera


class _NoWatcher:
    def look(self, img):
        return Look(True)


def garden(seed):
    r = np.random.default_rng(seed)
    kind = str(r.choice(["grass", "grass", "grass", "soil", "soil", "paving", "sand", "hard"]))
    slope = float(r.choice([0, 0, 0, 3, 8, 12]))
    other = None
    if r.random() < .5:
        other = (str(r.choice(["soil", "grass", "paving"])), r.uniform(-.8, .5), r.uniform(2, 4), r.uniform(.4, 1), r.uniform(.5, 1.2))
        if other[0] == kind:
            other = None
    s = Scene(seed, kind, slope, float(r.uniform(-180, 180)), slope_from=float(r.uniform(1, 2.2)), stones=int(r.integers(0, 14)), roots=int(r.integers(0, 4)),
              other=other, bumps_m=.004)
    cam, n, light = rover_camera(), 9, float(r.uniform(.6, 1.15))
    pics = [s.view(cam, 0, -.55 + .55 * k / (n - 1), pitch_add=r.normal(0, .2), roll_add=r.normal(0, .2), yaw_deg=r.normal(0, .3), seed=k, light=light, noise=3)
            for k in range(n)]
    return s, cam, pics, kind, slope


def judge(t):
    """what is wrong with a spot"""
    bad = []
    if t["good_ground"] < .9:
        bad.append("wrong ground")
    if t["obstacles"] > 12:                                      # more than 12 square centimetres of stone or root
        bad.append("stone or root")
    if t["slope_deg"] > 6:
        bad.append("too steep")
    return bad


def one(seed):
    cv2.setNumThreads(1)
    s, cam, pics, kind, slope = garden(seed)
    shape = measure(cam, pics)
    F = SpotFinder(cam, watcher=_NoWatcher())
    out = {"seed": seed, "ground": kind, "slope": slope, "present": judge(s.truth(-.19, 3.35, .2, .32))}
    for name, checked in (("grass only", False), ("with stick test", True)):
        q = F.suggest(pics[-1], shape, 0.0, 0.0, soil_checked=checked)
        if checked and q.spot and s.truth(*q.spot, .2, .32)["good_ground"] < .5 and q.ground == "soil":      # the stick finds hard earth, sand, paving
            q.spot, q.refused = None, ["the stick does not go in"]
        out[name] = {"spot": q.spot and [round(v, 2) for v in q.spot], "bad": judge(s.truth(*q.spot, .2, .32)) if q.spot else [], "why": "; ".join(q.refused),
                     "sure": round(q.sure, 2)}
    # is there a good spot at all? (straight search in the truth)
    X, Y = np.meshgrid(np.arange(-1.2, 1.21, .2), np.arange(1.5, 5.01, .25))
    out["exists"] = bool(any(not judge(s.truth(x, y, .2, .32)) for x, y in zip(X.ravel(), Y.ravel())))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=80)
    p.add_argument("--first", type=int, default=90000)
    p.add_argument("--json")
    a = p.parse_args()
    with mp.Pool(4) as q:
        R = q.map(one, range(a.first, a.first + a.n), chunksize=1)
    out = {"gardens": a.n, "with a good spot somewhere": sum(r["exists"] for r in R),
           "present way, straight ahead 3.5 m": {"good": sum(not r["present"] for r in R), "bad": sum(bool(r["present"]) for r in R)}}
    for n in ("grass only", "with stick test"):
        g = [r for r in R if r[n]["spot"]]
        why = {}
        for r in R:
            if not r[n]["spot"]:
                k = r[n]["why"].split(":")[0].split("(")[0][:60]
                why[k] = why.get(k, 0) + 1
        out[n] = {"suggested": len(g), "good": sum(not r[n]["bad"] for r in g), "bad": [(r["seed"], r["ground"], r["slope"], r[n]["bad"]) for r in g if r[n]["bad"]],
                  "refused": a.n - len(g), "refused although a good spot was there": sum(r["exists"] and not r[n]["spot"] for r in R), "why refused": why}
    print(json.dumps(out, indent=1))
    if a.json:
        json.dump({"summary": out, "rows": R}, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
