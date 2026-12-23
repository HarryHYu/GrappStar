"""Keeps what the camera said on the real drives (numbers only), so that the early warning can be tried without the videos.

    python3 tools/keep_motion.py OUT.json NAME=FOLDER,HEIGHT,PITCH ..."""
import json
import os
import sys

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real_video import at, camera, load  # noqa: E402

from smart_rover.camera_motion import MotionEye  # noqa: E402

if __name__ == "__main__":
    out = {"what": "one line per picture: seconds, wheel speed m/s, wheel turn rad/s, camera speed m/s, camera turn rad/s, unsure m/s, usable",
           "from": "robot drives by Laura Gaspar, University of Coimbra, CC BY 4.0, zenodo.org records 13874143, 13873937, 13873711"}
    for a in sys.argv[2:]:
        n, r = a.split("=")
        f, h, p = r.split(",")
        pics, od, _ = load(f)
        eye, L = MotionEye(camera(float(h), float(p))), []
        for t, g in pics:
            m, w = eye.update(cv2.imread(g), t), at(od, t)
            L.append([round(float(x), 4) for x in (t, w[0], w[1], m.v, m.yaw, m.sigma_v)] + [int(m.ok)])
        out[n] = L
    json.dump(out, open(sys.argv[1], "w"), separators=(",", ":"))
