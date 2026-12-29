#!/usr/bin/env python3
"""1,000 pretend drives on HARD ground (any alarm there is false) and 1,000 pretend dig-ins, to choose the threshold.
    python3 false_alarms.py            (nothing to install; about a minute. MADE UP, not measured.)
    python3 false_alarms.py --real F   besides: the real drives of another robot (FoMo, folder of ../tools/fetch_slip.py; needs numpy)"""
import os
import random
import sys

from stuck_alarm import StuckAlarm


def drive(seed, dig=False, seconds=60):
    """-> (list of (wheel, ground) in mm/s every 0.1 s, the sample at which the digging starts or None)"""
    r = random.Random(seed)
    want, wheel, ground, turning, factor, out = 0.0, 0.0, 0.0, 0, 1.0, []
    speed, scale, noise = r.uniform(60, 600), r.gauss(1, .08), r.uniform(.08, .3)
    slip, blind, jolt, stuck_for = r.uniform(0, .1), 0, 0, 0
    at = r.randrange(150, seconds * 10 - 80) if dig else None
    deep, ramp = r.uniform(0, .15), r.uniform(5, 40)
    for i in range(seconds * 10):
        if r.random() < .015:                                  # the driver: stop, go, faster, slower
            want = 0.0 if r.random() < .3 else r.uniform(60, 600)
        if i == 0 or (dig and i >= at - 30):                   # it was driving when it began to dig
            want = speed if (i == 0 or want < 60) else want
        wheel += (want - wheel) * .5                           # the motor follows
        if turning == 0 and r.random() < .01:                  # a curve, or a skid turn: the middle goes less far
            turning, factor = r.randrange(10, 40), r.uniform(.65, 1.0)
        turning = max(0, turning - 1)
        true = wheel * (1 - slip) * (factor if turning else 1.0)
        ground += (true - ground) * .6                         # the rover follows its wheels a little late
        g = ground
        if dig and i >= at:
            g = ground * max(deep, 1 - (i - at) / ramp * (1 - deep))
        if blind == 0 and r.random() < .01:
            blind = r.randrange(1, 15)                         # the camera or the counter says nothing
        if jolt == 0 and r.random() < .004:
            jolt = r.randrange(1, 5)                           # a kerb, a stone, a bad reading: looks like standing
        w = wheel * r.gauss(1, .03)
        g = g * scale * r.gauss(1, noise) + r.gauss(0, 8)
        out.append((int(w), None if blind else int(0 if jolt else g)))
        blind, jolt = max(0, blind - 1), max(0, jolt - 1)
    return out, at


def judge(settings, hard, digs):
    false_slip, false_stop = 0, 0
    for log, _ in hard:
        alarm, was = StuckAlarm(**settings), "fine"
        for w, g in log:
            s = alarm.update(w, g)
            false_slip += s != "fine" and was == "fine"
            false_stop += s == "stop now" and was != "stop now"
            was = s
    caught, delay = 0, []
    for log, at in digs:
        alarm = StuckAlarm(**settings)
        for i, (w, g) in enumerate(log[:at + 80]):
            if alarm.update(w, g) != "fine" and i >= at:
                caught += 1
                delay.append((i - at) / 10)
                break
    hours = sum(len(log) for log, _ in hard) / 36000
    delay.sort()
    return false_slip / hours, false_stop / hours, 100 * caught / len(digs), delay[len(delay) // 2] if delay else 0


def real(folder, settings):
    """the real robot (speeds as they are; the satellite stands in for the camera, with a camera's scatter)"""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path[:0] = [os.path.join(here, "..", "tools"), os.path.join(here, "..")]
    import numpy as np
    import real_slip as RS
    root = os.path.join(folder, "drives")
    drives = [(n, q) for n in sorted(os.listdir(root)) if (q := RS.load(os.path.join(root, n)))]
    out = []
    for s in settings:
        ok = n_ev = wrong = 0
        minutes = 0.0
        for name, q in drives:
            r = np.random.default_rng(sum(map(ord, name)))
            sd = r.uniform(.10, .35)
            seen = q["seen"] * np.sign(np.where(q["now_wheel"] == 0, 1, q["now_wheel"])) * (1 + sd * r.normal(size=len(q["t"]))) + .012 * r.normal(size=len(q["t"]))
            alarm, was, calls = StuckAlarm(**s), "fine", []
            for i in range(len(seen)):
                state = alarm.update(int(1000 * q["now_wheel"][i]), int(1000 * seen[i]) if q["ok"][i] else None)
                if state != "fine" and was == "fine":
                    calls.append(i)
                was = state
            events, lost, on = RS.digs(q)
            used = set()
            for b, stop in events:
                n_ev += 1
                hit = [i for i in calls if b - 2 <= i <= stop + 50]
                used.update(hit)
                ok += bool(hit) and hit[0] < stop
            wrong += sum(1 for i in calls if i not in used and q["wheel"][i] > .05)
            minutes += float(np.sum(on)) / 600
        out.append((ok, n_ev, 10 * wrong / minutes))
    return out


GRID = [dict(lost=l, hold=h) for l in (30, 40, 50, 60, 70) for h in (1, 3, 6)]


def main(argv):
    hard = [drive(i) for i in range(1000)]
    digs = [drive(10000 + i, dig=True) for i in range(1000)]
    extra = real(argv[argv.index("--real") + 1], GRID) if "--real" in argv else None
    print("lost %  samples | false 'slipping' /h  false 'stop now' /h | dig-ins caught  after s" + (" || real: in time  calls for nothing or a slip /10 min" if extra else ""))
    for i, s in enumerate(GRID):
        a, b, c, d = judge(s, hard, digs)
        line = f"{s['lost']:5d}  {s['hold']:7d} | {a:18.1f}  {b:19.1f} | {c:12.1f} %  {d:7.1f}"
        if extra:
            line += f" || {extra[i][0]:6d} of {extra[i][1]}  {extra[i][2]:6.1f}"
        print(line + ("   <- chosen" if s == dict(lost=50, hold=3) else ""), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
