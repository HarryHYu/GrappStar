"""Cuts labelled 64 x 64 squares of ONE kind of ground out of free photo sets, one file per set. Not needed on the Jetson.

    python squares.py WORK OUT        WORK holds coco/ and goose/ with the downloads (names and checksums in SOURCES.md)

coco_train   COCO train2017 photos (free licences only) + COCO-Stuff labels, CC BY 4.0           -> teaching
coco_val     COCO val2017, the same labels                                                        -> even photos: setting numbers; odd: counting
goose        GOOSE 2D validation (German off road, a car), CC BY-SA 4.0                           -> teaching, some drives for setting numbers
gooseex      GOOSE-Ex 2D validation (an excavator and a walking robot), CC BY-SA 4.0              -> ONLY counting, never taught"""
import io
import json
import os
import sys
import zipfile

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real_test as R                                               # noqa: E402

PX = 64
SOFT, GRASS, STONE, HARD = 1, 2, 3, 4
NAMES = {SOFT: "earth or sand", GRASS: "grass", STONE: "stones or gravel", HARD: "hard floor or road"}
COCO = {SOFT: ("dirt", "sand"), GRASS: ("grass",), STONE: ("rock", "gravel", "stone-other"), HARD: ("pavement", "road", "floor-stone", "platform", "floor-tile")}
GOOSE = {SOFT: ("soil",), GRASS: ("low_grass", "high_grass"), STONE: ("gravel", "rock", "cobble"), HARD: ("asphalt", "sidewalk", "bikeway")}


