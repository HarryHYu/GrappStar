#!/usr/bin/env python3
"""Photos of the open wiper gearbox on the measuring card -> measurements in mm.

Needs only numpy, Pillow and OpenCV (pip install opencv-python-headless pillow). No other file of this repo is needed.

How it works. The card (base/tools/measure_card.py) is a flat U with 4 big and 70 small round holes at known places.
`find` finds those dots in every photo, works out the lens and where the camera was, and writes a zoomed picture with
pixel numbers along its edges, so that points can be read off. `solve` takes those points (a small text file) and
works out every circle's place, diameter and HEIGHT over the table. Heights come from comparing photos taken from
different sides, so the height of the gearbox over the card does not have to be known and does not spoil the sizes.

    python3 measure_photo.py find top.jpg left.jpg front.jpg --out work
    python3 measure_photo.py solve work/points.json              (fill in work/points.json first)
    python3 measure_photo.py solve work/points.json --write ../spec/motor_measured.json

points.json: for every feature the pixel positions of 5 or more points on its edge (circles), of its middle (points)
or of two places along it (lines), per photo:
    {"photos": {"top": "/path/top.jpg", ...},
     "circles": {"rim": {"top": [[x, y], ...], "left": [...]}, "ear1": {...}, "wheel": {...}, "pin": {...}, "crank": {...}},
     "points": {"name": {"top": [x, y], "left": [x, y]}},
     "lines": {"can_edge_a": {"top": [[x, y], [x, y]]}, "can_edge_b": {...}}}
A circle may also be given as {"mid": [x, y], "size": [width, height]} (as it looks in the photo, in pixels) when all of
its edge can be seen. A few pixels off is fine, the script moves the ring onto the real edge by itself. If part of the
edge is hidden (the wheel behind the near wall of the gearbox), give single points, and only where the edge is seen.
Names used for the motor cover: see NAMES below. Depths under the gearbox edge read with a caliper go into "caliper", for example
{"wheel_below_rim": 7.1, "hub_below_rim": 4.6}: they replace the photo's, and a difference over 0.6 mm is reported. How the cover is
held goes into "ears_fixed" (see EARS_FIXED). Everything in one photo only is measured too, but then its height is
taken from the circle named in "height_of" (default: the rim), and the report says so.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys

import numpy as np

# ------------------------------------------------------------------------------------------------ the card (mm)
PITCH = 15.0
NX, NY = 15, 13                 # dot columns 0..14 (x 0..210) and rows 0..12 (y 0..180)
D_BIG, D_SMALL = 13.0, 7.0
CARD_T = 1.2                    # card thickness; the dots of a printed card are seen at half of it
MARGIN = 9.5                    # card edge beyond the outer dot centres
NAMES = {
    "rim": "outer edge of the gearbox, on its top face (where the steel cover sat)",
    "rim_in": "inner edge of that top face (the opening the white wheel sits in)",
    "ear1, ear2, ear3 ...": "the screw holes of the cover, going round the gearbox",
    "wheel": "outer edge (tooth tips) of the white wheel, on its top face",
    "pin": "the steel pin in the middle of the wheel, its top end",
    "hub": "raised ring or step round the middle of the wheel, its top edge, if there is one (in two photos at least)",
    "crank": "the off-centre steel pin on the wheel, its top end, if it is still there",
    "can_edge_a, can_edge_b": "(lines) the two long sides of the motor can",
}


# how the printed cover is held on the gearbox's ears (cad/parts/motor.py cuts the cover for it)
EARS_FIXED = {"own": "the steel cover's own screws, from the cover's side",
              "m3": "an M3 screw goes into the thread of the ear: M3 x 8 from the cover's side",
              "from below": "the ear is a plain hole: M3 x 8 from below through the ear into the printed cover"}
NEED = ("rim_d", "rim_dx", "rim_dy", "ears", "wheel_d", "wheel_below_rim", "pin_d", "pin_below_rim", "can_dir_deg")    # without these no cover can be made
SURE = dict(height=0.35, place=0.35, size=0.4)                    # mm (two sigma): worse than that and the first cover may not fit


def pattern():
    """(n, 2) dot centres in mm and (n,) diameters: a U of two dot rows, open at the top (+y)."""
    pts, dia = [], []
    big = {(0, 0), (NX - 1, 0), (0, NY - 1), (NX - 1, NY - 1)}
    for i in range(NX):
        for j in range(NY):
            if i <= 1 or i >= NX - 2 or j <= 1:
                pts.append((i * PITCH, j * PITCH))
                dia.append(D_BIG if (i, j) in big else D_SMALL)
    return np.array(pts, float), np.array(dia, float)


BIG4 = np.array([(0, 0), ((NX - 1) * PITCH, 0), ((NX - 1) * PITCH, (NY - 1) * PITCH), (0, (NY - 1) * PITCH)], float)


# ------------------------------------------------------------------------------------------------ finding the card
def load(fn):
    import cv2
    from PIL import Image, ImageOps
    try:
        im = Image.open(fn)
    except Exception as e:                       # noqa: BLE001
        raise SystemExit(f"cannot open {fn}: {e}\n(an iPhone .heic file: send it as .jpg, or pip install pillow-heif)")
    f35 = None
    try:
        f35 = im.getexif().get_ifd(0x8769).get(41989)
    except Exception:                            # noqa: BLE001
        pass
    im = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))[:, :, ::-1].copy()
    return im, cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (float(f35) if f35 else None)


def _blobs(gray, polarity):
    """Round blobs of one polarity: list of (x, y, area, axis ratio)."""
    import cv2
    h, w = gray.shape
    g = cv2.GaussianBlur(gray, (0, 0), max(1.0, w / 2500))
    if polarity < 0:
        g = 255 - g
    out = []
    for frac in (0.045, 0.09):
        k = int(w * frac) | 1
        mean = cv2.boxFilter(g, -1, (k, k), borderType=cv2.BORDER_REPLICATE)
        for off in (12, 28):
            bw = ((g.astype(np.int16) - mean.astype(np.int16)) > off).astype(np.uint8)
            cs, _ = cv2.findContours(bw, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
            for c in cs:
                if len(c) < 20:
                    continue
                a = cv2.contourArea(c)
                if a < 40 or a > 0.004 * w * h:
                    continue
                (cx, cy), (d1, d2), ang = cv2.fitEllipse(c)
                if min(d1, d2) < 5 or max(d1, d2) / max(1e-6, min(d1, d2)) > 3.2:
                    continue
                if abs(a / (math.pi / 4 * d1 * d2) - 1.0) > 0.12:
                    continue
                out.append((cx, cy, a, min(d1, d2) / max(d1, d2)))
    out.sort(key=lambda t: -t[2])
    keep = []
    for b in out:                                # the same dot found with several thresholds: keep one
        if all(math.hypot(b[0] - q[0], b[1] - q[1]) > 0.35 * math.sqrt(q[2]) for q in keep):
            keep.append(b)
    return keep


def _homog(src, dst):
    import cv2
    return cv2.getPerspectiveTransform(np.asarray(src, np.float32), np.asarray(dst, np.float32)).astype(float)


def _apply(H, p):
    q = np.c_[p, np.ones(len(p))] @ H.T
    return q[:, :2] / q[:, 2:3]


def _refine(gray, H, P, D):
    """Centre of every dot: the grey-weighted middle of the hole inside its predicted window. Returns (idx, xy)."""
    g = gray.astype(np.float32)
    idx, xy = [], []
    for k, (p, d) in enumerate(zip(P, D)):
        c = _apply(H, p[None])[0]
        ring = _apply(H, p + d * 0.5 * np.array([[math.cos(t), math.sin(t)] for t in np.linspace(0, 2 * math.pi, 24, False)]))
        r = np.abs(ring - c).max(0)
        x0, x1 = int(c[0] - 1.5 * r[0]) - 2, int(c[0] + 1.5 * r[0]) + 3
        y0, y1 = int(c[1] - 1.5 * r[1]) - 2, int(c[1] + 1.5 * r[1]) + 3
        if x0 < 0 or y0 < 0 or x1 >= g.shape[1] or y1 >= g.shape[0] or min(r) < 2.0:
            continue
        w = g[y0:y1, x0:x1]
        yy, xx = np.mgrid[y0:y1, x0:x1]
        # ellipse coordinate of each pixel (1 on the predicted dot edge)
        Hi = np.linalg.inv(H)
        q = _apply(Hi, np.c_[xx.ravel(), yy.ravel()].astype(float)) - p
        rr = (np.hypot(q[:, 0], q[:, 1]) / (0.5 * d)).reshape(w.shape)
        inn, outr = np.median(w[rr < 0.6]) if (rr < 0.6).any() else 0, np.median(w[(rr > 1.3) & (rr < 1.6)]) if ((rr > 1.3) & (rr < 1.6)).any() else 0
        if abs(inn - outr) < 18:
            continue
        a = np.clip((w - outr) / (inn - outr), 0, 1)
        a[rr > 1.35] = 0
        s = a.sum()
        area = math.pi * r[0] * r[1]
        if s < 0.45 * area or s > 1.7 * area:
            continue
        idx.append(k)
        xy.append(((a * xx).sum() / s, (a * yy).sum() / s))
    return np.array(idx, int), np.array(xy, float).reshape(-1, 2)


def find_card(gray, corners=None):
    """Dots of the card in the photo: (indices into pattern(), pixel positions). corners: the four big dots by hand,
    in order: near left, near right, far right, far left (looking at the U with its opening away from you)."""
    import cv2
    P, D = pattern()
    best = (0, None)
    for pol in (-1, 1):
        if corners is None:
            bl = _blobs(gray, pol)
            if len(bl) < 12:
                continue
            allp = np.array([(b[0], b[1]) for b in bl])
            # the big dots are 3.4 times as large as their NEIGHBOURS. From near and from the side the far big one is smaller than a near small one,
            # so the 16 largest of the whole picture can miss it (found with testkit/photo_sizes, 24 Dec 2026)
            q4 = np.array([sorted(range(len(bl)), key=lambda k, i=i: np.hypot(*(allp[k] - allp[i])))[1:5] for i in range(len(bl))])
            ar_ = np.array([b[2] for b in bl])
            loc = ar_ / np.median(ar_[q4], axis=1)
            cand = [bl[k] for k in np.argsort(-loc) if loc[k] > 1.7][:14]
            cand += [b for b in bl[:16] if b not in cand][:max(0, 16 - len(cand))]
            quads = itertools.permutations(range(len(cand)), 4)
        else:
            cand, quads, allp = [(x, y, 0, 1) for x, y in corners], [(0, 1, 2, 3)], None
        for q in quads:
            s = np.array([cand[k][:2] for k in q])
            # turning sense: the card is seen from above, image y points down
            e = [s[(i + 1) % 4] - s[i] for i in range(4)]
            cr = [e[i][0] * e[(i + 1) % 4][1] - e[i][1] * e[(i + 1) % 4][0] for i in range(4)]
            if not all(c < 0 for c in cr):
                continue
            ar = [cand[k][2] for k in q]
            if corners is None and max(ar) > 9 * min(ar):
                continue
            H = _homog(BIG4, s)
            pr = _apply(H, P)
            if allp is None:
                best = (len(P), H)
                break
            dm = ((pr[:, None] - allp[None]) ** 2).sum(-1)
            near = dm.argmin(1)
            tol = 0.12 * np.median(np.linalg.norm(np.diff(pr[:3], axis=0), axis=1)) + 2
            n = len(set(near[dm[np.arange(len(pr)), near] < tol * tol]))         # each found dot counts once
            if n > best[0]:
                best = (n, H)
    n, H = best
    if H is None or n < 20:
        raise SystemExit("the card was not found (needs all four big dots in the picture). Give the big dots by hand: "
                         "--corners x,y x,y x,y x,y (near left, near right, far right, far left)")
    for _ in range(4):
        idx, xy = _refine(gray, H, P, D)
        if len(idx) < 12:
            raise SystemExit(f"only {len(idx)} dots found: more light, less glare, or give --corners")
        H2, _m = cv2.findHomography(P[idx], xy, cv2.RANSAC, max(2.0, gray.shape[1] / 1200))
        H = H2.astype(float)
    r = np.linalg.norm(_apply(H, P[idx]) - xy, axis=1)
    ok = r < max(3.0, 4 * np.median(r))
    return idx[ok], xy[ok]


# ------------------------------------------------------------------------------------------------ cameras
def cameras(shots, f35s, sizes, z_dots):
    """One lens for all photos of the same size, each photo's own position. Returns per photo dict(K, dist, R, t, rms)."""
    import cv2
    P, _ = pattern()
    out = {}
    for sz in sorted(set(sizes.values())):
        names = [n for n in shots if sizes[n] == sz]
        w, h = sz
        obj = [np.c_[P[shots[n][0]], np.full(len(shots[n][0]), 0.0)].astype(np.float32) for n in names]
        img = [shots[n][1].astype(np.float32) for n in names]
        f35 = [f35s[n] for n in names if f35s[n]]
        f0 = (np.median(f35) if f35 else 26.0) / 36.0 * max(w, h)
        K = np.array([[f0, 0, w / 2], [0, f0, h / 2], [0, 0, 1]], float)
        flags = (cv2.CALIB_USE_INTRINSIC_GUESS | cv2.CALIB_FIX_ASPECT_RATIO | cv2.CALIB_FIX_PRINCIPAL_POINT
                 | cv2.CALIB_ZERO_TANGENT_DIST | cv2.CALIB_FIX_K2 | cv2.CALIB_FIX_K3)
        # the lens can only be worked out from tilted views; from straight-down photos keep the phone's own number
        tilt = 0.0
        for o, i in zip(obj, img):
            ok, rv, tv = cv2.solvePnP(o, i, K, None)
            R = cv2.Rodrigues(rv)[0]
            tilt = max(tilt, math.degrees(math.acos(min(1, abs(R[2, 2])))))
        if tilt < 15:
            flags |= cv2.CALIB_FIX_FOCAL_LENGTH | cv2.CALIB_FIX_K1
        rms, K, dist, rv, tv = cv2.calibrateCamera(obj, img, (w, h), K, np.zeros(5), flags=flags)
        for n, r_, t_, o, i in zip(names, rv, tv, obj, img):
            R = cv2.Rodrigues(r_)[0]
            t = t_.ravel() - R @ np.array([0, 0, z_dots])          # card frame z = 0 on the table
            q = cv2.projectPoints(o, r_, t_, K, dist)[0].reshape(-1, 2)
            c = -R.T @ t
            out[n] = dict(K=K, dist=dist.ravel(), R=R, t=t, rms=float(np.sqrt(((q - i) ** 2).sum(1).mean())), pos=c,
                          f35=float(K[0, 0] / max(w, h) * 36.0), n=len(i),
                          tilt=math.degrees(math.acos(min(1.0, abs(R[2, 2])))))
    return out


