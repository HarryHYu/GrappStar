"""The present simple way and the smart way in the same stuck situations.

    python3 -m smart_rover.sim.compare [--n 400] [--json results/compare.json]

simple = what jetson/grappstar/mission.py does today: check pull of 15 N (held 2 s, 70 % must stay), then one pull with a fixed limit:
40 N, or two thirds of the tipping test, or 15 N when the test was not done. It stops when the dart says it moves, or when a person
presses STOP. gentle = the same with only one number changed: check pull 8 N, not 15 N. smart = PullGuide on the same winch, same person, same broken sensors."""
from __future__ import annotations

import argparse
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):       # one thread for each process, or they fight for the cores
    os.environ.setdefault(_k, "1")
import json
import math
import multiprocessing as mp

import numpy as np

from ..pull import PullConfig, PullGuide, PullLook
from .yard import Case, Result, Yard

WAYS = ("simple", "gentle", "smart")
HOST_STOP_S = 2.5            # the winch stops by itself after this long without news


def simple(c: Case, trace=False, check_n: float = 15.0) -> Result:
    y = Yard(c)
    test = c.tip0() * (1 + c.test_error) if c.test_done else None
    cap = min(40.0, 2 / 3 * test) if test else 15.0
    phase, t_hold, rounds, lost = "check", None, 0, 0.0
    lim, held = min(check_n, cap), 0.0
    while y.t < 120:
        p = y.current_pull()
        lost = lost + y.DT if y.link_down() else 0.0
        wind = t_hold is None and lost < HOST_STOP_S
        ok = y.step(wind, phase == "tow")                        # the operator turns the wheels only during the tow
        if trace:
            y.out.trace.append((y.t, y.pull, lim, y.q, y.way, y.drag_m))
        if not ok:
            y.out.why = "end"
            break
        if y.person_stops():
            y.out.why = "a person pressed STOP"
            break
        if lost > 0:
            continue
        if y.dart_moving() and phase == "tow":
            y.out.why = "the dart moved"
            break
        if t_hold is None and p >= lim:
            t_hold, held = y.t, p
        if t_hold is not None and y.t - t_hold > 2.0:
            if phase == "check":
                if p < .7 * held:
                    y.out.why = "check pull not held"
                    break
                phase, lim, t_hold = "tow", cap, None
            else:                                                # "take up slack": wind again while the wheels turn
                rounds += 1
                t_hold = None
                if rounds > 6:
                    y.out.why = "does not come"
                    break
    return y.out


def smart(c: Case, trace=False, cfg: PullConfig = PullConfig()) -> Result:
    y = Yard(c)
    test = c.tip0() * (1 + c.test_error) if c.test_done else None
    g = PullGuide(cfg, tip_test_n=test)
    lost, a = 0.0, None
    while y.t < 125:
        p = y.current_pull()
        lost = lost + y.DT if y.link_down() else 0.0
        # with the link down the winch goes on with its last order until its own stop
        if lost == 0:
            a = g.update(PullLook(y.t, p, y.line, y.cam_way(), y.pitch(), y.dart_moving()))
        wind = a.do == "wind" and p < a.limit_n and lost < HOST_STOP_S
        ok = y.step(wind, a.wheels == "slow")
        if trace:
            y.out.trace.append((y.t, y.pull, a.limit_n, y.q, y.way, y.drag_m))
        if not ok:
            y.out.why = "end"
            break
        if y.person_stops():
            y.out.why = "a person pressed STOP"
            break
        if a.end:
            y.out.why = a.why
            break
    return y.out


def one(seed):
    c = Case.make(seed)
    a, g, b = simple(c), simple(c, check_n=8.0), smart(c)
    f = lambda o: {"free": o.free, "nose": o.nose, "lifted": o.lifted, "anchor_out": o.anchor_out, "harm": o.harm, "top_n": round(o.top_pull, 1),  # noqa: E731
                   "s": round(o.seconds, 1), "why": o.why}
    return {"seed": seed, "where": c.where, "dart": c.dart_ground, "fault": c.fault, "test_done": c.test_done, "slope": round(c.slope, 1),
            "kg": round(c.rover.kg, 1), "wheels": c.wheels, "watching": c.person_sees < 100, "tip_n": round(c.tip0(), 1), "hold_n": round(c.hold_n, 1),
            "need_n": round(c.needs(0, True), 1), "possible": c.needs(0, True) < min(c.tip0(), c.hold_n, 50), "simple": f(a), "gentle": f(g), "smart": f(b)}


def wilson(k, n):
    if not n:
        return [0, 0]
    z, p = 1.96, k / n
    m, h = p + z * z / 2 / n, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return [round(100 * (m - h) / (1 + z * z / n), 1), round(100 * (m + h) / (1 + z * z / n), 1)]


def table(rows):
    out = {}
    for w in WAYS:
        n = len(rows)
        out[w] = {k: {"n": sum(r[w][k] for r in rows), "of": n, "percent": round(100 * sum(r[w][k] for r in rows) / max(n, 1), 1),
                      "range95": wilson(sum(r[w][k] for r in rows), n)} for k in ("free", "harm", "nose", "lifted", "anchor_out")}
        out[w]["seconds_median"] = float(np.median([r[w]["s"] for r in rows])) if rows else 0
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=400)
    p.add_argument("--first", type=int, default=50000)
    p.add_argument("--json")
    a = p.parse_args(argv)
    with mp.Pool(min(4, os.cpu_count() or 1)) as pool:
        rows = pool.map(one, range(a.first, a.first + a.n), chunksize=8)
    res = {"situations": len(rows), "possible at all": sum(r["possible"] for r in rows), "all": table(rows)}
    for key in ("test_done", "fault", "dart", "where", "watching"):
        res["by " + key] = {str(v): table([r for r in rows if r[key] == v]) for v in sorted({r[key] for r in rows}, key=str)}
    res["smart worse"] = {"simple free, smart not": [r["seed"] for r in rows if r["simple"]["free"] and not r["smart"]["free"]],
                          "smart harm, simple none": [r["seed"] for r in rows if r["smart"]["harm"] and not r["simple"]["harm"]]}
    if a.json:
        json.dump({"summary": res, "rows": rows}, open(a.json, "w"), indent=1)
    show(res)
    return res, rows


def show(res):
    s = lambda t: "  ".join(f"{w}: free {t[w]['free']['percent']:5.1f} harm {t[w]['harm']['percent']:5.1f} (rear wheels up {t[w]['lifted']['percent']:4.1f}, "  # noqa: E731
                            f"anchor out {t[w]['anchor_out']['percent']:4.1f})" for w in WAYS)
    print(res["situations"], "situations, in", res["possible at all"], "a pull could work at all. Percent:")
    print(f"{'all':32s}", s(res["all"]))
    for k in res:
        if k.startswith("by "):
            for v, t in res[k].items():
                print(f"{(k[3:] + ' ' + v)[:26]:27s}{t['simple']['free']['of']:4d} ", s(t))
    for k, v in res["smart worse"].items():
        print(k, len(v), v[:12])


if __name__ == "__main__":
    main()
