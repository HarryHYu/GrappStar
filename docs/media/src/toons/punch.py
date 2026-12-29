"""What the song does to the picture in the build part, on the finished pictures (no Blender): it trembles more and more before the drop, jumps hard on the drop, hardest when the machine lands and the title stands (beat 51); on EVERY beat the picture
jumps at the eye and rattles, most on the fourth of a bar, and every part that clicks into place and every letter that locks gives it a knock of its own (the student: more vibration, more feeling to the beat). When the song stops, everything is still.
shake(im, t): one picture (PIL) at second t of the clock of film_build.py (0 = the drop). hits(): what clicks when, also for the sounds (audio.py)."""
import json, math, functools, os
from PIL import Image, ImageChops
import beat, timeline as TL
DROP, LAND = 0.0, beat.at(beat.LAND); START, END = TL.start("bu0c_rise"), TL.start("bu4_title") + TL.SEC["bu4_title"]; ZERO = TL.start("bu1c_dart")      # the clock 0 in the whole film (s)
HARD = [(DROP, 1.0), (LAND, 1.45)]
QUIET = LAND + beat.SILENT                               # here the song stops: from here on the title stands still in silence
LETTERS = [LAND + beat.lock(k) for k in range(9)] + [beat.at(beat.LAND + k) for k in (10, 11, 12)]                             # the nine letters of the title come down (film_title.py); then the voice says GRAPP, STAR, and one more
CLICKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_clicks.json")
@functools.lru_cache(1)
def hits():
    """[(second, how big: 1 = the fourth beat, 0.45 = a small part, 0.2 = screws half a beat later)], one for each moment; out of the file that python punch.py writes (needs Blender, this here does not)"""
    return [tuple(q) for q in json.load(open(CLICKS))]
def from_the_plan():
    import film_base as B
    q = {}
    for p in B.plan_dart() + B.more_clicks() + B.plan_launcher(B.ids(), B.page()):
        n = p.click / beat.BEAT
        if abs(2 * n - round(2 * n)) > 0.05: continue                                      # tiny things between the beats: neither shake nor sound
        w = 1.0 if p.big else 0.45 if abs(n - round(n)) < 0.02 else 0.2; t = round(p.click, 3); q[t] = max(q.get(t, 0), w)
    for t, w in ((B.DOWN, 1.0), (B.BACK, 1.0), (B.DART_IN, 1.0)): q[round(t, 3)] = w
    return sorted((t, w) for t, w in q.items() if t > 0.1)
def _noise(i, k): return math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1.0 * 2 - 1                   # the same for the same picture
def _rattle(i, k): return (1 if i % 2 else -1) * (0.55 + 0.45 * abs(_noise(i, k)))                    # to and fro from picture to picture: this is what looks like shaking
def _beat(t):
    """seconds since the last hit of the song's drum (on every beat from the drop to its end), and how hard this one is: the fourth of a bar the hardest"""
    n = math.floor((t + 0.5 / TL.FPS + 0.012) / beat.BEAT); return t + 0.5 / TL.FPS + 0.012 - n * beat.BEAT, (0.0 if t < DROP - 0.5 / TL.FPS or t > QUIET else 1.45 if n % 4 == 3 else 1.0 if n % 4 == 0 else 0.8)
def state(t):
    """how much larger, shift right and down (parts of the height), turn (degrees), white, colours apart (part of the height)"""
    i = round(t * TL.FPS); z = x = y = r = f = c = 0.0; h_ = 0.5 / TL.FPS
    if -1.4 < t < DROP - h_: u = ((t + 1.4) / 1.4) ** 2; z += 0.016 * u; x += 0.0050 * u * _rattle(i, 1); y += 0.0060 * u * _noise(i, 2); r += 0.20 * u * _noise(i, 3)
    for h, w in HARD:
        a = t - h + h_
        if 0 <= a < 1.0: e = math.exp(-a / 0.17) * w; z += 0.12 * e; x += 0.032 * e * _noise(i, 4); y += 0.038 * e * _noise(i, 5); r += 1.5 * e * _noise(i, 6); f += 0.60 * min(w, 1.15) * math.exp(-a / 0.045); c += 0.009 * w * math.exp(-a / 0.12)
    a, w = _beat(t)
    if w and not any(0 <= t - h + h_ < 0.5 for h, _ in HARD):                              # every beat: the picture jumps at the eye, rattles and calms down before the next one
        e, q = math.exp(-a / 0.095) * w, math.exp(-a / 0.19) * w; g = 0.75 if t > LAND else 1.0; z += 0.028 * e * g; y += (0.0080 * e + 0.0090 * q * _rattle(i, 8)) * g; x += 0.0075 * q * _rattle(i, 9) * g; r += 0.30 * q * _rattle(i, 10) * g; c += 0.0016 * e * (w > 1)
    if DROP < t < QUIET: x += 0.0014 * _noise(i, 11); y += 0.0017 * _noise(i, 12)          # and never quite still while the song plays
    for h, w in hits():
        a = t - h + h_
        if 0 <= a < 0.35: e = math.exp(-a / 0.075) * w; z += 0.012 * e; y += 0.0050 * e * (1 if round(h * 8) % 2 else -1); r += 0.16 * e * _noise(round(h * 100), 7)
    for k, h in enumerate(LETTERS):
        a = t - h + 1e-6
        if 0 <= a < 0.4: e = math.exp(-a / 0.085); z += 0.024 * e; y += 0.0105 * e; x -= 0.0060 * e * (k < 9); r += 0.22 * e * (1 if k % 2 else -1); c += 0.0018 * e
    if LETTERS[0] - 0.01 < t < QUIET: x = min(x, 0.0); y = min(y, -0.50 * z)               # the words stand at the top left: from the first one on the jumps go down and right, no word leaves the screen
    a = t - beat.at(beat.LAND + 10.6)
    if a > 0: z += 0.012 * a * a / (a + 0.8)                                               # the eye has stopped there: from here the picture itself moves in slowly, to the cut
    return z, x, y, r, f, c
def shake(im, t):
    z, x, y, r, f, c = state(t)
    if z < 1e-4 and f < 0.01 and max(abs(x), abs(y)) < 1e-4: return im
    W, H = im.size; m = 2 * max(abs(x), abs(y)) + abs(math.radians(r)) * W / H; k = 1 / ((1 + z) * (1 + m)); a = math.radians(r); C, S = math.cos(a) * k, math.sin(a) * k
    o = im.transform((W, H), Image.AFFINE, (C, S, W / 2 - C * W / 2 - S * H / 2 + x * H * k, -S, C, H / 2 + S * W / 2 - C * H / 2 + y * H * k), Image.BICUBIC)
    if c * H > 0.7: d = int(round(c * H)); R_, G_, B_ = o.split(); o = Image.merge("RGB", (ImageChops.offset(R_, d, 0), G_, ImageChops.offset(B_, -d, 0)))
    return Image.blend(o, Image.new("RGB", o.size, (255, 255, 255)), min(f, 0.75)) if f > 0.01 else o
if __name__ == "__main__":
    json.dump(from_the_plan(), open(CLICKS, "w")); hits.cache_clear()          # for the sounds (audio.py)
    for t in (-0.3, -0.05, 0, 0.042, 0.1, 0.3, beat.at(1), beat.at(3), beat.at(26.5), LAND, LAND + 0.1, LAND + 1): print("%.2f " % t, " ".join("%+.4f" % q for q in state(t)))
    print(len(hits()), "clicks:", " ".join(f"{t / beat.BEAT:.4g}{'*' if w == 1 else ''}" for t, w in hits()))
