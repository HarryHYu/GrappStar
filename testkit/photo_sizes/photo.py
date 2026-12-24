#!/usr/bin/env python3
"""Sizes from the student's photos, in mm, with an honest error.   (needs numpy, Pillow, OpenCV: pip install opencv-python-headless pillow)

    python3 photo.py clean  photo.jpg [more.jpg] --out work          ALWAYS FIRST: only the pixels go into a new file, nothing else of the photo is kept
    python3 photo.py zoom   work/photo.png --box 1200,900,1500,1150  a piece, enlarged, with the photo's own pixel numbers at its edges
    python3 photo.py things work/things.json                         small things on white A4 paper beside a ruler (one photo)
    python3 photo.py motor find  work/top.png work/left.png work/front.png --out work
    python3 photo.py motor solve work/points.json                    the open motor in the white card (base/tools/measure_photo.py does the work)
    python3 photo.py motor solve work/points.json --write work/motor.json     the same, and the sizes in a file for base/tools/motor_day.py

things.json (pixels are read off the zoomed pictures; 3 pixels wrong is fine for circles, take care with the ruler):
    {"photo": "work/five.png", "paper": [[x,y] x 4],                 corners of the A4 sheet, going round, the first two along a LONG side
     "ruler": {"mm": 200, "px": [[x,y],[x,y]], "h": 1.0},            two marks as far apart as can be read, h = thickness of the ruler
     "circles": {"bearing_od": {"px": [[x,y] x 5 or more], "h": 14}},           h = height of the seen edge over the paper
     "lengths": {"insert_l": {"px": [[x,y],[x,y]], "h": 2.1}}}                  a lying round thing: half of its thickness
"""
from __future__ import annotations

import argparse
import json
import math
import os
import stat
import sys

import numpy as np

A4 = (297.0, 210.0)
MAX_MB, MAX_MP = 40, 60


# ------------------------------------------------------------------------------------------------ a photo is a stranger's file
def safe_open(fn):
    """(pixels RGB, lens number or None). Only a plain JPEG or PNG, looked at by its first bytes, not by its name. Text inside the file is never read or shown."""
    from PIL import Image, ImageOps
    st = os.lstat(fn)
    if not stat.S_ISREG(st.st_mode):
        raise SystemExit("not a plain file")
    if st.st_size > MAX_MB * 1e6:
        raise SystemExit(f"larger than {MAX_MB} MB: not opened")
    with open(fn, "rb") as f:
        head = f.read(8)
    kind = "JPEG" if head[:3] == b"\xff\xd8\xff" else "PNG" if head == b"\x89PNG\r\n\x1a\n" else None
    if kind is None:
        raise SystemExit("not a JPEG or PNG. An iPhone .heic: ask for it as .jpg")
    Image.MAX_IMAGE_PIXELS = int(MAX_MP * 1e6)
    im = Image.open(fn, formats=(kind,))
    if im.width * im.height > MAX_MP * 1e6 or min(im.size) < 400:
        raise SystemExit("too many or too few pixels")
    f35 = None
    try:                                                   # one number of the whole EXIF, and only when it is a sensible number
        v = float(im.getexif().get_ifd(0x8769).get(41989))
        f35 = v if 10 <= v <= 200 else None
    except Exception:                                      # noqa: BLE001
        pass
    return np.asarray(ImageOps.exif_transpose(im).convert("RGB")).copy(), f35


def clean(fn, out):
    """a new PNG that holds the pixels and the lens number, nothing else"""
    from PIL import Image
    a, f35 = safe_open(fn)
    im, ex = Image.fromarray(a), Image.Exif()
    if f35:
        ex.get_ifd(0x8769)[41989] = int(round(f35))
    im.save(out, exif=ex.tobytes()) if f35 else im.save(out)
    return a.shape[1], a.shape[0], f35


