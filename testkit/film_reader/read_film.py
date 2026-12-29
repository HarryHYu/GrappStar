"""Reads the kilos off the film of a pull: slip number, kg and cm against time, highest kg in the first 5 cm, and the picture it took the number from.
    python3 read_film.py --learn film.mov --shows 0.00       once for a scale: a film in which it shows exactly this number. Makes scale.json and scale_CHECK.png
    python3 read_film.py folder                              all films in it: CHECK.html (look at it), NOT_YET_my_pulls.csv, and curves/
    python3 read_film.py folder --form form.csv              the same with your form: columns slip,soil,round,piece,end,note
    python3 read_film.py folder --compare by_eye.csv         columns film,kg: was the program right? Only after this the table is called my_pulls.csv
It never guesses. Not sure means "read it yourself", with the reason. Needs opencv (Mac: python3 -m pip install opencv-python), no internet."""
import argparse, base64, csv, hashlib, html, json, os, re, sys
import numpy as np
import cv2
import board as B

H = os.path.dirname(os.path.abspath(__file__))
SEG = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg", " ": ""}
READ = {frozenset(v): k for k, v in SEG.items()}
READ.update({frozenset("cdefg"): "6", frozenset("abcfg"): "9", frozenset("abcf"): "7"})           # the same digits, drawn another way
PX = 8                                                                # pixels for a mm in the straightened display
START_KG, WAY_MM, SAME = 0.2, 50.0, 0.05                              # the pull begins at 0.2 kg; the first 5 cm; two numbers count as equal up to 0.05 kg
ON, OFF = 0.62, 0.30                                                  # darkness of a bar: over ON it is there, under OFF it is not, between: not sure
LEAST = 3                                                             # so many pictures in a row have to show the same number
SIGNS = 0.18                                                          # so different may the signs beside the digits look
GAP, GAP_LOW = 0.21, 1.0                                              # seconds without a number: near the highest one, and far under it
TEN, SURE_OF_TEN = 10, 0.8                                            # the rule: 10 real films compared, sure in 8 of 10, none of the sure ones wrong
FILMS = (".mov", ".mp4", ".m4v", ".avi", ".mkv")


# ================================================================================ marks
def finder():
    d = cv2.aruco.getPredefinedDictionary(B.DICT)
    p = cv2.aruco.DetectorParameters() if hasattr(cv2.aruco, "ArucoDetector") else cv2.aruco.DetectorParameters_create()
    p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    p.errorCorrectionRate = 0.0                                       # a mark with one wrong square is no mark
    if hasattr(cv2.aruco, "ArucoDetector"):
        f = cv2.aruco.ArucoDetector(d, p)
        return lambda g: f.detectMarkers(g)[:2]
    return lambda g: cv2.aruco.detectMarkers(g, d, parameters=p)[:2]


def marks(find, gray):
    c, n = find(gray)
    out = {}
    for k, q in zip([] if n is None else n.flatten(), c):
        out.setdefault(int(k), []).append(q.reshape(4, 2))
    return {k: v[0] for k, v in out.items() if len(v) == 1}           # a mark that is there twice is worth nothing


def plane(m, places, side, least):
    """picture -> mm on the plane of these marks. None when too few are seen or they do not fit together"""
    have = [k for k in places if k in m]
    if len(have) < least:
        return None
    a, b = np.concatenate([m[k] for k in have]).astype(float), np.array([p for k in have for p in B.square(places[k], side)], float)
    h, _ = cv2.findHomography(a, b, 0)
    if h is None or np.abs(cv2.perspectiveTransform(a[None], h)[0] - b).max() > 0.12 * side:
        return None
    return h


# ================================================================================ the display
def straight(gray, h):
    """the window of the frame, seen from above, PX pixels a mm"""
    x, y, w, t = B.WINDOW
    return cv2.warpPerspective(gray, np.array([[PX, 0, -x * PX], [0, PX, -y * PX], [0, 0, 1.0]]) @ h, (w * PX, t * PX), flags=cv2.INTER_LINEAR)


