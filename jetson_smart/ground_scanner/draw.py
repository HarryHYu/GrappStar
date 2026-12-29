"""The picture on the screen: camera, squares lying on the ground, the circle and the few words. Look of the film."""
import math

import cv2
import numpy as np

from ground import CELL, COLS, ROWS
from judge import GRASS, SOFT, STONE, UNKNOWN

COLOUR = {SOFT: (90, 220, 90), GRASS: (40, 215, 255), STONE: (60, 60, 245), UNKNOWN: (150, 150, 150)}       # BGR
ALPHA = {SOFT: 0.34, GRASS: 0.36, STONE: 0.42, UNKNOWN: 0.14}
FONT = cv2.FONT_HERSHEY_DUPLEX


def words(picture, text, x, y, size, anchor="left"):
    k = picture.shape[1] / 1920
    thick = max(1, int(round(size * k * 1.4)))
    (tw, _), _ = cv2.getTextSize(text, FONT, size * k, thick)
    x = int(x - (tw / 2 if anchor == "middle" else tw if anchor == "right" else 0))
    cv2.putText(picture, text, (x, int(y)), FONT, size * k, (20, 22, 26), thick + max(2, int(4 * k)), cv2.LINE_AA)
    cv2.putText(picture, text, (x, int(y)), FONT, size * k, (255, 255, 255), thick, cv2.LINE_AA)


def grid(picture, camera, labels):
    h, w = picture.shape[:2]
    paint, weight = np.zeros_like(picture), np.zeros((h, w), np.float32)
    outlines = []
    for r in range(ROWS):
        for c in range(COLS):
            p = camera.cell_corners(r, c, w, h)
            if p is None:
                continue
            centre = p.mean(axis=0)
            q = np.round(centre + (p - centre) * 0.92).astype(np.int32)      # a small gap between the squares
            k = int(labels[r, c])
            cv2.fillConvexPoly(paint, q, COLOUR[k], cv2.LINE_8)
            cv2.fillConvexPoly(weight, q, ALPHA[k], cv2.LINE_8)
            outlines.append((q, k))
    a = weight[..., None]
    ys = np.nonzero(a.max(axis=1))[0]
    if len(ys):
        s = slice(ys[0], ys[-1] + 1)
        picture[s] = (picture[s] * (1 - a[s]) + paint[s] * a[s]).astype(np.uint8)
    for q, k in outlines:
        if k != UNKNOWN:
            cv2.polylines(picture, [q], True, COLOUR[k], max(1, w // 960), cv2.LINE_AA)
    return picture


def ring(picture, camera, spot):
    """the circle lying on the ground around the best square, with its distance"""
    h, w = picture.shape[:2]
    x, z = camera.cell_centre(spot[0], spot[1], w, h)
    pts = [camera.project(x + CELL * 0.9 * math.cos(a), z + CELL * 0.9 * math.sin(a), w, h) for a in np.linspace(0, 2 * math.pi, 49)]
    if any(p is None for p in pts):
        return picture
    pts = np.round(np.array(pts)).astype(np.int32)
    t = max(2, w // 320)
    cv2.polylines(picture, [pts], True, (20, 22, 26), t + 4, cv2.LINE_AA)
    cv2.polylines(picture, [pts], True, (255, 255, 255), t, cv2.LINE_AA)
    metres = math.hypot(x, z)
    top = pts[:, 1].min()
    words(picture, "%.1f m" % metres, pts[:, 0].mean(), max(top - h * 0.025, h * 0.06), 2.0, "middle")
    return picture


def screen(picture, camera, labels, spot, note="", show_horizon=False, why="no good spot seen", warn=""):
    h, w = picture.shape[:2]
    grid(picture, camera, labels)
    if spot is not None:
        ring(picture, camera, spot)
    else:
        words(picture, why, w / 2, h * 0.09, 1.3, "middle")
    words(picture, "computer guess, not measured", w * 0.985, h * 0.965, 0.9, "right")
    if show_horizon:                                   # while height and tilt are being set
        y = int(camera.horizon(w, h))
        if 0 <= y < h:
            cv2.line(picture, (0, y), (w, y), (255, 255, 255), 1, cv2.LINE_AA)
            words(picture, "this line must lie where flat ground would end", w * 0.02, y - 8, 0.8)
    if warn:                                           # stays as long as something weaker than wanted is running
        words(picture, warn, w * 0.02, h * 0.965, 0.8)
    if note:
        words(picture, note, w * 0.02, h * 0.05, 0.9)
    return picture
