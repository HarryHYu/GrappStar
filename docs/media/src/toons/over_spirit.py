"""What is written on the pictures of Spirit (sp1 to sp6, en2_back), and the clocks and counters that the pictures themselves need too. No Blender needed.
Every number and sentence has its source in PHOTOS.md."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
SHOTS = ["sp1_wake", "sp2_made", "sp3_happy", "sp4_stuck", "sp5_alone", "sp6_dark", "sp7_still", "en2_back", "in1_wipe", "sp2b_made", "sp1b_wake", "sp3b_happy", "sp4b_stuck", "sp5b_alone", "sp7b_still"]
BOAT = (0.43, 0.565, 0.127, 0.335)                                     # first picture of pi1b_stuck: middle of the boat, its waterline, its width, the horizon (parts of the picture)


def lin(u): return min(max(u, 0.0), 1.0)
def soft(u): u = lin(u); return u * u * (3 - 2 * u)
def fade(t, a, b, i=0.25, o=0.25): return soft((t - a) / i) * (1 - soft((t - b + o) / o))       # visible from a to b
def way(t, pts):
    """straight lines through (second, value)"""
    if t <= pts[0][0]: return pts[0][1]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b: return x + (y - x) * (t - a) / (b - a)
    return pts[-1][1]


# ---------------------------------------------------------------- the day counter. One day = one day on Mars (sol). The day of every real photo is met when it is on the picture
def day3(t): return way(t, [(0, 1), (0.3, 1), (1.20, 86), (1.35, 90), (1.90, 90), (2.20, 230), (3.3, 590), (4.6, 660), (5.55, 1871), (9, 1871)])       # hills: October 2005, tracks: day 1,871
def day4(t): return way(t, [(0, 1871), (1.0, 1886), (1.7, 1889), (3.3, 1899), (4.40, 1899), (4.401, 1925), (7, 1925)])        # got stuck from day 1,886, last try 1,899, belly 1,925
def day5(t): return way(t, [(0, 1925), (0.5, 1930), (4.0, 2145), (6.6, 2169), (8.0, 2172), (10, 2203)])                      # last ten drives: day 2,145 to 2,169
NUDGE = [4.10 + 0.25 * k + 0.05 * math.sin(k * 2.4) for k in range(10)]                                              # the ten last drives
def moved(t): return sum(soft((t - a) / 0.16) for a in NUDGE) / 10                                                     # 0 to 1 = 0 to 34 cm


# ---------------------------------------------------------------- writing
def F(s, bold=False): return ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular"), max(int(round(s)), 6))
def put(im, x, y, s, size, a=1.0, bold=False, col=(255, 255, 255), anchor="mm"):
    """x, y as parts of the picture, size in pixels of full HD, a = how visible"""
    if a <= 0.004: return im
    W, H = im.size; k = H / 1080; B = Image.new("L", im.size, 0); ImageDraw.Draw(B).text((x * W, y * H), s, font=F(size * k, bold), fill=255, anchor=anchor, stroke_width=max(1, round(5 * k))); b = B.getbbox()
    if b: g = int(26 * k) + 2; b = (max(b[0] - g, 0), max(b[1] - g, 0), min(b[2] + g, W), min(b[3] + g, H)); q = B.crop(b).filter(ImageFilter.GaussianBlur(9 * k)).point(lambda v: int(min(255, v * 1.3) * 0.62 * a)); im.paste((0, 0, 0), b, q)                       # a soft shadow, so that white can be read on white smoke
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text((x * W, y * H), s, font=F(size * k, bold), fill=(*col, 255), anchor=anchor, stroke_width=max(1, round(2 * k)), stroke_fill=(0, 0, 0, 190))
    if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    im.paste(L.convert("RGB"), (0, 0), L.getchannel("A")); return im
def line(im, s, a=1.0, y=0.855, size=58): return put(im, 0.5, y, s, size, a)
def shade(im, a, y0=0.58, y1=0.78, k=0.74):
    """the lower third gets darker, softly, so that white writing can be read on white suits and white smoke"""
    if a <= 0.004: return im
    W, H = im.size; q = Image.fromarray(np.array([[int(255 * k * a * soft((y / H - y0) / (y1 - y0)))] for y in range(H)], np.uint8)).resize((W, H)); im.paste((0, 0, 0), (0, 0), q); return im
def hud(im, day=None, a=1.0, col=(235, 235, 235), size=44):
    put(im, 0.066, 0.088, "SPIRIT", 46, a * 0.9, True, (235, 235, 235), "lm")                          # large enough to be read on a phone
    return put(im, 0.066, 0.153, "DAY {:,}".format(int(day)), size * 1.5, a, True, col, "lm") if day is not None else im
def credit(im, s, a=1.0, size=26): return put(im, 0.945, 0.952, s, size, a * 0.9, col=(205, 205, 205), anchor="rm")


def sp1_wake(t, im, m):
    a = soft((t - 1.0) / 0.5); hud(im, None, a); put(im, 0.066, 0.147, "a Mars rover", 46, a, anchor="lm")                    # what it is, for someone who has never heard the name
    line(im, "MARS, JANUARY 2004", fade(t, 0.1, 3.4, 0.2), size=72); line(im, "Five years from now, it gets stuck.", fade(t, 4.3, 7.4), size=72); return credit(im, "Photo: NASA/JPL/Cornell", a)


CUT2 = [0.0, 1.15, 2.30, 3.75, 5.30, 6.80]                         # hands, many people, rocket, space, landing, the rover on the floor
def money(t): return int(round(1.08e9 * (1 - (1 - lin((t - 6.85) / 0.75)) ** 3) / 1e3) * 1e3) if t < 7.6 else 1080000000
def sp2_made(t, im, m):
    c = [i for i, a in enumerate(CUT2) if t >= a][-1]; shade(im, soft(t / 0.2) if c < 2 else 1.0 if c == 2 else 0.0); line(im, "Before all that: 3 years of work", fade(t, 0.10, 2.30, 0.2, 0.05), size=72); line(im, "10 JUNE 2003", fade(t, 2.34, 3.75, 0.12, 0.05), size=72); line(im, "487 million km", fade(t, 3.9, 5.30, 0.15, 0.05))
    if c == 4: line(im, "Landing in airbags.", fade(t, 5.40, 6.80, 0.12, 0.05))
    if c == 5: put(im, 0.5, 0.80, "${:,}".format(money(t)), 104, 1, True); put(im, 0.5, 0.885, "for two rovers, driving included", 50, soft((t - 6.95) / 0.25))
    return credit(im, ["Photo: NASA/KSC", "Photo: NASA/KSC", "Photo: NASA/KSC", "recreated", "recreated", "Photo: NASA/KSC"][c])


def sp3_happy(t, im, m):
    d = day3(t); g = soft((t - 1.30) / 0.15) * (1 - soft((t - 2.00) / 0.35)); hud(im, d, 1 - soft((t - 5.5) / 0.35), tuple(int(235 + (q - 235) * g) for q in (90, 255, 120)), 44 + 24 * g)          # three months are over: the counter stops at 90 and stands large
    line(im, "Built to last three months.", fade(t, 0.15, 3.0, 0.2))
    if 5.7 <= t: line(im, "Five years later, it was still going.", fade(t, 6.2, 9.4))
    return credit(im, "recreated" if t < 3.3 else "Photo: NASA/JPL-Caltech/Cornell Univ." if t < 4.6 else "Photo: NASA/JPL-Caltech" if t < 5.7 else "Photo: NASA/JPL/Texas A&M/Cornell, edited")


# ---------------------------------------------------------------- the photo under its belly (sp4): places in the photo, in heights of the photo as film_spirit.py cuts it (4235 x 861 points)
LONG = 4235 / 861
ROCK = [(1.76, 0.470), (1.86, 0.443), (1.95, 0.416), (2.04, 0.380), (2.12, 0.338), (2.19, 0.282), (2.25, 0.240), (2.305, 0.203), (2.355, 0.186), (2.405, 0.208), (2.45, 0.262), (2.50, 0.316), (2.55, 0.372), (2.60, 0.424), (2.66, 0.480)]
BELLY = ([(1.62, 0.212), (1.72, 0.212), (1.80, 0.224), (1.90, 0.194), (2.00, 0.208), (2.10, 0.212), (2.20, 0.206), (2.27, 0.180)], [(2.44, 0.176), (2.50, 0.188), (2.60, 0.204), (2.70, 0.214), (2.80, 0.202), (2.90, 0.184), (3.00, 0.206), (3.08, 0.216)])
def under(t, x, y):
    """a place in the photo -> part of the picture. The same movement as in film_spirit.sp4_stuck, so that lines stay on the things"""
    s = t - 4.4; g = math.radians(1.2 * math.sin(s * 0.9) - 1); dx, dy = (x - LONG * (0.40 + 0.10 * soft(s / 2.8))) / 1.78, (y - 0.5) / 1.78; return 0.5 + math.cos(g) * dx + math.sin(g) * dy, 0.5 + (math.cos(g) * dy - math.sin(g) * dx) * 16 / 9
def curve(p, n=10):
    """a soft line through the points"""
    q = [p[0], *p, p[-1]]; r = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(n): u = k / n; r.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
    return r + [p[-1]]
def outline(im, t, p, a, col, upto=1.0):
    """a thin light line with a soft glow along an edge in the photo; upto = how much of it is drawn"""
    if a <= 0.004 or upto <= 0.01: return im
    W, H = im.size; q = curve(p); q = [under(t, *v) for v in q[:max(2, int(math.ceil(len(q) * upto)))]]; b = Image.new("L", (2 * W, 2 * H), 0); d = ImageDraw.Draw(b); d.line([(x * 2 * W, y * 2 * H) for x, y in q], fill=255, width=max(2, round(7 * H / 1080)), joint="curve"); b = b.resize((W, H), Image.LANCZOS)
    g = b.filter(ImageFilter.GaussianBlur(7 * H / 1080)).point(lambda v: int(min(255, v * 1.6) * 0.45)); im.paste(col, (0, 0), ImageChops.lighter(b, g).point(lambda v: int(v * a * 0.92))); return im


def ruler(im, x, a):
    """a small ruler that grows with him: 0 to 34 cm, a mark every ten"""
    if a <= 0.004: return im
    W, H = im.size; k = 2; b = Image.new("L", (W * k, H * k), 0); d = ImageDraw.Draw(b); u = 0.0062 * W * k; x0 = 0.5 * W * k - 17 * u; y = 0.806 * H * k; h = H * k / 1080
    d.line([(x0, y), (x0 + 34 * u, y)], fill=95, width=round(3 * h)); d.line([(x0, y), (x0 + x * u, y)], fill=255, width=round(7 * h))
    for c in (0, 10, 20, 30, 34): d.line([(x0 + c * u, y - 10 * h), (x0 + c * u, y + 10 * h)], fill=255 if x >= c - 0.3 else 95, width=round(4 * h))
    b = b.resize((W, H), Image.LANCZOS); im.paste((0, 0, 0), (0, 0), b.filter(ImageFilter.MaxFilter(2 * max(1, round(3 * H / 1080)) + 1)).filter(ImageFilter.GaussianBlur(3 * H / 1080)).point(lambda v: int(min(255, v * 2) * 0.7 * a))); im.paste((255, 255, 255), (0, 0), b.point(lambda v: int(v * a))); return im


def sp4_stuck(t, im, m):
    if t > 4.4:                                                        # NASA on this place: the dark triangle is a rock that touches, or nearly touches, the belly
        warm, cool = (255, 206, 120), (190, 225, 255); a, b = soft((t - 4.60) / 0.2), soft((t - 4.90) / 0.2)
        for p in BELLY: outline(im, t, p, a, cool, soft((t - 4.60) / 0.40))
        outline(im, t, ROCK, b, warm, soft((t - 4.90) / 0.45)); put(im, *under(t, 2.66, 0.125), "its belly", 50, a, True, cool); put(im, *under(t, 2.31, 0.40), "a rock", 58, b, True, warm)
    hud(im, day4(t)); line(im, "Then it got stuck.", fade(t, 2.35, 4.40, 0.25, 0.05)); line(im, "It looked under its belly: maybe stuck on a rock.", fade(t, 4.65, 7.4)); return credit(im, "Photos: NASA/JPL-Caltech, flying sand recreated" if t < 4.4 else "Photo: NASA/JPL/USGS")


def sp5_alone(t, im, m):
    hud(im, day5(t)); a = fade(t, 4.0, 7.55); line(im, "On its last ten drives it finally moved.", a, 0.862); ruler(im, 34 * moved(t), a); put(im, 0.5, 0.745, "%d cm" % round(34 * moved(t)), 92, a, True); line(im, "Then winter came: too little sun.", fade(t, 7.8, 10.4, 0.4)); return credit(im, "Photo: NASA/JPL-Caltech, light and shadows recreated")


def sp6_dark(t, im, m):
    hud(im, 2210, 1 - soft((t - 2.5) / 0.4)); line(im, "Its last message: 22 March 2010", fade(t, 0.1, 2.5, 0.25, 0.4)); credit(im, "Photo: NASA/JPL-Caltech/Cornell University, sun recreated", 1 - soft((t - 2.5) / 0.4))
    put(im, 0.5, 0.47, "\u201cSpirit?\u201d", 50, fade(t, 3.45, 6.75, 0.3)); return put(im, 0.5, 0.56, "NASA kept trying for over a year.", 42, fade(t, 3.95, 6.75, 0.3), col=(200, 200, 200))


def sp7_still(t, im, m):
    line(im, "It is still up there.", fade(t, 0.8, 4.6, 0.4, 0.3)); line(im, "So how do you pull yourself out?", fade(t, 6.25, 8.75, 0.3, 0.3)); return credit(im, "recreated", fade(t, 0.8, 8.75, 0.5, 0.3), size=36)


# ---------------------------------------------------------------- the short start of the fourth version. Most pictures are the finished ones of the long one, join.py takes them out (RECUT); here only what is written on them, with its own clocks
CUT2B = [0.0, 0.75, 1.625, 3.25, 4.625]                            # hands, many people, the finished rover and its price, rocket, landing
def sp2b_made(t, im, m):
    c = [i for i, a in enumerate(CUT2B) if t >= a - 1e-6][-1]; shade(im, [soft(t / 0.2), 1.0, 0.0, 1.0, 0.0][c]); line(im, "3 years of work", fade(t, 0.08, 1.625, 0.15, 0.04), size=72); line(im, "10 JUNE 2003", fade(t, 3.29, 4.625, 0.10, 0.04), size=72)
    if c == 2: u = 1 - (1 - lin((t - 1.67) / 0.6)) ** 3; put(im, 0.5, 0.80, "${:,}".format(1080000000 if u >= 1 else int(round(1.08e9 * u / 1e3) * 1e3)), 104, 1, True); put(im, 0.5, 0.885, "for two rovers, driving included", 50, soft((t - 1.72) / 0.2))
    if c == 4: line(im, "Landing in airbags.", fade(t, 4.68, 6.0, 0.12, 0.06))
    return credit(im, "recreated" if c == 4 else "Photo: NASA/KSC")


def sp1b_wake(t, im, m):
    a = soft((t - 1.0) / 0.5); hud(im, None, a); put(im, 0.066, 0.147, "a Mars rover", 46, a, anchor="lm"); line(im, "MARS, JANUARY 2004", fade(t, 0.1, 5.2, 0.2), size=72); return credit(im, "Photo: NASA/JPL/Cornell", a)


def day3b(t): return way(t, [(0, 1), (0.3, 1), (1.20, 86), (1.35, 90), (1.90, 90), (2.125, 590), (2.85, 660), (3.50, 1871), (9, 1871)])
def sp3b_happy(t, im, m):
    g = soft((t - 1.30) / 0.15) * (1 - soft((t - 1.90) / 0.25)); hud(im, day3b(t), 1 - soft((t - 3.35) / 0.25), tuple(int(235 + (q - 235) * g) for q in (90, 255, 120)), 44 + 24 * g)
    line(im, "Built to last three months.", fade(t, 0.15, 2.85, 0.2)); line(im, "Five years later, it was still going.", fade(t, 3.62, 6.2))
    return credit(im, "recreated" if t < 2.12 else "Photo: NASA/JPL-Caltech/Cornell Univ." if t < 2.87 else "Photo: NASA/JPL-Caltech" if t < 3.58 else "Photo: NASA/JPL/Texas A&M/Cornell, edited")


def sp4b_stuck(t, im, m):
    q = t + 9 / 24; hud(im, day4(q)); line(im, "Then it got stuck.", fade(q, 2.35, 4.60, 0.25, 0.05)); return credit(im, "Photos: NASA/JPL-Caltech, flying sand recreated")


def shut(im, u):
    """its eye closes for good: the same lids as in film_spirit.Eye.see, over a finished picture"""
    if u <= 0.004: return im
    W, H = im.size; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x, y = (x + 0.5 - W / 2) / (W / 2), (y + 0.5 - H / 2) / (H / 2); c = 1 - x ** 2; top = -1.75 + 1.98 * u + 0.52 * (1 - c) * u * (1.25 - u) + 0.10 * c * u ** 6; bot = 1.75 - 1.40 * u - 0.34 * (1 - c) * u * (1.25 - u) + 0.10 * c * u ** 6; s = 0.055 + 0.10 * (1 - u)
    k = np.clip((y - top) / s * 0.5 + 0.5, 0, 1) * np.clip((bot - y) / s * 0.5 + 0.5, 0, 1); k = k * k * (3 - 2 * k) * (1 - soft((u - 0.80) / 0.20)); im.paste(Image.fromarray((np.asarray(im, np.float32) * k[..., None] + 0.5).astype(np.uint8)), (0, 0)); return im
def day5b(t): return way(t, [(0, 1899), (0.1, 1899), (2.0, 2145), (4.6, 2169), (9, 2169)])
def sp5b_alone(t, im, m):
    q = t + 2.0; shut(im, soft((t - 4.62) / 0.30)); b = 1 - soft((t - 4.62) / 0.28); hud(im, day5b(t), b); a = fade(t, 1.95, 9, 0.25) * b; line(im, "On its last ten drives it finally moved.", a, 0.862); ruler(im, 34 * moved(q), a); put(im, 0.5, 0.745, "%d cm" % round(34 * moved(q)), 92, a, True); return credit(im, "Photo: NASA/JPL-Caltech, light and shadows recreated", b)


def sp7b_still(t, im, m): line(im, "It is still up there.", fade(t, 0.55, 2.10, 0.25, 0.2)); line(im, "So how do you pull yourself out?", fade(t, 2.35, 4.80, 0.25, 0.25)); return credit(im, "recreated", fade(t, 0.55, 4.80, 0.4, 0.25), size=36)


def en2_back(t, im, m): return im
def in1_wipe(t, im, m): return im
