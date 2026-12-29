"""Read the number off a luggage scale in a film, without the printed board (with the board: read_film.py).

    python any_film.py FOLDER            all films of a folder -> one table
    python any_film.py FILM.mp4                     -> folder FILM_result: table.csv, curve.png, peak.jpg, review.html, summary.txt
    python any_film.py FILM.mp4 --unit kg           if the program is not sure whether it is kg or lb
    python any_film.py FILM.mp4 --corrections corrections.json       after you looked at review.html
    python any_film.py FILM.mp4 --corners x1,y1,x2,y2,x3,y3,x4,y4    if it does not find the display (--mark helps to get them)

A number counts only if two different readers agree on every digit, nothing else is in the way, and a picture next to it says
the same. Everything else is "not sure". No internet is used."""
import argparse, base64, collections, csv, json, math, os, sys
import cv2
import numpy as np
import digits as D

PW, PH = 420, 180                                # the display is straightened to this size
LB = 0.45359237


def order(q):
    q = np.asarray(q, np.float32).reshape(4, 2)
    c = q.mean(0)
    q = q[np.argsort(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]))]       # clockwise on the screen
    s = int(np.argmin(q.sum(1)))
    return np.roll(q, -s, 0)


def find_panels(gray):
    """four-cornered areas that could be a display: lit panels (and dark ones, for bright digits)"""
    H, W = gray.shape
    g = cv2.GaussianBlur(gray, (5, 5), 0)
    otsu = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0]
    levels = sorted({int(otsu), int(otsu) + 30, int(otsu) - 30} | {int(np.percentile(g, p)) for p in (60, 80, 90)})
    masks = [(g > t).astype(np.uint8) for t in levels if 5 < t < 250] + [(g < t).astype(np.uint8) for t in (int(otsu) - 30, 60) if 5 < t < 250]
    k = np.ones((5, 5), np.uint8)
    found = []
    for m in masks:
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
        for c in cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]:
            area = cv2.contourArea(c)
            if not 0.004 * W * H < area < 0.6 * W * H: continue
            hull = cv2.convexHull(c)
            rect = cv2.minAreaRect(hull)
            a, b = rect[1]
            if min(a, b) < 20 or not 1.25 < max(a, b) / min(a, b) < 4.8 or cv2.contourArea(hull) < 0.8 * a * b: continue
            poly = cv2.approxPolyDP(hull, 0.03 * cv2.arcLength(hull, True), True)
            quad = order(poly if len(poly) == 4 else cv2.boxPoints(rect))
            if np.linalg.norm(quad[1] - quad[0]) < np.linalg.norm(quad[3] - quad[0]): quad = np.roll(quad, -1, 0)
            if any(np.abs(quad - f[1]).max() < 8 for f in found): continue
            found.append((area, quad))
    found.sort(key=lambda f: f[0])
    # also: clumps of bright or dark strokes (bright digits on a black display have no visible frame)
    clumps = []
    k9 = np.ones((31, 31), np.uint8)
    for op in (cv2.MORPH_TOPHAT, cv2.MORPH_BLACKHAT):
        strokes = cv2.morphologyEx(g, op, k9)
        m = cv2.dilate((strokes > 60).astype(np.uint8), np.ones((17, 25), np.uint8))
        for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
            (cx, cy), (a, b), ang = cv2.minAreaRect(c)
            if a < b: a, b, ang = b, a, ang + 90
            if b < 40 or a > 0.8 * W or not 1.2 < a / b < 4.5: continue
            quad = order(cv2.boxPoints(((cx, cy), (a * 1.3, b * 1.3), ang)))
            if np.linalg.norm(quad[1] - quad[0]) < np.linalg.norm(quad[3] - quad[0]): quad = np.roll(quad, -1, 0)
            clumps.append((a * b, quad))
    clumps.sort(key=lambda f: -f[0])
    return [f[1] for f in found][:12] + [f[1] for f in clumps][:6]


