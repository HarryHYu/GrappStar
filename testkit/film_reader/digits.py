"""Seven-segment digits: draw them, a very small network that reads them, and a second reader that looks at the seven bars.
python digits.py train   makes digits.npz again (about a minute, only numpy and OpenCV)."""
import os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 20, 32                                   # the size the network sees
SEGMENTS = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}
# the middle of every bar inside the box of one digit, as parts of width and height: x0, y0, x1, y1
BARS = {"a": (.25, .02, .75, .13), "g": (.25, .45, .75, .55), "d": (.25, .87, .75, .98),
        "f": (.02, .16, .22, .40), "b": (.78, .16, .98, .40), "e": (.02, .60, .22, .84), "c": (.78, .60, .98, .84)}


VARIANTS = {6: "fgedc", 7: "abcf", 9: "abcfg"}       # some scales draw these three another way


def draw(digit, height=96, width=None, thick=0.14, gap=0.02, slant=0.0, extra="", variant=None):
    """one digit as white bars on black; slant = how far the top leans right, as a part of the height"""
    h, w = height, width or int(height * 0.56)
    t = max(2, int(h * thick)); g = max(0, int(h * gap)); m = int(h * 0.25)
    im = np.zeros((h + 2 * m, w + 2 * m), np.uint8)
    x0, x1, y0, ym, y1 = m, m + w, m, m + h // 2, m + h

    def hbar(y, up):
        yy = y if up > 0 else y - t if up < 0 else y - t // 2
        pts = [(x0 + g + t // 2, yy + t // 2), (x0 + g + t, yy), (x1 - g - t, yy), (x1 - g - t // 2, yy + t // 2), (x1 - g - t, yy + t), (x0 + g + t, yy + t)]
        cv2.fillConvexPoly(im, np.array(pts, np.int32), 255, cv2.LINE_AA)

    def vbar(x, ya, yb):
        pts = [(x + t // 2, ya + g), (x + t, ya + g + t // 2), (x + t, yb - g - t // 2), (x + t // 2, yb - g), (x, yb - g - t // 2), (x, ya + g + t // 2)]
        cv2.fillConvexPoly(im, np.array(pts, np.int32), 255, cv2.LINE_AA)

    s = SEGMENTS[digit] if variant is None else variant
    s += extra
    if "a" in s: hbar(y0, 1)
    if "g" in s: hbar(ym, 0)
    if "d" in s: hbar(y1, -1)
    if "f" in s: vbar(x0, y0 + t // 3, ym)
    if "b" in s: vbar(x1 - t, y0 + t // 3, ym)
    if "e" in s: vbar(x0, ym, y1 - t // 3)
    if "c" in s: vbar(x1 - t, ym, y1 - t // 3)
    if slant:
        shift = np.float32([[1, -slant, slant * (m + h)], [0, 1, 0]])
        im = cv2.warpAffine(im, shift, (im.shape[1], im.shape[0]))
    return im


def fit(crop):
    """a crop of one character (ink = high) -> the picture the network sees: full height, its own width, centred"""
    h, w = crop.shape
    nw = max(1, min(W, int(round(w * H / h))))
    small = cv2.resize(crop.astype(np.float32), (nw, H), interpolation=cv2.INTER_AREA)
    out = np.zeros((H, W), np.float32)
    x = (W - nw) // 2
    out[:, x:x + nw] = small
    top = out.max()
    return out / top if top > 0 else out


def tight(im, level=96):
    ys, xs = np.nonzero(im > level)
    return None if len(xs) == 0 else im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def sample(rng, digit):
    """one training picture: drawn, bent, blurred, noisy and cut a little wrong"""
    im = draw(digit, height=int(rng.integers(50, 110)), thick=rng.uniform(.09, .19), gap=rng.uniform(0, .035), slant=rng.uniform(-.06, .17),
              variant=VARIANTS[digit] if digit in VARIANTS and rng.random() < .35 else None)
    h, w = im.shape
    ang = rng.uniform(-5, 5)
    im = cv2.warpAffine(im, cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0), (w, h))
    sx = rng.uniform(.75, 1.3)
    im = cv2.resize(im, None, fx=sx, fy=1.0)
    im = cv2.GaussianBlur(im, (0, 0), rng.uniform(.3, 3.0))
    im = np.clip(im.astype(np.float32) * rng.uniform(.6, 1.3) + rng.normal(0, rng.uniform(0, 30), im.shape), 0, 255)
    soft = tight(im.astype(np.uint8), int(rng.integers(70, 140)))
    if soft is None: soft = im.astype(np.uint8)
    hh, ww = soft.shape
    pad = lambda n: int(rng.integers(0, max(1, int(n * .08)) + 1))
    soft = cv2.copyMakeBorder(soft, pad(hh), pad(hh), pad(ww), pad(ww), cv2.BORDER_CONSTANT)
    return fit(np.where(soft > 40, soft, 0))


def junk(rng):
    """things that are not a digit: half digits, two digits, random bars, noise. The network has to say so (class 10)"""
    kind = int(rng.integers(0, 4))
    if kind == 0:                               # bars that make no digit
        while True:
            s = "".join(c for c in "abcdefg" if rng.random() < .5)
            if s and set(s) not in [set(v) for v in list(SEGMENTS.values()) + list(VARIANTS.values())]: break
        SEGMENTS[10] = s
        im = draw(10, height=80, thick=rng.uniform(.1, .18), slant=rng.uniform(0, .12))
        del SEGMENTS[10]
    elif kind == 1:                             # a part of a digit
        im = draw(int(rng.integers(0, 10)), height=90)
        cut = tight(im); h, w = cut.shape
        im = cut[:int(h * rng.uniform(.3, .7))] if rng.random() < .5 else cut[:, :int(w * rng.uniform(.4, .7))]
        im = cv2.copyMakeBorder(im, 4, 4, 4, 4, cv2.BORDER_CONSTANT)
    elif kind == 2:                             # letters
        im = np.zeros((120, 120), np.uint8)
        cv2.putText(im, str(rng.choice(list("kglbNCHLEPAT"))), (25, 95), cv2.FONT_HERSHEY_SIMPLEX, 3, 255, int(rng.integers(5, 12)))
    else:
        im = (cv2.GaussianBlur(rng.random((64, 40)).astype(np.float32), (0, 0), 4) > .5).astype(np.uint8) * 255
    im = cv2.GaussianBlur(im, (0, 0), rng.uniform(.4, 2.0))
    soft = tight(im)
    return np.zeros((H, W), np.float32) if soft is None else fit(soft)


class Net:
    """640 -> 80 -> 11 (ten digits and 'no digit')"""

    def __init__(self, path=os.path.join(HERE, "digits.npz")):
        z = np.load(path)
        self.p = [z[k].astype(np.float32) for k in ("w1", "b1", "w2", "b2")]

    def __call__(self, pictures):
        x = np.stack([q.reshape(-1) for q in pictures]).astype(np.float32)
        w1, b1, w2, b2 = self.p
        z = np.maximum(x @ w1 + b1, 0) @ w2 + b2
        z = np.exp(z - z.max(1, keepdims=True))
        return z / z.sum(1, keepdims=True)


def bars(crop):
    """the second reader. crop: one upright digit, ink = high, cut tight. Returns (digit or None, how clear)"""
    h, w = crop.shape
    if w < 0.34 * h:                            # a 1 is thin: two bars above each other
        col = (crop > .5).mean(1)
        return (1, 1.0) if col[int(h * .15):int(h * .38)].mean() > .35 and col[int(h * .62):int(h * .85)].mean() > .35 else (None, 0.0)
    on, clear = set(), 1.0
    full = float(np.percentile(crop[crop > .45], 75)) if (crop > .45).any() else 1.0     # how dark a bar that is really on is
    for name, (x0, y0, x1, y1) in BARS.items():
        grey = crop[int(y0 * h):max(int(y1 * h), int(y0 * h) + 1), int(x0 * w):max(int(x1 * w), int(x0 * w) + 1)]
        part = grey > .45
        # a bar may sit a little beside the middle of its box: take the fullest line across it
        fill = part.mean(1 if name in "agd" else 0).max() if part.size else 0.0
        if fill > .62:
            if np.percentile(grey.max(1 if name in "agd" else 0) if grey.size else [0], 60) < 0.72 * full: return None, 0.0      # a pale bar: fading
            on.add(name); clear = min(clear, (fill - .5) / .3)
        elif fill < .42: clear = min(clear, (.55 - fill) / .3)
        else: return None, 0.0                  # half there: glare, ghost of a changing number
    for d, s in SEGMENTS.items():
        if set(s) == on or (d == 6 and on == set("fgedc")) or (d == 9 and on == set("abcfg")) or (d == 7 and on == set("abcf")):
            return d, float(min(max(clear, 0), 1))
    return None, 0.0


def train(seed=1, n=2600, epochs=14):
    rng = np.random.default_rng(seed)
    X = [sample(rng, d) for d in range(10) for _ in range(n)] + [junk(rng) for _ in range(int(n * 2.2))]
    Y = [d for d in range(10) for _ in range(n)] + [10] * int(n * 2.2)
    X = np.stack(X).reshape(len(Y), -1).astype(np.float32); Y = np.array(Y)
    order = rng.permutation(len(Y)); X, Y = X[order], Y[order]
    cut = len(Y) - 3000
    p = [rng.normal(0, .05, (W * H, 80)).astype(np.float32), np.zeros(80, np.float32), rng.normal(0, .1, (80, 11)).astype(np.float32), np.zeros(11, np.float32)]
    m = [np.zeros_like(q) for q in p]; v = [np.zeros_like(q) for q in p]; step = 0
    for ep in range(epochs):
        for i in rng.permutation(cut // 128):
            x, y = X[i * 128:(i + 1) * 128], Y[i * 128:(i + 1) * 128]
            a = np.maximum(x @ p[0] + p[1], 0); z = a @ p[2] + p[3]
            z = np.exp(z - z.max(1, keepdims=True)); z /= z.sum(1, keepdims=True)
            z[np.arange(len(y)), y] -= 1; z /= len(y)
            da = (z @ p[2].T) * (a > 0)
            g = [x.T @ da + 2e-4 * p[0], da.sum(0), a.T @ z + 2e-4 * p[2], z.sum(0)]
            step += 1
            lr = 2e-3 * (0.25 if ep >= epochs - 3 else 1)
            for k in range(4):
                m[k] = .9 * m[k] + .1 * g[k]; v[k] = .999 * v[k] + .001 * g[k] ** 2
                p[k] -= lr * (m[k] / (1 - .9 ** step)) / (np.sqrt(v[k] / (1 - .999 ** step)) + 1e-8)
        a = np.maximum(X[cut:] @ p[0] + p[1], 0) @ p[2] + p[3]
        print("round %2d: %.2f %% of 3000 unseen drawn characters right" % (ep + 1, 100 * (a.argmax(1) == Y[cut:]).mean()), flush=True)
    np.savez_compressed(os.path.join(HERE, "digits.npz"), w1=p[0].astype(np.float16), b1=p[1].astype(np.float16), w2=p[2].astype(np.float16), b2=p[3].astype(np.float16))


if __name__ == "__main__":
    if sys.argv[1:] == ["train"]: train()
    else: print(__doc__)
