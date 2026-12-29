"""What is written on bu4_title: each steel letter of the column opens into its word. Needs no Blender. Places and times are film_title's (COL_X .. CAP, leaves, lands), kept here as numbers because Blender is not there: check() in film_title compares them.
Font: Anton (SIL Open Font License, fonts/Anton-OFL.txt)."""
import os, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import beat, dance as DN
HERE = os.path.dirname(os.path.abspath(__file__)); SHOTS = ["bu4_title"]; B = beat.BEAT
WORDS = ("Ground", "Retaining", "Anchor", "Projectile", "Placed", "Self", "Tensioning", "Auger", "Rig")
COL_X, COL_Y, ROW, CAP = 0.050, 0.046, 0.0965, 0.080; SMALL = 0.066      # SMALL: capital height of the written part                     # as in film_title.py
AFTER = dict(G=0.55, R=0.55, A=0.60, P=0.55, S=0.55, T=0.54)             # width of the letters there, times 0.84
def lands(k): return beat.lock(k) - 0.26 / 24
@functools.lru_cache(8)
def font(h):
    """so big that a capital is h pixels high"""
    p = os.path.join(HERE, "fonts", "Anton-Regular.ttf"); f = ImageFont.truetype(p, 200); b = f.getbbox("H"); return ImageFont.truetype(p, max(8, round(200 * h / (b[3] - b[1]))))
def out(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3


def light(im, x, y, w, h, a):
    """the steel letter in this box lights up for a moment: no star, no rays, only its own steel brighter"""
    q = Image.new("L", im.size, 0); ImageDraw.Draw(q).rectangle((x, y, x + w, y + h), fill=int(255 * a)); q = q.filter(ImageFilter.GaussianBlur(0.10 * h))
    return Image.composite(im.point(lambda v: min(255, int(v * 1.9 + (18 if v > 40 else 0)))), im, q)


SPOKEN = (10, 12)                                                        # the voice says the name when the last word stands: GRAPP for two beats from here, STAR for two beats from there (say.py)
def bu4_title(t, im, m):
    W, H = im.size; k_ = [k for k in range(9) if t > lands(k)]
    if not k_: return im
    f = font(SMALL * H); mask = Image.new("L", im.size, 0); d = ImageDraw.Draw(mask); T = DN.LAND + t; glow = [Image.new("L", im.size, 0), Image.new("L", im.size, 0)]
    for k in k_:
        w = WORDS[k][1:]; x = COL_X * W + (0.30 + AFTER[WORDS[k][0]] / 2) * 0.84 * CAP * H + 0.016 * H; y = (COL_Y + ROW * k + CAP) * H; sw = DN.swing(round(T, 5), DN.LAND + lands(k), k); x += 0.0075 * H * max(sw, -0.4) + 0.0012 * H * DN.tremble(T, k)[0]; y += 0.0012 * H * DN.tremble(T, k)[1]; u = out((t - lands(k) + 0.025) / 0.065); n = d.textlength(w, font=f)
        one = Image.new("L", im.size, 0); ImageDraw.Draw(one).text((x, y), w, font=f, fill=255, anchor="ls"); cut = Image.new("L", im.size, 0); ImageDraw.Draw(cut).rectangle((x - 0.004 * H, 0, x + (n + 0.02 * H) * u, H), fill=255); one = Image.composite(one, Image.new("L", im.size, 0), cut); mask.paste(255, (0, 0), one); glow[k % 2].paste(255, (0, 0), one)
    im = im.copy()
    big = lambda q: ImageChops.add(q.filter(ImageFilter.GaussianBlur(0.010 * H)), q.filter(ImageFilter.GaussianBlur(0.030 * H)))
    dark = mask.filter(ImageFilter.GaussianBlur(0.012 * H)).point(lambda q: min(255, int(q * 1.5))); im = Image.composite(Image.new("RGB", im.size, (4, 5, 7)), im, dark.point(lambda q: int(q * 0.80))); im = Image.composite(Image.new("RGB", im.size, (240, 243, 248)), im, mask)
    for j, col in enumerate(((40, 130, 255), (255, 110, 30))):           # the words glow on the beat, every other one in blue and in orange, never brighter than the writing itself
        e = min(DN.side(T, j), 1.2)
        if e > 0.03 and glow[j].getbbox(): q = big(glow[j]).point(lambda v: int(min(v * 1.15 * e, 255))); q = ImageChops.subtract(q, mask); im = ImageChops.screen(im, Image.merge("RGB", [q.point(lambda v, c=c: v * c // 255) for c in col]))
    for k in k_:                                                         # each letter lights up as it locks, for three pictures: on the whole beats fully, between them less
        n = int((t - lands(k)) * 24 + 1e-6)
        if n < 3: im = light(im, COL_X * W - 0.004 * H, (COL_Y + ROW * k) * H, AFTER[WORDS[k][0]] * 0.84 * CAP * H + 0.030 * H, CAP * H, (1.0, 0.7, 0.35)[n] * (1.0 if k % 2 == 0 else 0.6))
        a = t - B * SPOKEN[k > 4] + 0.5 / 24                             # and again while the voice says it: first G R A P P, then S T A R
        if 0 <= a < 1.4: im = light(im, COL_X * W - 0.004 * H, (COL_Y + ROW * k) * H, AFTER[WORDS[k][0]] * 0.84 * CAP * H + 0.030 * H, CAP * H, 0.9 * 2.718 ** (-a / 0.42))
    return im
