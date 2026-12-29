"""Right and wrong on squares cut from REAL photos. Not needed on the Jetson; needs Pillow and the internet.

Photos and labels: COCO val2017 (cocodataset.org) with the COCO-Stuff ground labels (CC BY 4.0). Only photos with a free licence are used
(CC BY, CC BY-SA, no known restrictions, US government). The photos are not kept in this project.

    python real_test.py cut  WORK    (WORK holds ann.zip = annotations_trainval2017.zip and stuff.zip = stuff_annotations_trainval2017.zip)
    python real_test.py count WORK tune|test [--net FILE.py]

One square = the biggest patch of ONE kind of ground in a photo, shrunk to the 32 x 32 points the scanner sees. tune = photos with an even
number (used to set the numbers), test = odd numbers (only for counting)."""
import argparse
import io
import json
import os
import sys
import urllib.request
import zipfile

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ground import CELL_PX, COLS, ROWS                                              # noqa: E402
from judge import GRASS, SOFT, STONE, UNKNOWN, judge, load_network                  # noqa: E402

FREE = {4, 5, 7, 8}                                                                 # licence numbers of COCO
GROUPS = {"soft earth or sand": ("dirt", "sand"), "grass": ("grass",), "stones or gravel": ("rock", "gravel", "stone-other"),
          "hard floor or road": ("pavement", "road", "floor-stone", "platform", "floor-tile")}
TRUTH = {"soft earth or sand": SOFT, "grass": GRASS, "stones or gravel": STONE, "hard floor or road": STONE}
EACH = 75                                                                           # squares per group and half


def cut(work):
    from PIL import Image
    with zipfile.ZipFile(os.path.join(work, "ann.zip")) as z:
        inst = json.loads(z.read("annotations/instances_val2017.json"))
    free = {i["id"] for i in inst["images"] if i["license"] in FREE}
    with zipfile.ZipFile(os.path.join(work, "stuff.zip")) as z:
        cats = json.loads(z.read("annotations/stuff_val2017.json"))["categories"]
        maps = zipfile.ZipFile(io.BytesIO(z.read("annotations/stuff_val2017_pixelmaps.zip")))
    # the pixel maps are paletted: the palette number is the category number
    ids = {g: [c["id"] for c in cats if c["name"] in names] for g, names in GROUPS.items()}
    print(ids)
    names = {int(n[-16:-4]): n for n in maps.namelist() if n.endswith(".png")}
    want = {(g, h): [] for g in GROUPS for h in ("tune", "test")}
    for num in sorted(free & set(names), key=lambda n: (n * 2654435761) % (2 ** 32)):      # a fixed mixed order
        half = "tune" if num % 2 == 0 else "test"
        if all(len(want[g, half]) >= EACH for g in GROUPS):
            continue
        lab = np.array(Image.open(io.BytesIO(maps.read(names[num]))))
        for g in GROUPS:
            if len(want[g, half]) >= EACH:
                continue
            stony = g == "stones or gravel"                                              # stones are small in photos: smaller squares, up to 3 a photo
            m = np.pad(np.isin(lab, ids[g]).astype(np.uint8), 1)
            for _ in range(3 if stony else 1):
                d = cv2.distanceTransform(m, cv2.DIST_C, 3)
                d[: int(d.shape[0] * (0.25 if stony else 0.4))] = 0                        # ground, not far away or up in the sky
                side = min(int(2 * d.max()) - 1, 192)
                if side < (48 if stony else 80) or len(want[g, half]) >= EACH:
                    break
                i, j = np.unravel_index(d.argmax(), d.shape)
                y, x = max(0, int(i) - 1 - side // 2), max(0, int(j) - 1 - side // 2)
                want[g, half].append((num, y, x, side))
                m[y + 1:y + side + 1, x + 1:x + side + 1] = 0
    os.makedirs(os.path.join(work, "photos"), exist_ok=True)
    out = []
    for (g, half), lst in want.items():
        for k, (num, y, x, side) in enumerate(lst):
            path = os.path.join(work, "photos", "%012d.jpg" % num)
            if not os.path.exists(path):
                req = urllib.request.Request("http://images.cocodataset.org/val2017/%012d.jpg" % num, headers={"User-Agent": "generic-research-client/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                    f.write(r.read())
            out.append({"group": g, "half": half, "photo": num, "y": y, "x": x, "side": side})
        print(half, g, len(lst))
    with open(os.path.join(work, "squares.json"), "w") as f:
        json.dump(out, f)


def square(work, s):
    img = cv2.imread(os.path.join(work, "photos", "%012d.jpg" % s["photo"]))
    p = img[s["y"]:s["y"] + s["side"], s["x"]:s["x"] + s["side"]]
    return cv2.resize(p, (CELL_PX, CELL_PX), interpolation=cv2.INTER_AREA)


def one_answer(patch, judger):
    """the patch laid mirrored over the whole view from above; the answer for a square in the middle"""
    two = np.vstack([np.hstack([patch, patch[:, ::-1]]), np.hstack([patch[::-1], patch[::-1, ::-1]])])
    view = np.tile(two, (ROWS // 2, COLS // 2, 1))
    labels = judger(view, np.full(view.shape[:2], 255, np.uint8), [100.0] * ROWS)
    return int(labels[ROWS // 2, COLS // 2])


def count(work, half, judger=judge):
    with open(os.path.join(work, "squares.json")) as f:
        squares = [s for s in json.load(f) if s["half"] == half]
    table = {g: [0, 0, 0, 0] for g in GROUPS}
    for s in squares:
        table[s["group"]][one_answer(square(work, s), judger)] += 1
    return table


def report(table):
    print("really \\ said          soft  grass  stone  do not know")
    for g, t in table.items():
        print("%-21s %5d  %5d  %5d  %5d" % (g, t[SOFT], t[GRASS], t[STONE], t[UNKNOWN]))
    total = sum(sum(t) for t in table.values())
    right = sum(t[TRUTH[g]] for g, t in table.items())
    unsure = sum(t[UNKNOWN] for t in table.values())
    bad = sum(table[g][SOFT] for g in ("stones or gravel", "hard floor or road"))
    hard = sum(sum(table[g]) for g in ("stones or gravel", "hard floor or road"))
    print("right %d, wrong %d, not sure %d of %d.  Stone or hard floor called SOFT: %d of %d" % (right, total - right - unsure, unsure, total, bad, hard))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=["cut", "count"])
    p.add_argument("work")
    p.add_argument("half", nargs="?", default="test")
    p.add_argument("--net")
    a = p.parse_args()
    if a.what == "cut":
        cut(a.work)
    else:
        report(count(a.work, a.half, load_network(a.net) if a.net else judge))
