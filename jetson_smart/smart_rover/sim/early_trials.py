"""How early does the warning come, and how often is it false?   python3 -m smart_rover.sim.early_trials [--json F]

False alarms: counted on real drives (results/real_motion.json), where nobody dug in. Every warning there is false.
Lead: the same real drives, with a made-up digging in laid over them: the slip grows from nothing to everything in 1 to 8 s. So the noise of the
camera is real and the digging in is invented. "Stop" = less than 5 % of the way is left."""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from ..camera_motion import Motion
from ..early import DigInWatch, EarlyConfig
from ..stuck import StuckJudge

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "results", "real_motion.json")
TUNE = (("outdoors", 0, 75), ("indoors 1", 0, 999))
TEST = (("outdoors", 75, 999), ("indoors 2", 0, 999), ("indoors 3", 0, 999), ("vineyard, satellite speed", 0, 999))


def drives(which):
    d = json.load(open(DATA))
    return [(n, np.array([r for r in d[n] if a <= r[0] < b])) for n, a, b in which]


def rough(a, r):
    """the same drive over rough grass or gravel: always 0 to 30 % slip, and every 5 to 15 s a harmless slip of 15 to 40 % more for 0.4 to 2 s"""
    left, t = np.full(len(a), 1 - r.uniform(0, .3)), a[0, 0] + r.uniform(2, 8)
    while t < a[-1, 0]:
        d = r.uniform(.4, 2)
        left[(a[:, 0] >= t) & (a[:, 0] < t + d)] *= 1 - r.uniform(.15, .40)
        t += d + r.uniform(5, 15)
    b = a.copy()
    b[:, 3:5] *= left[:, None]
    return b


def false_alarms(which, alone, cfg, bumpy=0):
    """bumpy: 0 = the drives as they were, else a number that makes them rough"""
    out = {}
    for i, (n, a) in enumerate(drives_cached(which)):
        a = rough(a, np.random.default_rng(1000 * bumpy + i)) if bumpy else a
        w, was, k, move, last, at = DigInWatch(cfg), False, 0, 0.0, a[0, 0], []
        for t, v, tw, mv, my, s, ok in a:
            m = Motion(mv, my, sigma_v=s, ok=bool(ok))
            e = w.update(t, v, tw, m, None if alone else v, None if alone else tw)
            if e.warn and not was:
                k += 1
                at.append(round(float(t), 1))
            was = e.warn
            move += min(t - last, .5) * (abs(v) + .15 * abs(tw) > .05)
            last = t
        out[n] = {"false": k, "minutes driven": round(move / 60, 1), "at_s": at}
    return out


def dig(seed, which, alone, cfg):
    r = np.random.default_rng(seed)
    D = drives_cached(which)
    n, a = D[r.integers(len(D))]
    for _ in range(200):                                         # a piece of at least 11 s in which the wheels turn
        i = int(r.integers(0, len(a) - 60))
        p = a[(a[:, 0] >= a[i, 0]) & (a[:, 0] < a[i, 0] + 20)]
        on = np.abs(p[:, 1]) > .1
        if len(p) > 50 and on.mean() > .97 and p[-1, 0] - p[0, 0] > 17:
            break
    else:
        return None
    T0, grow, shape = p[0, 0] + r.uniform(5, 8), float(np.exp(r.uniform(0, np.log(8)))), float(r.uniform(.7, 1.6))
    base = float(r.uniform(0, .4))                               # grass and gravel always slip a little
    k = float(r.uniform(.8, 1.25)) if alone else 1.0             # the motors never do exactly what they are told
    w, j, tw_, tj, stop, way = DigInWatch(cfg), StuckJudge(), None, None, None, []
    early = 0
    for t, v, tw, mv, my, s, ok in p:
        d = min(1.0, max(0.0, (t - T0) / grow)) ** shape
        left = (1 - base) * (1 - d) * k
        noise = r.normal(0, .012)                                # what is left of the camera's noise when nothing moves
        m = Motion(mv * left + noise * d, my * left, sigma_v=max(.01, s * left), ok=bool(ok))
        x = (None, None) if alone else (v, tw)
        e = w.update(t, v, tw, m, *x)
        q = j.update(t, v, tw, *x, m)
        way.append((t, left / k))
        if e.warn and tw_ is None:
            tw_ = t
            early = t < T0
        if q.state == "stuck" and tj is None:
            tj = t
        if d > .95 and stop is None:
            stop = t
    if stop is None:
        return None
    way = np.array(way)
    cm = lambda t0: 100 * .2 * float(np.sum(np.diff(way[:, 0]) * way[1:, 1] * (way[1:, 0] > t0) * (way[1:, 0] <= stop)))      # noqa: E731
    return {"grow": round(grow, 1), "too early": bool(early), "warn before stop s": None if tw_ is None else round(stop - tw_, 2),
            "cm before stop at 0.2 m/s": None if tw_ is None else round(cm(tw_), 1), "stuck said after stop s": None if tj is None else round(tj - stop, 2),
            "warn before stuck s": None if tw_ is None or tj is None else round(tj - tw_, 2), "sim cm from begin to stop": round(cm(T0), 1)}


_C = {}


def drives_cached(which):
    if which not in _C:
        _C[which] = drives(which)
    return _C[which]


def lead(which, alone, cfg, n=400, first=0):
    R = [x for s in range(first, first + n) if (x := dig(s, which, alone, cfg))]
    out = {}
    for name, a, b in (("1 to 2 s", 1, 2), ("2 to 4 s", 2, 4), ("4 to 8 s", 4, 8.1), ("all", 0, 99)):
        q = [r for r in R if a <= r["grow"] < b and not r["too early"]]
        g = [r["warn before stop s"] if r["warn before stop s"] is not None else -9 for r in q]
        c = [r["cm before stop at 0.2 m/s"] or 0 for r in q]
        s = [r["warn before stuck s"] for r in q if r["warn before stuck s"] is not None]
        out[name] = {"runs": len(q), "warned before the stop": sum(x > 0 for x in g), "at least 2 s before": sum(x >= 2 for x in g),
                     "seconds before the stop, median": round(float(np.median(g)), 1), "worst tenth": round(float(np.percentile(g, 10)), 1),
                     "cm before the stop, median": round(float(np.median(c)), 0), "seconds before the word STUCK, median": round(float(np.median(s)), 1)}
    out["runs with a warning before the digging began"] = sum(r["too early"] for r in R)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tune", action="store_true", help="the drives the limits were chosen on")
    p.add_argument("--json")
    a = p.parse_args()
    which, first, out = (TUNE, 0) if a.tune else (TEST, 10000), None, {}
    which, first = which
    for alone in (False, True):
        name = "webcam alone" if alone else "with wheel speed"
        f, c = false_alarms(which, alone, EarlyConfig()), EarlyConfig()
        k, m = sum(x["false"] for x in f.values()), sum(x["minutes driven"] for x in f.values())
        g = [false_alarms(which, alone, c, b) for b in range(1, 21)]
        gk, gm = sum(x["false"] for q in g for x in q.values()), sum(x["minutes driven"] for q in g for x in q.values())
        out[name] = {"rough ground, made up: false alarms in 10 minutes": round(10 * gk / gm, 1), "false alarms": k, "minutes driven": round(m, 1), "false alarms in 10 minutes": round(10 * k / m, 1), "drives": f, "digging in": lead(which, alone, c, 400, first)}
    print(json.dumps(out, indent=1, default=float))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
