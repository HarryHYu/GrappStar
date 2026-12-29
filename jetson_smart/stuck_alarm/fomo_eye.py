"""The 18 real dig-ins again, with the CAMERA'S pictures in place of the satellite speed.   python3 fomo_eye.py FOLDER
FOLDER: ../tools/fetch_slip.py and fomo_pictures.py. FoMo, Norlab, Universite Laval, CC BY 4.0, https://registry.opendata.aws/fomo-norlab/
The robot's camera looks AHEAD (0.90 m high, 18.6 degrees down), not down as ours would. About 5.5 pictures a second.
Ten seconds before each stop and three after come from the pictures; earlier driving (what is "usual") from the satellite, as before."""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "tools")]
import eye as E  # noqa: E402
import real_slip as RS  # noqa: E402
import stuck_alarm as A  # noqa: E402
from smart_rover.camera_motion import Motion, MotionEye  # noqa: E402
from smart_rover.early import DigInWatch, EarlyConfig  # noqa: E402

CAL = (738.06, 738.06, 936.5, 594.3)                   # their calibration, for 1920 x 1200
SCALE = .2                                             # as in real.py: the big robot's speeds in small-rover terms


def look(job):
    """-> [(seconds on the drive's clock, speed or None)] for both ways"""
    folder, abs0 = job
    cv2.setNumThreads(1)
    make = lambda: MotionEye(E.CameraModel(*CAL, .90, 18.6, calib_size=(1920, 1200)).for_size(960, 600))
    eyes = {"the project's eye": make(), "the project's eye, 1 s": E.Steady(make())}
    out = {k: [] for k in eyes}
    for f in sorted(os.listdir(folder)):
        t, img = int(f[:-4]) / 1e6 - abs0, cv2.imread(os.path.join(folder, f))
        for k, e in eyes.items():
            m = e.update(img, t)
            out[k].append((t, float(m.v) if m.ok else None))
    return out


def at_10hz(q, seen):
    """the last answer no older than 0.4 s, NaN when blind"""
    ts = np.array([t for t, _ in seen])
    k = np.searchsorted(ts, q["t"], side="right") - 1
    v = np.array([np.nan if seen[i][1] is None else seen[i][1] for i in range(len(seen))])
    return np.where((k >= 0) & (q["t"] - ts[np.maximum(k, 0)] < .4), v[np.maximum(k, 0)], np.nan), (q["t"] >= ts[0]) & (q["t"] <= ts[-1])


def alarms(q, cam, which, lo, hi):
    """samples at which a new alarm begins, fed from 60 s before the window"""
    a0 = max(0, lo - 600)
    on, out, f, held = False, [], A.Features(1), 0
    w = DigInWatch(EarlyConfig(half_track_m=RS.HALF, **({} if which == "project, before" else {"half": .5})))
    for i in range(a0, hi):
        wheel = q["now_wheel"][i]
        if which.startswith("project"):
            m = Motion(float(cam[i]), float(q["yaw"][i]), sigma_v=.02, ok=bool(np.isfinite(cam[i])))
            now = w.update(q["t"][i], wheel, q["now_turn"][i], m, wheel, q["now_turn"][i]).warn
        else:
            cur = q["now_cur"][i] if np.isfinite(q["now_cur"][i]) else 1.0
            F = f.step(*(np.array([x]) for x in (cur, SCALE * wheel, SCALE * cam[i], np.nan, SCALE * wheel)))
            held = held + 1 if A.simple_rule(F)[0] else 0
            now = held >= 3
        if now and not on:
            out.append(i)
        on = now
    return out


