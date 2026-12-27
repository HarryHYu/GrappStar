"""What is written on the two drill shots"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SHOTS = ["ea6_drill", "ea8_up"]; D = "/usr/share/fonts/truetype/liberation/LiberationSans-"


def say(im, t, a, b, text, x, y, size, bold=True, anchor="mm"):
    """text from second a to b, soft in and out. x, y: parts of the picture, size: part of its height"""
    u = min(max((t - a) / 0.30, 0), max((b - t) / 0.30, 0), 1)
    if u <= 0: return im
    W, H = im.size; f = ImageFont.truetype(D + ("Bold" if bold else "Regular") + ".ttf", max(int(H * size), 8)); L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).multiline_text((x * W, y * H + (1 - u) * 0.008 * H), text, font=f, fill=(255, 255, 255, int(255 * u)), anchor=anchor, align="center", stroke_width=max(1, round(H * 0.0032)), stroke_fill=(20, 14, 10, int(235 * u)), spacing=H * 0.012); return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")


# The cut ea5b -> ea6: the last picture of ea5b (ea5b_end.jpg, raw, without writing) fades out over the first pictures of ea6. In ea6 the dart lies 37 pixels higher and is a little bigger:
# the same points of the dart in both pictures (full HD, measured), x y in ea5b, x y in ea6. Both pictures glide, so that the darts lie on each other all the time and nothing jumps, neither at the cut nor at the end.
SAME = np.array([(1244, 445, 1240, 409), (1140, 390, 1135, 353), (1140, 472, 1135, 438), (1420, 425, 1439, 395), (1420, 505, 1439, 487), (1332, 545, 1342, 533), (1332, 400, 1340, 373), (630, 370, 623, 335), (640, 545, 635, 525),
    (660, 433, 652, 394), (727, 465, 721, 427), (790, 465, 786, 427), (854, 465, 850, 428), (917, 465, 914, 429), (755, 397, 750, 358), (818, 397, 814, 358), (880, 397, 877, 358), (943, 397, 941, 358), (985, 470, 977, 434), (1290, 358, 1304, 328), (612, 532, 602, 502)], float)
DRIFT = ((0, 0, 0), (0, 0, 0), (0.4, 0, 0.0015), (1.0, 0, 0.0021), (1.7, -0.3, 0.0031), (2.7, -0.6, 0.0047), (3.8, -0.8, 0.0066), (5.0, -1.2, 0.0090), (6.3, -1.4, 0.0115), (7.9, -1.8, 0.0144))      # the camera of ea6 already moves: shift x y and growth of the dart in pictures 0 to 9 (measured)
FADE, NEAR = 10, 110.0                                              # pictures; how far round a point of the dart the bending reaches (pixels)


def way(s, n):
    """from ea5b to ea6 in pixels, for places q of the picture in between (s = 0: ea5b, 1: ea6; n = number of the picture): all of it moved and scaled alike, near the dart bent so that the points fit"""
    b = SAME[:, 2:]; b = b + DRIFT[n][:2] + DRIFT[n][2] * (b - b.mean(0)); d = b - SAME[:, :2]; c = SAME[:, :2] + s * d; mid = c.mean(0); e = c - mid; k = (e * (d - d.mean(0))).sum() / (e * e).sum(); base = lambda q: d.mean(0) + k * (q - mid)
    g = lambda q: np.exp(-((q[:, None] - c[None]) ** 2).sum(2) / (2 * NEAR ** 2)); w = np.linalg.solve(g(c) + 0.02 * np.eye(len(c)), d - base(c)); return lambda q: base(q) + g(q) @ w


def bent(im, f, step=40):
    """every place q of the new picture shows what lies at f(q) in im (full HD pixels); past the edge the picture is mirrored"""
    W, H = im.size; z = W / 1920; m = int(90 * z); big = Image.fromarray(np.pad(np.asarray(im), ((m, m), (m, m), (0, 0)), "reflect")); X = np.linspace(0, W, 1920 // step + 1).round().astype(int); Y = np.linspace(0, H, 1080 // step + 1).round().astype(int)
    q = np.array([(x, y) for y in Y for x in X], float); p = (f(q / z) * z + m).reshape(len(Y), len(X), 2); return big.transform((W, H), Image.Transform.MESH, [((int(X[i]), int(Y[j]), int(X[i + 1]), int(Y[j + 1])), (*p[j, i], *p[j + 1, i], *p[j + 1, i + 1], *p[j, i + 1])) for j in range(len(Y) - 1) for i in range(len(X) - 1)], Image.Resampling.BICUBIC)


def dissolve(im, n):
    """n = number of the picture in ea6"""
    if n >= FADE: return im
    s = (n + 1) / (FADE + 1); s = s * s * (3 - 2 * s); d = way(s, n); im = im.convert("RGB"); old = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ea5b_end.jpg")).convert("RGB")
    if old.size != im.size: old = old.resize(im.size, Image.Resampling.LANCZOS)
    return Image.blend(bent(old, lambda q: q - s * d(q)), bent(im, lambda q: q + (1 - s) * d(q)), s)


def ea6_drill(t, im, m):
    im = dissolve(im, round(t * 24))
    if t < 2.1: import over_pulse; return over_pulse.got_up(im, 1 - over_pulse.soft((t - 1.8) / 0.25))
    im = say(im, t, 7.5, 11.6, "Drills in by itself: 9 to 15 seconds, by our sums.", 0.5, 0.855, 0.056)
    if 11.8 < t < 14.8:                                                 # not built yet: the word planned behind it; both together stand in the middle
        import over_pulse; w = "The rope tugs gently to help."; k = ImageFont.truetype(D + "Bold.ttf", 60).getlength(w) / 1920; tag = 0.082; x = 0.5 - tag / 2
        im = over_pulse.planned(say(im, t, 11.8, 14.8, w, x, 0.855, 0.056), x + k / 2 + 0.020, 0.872, min((t - 11.8) / 0.30, (14.8 - t) / 0.30, 1))
    return say(im, t, 15.0, 20.4, "Best case. By our sums it usually stops earlier.\nWe test that next.", 0.5, 0.868, 0.054, False)


def ea8_up(t, im, m): return say(im, t, 1.1, 4.8, "Then it lets go.", 0.5, 0.855, 0.056)
