"""The photo measuring script on drawn pictures with a known answer (needs OpenCV; skipped without it).

    python3 -m pytest base/tools/tests/test_measure_photo.py       or run the file directly
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import measure_photo as MP                                   # noqa: E402

try:
    import cv2
except ImportError:                                          # pragma: no cover
    cv2 = None

TRUE = dict(rim=(80.0, 100.0, 29.0, 71.4), ear1=(88.6, 136.3, 29.0, 3.2), ear2=(42.9, 98.3, 29.0, 3.2),
            wheel=(83.0, 101.4, 22.0, 55.0), pin=(83.0, 101.4, 26.0, 6.0))
W, H, F = 3000, 2250, 2300.0


def look(pos, at, up):
    z = np.array(at, float) - pos
    z /= np.linalg.norm(z)
    x = np.cross(z, up)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z])


def draw(fn, pos, at, up):
    R = look(np.array(pos, float), at, np.array(up, float))
    K = np.array([[F, 0, W / 2], [0, F, H / 2], [0, 0, 1]])

    def px(X):
        q = (np.asarray(X, float) - pos) @ R.T @ K.T
        return q[:, :2] / q[:, 2:3]

    def circ(x, y, z, d, n=200):
        t = np.linspace(0, 2 * math.pi, n, False)
        return px(np.c_[x + d / 2 * np.cos(t), y + d / 2 * np.sin(t), np.full(n, z)])
    im = np.full((2 * H, 2 * W, 3), 80, np.uint8)            # drawn twice as big, then halved (fillPoly swells shapes)
    fill = lambda p, c: cv2.fillPoly(im, [np.round((p * 2 + 0.5) * 16).astype(np.int32)], c, cv2.LINE_8, 4)
    P, D = MP.pattern()
    a, b, z = 210 + 9.5, 180 + 9.5, MP.CARD_T / 2
    fill(px([(-9.5, -9.5, z), (a, -9.5, z), (a, b, z), (-9.5, b, z)]), (225, 225, 225))
    fill(px([(24.5, 24.5, z), (185.5, 24.5, z), (185.5, b + 1, z), (24.5, b + 1, z)]), (80, 80, 80))
    for (x, y), d in zip(P, D):
        fill(circ(x, y, z, d), (80, 80, 80))
    col = dict(rim=(170, 172, 175), ear1=(40, 40, 40), ear2=(40, 40, 40), wheel=(245, 245, 240), pin=(100, 95, 90))
    for n in ("rim", "wheel", "pin", "ear1", "ear2"):
        x, y, h, d = TRUE[n]
        if n.startswith("ear"):
            fill(circ(x, y, h, 10.0), (170, 172, 175))
        fill(circ(x, y, h, d), col[n])
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    im = cv2.GaussianBlur(im, (0, 0), 1.2).astype(np.float32) + np.random.default_rng(1).normal(0, 4, im.shape)
    cv2.imwrite(fn, np.clip(im, 0, 255).astype(np.uint8))
    return {n: (circ(*TRUE[n], n=9) + np.random.default_rng(len(n)).normal(0, 3, (9, 2))).tolist() for n in TRUE}


def test_measure(tmp_path=None):
    if cv2 is None:
        return
    import tempfile
    d = str(tmp_path) if tmp_path else tempfile.mkdtemp()
    cams = dict(top=((112, 80, 455), (103, 88, 0), (0, 1, 0)), left=((-190, 60, 350), (100, 90, 5), (0, 0, 1)),
                front=((120, -240, 330), (105, 90, 5), (0, 0, 1)))
    pts = {n: draw(os.path.join(d, n + ".png"), *c) for n, c in cams.items()}
    doc = dict(photos={n: os.path.join(d, n + ".png") for n in cams}, circles={k: {n: pts[n][k] for n in cams} for k in TRUE})
    S = MP.run_solve(doc, log=lambda *a: None)
    for n, (x, y, h, dia) in TRUE.items():
        r = S["res"][n]
        assert math.hypot(r["x"] - x, r["y"] - y) < 0.15, (n, r)
        assert abs(r["d"] - dia) < 0.25 and abs(r["h"] - h) < 0.3, (n, r)
    m = MP.summary(S["res"], S["lines"], log=lambda *a: None)
    assert abs(m["wheel_below_rim"] - 7.0) < 0.3
    return json.dumps(m)


if __name__ == "__main__":
    print(test_measure() or "skipped: no OpenCV")