# ------------------------------------------------------------------------------------------------ the motor in the card
# measure_photo.py says how well its points agree with each other (often 0.01 mm). That is not how true they are. These are the parts it cannot see, two sigma,
# set so that 19 of 20 sizes of the test bench lie inside: rounded edges, a card printed a little small, holes a little off.
BLIND = dict(d=0.25, d_part=0.0035, xy=0.23, h=0.30, tips=0.30)


def tooth_tips(S, name="wheel", photo=None):
    """The snapped edge of a toothed wheel lies between tips and roots. The outermost places on 720 rays are the tips."""
    import card
    o, p = S["res"][name], photo or next(iter(S["used"][name]))
    e = card.edge_px(S["cams"], p, o, S["frame"], 720)
    c = card.edge_px(S["cams"], p, dict(o, d=1e-3), S["frame"], 1)[0]
    rad = np.linalg.norm(e - c, axis=1)
    s, ok = snap(S["gr"][p], e, np.repeat(c[None], len(e), 0), float(np.median(rad)) * 0.045)
    q = np.linalg.norm(s - c, axis=1)[ok] / rad[ok]
    return o["d"] * float(np.percentile(q, 90)) if ok.sum() > 200 else o["d"]


def motor_sizes(doc, log=print):
    """base/tools/measure_photo.py, then tooth tips and honest errors: every result gets err_d, err_xy, err_h (mm)."""
    import card
    S = card.run_solve(doc, log=log)
    R, one = S["res"], len(doc["photos"]) < 2
    if "wheel" in R:
        R["wheel"]["d_middle"], R["wheel"]["d"] = R["wheel"]["d"], tooth_tips(S, photo="top" if "top" in S["used"]["wheel"] else None)
    Z = float(np.mean([c["pos"][2] for c in S["cams"].values()]))
    for n, o in R.items():
        lift = 8.0 / Z if one or o["photos"] < 2 else 0.0                # one photo: the height is a guess, 8 mm wrong is possible
        out = math.hypot(o["x"] - 105, o["y"] - 90)
        o["err_xy"] = math.sqrt((2 * o["sd_xy"]) ** 2 + BLIND["xy"] ** 2 + (lift * out) ** 2)
        o["err_h"] = 99.0 if lift else math.sqrt((2 * o["sd_h"]) ** 2 + BLIND["h"] ** 2)
        if "d" in o:
            o["err_d"] = math.sqrt((2 * o["sd_d"]) ** 2 + (BLIND["tips"] if n == "wheel" else BLIND["d"]) ** 2 + (BLIND["d_part"] * o["d"]) ** 2 + (lift * o["d"]) ** 2)
    return R, S


def report_motor(R):
    print(f"{'what':10s}{'across':>9s}{'+-':>6s}{'x':>9s}{'y':>9s}{'+-':>6s}{'height':>9s}{'+-':>6s}")
    for n, o in R.items():
        d = f"{o['d']:9.2f}{o['err_d']:6.2f}" if "d" in o else " " * 15
        print(f"{n:10s}{d}{o['x']:9.2f}{o['y']:9.2f}{o['err_xy']:6.2f}{o['h']:9.2f}" + (f"{o['err_h']:6.2f}" if o["err_h"] < 50 else "  only a guess, one photo"))


