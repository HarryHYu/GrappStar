"""What is written on the Moon pictures. Text and size from SHOTLIST.md; T = second within the shot"""
import os
from PIL import Image, ImageDraw, ImageFont
from over_window import disc
from anim import soft
SHOTS = ["mo2_throw", "mo3_yank", "mo4_empty", "mo3b_yank", "mo4b_orbit", "mo3c_yank"]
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


def mo2_throw(t, im, m): return im                                       # fourth version: the three words stand in mo3c_yank, where he feels them


def mo3_yank(t, im, m):
    if t < 1.0: return words(im, [(q, 1 - soft((t - 0.42) / 0.25)) for q in ("No water.", "No mud.", "No grip.")], 0.930, 0.056)      # goes on from mo2
    return words(im, [("Newton's third law.", show(t, 5.62, 7.35))], 0.930, 0.056)


def mo4_empty(t, im, m): return words(im, [("In real life, nobody's there to throw it anyways...", show(t, 0.30, 4.30, 0.3, 0.4))], 0.875, 0.056)


# ------------------------------------------------------------------ second version
def mo3b_yank(t, im, m): return words(im, [(q, 1 - soft((t - 0.42) / 0.25)) for q in ("No water.", "No mud.", "No grip.")], 0.930, 0.056) if t < 1.0 else im      # only mo2's words fade out



def mo3c_yank(t, im, m): return words(im, [(q, show(t, a, 4.55)) for q, a in (("No water.", 1.30), ("No mud.", 1.98), ("No grip.", 3.10))], 0.930, 0.056)


def mo4b_orbit(t, im, m):
    if t > 6.3: im = disc(im, (0.70, 0.05, 0.97, 0.55))
    a = show(t, 6.75, 11, 0.25)
    if a > 0 and "dot" in m:                                              # a thin line from the round window to the dot
        w, h = im.size; k = 2; L = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x, y = 0.835, 0.29; X, Y = m["dot"][0], m["dot"][1]; dx, dy = (X - x) * 16 / 9, Y - y; r = max((dx * dx + dy * dy) ** 0.5, 1e-6); e = 0.088 * 16 / 9 * 1.05; p = (x + dx / r * e * 9 / 16, y + dy / r * e); g = max(0.0, r - e - 0.020) / r; d.line([(p[0] * w * k, p[1] * h * k), ((p[0] + (X - x) * g) * w * k, (p[1] + (Y - y) * g) * h * k)], fill=(255, 255, 255, int(170 * a)), width=max(1, int(0.0022 * h * k))); im = Image.alpha_composite(im.convert("RGBA"), L.resize((w, h), Image.LANCZOS)).convert("RGB")
    im = words(im, [("1.68 km/s: fast enough to go round the Moon.", show(t, 6.2, 11, 0.25))], 0.876, 0.046)
    return words(im, [("It'll be back in 1 hour 48.", show(t, 7.7, 11, 0.25))], 0.930, 0.046)


VOICE = {"mo3b_yank": [(1.45, 0.35, "breath in"), (2.05, 0.60, "strains: Hnn!"), (2.70, 0.76, "strains harder, through his teeth, pitch climbs: Hnnnngggg"), (3.60, 0.15, "nothing moves for a quarter of a second, tiny: Hm?"), (3.95, 2.0, "slow motion: a very deep, stretched Oooohhh that slides up"), (5.98, 0.42, "the scream at full speed, very loud, Aaaaah, wobbles with his spinning, passes right by our ear to the right"), (6.40, 1.60, "same scream, smaller and smaller, far away to the right")], "mo4b_orbit": [(0.0, 0.9, "last tiny rest of the scream, very far")]}
