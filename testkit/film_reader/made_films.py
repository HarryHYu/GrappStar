"""Made-up films of a pull, drawn by the computer, with the true number known. NOTHING HERE IS A MEASUREMENT.
   python3 made_films.py folder [how many]      writes films, learn.mp4 and truth.csv"""
import csv, math, os, sys
import numpy as np
import cv2
import board as B

W, HH, FPS = 1280, 720, 30.0
SEG = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg", " ": ""}
Q = 12                                                                # pixels a mm in the drawing of the display
KINDS = ["clean", "sun", "shake", "dim", "flicker", "slow digits", "glove", "hold", "blur", "all at once", "late start", "pounds", "sun on one bar", "display off", "no slip"]


def sheet():
    """the printed sheet, 4 pixels a mm"""
    s = np.full((B.SHEET[1] * 4, B.SHEET[0] * 4), 238, np.uint8)
    for n, (x, y) in B.CORNERS.items():
        put_mark(s, n, x, y, B.MARK, 4)
    x0, y0, n = B.RULER
    for i in range(n + 1):
        cv2.line(s, ((x0 + i) * 4, y0 * 4), ((x0 + i) * 4, (y0 + (7 if i % 10 == 0 else 3)) * 4), 30, 1)
    cv2.rectangle(s, (B.LANE[0] * 4, B.LANE[1] * 4), ((B.LANE[0] + B.LANE[2]) * 4, (B.LANE[1] + B.LANE[3]) * 4), 90, 1)
    return s


def put_mark(img, n, x, y, side, px):
    u = side * px / 6
    cv2.rectangle(img, (round((x - 2) * px), round((y - 2) * px)), (round((x + side + 2) * px), round((y + side + 2) * px)), 240, -1)
    for c, r in B.cells(n):
        img[round(y * px + r * u):round(y * px + (r + 1) * u), round(x * px + c * u):round(x * px + (c + 1) * u)] = 18


class Font:
    """seven bars, drawn in one of many ways"""
    def __init__(self, r):
        self.h = r.uniform(11, 15.5) * Q
        self.w = self.h * r.uniform(.46, .6)
        self.t = self.h * r.uniform(.1, .165)
        self.gap = self.t * r.uniform(.05, .3)
        self.slant = r.choice([0, 0, .06, .1, .14])
        self.pitch = self.w + self.t * r.uniform(.8, 1.6)
        self.tail = r.random() < .75                                  # 6 and 9 with or without their tail, 7 with or without a hook
        self.hook = r.random() < .25
        self.shape = r.integers(3)

    def bars(self, z):
        s = SEG[z]
        if not self.tail:
            s = {"6": "cdefg", "9": "abcfg"}.get(z, s)
        return "abcf" if z == "7" and self.hook else s

    def bar(self, img, x, y, s, tone):
        w, h, t, g, k = self.w, self.h, self.t, self.gap, self.slant
        hor = lambda v: [(g + (t / 2 if self.shape else t * .7), v - t / 2), (w - g - (t / 2 if self.shape else t * .7), v - t / 2), (w - g - (0 if self.shape != 1 else t / 2), v), (w - g - t * .7, v + t / 2), (g + t * .7, v + t / 2), (g + (0 if self.shape != 1 else t / 2), v)]
        ver = lambda u, a, b: [(u - t / 2, a + g + t * .5), (u, a + g + (0 if self.shape != 1 else t * .4)), (u + t / 2, a + g + t * .5), (u + t / 2, b - g - t * .5), (u, b - g - (0 if self.shape != 1 else t * .4)), (u - t / 2, b - g - t * .5)]
        p = dict(a=hor(t / 2), g=hor(h / 2), d=hor(h - t / 2), f=ver(t / 2, t / 2, h / 2), b=ver(w - t / 2, t / 2, h / 2), e=ver(t / 2, h / 2, h - t / 2), c=ver(w - t / 2, h / 2, h - t / 2))[s]
        q = np.array([(x + u + k * (h - v), y + v) for u, v in p])
        cv2.fillPoly(img, [np.round(q * 16).astype(np.int32)], tone, cv2.LINE_AA, 4)


