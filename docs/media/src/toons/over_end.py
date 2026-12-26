"""What is written on the pictures of film_end.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SHOTS = ["en1_size", "en3_card", "en4_anchor", "en4b_anchor"]
# second, seconds long, what: his voice. All of it sounds from inside the helmet (dull, near)
VOICE = {"en4b_anchor": [(0.15, 0.15, "short grunt, pushes the flag in"), (0.65, 0.15, "short grunt"), (1.12, 0.18, "longer grunt, last push"), (1.75, 0.45, "pleased: Aaah"), (2.50, 3.45, "hums the shanty, one beat every 0.46 s, very pleased with himself; stops in the middle of a note at 5.95"), (6.40, 0.30, "Hm?"), (7.10, 0.20, "gasps"), (7.42, 0.58, "Noooo! to us, full voice; cut off dead at 8.00"), (8.12, 0.42, "the same Noooo, slow and deep like slow motion"), (8.54, 1.30, "full speed: scream comes at us, past the camera at 8.75, then falls in pitch and gets smaller behind us")]}
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"

LINE = ""                                                            # the free line for the student: write it here, it comes at the bottom of the card. Empty = nothing is shown
PHOTOS = ("NASA/JPL/Cornell,  NASA/KSC,  NASA/JPL-Caltech,  NASA/JPL-Caltech/Cornell University,", "NASA/JPL/Texas A&M/Cornell,  NASA/JPL/USGS.  Some photos were edited.")          # the single credits of the photos in act 1, see PHOTOS.md


def f(h, px, bold=False): return ImageFont.truetype(FONT % ("Bold" if bold else "Regular"), max(6, int(round(px * h / 1080))))
def show(t, a, b, i=0.25, o=0.25): return max(0.0, min(1.0, (t - a) / i, (b - t) / o))


def write(im, items, shade=0.0, edge=(18, 20, 24), ink=None):
    """items: (x, y, text, pixels in full HD, bold, how visible 0..1, anchor). White, dark edge, a soft shadow under it"""
    W, H = im.size; L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); hit = False; B = Image.new("L", im.size, 0); b = ImageDraw.Draw(B)
    for x, y, s, px, bold, a, an in items:
        if a <= 0: continue
        hit = True; w = max(1, round(px / 17 * H / 1080)); q = int(255 * a)
        if ink: d.text((x * W, y * H), s, font=f(H, px, bold), fill=(*ink, q), anchor=an); continue          # dark on a light studio: no edge, no shadow
        d.text((x * W, y * H), s, font=f(H, px, bold), fill=(255, 255, 255, q), anchor=an, stroke_width=w, stroke_fill=(*edge, q)); b.text((x * W, y * H), s, font=f(H, px, bold), fill=int(255 * shade * a), anchor=an, stroke_width=w * 5, stroke_fill=int(255 * shade * a))
    if not hit: return im
    if shade: im = Image.composite(Image.new("RGB", im.size, (18, 20, 24)), im, B.filter(ImageFilter.GaussianBlur(16 * H / 1080)))
    im = im.convert("RGBA"); im.alpha_composite(L); return im.convert("RGB")


INK = (30, 33, 40)
NEXT = ("Next:", "Fire it for real.", "Drill into real soil.", "Teach it to see.")      # comes in line by line, bottom right, under the man


def en1_size(t, im, m):
    W, H = im.size; a = show(t, 1.5, 3.55)
    if a > 0 and "nose" in m:                                       # the length, above the dart
        x0, x1 = m["nose"][0], m["tail"][0]; y = min(m["top"][1], m["nose"][1]) - 0.085; L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); q = int(255 * a); g = min(1, (t - 1.5) / 0.4); c = (x0 + x1) / 2; x0, x1 = c + (x0 - c) * g, c + (x1 - c) * g
        for w, col in ((5, (*INK, q)),):
            k = max(1, round(w * H / 1080)); e = 0.018 + (0.0025 if w == 9 else 0); d.line((x0 * W, y * H, x1 * W, y * H), fill=col, width=k); [d.line((x * W, (y - e) * H, x * W, (y + e) * H), fill=col, width=k) for x in (x0, x1)]
        im = im.convert("RGBA"); im.alpha_composite(L); im = write(im.convert("RGB"), [(c, y - 0.052, "16 cm", 64, True, a, "mm")], ink=INK)
    p, q0, q = show(t, 0.5, 4.6), show(t, 5.3, 7.9, 0.3, 0.2), show(t, 8.15, 10.2, 0.2, 0.25)                 # too weak; then it grows (8.15): bigger rover, bigger anchor; then room for the list
    return write(im, [(0.5, 0.865, "This is a small prototype.", 54, True, p, "mm"), (0.5, 0.930, "We're building it now. Nothing has been fired yet.", 50, True, p, "mm"), (0.5, 0.900, "This one is far too weak for Spirit.", 54, True, q0, "mm"), (0.5, 0.900, "Bigger rover, bigger anchor.", 58, True, q, "mm")] + [(0.605, 0.700 + 0.055 * j, l, 52 if j == 0 else 44, True, show(t, 10.2 + 0.3 * j, 99), "lm") for j, l in enumerate(NEXT)], ink=INK)


def en3_card(t, im, m):
    b = show(t, 5.55, 99, 0.35); k = 1 - b; a, c, e = show(t, 0.25, 99, 0.5) * k, show(t, 0.75, 99, 0.5) * k, show(t, 1.1, 99, 0.5) * k; W, H = im.size
    r = [(0.5, 0.235, "GRAPPSTAR", 128, True, a, "mm"), (0.5, 0.435, "Animation: computer pictures of our real design.", 50, False, c, "mm"), (0.5, 0.505, "Nothing has been fired yet.", 50, True, c, "mm"), (0.5, 0.665, "Photos: courtesy NASA", 50, False, e, "mm"), (0.5, 0.732, PHOTOS[0], 36, False, e * 0.8, "mm"), (0.5, 0.772, PHOTOS[1], 36, False, e * 0.8, "mm"), (0.5, 0.885, LINE, 44, False, e if LINE else 0, "mm")]
    im = write(im, r, edge=(0, 0, 0)); u = min(1.0, max(0.0, (t - 0.45) / 0.7)); u = 1 - (1 - u) ** 3; w = 0.075 * u; v = int(255 * k)
    if w > 0.001: ImageDraw.Draw(im).rectangle(((0.5 - w) * W, 0.336 * H, (0.5 + w) * W, 0.341 * H), fill=(v, int(v * 0.416), int(v * 0.075)))
    return im


def en4_anchor(t, im, m):
    if t >= 9.5: im = Image.new("RGB", im.size, (0, 0, 0))
    return write(im, [(0.30, 0.085, "1 hour 48 minutes later", 60, True, show(t, 0.15, 2.5), "mm"), (0.30, 0.085, "One lap of the Moon at 1.68 km/s. Strong guy.", 44, True, show(t, 7.7, 9.9, 0.25, 0.12), "mm")], 0.0)


def en4b_anchor(t, im, m):
    f_ = round(t * 24) - 194                                         # the white picture of the blow and what is left of it
    if 0 <= f_ < 3: im = Image.blend(im, Image.new("RGB", im.size, (255, 252, 244)), (0.94, 0.42, 0.14)[f_])
    if t >= 10.4: im = Image.new("RGB", im.size, (0, 0, 0))
    return write(im, [(0.30, 0.085, "1 hour 48 minutes later", 60, True, show(t, 0.10, 2.7), "mm"), (0.30, 0.095, "Right on time.", 76, True, show(t, 9.05, 10.92, 0.2, 0.12), "mm")], 0.0)
