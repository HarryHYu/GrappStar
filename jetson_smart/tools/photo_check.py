"""How often does the check for people and animals miss somebody? Counted on real photos.

    python3 tools/photo_check.py instances_val2017.json FOLDER [FOLDER ...]

Photos and labels: COCO val2017 (cocodataset.org), only photos with a free licence (CC BY, CC BY-SA, no known restrictions, US government)
named by their number. The model's makers trained it on other photos of the same collection, so a garden may be harder than this."""
import json
import multiprocessing as mp
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cv2  # noqa: E402

from smart_rover.seeing import Watcher  # noqa: E402

ALIVE = {1, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25}
W = None


def one(f):
    global W
    if W is None:
        cv2.setNumThreads(1)
        W = Watcher()
    k = W.look(cv2.imread(f))
    return int(os.path.basename(f)[:-4]), k.ok, bool(k.alive())


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    H = {i["id"]: i["height"] for i in d["images"]}
    tall = {}
    for a in d["annotations"]:
        if a["category_id"] in ALIVE:
            tall[a["image_id"]] = max(tall.get(a["image_id"], 0), a["bbox"][3] / H[a["image_id"]])
    fs = [os.path.join(p, f) for p in sys.argv[2:] for f in sorted(os.listdir(p)) if f.endswith(".jpg")]
    with mp.Pool(4) as p:
        R = p.map(one, fs, chunksize=16)
    out = {"photos": len(R)}
    for n, sel in (("somebody taller than a quarter of the picture", lambda t: t > .25), ("somebody smaller, over a tenth", lambda t: .1 < t <= .25),
                   ("somebody smaller than a tenth", lambda t: 0 < t <= .1), ("nobody", lambda t: t == 0)):
        q = [r for r in R if sel(tall.get(r[0], 0))]
        out[n] = {"photos": len(q), "suggestion refused": sum(r[2] or not r[1] for r in q), "not refused": sum(r[1] and not r[2] for r in q)}
    print(json.dumps(out, indent=1))
