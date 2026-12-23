"""Is there a person, an animal, a car or glass in the picture? A small open model (YOLOX nano, Apache 2.0) in plain OpenCV.

It looks three times: at the whole picture and at its left and right part, so that small far figures get bigger. The threshold is
low on purpose: a refusal too many costs a minute, a missed child costs an eye. IT STILL MISSES SOME (SMART_ROVER.md): eyes decide."""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import cv2
import numpy as np

MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models", "yolox_nano.onnx")
SHA = "c789161ed43c8269fcd4e67c67eeeb4e80c622da2eb296a20bc6007bd18a0b7d"
NAMES = {0: "person", 14: "bird", 15: "cat", 16: "dog", 17: "horse", 18: "sheep", 19: "cow", 20: "elephant", 21: "bear", 22: "zebra", 23: "giraffe"}
CARS = {1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 6: "train", 7: "truck"}
THINGS = {13: "bench", 39: "bottle", 40: "glass", 41: "cup", 45: "bowl", 56: "chair", 57: "couch", 58: "plant pot", 60: "table", 62: "screen", 32: "ball", 75: "vase",
          24: "backpack", 26: "bag", 28: "suitcase", 36: "skateboard"}


@dataclass
class Seen:
    name: str
    score: float
    box: Tuple[float, float, float, float]          # x0 y0 x1 y1, pixels
    kind: str                                       # "alive", "car", "thing"


@dataclass
class Look:
    ok: bool                                        # False: the check could not be made
    why: str = ""
    seen: List[Seen] = field(default_factory=list)

    def alive(self):
        return [s for s in self.seen if s.kind == "alive"]


class Watcher:
    def __init__(self, path: str = MODEL, alive_score: float = 0.15, thing_score: float = 0.30, size: int = 416):
        self.alive_score, self.thing_score, self.size = alive_score, thing_score, size
        self.net, self.why = None, ""
        try:
            if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
                raise ValueError("it is not the file it should be")
            self.net = cv2.dnn.readNetFromONNX(path)
        except Exception as e:                      # without eyes for people there is no suggestion
            self.why = f"the model that looks for people is missing: {e}"
        g = []
        for s in (8, 16, 32):
            n = size // s
            yy, xx = np.mgrid[0:n, 0:n]
            g.append(np.c_[xx.ravel(), yy.ravel(), np.full(n * n, s)])
        self.grid = np.concatenate(g).astype(np.float32)

    def _once(self, img, x_off):
        h, w = img.shape[:2]
        r = self.size / max(h, w)
        q = cv2.resize(img, (max(1, int(w * r)), max(1, int(h * r))))
        p = np.full((self.size, self.size, 3), 114, np.uint8)
        p[:q.shape[0], :q.shape[1]] = q
        self.net.setInput(p.transpose(2, 0, 1)[None].astype(np.float32))
        o = self.net.forward()[0]
        s = o[:, 4:5] * o[:, 5:]
        out = []
        for group, kind, lim in ((NAMES, "alive", self.alive_score), (CARS, "car", self.thing_score), (THINGS, "thing", self.thing_score)):
            ids = list(group)
            k = s[:, ids].argmax(1)
            v = s[np.arange(len(s)), np.array(ids)[k]]
            sel = np.flatnonzero(v > lim)
            c = (o[sel, :2] + self.grid[sel, :2]) * self.grid[sel, 2:3]
            wh = np.exp(o[sel, 2:4]) * self.grid[sel, 2:3]
            for i, a, b in zip(sel, (c - wh / 2) / r, (c + wh / 2) / r):
                out.append(Seen(group[ids[k[i]]], float(v[i]), (float(a[0]) + x_off, float(a[1]), float(b[0]) + x_off, float(b[1])), kind))
        return out

    def look(self, img: Optional[np.ndarray]) -> Look:
        if self.net is None:
            return Look(False, self.why)
        if img is None or img.ndim != 3:
            return Look(False, "no colour picture")
        if img.mean() < 25 or img.std() < 8:
            return Look(False, "too dark or covered: I would not see a person")
        if cv2.Laplacian(cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (640, 360)), cv2.CV_64F).var() < 8:
            return Look(False, "too blurred: I would not see a person")
        h, w = img.shape[:2]
        found = self._once(img, 0)
        if w > 1.15 * h:
            found += self._once(img[:, :h], 0) + self._once(img[:, w - h:], w - h)
        keep: List[Seen] = []
        for kind in ("alive", "car", "thing"):
            a = [s for s in found if s.kind == kind]
            if a:
                b = [[s.box[0], s.box[1], s.box[2] - s.box[0], s.box[3] - s.box[1]] for s in a]
                keep += [a[int(i)] for i in np.array(cv2.dnn.NMSBoxes(b, [s.score for s in a], 0.0, 0.4)).ravel()]
        return Look(True, "", sorted(keep, key=lambda s: -s.score))
