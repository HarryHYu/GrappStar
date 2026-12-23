"""Cuts square pieces of real ground out of free photos, for smart_rover.sim.slip_clips. Needs pillow.

    python3 tools/ground_photos.py stuff_val2017_pixelmaps.zip OUT_FOLDER PHOTO_FOLDER [PHOTO_FOLDER ...]

Photos and labels as in colour_check.py. Biggest square that is all one ground, at least 110 points wide, no burnt-out white in it. The pieces are not in this project."""
import io
import os
import sys
import zipfile

import cv2
import numpy as np
from PIL import Image

KIND = {"grass": (124, 145), "soil": (111, 136), "sand": (154,), "gravel": (125,), "paving": (140, 149)}


def main(z, out, *folders):
    os.makedirs(out, exist_ok=True)
    z, best = zipfile.ZipFile(z), {k: [] for k in KIND}
    for d in folders:
        for f in sorted(os.listdir(d)):
            lab = np.array(Image.open(io.BytesIO(z.read("stuff_val2017_pixelmaps/" + f[:-4].zfill(12) + ".png"))))
            for k, ids in KIND.items():
                m = np.pad(np.isin(lab, ids).astype(np.uint8), 1)
                q = cv2.distanceTransform(m, cv2.DIST_C, 3)
                s = int(2 * q.max()) - 1
                if s >= 110:
                    i, j = np.unravel_index(q.argmax(), q.shape)
                    best[k].append((s, d, f, max(0, i - 1 - s // 2), max(0, j - 1 - s // 2)))
    for k, v in best.items():
        n = 0
        for s, d, f, i, j in sorted(v, reverse=True):
            img = cv2.imread(os.path.join(d, f))[i:i + s, j:j + s]
            if min(img.shape[:2]) < 110 or cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).std() < 5 or (img.min(2) > 235).mean() > .02:
                continue
            q = min(img.shape[:2])
            cv2.imwrite(os.path.join(out, f"{n:02d}_{k}_{f[:-4]}.jpg"), img[:q, :q], [1, 95])
            n += 1
            if n == 8:
                break
        print(k, n)


if __name__ == "__main__":
    main(*sys.argv[1:])
