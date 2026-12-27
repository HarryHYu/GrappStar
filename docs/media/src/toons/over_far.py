"""Writing on ma1b_mars and mo5b_far: the bows, the metres on the ground, the words of SHOTLIST2.md"""
from PIL import Image, ImageDraw, ImageFont
from over_window import disc, whole
SHOTS = ["ma1b_mars", "mo5b_far", "en5_uses"]
# sounds he makes: second of the shot, seconds long, what
VOICE = {"ma1b_mars": [(3.68, 0.30, "the Martian: tiny high gasp, he sees us"), (4.24, 0.55, "the Martian: thin quick squeak, runs behind the rock, stops short when he is hidden"), (6.48, 0.40, "the Martian: frightened squeak, jumps up from behind the rock"), (6.95, 1.90, "the Martian: small hoppy squeaks, one for each jump (about 5 a second), get softer to the right"),
                       (12.20, 0.25, "the Martian: near now, small curious hm?"), (12.93, 0.40, "the Martian: loud short squeak; the leg of the dart shot up before his nose at 12.61, he stood stiff until now"), (13.31, 0.45, "the Martian: the same squeak runs away to the right")]}
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"; NEW = (255, 222, 70); WHITE = (255, 255, 255); EDGE = 0.052      # free space left and right of every text: 100 pixels in full HD
SUMS = "all distances by our sums"                                       # they are worked out, not measured


class Pen:
    """draws on a clear sheet twice as fine as the picture. Lengths as for a full HD picture"""
    def __init__(s, im): s.im = im; s.W, s.H = im.size; s.k = s.W / 1920 * 2; s.a = Image.new("RGBA", (s.W * 2, s.H * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.a)
    def xy(s, p): return p[0] * s.W * 2, p[1] * s.H * 2
    def text(s, x, y, t, size, a=1.0, bold=False, anchor="mm", col=WHITE):
        if a <= 0.01: return
        f = ImageFont.truetype(FONT % ("Bold" if bold else "Regular"), max(8, int(size * s.k))); L = Image.new("RGBA", s.a.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); h = d.textlength(t, font=f) / 2 / (s.W * 2) + EDGE; x = min(max(x, h), 1 - h) if anchor == "mm" else x; d.text(s.xy((x, y)), t, font=f, fill=(*col, 255), anchor=anchor, stroke_width=max(1, int(size * s.k * 0.065)), stroke_fill=(20, 14, 10, 235))
        if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
        s.a.alpha_composite(L)
    def dot(s, p, r, col, a): x, y = s.xy(p); r *= s.k; q = r + 1.6 * s.k; s.d.ellipse((x - q, y - q, x + q, y + q), fill=(20, 14, 10, int(150 * a))); s.d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, int(255 * a)))
    def line(s, P, w, col, a):
        if len(P) > 1 and a > 0.01: P = [s.xy(p) for p in P]; s.d.line(P, fill=(20, 14, 10, int(120 * a)), width=int((w + 3) * s.k), joint="curve"); s.d.line(P, fill=(*col, int(255 * a)), width=max(1, int(w * s.k)), joint="curve")
    def done(s): b = s.a.resize((s.W, s.H), Image.LANCZOS); o = s.im.convert("RGBA"); o.alpha_composite(b); return o.convert("RGB")


def io(t, a, b, f=0.25): return max(0.0, min(1.0, (t - a) / f, (b - t) / f))


def curve(m, k): return [m["%s%02d" % (k, j)] for j in range(200) if "%s%02d" % (k, j) in m]


