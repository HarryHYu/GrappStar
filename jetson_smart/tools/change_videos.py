"""How often does "the ground changes ahead" come on the real drives?   python3 tools/change_videos.py FOLDER HEIGHT PITCH_DOWN

An alarm counts once until it has been quiet for 0.5 m."""
import json
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2  # noqa: E402
from real_video import at, camera, load  # noqa: E402

from smart_rover.ground_ahead import GroundAhead  # noqa: E402


def run(folder, h, pitch, near=(1.2, 1.7), ahead=(1.9, 2.8)):
    pics, od, _ = load(folder)
    g, last, way, quiet, n, when, looks = GroundAhead(camera(h, pitch), near, ahead), None, 0.0, 9.0, 0, [], 0
    high = 0
    for t, f in pics:
        v = at(od, t)
        step = abs(v[0]) * (t - last) if last is not None and t - last < .7 else 0
        last, way = t, way + step
        if abs(v[0]) < .05:
            continue
        d = g.update(cv2.imread(f), step)
        looks += d is not None
        high = high + 1 if d is not None and d > g.limit else 0
        if high >= 2:
            if quiet > .5:
                n += 1
                when.append(round(t, 1))
            quiet = 0.0
        else:
            quiet += step
    return {"metres": round(float(way), 1), "looks": looks, "alarms": n, "at_s": when}


if __name__ == "__main__":
    far = {} if float(sys.argv[3]) > 5 else {"near": (2.8, 3.5), "ahead": (3.7, 5.2)}         # this camera looks up: it sees the ground from 2.7 m on
    print(json.dumps(run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), **far)))
