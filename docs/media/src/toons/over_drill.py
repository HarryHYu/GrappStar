"""What is written on the two drill shots"""
from PIL import Image, ImageDraw, ImageFont
SHOTS = ["ea6_drill", "ea8_up"]; D = "/usr/share/fonts/truetype/liberation/LiberationSans-"


def say(im, t, a, b, text, x, y, size, bold=True, anchor="mm"):
    """text from second a to b, soft in and out. x, y: parts of the picture, size: part of its height"""
    u = min(max((t - a) / 0.30, 0), max((b - t) / 0.30, 0), 1)
    if u <= 0: return im
    W, H = im.size; f = ImageFont.truetype(D + ("Bold" if bold else "Regular") + ".ttf", max(int(H * size), 8)); L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).multiline_text((x * W, y * H + (1 - u) * 0.008 * H), text, font=f, fill=(255, 255, 255, int(255 * u)), anchor=anchor, align="center", stroke_width=max(1, round(H * 0.0032)), stroke_fill=(20, 14, 10, int(235 * u)), spacing=H * 0.012); return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")


def ea6_drill(t, im, m):
    im = say(im, t, 7.9, 11.9, "Drills in by itself: 9 to 15 seconds.", 0.5, 0.855, 0.056)
    im = say(im, t, 12.5, 16.3, "The rope tugs gently to help.", 0.5, 0.855, 0.056)
    return say(im, t, 17.0, 20.2, "A good day. By our sums it often stops early,\nand that is what we test next.", 0.5, 0.835, 0.042, False)


def ea8_up(t, im, m): return say(im, t, 1.1, 4.8, "Then it lets go.", 0.5, 0.855, 0.056)