def rays(cam, px):
    """Camera position and ray directions (card frame) of pixels."""
    import cv2
    u = cv2.undistortPoints(np.asarray(px, np.float64).reshape(-1, 1, 2), cam["K"], cam["dist"]).reshape(-1, 2)
    d = np.c_[u, np.ones(len(u))] @ cam["R"]
    return cam["pos"], d


def project(cam, X):
    import cv2
    rv = cv2.Rodrigues(cam["R"])[0]
    return cv2.projectPoints(np.asarray(X, np.float64).reshape(-1, 1, 3), rv, cam["t"], cam["K"], cam["dist"])[0].reshape(-1, 2)


# ------------------------------------------------------------------------------------------------ solving
def _tilt(a, b):
    """Rotation of a slightly tilted gearbox (small angles a about x, b about y, rad)."""
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    return np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])


def _lm(fun, x0, steps, it=60):
    x = x0.copy()
    lam = 1e-3
    r = fun(x)
    c = float(r @ r)
    J = None
    for _ in range(it):
        J = np.empty((len(r), len(x)))
        for k in range(len(x)):
            h = steps[k]
            xp, xm = x.copy(), x.copy()
            xp[k] += h
            xm[k] -= h
            J[:, k] = (fun(xp) - fun(xm)) / (2 * h)
        A, g = J.T @ J, J.T @ r
        improved = False
        for _t in range(12):
            dx = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g)
            r2 = fun(x + dx)
            c2 = float(r2 @ r2)
            if c2 < c:
                x, lam, improved = x + dx, max(lam * 0.3, 1e-9), True
                done = c - c2 < 1e-10 * max(c, 1e-12)
                r, c = r2, c2
                break
            lam *= 5
        if not improved or done:
            break
    cov = np.linalg.pinv(J.T @ J)
    return x, r, cov