def cut_one(img, lab, ids, rng, most, least=64):
    """up to `most` squares that hold only these label numbers, from the lower part of the photo"""
    out = []
    m = np.isin(lab, ids).astype(np.uint8)
    m[: int(m.shape[0] * 0.3)] = 0
    m = np.pad(m, 1)
    for _ in range(most):
        d = cv2.distanceTransform(m, cv2.DIST_C, 3)
        top = int(d.max())
        side = min(2 * top - 1, int(rng.integers(96, 224)))
        if side < least:
            break
        ys, xs = np.nonzero(d > side // 2)
        k = int(rng.integers(len(ys)))
        y, x = int(ys[k]) - 1 - side // 2, int(xs[k]) - 1 - side // 2
        if y < 0 or x < 0:
            break
        out.append((cv2.resize(img[y:y + side, x:x + side], (PX, PX), interpolation=cv2.INTER_AREA), side))
        m[y + 1:y + side + 1, x + 1:x + side + 1] = 0
    return out


class Box:
    def __init__(self, caps):
        self.caps, self.pics, self.kind, self.tag = dict(caps), [], [], []

    def room(self, k):
        return self.caps[k] - self.kind.count(k)

    def add(self, k, pic, tag):
        if self.room(k) > 0:
            self.pics.append(pic)
            self.kind.append(k)
            self.tag.append(tag)

    def save(self, path):
        np.savez_compressed(path, pics=np.stack(self.pics), kind=np.array(self.kind), tag=np.array(self.tag))
        print(os.path.basename(path), {NAMES[k]: self.kind.count(k) for k in NAMES}, flush=True)


def goose(path, box, seed, prefix="", rare=2, least=64):
    rng = np.random.default_rng(seed)
    z = zipfile.ZipFile(path)
    rows = [l.split(",") for l in z.read(prefix + "goose_label_mapping.csv").decode().split("\n")[1:] if l.strip()]
    ids = {k: [int(r[1]) for r in rows if r[0] in v] for k, v in GOOSE.items()}
    labels = sorted(n for n in z.namelist() if n.endswith("_labelids.png"))
    images = {n.split("/")[-1].rsplit("_windshield_vis.png", 1)[0].rsplit("_camera_left.png", 1)[0]: n
              for n in z.namelist() if n.endswith(("_windshield_vis.png", "_camera_left.png"))}
    rng.shuffle(labels)
    for n in labels:
        if all(box.room(k) <= 0 for k in ids):
            break
        key = n.split("/")[-1].rsplit("_labelids.png", 1)[0]
        key = key.rsplit("_camera_left", 1)[0]
        if key not in images:
            continue
        lab = np.array(Image.open(io.BytesIO(z.read(n))))
        need = [k for k in ids if box.room(k) > 0 and (np.isin(lab, ids[k])).mean() > 0.01]
        if not need:
            continue
        img = cv2.imdecode(np.frombuffer(z.read(images[key]), np.uint8), cv2.IMREAD_COLOR)
        if img.shape[:2] != lab.shape[:2]:
            lab = cv2.resize(lab, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
        drive = n.split("/")[-2]
        for k in need:
            for pic, _ in cut_one(img, lab, ids[k], rng, rare if k in (STONE, HARD) and rare > 2 else 2 if k in (SOFT, STONE) else 1, least):
                box.add(k, pic, drive)


def coco(work, box, split):
    """split: train, or val (then the tag says tune for even and test for odd photo numbers)"""
    rng = np.random.default_rng(5)
    with zipfile.ZipFile(os.path.join(work, "ann.zip")) as z:
        inst = json.loads(z.read("annotations/instances_%s2017.json" % split))
    free = sorted((i["id"] for i in inst["images"] if i["license"] in R.FREE), key=lambda n: (n * 2654435761) % (2 ** 32))
    del inst
    with zipfile.ZipFile(os.path.join(work, "stuff.zip")) as z:
        cats = json.loads(z.read("annotations/stuff_val2017.json"))["categories"]
        if split == "val":
            maps = zipfile.ZipFile(io.BytesIO(z.read("annotations/stuff_val2017_pixelmaps.zip")))
        else:
            maps = zipfile.ZipFile(os.path.join(work, "annotations", "stuff_train2017_pixelmaps.zip"))
    names = {int(n[-16:-4]): n for n in maps.namelist() if n.endswith(".png")}
    ids = {k: [c["id"] for c in cats if c["name"] in v] for k, v in COCO.items()}
    folder = os.path.join(work, "photos" if split == "val" else "train")
    os.makedirs(folder, exist_ok=True)
    for num in free:
        if all(box.room(k) <= 0 for k in ids):
            break
        if num not in names:
            continue
        path = os.path.join(folder, "%012d.jpg" % num)
        # only photos that are already here, or that have the rare kinds in them, are fetched
        have = os.path.exists(path)
        if not have and split == "train":
            continue
        lab = np.array(Image.open(io.BytesIO(maps.read(names[num]))))
        need = [k for k in ids if box.room(k) > 0 and np.isin(lab, ids[k]).mean() > 0.02]
        if not need:
            continue
        if not have:
            import urllib.request
            req = urllib.request.Request("http://images.cocodataset.org/val2017/%012d.jpg" % num, headers={"User-Agent": "generic-research-client/1.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
        img = cv2.imread(path)
        tag = "train" if split == "train" else ("tune" if num % 2 == 0 else "test")
        for k in need:
            for pic, _ in cut_one(img, lab, ids[k], rng, 2 if k in (SOFT, STONE) else 1, 48):
                box.add(k, pic, tag)


def main(work, out):
    os.makedirs(out, exist_ok=True)
    g = os.path.join(work, "goose")
    b = Box({SOFT: 900, GRASS: 500, STONE: 700, HARD: 500})
    goose(os.path.join(g, "goose_val.zip"), b, 1)
    b.save(os.path.join(out, "goose.npz"))
    b = Box({SOFT: 200, GRASS: 200, STONE: 200, HARD: 200})
    goose(os.path.join(g, "gooseex_val.zip"), b, 2, "gooseEx_2d_val/", 6, 48)      # few stones there: up to 6 a photo
    b.save(os.path.join(out, "gooseex.npz"))
    b = Box({SOFT: 1500, GRASS: 500, STONE: 700, HARD: 600})
    coco(os.path.join(work, "coco"), b, "train")
    b.save(os.path.join(out, "coco_train.npz"))
    b = Box({SOFT: 200, GRASS: 200, STONE: 200, HARD: 200})
    coco(os.path.join(work, "coco"), b, "val")
    b.save(os.path.join(out, "coco_val.npz"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
