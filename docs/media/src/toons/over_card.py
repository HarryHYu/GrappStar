"""en3c_card, on the pictures of film_card.py: the name with the year, whose photos they are, all fading in softly, a very slow move closer, out to black. Needs no Blender.
The name is not in this project: it stands in ~/gs_render/name.txt. Without that file only the year is written."""
import functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from over_title import font
SHOTS = ["en3c_card"]; YEAR = 2026; END = 6.0
LINES = ("Animation: computer pictures of our real design.", "Photos: courtesy NASA/JPL/Cornell, NASA/KSC, NASA/JPL-Caltech, NASA/JPL-Caltech/Cornell University, NASA/JPL/Texas A&M/Cornell. Some were edited.", "The dive to Earth: NASA, Copernicus Sentinel-2 (EOX), © State of New South Wales (Spatial Services).")
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def soft(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
@functools.lru_cache(1)
def name():
    p = os.path.join(os.path.expanduser("~"), "gs_render", "name.txt"); return open(p, encoding="utf-8").read().strip().upper() if os.path.exists(p) else ""


def en3c_card(t, im, m):
    W, H = im.size; z = 1 + 0.030 * t / END; k = 1 / z; im = im.convert("RGB").transform((W, H), Image.AFFINE, (k, 0, W / 2 * (1 - k), 0, k, 0.40 * H * (1 - k)), Image.BICUBIC)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); a = soft((t - 1.7) / 0.7); c = soft((t - 2.3) / 0.7)
    if a > 0:
        f = font(0.046 * H); gap = 0.017 * H; s = (name() + "  " + str(YEAR)).strip(); w = sum(d.textlength(q, font=f) + gap for q in s) - gap; x = (W - w) / 2
        for q in s: d.text((x, 0.775 * H), q, font=f, fill=(226, 230, 236, int(255 * a)), anchor="ls"); x += d.textlength(q, font=f) + gap
    if c > 0:
        g = ImageFont.truetype(FONT, max(8, round(22 * H / 1080)))
        for n, s in enumerate(LINES): d.text((W / 2, (0.885 + 0.029 * n) * H), s, font=g, fill=(150, 153, 158, int(255 * c)), anchor="mm")
    im = Image.alpha_composite(im.convert("RGBA"), L).convert("RGB"); o = 1 - soft((t - 5.45) / 0.45); return im if o >= 1 else im.point(lambda v: int(v * o + 0.5))
