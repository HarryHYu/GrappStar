"""Can a picture tell that the ground changes ahead? Counted on real photos.

    python3 tools/change_photos.py pairs.json PHOTO_FOLDER

pairs.json: pieces of free COCO train2017 photos (CC BY and freer) where, by the COCO-Stuff labels, the lowest fifth is one ground and the fifth above
it is the same ("same") or another one ("change"). A third of the picture's width each. Half of the photos were used to choose the weights,
the other half only to count. A photo is not a rover's view: the camera stands higher, the light is nicer."""
import json
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cv2  # noqa: E402
import numpy as np  # noqa: E402

from smart_rover.ground_ahead import LIMIT, differ, look  # noqa: E402


def score(f, third, weight=None):
    img = cv2.imread(f)
    h, w = img.shape[:2]
    x = (third * w // 3, (third + 1) * w // 3)
    a, b = look(img, (x[0], .8 * h, x[1], h)), look(img, (x[0], .6 * h, x[1], .8 * h))
    return differ(a, b, *(() if weight is None else (weight,)))


def rates(P, folder, limit=LIMIT):
    out = {}
    for part, name in ((0, "used to choose"), (1, "only counted")):
        cc = [("grass" in (a, b), score(f"{folder}/{i}.jpg", t)) for i, t, a, b in P["change"] if i % 2 == part]
        c = [x for _, x in cc]
        s = [(k, score(f"{folder}/{i}.jpg", t)) for i, t, k, _ in P["same"] if i % 2 == part]
        v = np.array([x for _, x in s])
        out[name] = {"ground changes": len(c), "seen": int(np.sum(np.array(c) > limit)), "seen, from or to grass": f"{sum(x > limit for g, x in cc if g)} of {sum(g for g, _ in cc)}",
                     "seen, no grass": f"{sum(x > limit for g, x in cc if not g)} of {sum(not g for g, _ in cc)}", "ground stays": len(s), "false alarm": int((v > limit).sum()),
                     "false alarm by ground": {k: f"{sum(x > limit for q, x in s if q == k)} of {sum(q == k for q, _ in s)}" for k in sorted({q for q, _ in s})},
                     "at 10 % false alarms it would see %": round(100 * float(np.mean(np.array(c) > np.percentile(v, 90)))),
                     "at 25 % false alarms it would see %": round(100 * float(np.mean(np.array(c) > np.percentile(v, 75))))}
    return out


if __name__ == "__main__":
    print(json.dumps(rates(json.load(open(sys.argv[1])), sys.argv[2]), indent=1))
