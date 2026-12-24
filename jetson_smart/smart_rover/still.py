"""How far did the rover come between two moments of rest? Compares still pictures taken before and after, not the movement between."""
from __future__ import annotations

from typing import Optional

import cv2
import numpy as np

from .camera_motion import follow, pick_points, solve


class StillEye:
    def __init__(self, cam, width: int = 640):
        self.cam0, self.cam, self.width, self.before = cam, None, width, []

    def _grey(self, img):
        h, w = img.shape[:2]
        if w > self.width:
            img = cv2.resize(img, (self.width, int(round(h * self.width / w))), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
        if self.cam is None:
            self.cam = self.cam0.for_size(g.shape[1], g.shape[0])
        return g

    def remember(self, pictures):
        """up to three pictures of the rover at rest, before the try"""
        self.before = [self._grey(p) for p in pictures[-3:]]

    def way(self, pictures) -> Optional[float]:
        """metres forward (backward is negative) since then; None when the pictures can't be compared"""
        out = []
        for a, b in zip(self.before, [self._grey(p) for p in pictures[-3:]]):
            if min(a.std(), b.std()) < 6 or min(a.mean(), b.mean()) < 12:
                continue
            p, q, ok = follow(a, b, pick_points(a), win=31, levels=5, back_px=1.0)
            s = solve(self.cam, p[ok], q[ok], lateral_sigma=.02) if ok.sum() >= 25 else None
            if s is not None and s[2].sum() >= 20:
                out.append(float(s[0][0]))
        return float(np.median(out)) if len(out) >= min(2, len(self.before)) and out else None
