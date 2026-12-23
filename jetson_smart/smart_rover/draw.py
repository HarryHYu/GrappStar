"""Pictures of what the program sees."""
from __future__ import annotations

import cv2
import numpy as np

from .anchor_spot import GRASS, OTHER, SAND, SOIL, STONE, UNKNOWN

COLOUR = {GRASS: (90, 200, 90), SOIL: (60, 170, 230), SAND: (200, 220, 240), STONE: (150, 150, 150), OTHER: (200, 80, 160), UNKNOWN: (30, 30, 30)}


def spot_picture(img, cam, S, zoom=1.0):
    h, w = img.shape[:2]
    cam = cam.for_size(w, h)
    out = img.copy()
    if S.maps:
        lay = out.copy()
        xs, ys, c = S.maps["xs"], S.maps["ys"], (S.maps["xs"][1] - S.maps["xs"][0]) / 2
        for i, y in enumerate(ys):
            for j, x in enumerate(xs):
                if S.maps["block"][i, j]:
                    col = (40, 40, 235)
                elif S.maps.get("cand") is not None and S.maps["cand"][i, j]:
                    col = (90, 220, 90)
                else:
                    continue
                q = [cam.world_to_pixel(a, b) for a, b in ((x - c, y - c), (x + c, y - c), (x + c, y + c), (x - c, y + c))]
                if all(q):
                    cv2.fillConvexPoly(lay, np.int32(np.round(q)), col)
        out = cv2.addWeighted(lay, .45, out, .55, 0)
    for s in (S.look.seen if S.look else []):
        b = [int(v) for v in s.box]
        cv2.rectangle(out, (b[0], b[1]), (b[2], b[3]), (40, 40, 235) if s.kind != "thing" else (0, 160, 255), 3)
        ty = b[1] - 10 if b[1] > 40 else b[1] + 34
        cv2.putText(out, f"{s.name} {100 * s.score:.0f} %", (max(4, b[0]), ty), cv2.FONT_HERSHEY_SIMPLEX, .9, (255, 255, 255), 5, cv2.LINE_AA)
        cv2.putText(out, f"{s.name} {100 * s.score:.0f} %", (max(4, b[0]), ty), cv2.FONT_HERSHEY_SIMPLEX, .9, (40, 40, 200), 2, cv2.LINE_AA)
    if S.spot:
        a = np.linspace(0, 2 * np.pi, 60)
        p = [cam.world_to_pixel(S.spot[0] + .25 * np.cos(t), S.spot[1] + .40 * np.sin(t)) for t in a]
        cv2.polylines(out, [np.int32(np.round(p))], True, (255, 255, 255), 6, cv2.LINE_AA)
        cv2.polylines(out, [np.int32(np.round(p))], True, (200, 60, 0), 3, cv2.LINE_AA)
    return out
