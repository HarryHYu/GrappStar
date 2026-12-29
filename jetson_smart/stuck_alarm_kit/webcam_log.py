#!/usr/bin/env python3
"""Way 1: a webcam looks at the ground; you say how fast the wheel rim goes (no wheel sensor). Writes the log and shouts.
    python3 webcam_log.py --wheel 0.2 --out drive.csv         Ctrl-C ends.     Needs numpy and OpenCV (the only file here that does).
The eye is ../stuck_alarm/eye.py. While the motor is off, end the program: it believes the wheels turn all the time."""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "stuck_alarm")]
from stuck_alarm import StuckAlarm  # noqa: E402


def log_from(pictures, eye, wheel_m_s, out):
    """pictures: (picture, seconds). One log line every 0.1 s -> list of states"""
    alarm, states, next_t = StuckAlarm(), [], None
    out.write("t_s,wheel_mm_s,ground_mm_s,state\n")
    for img, t in pictures:
        m = eye.update(img, t)
        next_t = t if next_t is None else next_t
        while t >= next_t - 1e-9:
            wheel, ground = int(1000 * wheel_m_s), int(1000 * m.v) if m.ok else None
            states.append(alarm.update(wheel, ground))
            if states[-1] != "fine" and states[-2:-1] != states[-1:]:
                print(f"\a{next_t:6.1f} s  {states[-1].upper()}", flush=True)
            out.write(f"{next_t:.1f},{wheel},{'' if ground is None else ground},{states[-1]}\n")
            next_t += 0.1
    return states


def camera(number):
    import cv2
    cap = cv2.VideoCapture(number)
    if not cap.isOpened():
        raise SystemExit(f"No camera {number}.")
    t0 = time.monotonic()
    try:
        while True:
            ok, img = cap.read()
            if not ok:
                return
            yield img, time.monotonic() - t0
    finally:
        cap.release()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--wheel", type=float, required=True, help="rim speed, m/s")
    ap.add_argument("--out", default="drive.csv")
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--height", type=float, default=0.20, help="lens above ground, m")
    ap.add_argument("--tilt", type=float, default=60.0, help="degrees down")
    a = ap.parse_args(argv)
    import cv2
    import eye as E
    pictures = camera(a.camera)
    first = next(pictures)
    h, w = first[0].shape[:2]
    eye = E.eye(cam=E.webcam(w, h, a.height, a.tilt))
    import itertools
    try:
        with open(a.out, "w") as f:
            log_from(itertools.chain([first], pictures), eye, a.wheel, f)
    except KeyboardInterrupt:
        pass
    print(f"Log: {a.out}. Now: python3 replay.py {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