def bars(L, cell):
    """places (x, y in pixels) of the seven bars of a digit, and beside each bar two places where never a bar is"""
    w, h, t, s = L["w"], L["h"], L["t"], L["slant"]
    x0 = L["x0"] + L["pitch"] * cell
    P = lambda u, v: (x0 + u + s * (h - v), L["y0"] + v)              # leaning to the right
    a = np.linspace(.32, .68, 5)
    d = np.array([-.22, 0, .22]) * t
    hor = lambda v: [P(w * q, v + e) for q in a for e in d]
    ver = lambda u, v0, v1: [P(u + e, v0 + (v1 - v0) * q) for q in a for e in d]
    z = np.linspace(.14, .86, 13)                                     # the whole bar, from end to end
    whole = dict(a=[P(w * q, t / 2) for q in z], g=[P(w * q, h / 2) for q in z], d=[P(w * q, h - t / 2) for q in z], f=[P(t / 2, .6 * t + (h / 2 - .8 * t) * q) for q in z], b=[P(w - t / 2, .6 * t + (h / 2 - .8 * t) * q) for q in z],
                 e=[P(t / 2, h / 2 + .2 * t + (h / 2 - .8 * t) * q) for q in z], c=[P(w - t / 2, h / 2 + .2 * t + (h / 2 - .8 * t) * q) for q in z])
    mid, r, k = h / 2, w - t / 2, max(1.6 * t, .12 * h)
    up, low, wide = (t + mid) / 2, (mid + h - t) / 2, w / 2
    hole = lambda v: [P(wide + e, v + f) for e in (-.08 * w, 0, .08 * w) for f in (-.03 * h, 0, .03 * h)]
    side = lambda u, v: [P(u + e, v + f) for e in (0,) for f in (-.05 * h, 0, .05 * h)]
    g = min(.9 * t, .5 * (L["pitch"] - w))
    all_ = dict(a=(hor(t / 2), hole(up), [P(wide, -k)]), g=(hor(mid), hole(up), hole(low)), d=(hor(h - t / 2), hole(low), [P(wide, h + k)]),
                f=(ver(t / 2, t, mid), hole(up), side(-g, up)), b=(ver(r, t, mid), hole(up), side(w + g, up)), e=(ver(t / 2, mid, h - t), hole(low), side(-g, low)), c=(ver(r, mid, h - t), hole(low), side(w + g, low)))
    M_, W_, H_ = 8, B.WINDOW[2] * PX, B.WINDOW[3] * PX                 # a place that lies on the white frame is no good: then the place inside the digit counts alone
    ok = lambda q: all(M_ <= x <= W_ - M_ and M_ <= y <= H_ - M_ for x, y in q)
    return {q: (on, one, two if ok(two) else one, whole[q]) for q, (on, one, two) in all_.items()}


