"""A very small learned judge (a forest of decision trees, OpenCV only), taught on real photos by train_tiny.py.
Use: scanner.py --net tiny_net.py. It says SOFT only when most trees agree; in doubt it says "do not know"."""
import os

import cv2
import numpy as np

MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiny_forest.yml.gz")
SOFT_SURE = 0.75          # this share of the trees must say soft. Set on the "tune" photos of real_test.py
GRASS_SURE = 0.45
STONE_SURE = 0.65          # higher: smooth sand is then more often grey than red
_forest = None


def features(square):
    """54 numbers about one 32 x 32 square: colour and how rough it is"""
    hsv = cv2.cvtColor(square, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(square, cv2.COLOR_BGR2LAB).astype(np.float32)
    grey = cv2.cvtColor(square, cv2.COLOR_BGR2GRAY).astype(np.float32)
    f = list(lab.reshape(-1, 3).mean(0)) + list(lab.reshape(-1, 3).std(0))
    f += list(np.bincount(hsv[..., 0].ravel() // 15, minlength=12) / 1024.0)
    f += list(np.bincount(hsv[..., 1].ravel() // 43, minlength=6) / 1024.0)
    level = max(float(grey.mean()), 20.0)
    for size in (1, 2, 4):                                        # roughness, fine to coarse, measured against the brightness
        g = cv2.resize(grey, (32 // size, 32 // size), interpolation=cv2.INTER_AREA)
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        m = cv2.magnitude(gx, gy) / level
        ax, ay = float(np.abs(gx).mean()) / level, float(np.abs(gy).mean()) / level
        f += [float(m.mean()), float(m.std()), float(np.percentile(m, 90)), float((m > 1.0).mean()), abs(ax - ay) / (ax + ay + 1e-6), float(g.std()) / level]
    c = grey[1:-1, 1:-1]                                          # which way the neighbours are brighter (texture)
    code = sum(((grey[1 + dy:31 + dy, 1 + dx:31 + dx] > c + 4) << k) for k, (dy, dx) in enumerate(((-1, 0), (0, 1), (1, 0), (0, -1))))
    f += list(np.bincount(np.asarray(code, np.int64).ravel(), minlength=16)[:12] / 900.0)
    return np.array(f, np.float32)


def shares(forest, x):
    """share of the trees for soft, grass, stone"""
    votes = forest.getVotes(x, 0)
    names, counts = votes[0].astype(int), votes[1:].astype(np.float32)
    out = np.zeros((len(x), 4), np.float32)
    out[:, names] = counts / counts.sum(1, keepdims=True)
    return out[:, 1:4]


def decide(p):
    soft, grass, stone = p
    if stone >= STONE_SURE:
        return 3
    if grass >= GRASS_SURE:
        return 2
    if soft >= SOFT_SURE:
        return 1
    return 0


def classify(squares):
    global _forest
    if _forest is None:
        _forest = cv2.ml.RTrees_load(MODEL)
    x = np.stack([features(s) for s in squares])
    return [decide(p) for p in shares(_forest, x)]
