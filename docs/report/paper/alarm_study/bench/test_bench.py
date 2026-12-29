#!/usr/bin/env python3
"""A drawn film: the car drives 4 s, then stands while its wheel goes on. The tools must find that."""
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, PX_M, WHEEL, MARK, V, STOP = 30, 1000.0, .032, .022, .15, 4.0

with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "take.avi")
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), FPS, (1280, 240))
    for i in range(int(7 * FPS)):
        t = i / FPS
        hub = np.array([100 + V * min(t, STOP) * PX_M, 120.0])
        rim = hub + MARK * PX_M * np.array([np.cos(V / WHEEL * t), np.sin(V / WHEEL * t)])
        frame = np.full((240, 1280, 3), 210, np.uint8)
        for p, colour in ((hub, (60, 200, 40)), (rim, (160, 40, 240))):
            cv2.circle(frame, tuple(int(round(c * 16)) for c in p), 7 * 16, colour, -1, cv2.LINE_AA, 4)
        out.write(frame)
    out.release()
    subprocess.run([sys.executable, os.path.join(HERE, "bench_film.py"), path, "--mark-mm", "22", "--wheel-mm", "32"], check=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, "bench_score.py"), d], check=True, capture_output=True, text=True).stdout
    print(r)
    assert "takes 1, events 1" in r and "for nothing 0.0" in r, r
print("ok")
