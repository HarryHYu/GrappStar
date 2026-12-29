"""The table that counts: the old judge and the new one on the same squares, from sets that taught neither.

    python count_ground.py SQUARES           SQUARES = the folder of squares.py"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground_net as G                                                          # noqa: E402
import judge as J                                                               # noqa: E402
from ground import CELL_PX, COLS, ROWS                                          # noqa: E402
from squares import NAMES                                                       # noqa: E402


def answer(judger, pic, px):
    """the square laid mirrored over the whole view, the answer in the middle: the same way as in the scanner, with the same guards"""
    small = cv2.resize(pic, (px, px), interpolation=cv2.INTER_AREA)
    two = np.vstack([np.hstack([small, small[:, ::-1]]), np.hstack([small[::-1], small[::-1, ::-1]])])
    view = np.ascontiguousarray(np.tile(two, (ROWS // 2, COLS // 2, 1)))
    return int(judger(view, np.full(view.shape[:2], 255, np.uint8), [100.0] * ROWS)[ROWS // 2, COLS // 2])


def main(folder):
    here = os.path.dirname(os.path.abspath(__file__))
    judges = [("rules", J.judge, CELL_PX), ("old (tiny_net)", J.load_network(os.path.join(here, "tiny_net.py")), CELL_PX),
              ("new (ground_net)", J.load_network(os.path.join(here, "ground_net.py")), G.PX)]
    for name, title, keep in (("gooseex", "GOOSE-Ex: never taught, never used to set a number", None), ("coco_val", "COCO val, odd photos (old and new were taught on OTHER photos of the same collection)", "test")):
        d = np.load(os.path.join(folder, name + ".npz"))
        sel = [i for i, t in enumerate(d["tag"]) if keep is None or str(t) == keep]
        print("\n" + title)
        print("%-18s %-22s %5s %5s %5s %5s" % ("judge", "really", "soft", "grass", "stone", "?"))
        for label, judger, px in judges:
            tab = {k: [0, 0, 0, 0] for k in NAMES}
            for i in sel:
                tab[int(d["kind"][i])][answer(judger, d["pics"][i], px)] += 1
            for k, t in tab.items():
                print("%-18s %-22s %5d %5d %5d %5d" % (label, NAMES[k], t[1], t[2], t[3], t[0]))
            soft, hard = tab[1], [a + b for a, b in zip(tab[3], tab[4])]
            print("%-18s earth/sand called soft %d of %d (%.0f %%); stone/hard floor called soft %d of %d (%.1f of 100)" %
                  (label, soft[1], sum(soft), 100 * soft[1] / max(sum(soft), 1), hard[1], sum(hard), 100 * hard[1] / max(sum(hard), 1)))


if __name__ == "__main__":
    main(sys.argv[1])
