"""mo6b_whack: "Oh. He's still up there." at the beginning, and the bubble with his swearing: signs only, no words"""
import math
from PIL import Image, ImageDraw, ImageFont
from over_far import Pen, io
SHOTS = ["mo6b_whack"]
INK, PAPER = (18, 16, 20, 255), (255, 255, 255, 255)
# begin, end, what is in it, how big, how many spikes; the times are those of film_hit.SHOUTS
BUBBLES = [(8.42, 9.36, "oh", 0.72, 15), (9.62, 10.98, "@#!", 1.0, 17), (11.04, 12.00, "you", 1.06, 19), (12.08, 99, "all", 1.12, 21)]
SIGNS = {"oh": ["%", "spiral", "!"], "@#!": ["#", "@", "skull", "!", "?"], "you": ["&", "bolt", "#", "!", "!"], "all": ["@", "#", "skull", "%", "bolt", "!", "!"]}
FACE = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def sign(d, what, x, y, h, turn):
    """one sign, h high, in the middle of x, y"""
    if what == "spiral":
        P = [(x + h * 0.46 * (a / 20.4) * math.cos(a + turn), y + h * 0.46 * (a / 20.4) * math.sin(a + turn)) for a in [k * 0.12 for k in range(6, 171)]]; d.line(P, fill=INK, width=int(h * 0.085), joint="curve"); r = h * 0.042
        for q in (P[0], P[-1]): d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=INK)
    elif what == "bolt":
        d.polygon([(x + h * a, y + h * b) for a, b in ((0.10, -0.52), (-0.26, 0.08), (-0.03, 0.08), (-0.14, 0.52), (0.27, -0.12), (0.03, -0.12), (0.30, -0.52))], fill=INK)
    elif what == "skull":
        e = lambda a, b, r, q, c: d.ellipse((x + h * (a - r), y + h * (b - q), x + h * (a + r), y + h * (b + q)), fill=c)
        for sg in (1, -1):                                             # bones behind it
            d.line([(x - h * 0.44, y + sg * h * 0.10 + h * 0.30), (x + h * 0.44, y - sg * h * 0.10 + h * 0.30)], fill=INK, width=int(h * 0.09))
            for a in (-0.46, 0.46):
                for b in (-0.045, 0.045): e(a, (sg if a < 0 else -sg) * 0.10 + 0.30 + b, 0.062, 0.062, INK)
        e(0, -0.12, 0.36, 0.36, INK); d.rounded_rectangle((x - h * 0.20, y + h * 0.05, x + h * 0.20, y + h * 0.40), h * 0.06, fill=INK)
        for sg in (1, -1): e(sg * 0.145, -0.10, 0.095, 0.115, PAPER)
        d.polygon([(x, y + h * 0.02), (x - h * 0.05, y + h * 0.12), (x + h * 0.05, y + h * 0.12)], fill=PAPER)
        for a in (-0.10, 0.0, 0.10): d.line([(x + h * a, y + h * 0.24), (x + h * a, y + h * 0.38)], fill=PAPER, width=int(h * 0.035))
    else: d.text((x, y), what, font=ImageFont.truetype(FACE, int(h * 1.18)), fill=INK, anchor="mm")


def wide(what): return {"!": 0.42, "?": 0.68, "bolt": 0.62, "skull": 1.02, "spiral": 1.0, "@": 1.16, "%": 1.02, "#": 0.78, "&": 0.86}[what]


def bubble(im, t, m, a, b, key, big, n):
    """white, black edge, spikes all round, the longest one points at his mouth"""
    W, H = im.size; k = W / 1920 * 2; u = (t - a) / 0.16; z = 0 if u <= 0 else (1.16 * math.sin(min(u, 1) * 1.9) / math.sin(1.9) if u < 1 else 1.0) if u < 1 else 1 + 0.16 * math.exp(-(t - a - 0.16) * 14); z *= max(0.0, min(1.0, (b - t) / 0.08))
    if z <= 0.02: return im
    L = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L); mx, my = m["mouth"][0] * W * 2, m["mouth"][1] * H * 2; s = SIGNS[key]; h = 104 * k * big ** 0.5 * z; total = sum(wide(q) + 0.10 for q in s) * h
    rx, ry = total / 2 + 62 * k * z, h * 0.98 + 14 * k * z; f = math.floor(t * 12); cx, cy = mx - (175 * k + rx * 0.98), my - (170 * k + ry * 0.85); cx = max(cx, rx * 1.26 + 24 * k); cy = max(cy, ry * 1.42 + 14 * k); jx, jy = 5 * k * math.sin(f * 2.4), 5 * k * math.sin(f * 3.7 + 1); cx += jx; cy += jy      # it shakes with him, twelve times a second
    P, tail = [], math.atan2((my - cy) / ry, (mx - cx) / rx); step = 2 * math.pi / n
    for j in range(n):
        c = tail + j * step; long_ = 1.24 + 0.10 * math.sin(j * 2.7 + f * 1.9) + 0.06 * math.sin(j * 5.1)
        P.append((cx + rx * 0.98 * math.cos(c - step / 2), cy + ry * 0.98 * math.sin(c - step / 2)))
        P.append((mx + (cx - mx) * 0.24, my + (cy - my) * 0.24) if j == 0 else (cx + rx * long_ * math.cos(c), cy + ry * long_ * math.sin(c)))
    d.polygon(P, fill=PAPER); d.line(P + P[:2], fill=INK, width=int(9 * k), joint="curve"); x = cx - total / 2
    for j, q in enumerate(s): w = (wide(q) + 0.10) * h; sign(d, q, x + w / 2, cy + h * 0.07 * math.sin(j * 2.1 + f * 1.3), h * (1.0 + 0.10 * math.sin(j * 1.7)), -t * 6); x += w
    o = im.convert("RGBA"); o.alpha_composite(L.resize((W, H), Image.LANCZOS)); return o.convert("RGB")


def mo6b_whack(t, im, m):
    p = Pen(im); p.text(0.5, 0.100, "Oh. He's still up there.", 60, io(t, 0.5, 3.4), True); im = p.done()
    for q in BUBBLES:
        if q[0] < t < q[1] and "mouth" in m: im = bubble(im, t, m, *q)
    return im
