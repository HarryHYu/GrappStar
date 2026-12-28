"""en3b_card, on the finished pictures of film_card.py: the glow, the kick of every beat, the name with the year, whose photos they are, and the lights going out. Needs no Blender.
The name is not in this project: it stands in ~/gs_render/name.txt. Without that file only the year is written."""
import functools, math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import beat, timeline as TL
from over_title import font
SHOTS = ["en3b_card"]; B = beat.BEAT; LOGO, NAME_, YEAR, SMALL, OUT = 4, 6, 7, 7.5, 11.5          # beats, as in film_card.py; OUT: the lights go out with the song
LINES = ("Animation: computer pictures of our real design.", "Photos: courtesy NASA/JPL/Cornell, NASA/KSC, NASA/JPL-Caltech, NASA/JPL-Caltech/Cornell University, NASA/JPL/Texas A&M/Cornell. Some were edited.", "The dive to Earth: NASA, Copernicus Sentinel-2 (EOX), © State of New South Wales (Spatial Services).")
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
ORANGE, WHITE = (255, 122, 32), (240, 243, 248)


@functools.lru_cache(1)
def name():
    p = os.path.join(os.path.expanduser("~"), "gs_render", "name.txt"); return open(p, encoding="utf-8").read().strip().upper() if os.path.exists(p) else ""


def after(t, b, tau): a = t - b * B; return math.exp(-a / tau) if a >= -1e-6 else 0.0


def glow(im, k):
    """what is bright shines over its edges: once close, once far"""
    W, H = im.size; s = im.resize((W // 4, H // 4), Image.BILINEAR); a = np.asarray(s, np.float32); s = Image.fromarray(np.uint8(np.clip((a - 150) * 1.6, 0, 255))); n = s.filter(ImageFilter.GaussianBlur(0.0045 * H)); f = s.filter(ImageFilter.GaussianBlur(0.022 * H))
    g = np.asarray(n.resize((W, H), Image.BILINEAR), np.float32) * 0.45 + np.asarray(f.resize((W, H), Image.BILINEAR), np.float32) * 0.65; x = np.asarray(im, np.float32); return Image.fromarray(np.uint8(np.clip(255 - (255 - x) * (255 - np.clip(g * k, 0, 255)) / 255, 0, 255)))


def spaced(d, x, y, s, f, gap): 
    """letters with air between them: [(letter, x)], width"""
    out = []
    for c in s: out.append((c, x)); x += d.textlength(c, font=f) + gap
    return out, x - gap


def stamp(im, t):
    """the name comes down on its beat, the year on the next: large, then in its place within four pictures, and it lights up"""
    if t < NAME_ * B - 1e-6: return im
    W, H = im.size; cap = 0.078 * H; f = font(cap); gap = 0.020 * H; d0 = ImageDraw.Draw(im); n = name(); y4 = str(YEAR_); wide = lambda s: spaced(d0, 0, 0, s, f, gap)[1]; sp = 0.050 * H if n else 0; total = wide(n) + sp + wide(y4) if n else wide(y4); x0 = (W - total) / 2; y = 0.830 * H
    for s, x, b, col in ((n, x0, NAME_, WHITE), (y4, x0 + (wide(n) + sp if n else 0), YEAR, ORANGE)):
        if not s or t < b * B - 1e-6: continue
        a = t - b * B; k = 1 + 0.55 * max(0.0, 1 - a / 0.15) ** 2; L, w = spaced(d0, x, y, s, f, gap); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); [d.text((q, y), c, font=f, fill=255, anchor="ls") for c, q in L]
        if k > 1.001: cx, cy = (x + w) / 2, y - cap / 2; m = m.transform((W, H), Image.AFFINE, (1 / k, 0, cx - cx / k, 0, 1 / k, cy - cy / k), Image.BICUBIC)
        dark = m.filter(ImageFilter.GaussianBlur(0.014 * H)).point(lambda q: min(255, int(q * 1.6))); im = Image.composite(Image.new("RGB", im.size, (3, 4, 5)), im, dark.point(lambda q: int(q * 0.72)))
        v = np.linspace(1.0, 0.70, H, dtype=np.float32); r = np.clip((np.arange(H) - (y - cap)) / cap, 0, 1); v = (1.0 - 0.30 * r)[:, None, None]; e = math.exp(-a / 0.16); c = np.array(col, np.float32)[None, None] * v; c = c + (255 - c) * 0.9 * e; mm = np.asarray(m, np.float32)[..., None] / 255; h = np.asarray(m.filter(ImageFilter.GaussianBlur(0.018 * H)), np.float32)[..., None] / 255
        x_ = np.asarray(im, np.float32); x_ = x_ + np.array(ORANGE, np.float32) * h * (0.10 + 0.9 * e); x_ = x_ * (1 - mm) + c * mm; im = Image.fromarray(np.uint8(np.clip(x_, 0, 255)))
    return im
YEAR_ = 2026


def kick(im, t):
    """the picture jumps with the beat, hardest when the word stands"""
    W, H = im.size; i = round(t * TL.FPS); r = lambda k: math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1.0 * 2 - 1
    e = sum(after(t, b, 0.13) * w for b, w in ((0, 1.0), (1, 0.5), (2, 0.5), (3, 0.5), (LOGO, 1.5), (NAME_, 0.45), (YEAR, 0.45))); p = 0.10 * after(t, int(t / B + 1e-6), 0.10) if t > (LOGO + 0.5) * B else 0; z = 1 + 0.030 * e + 0.05 * p; x, y = 0.012 * e * r(1) * H, 0.012 * e * r(2) * H
    if e < 0.01 and p < 0.01: return im
    m = 1 + 0.024 * e; k = 1 / (z * m); im = im.transform((W, H), Image.AFFINE, (k, 0, W / 2 - k * W / 2 + x * k, 0, k, H / 2 - k * H / 2 + y * k), Image.BICUBIC); c = int(round(0.0035 * e * H))
    if c: a, g, b = im.split(); im = Image.merge("RGB", (ImageChops.offset(a, c, 0), g, ImageChops.offset(b, -c, 0)))
    f = min(after(t, 0, 0.05) + 1.1 * after(t, LOGO, 0.05), 1.0)
    if f < 0.02: return im
    v = np.asarray(im, np.float32); return Image.fromarray(np.uint8(np.clip(v * (1 + 1.5 * f) + np.array((46, 34, 24), np.float32) * f, 0, 255)))


def en3b_card(t, im, m):
    W, H = im.size
    if t >= OUT * B - 1e-6: return Image.new("RGB", (W, H), (0, 0, 0))
    im = glow(im.convert("RGB"), 1.0); im = kick(im, t); im = stamp(im, t); a = min(max((t - SMALL * B) / 0.35, 0.0), 1.0)
    if a > 0:
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = ImageFont.truetype(FONT, max(8, round(23 * H / 1080)))
        for k, s in enumerate(LINES): d.text((W / 2, (0.893 + 0.030 * k) * H), s, font=f, fill=(196, 198, 202, int(255 * a)), anchor="mm", stroke_width=max(1, round(H / 540)), stroke_fill=(0, 0, 0, int(200 * a)))
        im = Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")
    return im