def main(folder):
    root = os.path.join(folder, "drives")
    drives = {n: q for n in sorted(os.listdir(root)) if (q := RS.load(os.path.join(root, n)))}
    pics = {d: os.path.join(folder, "digs", d) for d in sorted(os.listdir(os.path.join(folder, "digs")))}
    events = []
    for n, q in drives.items():
        for b, s in RS.digs(q)[0]:
            stop = q["abs0"] + float(q["t"][s])
            d = min((d for d in pics if d.rsplit("_", 1)[0] == n), key=lambda d: abs(float(d.rsplit("_", 1)[1]) - stop), default=None)
            if d and abs(float(d.rsplit("_", 1)[1]) - stop) < 2:
                events.append((n, b, s, d))
    print(len(events), "dig-ins with pictures", flush=True)
    with ProcessPoolExecutor(4) as pool:
        seen = list(pool.map(look, [(pics[d], drives[n]["abs0"]) for n, _, _, d in events]))
    eyes = ["satellite (as before)"] + list(seen[0])
    rules = ["project, before", "project, after", "half of the way lost"]
    res = {e: {r: dict(in_time=0, late=0, early_false=0, ahead=[]) for r in rules} for e in eyes}
    speed = {e: dict(samples=0, answered=0, err=[], rel=[], wrong=0, stopped_but_driving=0) for e in eyes[1:]}
    for (n, b, s, d), sn in zip(events, seen):
        q = drives[n]
        r = np.random.default_rng(sum(map(ord, n)) + s)
        sat = q["seen"] * np.sign(np.where(q["now_wheel"] == 0, 1, q["now_wheel"])) * (1 + r.uniform(.1, .35) * r.normal(size=len(q["t"]))) + .012 * r.normal(size=len(q["t"]))
        sat = np.where(q["ok"], sat, np.nan)
        for e in eyes:
            cam = sat.copy()
            if e in sn:
                v, inside = at_10hz(q, sn[e])
                cam = np.where(inside, v, sat)
                true = q["v"] * np.sign(q["wheel"] + 1e-6)
                use = inside & q["ok"]
                have = use & np.isfinite(v)
                sp = speed[e]
                sp["samples"] += int(use.sum())
                sp["answered"] += int(have.sum())
                err = np.abs(v[have] - true[have])
                sp["err"] += list(err)
                sp["wrong"] += int((err > np.maximum(.35 * np.abs(true[have]), .1)).sum())
                drv = np.abs(true[have]) > .3
                sp["rel"] += list(err[drv] / np.abs(true[have][drv]))
                sp["stopped_but_driving"] += int((np.abs(v[have][drv]) < .3 * np.abs(true[have][drv])).sum())
            for rule in rules:
                al = alarms(q, cam, rule, max(0, b - 100), min(len(q["t"]), s + 51))
                hit = [i for i in al if b - 2 <= i <= s + 50]
                x = res[e][rule]
                if hit and s > hit[0]:
                    x["in_time"] += 1
                    x["ahead"].append((s - hit[0]) / RS.HZ)
                elif hit:
                    x["late"] += 1
                x["early_false"] += sum(1 for i in al if s - 100 <= i < b - 20)
    out = {"dig_ins": len(events), "speed": {}, "alarm": {}}
    for e, sp in speed.items():
        out["speed"][e] = dict(answered=round(sp["answered"] / max(1, sp["samples"]), 3), error_m_s_median=round(float(np.median(sp["err"])), 3) if sp["err"] else None,
                               error_share_median=round(float(np.median(sp["rel"])), 3) if sp["rel"] else None, wrong_of_answers=round(sp["wrong"] / max(1, sp["answered"]), 3),
                               says_stopped_while_driving=round(sp["stopped_but_driving"] / max(1, len(sp["rel"])), 3))
        print(e, json.dumps(out["speed"][e]), flush=True)
    for e in eyes:
        out["alarm"][e] = {r: dict(in_time=x["in_time"], late=x["late"], never=len(events) - x["in_time"] - x["late"], seconds_ahead_median=round(float(np.median(x["ahead"])), 1) if x["ahead"] else 0,
                                   alarms_before_any_slip=x["early_false"]) for r, x in res[e].items()}
        print(e, json.dumps(out["alarm"][e]), flush=True)
    with open(os.path.join(HERE, "results_fomo_eye.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
