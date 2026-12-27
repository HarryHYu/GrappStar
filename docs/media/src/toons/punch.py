"""What the picture does to the song in the build part, on the finished pictures (no Blender): it trembles more and more before the drop, jumps and flashes on the drop and when the machine lands, and gets a small push at every click.
shake(im, t): one picture (PIL) of the clock of film_build.py, t as the film shows it (already on the beat: beat.py)."""
import math, functools
import numpy as np
from PIL import Image, ImageChops
import beat, timeline as TL
B2 = TL.SEC["bu1b_dart"]; B3 = B2 + TL.SEC["bu2b_launcher"]; LAND = B3 + 1.5; FALL = B3 + 0.45
HARD = [(beat.DROP, 1.0), (LAND, 1.0)]
@functools.lru_cache(1)
def hits(): return [(beat.film(t), w) for t, w in beat.clicks().items() if t > beat.DROP + 0.1]
def _noise(i, k): return math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1.0 * 2 - 1                   # the same for the same picture
def state(t):
    """how much larger, shift right and down (parts of the height), turn (degrees), white, colours apart (part of the height)"""
    i = round(t * TL.FPS); z = x = y = r = f = c = 0.0
    if -0.6 < t < beat.DROP: u = ((t + 0.6) / (beat.DROP + 0.6)) ** 2; z += 0.035 * u; x += 0.0075 * u * _noise(i, 1); y += 0.0075 * u * _noise(i, 2); r += 0.25 * u * _noise(i, 3)
    for h, w in HARD:
        a = t - h + 0.5 / TL.FPS
        if 0 <= a < 0.9: e = math.exp(-a / 0.16); z += 0.13 * w * e; x += 0.034 * w * e * _noise(i, 4); y += 0.040 * w * e * _noise(i, 5); r += 1.6 * w * e * _noise(i, 6); f += 0.62 * w * math.exp(-a / 0.045); c += 0.010 * w * math.exp(-a / 0.12)
    for h, w in hits():
        a = t - h + 0.5 / TL.FPS
        if 0 <= a < 0.5: e = math.exp(-a / 0.085); z += 0.030 * w * e; y += 0.0050 * w * e * (1 if round(h * 8) % 2 else -1); r += 0.22 * w * e * _noise(round(h * 100), 7)
    if beat.DROP + 0.5 < t < FALL or t > LAND + 0.5: a = (t - beat.DROP) % (60 / beat.BPM); z += 0.007 * math.exp(-a / 0.11)          # breathes with the beat
    return z, x, y, r, f, c
def shake(im, t):
    z, x, y, r, f, c = state(t)
    if z < 1e-4 and f < 0.01: return im
    W, H = im.size; m = 2 * max(abs(x), abs(y)) + abs(math.radians(r)) * W / H; k = 1 / ((1 + z) * (1 + m)); a = math.radians(r); C, S = math.cos(a) * k, math.sin(a) * k
    def at(q): return im.transform((W, H), Image.AFFINE, (C, S, W / 2 - C * W / 2 - S * H / 2 + x * H * k, -S, C, H / 2 + S * W / 2 - C * H / 2 + y * H * k), Image.BICUBIC) if q is None else q
    o = at(None)
    if c * H > 0.7: d = int(round(c * H)); R_, G_, B_ = o.split(); o = Image.merge("RGB", (ImageChops.offset(R_, d, 0), G_, ImageChops.offset(B_, -d, 0)))
    return Image.blend(o, Image.new("RGB", o.size, (255, 255, 255)), min(f, 0.75)) if f > 0.01 else o
if __name__ == "__main__":
    for t in (0.5, 1.2, 1.45, 1.5, 1.542, 1.6, 1.8, 4.0, 5.07, 51.0): print("%.2f " % t, " ".join("%+.4f" % q for q in state(t)))
