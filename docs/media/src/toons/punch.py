"""What is done to the finished pictures of the build part. Until film 10 the whole picture shook with the song: it made the student dizzy ("shake the objects, not the whole screen"). Now the picture stands still and the things in it dance (dance.py, party.py); here only a soft flash of light on the drop and on the landing is left, and a slow move in at the end of the title.
shake(im, t): one picture (PIL) at second t of the clock of film_build.py (0 = the drop). hits(): what clicks when, for the sounds (audio.py)."""
import json, math, functools, os
from PIL import Image, ImageChops
import beat, timeline as TL
DROP, LAND = 0.0, beat.at(beat.LAND); START, END = TL.start("bu0c_rise"), TL.start("bu4_title") + TL.SEC["bu4_title"]; ZERO = TL.start("bu1c_dart")      # the clock 0 in the whole film (s)
HARD = [(DROP, 1.0), (LAND, 1.45)]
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
        if abs(2 * n - round(2 * n)) > 0.05: continue                                      # tiny things between the beats: no sound
        w = 1.0 if p.big else 0.45 if abs(n - round(n)) < 0.02 else 0.2; t = round(p.click, 3); q[t] = max(q.get(t, 0), w)
    for t, w in ((B.DOWN, 1.0), (B.BACK, 1.0), (B.DART_IN, 1.0)): q[round(t, 3)] = w
    return sorted((t, w) for t, w in q.items() if t > 0.1)
def state(t):
    """how much larger, shift right and down (parts of the height), turn (degrees), white, colours apart (part of the height). The screen itself stands still: only a soft flash on the two big hits, and the slow move in on the title after the last word"""
    z = f = 0.0
    for h, w in HARD: a = t - h + 0.5 / TL.FPS; f += 0.30 * min(w, 1.2) * math.exp(-a / 0.06) if 0 <= a < 0.5 else 0.0
    a = t - beat.at(beat.LAND + 10.6)
    if a > 0: z += 0.012 * a * a / (a + 0.8)
    return z, 0.0, 0.0, 0.0, f, 0.0
def shake(im, t):
    z, x, y, r, f, c = state(t)
    if z < 1e-4 and f < 0.01 and max(abs(x), abs(y)) < 1e-4: return im
    W, H = im.size; m = 2 * max(abs(x), abs(y)) + abs(math.radians(r)) * W / H; k = 1 / ((1 + z) * (1 + m)); a = math.radians(r); C, S = math.cos(a) * k, math.sin(a) * k
    o = im.transform((W, H), Image.AFFINE, (C, S, W / 2 - C * W / 2 - S * H / 2 + x * H * k, -S, C, H / 2 + S * W / 2 - C * H / 2 + y * H * k), Image.BICUBIC)
    if c * H > 0.7: d = int(round(c * H)); R_, G_, B_ = o.split(); o = Image.merge("RGB", (ImageChops.offset(R_, d, 0), G_, ImageChops.offset(B_, -d, 0)))
    return Image.blend(o, Image.new("RGB", o.size, (255, 255, 255)), min(f, 0.75)) if f > 0.01 else o
if __name__ == "__main__":
    q = from_the_plan(); json.dump(q, open(CLICKS, "w")); hits.cache_clear()          # for the sounds (audio.py)
    for t in (-0.3, -0.05, 0, 0.042, 0.1, 0.3, beat.at(1), beat.at(3), beat.at(26.5), LAND, LAND + 0.1, LAND + 1): print("%.2f " % t, " ".join("%+.4f" % q for q in state(t)))
    print(len(hits()), "clicks:", " ".join(f"{t / beat.BEAT:.4g}{'*' if w == 1 else ''}" for t, w in hits()))
