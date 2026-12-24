"""INVENTED photos of pages 4, 6, 8, 9, 11 and 12 of the thin folder, filled in by several invented hands: real handwriting fonts, shaken letter by letter, and drawn strokes.
    python3 docs/build/photos/make_hands.py FOLDER --fonts FONTFOLDER [--seed 1]
FONTFOLDER: Breip, Delphine, SteveHand, dkg, Rufscript010, BecauseWeOrganize-Regular (Debian: fonts-breip fonts-sjfonts fonts-dkg-handwriting fonts-rufscript fonts-bwht). They are not in this project.
Two photos of each page. Pencil or pen, crossed-out numbers, commas, 1 like 7, 5 like 6, one number over another, empty boxes. Then the photo: tilt, a hand's shadow, folds, a wet spot, blur, a small file.
The truth goes to truth.json one folder higher, never beside the pictures. FOLDER must lie outside the project: nothing here was measured."""
import glob, json, math, os, random, sys
import numpy as np, pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "../../..")); THIN = os.path.join(ROOT, "docs/build/thin/THIN_FOLDER.pdf"); Z = 3.2
PENCIL, BLUE, BLACK = (108, 108, 112), (34, 52, 138), (30, 30, 34)
HANDS = dict(breip=("Breip.ttf", 1.25), delphine=("Delphine.ttf", 1.45), steve=("SteveHand.ttf", 1.0), dkg=("dkg.ttf", 1.0), ruf=("Rufscript010.ttf", 1.2), organ=("BecauseWeOrganize-Regular.otf", 1.15))
ODD = {"1": [(.02, .68), (.34, 1), (.24, 0)], "7": [(.0, .84), (.4, 1), (.22, 0)], "5": [(.46, .97), (.16, .9), (.08, .42), (.36, .55), (.44, .2), (.2, 0), (.05, .17), (.1, .36)], "6": [(.42, .95), (.14, .72), (.05, .25), (.24, 0), (.44, .2), (.3, .46), (.12, .36)]}          # a quick 1 with a long flag, a 7 with a short one, a 5 that closes, a 6 with a straight neck


