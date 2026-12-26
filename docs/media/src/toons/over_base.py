"""What is written on bu2b and bu3b: the labels of the launcher and its electronics, the title.
python over_base.py test     reads the places that film.py has stored beside its pictures and names every label on another label, on its part, or outside the picture"""
import os, sys, json, glob
from PIL import Image, ImageDraw
import timeline as TL
import over_build as O
B2 = TL.SEC["bu1b_dart"]; B3 = B2 + TL.SEC["bu2b_launcher"]; T0 = dict(bu2b_launcher=B2, bu3b_drop=B3); SHOTS = list(T0); font, soft = O.font, O.soft
HEAD, LINE = O.HEAD, O.LINE
# name: (from, to, head, line, x, y of the left end of the head's base line as parts of the picture); seconds after the beginning of bu2b
L = {k: (B2 + a, B2 + b, h, s, x, y) for k, (a, b, h, s, x, y) in dict(
    rail=(4.55, 7.1, "Rail and sled", "guide the dart", 0.045, 0.14), springs=(4.7, 7.1, "Springs", "throw it", 0.76, 0.14),
    motor=(9.0, 11.55, "Motor", "from a car's wipers", 0.76, 0.82), gears=(9.15, 11.55, "Gears", "pull the springs, then the rope", 0.045, 0.12), drum=(9.3, 11.55, "Rope drum", "9 metres of rope", 0.045, 0.82),
    computer=(13.15, 15.7, "Main computer", "runs everything", 0.045, 0.12), control=(13.25, 15.7, "Control board", "commands the motor", 0.745, 0.86),
    driver=(13.35, 15.7, "Motor driver", "power for the motor", 0.295, 0.12), fuse=(13.2, 15.35, "Fuse", "protects the motor", 0.545, 0.12), sensor=(13.3, 15.35, "Sensor board", "current and battery", 0.772, 0.12), receiver=(13.45, 15.7, "Video receiver", "gets the dart's video", 0.045, 0.865),
    watch=(16.6, 19.0, "Camera", "looks ahead", 0.045, 0.14), battery=(16.65, 19.0, "Battery", "12 volts", 0.76, 0.86), switch=(16.7, 19.0, "Contact switch", "feels that the dart sits right", 0.575, 0.14),
    power=(16.75, 19.0, "Power cables", "from the battery", 0.76, 0.68), video=(16.8, 19.0, "Video cable", "from the receiver", 0.045, 0.70)).items()}


def box(k, W, H):
    """the writing of a label with its edge, pixels"""
    _, _, h, s, x, y = L[k]; f, g = font(HEAD * H), font(LINE * H, False); w = max(f.getlength(h), g.getlength(s)); return x * W - 6 * H / 1080, y * H - 0.80 * HEAD * H, x * W + w + 6 * H / 1080, y * H + (0.012 + 1.30 * LINE) * H


def label(im, k, t, m):
    """drawn by the same function as in bu1b, with our words"""
    old = O.L; O.L = {k: L[k]}
    try: return O.label(im, k, t, m)
    finally: O.L = old


_places = None
def places(t, m):
    """the places film.py has stored, and those of over_base_places.json (places_base.py makes it: parts that got their label after the pictures were made)"""
    global _places
    if _places is None: _places = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "over_base_places.json")))
    return {**m, **_places.get(str(int(round((t - B2) * 24))), {})}


def draw(t, im, m):
    m = places(t, m)
    if "glint" in m and not B2 <= t < B2 + 1.6:                           # before that the parts click outside the picture
        import film_base as B
        if not hasattr(draw, "q"): draw.q = B.plan_launcher(B.ids(), B.page())
        s = max([B.shine(t, p) for p in draw.q] or [0])
        if s > 0.02 and m["glint"][2] > 0: im = O.glint(im, m["glint"][0], m["glint"][1], s)
    for k in L: im = label(im, k, t, m)
    im = O.tag(im, "THE LAUNCHER", soft((t - B2 - 1.2) / 0.4) * (1 - soft((t - B3) / 0.25)))
    old = O.B3; O.B3 = B3
    try: return O.title(im, t)
    finally: O.B3 = old


def bu2b_launcher(t, im, m): return draw(t + B2, im, m)
def no_earth(im, t):
    """a few rows of the Earth look over the hill at the very top edge (pictures 96 to 105 on the right, 120 to 143 in the middle) and look like a picture error: black there, only above the edge of the hill"""
    if t < 95.5 / 24: return im
    import numpy as np
    W, H = im.size; n = max(3, round(14 * H / 1080)); a = np.array(im.convert("RGB")); q = a[:n].astype(int); c = q.max(2) - q.min(2); x = np.where((c > 18).any(0))[0]
    if len(x) == 0: return im
    e = round(14 * H / 1080); x0, x1 = max(0, x.min() - e), min(W, x.max() + e + 1); g = q[:, x0:x1]; w = g[..., 0] - g[..., 2]; hill = (w > 1) & (w < 26) & (g.max(2) > 70)      # the hill is a warm grey, clouds and sea are bluish
    top = np.array([n - int(np.argmin(np.r_[hill[::-1, k], False])) for k in range(x1 - x0)]); k = max(1, round(9 * H / 1080)); pad = np.pad(top, k, mode="edge"); top = np.array([int(np.median(pad[j:j + 2 * k + 1])) for j in range(x1 - x0)])      # first row of the hill in each column
    for j, b in enumerate(top):
        if b > 0: a[:b, x0 + j] = 0; a[b - 1, x0 + j] = a[b, x0 + j] * 0.35 if b < n else 0
    from PIL import Image
    return Image.fromarray(a)


def bu3b_drop(t, im, m): return draw(t + B3, no_earth(im, t), m)


def test():
    base = os.path.join(os.environ.get("GS_FRAMES") or os.path.expanduser("~/gs_render/frames"), "toons"); bad = []; n = 0; most = 0; W, H = 1920, 1080; hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for s, t0 in T0.items():
        for p in sorted({os.path.basename(q): q for d in ("test", "small", "") for q in glob.glob(os.path.join(base, d, s, "*.json"))}.values()):
            i = int(os.path.basename(p)[:-5]); t = t0 + i / 24; m = places(t, json.load(open(p))); n += 1; on = {k: box(k, W, H) for k in L if L[k][0] < t < L[k][1] + 0.25}; most = max(most, len(on)); part = {k: (m[k + ".l"][0] * W, m[k + ".t"][1] * H, m[k + ".r"][0] * W, m[k + ".b"][1] * H) for k in list(L) if k + ".l" in m}
            for k, b in on.items():
                if k not in m: bad.append((s, i, k, "its part is not known")); continue
                if b[0] < 40 or b[1] < 30 or b[2] > W - 40 or b[3] > H - 30: bad.append((s, i, k, "outside"))
                if not (0 < m[k][0] < 1 and 0 < m[k][1] < 1): bad.append((s, i, k, "its part is outside the picture"))
                bad += [(s, i, k, "on label " + o) for o, c in on.items() if o != k and hit(b, c)] + [(s, i, k, "on " + o) for o, c in part.items() if hit(b, c)]
    print(n, "pictures looked at, at most", most, "labels at once;", len(bad), "faults"); [print("  ", *b) for b in bad[:40]]; return not bad


if __name__ == "__main__": sys.exit(0 if test() else 1)