class Display:
    def __init__(self, r, pounds=False):
        self.f, self.r = Font(r), r
        x, y, w, h = B.WINDOW
        self.size = (h * Q, w * Q)
        self.paper = r.uniform(125, 190)
        self.ink = self.paper * r.uniform(.12, .32)
        self.ghost = r.uniform(0, .05)                                # bars that are off can be seen a little
        self.x = (w * Q - 3 * self.f.pitch) / 2 + r.uniform(-1, 2.0) * Q + .5 * self.f.pitch * .6
        self.y = (h * Q - self.f.h) / 2 + r.uniform(-1.2, 1.2) * Q
        self.unit = "lb" if pounds else "kg"

    def draw(self, now, old=None, mix=0.0):
        """the number now; old and mix: the digits are just changing"""
        img = np.full(self.size, self.paper, np.float32)
        f = self.f
        a, b = now.replace(".", "").rjust(4), (old or now).replace(".", "").rjust(4)
        for i in range(4):
            for s in "abcdefg":
                on = (1 - mix) * (s in f.bars(a[i])) + mix * (s in f.bars(b[i]))
                on = max(on, self.ghost)
                f.bar(img, self.x + (i - 1) * f.pitch, self.y, s, float(self.paper + (self.ink - self.paper) * on))
        x = self.x + f.w + (f.pitch - f.w) / 2
        cv2.circle(img, (round(x), round(self.y + f.h - f.t / 2)), round(f.t * .5), float(self.ink), -1, cv2.LINE_AA)
        m = np.zeros(self.size, np.uint8)
        cv2.putText(m, self.unit, (round(self.x + 3 * f.pitch + .1 * f.w), round(self.y + f.h)), cv2.FONT_HERSHEY_SIMPLEX, 1.1, 255, 3, cv2.LINE_AA)
        img += (self.ink - img) * (m / 255.0)
        return img


def scale_picture(display):
    """the frame with the display in it, 12 pixels a mm, on the grey body of the scale: 100 x 64 mm"""
    s = np.full((64 * Q, 100 * Q), 60, np.float32)
    ox, oy = 10 * Q, 7 * Q
    f = np.full((B.FRAME[1] * Q, B.FRAME[0] * Q), 238, np.uint8)
    for n, (x, y) in B.FRAME_CORNERS.items():
        put_mark(f, n, x, y, B.FRAME_MARK, Q)
    f = f.astype(np.float32)
    x, y, w, h = B.WINDOW
    f[y * Q:(y + h) * Q, x * Q:(x + w) * Q] = display
    s[oy:oy + f.shape[0], ox:ox + f.shape[1]] = f
    return s


def pull(r, kind):
    """force and way against time, what the display shows, and the true answer"""
    peak = float(np.clip(r.lognormal(math.log(5), .5), .8, 15))
    speed, quiet = r.uniform(9, 13), r.uniform(1.0, 1.6)               # mm a second
    if kind == "late start":
        quiet = 0.0
    at, out = r.uniform(12, 65), r.uniform(62, 85)                     # way of the highest pull, way where the piece is out
    end = quiet + out / speed + (r.uniform(1.8, 2.4))
    n = int(end * FPS)
    t = np.arange(n) / FPS
    x = np.clip((t - quiet) * speed, 0, out + r.uniform(0, 6))
    u = x / at
    F = np.where(u < 1, peak * (1 - (1 - np.clip(u, 0, 1)) ** r.uniform(1.6, 3)), peak * np.exp(-(u - 1) * r.uniform(.2, 1.2)))
    if kind == "late start":
        F = np.maximum(F, peak * r.uniform(.2, .5) * (x < out))
    F = F * (1 + .02 * np.sin(t * r.uniform(3, 9)))
    F[x >= out] = 0
    step, every, late = r.choice([.01, .02, .05]), r.uniform(.18, .4), r.uniform(0, .2)
    shown, last, nxt, high = [], round(float(F[0]), 2) if kind == "late start" else 0.0, late, 0.0
    for k in range(n):
        if t[k] >= nxt:
            last = round(round(F[max(0, k - 2)] / step) * step, 2)
            nxt += every
        high = max(high, last)
        shown.append(high if kind == "hold" and t[k] > quiet else last)
    first = next((k for k in range(n) if shown[k] >= .2), None)
    zero = x[max(0, first - 5):first + 1].mean()
    inside = [shown[k] for k in range(first, n) if abs(x[k] - zero) < 50 and all(abs(x[j] - zero) < 50 for j in range(first, k + 1))]
    return t, x, shown, max(inside)


