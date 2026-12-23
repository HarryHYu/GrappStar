"""What do the simple colour limits say about real ground?   python3 tools/colour_check.py stuff_val2017_pixelmaps.zip FOLDER [FOLDER ...]

Photos as in photo_check.py, ground labels: COCO-Stuff (cocodataset.org, CC BY 4.0). Needs pillow. For every photo with enough of a kind
of ground: which share of it is called grass, which soil; "all" = more than 93 % of it, what a throwing spot would need."""
import io
import json
import multiprocessing as mp
import os
import sys
import zipfile

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from smart_rover.anchor_spot import GRASS, SOIL, ground_kind  # noqa: E402

REAL = {"grass": (124, 145), "soil": (111, 136), "sand": (154,), "gravel, stone": (125, 150, 162, 116), "paving, road": (140, 149, 144), "snow, water, leaves": (159, 178, 129)}


def one(a):
    f, z = a
    cv2.setNumThreads(1)
    n = "stuff_val2017_pixelmaps/" + os.path.basename(f)[:-4].zfill(12) + ".png"
    lab, k = np.array(Image.open(io.BytesIO(zipfile.ZipFile(z).read(n)))), ground_kind(cv2.imread(f))
    out = []
    for name, ids in REAL.items():
        m = np.isin(lab, ids)
        if m.mean() > .03:
            out.append((name, float((k[m] == GRASS).mean()), float((k[m] == SOIL).mean())))
    return out


if __name__ == "__main__":
    fs = [(os.path.join(p, f), sys.argv[1]) for p in sys.argv[2:] for f in sorted(os.listdir(p)) if f.endswith(".jpg")]
    with mp.Pool(4) as p:
        R = [x for r in p.map(one, fs, chunksize=16) for x in r]
    o = {}
    for name in REAL:
        v = np.array([r[1:] for r in R if r[0] == name])
        o[name] = {"photos": len(v), "called grass %": round(100 * v[:, 0].mean()), "called soil %": round(100 * v[:, 1].mean()),
                   "photos all called grass": int((v[:, 0] > .93).sum()), "photos all called soil or grass": int((v.sum(1) > .93).sum())}
    print(json.dumps(o, indent=1))
