"""Teaches tiny_net.py on squares from COCO train2017 photos (free licences only; other photos than real_test.py uses).

    python train_tiny.py WORK    (ann.zip and stuff.zip as in real_test.py; downloads some hundred photos)"""
import concurrent.futures as cf
import io
import json
import os
import sys
import urllib.request
import zipfile

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real_test as R                          # noqa: E402
from forest import convert                     # noqa: E402
import tiny_net as N                           # noqa: E402

EACH = 500                                     # squares per group
SOFT_EACH = 1500                               # more earth and sand: with 500 it hardly ever dared to say soft


def quota(g):
    return SOFT_EACH if g == "soft earth or sand" else EACH


def pick(work):
    from PIL import Image
    with zipfile.ZipFile(os.path.join(work, "ann.zip")) as z:
        inst = json.loads(z.read("annotations/instances_train2017.json"))
    free = sorted((i["id"] for i in inst["images"] if i["license"] in R.FREE), key=lambda n: (n * 2654435761) % (2 ** 32))
    del inst
    with zipfile.ZipFile(os.path.join(work, "stuff.zip")) as z:
        cats = json.loads(z.read("annotations/stuff_val2017.json"))["categories"]
        z.extract("annotations/stuff_train2017_pixelmaps.zip", work)
    maps = zipfile.ZipFile(os.path.join(work, "annotations", "stuff_train2017_pixelmaps.zip"))
    names = {int(n[-16:-4]): n for n in maps.namelist() if n.endswith(".png")}
    ids = {g: [c["id"] for c in cats if c["name"] in v] for g, v in R.GROUPS.items()}
    want = {g: [] for g in R.GROUPS}
    for num in free:
        if all(len(v) >= quota(g) for g, v in want.items()):
            break
        if num not in names:
            continue
        lab = np.array(Image.open(io.BytesIO(maps.read(names[num]))))
        for g in R.GROUPS:
            if len(want[g]) >= quota(g):
                continue
            stony = g == "stones or gravel"
            m = np.pad(np.isin(lab, ids[g]).astype(np.uint8), 1)
            for _ in range(3 if stony else 1):
                d = cv2.distanceTransform(m, cv2.DIST_C, 3)
                d[: int(d.shape[0] * (0.25 if stony else 0.4))] = 0
                side = min(int(2 * d.max()) - 1, 192)
                if side < (48 if stony else 80) or len(want[g]) >= quota(g):
                    break
                i, j = np.unravel_index(d.argmax(), d.shape)
                y, x = max(0, int(i) - 1 - side // 2), max(0, int(j) - 1 - side // 2)
                want[g].append((num, y, x, side))
                m[y + 1:y + side + 1, x + 1:x + side + 1] = 0
    return want


def fetch(work, num):
    path = os.path.join(work, "train", "%012d.jpg" % num)
    if not os.path.exists(path):
        req = urllib.request.Request("http://images.cocodataset.org/train2017/%012d.jpg" % num, headers={"User-Agent": "generic-research-client/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
    return path


def main(work):
    want = pick(work)
    print({g: len(v) for g, v in want.items()}, flush=True)
    os.makedirs(os.path.join(work, "train"), exist_ok=True)
    with cf.ThreadPoolExecutor(12) as p:
        list(p.map(lambda n: fetch(work, n), {s[0] for v in want.values() for s in v}))
    rng = np.random.default_rng(1)
    X, Y = [], []
    for g, v in want.items():
        for num, y, x, side in v:
            img = cv2.imread(fetch(work, num))
            sq = cv2.resize(img[y:y + side, x:x + side], (32, 32), interpolation=cv2.INTER_AREA)
            for k in (sq, sq[:, ::-1]):
                light = rng.uniform(0.7, 1.2)                      # other daylight
                X.append(N.features(np.clip(k * light, 0, 255).astype(np.uint8)))
                Y.append(R.TRUTH[g])
    X, Y = np.stack(X), np.array(Y, np.int32)
    forest = cv2.ml.RTrees_create()
    forest.setMaxDepth(9)
    forest.setMinSampleCount(8)
    forest.setActiveVarCount(8)
    forest.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER, 60, 0))
    cv2.setRNGSeed(1)
    forest.train(X, cv2.ml.ROW_SAMPLE, Y)
    raw = os.path.join(work, "tiny_forest.yml.gz")        # needs OpenCV 4 (cv2.ml); the scanner itself does not
    forest.save(raw)
    convert(raw, N.MODEL)
    print("taught on", len(Y) // 2, "squares;", os.path.getsize(N.MODEL) // 1000, "kB")


if __name__ == "__main__":
    main(sys.argv[1])