# ------------------------------------------------------------------------------------------------ small things on paper
class Paper:
    """The camera over an A4 sheet: from its four corners and the lens. The ruler, not the sheet, says how long a millimetre is."""

    def __init__(s, size, corners, f35, ruler):
        import cv2
        w, h = size
        s.lens_known = bool(f35)
        s.f35, f = f35 or 26.0, (f35 or 26.0) / 36.0 * max(w, h)
        s.K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]])
        X = np.array([(0, 0, 0), (A4[0], 0, 0), (A4[0], A4[1], 0), (0, A4[1], 0)], float)
        px = np.asarray(corners, float).reshape(4, 2)
        turn = sum(px[i][0] * px[(i + 1) % 4][1] - px[(i + 1) % 4][0] * px[i][1] for i in range(4))
        if turn > 0:                                       # clicked the other way round: the same sheet in a mirror
            X[:, 1] = -X[:, 1]
            X = X + (0, A4[1], 0)
        ok, rv, tv = cv2.solvePnP(X, px, s.K, None, flags=cv2.SOLVEPNP_ITERATIVE)
        s.R = cv2.Rodrigues(rv)[0]
        s.pos = (-s.R.T @ tv).ravel()
        s.tilt = math.degrees(math.acos(min(1.0, abs(s.R[2, 2]))))
        s.scale = 1.0
        r = np.asarray(ruler["px"], float)
        s.scale = float(ruler["mm"]) / float(np.linalg.norm(np.diff(s.at(r, float(ruler.get("h", 1.0))), axis=0)))
        s.mm_px = abs(s.pos[2]) * s.scale / f              # one pixel on the paper, in mm

    def at(s, px, h):
        """pixels -> places (mm) in the plane h over the paper"""
        d = np.linalg.solve(s.K, np.c_[np.asarray(px, float).reshape(-1, 2), np.ones(len(np.asarray(px).reshape(-1, 2)))].T).T @ s.R
        up = math.copysign(1.0, s.pos[2])
        t = (up * h / s.scale - s.pos[2]) / d[:, 2]
        return (s.pos + d * t[:, None])[:, :2] * s.scale

    def back(s, xy, h):
        up = math.copysign(1.0, s.pos[2])
        X = np.c_[np.asarray(xy, float) / s.scale, np.full(len(xy), up * h / s.scale)]
        q = (X - s.pos) @ s.R.T @ s.K.T
        return q[:, :2] / q[:, 2:3]


def fit_circle(p):
    """middle and radius; points far off are left out"""
    use = np.ones(len(p), bool)
    for _ in range(4):
        q = p[use]
        c = np.linalg.lstsq(np.c_[2 * q, np.ones(len(q))], (q ** 2).sum(1), rcond=None)[0]
        r = math.sqrt(max(1e-9, c[2] + c[0] ** 2 + c[1] ** 2))
        e = np.hypot(*(p - c[:2]).T) - r
        use = np.abs(e) < max(3 * np.median(np.abs(e[use])), 0.02)
        if use.sum() < 4:
            break
    return c[:2], r, float(np.sqrt(np.mean(e[use] ** 2))) if use.any() else 9.9


