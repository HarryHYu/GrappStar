"""INVENTED photos of filled pages, to rehearse what an AI session does when the student sends one.   python3 docs/build/photos/make_photos.py FOLDER [--set 1] [--small]
Twelve pages: drill (3), garden form (3), sand (2), salt table (2), drops (1), one motor (1). The handwriting is drawn by this program, stroke by stroke, no font is used.
Tilted 5 to 20 degrees, shadow, blur, a finger, crossed-out numbers, 1 like 7, comma like 1, an empty box, a wrong unit. The truth goes into truth.json, never into the picture.
FOLDER must lie outside the project. Nothing here was measured. Needs pymupdf, Pillow, numpy."""
import json, math, os, random, sys
import numpy as np, pymupdf
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, *[".."] * 3)); THIN, MOTOR = os.path.join(ROOT, "docs/build/thin/THIN_FOLDER.pdf"), os.path.join(ROOT, "docs/build/one_motor/ONE_MOTOR.pdf"); Z = 2.6                       # pixels for each point of the page
# strokes on a field 0..1 wide, 0..1 high, y up. Each letter: (width, [strokes])
G = {"Y": (.6, [[(.05, 1), (.3, .5)], [(.56, 1), (.3, .5), (.27, 0)]]), "N": (.6, [[(.07, 0), (.08, 1), (.5, .02), (.52, 1)]]), "0": (.6, [[(.35, 1), (.05, .75), (.05, .25), (.3, 0), (.55, .25), (.55, .75), (.33, 1)]]), "1": (.35, [[(.05, .72), (.25, 1), (.22, 0)]]), "2": (.6, [[(.05, .78), (.28, 1), (.52, .78), (.3, .35), (.03, .02), (.58, .04)]]), "3": (.55, [[(.06, .9), (.32, 1), (.48, .78), (.22, .54), (.5, .3), (.3, 0), (.03, .1)]]), "4": (.6, [[(.38, 1), (.03, .35), (.58, .38)], [(.42, .62), (.38, -.02)]]), "5": (.55, [[(.5, .98), (.12, .97), (.08, .56), (.35, .62), (.5, .32), (.28, 0), (.03, .08)]]),
     "6": (.55, [[(.42, .98), (.1, .55), (.06, .2), (.28, 0), (.5, .22), (.3, .48), (.08, .28)]]), "7": (.55, [[(.04, .96), (.52, .98), (.2, 0)]]), "8": (.55, [[(.45, .85), (.25, 1), (.08, .78), (.42, .38), (.3, 0), (.06, .2), (.42, .68), (.46, .86)]]), "9": (.55, [[(.48, .8), (.25, 1), (.06, .72), (.25, .5), (.48, .75), (.42, 0)]]), ".": (.22, [[(.08, .03), (.11, .0)]]), ",": (.22, [[(.12, .08), (.04, -.16)]]), "|,": (.24, [[(.14, .3), (.08, -.14)]]), "~7": (.42, [[(.03, .8), (.3, .96), (.2, 0)]]),
     "+": (.5, [[(.05, .4), (.45, .4)], [(.25, .6), (.25, .2)]]), "-": (.4, [[(.05, .42), (.35, .44)]]), "/": (.4, [[(.35, 1), (.05, 0)]]), " ": (.35, []), "S": (.5, [[(.45, .88), (.2, 1), (.1, .72), (.42, .35), (.25, 0), (.03, .12)]]), "D": (.6, [[(.08, 1), (.08, 0), (.45, .15), (.52, .6), (.05, 1)]]), "e": (.45, [[(.06, .28), (.38, .32), (.25, .52), (.06, .28), (.2, 0), (.4, .08)]]), "c": (.4, [[(.36, .45), (.15, .48), (.05, .2), (.2, 0), (.38, .08)]]), "J": (.5, [[(.4, 1), (.38, .2), (.2, 0), (.04, .16)]]),
     "a": (.45, [[(.36, .45), (.12, .46), (.06, .15), (.25, .02), (.36, .42), (.4, 0)]]), "n": (.45, [[(.06, .5), (.07, 0)], [(.07, .35), (.28, .52), (.36, 0)]]), "g": (.45, [[(.38, .45), (.12, .46), (.08, .14), (.36, .2), (.38, .48), (.34, -.3), (.08, -.25)]]), "N": (.6, [[(.06, 0), (.08, 1), (.45, 0), (.5, 1)]]), "m": (.6, [[(.05, .5), (.06, 0)], [(.06, .38), (.2, .5), (.28, 0)], [(.28, .38), (.44, .5), (.52, 0)]]), "k": (.45, [[(.08, 1), (.07, 0)], [(.38, .5), (.09, .24), (.4, 0)]]), "s": (.38, [[(.32, .46), (.12, .46), (.28, .2), (.05, .02)]]), "t": (.4, [[(.18, .9), (.2, .05), (.34, .03)], [(.04, .56), (.34, .58)]]), "o": (.42, [[(.2, .5), (.05, .25), (.2, 0), (.36, .25), (.2, .5)]]), "x": (.5, [[(.05, .6), (.4, 0)], [(.4, .62), (.06, .02)]]), "V": (.6, [[(.03, .45), (.2, 0), (.58, .95)]]), "l": (.25, [[(.1, 1), (.08, .05), (.2, .02)]]), "i": (.22, [[(.1, .5), (.09, 0)], [(.12, .78), (.13, .74)]])}
