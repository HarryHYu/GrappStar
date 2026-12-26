"""What is written and drawn on the pictures of ea4_flight and ea5_flip. Needs no Blender.
ea4_flight, second half: the picture of the nose camera gets the look of a small raw camera; every mark sits on a real point of the scene (fr.marks, flight_map.json) and flies over into the map."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SHOTS = ["ea4_flight", "ea5_flip"]
NOSE0, BLACK, END = 3.60, 0.17, 7.0; K = 0.30                         # K: how much the lens bends the picture
LINE, MINT, SUN = (255, 122, 36), (120, 255, 214), (255, 214, 92)      # way of the dart, tuft, stone
_D = {}


def data():
    if not _D: _D.update(json.load(open(os.path.join(HERE, "flight_map.json"))))
    return _D


def font(px, bold=True): return ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular"), int(round(px)))
def soft(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def pop(u): u = min(max(u, 0.0), 1.0); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2


def text(im, x, y, words, px, a=1.0, anchor="ls", bold=True, spacing=1.0):
    """white with a thin dark edge; x, y as parts of the picture, px = height at 1080"""
    if a <= 0: return im
    W, H = im.size; k = H / 1080; L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = font(px * k, bold); d.text((x * W, y * H), words, font=f, anchor=anchor, fill=(255, 255, 255, 255), stroke_width=max(1, round(3.2 * k)), stroke_fill=(14, 16, 18, 235))
    if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")


# ------------------------------------------------------------------ the raw look
def bent(im):
    """a wide small lens bends straight lines outwards; the corners stay where they are"""
    W, H = im.size; a = np.asarray(im, np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); R = math.hypot(W, H) / 2; u, v = (x - W / 2 + 0.5) / R, (y - H / 2 + 0.5) / R; m = (1 + K * (u * u + v * v)) / (1 + K); out = np.empty_like(a)
    for c, z in enumerate((0.9982, 1.0, 1.0018)):                     # the three colours do not meet exactly at the edge
        q = 1 - (1 - z) * (u * u + v * v) * 1.6; sx, sy = np.clip(u * m * q * R + W / 2 - 0.5, 0, W - 1.001), np.clip(v * m * q * R + H / 2 - 0.5, 0, H - 1.001); i, j = sx.astype(np.int32), sy.astype(np.int32); fx, fy = sx - i, sy - j; p = a[..., c]; out[..., c] = (p[j, i] * (1 - fx) + p[j, i + 1] * fx) * (1 - fy) + (p[j + 1, i] * (1 - fx) + p[j + 1, i + 1] * fx) * fy
    return out, u, v


def bend(x, y, W, H):
    """where a point of the straight picture lies in the bent one (parts of the picture)"""
    R = math.hypot(W, H) / 2; u, v = (x - 0.5) * W / R, (y - 0.5) * H / R; r = math.hypot(u, v); q = r
    for _ in range(25): q = r * (1 + K) / (1 + K * q * q)
    z = q / r if r > 1e-9 else 1; return u * z * R / W + 0.5, v * z * R / H + 0.5


def raw(im, t):
    a, u, v = bent(im); H, W = a.shape[:2]; k = H / 1080; r = np.random.default_rng(int(round(t * 24)) + 70); g = a.mean(2, keepdims=True); a = g + (a - g) * 0.80; a = (a - 128) * 1.10 + 130; a *= np.array([0.97, 1.03, 0.98]); h, w = H // max(1, round(2 * k)) + 1, W // max(1, round(3 * k)) + 1; n = r.normal(0, 7.5, (h, w)).astype(np.float32); n = np.kron(n, np.ones((max(1, round(2 * k)), max(1, round(3 * k))), np.float32))[:H, :W]; a += n[..., None]
    rows = 1 - 0.055 * (np.arange(H) // max(1, round(2 * k)) % 2); a *= rows[:, None, None]; rr = (u * u + v * v); a *= np.clip(1.08 - 0.62 * rr ** 1.4, 0.2, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def torn(im, t):
    """the knock: for the last pictures the signal tears"""
    a = np.asarray(im).copy(); H, W = a.shape[:2]; r = np.random.default_rng(int(round(t * 24))); y = 0
    while y < H:
        h = int(r.integers(max(2, H // 60), H // 9)); a[y:y + h] = np.roll(a[y:y + h], int(r.normal(0, 0.09) * W), 1)
        if r.random() < 0.22: a[y:y + h] = a[y:y + h] // 3 + r.integers(60, 190, (min(h, H - y), W, 1), dtype=np.uint8) // 3 * 2
        y += h
    return Image.fromarray(a)


# ------------------------------------------------------------------ the map
BOX = (0.735, 0.075, 0.972, 0.905); X0, X1 = -5.35, 1.9                 # its place in the picture; the part of the field it shows (m, along the flight)
def on_map(p, W, H, box, t):
    X0 = -5.35 + 2.45 * soft((t - 4.5) / 1.6)                             # at first the whole way, then it comes nearer
    s = (box[3] - box[1]) * H * 0.93 / (X1 - X0); return (box[0] + box[2]) / 2 * W - (p[1] - 0.05) * s, box[3] * H - (box[3] - box[1]) * H * 0.035 - (p[0] - X0) * s


def ea4_flight(t, im, marks):
    W, H = im.size; k = H / 1080
    if t < NOSE0:                                                       # the lens swallows us
        q = soft((t - NOSE0 + 0.16) / 0.12); return Image.blend(im, Image.new("RGB", im.size, (3, 3, 4)), q) if q > 0 else im
    s = t - NOSE0; im = raw(im, t)
    if s < BLACK + 0.12:                                               # the camera switches itself on: a bright line opens
        o = soft((s - 0.04) / 0.16); B = Image.new("RGB", im.size, (3, 3, 4)); h = int(H * max(o, 0.006) / 2)
        if s >= 0.035: B.paste(Image.blend(Image.new("RGB", im.size, (226, 240, 236)), im, soft((s - 0.10) / 0.18)).crop((0, H // 2 - h, W, H // 2 + h)), (0, H // 2 - h))
        im = B
    D = data(); P = D["points"]; o = soft((t - NOSE0 - 0.42) / 0.30)      # the map slides in from the right
    box = tuple(b + (0.30 * (1 - o) if j % 2 == 0 else 0) for j, b in enumerate(BOX)); L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); w = lambda q: max(1, int(round(q * k)))
    for key, (x, y, z) in marks.items():                                 # the marks in the picture
        g = P[int(key)]; a = t - g["s"]; x, y = bend(x, y, W, H)
        if a < 0 or t > 6.86 or not (0 < x < 0.72 and 0 < y < 1) or z <= 0 or (t > NOSE0 + 0.7 and x < 0.60 and 0.79 < y < 0.92): continue
        c = SUN if g["kind"] == "stone" else MINT; X, Y = x * W, y * H; r = (11 + 34 * (1 - soft(a / 0.16))) * k; al = int(255 * min(1, a / 0.06)); d.ellipse((X - r - 2 * k, Y - r - 2 * k, X + r + 2 * k, Y + r + 2 * k), outline=(10, 14, 16, int(al * 0.55)), width=w(7)); d.ellipse((X - r, Y - r, X + r, Y + r), outline=(*c, al), width=w(3.5)); q = 3.6 * k; d.ellipse((X - q, Y - q, X + q, Y + q), fill=(*c, al))
    G = Image.new("RGBA", im.size, (0, 0, 0, 0)); main, d = d, ImageDraw.Draw(G)
    if o > 0:
        q = [box[0] * W, box[1] * H, box[2] * W, box[3] * H]; d.rounded_rectangle(q, 18 * k, fill=(9, 14, 18, int(212 * o)), outline=(235, 245, 245, int(150 * o)), width=w(2.5))
        now = [np.interp(t, [a[0] for a in D["at"]], [a[j] for a in D["at"]]) for j in (1, 2, 3)]; way = [p for p in D["way"] if p[0] < now[0]] + [now]
        rx, ry = on_map(D["rover"], W, H, box, t); a, b = 17 * k, 27 * k; d.rounded_rectangle((rx - a, ry - b, rx + a, ry + b), 4 * k, fill=(196, 204, 210, int(255 * o)))
        for sx in (-1, 1):
            for sy in (-0.72, 0, 0.72): d.rounded_rectangle((rx + sx * (a + 3 * k) - 4 * k, ry + sy * b - 6 * k, rx + sx * (a + 3 * k) + 4 * k, ry + sy * b + 6 * k), 2 * k, fill=(120, 128, 134, int(255 * o)))
        xy = [on_map(p, W, H, box, t) for p in way]
        if len(xy) > 1: d.line(xy, fill=(*LINE, int(255 * o)), width=w(5), joint="curve")
        for g in P:                                                   # points that have arrived
            a = t - g["s"] - 0.52
            if a >= 0: x, y = on_map(g["p"], W, H, box, t); c = SUN if g["kind"] == "stone" else MINT; r = (4.6 + 7 * (1 - soft(a / 0.2))) * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, int(255 * o)))
        x, y = xy[-1]; e = xy[max(0, len(xy) - 4)]; h = math.atan2(y - e[1], x - e[0]); d.polygon([(x + r_ * k * math.cos(h + b), y + r_ * k * math.sin(h + b)) for r_, b in ((21, 0), (15, 2.5), (7, math.pi), (15, -2.5))], fill=(255, 255, 255, int(255 * o)), outline=(20, 20, 20, int(255 * o)))
    B = [int(round(v)) for v in (box[0] * W, box[1] * H, min(box[2], 1) * W, box[3] * H)]
    if B[2] > B[0]: L.paste(Image.alpha_composite(L.crop(B), G.crop(B)), B[:2])
    d = main
    for g in P:                                                         # on the way from the picture into the map
        a = (t - g["s"] - 0.14) / 0.38
        if 0 < a < 1 and o > 0.3 and t < 6.9:
            x0, y0 = bend(*g["from"], W, H); x1, y1 = on_map(g["p"], W, H, box, t); c = SUN if g["kind"] == "stone" else MINT; f = lambda u: (lambda v: (x0 * W + (x1 - x0 * W) * v, y0 * H + (y1 - y0 * H) * v - 70 * k * math.sin(math.pi * v)))(soft(u)); d.line([f(max(0, a - 0.16 + 0.04 * j)) for j in range(5)], fill=(*c, 120), width=w(3)); x, y = f(a); r = 5.5 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, 255))
    im = Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")
    if t > 6.89: im = torn(im, t)
    return text(im, 0.045, 0.875, "Its camera draws a map as it flies.", 60, soft((t - NOSE0 - 0.75) / 0.25))


def ea5_flip(t, im, marks):
    z = 1 + 0.12 * (soft((t - 2.0) / 1.3) - soft((t - 3.85) / 1.15)) if t >= 2.0 else 1.0
    if z > 1.0001: W, H = im.size; x, y = 0.54 * W * (1 - 1 / z), 0.60 * H * (1 - 1 / z); im = im.resize((W, H), Image.LANCZOS, box=(x, y, x + W / z, y + H / z))      # the slow push while the camera stands still
    a = soft((t - 2.55) / 0.15) * (1 - soft((t - 4.75) / 0.2)); im = text(im, 0.5, 0.165, "Landed on its back?", 76, a, "ms")
    a = soft((t - 5.80) / 0.2); im = text(im, 0.5, 0.835, "1,409 of 1,410 simulated landings got up again.", 58, a, "ms"); return text(im, 0.5, 0.890, "on smooth ground", 38, a, "ms", bold=False)
