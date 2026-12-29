#!/usr/bin/env python3
"""Read a log and say when the alarm would have come, and how deep the wheels had dug by our guess. Nothing to install.

    python3 replay.py logs/example_dig_in.csv --radius 0.05 --width 0.04 --ribs

The log: one line every 0.1 s, with a first line of names:  t_s,wheel_mm_s,ground_mm_s   (more columns do not hurt;
ground_mm_s empty or -32768 = not known)."""
import argparse
import csv
import math
import sys

from stuck_alarm import StuckAlarm

# thrown out by a spinning wheel in one turn, in metres of layer: from ../../docs/next_version/who_gets_stuck/point_of_no_return
LAYER = {"smooth": (0.0003, 0.002), "ribbed": (0.002, 0.013)}


def read(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not {"t_s", "wheel_mm_s", "ground_mm_s"} <= set(rows[0]):
        raise SystemExit("The first line must name the columns t_s, wheel_mm_s, ground_mm_s.")
    out = []
    for r in rows:
        g = (r["ground_mm_s"] or "").strip()
        out.append((float(r["t_s"]), int(float(r["wheel_mm_s"])), None if g in ("", "-32768") else int(float(g))))
    return out


def pit(turns, radius, width, layer, slope_of_sand=math.radians(33), start=0.005):
    """GUESS, never tested: how much deeper a wheel sits after `turns` turns spun for nothing (m).
    The rim throws out a layer each turn, sand slides back from both sides (sum 2 of the project's point_of_no_return page)."""
    thrown = 2 * math.pi * radius * turns * width * layer
    low, high = 0.0, radius
    for _ in range(40):
        dz = (low + high) / 2
        z = min(start + dz, radius)
        half = math.sqrt(max(2 * radius * z - z * z, 0.0))
        low, high = (dz, high) if dz * width * 2 * half + dz * dz / math.tan(slope_of_sand) * half < thrown else (low, dz)
    return low


def replay(log, radius=0.05, width=0.04, ribbed=True, **settings):
    """-> list of (t, state, turns spun for nothing, (depth low, depth high) in mm) at every change of state, and at the end"""
    alarm, was, spun, out = StuckAlarm(**settings), "fine", 0.0, []
    lo, hi = LAYER["ribbed" if ribbed else "smooth"]
    for t, wheel, ground in log:
        state = alarm.update(wheel, ground)
        if ground is not None and abs(wheel) >= alarm.slow:
            lost = 1 - (ground if wheel > 0 else -ground) / abs(wheel)
            if lost > .5:                                                 # less than half lost: it rolls out of its pit
                spun += abs(wheel) / 1000 * min(lost, 1.0) * 0.1
            else:
                spun = max(0.0, spun - abs(wheel) / 1000 * 0.1)
        turns = spun / (2 * math.pi * radius)
        depth = tuple(round(1000 * pit(turns, radius, width, d)) for d in (lo, hi))
        if state != was:
            out.append((t, state, turns, depth))
            was = state
    out.append((log[-1][0], "end", turns, depth))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--radius", type=float, default=0.05, help="of the wheel, m")
    ap.add_argument("--width", type=float, default=0.04, help="of the wheel, m")
    ap.add_argument("--ribs", action="store_true", help="the wheel has ribs or lugs")
    ap.add_argument("--lost", type=int, default=50)
    a = ap.parse_args(argv)
    log = read(a.log)
    if len(log) > 2:
        step = (log[-1][0] - log[0][0]) / (len(log) - 1)
        if not 0.08 < step < 0.12:
            print(f"Careful: your lines are {step:.2f} s apart, the alarm expects 0.1 s.")
    events = replay(log, a.radius, a.width, a.ribs, lost=a.lost)
    calls = [e for e in events if e[1] in ("slipping", "stop now")]
    if not calls:
        print(f"No alarm in {log[-1][0] - log[0][0]:.0f} s.")
    for t, state, turns, (lo, hi) in events:
        if state in ("slipping", "stop now"):
            print(f"{t:7.1f} s  {state.upper():9s} {turns:4.1f} turns spun for nothing, wheels perhaps {lo} to {hi} mm deeper")
    t, _, turns, (lo, hi) = events[-1]
    print(f"at the end: {turns:.1f} turns spun for nothing, {lo} to {hi} mm deeper (a GUESS from sums, never tested)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
