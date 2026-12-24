"""Does the ground change in front of me? Colour and texture of the strip ahead against the ground just driven over.

It sees a CHANGE, not softness. Firm sand and soft sand look the same, and a shadow looks like a change."""
from __future__ import annotations

from collections import deque
from typing import Optional

import cv2
import numpy as np

# how much each difference counts (chosen on real photos, tools/change_photos.py): brightness, green-red, blue-yellow, grain fine, grain coarse
WEIGHT = np.array([0.35, 1.0, 0.8, 0.25, 0.25])
FLOOR = np.array([9.0, 2.5, 3.5, .20, .20])          # differences this small are normal on one kind of ground
LIMIT = 2.0


def look(img: np.ndarray, box) -> Optional[np.ndarray]:
    """five numbers for every little square of a part (x0, y0, x1, y1) of the picture"""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    p = img[max(0, y0):y1, max(0, x0):x1]
    if p.shape[0] < 16 or p.shape[1] < 32:
        return None
    lab = cv2.cvtColor(p, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]
    f1, f2 = L - cv2.GaussianBlur(L, (0, 0), 1.5), cv2.GaussianBlur(L, (0, 0), 1.5) - cv2.GaussianBlur(L, (0, 0), 5)
    n = max(8, min(p.shape[:2]) // 6)
    h, w = p.shape[0] // n, p.shape[1] // n
    c = lambda a: cv2.resize(a[:h * n, :w * n], (w, h), interpolation=cv2.INTER_AREA).ravel()          # noqa: E731
    return np.stack([c(L), c(lab[..., 1]), c(lab[..., 2]), np.log(1 + np.sqrt(c(f1 * f1))), np.log(1 + np.sqrt(c(f2 * f2)))], 1)


def differ(known: np.ndarray, ahead: np.ndarray, weight=WEIGHT) -> float:
    """0 = the same ground; over LIMIT = it changes"""
    m, q = np.median(known, 0), np.median(ahead, 0)
    spread = 1.48 * np.median(np.abs(known - m), 0) + FLOOR
    return float(np.sqrt(np.sum((weight * (q - m) / spread) ** 2)))


class GroundAhead:
    def __init__(self, cam, near=(.5, 1.0), ahead=(1.2, 2.0), half_w=.25, limit=LIMIT):
        """near, ahead: metres in front of the camera; half_w: half of the rover's track"""
        self.cam, self.near, self.ahead, self.w, self.limit = cam, near, ahead, half_w, limit
        self.known = deque(maxlen=8)             # the last metre: one look every 12 cm of way
        self.way = 1e9

    def _box(self, img, d):
        h, w = img.shape[:2]
        c = self.cam.for_size(w, h)
        a, b, e = c.world_to_pixel(-self.w, d[1]), c.world_to_pixel(self.w, d[1]), c.world_to_pixel(0, d[0])
        if not (a and b and e):
            return None
        return max(0, a[0]), max(0, a[1]), min(w, b[0]), min(h, e[1])

    def update(self, img, way_m: float = .02) -> Optional[float]:
        """way_m: how far the rover came since the last picture. Returns the difference, None while it does not know the ground yet."""
        self.way += way_m
        b, a = self._box(img, self.near), self._box(img, self.ahead)
        k = look(img, b) if b else None
        q = look(img, a) if a else None
        d = None if q is None or len(self.known) < 3 else differ(np.concatenate(self.known), q)
        if k is not None and self.way >= .12:
            self.known.append(k)
            self.way = 0.0
        return d
