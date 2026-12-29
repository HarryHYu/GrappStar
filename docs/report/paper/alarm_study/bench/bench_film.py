#!/usr/bin/env python3
"""Side film of a toy car -> the signals of PLAN.md. No electronics: two stickers on the near front or back wheel.
    python3 bench_film.py take01.mp4 --mark-mm 20 --wheel-mm 32 --direction right
Green sticker on the hub, pink sticker near the tyre. --mark-mm: hub sticker to pink sticker. --wheel-mm: hub to ground.
Writes take01.csv:  t_s, wheel_m_s, ground_m, current   (10 rows a second; current stays empty; empty = sticker not seen)"""
import argparse
import csv
import os

import cv2
import numpy as np

HUES = {"green": (40, 85), "pink": (145, 175), "blue": (100, 130), "yellow": (20, 35)}   # OpenCV hue, 0..180


def find(hsv, colour):
    lo, hi = HUES[colour]
    m = cv2.inRange(hsv, (lo, 90, 60), (hi, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, _, stats, centres = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return (np.nan, np.nan)
    best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return tuple(centres[best]) if stats[best, cv2.CC_STAT_AREA] >= 12 else (np.nan, np.nan)


def signals(hub, rim, fps, mark_m, wheel_m, forward):
    """hub, rim: (n, 2) pixels, NaN where not seen -> (t, wheel m/s, ground m, ok) at 10 Hz, and px per m"""
    d = rim - hub
    px_m = np.nanmedian(np.hypot(*d.T)) / mark_m            # the real distance of the two stickers gives the scale
    seen = np.isfinite(d[:, 0])
    i = np.flatnonzero(seen)
    ang = np.full(len(d), np.nan)
    ang[i] = np.unwrap(np.arctan2(d[i, 1], d[i, 0])) * forward      # image y points down: rolling to the right counts up
    x = hub[:, 0] / px_m * forward
    frames = np.arange(len(d))
    t = np.arange(0, (len(d) - 1) / fps + 1e-9, .1)
    at = lambda v: np.interp(t * fps, frames[seen], v[seen])
    near = np.interp(t * fps, frames, seen.astype(float)) > .99
    for a, b in zip(i[:-1], i[1:]):                                  # after a longer gap the turns cannot be counted
        if b - a > 3:
            near &= ~((t * fps > a - 1) & (t * fps < b + 1))
    a10, x10 = at(ang), at(x)
    wheel = np.r_[0.0, np.diff(a10)] * wheel_m / .1
    ok = near & np.r_[False, near[:-1]]
    return t, wheel, x10, ok, px_m


def main():
    a = argparse.ArgumentParser()
    a.add_argument("video")
    a.add_argument("--mark-mm", type=float, required=True)
    a.add_argument("--wheel-mm", type=float, required=True)
    a.add_argument("--direction", choices=["left", "right"], default="right")
    a.add_argument("--hub", choices=HUES, default="green")
    a.add_argument("--rim", choices=HUES, default="pink")
    a.add_argument("--fps", type=float, help="real frames per second, if the file says it wrong (slow motion)")
    o = a.parse_args()
    v = cv2.VideoCapture(o.video)
    fps = o.fps or v.get(cv2.CAP_PROP_FPS)
    hub, rim = [], []
    while True:
        good, frame = v.read()
        if not good:
            break
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hub.append(find(hsv, o.hub))
        rim.append(find(hsv, o.rim))
    if len(hub) < 2 or not fps:
        raise SystemExit("cannot read the film")
    hub, rim = np.array(hub), np.array(rim)
    both = np.isfinite(hub[:, 0]) & np.isfinite(rim[:, 0])
    if both.sum() < fps:
        raise SystemExit("the two stickers were seen together in less than a second of film")
    t, wheel, x, ok, px_m = signals(hub, rim, fps, o.mark_mm / 1000, o.wheel_mm / 1000, 1 if o.direction == "right" else -1)
    out = os.path.splitext(o.video)[0] + ".csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "wheel_m_s", "ground_m", "current"])
        for r in zip(t, wheel, x, ok):
            w.writerow([f"{r[0]:.1f}", f"{r[1]:.4f}" if r[3] else "", f"{r[2]:.4f}" if r[3] else "", ""])
    print(f"{out}: {len(t) / 10:.1f} s, both stickers in {both.mean():.0%} of the frames, {px_m / 1000:.2f} px per mm, "
          f"top wheel speed {np.nanmax(np.where(ok, wheel, np.nan)):.2f} m/s")
    if np.nanmax(np.where(ok, np.abs(wheel), np.nan)) / (o.wheel_mm / 1000) / fps > 2.0:     # radians from one frame to the next
        print("WARNING: the wheel turns more than a third of a turn between two frames; film with more frames a second")

if __name__ == "__main__":
    main()