SIG = 0.15          # mm: how well an edge point is placed; also the unit of the residuals


def solve(cams, circles, points, height_of="rim", wheel_out=()):
    """All circles and points together. Unknown: the small tilt of the gearbox on the table (a, b), and x, y, height,
    radius per circle, x, y, height per point. Returns dict name -> values (mm, card frame straightened to the gearbox
    face), and the tilt in deg."""
    names = [("c", n) for n in circles] + [("p", n) for n in points]
    first = {n: next(iter(v.items())) for n, v in list(circles.items()) + list(points.items())}
    # start values: intersect with a plane 25 mm over the table
    x0, idx, steps = [0.0, 0.0], {}, [1e-4, 1e-4]
    for kind, n in names:
        ph, px = first[n]
        c, d = rays(cams[ph], np.asarray(px, float).reshape(-1, 2))
        q = c + d * ((25.0 - c[2]) / d[:, 2])[:, None]
        idx[(kind, n)] = len(x0)
        m = q[:, :2].mean(0)
        x0 += [m[0], m[1], 25.0]
        steps += [1e-3, 1e-3, 1e-3]
        if kind == "c":
            x0.append(float(np.hypot(*(q[:, :2] - m).T).mean()))
            steps.append(1e-3)
    org = np.array([*np.mean([x0[i:i + 2] for i in idx.values()], axis=0), 0.0])
    obs = []
    for n, v in circles.items():
        for ph, px in v.items():
            c, d = rays(cams[ph], np.asarray(px, float).reshape(-1, 2))
            obs.append(("c", n, c, d))
    for n, v in points.items():
        for ph, px in v.items():
            c, d = rays(cams[ph], np.asarray(px, float).reshape(-1, 2))
            obs.append(("p", n, c, d))
    nphot = {(k, n): len((circles if k == "c" else points)[n]) for k, n in names}
    ref = ("c", height_of) if height_of in circles else names[0]

    def fun(x, wts=None):
        R = _tilt(x[0], x[1])
        res = [np.array([x[0] / 0.06, x[1] / 0.06])]              # the gearbox sits nearly flat: within a few degrees
        for kind, n, c, d in obs:
            i = idx[(kind, n)]
            cc, dd = (c - org) @ R, d @ R
            s = (x[i + 2] - cc[2]) / dd[:, 2]
            q = cc[:2] + org[:2] + dd[:, :2] * s[:, None]
            if kind == "c":
                e = (np.hypot(q[:, 0] - x[i], q[:, 1] - x[i + 1]) - x[i + 3]) / SIG
                res.append(np.sign(e) * np.sqrt(np.where(np.abs(e) < 2, e * e, 4 * np.abs(e) - 4)))       # Huber
            else:
                res.append(((q - x[i:i + 2]) / SIG).ravel())
        for key, i in idx.items():                                # seen in one photo only: the height of the reference
            if nphot[key] < 2:
                if key == ref:
                    res.append(np.array([(x[i + 2] - 25.0) / 10.0]))
                else:
                    res.append(np.array([(x[i + 2] - x[idx[ref] + 2]) / 0.05]))
        return np.concatenate(res)
    x, r, cov = _lm(fun, np.array(x0), steps)
    n_o = sum(len(o[3]) * (1 if o[0] == "c" else 2) for o in obs)
    s2 = max(float(r @ r) / max(1, n_o - len(x)), 0.05)
    sd = np.sqrt(np.maximum(np.diag(cov), 0) * s2)
    out = {}
    for (kind, n), i in idx.items():
        o = dict(x=x[i], y=x[i + 1], h=x[i + 2], sd_xy=float(max(sd[i], sd[i + 1])), sd_h=float(sd[i + 2]),
                 photos=nphot[(kind, n)], kind="circle" if kind == "c" else "point")
        if kind == "c":
            o.update(d=2 * x[i + 3], sd_d=float(2 * sd[i + 3]))
        out[n] = o
    return out, (x[0], x[1], org), float(np.sqrt(np.mean(r[2:] ** 2)) * SIG)


