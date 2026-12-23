"""The stuck judge on real robot videos (not on our rover). Needs the pictures and the log made by fetch_real.py:

    python3 tools/real_video.py FOLDER HEIGHT_M PITCH_DOWN_DEG

1. Speed from the camera against the wheels' own speed. 2. False alarms: nobody was stuck, so every "stuck" is wrong.
3. Spliced: pictures taken while the robot stood still, played forward and backward for 10 s while the wheels say "driving".
Nobody can say how a stuck rover shakes its camera, so this is the easy case. Every silence is a miss."""
import glob
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import smart_rover  # noqa: F401,E402
from grappstar.vision.target import CameraModel  # noqa: E402
from smart_rover.camera_motion import MotionEye  # noqa: E402
from smart_rover.stuck import StuckJudge  # noqa: E402


def load(folder):
    log = sorted((json.loads(s) for s in open(folder + "/log.jsonl") if s.endswith("\n")), key=lambda r: r[1])
    od = np.array([[r[1], r[2][7], r[2][12]] for r in log if r[0] == "/odom_wheels"])
    cm = np.array([[r[1], r[2][0], r[2][5]] for r in log if r[0] == "/cmd_vel"])
    pics = [(float(os.path.basename(f)[2:-4]), f) for f in sorted(glob.glob(folder + "/c_*.jpg"))]
    return pics, od, cm


def camera(h, pitch):          # the camera's own calibration, from its data stream
    return CameraModel(612.9, 613.2, 321.5, 246.8, h, pitch, calib_size=(640, 480))


def at(a, t):
    return a[max(0, np.searchsorted(a[:, 0], t) - 1), 1:]


def run(folder, h, pitch):
    pics, od, cm = load(folder)
    eye, j, rows, alarms, was = MotionEye(camera(h, pitch)), StuckJudge(), [], 0, False
    for t, f in pics:
        m = eye.update(cv2.imread(f), t)
        w, c = at(od, t), at(cm, t)
        a = j.update(t, c[0], c[1], w[0], w[1], m)
        now = a.state == "stuck"
        alarms += now and not was
        was = now
        rows.append((t, w[0], w[1], m.v, m.yaw, m.ok, a.p, m.why, m.sigma_v, m.pitch_rate))
    ok = [r for r in rows if r[5]]
    A = np.array([r[1:5] for r in ok])
    s, tu, still = np.abs(A[:, 0]) > .1, np.abs(A[:, 1]) > .1, (np.abs(A[:, 0]) < .01) & (np.abs(A[:, 1]) < .01)
    out = {"pictures": len(rows), "seconds": round(rows[-1][0] - rows[0][0]), "usable": round(len(ok) / len(rows), 3)}
    for k, sel, i in (("straight, seen/wheel speed", s & ~tu, 0), ("turning, seen/wheel turn", tu, 1)):
        if sel.sum() > 5:
            q = A[sel, 2 + i] / A[sel, i]
            out[k] = {"n": int(sel.sum()), "median": round(float(np.median(q)), 2), "p5_p95": [round(float(x), 2) for x in np.percentile(q, (5, 95))]}
    if still.sum():
        out["standing, seen speed m/s, 95 % below"] = round(float(np.percentile(np.abs(A[still, 2]), 95)), 4)
    out["highest chance of stuck while driving"] = round(max(r[6] for r in rows), 3)
    out["false alarms"] = alarms
    # the webcam alone: the wheels' speed is taken as the order, the judge is not told that the wheels really turn
    eye, j, n, was, st = MotionEye(camera(h, pitch)), StuckJudge(), 0, False, {}
    for t, f in pics:
        w = at(od, t)
        a = j.update(t, w[0], w[1], None, None, eye.update(cv2.imread(f), t))
        n += a.state == "stuck" and not was
        was = a.state == "stuck"
        st[a.state] = st.get(a.state, 0) + 1
    out["webcam alone: false alarms"], out["webcam alone: pictures called"] = n, st
    # spliced: the longest time of standing still, wheels claim 0.33 m/s
    runs, cur = [], []
    for (t, f) in pics:
        if abs(at(od, t)[0]) < .01 and abs(at(od, t)[1]) < .01 and t > 0:
            cur.append((t, f))
        else:
            runs.append(cur)
            cur = []
    runs.append(cur)
    sp = []
    for r in runs:
        if len(r) > 6 and r[-1][0] - r[0][0] > 1.2:
            eye, j, hit, pics2 = MotionEye(camera(h, pitch)), StuckJudge(), None, [cv2.imread(f) for _, f in r]
            loop = pics2 + pics2[-2:0:-1]
            for k in range(60):
                a = j.update(k / 6, 0.33, 0.0, 0.33, 0.0, eye.update(loop[k % len(loop)], k / 6))
                if a.state == "stuck" and hit is None:
                    hit = round(k / 6, 1)
            sp.append({"from_s": round(r[0][0], 1), "said_stuck_after_s": hit})
    out["spliced (real standing pictures, made-up wheel speed)"] = sp
    return out, rows


if __name__ == "__main__":
    o, rows = run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
    print(json.dumps(o, indent=1))
    if len(sys.argv) > 4:
        for r in rows[::int(sys.argv[4])]:
            print(*[round(x, 3) if isinstance(x, float) else x for x in r])