def pick(img, places):
    p = np.asarray(places, np.float32)
    v = cv2.remap(img, p[None, :, 0], p[None, :, 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return v[0]


def points(L):
    """everything that is looked up in a picture, in one list, so that one look-up does it"""
    if "_pts" not in L:
        P, where = [], {}
        add = lambda key, q: (where.__setitem__(key, (len(P), len(P) + len(q))), P.extend(q))
        for i in range(L["n"] + 1):
            for s, (on, one, two, long) in bars(L, i - 1).items():
                add((i, s, 0), on), add((i, s, 1), one), add((i, s, 2), two), add((i, s, 3), long)
        r = .3 * L["dot_r"]
        add("dot", [(L["dot"][0] + a, L["dot"][1] + b) for a in (-r, 0, r) for b in (-r, 0, r)])
        L["_pts"], L["_where"] = np.array(P, np.float32), where
    return L["_pts"], L["_where"]


def clear(v, paper, C):
    """a bar that is not there looks like the paper beside it, from end to end. A small reflection on a bar that IS there is brighter in the middle or leaves the ends dark"""
    v = np.sort(v)
    return v[1] > paper - .33 * C and v[-2] < paper + .33 * C and v[-2] - v[1] < .45 * C


def look(img, L):
    """(text or None, darkness of the bars, darkness of a bar that is there). img: straightened display, digits dark. None: at least one bar is not sure"""
    P, W = points(L)
    v = pick(img, P)
    at = lambda k: v[W[k][0]:W[k][1]]
    side = {}
    for i in range(L["n"] + 1):
        for s in "abcdefg":
            side[i, s] = (float(np.median(at((i, s, 0)))), float(np.median(at((i, s, 1)))), float(np.median(at((i, s, 2)))))
    paper = np.array([(b + c) / 2 for a, b, c in side.values()])
    ground, dark = float(np.median(paper)), []
    for a, b, c in side.values():
        dark.append((b + c) / 2 - a)
    C = float(np.median(np.sort(dark)[-4:]))                                   # how much darker a bar is that is there
    if C < 22 or C < .25 * L["contrast"]:
        return None, None, C
    text, all_ = "", {}
    for i in range(L["n"] + 1):
        on = set()
        for s in "abcdefg":
            a, b, c = side[i, s]
            near = max(b, c)                                          # light that falls on the glass makes a bar vanish: the paper beside it is brighter then
            q = ((b + c) / 2 - a) / C
            all_[i, s] = q
            uneven = abs(b - c) > .45 * C
            spread = float(np.ptp(at((i, s, 0)))) > .75 * C           # half of the bar is there
            if q >= ON and not spread:
                on.add(s)
            elif abs(q) <= OFF and clear(at((i, s, 3)), (b + c) / 2, C) and not uneven and near < 249 and near < ground + .5 * C and min(b, c) > ground - .6 * C and not spread:
                pass
            else:
                return None, all_, C
        if frozenset(on) not in READ:
            return None, all_, C
        text += READ[frozenset(on)]
    d = (ground - float(np.median(at("dot")))) / C
    if d < .5 or " " in text.strip() or text[1:].startswith(" ") or not text[1:].strip():
        return None, all_, C
    lead = text[0]
    if lead == "0" or " " in text[1:]:
        return None, all_, C
    s = text.strip()
    k = L["behind"]
    return s[:len(s) - k] + "." + s[len(s) - k:], all_, C


def rest(img, L, C):
    """what stands beside the digits (kg, lb, hold, battery): 0 nothing to 1 as dark as a bar, half the size"""
    m = L["_rest"] if "_rest" in L else L.setdefault("_rest", rest_mask(L))
    g = cv2.GaussianBlur(img, (0, 0), 1.0).astype(np.float32)
    big = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    return cv2.resize(np.where(m, np.clip((big - g) / C, 0, 1.2), 0).astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)


def other(a, b):
    """0: the same signs, 1: nothing in common. The frame may lie a pixel beside its old place"""
    a, b = np.where(a > .3, a, 0), np.where(b > .3, b, 0)
    if a.sum() + b.sum() < 6:
        return 0.0
    best = 1.0
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            best = min(best, float(np.abs(a - np.roll(b, (dy, dx), (0, 1))).sum() / (a.sum() + b.sum())))
    return best


def rest_mask(L):
    x, y, w, h = B.WINDOW
    m = np.zeros((h * PX, w * PX), bool)
    m[8:-8, 8:-8] = True
    a, b = L["x0"] - L["pitch"] - L["t"], L["x0"] + L["pitch"] * (L["n"] - 1) + L["w"] + abs(L["slant"]) * L["h"] + 1.2 * L["t"]
    m[max(0, int(L["y0"] - L["t"])):int(L["y0"] + L["h"] + 1.4 * L["t"]), max(0, int(a)):int(b)] = False
    return m


# ================================================================================ learning a scale from one known number
def fit(img, shows):
    """where the digits lie, from a picture in which the number is known"""
    d = shows.replace(".", "")
    n, behind = len(d), len(d) - shows.index(".")
    g = cv2.GaussianBlur(img, (0, 0), 1.2).astype(np.float32)
    big = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8))
    D = big - g
    D /= max(1.0, float(np.percentile(D, 99)))
    ink = cv2.morphologyEx((D > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 3), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(ink)
    high = [s for s in st[1:k] if s[3] > .3 * img.shape[0]]
    if not high:
        return None
    y0, y1 = min(s[1] for s in high), max(s[1] + s[3] for s in high)
    top, row, at = y1 - y0, [], None
    use = (ink[y0:y0 + int(.72 * top)].sum(0) > .06 * top).astype(int)      # above the point every digit but 1 and 4 has a gap to the next one
    for x in range(len(use) + 1):
        if x < len(use) and use[x] and at is None:
            at = x
        elif at is not None and (x == len(use) or not use[x]):
            if x - at > .25 * top:
                row.append((at, y0, x - at, top))
            at = None
    if len(row) < n:
        return None
    best = None
    for i in range(len(row) - n + 1):
        q = np.array(row[i:i + n], float)
        step = np.diff(q[:, 0]) if n > 1 else np.array([q[0, 2] * 1.3])
        if np.ptp(step) > .25 * step.mean():
            continue
        L = dict(x0=q[0, 0], y0=q[:, 1].mean(), w=q[:, 2].max(), h=q[:, 3].mean(), pitch=float(step.mean()), slant=0.0, t=.13 * q[:, 3].mean(), n=n, behind=behind)

        def score(M):
            if not (.35 * M["h"] < M["w"] < .85 * M["h"] and 3 < M["t"] < .24 * M["h"] and M["pitch"] > M["w"] + .3 * M["t"] and 0 <= M["slant"] < .28):
                return -9
            on, off = [], []
            for j, z in enumerate(d):
                for s, (p, one, two, _) in bars(M, j).items():
                    v = pick(D, p)
                    (on if s in SEG[z] else off).append(float(v.mean() - 1.0 * v.std()) if s in SEG[z] else float(v.max()))
                    off.append(float(pick(D, list(one) + list(two)).max()))
            return np.mean(on) + .7 * min(on) - np.mean(off) - .3 * max(off)
        for lean in (0, .06, .12, .18):                               # the box of a leaning digit is wider than the digit
            M = dict(L, slant=lean)
            M["w"] = L["w"] - lean * L["h"]
            s = score(M)
            size = dict(x0=6, y0=5, w=6, h=6, pitch=2, slant=.05, t=4)
            for _ in range(7):
                for key in size:
                    for e in (-1, -.5, .5, 1):
                        T = dict(M, **{key: M[key] + e * size[key]})
                        z = score(T)
                        if z > s:
                            M, s = T, z
                size = {a: b * .65 for a, b in size.items()}
            if best is None or s > best[0]:
                best = (s, M)
    if best is None or best[0] < .75:
        return None
    L = best[1]
    wide = []                                                         # how thick the bars really are: across their middle
    for c, z in enumerate(d):
        for s in SEG[z]:
            m = np.mean(bars(L, c)[s][0], 0)
            e = np.linspace(-.25 * L["h"], .25 * L["h"], 101)
            v = pick(D, [(m[0] + q, m[1]) if s in "bcef" else (m[0], m[1] + q) for q in e]) > .5
            a = b = 50
            while a > 0 and v[a - 1]:
                a -= 1
            while b < 100 and v[b + 1]:
                b += 1
            wide.append((b - a) * (e[1] - e[0]))
    real = float(np.clip(np.median(wide), L["t"], .24 * L["h"]))
    more = real - L["t"]
    L.update(x0=L["x0"] - more / 2, w=L["w"] + more, y0=L["y0"] - more / 2, h=L["h"] + more, t=real)
    j = n - behind                                                    # the point stands after this digit, low, in the gap
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    lean = L["slant"] * (L["y0"] + L["h"] - yy)
    left, right = L["x0"] + L["pitch"] * (j - 1) + L["w"] + lean, L["x0"] + L["pitch"] * j + lean
    near = (xx > left - .25 * real) & (xx < right + .25 * real) & (yy > L["y0"] + L["h"] - 1.6 * real) & (yy < L["y0"] + L["h"] + 1.0 * real)
    dark = np.where(near, cv2.blur(D, (int(.5 * real) | 1,) * 2), 0)
    y, x = np.unravel_index(int((dark - .5 * np.hypot(xx - (left + right) / 2, yy - (L["y0"] + L["h"] - real / 2)) / real * near).argmax()), dark.shape)
    if dark[y, x] < .6:
        return None
    L.update(dot=[int(x), int(y)], dot_r=float(L["t"]))
    return {a: (float(b) if isinstance(b, (np.floating, float)) else b) for a, b in L.items()}


def frames(path):
    v = cv2.VideoCapture(path)
    if not v.isOpened():
        raise ValueError("this film cannot be opened")
    fps, i, last = v.get(cv2.CAP_PROP_FPS) or 30.0, 0, -1.0
    if not 5 < fps < 500:
        fps = 30.0
    while True:
        ms = v.get(cv2.CAP_PROP_POS_MSEC)
        ok, f = v.read()
        if not ok:
            break
        t = ms / 1000 if ms / 1000 > last else last + 1 / fps          # some films do not know their own time
        last = t
        yield i, t, f
        i += 1
    v.release()


def learn(path, shows, out):
    if not (shows.count(".") == 1 and shows.replace(".", "").isdigit() and len(shows) >= 3 and "1" not in shows and "4" not in shows):
        raise SystemExit("--shows needs the number with its point, best 0.00. No 1 and no 4 in it: they hide a part of the digit.")
    find, S = finder(), []
    for i, t, f in frames(path):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        h = plane(marks(find, g), B.FRAME_CORNERS, B.FRAME_MARK, 4)
        if h is not None:
            S.append(straight(g, h))
        if len(S) >= 90:
            break
    if len(S) < 10:
        raise SystemExit("I do not see the four marks of the frame on the scale. Is it flat, whole and in the picture? (No printed frame at all? Then: python3 any_film.py FILM)")
    m = np.median(np.stack(S), 0).astype(np.uint8)
    for turned in (False, True):                                      # some displays have bright digits on dark
        L = fit(255 - m if turned else m, shows)
        if L is not None:
            break
    if L is None:
        raise SystemExit(f"I do not find the number {shows} in the window. Does the scale really show it? Is the window over the digits?")
    L["turned"], L["shows"], L["contrast"] = turned, shows, 0.0
    img = 255 - m if turned else m
    q = [float(np.median(pick(img, one)) + np.median(pick(img, two))) / 2 - float(np.median(pick(img, p))) for j, z in enumerate(shows.replace(".", "")) for s, (p, one, two, _) in bars(L, j).items() if s in SEG[z]]
    L["contrast"] = float(np.median(q))
    if L["x0"] - L["pitch"] + L["w"] * .5 < 0:
        raise SystemExit("There is no room left of the digits for a ten (10.00 kg). Move the frame a little to the left and film again.")
    good = sum(look(255 - s if turned else s, L)[0] == shows for s in S)
    if good < .9 * len(S):
        raise SystemExit(f"I found the digits, but I read {shows} in only {good} of {len(S)} pictures. More even light, no reflection, then film again.")
    L["rest"] = np.round(np.median([rest(255 - s if turned else s, L, L["contrast"]) for s in S], 0), 2).tolist()
    json.dump({k: v for k, v in L.items() if not k.startswith("_")}, open(out, "w"))
    c = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
    for j, z in enumerate(shows.replace(".", "")):
        for s, (p, one, two, _) in bars(L, j).items():
            for u, w in p:
                cv2.circle(c, (int(u), int(w)), 1, (0, 160, 0) if s in SEG[z] else (0, 0, 220), -1)
    cv2.circle(c, tuple(L["dot"]), 3, (0, 160, 0), -1)
    name = os.path.splitext(out)[0] + "_CHECK.png"
    cv2.imwrite(name, cv2.resize(c, None, fx=2, fy=2))
    return L, name


def load_scale(path):
    if not os.path.exists(path):
        raise SystemExit("No scale.json yet. First: python3 read_film.py --learn film.mov --shows 0.00")
    return json.load(open(path))


# ================================================================================ one film
def read(path, L):
    find, T, P, V, S, slips, keep = finder(), [], [], [], [], {}, {}
    ref = np.array(L["rest"], np.float32)
    signs = []
    last = None
    for i, t, f in frames(path):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        m = marks(find, g)
        for k in m:
            if B.SLIP0 < k <= B.SLIP0 + B.SLIPS:
                slips[k - B.SLIP0] = slips.get(k - B.SLIP0, 0) + 1
        hb, hf = plane(m, B.CORNERS, B.MARK, 3), plane(m, B.FRAME_CORNERS, B.FRAME_MARK, 3)
        pos = size = text = None
        if hf is not None:
            back = np.linalg.inv(hf)
            if hb is not None:                                        # the frame as it seems to lie on the sheet: it is nearer to the phone, so it looks bigger by "size"
                q = cv2.perspectiveTransform(np.array([[[0, 0], [B.FRAME[0], 0], [B.FRAME[0], B.FRAME[1]], [0, B.FRAME[1]]]], float), hb @ back)[0]
                size = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / (2 * B.FRAME[0])
                pos = q.mean(0)
            img = straight(g, hf)
            if L["turned"]:
                img = 255 - img
            text, _, C = look(img, L)
            if text is not None and i % 5 == 0:
                signs.append(rest(img, L, C))
        T.append(t), P.append(pos), S.append(size), V.append(text)
        if text is not None and (text != last or i % 15 == 0):         # one picture of every number is kept, small
            keep[i] = cv2.imencode(".jpg", cv2.resize(f, None, fx=960 / max(f.shape[:2]), fy=960 / max(f.shape[:2]), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes(), cv2.imencode(".jpg", img if not L["turned"] else 255 - img)[1].tobytes()
        last = text
    far = [other(np.mean(q, 0), ref) for q in np.array_split(np.array(signs), max(1, len(signs) // 8))] if signs else []      # eight pictures together, against the grain of a dark film
    return judge(T, P, S, V, slips, keep, far, L)


def judge(T, P, S, V, slips, keep, signs, L):
    """from the single pictures to one number, or to a reason why there is none"""
    n, why = len(T), []
    out = dict(slip=None, kg=None, way=None, sure=False, why=why, curve=[], picture=None)
    if n < 30:
        why.append("the film is too short")
        return out
    good = [k for k, c in slips.items() if c >= max(5, .1 * n)]
    if len(good) == 1:
        out["slip"] = good[0]
    else:
        why.append("I do not see the slip" if not good else "I see more than one slip")
    # ---- a number counts only when LEAST pictures in a row show it
    ok, i = [None] * n, 0
    while i < n:
        j = i
        while j < n and V[j] == V[i]:
            j += 1
        if V[i] is not None and j - i >= LEAST:
            ok[i:j] = [float(V[i])] * (j - i)
        i = j
    seen = np.array([p is not None for p in P])
    out["curve"] = [(t, None, k) for t, k in zip(T, ok)]
    if seen.mean() < .5:
        why.append("the marks on the sheet or on the frame are hidden or blurred (filmed without the board? then: python3 any_film.py FILM)")
        return out
    size = float(np.median([s for s in S if s]))
    if not .95 < size < 1.4:
        why.append("the sheet or the frame is not printed true to size")
    idx = np.flatnonzero(seen)
    xy = np.array([np.interp(np.arange(n), idx, [P[k][a] for k in idx]) for a in (0, 1)]).T / size
    num = [k for k in range(n) if ok[k] is not None]
    if not num:
        why.append("I cannot read the display")
        return out
    first = next((k for k in num if ok[k] >= START_KG), None)
    if first is None:
        why.append("I see no pull")
        return out
    before = [k for k in num if k < first]
    if not before or T[first] - T[before[0]] < .4 or max(ok[k] for k in before) >= START_KG:
        why.append("the film starts too late: it has to begin while the scale shows 0.00")
        return out
    if T[first] - T[before[-1]] > .7 or np.linalg.norm(xy[first] - xy[before[-1]]) > 6:
        why.append("I do not see where the pull begins: no number for a moment, so I cannot count the 5 cm")
    zero = xy[max(0, first - 5):first + 1].mean(0)
    way = np.linalg.norm(xy - zero, axis=1)
    way = np.array([np.median(way[max(0, k - 2):k + 3]) for k in range(n)])
    out["curve"] = [(t, round(float(w) / 10, 2) if k >= first else 0.0, v) for k, (t, w, v) in enumerate(zip(T, way, ok))]
    end = lambda mm: next((k for k in range(first, n) if way[k] >= mm), n)
    last = end(WAY_MM)
    top = lambda e: max([ok[k] for k in range(first, e) if ok[k] is not None])
    kg = top(last)
    at = [k for k in range(first, last) if ok[k] == kg]
    out.update(kg=kg, way=float(way[at[0]]) / 10)
    # ---- could it be something else?
    if abs(top(end(WAY_MM - 1.0)) - top(end(WAY_MM + 1.0))) > SAME:
        why.append("the number still changes a lot just at 5 cm")
    hole = [k for k in range(first, last) if not seen[k]]
    if len(hole) > .2 * (last - first):
        why.append("the marks are hidden for a part of the pull")
    k = first
    while k < last:
        if ok[k] is None:
            j = k
            while j < n and ok[j] is None:
                j += 1
            a, b = ok[k - 1] or 0.0, ok[j] if j < n else 0.0
            gone = (T[j] if j < n else T[-1]) - T[k - 1]
            if gone > (GAP if max(a, b) >= .6 * kg else GAP_LOW):
                why.append(f"no number for {gone:.1f} s at {T[k]:.1f} s, it could have been higher there")
                break
            k = j
        k += 1
    runs = []
    for k in range(first, n):
        if ok[k] is not None and (not runs or runs[-1][0] != ok[k]):
            runs.append([ok[k], 0])
        if ok[k] is not None:
            runs[-1][1] += 1
    r = next(i for i, q in enumerate(runs) if q[0] == kg)
    side = [runs[i][0] for i in (r - 1, r + 1) if 0 <= i < len(runs)]
    if side and kg - max(side) > max(1.0, .35 * kg) and runs[r][1] < 9:
        why.append("the highest number is a short jump, look if it is real")
    tail = [ok[k] for k in num if T[k] > T[-1] - 1.0]
    if not tail or min(tail) > .5 * kg:
        why.append("the number never falls again: hold function on, or the film stops too early")
    if signs and max(np.median(signs), signs[0]) > SIGNS:
        why.append("the signs beside the digits are other ones than in the learning film: lb, hold, battery? Or the frame has moved")
    if kg > 20:
        why.append("over 20 kg cannot be")
    pics = [k for k in keep if ok[k] == kg and first <= k < last]
    if pics:
        out["picture"], out["time"] = keep[pics[0]], T[pics[0]]
    else:
        why.append("I have no picture of the highest number")
    out["sure"] = not why
    return out


# ================================================================================ a whole folder
def curve_svg(c, r):
    c = [(t, w, k) for t, w, k in c]
    end, high = max(.1, c[-1][0]), max([k for _, _, k in c if k is not None] + [1]) * 1.1
    far = max([w for _, w, _ in c if w is not None] + [6])
    X, Y, Z = lambda t: 34 + 420 * t / end, lambda k: 130 - 115 * k / high, lambda w: 130 - 115 * w / far
    dots = "".join(f'<circle cx="{X(t):.1f}" cy="{Y(k):.1f}" r="1.6"/>' for t, _, k in c[::2] if k is not None)
    line = " ".join(f"{X(t):.1f},{Z(w):.1f}" for t, w, _ in c[::3] if w is not None)
    five = next((t for t, w, _ in c if w is not None and w >= 5), None)
    s = f'<svg viewBox="0 0 470 150" role="img" aria-label="kilos against time"><path d="M34 10V130H460" fill="none" stroke="#111"/><text x="2" y="16">{high / 1.1:.1f}</text><text x="2" y="132">0 kg</text><text x="425" y="147">{end:.0f} s</text><polyline points="{line}" fill="none" stroke="#999" stroke-width="2"/>{dots}'
    if five:
        s += f'<path d="M{X(five):.1f} 10V130" stroke="#111" stroke-dasharray="4 3"/><text x="{X(five) + 3:.1f}" y="20">5 cm</text>'
    if r["kg"]:
        s += f'<path d="M34 {Y(r["kg"]):.1f}H460" stroke="#9a3000" stroke-width="1"/>'
    return s + "</svg>"


def number(t):
    try:
        return float(str(t).replace(",", "."))
    except ValueError:
        return None


def table(fn):
    with open(fn, encoding="utf-8-sig") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items() if isinstance(v, str) or v is None} for r in csv.DictReader(l for l in f if l.strip() and not l.startswith("#"))]


def compare(R, fn):
    """the rule of ten: (allowed?, sentence, lines)"""
    eye = {os.path.basename(r.get("film", "")): number(r.get("kg", "")) for r in table(fn)}
    both = [(f, eye[os.path.basename(f)], r) for f, r in R if eye.get(os.path.basename(f)) is not None]
    sure = [(f, e, r) for f, e, r in both if r["sure"]]
    wrong = [f"{f}: by eye {e:.2f}, the program {r['kg']:.2f} kg" for f, e, r in sure if abs(e - r["kg"]) > SAME + 1e-6]
    lines = [f"{len(both)} films read by eye. The program was sure in {len(sure)}, and {len(wrong)} of these were more than {SAME} kg away."] + wrong
    if wrong:
        return False, "NOT ALLOWED. A sure number was wrong. All films are read by eye.", lines
    if len(both) < TEN:
        return False, f"NOT YET. {TEN} real films are needed, there are {len(both)}. By eye stays the rule.", lines
    if len(sure) < SURE_OF_TEN * len(both):
        return False, "NOT ALLOWED. The program was sure too seldom. By eye stays the rule.", lines
    return True, "ALLOWED. Still one look at every picture, and every tenth film by eye.", lines


def films(path):
    """(the films of this folder and of the folders in it, what was left out and why). A phone or a Mac puts other things beside them:
    ._IMG_0412.MOV is no film, "IMG_0412 2.MOV" is the same film copied twice, IMG_E0412.MOV is the one that was cut or changed on the phone"""
    all_, out, seen, keep = [], [], {}, []
    for d, sub, F in os.walk(path):
        sub[:] = sorted(x for x in sub if not x.startswith(".") and x != "curves")
        all_ += [os.path.relpath(os.path.join(d, f), path) for f in F if f.lower().endswith(FILMS) and not f.startswith(".")]
    low = {f.lower() for f in all_}
    for f in sorted(all_, key=lambda f: (os.path.dirname(f), len(os.path.basename(f)), f)):                    # the short name first: the copy has the longer one
        n, full = os.path.basename(f), os.path.join(path, f)
        first = os.path.join(os.path.dirname(f), re.sub(r"^IMG_E(?=\d)", "IMG_", n, flags=re.I))
        if first != f and first.lower() in low:
            out.append(f"{f}: changed on the phone. I read the film before the change, {os.path.basename(first)}")
            continue
        if not os.path.getsize(full):
            out.append(f"{f}: empty, it did not arrive. Copy it again")
            continue
        with open(full, "rb") as h:
            k = (os.path.getsize(full), hashlib.sha256(h.read(1 << 22)).hexdigest())
        if k in seen:
            out.append(f"{f}: the same film as {seen[k]}, read once")
            continue
        seen[k] = f
        keep.append(f)
    return sorted(keep), out


def folder(path, L, form=None, eye=None):
    names, left = films(path)
    for x in left:
        print("Left out: " + x + ".")
    if not names:
        raise SystemExit("There is no film in this folder.")
    rows, R, page = {r.get("slip", ""): r for r in table(form)} if form else {}, [], []
    os.makedirs(os.path.join(path, "curves"), exist_ok=True)
    for f in names:
        try:
            r = read(os.path.join(path, f), L)
        except ValueError as e:
            r = dict(slip=None, kg=None, way=None, sure=False, why=[str(e)], curve=[], picture=None)
        R.append((f, r))
        print(f"{f}: slip {r['slip'] or '?'}, " + (f"{r['kg']:.2f} kg" if r["sure"] else "READ IT YOURSELF: " + "; ".join(r["why"])), flush=True)
        with open(os.path.join(path, "curves", os.path.splitext(f)[0].replace(os.sep, "_") + ".csv"), "w", newline="") as h:
            w = csv.writer(h)
            w.writerow(["seconds", "cm", "kg"]), w.writerows([f"{t:.3f}", "" if c is None else c, "" if k is None else k] for t, c, k in r["curve"])
    twice = {r["slip"] for _, r in R if r["slip"] and sum(q["slip"] == r["slip"] for _, q in R) > 1}
    for f, r in R:
        if r["slip"] in twice:
            r["sure"] = False
            r["why"].append(f"slip {r['slip']} is in more than one film")
    allowed, sentence, lines = compare(R, eye) if eye else (False, "By eye stays the rule until 10 real films were compared (--compare).", [])
    name = os.path.join(path, "my_pulls.csv" if allowed else "NOT_YET_my_pulls.csv")
    with open(name, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(["soil", "round", "piece", "kg_first_5cm", "kg_60_to_120cm", "end", "note", "read", "slip", "film"])
        for f, r in R:
            q = rows.get(str(r["slip"]), {})
            s = r["sure"]
            w.writerow([q.get("soil", ""), q.get("round", ""), q.get("piece", ""), f"{r['kg']:.2f}" if s else "", "", q.get("end", "") if s else "", q.get("note", "") if s else ("READ IT YOURSELF: " + "; ".join(r["why"]) + (" | " + q["note"] if q.get("note") else "")), "by program" if s else "by eye", r["slip"] or "", f])
    E = html.escape
    for f, r in R:
        pic = "".join(f'<img alt="" src="data:image/jpeg;base64,{base64.b64encode(p).decode()}">' for p in (r["picture"][::-1] if r["picture"] else ()))
        head = f"{r['kg']:.2f} kg" if r["sure"] else "READ IT YOURSELF"
        page.append(f'<section class="{"ok" if r["sure"] else "no"}"><h2>Slip {r["slip"] or "?"}: {head}</h2><p>{E(f)}. ' + (f"At {r['time']:.1f} s, {r['way']:.1f} cm on the way." if r["sure"] else E("; ".join(r["why"])) + ".") + f"</p>{pic}{curve_svg(r['curve'], r) if r['curve'] else ''}</section>")
    sure = sum(r["sure"] for _, r in R)
    open(os.path.join(path, "CHECK.html"), "w", encoding="utf-8").write('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Check the numbers</title><style>body{font:17px/1.4 Arial,sans-serif;max-width:760px;margin:0 auto;padding:16px;color:#111}section{border-top:3px solid #111;padding:12px 0}img{max-width:100%;border:1px solid #999;display:block;margin:6px 0}.no h2{background:#111;color:#fff;padding:4px 10px}svg{width:100%;max-width:560px;font:11px Arial}p.big{font-size:20px;font-weight:700}</style>'
        + f'<h1>One look at every picture</h1><p class="big">{E(sentence)}</p><p>{E(" ".join(lines))}</p><p>{sure} of {len(R)} films have a number. Is it the same as in the picture under it? If one is wrong, all films are read by eye. Dots: kilos. Grey line: the way of the scale.</p>' + "".join(page) + "</html>")
    print(f"\n{sure} of {len(R)} have a number, {len(R) - sure} you read yourself.\n{sentence}\n" + "\n".join(lines) + f"\nOpen {os.path.join(path, 'CHECK.html')}. Table: {name}")
    return R, allowed


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder", nargs="?"), a.add_argument("--learn"), a.add_argument("--shows", default="0.00"), a.add_argument("--scale", default=os.path.join(H, "scale.json")), a.add_argument("--form"), a.add_argument("--compare")
    o = a.parse_args(argv)
    if o.learn:
        L, name = learn(o.learn, o.shows, o.scale)
        return print(f"Learned. Look at {name}: green points on the bars that are there, red points beside them. Not so? Film again.")
    if not o.folder:
        a.error("which folder?")
    folder(o.folder, load_scale(o.scale), o.form, o.compare)


if __name__ == "__main__":
    main()
