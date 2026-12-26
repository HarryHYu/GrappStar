"""What is written on the pictures of Spirit (sp1 to sp6, en2_back), and the clocks and counters that the pictures themselves need too. No Blender needed.
Every number and sentence has its source in PHOTOS.md."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SHOTS = ["sp1_wake", "sp2_made", "sp3_happy", "sp4_stuck", "sp5_alone", "sp6_dark", "sp7_still", "en2_back"]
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
def hud(im, day=None, a=1.0, col=(235, 235, 235), size=44):
    put(im, 0.066, 0.088, "SPIRIT", 46, a * 0.9, True, (235, 235, 235), "lm")                          # large enough to be read on a phone
    return put(im, 0.066, 0.153, "DAY {:,}".format(int(day)), size * 1.5, a, True, col, "lm") if day is not None else im
def credit(im, s, a=1.0): return put(im, 0.945, 0.952, s, 26, a * 0.9, col=(205, 205, 205), anchor="rm")


def sp1_wake(t, im, m):
    a = soft((t - 1.0) / 0.5); hud(im, None, a); put(im, 0.066, 0.147, "a Mars rover", 46, a, anchor="lm")                    # what it is, for someone who has never heard the name
    line(im, "MARS, JANUARY 2004", fade(t, 0.1, 3.4, 0.2), size=72); line(im, "Five years from now, it gets stuck.", fade(t, 4.3, 7.4), size=72); return credit(im, "Photo: NASA/JPL/Cornell", a)


CUT2 = [0.0, 1.15, 2.30, 3.75, 5.30, 6.80]                         # hands, many people, rocket, space, landing, the rover on the floor
def money(t): return int(round(1.08e9 * (1 - (1 - lin((t - 6.85) / 0.75)) ** 3) / 1e3) * 1e3) if t < 7.6 else 1080000000
def sp2_made(t, im, m):
    c = [i for i, a in enumerate(CUT2) if t >= a][-1]; line(im, "3 years of work", fade(t, 0.15, 2.30, 0.2, 0.05)); line(im, "10 JUNE 2003", fade(t, 2.42, 3.75, 0.15, 0.05)); line(im, "487 million km", fade(t, 3.9, 5.30, 0.15, 0.05))
    if c == 4: line(im, "Landing, wrapped in airbags.", fade(t, 5.40, 6.80, 0.12, 0.05))
    if c == 5: put(im, 0.5, 0.80, "${:,}".format(money(t)), 104, 1, True); put(im, 0.5, 0.880, "for two rovers, all years of driving included", 40, soft((t - 7.45) / 0.25))
    return credit(im, ["Photo: NASA/KSC", "Photo: NASA/KSC", "Photo: NASA/KSC", "recreated", "recreated", "Photo: NASA/KSC"][c])


def sp3_happy(t, im, m):
    d = day3(t); g = soft((t - 1.30) / 0.15) * (1 - soft((t - 2.00) / 0.35)); hud(im, d, 1 - soft((t - 5.5) / 0.35), tuple(int(235 + (q - 235) * g) for q in (90, 255, 120)), 44 + 24 * g)          # three months are over: the counter stops at 90 and stands large
    line(im, "Built to last three months.", fade(t, 0.15, 3.0, 0.2))
    if 5.7 <= t: line(im, "It lasted six years.", fade(t, 6.3, 9.4))
    return credit(im, "recreated" if t < 3.3 else "Photo: NASA/JPL-Caltech/Cornell Univ." if t < 4.6 else "Photo: NASA/JPL-Caltech" if t < 5.7 else "Photo: NASA/JPL/Texas A&M/Cornell, edited")


def sp4_stuck(t, im, m):
    hud(im, day4(t)); line(im, "Then it got stuck.", fade(t, 2.35, 4.40, 0.25, 0.05)); line(im, "It even looked under its own belly.", fade(t, 4.75, 7.4)); return credit(im, "Photos: NASA/JPL-Caltech, flying sand recreated" if t < 4.4 else "Photo: NASA/JPL/USGS")


def sp5_alone(t, im, m):
    hud(im, day5(t)); a = fade(t, 4.0, 7.55); line(im, "On its last ten drives it finally moved.", a); put(im, 0.5, 0.755, "%d cm" % round(34 * moved(t)), 92, a, True); line(im, "Then winter came.", fade(t, 7.8, 10.4, 0.4)); return credit(im, "Photo: NASA/JPL-Caltech, light and shadows recreated")


def sp6_dark(t, im, m):
    hud(im, 2210, 1 - soft((t - 2.5) / 0.4)); line(im, "22 MARCH 2010", fade(t, 0.1, 2.5, 0.25, 0.4)); credit(im, "Photo: NASA/JPL-Caltech/Cornell University, sun recreated", 1 - soft((t - 2.5) / 0.4))
    put(im, 0.5, 0.47, "\u201cSpirit?\u201d", 50, fade(t, 3.45, 6.75, 0.3)); return put(im, 0.5, 0.56, "NASA kept trying for over a year.", 42, fade(t, 3.95, 6.75, 0.3), col=(200, 200, 200))


def sp7_still(t, im, m):
    line(im, "It is still up there.", fade(t, 1.0, 3.35, 0.4, 0.3)); line(im, "Nobody could go and pull it out.", fade(t, 3.5, 6.1, 0.3, 0.3)); line(im, "So how do you pull yourself out?", fade(t, 6.25, 8.75, 0.3, 0.3)); return credit(im, "recreated", fade(t, 0.8, 8.75, 0.5, 0.3))


def en2_back(t, im, m): return im
