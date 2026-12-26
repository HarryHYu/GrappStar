"""The dark disc of a round window (anchor over the Moon, dart over the Moon) stands a little beside its ring. Here it is put right: dark up to the ring all round, nothing outside it"""
import numpy as np
from PIL import Image


def disc(im, box):
    """box: where in the picture the window is looked for (x0, y0, x1, y1, parts of the picture)"""
    W, H = im.size; x0, y0, x1, y1 = [int(round(a * b)) for a, b in zip(box, (W, H, W, H))]; im = im.convert("RGB"); g = np.asarray(im)[y0:y1, x0:x1].astype(int); ring = (np.abs(g - 206).max(2) < 9); ys, xs = np.nonzero(ring)
    if len(xs) < 250 * (W / 1920) ** 2: return im
    k = (np.abs(xs - np.median(xs)) < 200 * W / 1920) & (np.abs(ys - np.median(ys)) < 200 * W / 1920); xs, ys = xs[k], ys[k]      # not the white clouds of the Earth
    for _ in range(4):                                                    # the circle through the light points: x2 + y2 + a x + b y + c = 0, points that lie off it are left out
        A = np.c_[xs, ys, np.ones(len(xs))]; a, b, c = np.linalg.lstsq(A, -(xs ** 2.0 + ys ** 2.0), rcond=None)[0]; cx, cy = -a / 2, -b / 2; R = max(cx * cx + cy * cy - c, 1) ** 0.5; d = np.abs(np.hypot(xs - cx, ys - cy) - R); k = d < max(2.5 * np.median(d), 4 * W / 1920)
        if k.sum() < 100: return im
        xs, ys = xs[k], ys[k]
    if not 25 * W / 1920 < R < 190 * W / 1920 or np.median(d) > 5 * W / 1920: return im
    Y, X = np.mgrid[0:g.shape[0], 0:g.shape[1]]; r = np.hypot(X - cx, Y - cy); q = g[(r < 0.8 * R) & (g.max(2) < 30) & (g.max(2) > 5)]
    if len(q) < 50: return im
    D = np.median(q, axis=0); o = g.copy(); i = r < R; o[i] = np.maximum(g[i], D); u = (r >= R) & (r < 1.3 * R) & (g.max(2) < D.max() + 9) & (g[..., 2] > g[..., 0]); o[u] = 0; im.paste(Image.fromarray(np.uint8(np.clip(o, 0, 255))), (x0, y0)); return im


def whole(im, w=1.0):
    """Mars, nine pictures: the lower edge of the round window dips into the ground and is smeared there. The circle is measured on its clean upper part, then the lowest part is drawn again: window, ring, and the ground beside it (taken from a little further out in the same row)."""
    W, H = im.size; z = W / 1920; im = im.convert("RGB"); y0, y1, x0, x1 = int(0.36 * H), int(0.74 * H), int(0.55 * W), int(0.90 * W); g = np.asarray(im)[y0:y1, x0:x1].astype(float); ys, xs = np.nonzero((g.min(2) > 200) & (g.max(2) - g.min(2) < 16))
    if len(xs) < 500 * z * z: return im
    for _ in range(5):
        A = np.c_[xs, ys, np.ones(len(xs))]; a, b, c = np.linalg.lstsq(A, -(xs ** 2.0 + ys ** 2.0), rcond=None)[0]; cx, cy = -a / 2, -b / 2; R = max(cx * cx + cy * cy - c, 1) ** 0.5; d = np.abs(np.hypot(xs - cx, ys - cy) - R); k = (d < max(2.0 * np.median(d), 3 * z)) & (ys < cy + 0.55 * R)
        if k.sum() < 100: return im
        xs, ys = xs[k], ys[k]
    if not 100 * z < R < 160 * z or np.median(d[k]) > 4 * z: return im
    Y, X = np.mgrid[0:g.shape[0], 0:g.shape[1]]; r = np.hypot(X - cx, Y - cy); up = Y < cy + 0.3 * R; half = 3.6 * z                         # half the width of the ring
    q = g[(r > 0.80 * R) & (r < 0.90 * R) & up & (g.min(2) > 120)]; ring = np.median(g[(np.abs(r - R) < 1.2 * z) & up], axis=0)
    if len(q) < 50: return im
    o = g.copy(); s = int(30 * z)                                             # beside it: the ground from 30 points further out
    left = np.roll(g, s, axis=1); right = np.roll(g, -s, axis=1); o = np.where((X < cx)[..., None], left, right); f = np.clip((R + half + 26 * z - r) / (6 * z), 0, 1); o = g + (o - g) * f[..., None]
    i = np.clip(R - r + 0.5, 0, 1)[..., None]; o = o + (np.median(q, axis=0) - o) * i; e = np.clip((half - np.abs(r - R)) / (1.6 * z) + 0.5, 0, 1)[..., None]; o = o + (ring - o) * e
    v = np.clip((Y - (cy + 0.66 * R)) / (0.08 * R), 0, 1) * (Y < cy + R + half + 3 * z) * (r < R + half + 26 * z) * w; o = g + (o - g) * v[..., None]; im.paste(Image.fromarray(np.uint8(np.clip(o + 0.5, 0, 255))), (x0, y0)); return im