def dots(pen, P, a, r=3.4, gap=17, col=WHITE, part=(0.0, 1.0)):
    """round dots at equal distances along the way P"""
    import math
    X = [pen.xy(p) for p in P]; L = [0.0]
    for p, q in zip(X, X[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    s, j = gap * pen.k * math.ceil(part[0] * L[-1] / (gap * pen.k)), 0
    while s <= L[-1] * part[1]:
        while L[j + 1] < s and j < len(L) - 2: j += 1
        u = (s - L[j]) / max(L[j + 1] - L[j], 1e-9); pen.dot(tuple(a_ + (b_ - a_) * u for a_, b_ in zip(P[j][:2], P[j + 1][:2])), r, col, a); s += gap * pen.k


def scale(pen, m, n, a, upto=1e9):
    """a thin line on the ground with a small mark every metre, a longer one every five"""
    P = [m["m%02d" % j] for j in range(n + 1)]; dy = 0.0; pen.line([(P[0][0], P[0][1] + dy), (P[-1][0], P[-1][1] + dy)], 2.0, WHITE, 0.8 * a)
    for j, p in enumerate(P): h = 0.022 if j % 5 == 0 else 0.012; pen.line([(p[0], p[1] + dy), (p[0], p[1] + dy + h)], 2.2, WHITE, 0.9 * a)


def flown(P, x): return [p for p in P if p[0] < x]


def ma1b_mars(t, im, m):
    im = whole(im) if 8.14 < t < 8.56 else im; p = Pen(im); a = io(t, 1.8, 5.25)
    if a: x = m["rovertop"][0]; p.text(max(x, 0.27), 0.115, "A 30 kg rover feels like 11 kg here.", 50, a, True)
    if 6.2 <= t < 11.25:
        E, M = curve(m, "earth"), curve(m, "mars"); w = io(t, 6.95, 99, 0.4); scale(p, m, 14, w); dots(p, E, 0.9 * w); x = m["dart"][0] if t < 9.15 else 9.0; f = flown(M, x); p.line(f + ([m["dart"][:2]] if t < 9.15 else []), 5.0, NEW, w)
        p.text(E[-1][0], E[-1][1] + 0.085, "about 5 m on Earth", 60, io(t, 7.4, 99), True); p.text(M[-1][0] + 0.012, M[-1][1] + 0.085, "up to 14 m on Mars", 68, io(t, 9.2, 99, 0.12), True)
    p.text(0.5, 0.085, "Same dart. Less gravity.", 58, io(t, 5.35, 7.75), True); a = io(t, 7.85, 11.25, 0.2); p.text(0.5, 0.085, "distance = speed² ÷ gravity", 58, a, True); p.text(0.5, 0.155, "with a longer rope that doesn't slow it down", 50, a, True); p.text(0.5, 0.215, SUMS, 38, a)
    return p.done()


def calm(im, w):
    """the dark side of the dart in the round window sparkles where the sun just grazes it: only its grey parts are smoothed there (w: how much, 0..1)"""
    import numpy as np
    from PIL import ImageFilter
    if w <= 0: return im
    W, H = im.size; k = W / 1920; g = np.asarray(im.convert("RGB")).astype(int)[:int(0.62 * H)]; o = (g[..., 0] > 190) & (g[..., 1] > 70) & (g[..., 1] < 135) & (g[..., 2] < 95); ys, xs = np.nonzero(o)
    if len(xs) < 200 * k * k: return im
    h, ey, ex = np.histogram2d(ys, xs, bins=(max(int(0.62 * H / (90 * k)), 2), int(W / (90 * k)))); i, j = np.unravel_index(h.argmax(), h.shape); x, y = (ex[j] + ex[j + 1]) / 2, (ey[i] + ey[i + 1]) / 2      # where most orange is: the drill in the window
    for _ in range(3): n = np.hypot(xs - x, ys - y) < 130 * k; x, y = xs[n].mean(), ys[n].mean()
    x, y = int(x), int(y); r = int(135 * k); x0, y0, x1, y1 = max(x - r, 0), max(y - r, 0), min(x + r, W), min(y + r, H); c = im.convert("RGB").crop((x0, y0, x1, y1)); q = np.asarray(c).astype(int)
    dark = (q.max(2) - q.min(2) < 40) & (q.mean(2) > 24) & (q.mean(2) < 190); odd = lambda v: max(3, int(round(v * k)) * 2 + 1)
    near = Image.fromarray(np.uint8(dark * 255)).filter(ImageFilter.MaxFilter(odd(2))).filter(ImageFilter.MinFilter(odd(3))).filter(ImageFilter.GaussianBlur(0.8 * k)).point(lambda v: int(v * w)); soft = c.filter(ImageFilter.MedianFilter(odd(2)))
    b = c.filter(ImageFilter.GaussianBlur(2.2 * k)); e = np.asarray(b.convert("L")).astype(float); gy, gx = np.gradient(e); edge = Image.fromarray(np.uint8(np.clip((np.hypot(gx, gy) * k - 2.2) / 3.0, 0, 1) * 255))      # the edges of the parts stay sharp
    im = im.convert("RGB"); im.paste(Image.composite(Image.composite(soft, soft.filter(ImageFilter.GaussianBlur(2.0 * k)), edge), c, near), (x0, y0)); return im


def mo5b_far(t, im, m):
    im = disc(calm(im, io(t, 8.2, 99, 0.5)), (0, 0, 1, 0.6)) if t > 3.7 else im; p = Pen(im); a = io(t, 1.3, 4.0)
    if a: x = m["rovertop"][0]; p.text(max(x, 0.30), 0.10, "A 30 kg rover feels like 5 kg here.", 50, a, True)
    if t >= 3.7:
        E, M, L = curve(m, "earth"), curve(m, "mars"), curve(m, "moon"); w = io(t, 4.5, 99, 0.4); scale(p, m, 32, w); dots(p, E, 0.9 * w, 2.8, 14); dots(p, M, 0.9 * w, 2.8, 14); p.line(flown(L, m["dart"][0]) + [m["dart"][:2]], 5.0, NEW, w); g = io(t, 6.3, 99, 0.6)
        if g > 0: u = next((j for j, q in enumerate(L) if q[0] > m["dart"][0]), len(L) - 1); dots(p, L[u:], g, 2.8, 14, NEW, (0.0, g))
        p.text(E[-1][0], E[-1][1] + 0.085, "about 5 m on Earth", 60, io(t, 5.1, 99), True); cut = t > 6.55 and M[-1][0] > 0.545; [p.line([(M[-1][0], M[-1][1] + u), (M[-1][0], M[-1][1] + v)], 2.4, WHITE, 0.8 * io(t, 5.6, 99)) for u, v in (((0.035, 0.052), (0.118, 0.138)) if cut else ((0.035, 0.138),))]; p.text(M[-1][0], M[-1][1] + 0.176, "up to 14 m on Mars", 60, io(t, 5.6, 99), True); p.text(L[-1][0] + 0.03, L[-1][1] + 0.085, "up to 32 m on the Moon", 68, io(t, 6.6, 99, 0.15), True); p.text(L[-1][0] + 0.03, L[-1][1] + 0.150, "with a longer rope", 42, io(t, 7.42, 99, 0.2), True); p.text(L[-1][0] + 0.03, L[-1][1] + 0.197, "that doesn't slow it down", 42, io(t, 7.42, 99, 0.2), True); p.text(0, 0.085, SUMS, 38, io(t, 5.1, 99))
    return p.done()


def en5_uses(t, im, m):
    """three strips: one short line at the bottom of each, one after the other"""
    p = Pen(im)
    for k, (w, t0) in enumerate((("Into a crater", 0.4), ("Up a hill", 0.8), ("Helping a friend", 1.2))): u = io(t, t0, 99, 0.28); p.text((2 * k + 1) / 6, 0.905 + 0.018 * (1 - u) ** 2, w, 60, u, True)
    return p.done()
