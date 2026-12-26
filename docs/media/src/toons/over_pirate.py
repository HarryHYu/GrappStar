"""What is written on the pictures of the pirate and the cart"""
from PIL import Image, ImageDraw, ImageFont
SHOTS = ["pi1b_stuck", "pi3_pull", "ca1_cart"]
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def line(im, t, text, a, b, x, y, size=0.060):
    """text from second a to b, its middle at x, y (parts of width and height); it fades in quickly and rises a little"""
    if not a <= t <= b: return im
    W, H = im.size; u = min((t - a) / 0.20, 1); u = u * u * (3 - 2 * u); v = min((b - t) / 0.15, 1); al = int(255 * min(u, v)); f = ImageFont.truetype(FONT, max(int(H * size), 8)); la = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(la)
    d.multiline_text((x * W, (y + 0.014 * (1 - u)) * H), text, font=f, fill=(255, 255, 255, al), anchor="mm", align="center", spacing=int(H * 0.012), stroke_width=max(1, round(H * 0.0032)), stroke_fill=(18, 24, 34, al)); return Image.alpha_composite(im.convert("RGBA"), la).convert("RGB")


def pi1b_stuck(t, im, m): return line(line(im, t, "Same problem,\nno wind.", 0.55, 2.45, 0.815, 0.20), t, "Sailors have\na trick for that.", 3.60, 9.0, 0.815, 0.20)
def pi3_pull(t, im, m): return line(im, t, "It's called kedging.", 2.05, 4.30, 0.800, 0.20)
def ca1_cart(t, im, m): return line(line(line(im, t, "Does it work on land?", 2.75, 5.70, 0.740, 0.13), t, "Works on land too.", 7.75, 8.95, 0.740, 0.13), t, "Mostly.", 9.05, 10.45, 0.740, 0.13)


# his voice: second, how long, what (the mouth in the picture moves with it)
VOICE = {"pi1b_stuck": [(1.32, 0.60, "breathes in deeply through the nose, cheeks fill"), (2.18, 0.72, "blows hard, pfffff, gets weaker, lips flutter at the end"), (3.02, 0.70, "pants, two short breaths, out at 3.05 and 3.40"), (4.14, 0.26, "Hm? (mouth shut, goes up)"), (4.76, 0.34, "Ha! (pleased, he has an idea)")]}