def film(path, r, kind, display, learn=False, slip=None):
    """draws one film, gives the true answer (None: a person would refuse it as well)"""
    S, dirn = sheet(), r.choice([-1, 1])
    if slip and kind != "no slip":
        x, y, _, _ = B.SLIP_FIELD
        x, y = x + r.uniform(0, 8), y + r.uniform(0, 4)
        put_mark(S, B.SLIP0 + slip, x + 4, y + 4, B.MARK, 4)
        cv2.putText(S, str(slip), (round((x + 32) * 4), round((y + 22) * 4)), cv2.FONT_HERSHEY_DUPLEX, 2.2, 20, 5, cv2.LINE_AA)
    if learn:
        t = np.arange(75) / FPS
        x, shown, truth = np.zeros(75), [0.0] * 75, 0.0
    else:
        t, x, shown, truth = pull(r, kind)
    has = lambda *k: kind in k or (kind == "all at once" and "all at once" not in k)
    everything = kind == "all at once"
    shake, tilt = (r.uniform(1.5, 3.5) if kind == "shake" or everything else .25), r.uniform(-.05, .05, 2)
    base = np.array([[1130 / 297, 0, 78], [0, 1130 / 297, (720 - 1130 / 297 * 210) / 2 if 1130 / 297 * 210 < 720 else 0], [0, 0, 1.0]])
    k0 = min(1130 / 297, 690 / 210)
    base = np.array([[k0, 0, (W - 297 * k0) / 2], [0, k0, (HH - 210 * k0) / 2], [0, 0, 1.0]])
    height, lift = r.uniform(420, 600), r.uniform(12, 32)              # mm: phone over the board, display over the board
    big = height / (height - lift)
    sun, sr = [np.array([r.uniform(200, 1100), r.uniform(150, 560)]) for _ in range(3)], [r.uniform(20, 90) for _ in range(3)]
    light = r.uniform(.5, .62) if kind == "dim" else r.uniform(.8, 1.05)
    noise = r.uniform(7, 11) if kind == "dim" else r.uniform(1.5, 5)
    glint = (r.integers(0, 3), r.choice(list("abcdefg")), r.uniform(.55, 1.0), r.uniform(.12, .45), *sorted(r.uniform(.15, .95, 2))) if kind == "sun on one bar" else None
    glove0, glove1 = sorted(r.uniform(.15, .8, 2)) if kind == "glove" or (everything and r.random() < .3) else (2, 2)
    off = r.uniform(.3, .8) if kind == "display off" else 2
    cx, cy = (210 if dirn < 0 else 88), 105 + r.uniform(-6, 6)
    turn = r.uniform(-.06, .06) + (math.pi if dirn > 0 and r.random() < .3 else 0)
    v = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, HH))
    grain = [r.normal(0, 1, (HH, W)).astype(np.float32) for _ in range(4)]
    phase, old, since = r.uniform(0, 6, 4), None, 9
    lag = r.uniform(1.5, 5) if kind == "slow digits" or everything else r.uniform(.6, 1.6)      # pictures that a digit needs to change
    shade = (light * (1 + .12 * np.sin(phase[3]) * (np.arange(W) / W - .5))).astype(np.float32)[None]
    prev = f"{shown[0]:.2f}"
    for k in range(len(t)):
        now = f"{shown[k]:.2f}"
        if now != prev:
            old, since, prev = prev, 0, now
        mix = float(np.clip(1 - since / lag, 0, 1)) if old else 0.0
        since += 1
        d = display.draw(now, old, mix)
        if (kind == "flicker" or everything) and r.random() < .16:
            d = display.paper + (d - display.paper) * r.uniform(0, .5)
        if k / len(t) > off:
            d = np.full_like(d, display.paper)
        if glint and glint[4] < k / len(t) < glint[5]:                                                     # a reflection exactly on one bar of the glass, for a part of the film
            i, s, strong, rad, _, _ = glint
            f = display.f
            u, w = {"a": (.5, .06), "g": (.5, .5), "d": (.5, .94), "f": (.08, .27), "b": (.92, .27), "e": (.08, .73), "c": (.92, .73)}[s]
            gy, gx = np.ogrid[0:d.shape[0], 0:d.shape[1]]
            m = np.exp(-(((gx - display.x - i * f.pitch - u * f.w) ** 2 + (gy - display.y - w * f.h) ** 2) / (2 * (rad * f.w) ** 2)))
            d = d + (250 - d) * strong * m
        pic = scale_picture(d)
        jx, jy = shake * math.sin(9 * t[k] + phase[0]) + r.normal(0, .15 * shake), shake * math.sin(7.3 * t[k] + phase[1]) + r.normal(0, .15 * shake)
        a = math.radians(shake * .12) * math.sin(5 * t[k] + phase[2])
        M = np.array([[math.cos(a), -math.sin(a), jx], [math.sin(a), math.cos(a), jy], [0, 0, 1]]) @ base
        M = np.array([[1, 0, 0], [0, 1, 0], [tilt[0] / W, tilt[1] / HH, 1]]) @ M
        X = cx + dirn * x[k]
        ox, oy = 148 + (X - 148) * big, 105 + (cy - 105) * big          # nearer to the phone: bigger, and further from the middle
        C = np.array([[math.cos(turn), -math.sin(turn), ox], [math.sin(turn), math.cos(turn), oy], [0, 0, 1]]) @ np.diag([big / Q, big / Q, 1]) @ np.array([[1, 0, -50 * Q], [0, 1, -32 * Q], [0, 0, 1.0]])
        g = cv2.warpPerspective(S, M @ np.diag([.25, .25, 1]), (W, HH), flags=cv2.INTER_AREA, borderValue=95).astype(np.float32)
        full = M @ C
        half = cv2.resize(pic, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        T2 = full @ np.array([[2, 0, .5], [0, 2, .5], [0, 0, 1.0]])
        s2, m2 = cv2.warpPerspective(half, T2, (W, HH), flags=cv2.INTER_LINEAR), cv2.warpPerspective(np.ones_like(half), T2, (W, HH), flags=cv2.INTER_LINEAR)
        g = g * (1 - m2) + s2 * m2
        g *= shade
        if kind == "sun" or everything:                               # sun spots wander over the glass
            for (px, py), rad in zip(sun, sr):
                q, u = rad * .55, int(rad * 1.7)
                mx, my = px + 60 * math.sin(.4 * t[k] + px), py
                x0, x1, y0, y1 = max(0, int(mx) - u), min(W, int(mx) + u), max(0, int(my) - u), min(HH, int(my) + u)
                if x1 > x0 and y1 > y0:
                    g[y0:y1, x0:x1] += (170 if everything else 210) * (np.exp(-((np.arange(y0, y1) - my) ** 2) / (2 * q * q))[:, None] * np.exp(-((np.arange(x0, x1) - mx) ** 2) / (2 * q * q))[None])
        if glove0 < k / len(t) < glove1:
            c = full @ np.array([50 * Q + 22 * Q * math.sin(1.1 * t[k]), 46 * Q, 1])
            cv2.ellipse(g, (int(c[0] / c[2]), int(c[1] / c[2])), (75, 38), 25, 0, 360, 45 * light, -1, cv2.LINE_AA)
        if kind == "blur" or everything:
            L = int(r.integers(1, 6 if kind == "blur" else 4))
            if L > 1:
                g = cv2.blur(g, (L, 1 if r.random() < .5 else L))
        g += grain[k % 4] * noise
        v.write(cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR))
    v.release()
    return None if kind in ("hold", "late start", "pounds") else truth


def make(folder, many, seed=1):
    os.makedirs(folder, exist_ok=True)
    r, out = np.random.default_rng(seed), []
    d = Display(r)
    film(os.path.join(folder, "learn.mp4"), r, "clean", d, learn=True)
    for i in range(many):
        kind = KINDS[i % len(KINDS)]
        d.unit = "lb" if kind == "pounds" else "kg"
        kg = film(os.path.join(folder, f"made_{i + 1:03d}.mp4"), r, kind, d, slip=1 + i % B.SLIPS)
        out.append([f"made_{i + 1:03d}.mp4", 1 + i % B.SLIPS, kind, "" if kg is None else f"{kg:.2f}"])
    with open(os.path.join(folder, "truth.csv"), "w", newline="") as f:
        w = csv.writer(f)
        f.write("# MADE UP, drawn by a computer. NOT A MEASUREMENT\n")
        w.writerow(["film", "slip", "kind", "kg"]), w.writerows(out)
    return out


if __name__ == "__main__":
    print(len(make(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 15)), "films")