def straighten(gray, quad, inset=0.02):
    dx, dy = PW * inset, PH * inset
    dst = np.float32([[-dx, -dy], [PW + dx, -dy], [PW + dx, PH + dy], [-dx, PH + dy]])
    return cv2.warpPerspective(gray, cv2.getPerspectiveTransform(np.float32(quad), dst), (PW, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def unit_templates():
    out = []
    for name in ("kg", "lb"):
        for font in (cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_PLAIN):
            for th in (3, 5, 7):
                im = np.zeros((200, 300), np.uint8)
                cv2.putText(im, name, (30, 130), font, 3.0 if font != cv2.FONT_HERSHEY_PLAIN else 6.0, 255, th, cv2.LINE_AA)
                t = cv2.resize(D.tight(im), (40, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
                out.append((name, (t - t.mean()) / (t.std() + 1e-6)))
    return out


UNITS = unit_templates()


def read_unit(crop):
    if crop.size == 0 or crop.shape[0] < 8 or crop.shape[1] < 8: return None
    t = cv2.resize(crop.astype(np.float32), (40, 32), interpolation=cv2.INTER_AREA)
    t = (t - t.mean()) / (t.std() + 1e-6)
    best = {"kg": -1.0, "lb": -1.0}
    for name, u in UNITS: best[name] = max(best[name], float((t * u).mean()))
    a, b = sorted(best, key=best.get, reverse=True)
    return a if best[a] > 0.55 and best[a] - best[b] > 0.12 else None


class Reading:
    def __init__(self, reason, score=0.0):
        self.text, self.decimals, self.unit, self.reason, self.score, self.panel = None, None, None, reason, score, None

    @property
    def ok(self): return self.text is not None


def read_display(panel, net, dark_digits):
    """panel: the straightened display. Returns a Reading; .text stays None if anything is unclear"""
    img = panel if dark_digits else 255 - panel
    small = cv2.resize(img, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(cv2.morphologyEx(small, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), (0, 0), 4)
    bg = cv2.resize(bg, (PW, PH))
    ink = np.clip(bg.astype(np.float32) - img.astype(np.float32), 0, 255)
    top = float(np.percentile(ink, 98))
    if top < 28: return Reading("no contrast")
    ink = np.clip(ink / top, 0, 1)
    edge = 4
    ink[:edge] = ink[-edge:] = 0; ink[:, :edge] = ink[:, -edge:] = 0
    binary = (ink > 0.45).astype(np.uint8)
    # digits of a scale lean a little: put them upright
    best = None
    for s in (-0.04, 0.0, 0.04, 0.08, 0.12, 0.16):
        M = np.float32([[1, s, -s * PH / 2], [0, 1, 0]])
        col = cv2.warpAffine(binary, M, (PW, PH), flags=cv2.INTER_NEAREST).sum(0).astype(np.float64)
        sc = float((col ** 2).sum())
        if best is None or sc > best[0]: best = (sc, s, M)
    ink = cv2.warpAffine(ink, best[2], (PW, PH))
    binary = (ink > 0.45).astype(np.uint8)
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((9, 1), np.uint8))      # only up and down: the dot must stay alone
    n, lab, stats, _ = cv2.connectedComponentsWithStats(closed, 8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < 12: continue
        touches = x <= edge + 1 or y <= edge + 1 or x + w >= PW - edge - 1 or y + h >= PH - edge - 1
        comps.append(dict(x=x, y=y, w=w, h=h, a=area, ids=[i], edge=touches))
    big = [c for c in comps if c["h"] >= 0.14 * PH and c["w"] < 0.3 * PW and not c["edge"]]
    for c in list(big):                           # two digits, or a digit and the dot, that touch: cut at the thinnest column
        if c["h"] >= 0.3 * PH and c["w"] > 0.72 * c["h"] and len(c["ids"]) == 1:
            m = lab[c["y"]:c["y"] + c["h"], c["x"]:c["x"] + c["w"]] == c["ids"][0]
            col = m.sum(0); a, b = int(c["w"] * 0.15), int(c["w"] * 0.85)
            k = a + int(np.argmin(col[a:b]))
            if col[k] <= 0.2 * c["h"]:
                left = m.copy(); left[:, k:] = False; lab[c["y"]:c["y"] + c["h"], c["x"]:c["x"] + c["w"]][m & ~left] = n
                for ident, part, x0 in ((c["ids"][0], left, 0), (n, m & ~left, k)):
                    ys, xs = np.nonzero(part)
                    if len(xs) == 0: continue
                    piece = dict(x=c["x"] + xs.min(), y=c["y"] + ys.min(), w=xs.max() - xs.min() + 1, h=ys.max() - ys.min() + 1, a=len(xs), ids=[ident], edge=c["edge"])
                    comps.append(piece)
                    if piece["h"] >= 0.14 * PH: big.append(piece)
                comps.remove(next(q for q in comps if q is c)); big.remove(next(q for q in big if q is c)); n += 1
    big.sort(key=lambda c: c["x"])
    merged = []                                   # the upper and lower half of a 1 belong together
    for c in big:
        p = merged[-1] if merged else None
        over = min(p["x"] + p["w"], c["x"] + c["w"]) - max(p["x"], c["x"]) if p else 0
        tall_one = p and max(p["y"] + p["h"], c["y"] + c["h"]) - min(p["y"], c["y"])
        pieces = p and -over < 0.11 * tall_one and max(p["x"] + p["w"], c["x"] + c["w"]) - min(p["x"], c["x"]) < 0.82 * tall_one      # bars with gaps between them
        if p and (over > 0.5 * min(p["w"], c["w"]) or pieces):
            x0, y0 = min(p["x"], c["x"]), min(p["y"], c["y"])
            p.update(w=max(p["x"] + p["w"], c["x"] + c["w"]) - x0, h=max(p["y"] + p["h"], c["y"] + c["h"]) - y0, x=x0, y=y0, a=p["a"] + c["a"], ids=p["ids"] + c["ids"])
        else: merged.append(dict(c))
    for m in merged:                              # a top or bottom bar that stands a little apart from its digit
        if m["h"] < 0.3 * PH: continue
        for c in comps:
            if set(c["ids"]) & set(m["ids"]) or c["edge"] or c["h"] >= 0.14 * PH or c["w"] < 1.8 * c["h"] or c["w"] < 0.18 * m["h"]: continue
            inside_x = min(m["x"] + m["w"], c["x"] + c["w"]) - max(m["x"], c["x"])
            apart = max(m["y"] - (c["y"] + c["h"]), c["y"] - (m["y"] + m["h"]))
            if inside_x > 0.7 * c["w"] and apart < 0.11 * m["h"]:
                x0, y0 = min(m["x"], c["x"]), min(m["y"], c["y"])
                m.update(w=max(m["x"] + m["w"], c["x"] + c["w"]) - x0, h=max(m["y"] + m["h"], c["y"] + c["h"]) - y0, x=x0, y=y0, a=m["a"] + c["a"], ids=m["ids"] + c["ids"])
    tall = [c for c in merged if c["h"] >= 0.3 * PH]
    if not tall: return Reading("no digits")
    dh = float(np.median(sorted(c["h"] for c in tall)[-4:]))
    base = float(np.median([c["y"] + c["h"] for c in tall if c["h"] > 0.82 * dh] or [c["y"] + c["h"] for c in tall]))
    mid = base - dh / 2                           # a 4 or a 1 has no top and no bottom bar: shorter, but in the same middle
    main = [c for c in tall if 0.72 * dh < c["h"] < 1.13 * dh and abs(c["y"] + c["h"] / 2 - mid) < 0.09 * dh]
    if not 2 <= len(main) <= 5: return Reading("no number found")
    for a, b in zip(main, main[1:]):
        if b["x"] - (a["x"] + a["w"]) > 0.85 * dh: return Reading("gap inside the number", 1)
    if main[0]["x"] < 0.55 * dh or PW - (main[-1]["x"] + main[-1]["w"]) < 0.35 * dh:
        return Reading("number too close to the edge: a digit may be cut off", 1.5)
    used = {i for c in main for i in c["ids"]}
    pictures, reads, clarity = [], [], []
    for c in main:
        mask = np.isin(lab[c["y"]:c["y"] + c["h"], c["x"]:c["x"] + c["w"]], c["ids"])
        crop = ink[c["y"]:c["y"] + c["h"], c["x"]:c["x"] + c["w"]] * mask
        ys, xs = np.nonzero(crop > 0.45)
        if len(xs) == 0: return Reading("empty digit", 1)
        crop = crop[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        pictures.append(D.fit(crop))
        d, cl = D.bars(crop)
        reads.append(d); clarity.append(cl)
    probs = net(pictures)
    first, last = main[0], main[-1]
    r = Reading("unclear digit", score=sum(float(p[:10].max()) for p in probs) + sum(0.5 for d in reads if d is not None))
    r.panel = panel
    # the dot, the unit and anything that should not be there
    dots, unit_parts, stray = [], [], 0
    for c in comps:
        if set(c["ids"]) & used: continue
        cx, bottom = c["x"] + c["w"] / 2, c["y"] + c["h"]
        inside = first["x"] - 0.9 * dh < cx < last["x"] + last["w"] + 0.3 * dh and c["y"] < base + 0.1 * dh and bottom > base - 1.05 * dh
        if c["h"] < 0.24 * dh and c["w"] < 0.24 * dh and abs(bottom - base) < 0.16 * dh and first["x"] + first["w"] * 0.5 < cx < last["x"] + last["w"] * 0.6:
            dots.append(c)
        elif c["x"] > last["x"] + last["w"] + 0.02 * dh and 0.15 * dh < c["h"] < 0.75 * dh and c["y"] > base - 0.72 * dh and not c["edge"]:
            unit_parts.append(c)
        elif c["x"] > last["x"] and c["x"] - (last["x"] + last["w"]) < 0.6 * dh and c["h"] > 0.15 * dh and c["y"] < base - 0.72 * dh and not c["edge"]:
            stray += 1                            # tall ink right after the number: a broken last digit, not the unit
        elif inside and c["a"] > 0.012 * dh * dh and not (c["h"] < 0.24 * dh and abs(bottom - base) < 0.16 * dh):
            stray += 1
    # a digit that runs into the frame of the display is cut off: 2.33 must not become 2.3
    if any(c["edge"] and 0.3 * dh < c["h"] < 1.2 * dh and c["w"] < 0.7 * dh and c["y"] > base - 1.2 * dh and c["y"] + c["h"] < base + 0.2 * dh
           and (0 < c["x"] - (last["x"] + last["w"]) < 0.8 * dh or 0 < first["x"] - (c["x"] + c["w"]) < 0.8 * dh) for c in comps):
        r.reason = "number cut off"; return r
    if unit_parts:
        x0 = min(c["x"] for c in unit_parts); y0 = min(c["y"] for c in unit_parts)
        x1 = max(c["x"] + c["w"] for c in unit_parts); y1 = max(c["y"] + c["h"] for c in unit_parts)
        r.unit = read_unit(ink[y0:y1, x0:x1])
    # glare: a white patch can wipe out a bar (8 looks like 0, 12.3 looks like 2.3)
    two_decimals = len(dots) == 1 and sum(1 for c in main if c["x"] + c["w"] / 2 > dots[0]["x"]) == 2
    # 0.53 must not become 0.5: unless two digits follow the dot, there must be room for one more digit inside the picture
    if not two_decimals and PW - (last["x"] + last["w"]) < 0.8 * dh:
        r.reason = "number too close to the edge: a digit may be cut off"; return r
    zone = (slice(max(0, int(base - 1.05 * dh)), min(PH, int(base + 0.05 * dh))), slice(max(0, int(first["x"] - 0.9 * dh)), min(PW, int(last["x"] + last["w"] + (4 if two_decimals else 0.8 * dh)))))      # also where a hidden digit would stand
    # glare makes a place brighter than the display itself can be. With two digits after the dot nothing can follow
    z = img[zone].astype(np.float32)
    level = float(np.median(bg[zone]))
    if dark_digits and ((z > level + 26).mean() > 0.004 or (bg[zone] > level + 30).mean() > 0.04):
        r.reason = "glare"; return r
    if stray: r.reason = "something beside the number"; return r
    text = ""
    for p, d, cl in zip(probs, reads, clarity):
        k = int(p.argmax())
        if d is None or k != d or p[k] < 0.9 or cl < 0.15: return r
        text += str(k)
    # 11.83 must not become 1.83: a "1" stands at the right of its place, so a hidden "1" before it stands far off
    if text[0] == "1" and first["x"] < 1.0 * dh:
        r.reason = "number too close to the edge: a digit may be cut off"; return r
    if len(dots) > 1: r.reason = "two dots"; return r
    if dots:
        cx = dots[0]["x"] + dots[0]["w"] / 2
        after = sum(1 for c in main if c["x"] + c["w"] / 2 > cx)
        if not 1 <= after <= 2: r.reason = "dot in an odd place"; return r
        r.decimals = after
    r.text, r.reason, r.score = text, "", r.score + 10 + len(text)
    return r


def load(path, width=1280):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened(): sys.exit("cannot open " + path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    scale = None
    while True:
        ok, f = cap.read()
        if not ok: break
        if scale is None: scale = min(1.0, width / max(f.shape[:2]))
        if scale < 1: f = cv2.resize(f, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        yield f, fps, scale
    cap.release()


def track(prev, cur, quad):
    """follow the display from the last picture to this one (the hand shakes)"""
    mask = np.zeros(prev.shape, np.uint8)
    c = quad.mean(0)
    cv2.fillConvexPoly(mask, ((quad - c) * 1.5 + c).astype(np.int32), 255)
    p = cv2.goodFeaturesToTrack(prev, 60, 0.01, 6, mask=mask)
    if p is None or len(p) < 6: return None
    q, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p, None, winSize=(31, 31), maxLevel=3)
    good = st.ravel() == 1
    if good.sum() < 6: return None
    M, _ = cv2.estimateAffinePartial2D(p[good], q[good], ransacReprojThreshold=2.0)
    return None if M is None else (quad @ M[:, :2].T + M[:, 2]).astype(np.float32)


def upside_down(path, net):
    """a scale that hangs or lies the other way round. Only turned if "kg" or "lb" reads right turned, and never the other way"""
    seen = [0, 0]
    for i, (frame, _, _) in enumerate(load(path)):
        if i % 15: continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        found = [False, False]
        for q in find_panels(gray)[:8]:
            pan = straighten(gray, q)
            for turned in (0, 1):
                for dark in (True, False):
                    if not found[turned] and read_display(cv2.rotate(pan, cv2.ROTATE_180) if turned else pan, net, dark).unit: found[turned] = True
        seen[0] += found[0]; seen[1] += found[1]
        if i >= 15 * 20 or max(seen) >= 6: break
    return seen[1] >= 3 and seen[1] > 3 * seen[0]


def read_film(path, net, corners=None):
    """one Reading for every picture, plus a small picture of the display for the review page"""
    out, prev, quad, fps, polarity = [], None, None, 30.0, None
    turned = upside_down(path, net)
    for i, (frame, fps, scale) in enumerate(load(path)):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        tracked = None
        if quad is not None and prev is not None: tracked = track(prev, gray, quad)
        if corners is not None and i == 0: tracked = order(np.float32(corners).reshape(4, 2) * scale)
        cands = [tracked] if tracked is not None else []
        best, best_quad = Reading("display not found"), None

        def attempt(q):
            nonlocal best, best_quad, polarity
            pan = straighten(gray, q)
            if turned: pan = cv2.rotate(pan, cv2.ROTATE_180)
            for dark in ([polarity] if polarity is not None else [True, False]):
                r = read_display(pan, net, dark)
                if r.score > best.score or (best_quad is None and r.score >= best.score):
                    best, best_quad = r, q
                    best.dark, best.panel = dark, pan
        for q in cands: attempt(q)
        if not best.ok and (corners is None or i == 0 or tracked is None):
            for q in find_panels(gray):
                attempt(q)
                if best.ok and best.score > 13: break
        if best.ok and polarity is None: polarity = best.dark
        if best_quad is not None and (best.ok or best.score > 1.5): quad = best_quad
        elif tracked is not None: quad = tracked
        view = best.panel if best.panel is not None else cv2.resize(gray, (PW, int(PW * gray.shape[0] / gray.shape[1])))
        best.view = cv2.imencode(".jpg", cv2.resize(view, None, fx=0.6, fy=0.6), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()
        best.panel = None
        best.quad = None if best_quad is None else (best_quad / scale).tolist()
        out.append(best)
        prev = gray
    return out, fps


def decide(reads, unit_wanted=None, corrections=None):
    """raw readings -> per picture (value in the shown unit or None, reason), decimals, unit"""
    dots = collections.Counter(r.decimals for r in reads if r.ok and r.decimals)
    decimals, share = (dots.most_common(1)[0][0], dots.most_common(1)[0][1] / sum(dots.values())) if dots else (None, 0)
    units = collections.Counter(r.unit for r in reads if r.unit)
    unit = unit_wanted
    if not unit and units:
        u, c = units.most_common(1)[0]
        if c >= 3 and c / sum(units.values()) > 0.9: unit = u
    raw, why = [], []
    for r in reads:
        v = None; reason = r.reason
        if r.ok:
            if decimals is None or share < 0.9: reason = "where is the dot?"
            elif r.decimals not in (None, decimals): reason = "dot moved"
            elif len(r.text) <= decimals: reason = "too few digits"
            else:
                v = int(r.text) / 10 ** decimals
                if v > (110 if unit == "lb" else 75): v, reason = None, "more than a luggage scale can show"
        raw.append(v); why.append(reason)
    n = len(raw); out = list(raw)
    for i, v in enumerate(raw):
        if v is None: continue
        near = [raw[j] for j in range(max(0, i - 3), min(n, i + 4)) if j != i]
        if v not in near: out[i], why[i] = None, "only one picture says so"
    text = ["" if v is None else ("%.*f" % (decimals, v)).replace(".", "") for v in out]
    for i, v in enumerate(out):                                   # 2.35 next to 12.35: the first digit may be hidden
        if v is None: continue
        longer = [t for t in text[max(0, i - 12):i + 13] if len(t) > len(text[i])]
        if any(t.endswith(text[i][-2:]) for t in longer) and len(longer) >= 2: out[i], why[i] = None, "a digit may be hidden"
    if corrections:
        for k, t in corrections.items():
            i = int(k)
            if 0 <= i < n:
                try: out[i], why[i] = float(str(t).replace(",", ".")), "typed by a person"
                except ValueError: out[i], why[i] = None, "a person could not read it either"
    return out, why, decimals, unit


def summarise(values, fps, unit):
    """highest sure value and the value while it goes on after slipping"""
    known = [(i, v) for i, v in enumerate(values) if v is not None]
    if not known: return None
    peak_i, peak = max(known, key=lambda k: k[1])
    after = None
    drop = next((i for i, v in known if i > peak_i and v < 0.8 * peak), None)
    if drop is not None:
        window = [v for i, v in known if drop + 0.3 * fps <= i <= drop + 2.0 * fps and v > 0.05 * peak]
        if len(window) >= 5: after = float(np.median(window))
    lo, hi = max(0, peak_i - int(fps)), min(len(values), peak_i + int(fps))
    doubt = sum(1 for v in values[lo:hi] if v is None)
    gap = run = 0                                             # the longest stretch without a number, anywhere
    for v in values:
        run = run + 1 if v is None else 0
        gap = max(gap, run)
    return dict(peak=peak, peak_frame=peak_i, after=after, doubt_near_peak=doubt, blind=gap / fps, share_sure=len(known) / len(values))


def curve_picture(times, kg, s, label):
    W, H, L, B = 1200, 600, 80, 60
    im = np.full((H, W, 3), 255, np.uint8)
    known = [v for v in kg if v is not None]
    top = max(known + [1.0]) * 1.15; end = max(times[-1], 0.1)
    X = lambda t: int(L + t / end * (W - L - 30)); Y = lambda v: int(H - B - v / top * (H - B - 30))
    step = next(x for x in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50) if top / x <= 9)
    for k in range(int(top / step) + 1):
        cv2.line(im, (L, Y(k * step)), (W - 30, Y(k * step)), (225, 225, 225), 1)
        cv2.putText(im, "%g" % (k * step), (10, Y(k * step) + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (60, 60, 60), 1, cv2.LINE_AA)
    for k in range(11):
        t = end * k / 10
        cv2.putText(im, "%.1f s" % t, (X(t) - 20, H - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (60, 60, 60), 1, cv2.LINE_AA)
    for t, v in zip(times, kg):
        if v is None: cv2.line(im, (X(t), H - B), (X(t), H - B + 8), (0, 140, 255), 2)      # orange tick: not sure here
        else: cv2.circle(im, (X(t), Y(v)), 3, (160, 60, 20), -1, cv2.LINE_AA)
    if s:
        cv2.circle(im, (X(times[s["peak_frame"]]), Y(kg[s["peak_frame"]])), 9, (0, 0, 220), 2, cv2.LINE_AA)
    cv2.putText(im, label + "    orange ticks: not sure", (L, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
    return im


PAGE = """<!doctype html><meta charset="utf-8"><title>Check the doubtful pictures</title>
<style>body{font:18px sans-serif;margin:1em}div{display:inline-block;margin:8px;padding:8px;border:1px solid #999;vertical-align:top}
img{display:block;max-width:300px}input{font-size:22px;width:7em}button{font-size:20px;padding:.5em}</style>
<h2>The program was not sure here</h2><p>Type what the display shows, for example 12.35. Cannot read it either? Leave it empty.
Then press the button and put the file <b>corrections.json</b> next to the film.</p>
<button onclick="save()">Save corrections.json</button><br>%s<br><button onclick="save()">Save corrections.json</button>
<script>function save(){const o={};for(const e of document.querySelectorAll('input'))if(e.value.trim())
for(let i=+e.dataset.a;i<=+e.dataset.b;i++)o[i]=e.value.trim();const a=document.createElement('a');
a.href=URL.createObjectURL(new Blob([JSON.stringify(o)],{type:'application/json'}));a.download='corrections.json';a.click()}</script>"""


def review_page(reads, values, why, times, fps, peak_frame):
    runs, i, n = [], 0, len(values)
    while i < n:
        if values[i] is None:
            j = i
            while j + 1 < n and values[j + 1] is None and j + 1 - i < max(3, int(fps / 5)): j += 1     # short runs: the number changes fast
            runs.append((i, j)); i = j + 1
        else: i += 1
    if len(runs) > 80:                                                                  # the ones near the highest value first
        runs = sorted(sorted(runs, key=lambda r: abs(r[0] - (peak_frame or 0)))[:80])
    cards = "".join('<div><img src="data:image/jpeg;base64,%s">%.2f s (%s)<br><input data-a="%d" data-b="%d" inputmode="decimal"></div>' % (
        base64.b64encode(reads[(a + b) // 2].view).decode(), times[a], why[(a + b) // 2], a, b) for a, b in runs)
    return PAGE % (cards or "<p>Nothing to check.</p>")


def mark_page(path):
    for frame, fps, scale in load(path, width=100000):
        data = base64.b64encode(cv2.imencode(".jpg", frame)[1].tobytes()).decode()
        return """<!doctype html><meta charset="utf-8"><p>Click the four corners of the display: top left, top right, bottom right, bottom left.</p>
<p id="o" style="font:18px monospace"></p><img id="i" style="max-width:100%%" src="data:image/jpeg;base64,%s">
<script>const p=[];i.onclick=e=>{const r=i.getBoundingClientRect(),k=i.naturalWidth/r.width;
p.push(Math.round((e.clientX-r.left)*k),Math.round((e.clientY-r.top)*k));if(p.length>8)p.splice(0,2);
o.textContent=p.length==8?'python any_film.py FILM --corners '+p.join(','):p.length/2+' corners'}</script>""" % data


def run(path, out=None, unit=None, corrections=None, corners=None, quiet=False):
    net = D.Net()
    reads, fps = read_film(path, net, corners)
    if not reads: sys.exit("the film has no pictures")
    values, why, decimals, unit = decide(reads, unit, corrections)
    times = [i / fps for i in range(len(values))]
    factor = None if unit is None else (LB if unit == "lb" else 1.0)
    kg = [None if v is None or factor is None else round(v * factor, 3) for v in values]
    shown = values
    s = summarise(shown, fps, unit)
    out = out or os.path.splitext(path)[0] + "_result"
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "table.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["picture", "time_s", "shown", "unit", "kg", "state"])
        for i, v in enumerate(values):
            w.writerow([i, "%.3f" % times[i], "" if v is None else "%.*f" % (decimals or 2, v), unit or "not sure", "" if kg[i] is None else kg[i], "sure" if v is not None and not why[i] else why[i] if why[i] else "sure"])
    lines = []
    if s is None: lines.append("NOT SURE: no number could be read. Look at review.html, or use --mark and --corners.")
    else:
        u = unit or "(kg or lb? not sure: run again with --unit kg or --unit lb)"
        lines.append("highest sure value: %.*f %s  at %.2f s" % (decimals, s["peak"], u, times[s["peak_frame"]]))
        if unit == "lb": lines.append("  that is %.2f kg" % (s["peak"] * LB))
        lines.append("after slipping: " + ("%.*f %s" % (decimals, s["after"], unit or "") if s["after"] is not None else "no clear drop seen, or not sure"))
        lines.append("pictures with a sure number: %d of %d" % (round(s["share_sure"] * len(values)), len(values)))
        if s["doubt_near_peak"]: lines.append("CHECK: %d doubtful pictures within 1 s of the highest value. It could have been higher. Open review.html." % s["doubt_near_peak"])
        elif s["blind"] > 0.5: lines.append("CHECK: for %.1f s no number could be read. The highest value could be there. Open review.html." % s["blind"])
        for i, (frame, _, _) in enumerate(load(path)):
            if i == s["peak_frame"]:
                cv2.putText(frame, "%.*f %s at %.2f s" % (decimals, s["peak"], unit or "?", times[i]), (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2, cv2.LINE_AA)
                cv2.imwrite(os.path.join(out, "peak.jpg"), frame); break
    cv2.imwrite(os.path.join(out, "curve.png"), curve_picture(times, shown, s, "%s, %s over time" % (os.path.basename(path), unit or "unit not sure")))
    open(os.path.join(out, "review.html"), "w").write(review_page(reads, values, why, times, fps, s and s["peak_frame"]))
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    if not quiet: print("\n".join(lines) + "\nall in " + out)
    return dict(values=values, why=why, unit=unit, decimals=decimals, summary=s, fps=fps)


def surely_highest(got):
    """the highest value in kg, only if nothing speaks against it; else None"""
    s = got["summary"]
    if not s or got["unit"] is None or s["doubt_near_peak"] or s["blind"] > 0.5: return None
    return s["peak"] * (LB if got["unit"] == "lb" else 1.0)


def folder(path, unit=None):
    """all films of a folder -> one table with the columns of the pull test T2 (testkit/templates/COLUMNS.md)"""
    from read_film import films                                        # leaves out copies and empty files of a phone
    names, left = films(path)
    for x in left: print("Left out: " + x + ".")
    if not names: sys.exit("There is no film in this folder.")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "T2_pull_out.csv"), encoding="utf-8-sig") as f:
        columns = next(csv.reader(f))
    rows, sure = [], 0
    for name in names:
        stem = os.path.splitext(name)[0].replace(os.sep, "_")
        out = os.path.join(path, stem + "_result")
        typed = os.path.join(out, "corrections.json")                 # saved from review.html
        got = run(os.path.join(path, name), out, unit, json.load(open(typed)) if os.path.exists(typed) else None, quiet=True)
        kg, s = surely_highest(got), got["summary"]
        if kg is not None:
            sure += 1
            note = "peak_kg by any_film.py: compare with peak.jpg before you use it"
        else:
            note = "NOT SURE, read it by eye"
            if s and got["unit"]: note += " (at least %.2f kg)" % (s["peak"] * (LB if got["unit"] == "lb" else 1.0))
        row = dict.fromkeys(columns, "")
        row.update(film=name, peak_kg="" if kg is None else "%.2f" % kg, note=note)
        rows.append(row)
        print("%s: %s" % (name, "%.2f kg" % kg if kg is not None else note))
    table = os.path.join(path, "CHECK_FIRST_T2_pull_out.csv")
    with open(table, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, columns); w.writeheader(); w.writerows(rows)
    print("\n%d of %d films have a number. Table: %s" % (sure, len(rows), table))
    print("Check every picture, fill the empty columns (date, soil, anchor, ...), then copy the table into testkit/data.")
    return rows


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("film", help="one film, or a folder of films"); a.add_argument("--out"); a.add_argument("--unit", choices=["kg", "lb"]); a.add_argument("--corrections"); a.add_argument("--corners"); a.add_argument("--mark", action="store_true")
    o = a.parse_args()
    if o.mark:
        p = os.path.splitext(o.film)[0] + "_mark.html"; open(p, "w").write(mark_page(o.film)); print("open " + p)
    elif os.path.isdir(o.film):
        folder(o.film, o.unit)
    else:
        run(o.film, o.out, o.unit, json.load(open(o.corrections)) if o.corrections else None, [float(x) for x in o.corners.split(",")] if o.corners else None)