def edge_px(cams, ph, o, frame, n=72):
    """Pixels of a solved circle's edge in photo ph."""
    a, b, org = frame
    t = np.linspace(0, 2 * math.pi, n, False)
    r = o.get("d", 1.0) / 2
    X = np.c_[o["x"] + r * np.cos(t), o["y"] + r * np.sin(t), np.full(n, o["h"])] - org
    return project(cams[ph], X @ _tilt(a, b).T + org)


def snap(gray, px_pred, inner, half):
    """Move predicted edge points to the strongest brightness step along the edge normal, within +-half pixels."""
    import cv2
    g = cv2.GaussianBlur(gray, (0, 0), 1.2).astype(np.float32)
    out, ok = [], []
    s = np.linspace(-half, half, 4 * int(half) + 1)
    for p, c in zip(px_pred, inner):
        n = p - c
        n = n / max(1e-9, np.linalg.norm(n))
        q = p[None] + s[:, None] * n[None]
        v = cv2.remap(g, q[:, 0].astype(np.float32)[None], q[:, 1].astype(np.float32)[None], cv2.INTER_LINEAR)[0]
        dv = np.abs(np.convolve(v, [1, 1, 0, -1, -1], "same"))
        dv[:3] = dv[-3:] = 0
        k = int(np.argmax(dv))
        good = dv[k] > 14
        if 0 < k < len(s) - 1 and good:
            a, b_, c_ = dv[k - 1], dv[k], dv[k + 1]
            den = a - 2 * b_ + c_
            off = 0.5 * (a - c_) / den if abs(den) > 1e-6 else 0
            out.append(q[k] + n * off * (s[1] - s[0]))
        else:
            out.append(p)
        ok.append(good)
    return np.array(out), np.array(ok)


