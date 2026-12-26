"""What is written on the pictures of the pirate and the cart"""
from PIL import Image, ImageDraw, ImageFont
SHOTS = ["pi1_stuck", "pi3_pull", "ca1_cart"]
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def line(im, t, text, a, b, x, y, size=0.060):
    """text from second a to b, its middle at x, y (parts of width and height); it fades in quickly and rises a little"""
    if not a <= t <= b: return im
    W, H = im.size; u = min((t - a) / 0.20, 1); u = u * u * (3 - 2 * u); v = min((b - t) / 0.15, 1); al = int(255 * min(u, v)); f = ImageFont.truetype(FONT, max(int(H * size), 8)); la = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(la)
    d.multiline_text((x * W, (y + 0.014 * (1 - u)) * H), text, font=f, fill=(255, 255, 255, al), anchor="mm", align="center", spacing=int(H * 0.012), stroke_width=max(1, round(H * 0.0032)), stroke_fill=(18, 24, 34, al)); return Image.alpha_composite(im.convert("RGBA"), la).convert("RGB")


def pi1_stuck(t, im, m): return line(im, t, "Sailors solved this\nages ago.", 1.60, 9.0, 0.815, 0.20)
def pi3_pull(t, im, m): return line(im, t, "It's called kedging.", 2.05, 4.30, 0.800, 0.20)
def ca1_cart(t, im, m): return line(line(im, t, "Works on land too.", 2.75, 5.70, 0.740, 0.13), t, "Mostly.", 9.05, 10.45, 0.740, 0.13)
