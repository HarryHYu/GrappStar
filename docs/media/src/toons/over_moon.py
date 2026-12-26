"""What is written on the Moon pictures. Text and size from SHOTLIST.md; T = second within the shot"""
import os
from PIL import Image, ImageDraw, ImageFont
from anim import soft
SHOTS = ["mo2_throw", "mo3_yank", "mo4_empty"]
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"


def words(im, parts, y, size, bold=True, gap=0.30):
    """parts = [(text, 0..1 how clearly)] in one line, in the middle; each may come at its own time and keeps its place. y and size as part of the height"""
    if not any(a > 0 for _, a in parts): return im
    w, h = im.size; k = 2 if h < 700 else 1; f = ImageFont.truetype(FONT % ("Bold" if bold else "Regular"), int(round(size * h * k))); L = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(L); g = size * h * k * gap; W = [d.textlength(t, font=f) for t, _ in parts]; x = (w * k - sum(W) - g * (len(W) - 1)) / 2
    for (t, a), l in zip(parts, W):
        if a > 0: lay = Image.new("RGBA", L.size, (0, 0, 0, 0)); q = ImageDraw.Draw(lay); q.text((x, y * h * k - (1 - a) * 0.012 * h * k), t, font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=max(1, int(round(0.0028 * h * k))), stroke_fill=(0, 0, 0, int(205 * a)), anchor="lm"); L = Image.alpha_composite(L, lay)
        x += l + g
    if k > 1: L = L.resize((w, h), Image.LANCZOS)
    return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")


def show(t, a, b, into=0.14, out=0.25): return soft((t - a) / into) * (1 - soft((t - b) / out))


def mo2_throw(t, im, m): return words(im, [("No water.", show(t, 3.90, 9)), ("No mud.", show(t, 4.62, 9)), ("No grip.", show(t, 5.50, 9))], 0.930, 0.056)


def mo3_yank(t, im, m):
    if t < 1.0: return words(im, [(q, 1 - soft((t - 0.42) / 0.25)) for q in ("No water.", "No mud.", "No grip.")], 0.930, 0.056)      # goes on from mo2
    return words(im, [("Newton's third law.", show(t, 3.70, 6.90))], 0.930, 0.038, bold=False)


def mo4_empty(t, im, m): return words(im, [("Nobody's up there to throw it anyway.", show(t, 0.70, 3.55, 0.3, 0.3))], 0.875, 0.056)
