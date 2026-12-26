"""How the hook could look: Spirit's real photos through its own eye, the last one with the shutter closing."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if b else "Regular"), s)
def eye(im, dark=0.0, grain=6, lid=0.0, seed=1):
    a = np.asarray(im.convert("RGB").resize((W, H), Image.LANCZOS)).astype(float); y, x = np.mgrid[0:H, 0:W]; u, v = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2); r = np.sqrt(u ** 2 * 0.9 + v ** 2 * 0.75); vig = np.clip(1 - np.clip(r - 0.45, 0, 9) ** 1.6 * 1.25, 0, 1)
    if lid > 0:                                              # two curved lids, soft edge
        top = -1.25 + lid * 1.22 + 0.42 * (1 - u ** 2) * (0.2 - lid) ; bot = 1.20 - lid * 0.62 - 0.30 * (1 - u ** 2) * (0.25 - lid); m = 1 / (1 + np.exp(-(v - top) / 0.030)) * 1 / (1 + np.exp(-(bot - v) / 0.030)); vig = vig * m
    a = a * vig[..., None] * (1 - dark); g = np.random.default_rng(seed).normal(0, grain, (H, W, 1)); return Image.fromarray(np.clip(a + g * (0.25 + 0.75 * vig[..., None]), 0, 255).astype(np.uint8))
def text(im, line, sub=None, sol=None, credit="Photo: NASA/JPL/Cornell"):
    d = ImageDraw.Draw(im); d.text((W / 2, H - 150), line, font=F(54), fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
    if sol: d.text((70, 60), sol, font=F(34, True), fill=(235, 235, 235), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 70, H - 52), credit, font=F(24), fill=(190, 190, 190), anchor="rm"); return im
a = Image.open("nasa/PIA04995.jpg"); w, h = a.size; q = a.crop((int(.10 * w), int(.03 * h), int(.90 * w), int(.03 * h) + int(.80 * w * 9 / 16))); text(eye(q), "Built to last three months.", sol="SPIRIT   JANUARY 2004").save("out/spirit1.png")
b = Image.open("nasa/PIA12102.jpg").convert("L").rotate(13.6, resample=Image.BICUBIC, expand=True); w, h = b.size; A = np.asarray(b) > 6; rows = np.where(A.mean(1) > 0.80)[0]; print(b.size, rows.min(), rows.max()); y0, y1 = rows.min() + 10, rows.max() - 10; hh = y1 - y0; ww = int(hh * 16 / 9); q = b.crop((int(w * .30), y0, int(w * .30) + ww, y1)); text(eye(q, 0.0, 9), "It even looked under its own belly.", sol="SPIRIT   JUNE 2009", credit="Photo: NASA/JPL/USGS").save("out/spirit2.png")
c = Image.open("nasa/PIA07997.jpg"); w, h = c.size; q = c.crop((0, int(h - w * 9 / 16), w, h)); text(eye(q, 0.0, 7, lid=0.52), "It never woke up.", sol="SPIRIT   22 MARCH 2010", credit="Photo: NASA/JPL/Texas A&M/Cornell, taken in 2005. Closing eye added.").save("out/spirit3.png")