def snap(gray, guess, inner, half):
    """Moves every guessed edge point along the line from `inner` to the NEAREST clear step of brightness, at most half pixels away. Nearest, not strongest:
    beside a small part lie its own hole and its shadow, and both can be stronger than its edge. Returns (points, found)."""
    import cv2
    guess, inner = np.asarray(guess, float), np.asarray(inner, float)
    s = np.linspace(-half, half, 2 * int(3 * half) + 1)
    n = guess - inner
    n = n / np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]
    q = guess[:, None] + s[None, :, None] * n[:, None]
    x0, y0 = np.floor(q.reshape(-1, 2).min(0)).astype(int) - 8
    x1, y1 = np.ceil(q.reshape(-1, 2).max(0)).astype(int) + 9
    x0, y0 = max(0, x0), max(0, y0)
    g = cv2.GaussianBlur(gray[y0:y1, x0:x1], (0, 0), 1.2).astype(np.float32)
    v = cv2.remap(g, (q[..., 0] - x0).astype(np.float32), (q[..., 1] - y0).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = np.abs(np.gradient(v, s[1] - s[0], axis=1))
    out, ok = guess.copy(), np.zeros(len(guess), bool)
    for k in range(len(guess)):
        e = d[k]
        top = [i for i in range(1, len(s) - 1) if e[i] >= e[i - 1] and e[i] > e[i + 1] and e[i] > max(3.0, 0.4 * e.max())]
        if top:
            i = min(top, key=lambda i: abs(s[i]))
            den = e[i - 1] - 2 * e[i] + e[i + 1]
            o = 0.5 * (e[i - 1] - e[i + 1]) / den if abs(den) > 1e-6 else 0.0
            out[k], ok[k] = guess[k] + n[k] * (s[i] + o * (s[1] - s[0])), True
    return out, ok


def edge_along(gray, a, b, half, wide):
    """The edge near b on the line a -> b: middle of what is found on `wide` pixels along the edge."""
    n = (b - a) / max(1e-9, np.linalg.norm(b - a))
    side = np.array([-n[1], n[0]])
    q = np.array([b + side * k for k in np.linspace(-wide, wide, 11)])
    s, ok = snap(gray, q, q - n * 50, half)
    return b + n * float(np.median((s[ok] - b) @ n)) if ok.sum() >= 5 else b


def measure_things(doc, gray=None, f35=None):
    """{name: dict(mm, err, why)}. err = what 19 of 20 photos of our test bench stay under, for this kind of size (see RESULTS.md)."""
    import cv2
    if gray is None:
        a, f35 = safe_open(doc["photo"])
        gray = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    f35 = doc.get("f35") or f35                              # the student said "zoom 2x" and the file has no number: write "f35": 52
    P = Paper((gray.shape[1], gray.shape[0]), doc["paper"], f35, doc["ruler"])
    near = max(3.0, 0.45 / P.mm_px)                        # look for the edge at most 0.45 mm beside the given place
    Z, out = abs(P.pos[2]) * P.scale, {}
    ruler_mm = float(doc["ruler"]["mm"])
    for n, c in doc.get("circles", {}).items():
        h, dh = float(c["h"]), float(c.get("dh", 0.5))
        mid, r, _e = fit_circle(P.at(c["px"], h))
        rms = 9.9
        for k in range(3):
            t = np.linspace(0, 2 * math.pi, 120, False)
            e = P.back(mid + r * np.c_[np.cos(t), np.sin(t)], h)
            m = P.back(mid[None], h)[0]
            s, ok = snap(gray, e, np.repeat(m[None], len(e), 0), max(2.5, min(near, 0.2 * r / P.mm_px) / (k + 1)))
            if ok.sum() < 20:
                break
            mid, r, rms = fit_circle(P.at(s[ok], h))
        d = 2 * r
        out[n] = dict(mm=d, err=_err(d, P, Z, h, dh, ruler_mm, rms, 0.45 if d < 10 else 0.33), h=h)
    for n, c in doc.get("lengths", {}).items():
        h, dh = float(c["h"]), float(c.get("dh", 0.5))
        a, b = np.asarray(c["px"], float)
        if c.get("snap", True):
            L = np.linalg.norm(b - a)
            half, wide = max(2.5, min(near, 0.12 * L)), min(float(c.get("wide", 1.0)) / P.mm_px, 0.3 * L)
            a, b = edge_along(gray, b, a, half, wide), edge_along(gray, a, b, half, wide)
        d = float(np.linalg.norm(np.diff(P.at([a, b], h), axis=0)))
        out[n] = dict(mm=d, err=_err(d, P, Z, h, dh, ruler_mm, 0.0, 0.42), h=h)
    return out, dict(camera_mm=Z, tilt=P.tilt, mm_px=P.mm_px, f35=P.f35, lens_known=P.lens_known)


def _err(d, P, Z, h, dh, ruler_mm, rms, edge):
    """Two sigma. edge: rounded edges, shadows and small parts, set from the test bench. Then: 1.5 pixels, the ruler read to 0.3 mm, a height not known better than dh, a leaning
    camera, and the lens: a file without its number that was taken with zoom reads everything high up by h / distance too small."""
    lens = 0.0 if P.lens_known else d * h / Z / 2 + 0.01 * d
    return math.sqrt(edge ** 2 + (1.5 * P.mm_px) ** 2 + (d * 0.3 / ruler_mm) ** 2 + (d * dh / Z) ** 2 + (0.03 * max(0.0, P.tilt - 6)) ** 2 + (0.5 * min(rms, 1.0)) ** 2 + lens ** 2)


def report(res, cam):
    print(f"camera {cam['camera_mm']:.0f} mm up, {cam['tilt']:.0f} degrees from straight down, one pixel = {cam['mm_px']:.3f} mm, lens number {cam['f35']:.0f}")
    if not cam["lens_known"]:
        print("  NO LENS NUMBER in the file (a chat takes it out). Ask: with zoom 2x or without? Then add \"f35\": 52 (2x) or 26 (no zoom)")
    if cam["camera_mm"] < 350:
        print("  TOO NEAR: everything with a height reads wrong. Ask for a photo from 60 cm with zoom 2x")
    if cam["tilt"] > 12:
        print("  LEANING: ask for a photo from straight above")
    if cam["mm_px"] > 0.2:
        print("  FEW PIXELS: a chat program has made the photo small? Ask for the original")
    for n, r in res.items():
        print(f"  {n:22s} {r['mm']:7.2f} mm  +- {r['err']:.2f}   (edge taken {r['h']:.1f} mm over the paper)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("clean")
    c.add_argument("photos", nargs="+")
    c.add_argument("--out", default="work")
    z = sp.add_parser("zoom")
    z.add_argument("photo")
    z.add_argument("--box", required=True)
    z.add_argument("--out")
    t = sp.add_parser("things")
    t.add_argument("json")
    m = sp.add_parser("motor")
    m.add_argument("rest", nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)
    if a.cmd == "clean":
        os.makedirs(a.out, exist_ok=True)
        for k, fn in enumerate(a.photos, 1):
            stem = "".join(q for q in os.path.splitext(os.path.basename(fn))[0] if q.isalnum() and q.isascii())[:30] or "photo"
            o = os.path.join(a.out, stem + ".png")
            if os.path.exists(o):
                o = os.path.join(a.out, f"{stem}_{k}.png")
            w, h, f = clean(fn, o)
            print(f"{o}: {w} x {h} pixels, lens number {f or 'not in the file'}" + ("" if max(w, h) >= 3000 else "   SMALL: ask for the original file"))
    elif a.cmd == "zoom":
        import card
        o = a.out or os.path.splitext(a.photo)[0] + "_zoom.png"
        card.zoom_box(safe_open(a.photo)[0][:, :, ::-1], [int(v) for v in a.box.split(",")], o)
        print("wrote", o)
    elif a.cmd == "things":
        report(*measure_things(json.load(open(a.json, encoding="utf-8"))))
    else:
        import card
        for fn in a.rest[1:]:
            if fn.endswith((".jpg", ".jpeg", ".JPG", ".heic")):
                raise SystemExit("clean the photos first: photo.py clean")
        if a.rest[:1] == ["solve"]:
            R = motor_sizes(json.load(open(a.rest[1], encoding="utf-8")))[0]
            report_motor(R)
            if "--write" not in a.rest:
                return
            print("\n(below: measure_photo.py's own words. Its \"sure to\" only says how well the points agree, the +- above is the honest one)")
            card.main(a.rest)
            fn = a.rest[a.rest.index("--write") + 1]                          # only there when nothing was missing
            m = json.load(open(fn, encoding="utf-8"))
            m["wheel_d"] = round(R["wheel"]["d"], 2)                           # measure_photo.py gives the middle of the teeth, this is over the tips
            json.dump(m, open(fn, "w", encoding="utf-8"), indent=1)
            print(f"wheel_d is {m['wheel_d']} over the tips of the teeth. Next, in base/: ../kedge/.venv/bin/python -m tools.motor_day {os.path.abspath(fn)}")
        else:
            card.main(a.rest)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
