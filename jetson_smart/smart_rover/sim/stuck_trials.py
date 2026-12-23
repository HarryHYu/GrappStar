"""Does the judge see that the rover is stuck, and is it quiet when it is not?   python3 -m smart_rover.sim.stuck_trials [--n 400] [--json F]

The camera's speed is drawn with the same spread as in four real robot videos (tools/real_video.py). Beside it a simple rule:
"seen speed under 30 % of the wanted speed for 1 second"."""
from __future__ import annotations

import argparse
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):       # one thread for each process, or they fight for the cores
    os.environ.setdefault(_k, "1")
import json

import numpy as np

from ..camera_motion import Motion
from ..stuck import StuckJudge
from .yard import motion_of

MOVING = ("dry ground", "wet grass", "turning on grass", "steep, slow", "stop and go", "creeping")
STUCK = ("wheels spin", "dug in, rocking", "turning, stuck", "wheels blocked", "gets stuck later")
FAULTS = ("none", "none", "none", "no wheel sensor", "wheel sensor dead", "camera frozen", "camera drops out", "camera poor", "wheel size wrong", "link gaps")


def trial(seed, hz=6, long_s=20.0):
    r = np.random.default_rng(seed)
    stuck = bool(r.random() < .5)
    kind, fault = str(r.choice(STUCK if stuck else MOVING)), str(r.choice(FAULTS))
    v0 = float(r.uniform(.08, .4))
    slip = {"dry ground": r.uniform(0, .15), "wet grass": r.uniform(.15, .45), "turning on grass": r.uniform(.3, .65), "steep, slow": r.uniform(.3, .55),
            "stop and go": r.uniform(.05, .3), "creeping": r.uniform(0, .3)}.get(kind, 1.0)
    t_stuck = 0.0 if kind != "gets stuck later" else float(r.uniform(5, 12))
    wheel_k = float(r.choice([.75, 1.35])) if fault == "wheel size wrong" else 1.0
    j, first, wrong, low, looks = StuckJudge(), None, 0, None, []
    simple_first, simple_wrong, was, swas = None, 0, False, False
    for i in range(int(long_s * hz)):
        t = i / hz + r.uniform(-.02, .02)
        cv, cw = v0, 0.0
        if kind in ("turning on grass", "turning, stuck"):
            cv, cw = .05, float(np.sign(v0 - .2) or 1) * r.uniform(.95, 1.05) * 1.2
        if kind == "stop and go" and (t % 6) > 4:
            cv = 0.0
        if kind == "creeping":
            cv = .05
        now = stuck and t >= t_stuck
        start = min(1.0, max(0.0, ((t % 6) if kind == "stop and go" else t) / .6 - .3))
        if now:
            tv, tw = (.04 * np.sin(t * 5) if kind == "dug in, rocking" else 0.0), 0.0
        elif stuck:
            tv, tw = cv * .85 * start, 0.0
        else:
            tv, tw = cv * (1 - slip) * start, cw * (1 - slip) * start
        spin = 0.0 if kind == "wheels blocked" else 1.0
        wv, ww = cv * start * spin * r.normal(1, .04) * wheel_k, cw * start * spin * r.normal(1, .04) * wheel_k
        if fault == "no wheel sensor":
            wv = ww = None
        if fault == "wheel sensor dead":
            wv = ww = 0.0
        m = motion_of(r, tv, tw, fault == "camera poor")
        if fault == "camera frozen" or fault == "camera drops out" and r.random() < .5 or r.random() < .02:
            m = Motion(why="no picture")
        if fault == "link gaps" and (t % 7) > 5:
            continue
        a = j.update(t, cv, cw, wv, ww, m)
        s = a.state == "stuck"
        if s and not now and not was:
            wrong += 1
        if s and now and first is None:
            first = t - t_stuck
        was = s
        if t > 3 and abs(cv) + abs(cw) > .03 and a.state != "cannot tell":
            looks.append((a.p, now))
        # the simple rule
        want = abs(wv if wv else cv) + .15 * abs(ww if ww else cw)
        if m.ok and want > .03 and t > 1 and (abs(m.v) + .15 * abs(m.yaw)) < .3 * want:
            low = t if low is None else low
        elif m.ok:
            low = None
        s = low is not None and t - low > 1.0
        if s and not now and not swas:
            simple_wrong += 1
        if s and now and simple_first is None:
            simple_first = t - t_stuck
        swas = s
    return {"seed": seed, "stuck": stuck, "kind": kind, "fault": fault, "found_after_s": first, "false_alarms": wrong, "last_state": a.state,
            "simple_found_after_s": simple_first, "simple_false_alarms": simple_wrong, "looks": looks[::6]}


def run(n=400, first=70000):
    R = [trial(s) for s in range(first, first + n)]
    st, mv = [r for r in R if r["stuck"]], [r for r in R if not r["stuck"]]
    clean = lambda q: [r for r in q if r["fault"] != "camera frozen"]                       # noqa: E731
    out = {"situations": n, "stuck": len(st), "moving": len(mv)}
    for w, a, b in (("smart", "found_after_s", "false_alarms"), ("simple rule", "simple_found_after_s", "simple_false_alarms")):
        t = [r[a] for r in st if r[a] is not None]
        out[w] = {"found": len(t), "found, camera working": f"{sum(r[a] is not None for r in clean(st))} of {len(clean(st))}",
                  "median seconds": round(float(np.median(t)), 1), "slowest 10 % over": round(float(np.percentile(t, 90)), 1),
                  "moving trials with a false alarm": sum(r[b] > 0 for r in mv), "early alarms before it got stuck": sum(r[b] > 0 for r in st)}
        out[w]["missed"] = sorted(f"{r['kind']} / {r['fault']}" for r in clean(st) if r[a] is None)
        out[w]["false alarm in"] = sorted(f"{r['kind']} / {r['fault']}" for r in mv if r[b])
    L = np.array([q for r in R for q in r["looks"]], float)
    out["is the chance honest"] = [{"it says": f"{a:.2f} to {b:.2f}", "looks": int(k.sum()), "really stuck": round(float(L[k, 1].mean()), 2)}
                                   for a, b in ((0, .05), (.05, .2), (.2, .5), (.5, .8), (.8, .95), (.95, 1.01)) if (k := (L[:, 0] >= a) & (L[:, 0] < b)).sum()]
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=400)
    p.add_argument("--first", type=int, default=70000)
    p.add_argument("--json")
    a = p.parse_args()
    o = run(a.n, a.first)
    print(json.dumps(o, indent=1))
    if a.json:
        json.dump(o, open(a.json, "w"), indent=1)