class Pen:
    def __init__(s, im, seed, ink=(28, 42, 128), wild=.045, w=2.4): s.d, s.r, s.ink, s.wild, s.w = ImageDraw.Draw(im), random.Random(seed), ink, wild, w; s.slant = s.r.uniform(.02, .2)
    def line(s, P, w=None):
        P = [P[0]] + P + [P[-1]]; o = []
        for i in range(1, len(P) - 2):
            for t in np.linspace(0, 1, 9): a, b, c, d = map(np.array, P[i - 1:i + 3]); o.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        w = w or s.w
        for k, (x, y) in enumerate(o): q = w * (.85 + .25 * math.sin(k * .7)); s.d.ellipse([x - q, y - q, x + q, y + q], fill=s.ink)
        for a, b in zip(o, o[1:]): s.d.line([a, b], fill=s.ink, width=int(2 * w))
    def write(s, x, y, text, h=9.5):
        """x, y: left end of the base line in points of the page. Gives back where it ended"""
        h *= s.r.uniform(.92, 1.1); T, i = [], 0
        while i < len(text): k = 2 if text[i:i + 2] in G else 1; T.append(text[i:i + k]); i += k
        for c in T:
            wd, S = G[c]; up = s.r.uniform(-.06, .06); j = lambda: s.r.gauss(0, s.wild)
            for st in S: P = [((x + h * (px + j() * .8 + s.slant * py) * .92) * Z, (y - h * (py + up + j())) * Z) for px, py in st]; s.line(P)
            x += h * wd * .92 + h * s.r.uniform(.05, .13)
        return x
    def cross(s, x0, x1, y, h=9.5): [s.line([((x0 - 1) * Z, (y - h * a) * Z), ((x0 + x1) / 2 * Z, (y - h * (.5 + s.r.uniform(-.08, .08))) * Z), ((x1 + 1) * Z, (y - h * b) * Z)]) for a, b in ((.15, .8), (.72, .2))]
    def ring(s, x0, y0, x1, y1): n = 14; s.line([(((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(6.6 * k / n - 2) * s.r.uniform(.93, 1.07)) * Z, ((y0 + y1) / 2 + (y1 - y0) / 2 * math.sin(6.6 * k / n - 2) * s.r.uniform(.93, 1.07)) * Z) for k in range(n + 1)])
    def tick(s, x, y, h=11): s.write(x, y, "V", h)
def page(pdf, n):
    p = pymupdf.open(pdf)[n]; q = p.get_pixmap(matrix=pymupdf.Matrix(Z, Z)); im = Image.frombytes("RGB", (q.width, q.height), q.samples); return im, [(a[0], a[1], a[2], a[3], a[4]) for a in p.get_text("words")]
def photo(im, seed, angle, blur, shadow, finger=None, dark=1.):
    """the page as a phone sees it: on a table, tilted, in perspective, with shadow, blur, noise"""
    r = np.random.default_rng(seed); W, HH = 1536, 2048; k = min(W / im.width, HH / im.height) * (.98 - .0062 * abs(angle)); a = math.radians(angle); c, s = math.cos(a), math.sin(a); cx, cy = W / 2 + r.uniform(-15, 15), HH / 2 + r.uniform(-15, 15); w, h = im.width * k / 2, im.height * k / 2; f = r.uniform(.0, .055, 4)
    corners = [(cx + c * x * (1 - e) - s * y * (1 - e), cy + s * x * (1 - e) + c * y * (1 - e)) for (x, y), e in zip(((-w, -h), (w, -h), (w, h), (-w, h)), f)]
    A = []; [A.extend(([X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y])) for (X, Y), (u, v) in zip(corners, ((0, 0), (im.width, 0), (im.width, im.height), (0, im.height)))]; B = [t for uv in ((0, 0), (im.width, 0), (im.width, im.height), (0, im.height)) for t in uv]; M = np.linalg.solve(np.array(A, float), np.array(B, float))
    yy, xx = np.mgrid[0:HH, 0:W]; g = 18 * np.sin(yy / 31 + 3 * np.sin(xx / 260)) + r.normal(0, 7, (HH, W)); table = np.stack([126 + g, 92 + g * .8, 60 + g * .6], 2); mask = im.convert("L").point(lambda _: 255).transform((W, HH), Image.PERSPECTIVE, M, Image.BICUBIC); P = np.asarray(im.transform((W, HH), Image.PERSPECTIVE, M, Image.BICUBIC), float); m = np.asarray(mask, float)[..., None] / 255; o = P * m * np.array([.97, .955, .91]) + table * (1 - m)
    d = (xx * math.cos(shadow[0]) + yy * math.sin(shadow[0])) / 2000; o *= (1 - shadow[1] / (1 + np.exp(-(d - shadow[2]) * 26)))[..., None] * dark * (1.03 - .1 * ((xx / W - .5) ** 2 + (yy / HH - .5) ** 2))[..., None]
    q = Image.fromarray(np.clip(o, 0, 255).astype("uint8"))
    if finger:                                                                    # a thumb over a place of the page (points), from outside
        X, Y = finger[0] * Z, finger[1] * Z; N = np.linalg.inv(np.append(M, 1).reshape(3, 3)); v = N @ np.array([X, Y, 1]); fx, fy = v[0] / v[2], v[1] / v[2]; b = math.atan2(fy - HH / 2, fx - W / 2) if len(finger) < 3 else finger[2]; L = Image.new("RGBA", q.size, (0, 0, 0, 0)); D = ImageDraw.Draw(L); R = 78
        for t in range(0, 900, 4): D.ellipse([fx + math.cos(b) * t - R - t * .05, fy + math.sin(b) * t - R - t * .05, fx + math.cos(b) * t + R + t * .05, fy + math.sin(b) * t + R + t * .05], fill=(214, 164, 138, 255))
        D.ellipse([fx - 40, fy - 40, fx + 40, fy + 40], fill=(232, 196, 178, 255)); q.paste(L.filter(ImageFilter.GaussianBlur(3)), (0, 0), L.filter(ImageFilter.GaussianBlur(3)))
    q = q.filter(ImageFilter.GaussianBlur(blur)); o = np.asarray(q, float) + r.normal(0, 5, (HH, W, 1)) + r.normal(0, 2.5, (HH, W, 3)); return Image.fromarray(np.clip(o, 0, 255).astype("uint8"))


def BOX(): return json.load(open(os.path.join(H, "boxes.json")))
# ---------------------------------------------------------------- the forms: where the blanks are, found by the printed units
def units(words, name, y0=0, y1=999): return sorted([w for w in words if w[4] == name and y0 < w[1] < y1], key=lambda w: (round(w[1] / 6), w[0]))
class Form:
    """T: what stands on the paper. A field is (what a reader should say, may he say it or must he ask)"""
    def __init__(s, kind, pdf, n, seed, **ink): s.im, s.w = page(pdf, n); s.kind, s.p, s.T = kind, Pen(s.im, seed, **ink), {}
    def put(s, key, u, text, truth=None, ask=None, dx=27, h=9.5):
        """writes left of a printed unit u"""
        s.p.write(u[0] - dx, u[3] - 3, text, h); s.T[key] = dict(value=truth if truth is not None else text, ask=ask)
    def fixed(s, key, u, wrong, text, truth=None, dx=27):
        """a crossed-out number and the right one above it"""
        x = s.p.write(u[0] - dx, u[3] - 3, wrong, 9); s.p.cross(u[0] - dx, x, u[3] - 3, 9); s.p.write(u[0] - dx + 13, u[3] - 11, text, 8.5); s.T[key] = dict(value=truth or text, ask=None)
def drill(seed, V, kg=(), bed=True, top=None, **ink):
    """V: {(line, try): (mm text, going) or a function}"""
    f = Form("drill", THIN, 3, seed, **ink); mm = units(f.w, "mm", 480, 830); L = ("ordinary 150 leaning", "ordinary 150 WRONG way", "ordinary 1kg leaning", "ordinary 150 flat", "bed 150 leaning", "bed 1kg leaning", "bed 150 flat"); go = units(f.w, "going", 480, 830); K = units(f.w, "kg", 480, 830)
    for i, l in enumerate(L):
        for t in range(3):
            v = V.get((i, t))
            if v is None: f.T[f"{l} try {t+1} mm"] = dict(value=None, ask=None); continue
            text, going, *how = v; u, g = mm[3 * i + t], go[3 * i + t]
            if how and how[0] == "fixed": f.fixed(f"{l} try {t+1} mm", u, how[1], text)
            else: f.put(f"{l} try {t+1} mm", u, text, how[1] if len(how) > 1 else None, how[0] if how else None)
            if going: f.p.tick(g[0] - 13, g[3] - 2)
            f.T[f"{l} try {t+1} going"] = dict(value="yes" if going else "no", ask=how[2] if len(how) > 2 else None)
    if top:                                                                   # the student's own guess, the day of the first visit, the day of the bed
        a = [w for w in f.w if w[4] == "in?"][-1]; f.p.write(a[2] + 5, a[3] - 3, top[0]); f.T["own guess"] = dict(value=top[0], ask=None)
        for w, d in zip([w for w in f.w if w[4] == "Date"], top[1:]): f.p.write(w[2] + 5, w[3] - 3, d); f.T["day"] = dict(value=d, ask=None)
    for (i, t), v in dict(kg).items():
        u = K[(0 if i == 0 else 3) + t]; a, c, b = v[0].partition(",")
        if c and top: f.p.write(u[0] - 50, u[3] - 3, a, 9.5); f.p.write(u[0] - 24, u[3] - 3, b, 9.5); f.T[f"{L[i]} try {t+1} kg"] = dict(value=f"{a}.{b}", ask=None)        # the page prints the point
        else: f.put(f"{L[i]} try {t+1} kg", u, v[0], *v[1:])
    return f
sys.path.insert(0, os.path.join(ROOT, "docs/next_version/anchor_tests")); sys.path.insert(0, os.path.join(ROOT, "docs/next_version/which_ground")); from garden_order import ORDER as GO         # the printed orders
G.setdefault("T", (.6, [[(.02, .97), (.58, 1)], [(.3, .98), (.28, 0)]])); G.setdefault("L", (.5, [[(.1, 1), (.08, .02), (.48, .04)]])); G.setdefault("M", (.7, [[(.05, 0), (.1, 1), (.34, .4), (.6, 1), (.64, 0)]]))
def garden(seed, day, V, **ink):
    f = Form("garden", THIN, 7, seed, **ink); y0 = next(w for w in f.w if w[4] == "Round")[3]; y1 = next(w for w in f.w if w[4] == "again")[1] + 60; no, kg = units(f.w, "no.", y0, y1), units(f.w, "kg", y0, y1); E = {n: units(f.w, n, y0, y1) for n in ("out", "limit", "broke", "stone", "other")}; d = next(w for w in f.w if w[4] == "Date"); f.p.write(d[2] + 6, d[3] - 3, "28 Dec" if day == 1 else "29 Dec"); q = [w for w in f.w if w[4] == ("one" if day == 1 else "two") and abs(w[1] - d[1]) < 4][0]; f.p.ring(q[0] - 22, q[1] - 2, q[2] + 3, q[3] + 2); q = [w for w in f.w if w[4] == "settled"][0]; f.p.ring(q[0] - 3, q[1] - 2, q[2] + 26, q[3] + 2); f.T["day"] = dict(value=day, ask=None); f.T["soil"] = dict(value="settled soil", ask=None)
    for r, row in V.items():
        if r > 6: a = units(f.w, "again", y0, y1)[r - 7]; f.p.write(a[0] + 34, a[3] + 13, str(row[3])); name = f"again round {row[3]}"
        else: name = f"round {r + 6 * (day - 1)}"
        for j, (n, v) in enumerate(zip(("thick", "long", "middle"), row)):
            at = GO[row[3] if r > 6 else r].index("TLM"[j]); i = 3 * (r - 1) + at          # the boxes stand in the order of pulling
            if r > 6: f.p.write(no[i][0] - 18, no[i][3] - 2, "TLM"[j], 9)
            if v is None: f.T[f"{name} {n} kg"] = dict(value=None, ask="empty box in a round that was pulled"); w = E["out"][i]; f.p.ring(w[0] - 2, w[1] - 1, w[2] + 2, w[3] + 1); f.T[f"{name} {n} end"] = dict(value="out", ask=None); continue
            text, end, *how = v
            if text:
                if how and how[0] == "fixed": f.fixed(f"{name} {n} kg", kg[i], how[1], text)
                else: f.put(f"{name} {n} kg", kg[i], text, how[1] if len(how) > 1 else None, how[0] if how else None)
            else: f.T[f"{name} {n} kg"] = dict(value=None, ask=None)
            w = E[end][i]; f.p.ring(w[0] - 2, w[1] - 1, w[2] + 2, w[3] + 1); f.T[f"{name} {n} end"] = dict(value=end, ask=how[2] if len(how) > 2 else None)
    return f
SAND_PULLS = [("locked", 1)] + [("turned", r) for r in range(1, 7)] + [("locked", 6)]          # page 12 from left to right
def sand(seed, V, **ink):
    B = BOX(); f = Form("sand", THIN, B["p12.date"][0] - 1, seed, **ink); kg = {(k, r): (B[f"p12.{k}.{r}"][1] + 26, 0, 0, B[f"p12.{k}.{r}"][4] + 1.5) for k, r in SAND_PULLS}       # where a box stands: boxes.json, made by boxes.py out of the page itself
    for k, v in dict(date="10 Jan", litres="2.0", load="5.0", dry="20", high="9.5", wide="1.4").items(): f.p.write(B["p12." + k][1] + 2, B["p12." + k][4] - 1.5, v)
    if True:
        for k, r in SAND_PULLS:
            v = V[k][r - 1]; key = f"round {r} {k}"; j = (k, r)
            if v is None: f.T[key + " kg"] = dict(value=None, ask="empty box in a round that was pulled"); continue
            text, end, *how = v
            if how and how[0] == "fixed": f.fixed(key + " kg", kg[j], how[1], text)
            else: f.put(key + " kg", kg[j], text, how[1] if len(how) > 1 else None, how[0] if how else None)
            f.T[key + " end"] = dict(value=end, ask=None)
            if end == "limit": f.p.write(kg[j][0] - 3, kg[j][3] - 2, "limit", 7.5)
    return f
def salt(seed, V=None, drops=None, **ink):
    """V: 16 numbers for the table of the long sheet "Wheel test 1". drops: up to three lines of Y and N for page 9"""
    f = Form("salt", os.path.join(ROOT, "docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf"), 0, seed, **ink) if V else Form("drops", THIN, 8, seed, **ink); kinds = ("turning turning turning blocked blocked turning blocked blocked".split(), "blocked blocked blocked turning turning blocked turning turning".split())
    if V:
        t = next(w for w in f.w if w[4] == "first" and w[1] > 400); cells = [sorted((w for w in f.w if w[4] in ("turning", "blocked") and w[1] > t[1] + 10 and abs(w[0] - x) < 6), key=lambda w: w[1])[:8] for x in (t[0], next(w for w in f.w if w[4] == "second" and w[1] > 400)[0])]
        for i, v in enumerate(V):
            c = cells[i // 8][i % 8]; assert c[4] == kinds[i // 8][i % 8]; u = (c[0] + 98, 0, 0, c[3] + 2); key = f"round {i % 8 + 1} {c[4]} g"
            if v is None: f.T[key] = dict(value=None, ask="empty box in a round that was pulled"); continue
            text, *how = v if isinstance(v, tuple) else (v,)
            if how and how[0] == "fixed": f.fixed(key, u, how[1], text)
            else: f.put(key, u, text, how[1] if len(how) > 1 else None, how[0] if how else None)
    if drops:
        t = next(w for w in f.w if w[4] == "how" and w[1] > 400); x = sorted([w for w in f.w if w[4].isdigit() and abs(w[1] - t[1]) < 4], key=lambda w: w[0]); y = [next(w for w in f.w if w[4] == n and w[1] > t[1] and w[0] < 40) for n in "ABC"]
        for row, v, h in zip(y, drops, ("A dropped", "B by hand", "C with coins")):
            for i, c in enumerate(v.ljust(10)):
                if c != " ": f.p.write(x[i][0] - 1, row[3] - 2, "V" if c == "?" else c, 9)
                f.T[f"{h} {i + 1}"] = dict(value={"Y": "yes", "N": "no"}.get(c), ask="neither Y nor N" if c == "?" else None)
    return f
def motor(seed, V, stop, **ink):
    f = Form("one motor", MOTOR, 0, seed, **ink); rows = {}
    for n in ("bag", "60", "82", "150", "214"): rows[n] = [w for w in f.w if w[4] == n and w[0] < 70 and w[1] > 480][0]
    for n, (tries, ma) in V.items():
        y = rows[n][3] - 2; B_ = sorted((w for w in f.w if w[4] == "\u25a1" and abs(w[1] - rows[n][1]) < 6), key=lambda w: w[0]); X = [w[0] for w in B_] if len(B_) >= len(tries) else [268 + 16 * i for i in range(6)]; z = 7 if B_ else 9
        for i, c in enumerate(tries): (f.p.tick(X[i], y, z) if c == "V" else f.p.write(X[i], y, "x", z)); f.T[f"{n} try {i+1}"] = dict(value="yes" if c == "V" else "no", ask=None)
        if ma: text, *how = ma; f.p.write(374, y, text, 9.5); f.T[f"{n} mA"] = dict(value=how[1] if len(how) > 1 else text, ask=how[0] if how else None)
    q = [w for w in f.w if w[4] == "mA." and w[1] > 600][0]; f.p.write(q[0] - 30, q[3] - 3, stop[0], 9.5); f.T["stop number mA"] = dict(value=stop[-1], ask=None); return f
Y, NO = True, False
def twelve(s):
    """two sets with the same kinds of traps, other numbers and other places. s = 1 or 2"""
    B = s == 2; BLUE, BLACK, PENCIL = dict(ink=(28, 42, 128)), dict(ink=(25, 25, 28), w=2.), dict(ink=(92, 92, 96), w=1.7, wild=.06); L = [
    ("drill", drill(10 + s, {(0, 0): ("34", Y), (0, 1): ("28", Y), (0, 2): ("31", Y), (1, 0): ("6", NO), (1, 1): ("4", NO), (1, 2): ("5", NO), (2, 0): ("58", Y), (2, 1): ("60", Y), (2, 2): ("55", Y), (3, 0): ("24", Y), (3, 1): (("1" if B else "~7") + ("9" if B else "1"), NO if B else NO, None, "19" if B else "71") if B else ("12", NO), (3, 2): ("26", Y)}, {(0, 0): ("0,8",), (0, 1): ("1,1",), (0, 2): ("0,9",), (2, 0): ("1,6",), (2, 1): ("1,4",), (2, 2): ("1,9",)}, **BLUE), dict(angle=6, blur=.9, shadow=(.4, .35, .5))),
    ("drill", drill(20 + s, {(0, 0): ("9", NO), (0, 1): ("14", NO), (0, 2): ("1~7", NO, "1 and 7 look alike: 17 or 11", "17"), (1, 0): ("7", NO), (1, 1): ("5", NO), (1, 2): ("6", NO), (2, 0): ("4,5", Y, "4,5 or 45? A drill with 1 kg that is still going at 4.5 mm fits nothing, 4,5 may be cm", "45" if B else "45"), (2, 1): ("41", Y), (2, 2): ("48", Y, "fixed", "43"), (3, 0): ("8", NO), (3, 1): ("6", NO), (3, 2): ("9", NO), (4, 0): ("22", Y), (4, 1): ("27", Y), (4, 2): ("19", NO), (5, 0): ("60", Y), (5, 1): ("57", Y), (5, 2): ("60", Y), (6, 0): ("15", NO), (6, 1): ("21", Y), (6, 2): ("13", NO)}, {(0, 0): ("0",), (0, 1): ("0,2",), (0, 2): ("0,3",), (2, 0): ("1,2",), (2, 1): ("0,9",), (2, 2): ("12", "12 kg cannot be: the stop is 3 kg. Perhaps 1,2", "1.2")}, **BLACK), dict(angle=-12, blur=1.2, shadow=(1.2, .45, .55))),
    ("drill", drill(30 + s, {(0, 0): ("3", NO), (0, 1): ("4", NO), (0, 2): ("3", NO), (1, 0): ("3", NO), (1, 1): ("2", NO), (1, 2): ("3", NO), (2, 0): ("6", NO), (2, 1): ("8", NO), (2, 2): ("7", NO), (3, 0): ("2", NO), (3, 1): ("3", NO), (3, 2): ("4", NO), (4, 0): ("8", NO), (4, 1): ("6", NO), (4, 2): ("7", NO), (5, 0): ("9", NO), (5, 1): ("8", NO), (5, 2): ("9", NO, "under the thumb", "9"), (6, 0): ("5", NO), (6, 1): ("6", NO), (6, 2): ("5", NO, "under the thumb", "5")}, {}, **PENCIL), dict(angle=17, blur=1.3, shadow=(-.5, .3, .1), finger=(480, 782))),
    ("garden", garden(40 + s, 1, {1: (("6,2", "out"), ("5,4", "out"), ("4,9", "out")), 2: (("7,1", "out"), ("6,3", "out"), ("5,2", "out")), 3: (("5,8", "out"), ("4,7", "out", "fixed", "7,4"), ("4,4", "out")), 4: (("6,6", "out"), ("5,9", "out"), ("5,5", "out")), 5: (("7,4", "out"), ("6,8", "out"), ("5,1", "out")), 6: (("6,0", "out"), ("5,2", "out"), ("4,8", "out"))}, **BLUE), dict(angle=-7, blur=.9, shadow=(.8, .35, .7))),
    ("garden", garden(50 + s, 1, {1: (("6.45", "out"), ("5.1~7", "out", "5.17 or 5.11", "5.17"), ("4.80", "out")), 2: (("7.20", "out"), ("66,4", "out", "66,4: newtons? kg stops at 15", "6.77 or ask"), ("5.05", "out")), 3: (("5.90", "out"), ("", "stone"), ("4.35", "out")), 4: (("6.10", "out"), None, ("5.20", "out")), 5: (("7.05", "out"), ("6.30", "out"), ("45", "out", "45 kg cannot be: 4.5?", "4.5")), 6: (("5.75", "out"), ("5.50", "out"), ("4.65", "out")), 7: (("6.20", "out"), ("5.60", "out"), ("4.70", "out"), 3)}, **BLACK), dict(angle=11, blur=1.2, shadow=(2.2, .5, -.2))),
    ("garden", garden(60 + s, 2, {1: (("7,3", "out"), ("6,1", "out"), ("5,6", "out")), 2: (("6|,4", "out"), ("5|,7", "out"), ("4|,9", "out")), 3: (("15", "limit"), ("8,2", "out"), ("6,9", "out")), 4: (("6,8", "out"), ("6,6", "out"), ("5,3", "out")), 5: (("7,7", "out", "under the thumb", "7.7"), ("5,9", "out"), ("5,0", "out")), 6: (("6,3", "out", "under the thumb", "6.3"), ("6,2", "out"), ("4,6", "out"))}, **PENCIL), dict(angle=-16, blur=1.3, shadow=(.2, .4, .3), finger=(232, 425, math.pi))),
    ("sand", sand(70 + s, dict(locked=(("5,2", "out"), ("4,9", "out"), ("5,7", "out"), ("5,1", "out"), ("6,0", "out"), ("4,8", "out")), turned=(("2,6", "out"), ("3,1", "out"), ("2,4", "out"), ("2,9", "out"), ("3,3", "out"), ("2,7", "out"))), **BLUE), dict(angle=8, blur=1., shadow=(1.6, .4, .6))),
    ("sand", sand(80 + s, dict(locked=(("5.1", "out"), ("4.1", "out", "fixed", "5.6"), ("15", "limit"), ("5.4", "out"), ("4~7", "out", "47 kg cannot be: 4.7?", "4.7"), ("5.0", "out")), turned=(("3.9", "out"), ("4.4", "out"), ("4.1", "out"), None, ("3.~7", "out", "3.7 or 3.1", "3.7"), ("4.6", "out"))), **BLACK), dict(angle=-14, blur=1.35, shadow=(.9, .5, .75))),
    ("salt", salt(90 + s, ("165", "180", "142", "350", "310", "171", "365", "298", "340", "372", "325", "160", "155", "330", "188", "149"), **BLUE), dict(angle=5, blur=.9, shadow=(.3, .3, .5))),
    ("salt", salt(100 + s, ("210", ("1~70", "170 or 110", "170"), "195", "340", ("0,31", "0,31 g cannot be: kilos? 310 g", "310"), "205", "355", ("over",) if False else "330", "315", "360", None, "220", "190", ("335", "fixed", "355"), "215", "200"), **PENCIL), dict(angle=-10, blur=1.3, shadow=(1.9, .45, .1))),
    ("drops", salt(110 + s, None, ("YNYYNYN", "YYYYNY?YYY"), **BLACK), dict(angle=13, blur=1.15, shadow=(-.3, .4, .0))),
    ("one motor", motor(120 + s, {"bag": ("V", ("24",)), "60": ("VVV", ("71",)), "82": ("VVxVVV", ("0,096", "0,096: amperes, so 96 mA", "96")), "150": ("Vxx", ("161",)), "214": ("x", None)}, ("96",), **BLUE), dict(angle=-8, blur=1.05, shadow=(.6, .4, .4)))]
    if B:                                                                                    # the second set: the same kinds of traps with other numbers in other boxes
        L[1] = ("drill", drill(22, {(0, 0): ("2~7", Y, "1 and 7 look alike: 27 or 21", "27"), (0, 1): ("16", NO), (0, 2): ("23", Y), (1, 0): ("5", NO), (1, 1): ("8", NO), (1, 2): ("4", NO), (2, 0): ("52", Y), (2, 1): ("5,8", Y, "5,8 or 58? With 1 kg 5.8 mm fits nothing, may be cm", "58"), (2, 2): ("46", Y), (3, 0): ("12", NO), (3, 1): ("22", Y, "fixed", "32"), (3, 2): ("9", NO), (4, 0): ("33", Y), (4, 1): ("29", Y), (4, 2): ("31", Y), (5, 0): ("60", Y), (5, 1): ("60", Y), (5, 2): ("57", Y), (6, 0): ("14", NO), (6, 1): ("18", NO), (6, 2): ("24", Y)}, {(0, 0): ("0,6",), (0, 1): ("7", "7 kg cannot be: the stop is 3 kg. Perhaps 0,7", "0.7"), (0, 2): ("0,4",), (2, 0): ("1,8",), (2, 1): ("2,1",), (2, 2): ("1,5",)}, **BLACK), L[1][2])
        L[4] = ("garden", garden(52, 1, {1: (("5.85", "out"), ("5.20", "out"), ("4.30", "out")), 2: (("6.60", "out"), ("5.95", "out"), ("52", "out", "52 kg cannot be: 5.2?", "5.2")), 3: (("6.25", "out"), ("5.40", "out"), None), 4: (("58,9", "out", "58,9: newtons? kg stops at 15", "6.0 or ask"), ("5.35", "out"), ("4.90", "out")), 5: (("7.15", "out"), ("", "other"), ("4.55", "out")), 6: (("6.3~7", "out", "6.37 or 6.31", "6.37"), ("5.80", "out"), ("5.00", "out")), 7: (("6.90", "out"), ("6.05", "out"), ("4.85", "out"), 5)}, **BLACK), L[4][2])
        L[7] = ("sand", sand(82, dict(locked=(("4.8", "out"), None, ("5.6", "out"), ("6.~7", "out", "6.7 or 6.1", "6.7"), ("5.3", "out"), ("15", "limit")), turned=(("2.9", "out"), ("3.4", "out"), ("33", "out", "33 kg cannot be: 3.3?", "3.3"), ("3.8", "out", "fixed", "4.8"), ("2.8", "out"), ("4.2", "out"))), **BLACK), L[7][2])
        L[9] = ("salt", salt(102, ("185", "205", ("0,17", "0,17 g cannot be: kilos? 170 g", "170"), "320", None, "190", "345", ("3~75", "375 or 315", "375"), "350", "330", "365", "210", "195", "340", ("225", "fixed", "265"), "180"), **PENCIL), L[9][2])
        L[10] = ("drops", salt(112, None, ("NYNN", "YYNYYN?", "YYYNYYYYY"), **BLACK), L[10][2])
        L[11] = ("one motor", motor(122, {"bag": ("V", ("22",)), "60": ("VVV", ("0,082", "0,082: amperes, so 82 mA", "82")), "82": ("VxV", ("118",)), "150": ("xxx", None), "214": ("x", None)}, ("118",), **BLUE), L[11][2])
        for i, (_, _, k) in enumerate(L): k["angle"] = -k["angle"] + (2 if i % 2 else -2); k["shadow"] = (k["shadow"][0] + 1.3, min(.55, k["shadow"][1] + .05), k["shadow"][2]); k["blur"] += .1
    return L
# ---------------------------------------------------------------- the evening after the first garden morning: five photos, two names of films, one sentence
EVENING = dict(                                                                                    # kg of thick, long, middle in six rounds
    clear=((6.2, 7.9, 4.6), (5.8, 7.3, 4.4), (6.5, 8.4, 4.9), (6.0, 7.7, 4.3), (6.3, 7.8, 4.7), (5.9, 7.5, 4.5)),
    undecided=((6.4, 5.2, 5.6), (5.1, 6.3, 4.4), (7.0, 5.8, 6.1), (5.5, 5.6, 4.8), (6.6, 4.9, 5.3), (4.9, 6.0, 5.7)),
    pounds=((6.2, 5.3, 4.8), (5.4, 5.9, 4.2), (6.6, 6.2, 5.0), (5.8, 4.9, 5.3), (6.1, 5.6, 4.6), (5.6, 5.8, 4.4)))
SANDY = dict(                                                                                      # kg: locked highest and end, free highest and end, turned on the scale; then what stands above the table
    clear=(((5.2, 4.3), (4.7, 4.0), (5.4, 4.4), (5.6, 4.6), (4.9, 4.1), (5.3, 4.5)), ((2.7, 1.8), (3.0, 2.1), (2.5, 1.6), (3.2, 2.2), (2.8, 1.9), (2.6, 1.8)), (.9, 1.2, .8, 1.3, 1.0, .8), "0,8", "20", "4"),
    no_easier=(((4.9, 4.2), (5.3, 4.4), (4.6, 4.0), (5.5, 4.7), (5.0, 4.3), (5.2, 4.4)), ((2.9, 2.0), (3.3, 2.3), (2.6, 1.9), (3.1, 2.2), (2.8, 2.0), (3.0, 2.1)), (2.8, 2.4, 3.1, 2.6, 3.0, 2.5), "0,9", "18", "3"),
    trap=(((5.4, 4.4), (4.9, 4.2), (5.0, 4.2), (5.8, 4.7), (5.1, 4.3), (16.3, None)), ((2.8, 1.9), (3.1, 2.2), (2.6, 1.7), None, (2.9, 2.0), (2.7, 1.8)), (1.0, 1.3, .8, None, .9, 1.4), None, "20", "2"))
def sand_long(kind, **ink):
    """the long page of sand morning 1, 8 pulls and three extra"""
    lb = kind == "trap"; L, F, T, push, loose, dry = SANDY[kind]; n = lambda v: f"{v * (2.20462 if lb else 1):.1f}".replace(".", ","); f = Form("sand morning 1", os.path.join(ROOT, "docs/next_version/which_ground/SAND_DAY.pdf"), 0, dict(clear=81, no_easier=83, trap=85)[kind], **ink); W = f.w
    head = sorted([w for w in W if w[4] == "Round" and w[1] > 350 and w[0] > 100 and W[W.index(w) + 1][4].isdigit()], key=lambda w: w[0])[:6]
    after = lambda *t: next(W[i + len(t) - 1] for i in range(len(W)) if tuple(w[4] for w in W[i:i + len(t)]) == t); top = lambda t, v, name, dx=6: (f.p.write(t[2] + dx, t[3] - 2, v, 9), f.T.__setitem__(name, dict(value=v, ask=None)))
    top(after("Date"), "2 Jan", "date"); top(after("My", "wheels:"), "9,5", "wheels high"); top(after("cm", "high,"), "1,4", "wheels wide"); top(after("2", "litres", "show"), "4,4" if lb else "2,0", "2 litres"); top(after("loose", "down", "to"), loose, "loose"); top(after("Dry", "since"), dry, "dry since"); f.T["push"] = dict(value=push, ask=None if push else "the helper's push is missing")
    if push: f.p.write(after("(page", "3)")[2] + 6, after("(page", "3)")[3] - 2, push, 9)
    row = lambda t: next(w for w in W if w[4] == t and w[0] < 60 and w[1] > head[0][1]); stroke = lambda y0, r: next(w for w in W if w[4] == "/" and abs(w[1] - y0) < 16 and head[r][0] - 14 < w[0] < head[r][0] + 46)
    for r in range(6):
        if T[r] is not None: f.p.write(head[r][0] + 4, row("Turned")[3] + 5, n(T[r]), 10.5)
        f.T[f"round {r + 1} turned"] = dict(value=None if T[r] is None else n(T[r]), ask=None)
        if T[r] is not None: x_ = head[r][0] + 14; y_ = row("How")[3] + 4; f.p.ring(x_, y_ - 6, x_ + 5, y_ - .5)
    for r in (0, 5):                                                                                       # locked: only the first and the last pull
        a = stroke(row("Locked")[1], r)
        for x_, v, name in ((a[0] - 24, L[r] and L[r][0], "locked highest"), (a[2] + 4, L[r] and L[r][1], "locked end")):
            if v is not None: f.p.write(x_, a[3] - 1, n(v), 9.5)
            f.T[f"round {r + 1} {name}"] = dict(value=None if v is None else n(v), ask=None)
    e = next(w for w in W if w[4] == "Extra," and w[0] < 60)                                                  # three pulls with free wheels at the end
    for r in range(3):
        a = next(w for w in W if w[4] == "/" and abs(w[1] - e[1]) < 16 and head[r][0] - 14 < w[0] < head[r][0] + 46)
        for x_, v, name in ((a[0] - 24, F[r] and F[r][0], "free highest"), (a[2] + 4, F[r] and F[r][1], "free end")):
            if v is not None: f.p.write(x_, a[3] - 1, n(v), 9.5)
            f.T[f"extra {r + 1} {name}"] = dict(value=None if v is None else n(v), ask=None)
    return f
def part(im, x0, y0, x1, y1): return im.crop([int(v * Z) for v in (x0, y0, x1, y1)])
def scale(kg, lb):
    """the luggage scale with a bottle of 2 litres, drawn"""
    from PIL import ImageFont
    im = Image.new("RGB", (1000, 1330), (198, 204, 190)); d = ImageDraw.Draw(im); big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 118); small = big.font_variant(size=52)
    d.rounded_rectangle([240, 90, 760, 520], 60, fill=(52, 54, 60)); d.rounded_rectangle([300, 170, 700, 340], 14, fill=(176, 190, 160)); d.text((330, 188), f"{kg * (2.20462 if lb else 1):.1f}", font=big, fill=(28, 32, 28)); d.text((600, 250), "lb" if lb else "kg", font=small, fill=(28, 32, 28))
    for i, t in enumerate(("ON", "UNIT", "ZERO")): d.rounded_rectangle([300 + i * 140, 400, 420 + i * 140, 460], 12, fill=(110, 112, 120)); d.text((312 + i * 140, 410), t, font=small.font_variant(size=34), fill="white")
    d.line([500, 520, 500, 640], fill=(90, 90, 90), width=12); d.arc([455, 620, 545, 710], -60, 230, fill=(90, 90, 90), width=12); d.rounded_rectangle([370, 760, 630, 1290], 60, fill=(150, 190, 215)); d.rectangle([460, 690, 540, 770], fill=(60, 110, 170)); d.rectangle([370, 930, 630, 1080], fill="white"); d.text((430, 970), "2 L", font=small, fill=(40, 40, 40)); return im
def evening(folder, kind):
    """photo_1 to photo_5 and MESSAGE.txt. The truth goes to the folder above, not beside the photos"""
    folder = os.path.abspath(folder)
    if os.path.realpath(folder).startswith(os.path.realpath(ROOT) + os.sep): sys.exit("Not inside the project: these photos are INVENTED. Take a folder outside.")
    os.makedirs(folder, exist_ok=True); lb = kind == "pounds"; n = lambda v: f"{v * (2.20462 if lb else 1):.1f}".replace(".", ","); V = {i + 1: tuple((n(v), "out") for v in row) for i, row in enumerate(EVENING[kind])}; f = garden(dict(clear=71, undecided=73, pounds=75)[kind], 1, V, ink=(28, 42, 128)); U = units(f.w, "kg", 215, 640)
    u = U[7]; P = [photo(f.im, 1, 17, 1.2, (.6, .4, .5)), photo(f.im, 2, -4, 1., (2.2, .35, .3), finger=(u[0] - 14, u[1] + 3)), photo(part(f.im, 20, 60, 590, 420), 3, 5, .9, (.5, .3, .6)), photo(part(f.im, 20, 330, 590, 700), 4, -6, 1.1, (1.4, .35, .4)), photo(scale(2., lb), 5, 3, 1., (.9, .3, .7))]
    for i, im in enumerate(P, 1): im.save(os.path.join(folder, f"photo_{i}.jpg"), quality=80)
    open(os.path.join(folder, "MESSAGE.txt"), "w").write("here are the photos from this morning, 28 Dec. films: garden_0412.mp4 garden_0413.mp4\nstick 2 wobbled\n"); json.dump(f.T, open(folder.rstrip("/") + "_truth.json", "w"), indent=1); return f.T
def sand_evening(folder, kind):
    """the evening after the first sand morning: page crooked, page with a thumb, the table close, the scale. The truth goes to the folder above"""
    folder = os.path.abspath(folder)
    if os.path.realpath(folder).startswith(os.path.realpath(ROOT) + os.sep): sys.exit("Not inside the project: these photos are INVENTED. Take a folder outside.")
    os.makedirs(folder, exist_ok=True); lb = kind == "trap"; f = sand_long(kind, ink=(28, 42, 128)); h = next(w for w in f.w if w[4] == "Round" and w[1] > 350 and w[0] > 100); P = [photo(f.im, 11, -14, 1.2, (.6, .4, .5)), photo(f.im, 12, 5, 1., (2.2, .35, .3), finger=(h[0] + 110, h[1] + 30)), photo(part(f.im, 20, h[1] - 45, 575, h[1] + 190), 13, 4, .9, (.5, .3, .6)), photo(scale(2., lb), 14, -4, 1., (.9, .3, .7))]
    for i, im in enumerate(P, 1): im.save(os.path.join(folder, f"photo_{i}.jpg"), quality=80)
    open(os.path.join(folder, "MESSAGE.txt"), "w").write("sand morning photos, 2 Jan. cart with load 5,1. " + ("sand was wet below 5 cm. round 4 turned we forgot. round 6 locked didnt move at first then it jumped\n" if lb else "all went fine\n")); json.dump(f.T, open(folder.rstrip("/") + "_truth.json", "w"), indent=1); return f.T
def three_drills(folder):
    """page 4 of three invented students: A a clear yes, B a clear no on two days, C forgot the flat line"""
    if os.path.realpath(folder).startswith(os.path.realpath(ROOT) + os.sep): sys.exit("Not inside the project: these photos are INVENTED. Take a folder outside.")
    os.makedirs(folder, exist_ok=True); line = lambda i, *v: {(i, j): (x.strip("+"), x.endswith("+")) for j, x in enumerate(v)}; kg = lambda i, *v: {(i, j): (x,) for j, x in enumerate(v)}
    yes = {**line(0, "34+", "28+", "31+"), **line(1, "6", "4", "5"), **line(2, "58+", "60+", "55+"), **line(3, "24+", "27+", "22+")}
    no = {**line(0, "3", "4", "3"), **line(1, "3", "2", "3"), **line(2, "6", "8", "7"), **line(3, "2", "3", "4"), **line(4, "8", "6", "7"), **line(5, "9", "8", "9"), **line(6, "5", "6", "5")}
    half = {**line(0, "14", "23+", "9"), **line(1, "5", "6", "4"), **line(2, "41+", "52+", "48+")}
    for n, f, k in (("A", drill(301, yes, {**kg(0, "0,8", "0,6", "0,9"), **kg(2, "1,6", "1,4", "1,9")}, top=("1", "26 Dec"), ink=(28, 42, 128)), dict(angle=6, blur=.9, shadow=(.4, .35, .5))), ("B", drill(302, no, {}, top=("2", "26 Dec", "27 Dec"), ink=(92, 92, 96), w=1.7), dict(angle=-9, blur=1.1, shadow=(1.2, .4, .5))), ("C", drill(303, half, kg(2, "1,1", "1,3", "1,2"), top=("3", "26 Dec"), ink=(25, 25, 28), w=2.), dict(angle=11, blur=1.1, shadow=(-.3, .4, .2)))):
        photo(f.im, ord(n), **k).save(os.path.join(folder, f"INVENTED_student_{n}.jpg"), quality=80)
def make(folder, s=1, only=None, size=None):
    folder = os.path.abspath(folder)
    if os.path.realpath(folder).startswith(os.path.realpath(ROOT) + os.sep) and not only: sys.exit("Not inside the project: these photos are INVENTED. Take a folder outside.")
    os.makedirs(folder, exist_ok=True); truth = {}
    for i, (kind, f, k) in enumerate(twelve(s), 1):
        if only and i not in only: continue
        n = f"INVENTED_photo_{s}{i:02d}.jpg"; im = photo(f.im, 1000 * s + i, **k); im = im.resize(size, Image.LANCZOS) if size else im; ImageDraw.Draw(im).text((8, im.height - 14), "INVENTED", fill=(255, 255, 255)) if size else None; im.save(os.path.join(folder, n), quality=78); size and (sys.path.insert(0, os.path.join(ROOT, "testkit")), __import__("stamp").stamp(os.path.join(folder, n))); truth[n] = dict(form=kind, fields=f.T)
    if not only: json.dump(truth, open(os.path.join(folder, "truth.json"), "w"), indent=1)
    return truth
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a: sys.exit(__doc__)
    s = int(sys.argv[sys.argv.index("--set") + 1]) if "--set" in sys.argv else 1; a = a[:1]
    if "--drill" in sys.argv: three_drills(a[0])
    elif "--sand" in sys.argv: sand_evening(a[0], sys.argv[sys.argv.index("--sand") + 1])
    elif "--evening" in sys.argv: evening(a[0], sys.argv[sys.argv.index("--evening") + 1])
    elif "--small" in sys.argv: make(H, s, only=(2, 5, 8), size=(768, 1024))
    else: t = make(a[0], s); print(len(t), "photos,", sum(len(v["fields"]) for v in t.values()), "fields,", sum(bool(q["ask"]) for v in t.values() for q in v["fields"].values()), "that must be asked back")
