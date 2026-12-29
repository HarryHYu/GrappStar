"""The two detectors, trained on SIMULATED drives only, on REAL drives of a big robot.    python3 real.py FOLDER     (FOLDER from ../tools/fetch_slip.py)

Data: "FoMo: A Multi-Season Dataset for Robot Navigation in Foret Montmorency", Boxan et al. 2026, Norlab, Universite Laval, https://arxiv.org/abs/2603.08433
Licence CC BY 4.0, https://registry.opendata.aws/fomo-norlab/ . Loading, clocks and the meaning of "dig-in" are those of ../tools/real_slip.py.
"Camera" here is the satellite speed plus the scatter our camera had on other videos: the seeing is NOT tested. The robot has no pitch signal here.
Speeds are divided by 5 (wheel radius 29 cm against about 5.5 cm), so that "metres spun for nothing" means what it meant in training. Needs cv2 (only for that import)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools"), os.path.join(HERE, "..")]
import real_slip as RS  # noqa: E402
import sim  # noqa: E402
import stuck_alarm as A  # noqa: E402
import study as S  # noqa: E402

SCALE = .2


def signals(q, seed):
    r = np.random.default_rng(seed)
    sd = r.uniform(.10, .35)
    n = len(q["t"])
    cam = q["seen"] * np.sign(np.where(q["now_wheel"] == 0, 1, q["now_wheel"])) * (1 + sd * r.normal(size=n)) + .012 * r.normal(size=n)
    cmd = q["order"] if q["order"] is not None else q["now_wheel"]
    return q["now_cur"], SCALE * q["now_wheel"], SCALE * np.where(q["ok"], cam, np.nan), np.full(n, np.nan), SCALE * cmd


def run(q, det, seed):
    """alarm onsets (samples), a new one after 2 s of quiet, as in ../tools/real_slip.py"""
    cur, wheel, cam, pitch, cmd = signals(q, seed)
    f, held, quiet, out = A.Features(1), 0, 99, []
    for i in range(len(wheel)):
        F = f.step(cur[i:i + 1], wheel[i:i + 1], cam[i:i + 1], pitch[i:i + 1], cmd[i:i + 1])
        held = held + 1 if det(F)[0] else 0
        if held >= 3 and i >= 20:
            if quiet >= 20:
                out.append(i)
            quiet = 0
        else:
            quiet += 1
    return out


def judge(drives, det):
    n_ev, leads, wolf, slip, mins = 0, [], 0, 0, 0.0
    for name, q in drives.items():
        ev, lost, on = RS.digs(q)
        al, used = run(q, det, sum(map(ord, name))), set()
        for b, s in ev:
            n_ev += 1
            a = [i for i in al if b - 2 <= i <= s + 50]
            used.update(a)
            if a:
                leads.append((s - a[0]) / RS.HZ)
        for i in al:
            if i in used or q["wheel"][i] <= .05:
                continue
            z = lost[max(0, i - 8):i + 1][on[max(0, i - 8):i + 1]]
            if len(z) and np.max(z) > .42:
                slip += 1
            else:
                wolf += 1
        mins += float(np.sum(on)) / RS.HZ / 60
    ok = [t for t in leads if t > 0]
    return dict(dig_ins=n_ev, in_time=len(ok), late=len(leads) - len(ok), seconds_ahead_median=round(float(np.median(ok)), 1) if ok else 0,
                no_trouble_per_hour=round(wolf / mins * 60, 1), slipping_but_got_through_per_hour=round(slip / mins * 60, 1), hours=round(mins / 60, 1))


def main(folder):
    root = os.path.join(folder, "drives")
    drives = {n: q for n in sorted(os.listdir(root)) if (q := RS.load(os.path.join(root, n)))}
    res = json.load(open(os.path.join(HERE, "results.json")))
    tr = S.drives(5000, sim.TRAIN_SOILS, 1)
    val = S.drives(2000, sim.TRAIN_SOILS, 2)
    cols = [c for c in range(7) if c not in A.USES["pitch"]]
    base = S.train(tr, cols)
    out = {"drives": len(drives), "half_lost": judge(drives, A.simple_rule), "lost_70_percent": judge(drives, lambda F: A.simple_rule(F, lost=.7))}
    print("half lost", json.dumps(out["half_lost"]), flush=True)
    for target in ("20", "40", "70"):
        par = res["at"][target]["rule_thresholds"]
        m = S.tune_learned(val, dict(base), int(target))
        out[target] = {"rule": judge(drives, lambda F: A.simple_rule(F, **par)), "learned": judge(drives, lambda F: A.learned(F, m))}
        print(target, json.dumps(out[target]), flush=True)
    json.dump(out, open(os.path.join(HERE, "results_real.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