# ------------------------------------------------------------------------------------------------ pictures
def zoom_picture(im, cams, ph, fn, name, long_side=1800):
    """The inside of the U, cut out of the photo, enlarged or not, with the photo's own pixel numbers along the edges
    and a light cross grid, so positions can be read off by eye."""
    import cv2
    w = np.array([(16, 16, 0), (194, 16, 0), (194, 186, 0), (16, 186, 0), (16, 16, 45), (194, 16, 45), (194, 186, 45), (16, 186, 45)], float)
    q = project(cams[ph], w)
    H, W = im.shape[:2]
    x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), [W, H])
    return zoom_box(im, (x0, y0, x1, y1), fn, long_side)


def zoom_box(im, box, fn, long_side=1800, marks=()):
    import cv2
    x0, y0, x1, y1 = [int(v) for v in box]
    c = im[y0:y1, x0:x1]
    k = long_side / max(c.shape[:2])
    c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    m = 60
    out = np.full((c.shape[0] + m, c.shape[1] + m, 3), 255, np.uint8)
    out[m:, m:] = c
    span = max(x1 - x0, y1 - y0)
    step = next(s for s in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000) if span / s <= 22)
    for v in range(-(-x0 // step) * step, x1, step):
        X = int(m + (v - x0) * k)
        cv2.line(out, (X, m), (X, out.shape[0]), (255, 255, 0), 1)
        cv2.putText(out, str(v), (X - 22, m - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    for v in range(-(-y0 // step) * step, y1, step):
        Y = int(m + (v - y0) * k)
        cv2.line(out, (m, Y), (out.shape[1], Y), (255, 255, 0), 1)
        cv2.putText(out, str(v), (4, Y + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    for pts, col in marks:
        for p in pts:
            cv2.circle(out, (int(round(m + (p[0] - x0) * k)), int(round(m + (p[1] - y0) * k))), 2, col, -1, cv2.LINE_AA)
    cv2.imwrite(fn, out)


# ------------------------------------------------------------------------------------------------ commands
def prepare(files, corners=None, paper=False, log=print):
    """files: {name: path}. Returns (images, grays, cameras)."""
    ims, gr, f35, shots, sizes = {}, {}, {}, {}, {}
    for n, fn in files.items():
        ims[n], gr[n], f35[n] = load(fn)
        sizes[n] = (ims[n].shape[1], ims[n].shape[0])
        shots[n] = find_card(gr[n], (corners or {}).get(n))
    cams = cameras(shots, f35, sizes, 0.0 if paper else CARD_T / 2)
    tot = len(pattern()[0])
    for n, c in cams.items():
        log(f"{n}: card found, {c['n']} of {tot} dots, fits to {c['rms']:.2f} pixels; camera {c['pos'][2]:.0f} mm up, "
            f"{c['tilt']:.0f} deg from straight down, lens like {c['f35']:.0f} mm on a big camera")
        if c["rms"] > 0.0012 * max(sizes[n]):
            log("   WARNING: the dots do not fit well: card bent or blurred photo; take it again")
    if len(cams) == 1:
        log("only one photo: heights cannot be measured, sizes of raised things are less sure")
    return ims, gr, cams


def cmd_find(a):
    files = {os.path.splitext(os.path.basename(f))[0]: os.path.abspath(f) for f in a.photos}
    cor = None
    if a.corners:
        cor = {n: [tuple(map(float, s.split(","))) for s in a.corners] for n in files}
    ims, gr, cams = prepare(files, cor, a.paper)
    os.makedirs(a.out, exist_ok=True)
    for n in files:
        fn = os.path.join(a.out, f"zoom_{n}.png")
        zoom_picture(ims[n], cams, n, fn, n)
        print("wrote", fn)
    pj = os.path.join(a.out, "points.json")
    if not os.path.exists(pj):
        doc = dict(photos=files, paper=a.paper, corners=cor or {},
                   circles={k: {n: [] for n in files} for k in ("rim", "rim_in", "ear1", "ear2", "ear3", "wheel", "pin", "hub", "crank")},
                   caliper={}, ears_fixed="", points={}, lines={k: {n: [] for n in files} for k in ("can_edge_a", "can_edge_b")},
                   names=NAMES, note="fill in pixel positions [x, y]; 5 or more round each circle's edge; delete what is not there")
        json.dump(doc, open(pj, "w"), indent=1)
        print("wrote", pj, "(fill it in, then: solve)")


def run_solve(doc, log=print, snap_px=None):
    files = doc["photos"]
    ims, gr, cams = prepare(files, doc.get("corners") or None, doc.get("paper", False), log)
    clean = lambda d, m: {n: {p: q for p, q in v.items() if len(q) >= m} for n, v in d.items()}

    def ring(q):
        if isinstance(q, dict):
            t = np.linspace(0, 2 * math.pi, 16, False)
            return (np.array(q["mid"], float) + 0.5 * np.c_[np.cos(t), np.sin(t)] * np.array(q["size"], float)).tolist()
        return q
    whole = {(n, p) for n, v in doc.get("circles", {}).items() for p, q in v.items() if isinstance(q, dict)}
    circles = {n: {p: ring(q) for p, q in v.items()} for n, v in doc.get("circles", {}).items()}
    circles = {n: v for n, v in clean(circles, 4).items() if v}
    points = {n: v for n, v in clean(doc.get("points", {}), 2).items() if v}
    if not circles and not points:
        raise SystemExit("no positions in the points file")
    ho = doc.get("height_of", "rim")
    res, frame, rms = solve(cams, circles, points, ho)
    used = {n: {p: np.asarray(q, float) for p, q in v.items()} for n, v in circles.items()}
    if snap_px is None:
        snap_px = {n: max(4.0, 0.0022 * gr[n].shape[1]) for n in gr}
    if doc.get("snap", True):
        for rnd in range(3):
            new = {}
            for n, v in circles.items():
                new[n] = {}
                for p in v:
                    e = edge_px(cams, p, res[n], frame, 180)
                    cen = edge_px(cams, p, dict(res[n], d=1e-3), frame, n=1)[0]
                    if (n, p) in whole:
                        e = e[::3]
                    else:                                    # only near the points that were given
                        g_ = np.asarray(v[p], float)
                        near = [int(np.argmin(((e - q) ** 2).sum(1))) for q in g_]
                        e = e[sorted({(k + j) % 180 for k in near for j in range(-3, 4)})]
                    rad = np.linalg.norm(e - cen, axis=1).min()
                    half = min(snap_px[p] / (rnd + 1), 0.55 * rad)
                    s, ok = snap(gr[p], e, np.repeat(cen[None], len(e), 0), max(2.0, half))
                    s = s[ok]
                    if len(s) >= 12:                         # leave out edges that belong to something else
                        off = ((s - cen) / np.linalg.norm(s - cen, axis=1)[:, None] * (s - e[ok])).sum(1)
                        keep = np.abs(off - np.median(off)) < max(0.8, 2.5 * np.median(np.abs(off - np.median(off))))
                        s = s[keep] if rnd else s
                    new[n][p] = s if len(s) >= 12 else np.asarray(v[p], float)
            res, frame, rms = solve(cams, new, points, ho)
            used = new
    log(f"points fit to {rms:.2f} mm")
    lines = {}
    for n, v in doc.get("lines", {}).items():
        for p, q in v.items():
            if len(q) == 2:
                h = res[ho]["h"] if ho in res else 25.0
                c, d = rays(cams[p], np.asarray(q, float))
                X = c + d * ((h * 0.6 - c[2]) / d[:, 2])[:, None]
                lines[n] = X[:, :2]
                break
    return dict(res=res, frame=frame, lines=lines, ims=ims, gr=gr, cams=cams, used=used, rms=rms)


def summary(res, lines, log=print, caliper=None):
    """Plain table and the numbers the motor cover needs, seen from the middle of the wheel's pin (names as in params MOTOR). m["faults"]
    lists in plain words what is missing or not sure enough to print a cover from."""
    log("")
    log(f"{'what':14s}{'across mm':>11s}{'x':>9s}{'y':>9s}{'height':>9s}   sure to")
    for n, o in res.items():
        log(f"{n:14s}{(format(o['d'], '.2f') if 'd' in o else ''):>11s}{o['x']:9.2f}{o['y']:9.2f}{o['h']:9.2f}   "
            f"+-{2 * o['sd_xy']:.2f} place, " + (f"+-{2 * o['sd_d']:.2f} size, " if "d" in o else "")
            + (f"+-{2 * o['sd_h']:.2f} height" if o["photos"] > 1 else "height NOT measured (one photo)"))
    c = res.get("pin") or res.get("wheel") or res.get("rim")
    if c is None:
        return {}
    m, faults = {}, []
    ears = sorted((n for n in res if n.startswith("ear")), key=lambda n: math.atan2(res[n]["y"] - c["y"], res[n]["x"] - c["x"]))
    if "rim" in res:
        r = res["rim"]
        m.update(rim_d=r["d"], rim_dx=r["x"] - c["x"], rim_dy=r["y"] - c["y"])
        if ears:
            m["ears"] = [[res[n]["x"] - c["x"], res[n]["y"] - c["y"], res[n].get("d", 3.0)] for n in ears]
        for k in ("wheel", "pin", "crank", "hub"):
            if k in res and res[k]["photos"] > 1 and r["photos"] > 1:
                m[f"{k}_below_rim"] = r["h"] - res[k]["h"]
                e = 2 * math.hypot(r["sd_h"], res[k]["sd_h"])
                if e > SURE["height"] and f"{k}_below_rim" not in (caliper or {}):
                    faults.append(f"the depth of \"{k}\" is only sure to {e:.2f} mm: one more photo from the side, or a caliper")
    for k in ("wheel", "pin", "hub", "rim_in"):
        if k in res:
            m[f"{k}_d"] = res[k].get("d")
    for n in ears + [k for k in ("rim", "pin", "crank", "hub") if k in res]:
        e, q = 2 * res[n]["sd_xy"], 2 * res[n].get("sd_d", 0.0)
        if e > SURE["place"] or q > SURE["size"]:
            faults.append(f"\"{n}\" is only sure to {e:.2f} mm in place and {q:.2f} mm in size: give more points on its edge, or a sharper photo")
    for k, v in (caliper or {}).items():
        if not k.endswith("_below_rim"):
            raise SystemExit(f"caliper: \"{k}\" is no depth under the gearbox edge (wheel_below_rim, hub_below_rim, pin_below_rim, crank_below_rim)")
        if k in m and abs(m[k] - float(v)) > 0.6:
            faults.append(f"{k}: the photos say {m[k]:.2f}, the caliper {float(v):.2f} mm. One of them is wrong")
        m[k] = float(v)
    if "hub_d" in m:                                       # the disc's hollow needs the hub's height over the wheel's flat face
        if "hub_below_rim" in m and "wheel_below_rim" in m:
            m["hub_h"] = m["wheel_below_rim"] - m.pop("hub_below_rim")
            if m["hub_h"] < -0.3:
                faults.append(f"the middle of the wheel lies {-m['hub_h']:.1f} mm LOWER than its flat face: look at the photo again")
        else:
            faults.append("the wheel has a raised middle but its height is not known: mark \"hub\" in a second photo, or measure hub_below_rim with a caliper")
    if "crank" in res:
        k = res["crank"]
        m.update(crank_d=k.get("d"), crank_r=math.hypot(k["x"] - c["x"], k["y"] - c["y"]))
    if len(lines) == 2:
        A, B = list(lines.values())
        u = A[1] - A[0]
        v = B[1] - B[0]
        if u @ v < 0:
            v = -v
        u = u / np.linalg.norm(u) + v / np.linalg.norm(v)
        u = u / np.linalg.norm(u)
        if u @ (0.5 * (A.mean(0) + B.mean(0)) - np.array([c["x"], c["y"]])) < 0:      # from the wheel out along the can, whichever end was marked first
            u = -u
        nrm = np.array([-u[1], u[0]])
        a, b = nrm @ A.mean(0), nrm @ B.mean(0)
        mid = 0.5 * (a + b)
        cen = nrm @ np.array([c["x"], c["y"]])
        m.update(can_d=abs(a - b), can_dir_deg=math.degrees(math.atan2(u[1], u[0])), can_offset=mid - cen)
    m = {k: ([[round(float(q), 2) for q in e] for e in v] if k == "ears" else round(float(v), 2)) for k, v in m.items() if v is not None}
    log("")
    log("seen from the middle of the wheel (x and y as on the card, height down from the gearbox edge):")
    for k, v in m.items():
        log(f"  {k}: {v}")
    if "ears" in m:
        for (x, y, d), n in zip(m["ears"], ears):
            log(f"  {n}: {math.hypot(x, y):.2f} mm out, at {math.degrees(math.atan2(y, x)) % 360:.1f} deg")
        if len(m["ears"]) < 2:
            faults.append("only one screw hole found: the cover needs two at least")
    faults += [f"{k} is missing: mark it in the photos" for k in NEED + (("crank_below_rim",) if "crank_d" in m else ()) if k not in m]
    m["faults"] = faults
    for f in faults:
        log(f"  NOT GOOD ENOUGH: {f}")
    return m


def cmd_solve(a):
    import cv2
    doc = json.load(open(a.points))
    S = run_solve(doc)
    m = summary(S["res"], S["lines"], caliper=doc.get("caliper"))
    faults = m.pop("faults", [])
    if doc.get("ears_fixed"):
        if doc["ears_fixed"] not in EARS_FIXED:
            raise SystemExit(f"ears_fixed must be one of {list(EARS_FIXED)}")
        m["ears_fixed"] = doc["ears_fixed"]
    else:
        faults.append("ears_fixed is missing: how is the cover held? " + "; ".join(f"\"{k}\": {v}" for k, v in EARS_FIXED.items()))
    wd = os.path.dirname(os.path.abspath(a.points))
    for p, im in S["ims"].items():
        o = im.copy()
        t = max(1, im.shape[1] // 1500)
        for n, r in S["res"].items():
            if "d" in r:
                e = edge_px(S["cams"], p, r, S["frame"], 180)
                cv2.polylines(o, [np.round(e * 16).astype(np.int32)], True, (0, 0, 255), t, cv2.LINE_AA, 4)
            q = edge_px(S["cams"], p, dict(r, d=1e-3), S["frame"], 1)[0]
            cv2.putText(o, n, (int(q[0]) + 8, int(q[1]) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5 * t + 0.3, (255, 0, 0), t, cv2.LINE_AA)
        fn = os.path.join(wd, f"check_{p}.jpg")
        cv2.imwrite(fn, o, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print("wrote", fn, "(red rings must lie on the edges)")
    if a.write and faults and not a.accept:
        raise SystemExit("NOT written, a cover made from these numbers may not fit:\n  " + "\n  ".join(faults) +
                         "\nMend that, or add --accept when you know better (what is missing then stays a guess).")
    if a.write:
        json.dump(dict(m, source="measure_photo.py", fit_mm=round(S["rms"], 3)), open(a.write, "w"), indent=1)
        print("wrote", a.write)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("find", help="find the card in the photos, write zoomed pictures and an empty points file")
    f.add_argument("photos", nargs="+")
    f.add_argument("--out", default="work")
    f.add_argument("--paper", action="store_true", help="the card was printed on paper, not on the 3D printer")
    f.add_argument("--corners", nargs=4, help="the four big dots by hand, x,y in pixels")
    s = sp.add_parser("solve", help="points file -> measurements")
    s.add_argument("points")
    s.add_argument("--write", help="also write the numbers for the motor cover to this file (refused while something is missing or unsure)")
    s.add_argument("--accept", action="store_true", help="write in spite of what is missing or unsure")
    a = ap.parse_args(argv)
    (cmd_find if a.cmd == "find" else cmd_solve)(a)


if __name__ == "__main__":
    main()