class Hand:
    def __init__(s, im, name, ink, fonts, seed): s.im, s.ink, s.r = im, ink, random.Random(seed); f, s.k = HANDS[name]; s.file = next(iter(glob.glob(os.path.join(fonts, f)))); s.F = {}
    def glyph(s, c, h):
        px = int(h * Z * s.k * 1.25); f = s.F.setdefault(px, ImageFont.truetype(s.file, px)); q = Image.new("L", (px * 3, px * 3), 0); ImageDraw.Draw(q).text((px, px * 2), c, 255, font=f, anchor="ls"); w = f.getlength(c)
        r = s.r; a, b = r.uniform(-.1, .1), r.uniform(-.07, .07); k = 1 / r.uniform(.9, 1.1); cx, cy = px * 1.3, px * 1.7          # slant, turn and size of this one letter
        return q.transform(q.size, Image.AFFINE, (k, a, cx - k * cx - a * cy, b, k, cy - b * cx - k * cy), Image.BICUBIC), px, w
    def ink_on(s, mask, x, y, hard=1.):
        n = np.asarray(mask, float) / 255 * hard
        if s.ink == PENCIL: n = n * (.72 + .28 * np.random.default_rng(s.r.randrange(9**9)).random(n.shape))          # the grain of the paper
        s.im.paste(Image.new("RGB", mask.size, s.ink), (int(x), int(y)), Image.fromarray((np.clip(n, 0, 1) * 255).astype("uint8")))
    def strokes(s, P, x, y, h, w=1.):
        o = [(x + p * h * Z, y - q * h * Z) for p, q in P]; o = [(a + s.r.gauss(0, .35), b + s.r.gauss(0, .35)) for a, b in o]; m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).line(o, fill=255, width=max(2, int(w * Z)), joint="curve"); s.ink_on(m.filter(ImageFilter.GaussianBlur(.6)), 0, 0)
    def write(s, x, y, text, h=9., odd=False):
        """x, y in points of the page: left end of the base line. odd: the digits of ODD are the doubtful kind"""
        X = x * Z
        for c in text:
            Y = (y + s.r.uniform(-.5, .5)) * Z
            if odd and c in ODD: s.strokes(ODD[c], X, Y, h * .82, .75); X += h * Z * .56; continue
            if c == " ": X += h * Z * .3; continue
            g, px, w = s.glyph(c, h); s.ink_on(g, X - px, Y - 2 * px); X += w * s.r.uniform(.97, 1.1)
        return X / Z
    def cross(s, x0, x1, y, h=9.): s.strokes([(0, .2), ((x1 - x0) / h / 2, .5), ((x1 - x0) / h + .1, .62)], (x0 - 1) * Z, y * Z, h); s.strokes([(0, .55), ((x1 - x0) / h + .05, .3)], (x0 - 1) * Z, y * Z, h)
    def ring(s, x0, y0, x1, y1): s.strokes([(((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(6.7 * k / 18 - 2) * s.r.uniform(.96, 1.05)) / 9, -((y0 + y1) / 2 + (y1 - y0) / 2 * math.sin(6.7 * k / 18 - 2) * s.r.uniform(.96, 1.05)) / 9) for k in range(19)], 0, 0, 9, .7)
    def tick(s, x, y): s.strokes([(0, .45), (.3, .02), (.95, 1.05)], x * Z, y * Z, 9, .9)


class Page:
    """T: what stands on the paper, box by box: the value, the kind of the box, and if a careful reader may ask"""
    def __init__(s, n, hand, ink, fonts, seed):
        p = pymupdf.open(THIN)[n - 1]; q = p.get_pixmap(matrix=pymupdf.Matrix(Z, Z)); s.im = Image.frombytes("RGB", (q.width, q.height), q.samples); s.w = [w[:5] for w in p.get_text("words")]; s.n, s.r, s.h, s.T = n, random.Random(seed), Hand(s.im, hand, ink, fonts, seed), {}; s.wet_at = None
        ImageDraw.Draw(s.im).text((300 * Z, 14 * Z), "INVENTED, a rehearsal", fill=(190, 40, 40), font=ImageFont.truetype(os.path.join(fonts, HANDS["organ"][0]), int(11 * Z)))
    def words(s, t, y0=0, y1=999): return sorted([w for w in s.w if w[4] == t and y0 < w[1] < y1], key=lambda w: (round(w[3] / 5), w[0]))
    def put(s, key, x, y, text, kind="plain", h=9.):
        """kind: plain, comma, crossed (a wrong number first), odd17, odd56, over (one digit written over another), empty"""
        text = str(text); val = text.replace(",", "."); ask = kind in ("odd17", "odd56", "over")
        if kind == "empty": s.T[key] = dict(value=None, kind=kind, ask=True); return
        if kind == "crossed": bad = "".join(c if c in ".," else str((int(c) + s.r.choice((1, 3, 6))) % 10) for c in text); e = s.h.write(x, y, bad, h * .95); s.h.cross(x, e, y, h * .8); s.h.write(x + 3, y - h * .95, text, h * .85)
        elif kind == "over": i = max(j for j, c in enumerate(text) if c not in ".,"); s.h.write(x, y, text, h); val = val[:i] + str((int(text[i]) + 5) % 10); w = s.h.glyph("0", h)[2] / Z; s.h.write(x + w * sum(.5 if c in ".," else 1.03 for c in text[:i]), y, str((int(text[i]) + 5) % 10), h * .95)
        else: s.h.write(x, y, text, h, odd=kind.startswith("odd"))
        s.T[key] = dict(value=val, kind=kind if kind != "plain" or "," not in text else "comma", ask=ask)


def p4(P, V, kg, day, wet, guess):
    """V: lines of three (mm, going, kind)"""
    mm, go = P.words("mm", 480), P.words("going", 480); L = ("150 leaning", "150 WRONG", "1 kg leaning", "150 flat", "bed 150 leaning", "bed 1 kg", "bed 150 flat"); K = P.words("kg", 520)
    d = [w for w in P.words("Date", 440)][0]; P.put("day", d[2] + 2, d[3] - 2, day, h=8.); w = [w for w in P.words("in?")][-1]; P.put("own guess", w[2] + 5, w[3] - 2, guess); q = {"dry": "dry", "moist": "moist"}[wet]; a = [x for x in P.words(q, 470)][0]; P.h.ring(a[0] - 3, a[1] - 1, a[2] + 3, a[3] + 1); P.T["wet"] = dict(value=wet, kind="ring", ask=False)
    for i, row in enumerate(V):
        for t, (v, g, k) in enumerate(row):
            u, z = mm[3 * i + t], go[3 * i + t]; P.put(f"{L[i]} {t+1} mm", u[0] - 36, u[3] - 3, v, k)
            if g: P.h.tick(z[0] - 11, z[3] - 2)
            P.T[f"{L[i]} {t+1} going"] = dict(value="yes" if g else "no", kind="tick", ask=False)
    for (i, t), (v, k) in kg.items(): u = K[(0 if i == 0 else 3) + t]; a, _, b = v.partition("."); x = u[0] - 58; P.h.write(x + 10, u[3] - 3, a, 9, k.startswith("odd")); P.h.write(x + 38, u[3] - 3, b, 9, k.startswith("odd")); P.T[f"{L[i]} {t+1} kg"] = dict(value=v, kind=k, ask=k.startswith("odd"))
def cells(P, head, y0, y1): return [[w for w in P.words(str(i), y0, y1) if w[0] > 170][0][0] for i in head]
def p6(P, one, two, pressed):
    t = [w for w in P.w if w[4] == "line" and w[0] < 40]; rows = lambda y: [y + 20.3, y + 40.6, y + 60.9, y + 81.2]
    for n, L in ((0, one), (1, two)):
        y = t[n][3]; X = cells(P, range(1, 11), y - 16, y); push, V = L; P.put(f"line {n+1} push", X[0] - 1, y + 19, push); P.h.strokes([(0, .3), (3.4, .34), (3.1, .55), (3.4, .34), (3.1, .1)], (X[1] + 4) * Z, (y + 19) * Z, 9, .7)
        for i, (v, g, k) in enumerate(V): P.put(f"line {n+1} try {i+1} mm", X[i], y + 40, v, k, 8.6); P.h.write(X[i], y + 60, g, 8.); P.T[f"line {n+1} try {i+1} going"] = dict(value=g, kind="yes/no", ask=False)
        if n == 0: [P.put(f"pressed {i+1} mm", X[i], y + 80, v, k, 8.6) for i, (v, k) in enumerate(pressed)]
def p8(P, V, day, litres, strip):
    kg = P.words("kg", 195, 440)[:18]; W = [(P.words(o, 195, 440)) for o in ("out", "limit", "broke", "stone", "other")]; a = P.words("Date")[0]; P.put("day", a[2] + 5, a[3] - 2, day); a = P.words("showed")[0]; P.put("2 litres", a[2] + 3, a[3] - 2, litres, h=8.6); a = P.words("lb")[0] if float(litres) > 3 else P.words("kg", 40, 80)[0]; P.h.ring(a[0] - 3, a[1] - 1, a[2] + 3, a[3] + 1); P.T["letters"] = dict(value=a[4], kind="ring", ask=False)
    for i, (v, e, k) in enumerate(V):
        u = kg[i]; P.put(f"slip {i+1}", u[0] - 27, u[3] - 2.5, v, k, 8.6); o = W[("out", "limit", "broke", "stone", "other").index(e)][i]; P.h.ring(o[0] - 2, o[1] - .5, o[2] + 2, o[3] + .5); P.T[f"slip {i+1} end"] = dict(value=e, kind="ring", ask=False)
    for i, (v, m, k) in enumerate(strip):
        a = P.words(f"{i+1}/{i+19}", 660)[0]; P.put(f"strip {i+1}", a[2] + 4, a[3] - 2, v, k, 8.4); o = min((w for w in P.words(m, 660) if w[0] > a[2] and abs(w[3] - a[3]) < 4), key=lambda w: w[0]); P.h.ring(o[0] - 2.5, o[1] - .5, o[2] + 2.5, o[3] + .5); P.T[f"strip {i+1} mark"] = dict(value=m, kind="ring", ask=False)
def p9(P, B, many, day, A="", C=""):
    b = P.words("B", 680 - 0, 720) or P.words("B", 560, 720); b = [w for w in b if w[0] < 40][0]; X = cells(P, range(1, 11), b[1] - 22, b[1] - 2)
    for i, (c, k) in enumerate(B):
        if c: P.put(f"B {i+1}", X[i] + 1, b[3] - 1, c, k)
        else: P.T[f"B {i+1}"] = dict(value=None, kind="not done", ask=False)
    m = [w for w in P.words("many", b[1] - 22, b[1])][0]; P.put("how many Y", m[0], b[3] - 1, many); d = [w for w in P.words("Date:", 600)][0]; P.put("day", d[2] + 5, d[3] - 2, day)
    for n, row in (("A", A), ("C", C)):
        w = [w for w in P.w if w[4] == n and w[0] < 40 and w[1] > 740][0]; X2 = cells(P, range(1, 11), 742, 762)
        for i, c in enumerate(row): P.put(f"{n} {i+1}", X2[i] + 1, w[3], c)
def p11(P, D, S, mids, push):
    y = [w for w in P.w if w[4] == "D:"][0][3]; z = [w for w in P.w if w[4] == "S:"][0][3]; X = [178, 228, 278]
    for n, y_, V, m in (("D", y + 4, D, mids[0]), ("S", z + 10, S, mids[1])):
        for i, (v, k) in enumerate(V): P.put(f"{n} {i+1}", X[i] + 6, y_, v, k)
        P.put(f"{n} middle", 352, y_ if n == "D" else z + 3, *m)
    w = P.words("table:")[-1]; P.put("push", w[2] + 5, w[3] - 2.5, *push)
def p12(P, day, litres, load, dry, wheels, V, stick, foot):
    y = P.words("showed")[-1]; a = [w for w in P.words("Date", 560)][0]; P.put("day", a[2] + 3, a[3] - 2, day, h=8.); P.put("2 litres", y[2] + 5, y[3] - 2, litres); c = [w for w in P.w if abs(w[3] - y[3]) < 3 and w[4] == ("lb" if float(litres) > 3 else "kg")][0]; P.h.ring(c[0] - 3, c[1] - 1, c[2] + 3, c[3] + 1); P.T["letters"] = dict(value=c[4], kind="ring", ask=False)
    a = [w for w in P.w if w[4] == "load" and abs(w[3] - y[3]) < 3][0]; P.put("load", a[2] + 4, a[3] - 2, load); a = [w for w in P.w if w[4] == "to" and abs(w[3] - y[3]) < 3][0]; P.put("dry down to", a[2] + 4, a[3] - 2, *dry); a = P.words("Wheels", 560)[-1]; P.put("wheels high", a[2] + 4, a[3] - 2, wheels[0]); a = P.words("high,")[-1]; P.put("wheels wide", a[2] + 18, a[3] - 2, wheels[1])
    row = [w for w in P.w if w[4] in ("L", "T") and abs(w[3] - 657) < 4]; N = ["first L"] + [f"T {i}" for i in range(1, 7)] + ["last L"]
    for w, n, (v, k) in zip(row, N, V): P.put(n, w[2] + 5, w[3] - 3, v, k)
    a = [w for w in P.w if w[4] == "S" and 665 < w[3] < 685][0]; P.put("stick S", a[2] + 5, a[3] - 3, *stick); a = [w for w in P.w if w[4] == "one" and 690 < w[3] < 706][0]; P.put("T middle", a[2] + 4, a[3] - 2, *foot[0]); a = [w for w in P.w if w[4] == "push" and 690 < w[3] < 706][0]; P.put("push", a[2] + 4, a[3] - 2, *foot[1]); a = [w for w in P.w if w[4] == "=" and 690 < w[3] < 706][0]; P.put("sum", a[2] + 4, a[3] - 2, *foot[2])


def photo(im, seed, angle=6, blur=1., hand=None, folds=(), wet=None, size=(1536, 2048), quality=80, dark=1.):
    """hand: (x, y) of the shadow, 0 to 1. folds: heights 0 to 1, a negative one runs upright. wet: (x, y, r) 0 to 1"""
    r = np.random.default_rng(seed); W, HH = 1536, 2048; a = np.asarray(im, float); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    if wet:                                                                        # the ink runs, the paper goes grey, a ring stays
        d = np.hypot(xx / w - wet[0], (yy / h - wet[1]) * h / w) / wet[2] * (1 + .12 * np.sin(5 * np.arctan2(yy / h - wet[1], xx / w - wet[0]))); s = np.asarray(im.filter(ImageFilter.GaussianBlur(5.5)), float); m = np.clip((1 - d) * 5, 0, 1)[..., None]; a = a * (1 - m * .82) + s * m * .82; a *= 1 - m * .1 - (.13 * np.exp(-((d - 1) / .05) ** 2))[..., None]
    for f in folds: q = (xx / w if f < 0 else yy / h) - abs(f); a *= (1 - .3 * np.exp(-(q / .0022) ** 2) - .13 * np.clip(q * 9, 0, 1) * np.exp(-np.clip(q, 0, 1) * 12) + .05 * np.exp(-((q + .004) / .003) ** 2))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); k = min(W / w, HH / h) * (.97 - .007 * abs(angle)); t = math.radians(angle); c, s = math.cos(t), math.sin(t); f = r.uniform(0, .05, 4); cx, cy = W / 2, HH / 2; P = [(cx + k * (c * x - s * y) * (1 - e), cy + k * (s * x + c * y) * (1 - e)) for (x, y), e in zip(((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)), f)]
    A = []; [A.extend(([X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y])) for (X, Y), (u, v) in zip(P, ((0, 0), (w, 0), (w, h), (0, h)))]; M = np.linalg.solve(np.array(A, float), [0, 0, w, 0, w, h, 0, h]); small = im.filter(ImageFilter.GaussianBlur(max(0, .35 / k))); q = np.asarray(small.transform((W, HH), Image.PERSPECTIVE, M, Image.BICUBIC), float); m = np.asarray(Image.new("L", im.size, 255).transform((W, HH), Image.PERSPECTIVE, M, Image.BICUBIC), float)[..., None] / 255
    yy, xx = np.mgrid[0:HH, 0:W]; g = 14 * np.sin(xx / 37 + 2 * np.sin(yy / 300)); o = q * m + np.stack([150 + g, 112 + g, 74 + g * .7], 2) * (1 - m); o *= (1.04 - .16 * ((xx / W - .4) ** 2 + (yy / HH - .4) ** 2))[..., None] * np.array([1.0, .975, .92]) * dark
    if hand:                                                                       # four fingers and the phone, soft edge
        L = Image.new("L", (W, HH), 0); D = ImageDraw.Draw(L); x, y = hand[0] * W, hand[1] * HH; D.ellipse([x - 260, y - 150, x + 420, y + 520], fill=255); [D.line([(x - 60 + 95 * i, y + 60), (x - 230 + 105 * i, y - 330 + 38 * abs(i - 1.4))], fill=255, width=88) for i in range(4)]; o *= 1 - .5 * np.asarray(L.filter(ImageFilter.GaussianBlur(26)), float)[..., None] / 255
    q = Image.fromarray(np.clip(o, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(blur)); o = np.asarray(q, float) + r.normal(0, 4.5, (HH, W, 1)) + r.normal(0, 2.5, (HH, W, 3)); q = Image.fromarray(np.clip(o, 0, 255).astype("uint8")); return (q if size == (W, HH) else q.resize(size, Image.LANCZOS)), quality


def spoil(r, V, kinds):
    """gives some of the numbers a kind, where the kind can be written: odd17 needs a 1 or 7 in it, odd56 a 5 or 6"""
    V = [list(v) if isinstance(v, (tuple, list)) else [v, "plain"] for v in V]; need = dict(odd17="17", odd56="56")
    for k in kinds:
        c = [i for i, v in enumerate(V) if v[-1] == "plain" and v[0] and (k not in need or any(d in str(v[0]) for d in need[k]))]
        if c: V[r.choice(c)][-1] = k
    return V
def one_set(fonts, seed):
    r = random.Random(seed); num = lambda lo, hi, n, c=".": [f"{r.uniform(lo, hi):.1f}".replace(".", c) for _ in range(n)]; I = lambda lo, hi, n: [str(r.randint(lo, hi)) for _ in range(n)]; mid = lambda V: sorted(V)[len(V) // 2]; names = list(HANDS); r.shuffle(names); O = []
    looks = [dict(angle=-9, hand=(.62, .62)), dict(angle=5, folds=(.5, -.5), blur=1.3), dict(angle=13, blur=1.9), dict(angle=-4, wet=(.55, .72, .17)), dict(angle=7, size=(1080, 1440), quality=45), dict(angle=-15, hand=(.4, .55), dark=.82)]
    for j in range(2):
        def P(n, i): return Page(n, names[(i + 3 * j) % 6], (PENCIL, BLUE, BLACK)[(i + j) % 3], fonts, seed * 100 + 10 * j + n)
        # page 4
        p = P(4, 0); m = [I(8, 34, 3), I(3, 9, 3), I(41, 60, 3), I(3, 27, 3)]; go = [[int(v) > 20 for v in m[0]], [False] * 3, [True] * 3, [int(v) > 21 for v in m[3]]]; f = spoil(r, [[v, g, "plain"] for a, b in zip(m, go) for v, g in zip(a, b)], ("crossed", "odd17", "odd56", "over") if j else ("crossed", "odd17", "empty")); q = [(v, k) for v, k in spoil(r, num(.3, 2.9, 6), ("odd17",))]
        for x in f:
            if x[2] == "empty": x[1] = False
        p4(p, [f[3 * i:3 * i + 3] for i in range(4)], {(i, t): q[(0 if i == 0 else 3) + t] for i in (0, 2) for t in range(3)}, ("26 Dec", "2/1")[j], ("dry", "moist")[j], str(r.randint(1, 3))); O.append((p, looks[(0 + 3 * j) % 6]))
        # page 6
        p = P(6, 1); a = I(11, 57, 10); b = I(4, 31, 10); a, b = ([[v, "yes" if int(v) > 20 else "no", "plain"] for v in x] for x in (a, b)); p6(p, ("150", spoil(r, a, ("odd17", "crossed", "odd56") if j else ("odd56", "odd17"))), ("50", spoil(r, b, ("over", "odd17") if j else ("crossed", "empty"))), spoil(r, I(3, 16, 5), ("odd17",))); O.append((p, looks[(1 + 3 * j) % 6]))
        # page 8
        p = P(8, 2); lb = j == 1; k = 2.2046 if lb else 1; c = "," if j else "."; base = [6.1, 7.6, 4.7]; V = [f"{min(14.6 * k, base[(0, 1, 2, 1, 2, 0, 2, 0, 1, 0, 2, 1, 1, 0, 2, 2, 1, 0)[i]] * r.lognormvariate(0, .24) * k):.1f}".replace(".", c) for i in range(18)]; E_ = ["out"] * 18
        if j == 0: V[7], E_[7] = "15", "limit"
        else: E_[10] = "broke"
        S = [[v, "ok", "plain"] for v in V]; S[3][1] = "j"; F = spoil(r, [[v, e, "plain"] for v, e in zip(V, E_)], ("crossed", "odd17", "odd17", "odd56", "over")); S = spoil(r, S, ("odd17", "crossed", "odd56")); n = r.choice([i for i in range(18) if F[i][2] == S[i][2] == "plain" and i not in (7, 10)]); S[n][0] = f"{float(S[n][0].replace(',', '.')) + 1:.1f}".replace(".", c); p8(p, F, ("28 Dec", "29/12")[j], "4.4" if lb else "2.0", S); p.T["differ"] = dict(value=f"slip {n+1}", kind="form and strip differ", ask=True); O.append((p, looks[(2 + 3 * j) % 6]))
        # page 9
        p = P(9, 3); B = "YYNYYYYYY" + "" if j == 0 else "YNYYNYN"; many = B.count("Y") + (1 if j == 0 else 0); B = [(c, "plain") for c in B] + [("", "")] * (10 - len(B)); B[4 if j == 0 else 2] = (B[4 if j == 0 else 2][0], "crossed_YN"); p9(p, [(c, "plain" if k == "crossed_YN" else k) for c, k in B], str(many), ("30 Dec", "1.1.")[j], "YNNYN" if j else "", "YYYNY" if j == 0 else ""); p.T["how many Y"]["kind"] = "wrong sum" if j == 0 else "plain"; p.T["how many Y"]["ask"] = j == 0; O.append((p, looks[(3 + 3 * j) % 6]))
        # page 11
        p = P(11, 4); d = r.uniform(1.0, 1.7); D = [f"{d + r.uniform(-.15, .15):.1f}".replace(".", c) for _ in range(3)]; S = [f"{d + .25 + r.uniform(-.12, .12):.1f}".replace(".", c) for _ in range(3)]; p11(p, spoil(r, D, ("odd17",)), spoil(r, S, ("crossed", "odd56") if j == 0 else ("odd17",)), ((mid(D), "plain"), (mid(S), "plain")), (("0,7", "0.6")[1 - j], "plain")); O.append((p, looks[(4 + 3 * j) % 6]))
        # page 12
        p = P(12, 5); T = num(1.1, 2.8, 6, c); L = num(4.1, 7.8, 2, c); X = sorted(float(v.replace(",", ".")) for v in T); t = (X[2] + X[3]) / 2; V = spoil(r, [L[0]] + T + [L[1]], ("odd17", "crossed", "odd56", "over") if j else ("odd17", "crossed", "empty")); p12(p, ("10 Jan", "9/1")[j], ("2.0", "2.1")[j], ("5.0", "5")[j], (("35", "20")[j], "plain"), ("10", "3"), V, (num(3.2, 5.9, 1, c)[0], "plain"), ((f"{t:.2f}".rstrip("0").replace(".", c), "plain"), ("0" + c + "7", "plain"), (f"{t + .7:.2f}".rstrip("0").replace(".", c), "plain"))); O.append((p, looks[(5 + 3 * j) % 6]))
    return O
if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); fonts = sys.argv[sys.argv.index("--fonts") + 1]; seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 1
    if out.startswith(ROOT + os.sep): raise SystemExit("Not into the project: invented numbers.")
    os.makedirs(out, exist_ok=True); truth = {}
    for i, (p, look) in enumerate(one_set(fonts, seed)):
        q, quality = photo(p.im, seed * 1000 + i, **look); n = f"INVENTED_{seed}{'ab'[i // 6]}_page_{p.n:02d}.jpg"; q.save(os.path.join(out, n), quality=quality); truth[n] = dict(page=p.n, hand=os.path.basename(p.h.file), look={k: v for k, v in look.items()}, boxes=p.T)
    json.dump(truth, open(os.path.join(os.path.dirname(out), f"truth_{seed}.json"), "w"), indent=1); print(len(truth), "photos,", sum(len(t["boxes"]) for t in truth.values()), "boxes")
