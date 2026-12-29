"""Draws films of a luggage scale with a known number in every picture, and measures how well any_film.py reads them.

    python made_any_films.py               60 films -> prints right / wrong / not sure, writes RESULTS.md
    python made_any_films.py --films 6     a quick try
    python made_any_films.py --keep DIR    keeps the films

These are DRAWN films made by the same hands as the reader. Real films will be harder. The drawing differs from the training
pictures of the network (full scale, its own digit shapes, camera, glare, compression), but that is not the same as real."""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
import cv2
import numpy as np
import any_film as R

W, H, FPS = 960, 720, 30


def seg_digit(img, x, y, w, h, t, lit, colour, slant):
    """one digit drawn with its own shapes (not the ones of digits.py)"""
    on = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}[lit]
    m = h / 2; g = max(0.6, t * 0.07)
    P = lambda pts: np.array([[(px + (h - py) * slant + x) * 4, (py + y) * 4] for px, py in pts], np.int32)
    horizontal = {"a": 0, "g": m - t / 2, "d": h - t}
    for name, yy in horizontal.items():
        if name in on: cv2.fillConvexPoly(img, P([(g + t * .3, yy + t / 2), (g + t, yy), (w - g - t, yy), (w - g - t * .3, yy + t / 2), (w - g - t, yy + t), (g + t, yy + t)]), colour, cv2.LINE_AA)
    for name, (xx, ya, yb) in {"f": (0, 0, m), "b": (w - t, 0, m), "e": (0, m, h), "c": (w - t, m, h)}.items():
        if name in on: cv2.fillConvexPoly(img, P([(xx + t / 2, ya + g), (xx + t, ya + g + t * .5), (xx + t, yb - g - t * .5), (xx + t / 2, yb - g), (xx, yb - g - t * .5), (xx, ya + g + t * .5)]), colour, cv2.LINE_AA)


def draw_scale(style, text, unit):
    """the scale seen straight from the front, on a large canvas. Returns picture and the corners of the display"""
    im = np.zeros((H, W, 3), np.uint8); im[:] = style["ground"]
    rng = np.random.default_rng(style["seed"])
    for _ in range(40):
        c = tuple(int(v) for v in np.clip(np.array(style["ground"]) + rng.integers(-35, 35), 0, 255))
        cv2.circle(im, (int(rng.integers(W)), int(rng.integers(H))), int(rng.integers(5, 60)), c, -1)
    bw, bh = style["body"]
    cx, cy = W // 2, H // 2
    cv2.rectangle(im, (cx - bw // 2, cy - bh // 2), (cx + bw // 2, cy + bh // 2), style["case"], -1)
    cv2.ellipse(im, (cx, cy - bh // 2 - 40), (60, 50), 0, 0, 360, (70, 70, 70), 12)
    cv2.line(im, (cx, cy + bh // 2), (cx, H), (40, 60, 90), 26)
    lw, lh = style["lcd"]
    x0, y0 = cx - lw // 2, cy - lh // 2 - 30
    cv2.rectangle(im, (x0, y0), (x0 + lw, y0 + lh), style["panel"], -1)
    cv2.circle(im, (cx, y0 + lh + 60), 22, (60, 60, 200), -1)
    cv2.putText(im, "MAX 50kg", (cx - 55, y0 - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1, cv2.LINE_AA)
    dh = min(lh * style["dh"], lw * 0.80 / (5 * (1 + style["gap"])) / style["dw"]); dw = dh * style["dw"]; t = dh * style["t"]; gap = dw * style["gap"]
    whole, frac = text.split(".")
    n = len(whole) + len(frac)
    total = 3 * (dw + gap) + len(frac) * (dw + gap)
    x = x0 + lw * 0.05 + (3 - min(len(whole), 3)) * (dw + gap)          # leading places stay dark
    y = y0 + (lh - dh) / 2
    big = np.zeros((lh * 4, lw * 4), np.uint8)
    for i, ch in enumerate(whole + frac):
        if i == len(whole):
            cv2.circle(big, (int((x - gap * 0.5 - x0 + style["slant"] * t / 2) * 4), int((y + dh - t / 2 - y0) * 4)), int(t * .45 * 4), 255, -1, cv2.LINE_AA)
        seg_digit(big, x - x0, y - y0, dw, dh, t, int(ch), 255, style["slant"])
        x += dw + gap
    cv2.putText(big, unit, (int((x - x0) * 4), int((y + dh - y0) * 4)), cv2.FONT_HERSHEY_SIMPLEX, dh / 30 * 0.36 * 4, 255, max(2, int(dh / 14 * 4)), cv2.LINE_AA)
    a = cv2.resize(big, (lw, lh), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    roi = im[y0:y0 + lh, x0:x0 + lw].astype(np.float32)
    im[y0:y0 + lh, x0:x0 + lw] = (roi * (1 - a) + np.array(style["ink"], np.float32) * a).astype(np.uint8)
    corners = np.float32([[x0, y0], [x0 + lw, y0], [x0 + lw, y0 + lh], [x0, y0 + lh]])
    return im, corners


def make_style(rng, hard):
    kind = rng.choice(["grey", "grey", "blue", "green", "black"])
    panel, ink = {"grey": ((150, 165, 160), (35, 40, 40)), "blue": ((230, 190, 120), (60, 40, 20)), "green": ((150, 215, 185), (30, 50, 30)), "black": ((25, 22, 20), (90, 230, 250))}[kind]
    jitter = rng.integers(-15, 16)
    return dict(kind=kind, seed=int(rng.integers(1 << 30)), panel=tuple(int(v) for v in np.clip(np.array(panel) + jitter, 0, 255)), ink=ink,
                case=tuple(int(v) for v in rng.integers(20, 90, 3)) if rng.random() < .6 else tuple(int(v) for v in rng.integers(120, 200, 3)),
                ground=tuple(int(v) for v in rng.integers(40, 200, 3)), body=(int(rng.integers(380, 440)), int(rng.integers(340, 430))),
                lcd=(int(rng.integers(270, 340)), int(rng.integers(120, 160))), dh=rng.uniform(.55, .72), dw=rng.uniform(.46, .58),
                t=rng.uniform(.11, .16), gap=rng.uniform(.30, .44), slant=rng.uniform(0, .12),
                zoom=rng.uniform(.8, 1.35) if not hard else rng.uniform(.6, 1.3), turn=rng.uniform(-9, 9) if not hard else rng.uniform(-16, 16),
                tilt=rng.uniform(-.10, .10) if not hard else rng.uniform(-.2, .2), shake=rng.uniform(1, 5) if not hard else rng.uniform(3, 12),
                noise=rng.uniform(2, 7) if not hard else rng.uniform(4, 14), blur=rng.uniform(.3, 1.1) if not hard else rng.uniform(.6, 2.4),
                glare=rng.random() < (.3 if not hard else .6), light=rng.uniform(.75, 1.15) if not hard else rng.uniform(.45, 1.25),
                crf=int(rng.integers(23, 30) if not hard else rng.integers(29, 37)))


def pull(rng, frames):
    """a pull: up, a peak, slipping, going on lower. The scale shows a new number 6 times a second"""
    peak = rng.uniform(0.8, 24.0); after = peak * rng.uniform(.35, .7)
    t = np.arange(frames) / FPS; total = t[-1] + 1 / FPS
    up, top = total * .45, total * .55
    v = np.where(t < up, peak * (t / up) ** 1.3, np.where(t < top, peak * (1 - .03 * (t - up) / (top - up)), after + rng.normal(0, after * .02, frames)))
    held = v[(np.floor(t * 6) / 6 * FPS).astype(int).clip(0, frames - 1)]
    return np.round(np.clip(held, 0, None), 2)


def make_film(path, seed, hard, frames=90):
    rng = np.random.default_rng(seed)
    style = make_style(rng, hard)
    unit = "lb" if seed % 7 == 3 else "kg"
    values = pull(rng, frames)
    if unit == "lb": values = np.round(values / R.LB, 1 if values.max() / R.LB >= 100 else 2)
    tmp = tempfile.mkdtemp()
    pos = np.zeros(2); vel = np.zeros(2); changing = None
    glare_at = rng.uniform(-.35, .35, 2); glare_size = rng.uniform(18, 60); glare_move = rng.uniform(-30, 30, 2)
    cache = {}
    for i, v in enumerate(values):
        text = "%.2f" % v
        if text not in cache: cache[text] = draw_scale(style, text, unit)
        im, corners = cache[text]
        if i and text != "%.2f" % values[i - 1] and rng.random() < .35:          # the display is just changing: both numbers half
            prev = cache["%.2f" % values[i - 1]][0]
            im = cv2.addWeighted(im, .5, prev, .5, 0)
        vel = vel * .7 + rng.normal(0, style["shake"], 2); pos = pos * .9 + vel
        z = style["zoom"]
        M = cv2.getRotationMatrix2D((W / 2, H / 2 - 30), style["turn"] + rng.normal(0, .4), z)
        M[:, 2] += pos
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        k = style["tilt"]
        dst = src + np.float32([[k * 90, k * 40], [-k * 90, -k * 40], [k * 60, k * 30], [-k * 60, -k * 30]])
        P = cv2.getPerspectiveTransform(src, dst)
        T = np.vstack([M, [0, 0, 1]]) @ P
        out = cv2.warpPerspective(im, T, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32) * style["light"]
        if style["glare"]:
            c = cv2.perspectiveTransform(corners.mean(0)[None, None], T)[0, 0]
            gx = c[0] + glare_at[0] * style["lcd"][0] * z + glare_move[0] * math.sin(i / 17); gy = c[1] + glare_at[1] * style["lcd"][1] * z + glare_move[1] * math.sin(i / 23)
            yy, xx = np.mgrid[0:H, 0:W]
            spot = np.exp(-(((xx - gx) / (glare_size * 1.6)) ** 2 + ((yy - gy) / glare_size) ** 2) ** 1.5)
            out += spot[..., None] * 190
        out = cv2.GaussianBlur(out, (0, 0), style["blur"])
        speed = np.linalg.norm(vel)
        if speed > 4:                                                       # motion blur of the shaking hand
            n = int(min(15, speed * (.5 if hard else .3))) | 1
            ker = np.zeros((n, n), np.float32); d = vel / speed
            for s in np.linspace(-n / 2, n / 2, n * 2): ker[int(np.clip(n // 2 + d[1] * s, 0, n - 1)), int(np.clip(n // 2 + d[0] * s, 0, n - 1))] = 1
            out = cv2.filter2D(out, -1, ker / ker.sum())
        out += rng.normal(0, style["noise"], out.shape)
        cv2.imwrite(os.path.join(tmp, "%04d.png" % i), np.clip(out, 0, 255).astype(np.uint8))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "%04d.png"), "-c:v", "libx264", "-preset", "veryfast", "-crf", str(style["crf"]), "-pix_fmt", "yuv420p", path], check=True)
    shutil.rmtree(tmp)
    return dict(values=[float(x) for x in values], unit=unit, hard=hard, style=style)


def one(args):
    k, folder, frames = args
    cv2.setNumThreads(1)
    hard = k % 2 == 1
    path = os.path.join(folder, "film_%03d.mp4" % k)
    truth = make_film(path, 1000 + k, hard, frames)
    got = R.run(path, out=os.path.join(folder, "film_%03d_result" % k), quiet=True)
    right = wrong = unsure = 0; wrongs = []
    for i, (g, t, why) in enumerate(zip(got["values"], truth["values"], got["why"])):
        if g is None: unsure += 1
        elif abs(g - t) < 0.0051 or (i and abs(g - truth["values"][i - 1]) < 0.0051 and t != truth["values"][i - 1] and abs(g - truth["values"][i - 1]) < 0.0051): right += 1
        else: wrong += 1; wrongs.append((i, t, g))
    s = got["summary"]; tp = max(truth["values"])
    peak = "none" if not s else "right" if abs(s["peak"] - tp) < 0.0051 else "too low, warned" if s["peak"] < tp and s["doubt_near_peak"] else "WRONG"
    unit = "not sure" if got["unit"] is None else "right" if got["unit"] == truth["unit"] else "WRONG"
    return dict(k=k, hard=hard, kind=str(truth["style"]["kind"]), right=right, wrong=wrong, unsure=unsure, frames=len(truth["values"]), peak=peak, unit=unit, wrongs=wrongs[:6])


def table(rows):
    out = ["| Films | pictures | right | wrong | not sure | highest value: right / warned too low / wrong / none | unit: right / not sure / wrong |", "|---|---|---|---|---|---|---|"]
    for name, sel in (("all", rows), ("normal", [r for r in rows if not r["hard"]]), ("hard", [r for r in rows if r["hard"]])):
        if not sel: continue
        n = sum(r["frames"] for r in sel); c = lambda key, val: sum(r[key] == val for r in sel)
        out.append("| %s (%d) | %d | %.1f %% | %.2f %% | %.1f %% | %d / %d / %d / %d | %d / %d / %d |" % (name, len(sel), n, 100 * sum(r["right"] for r in sel) / n, 100 * sum(r["wrong"] for r in sel) / n, 100 * sum(r["unsure"] for r in sel) / n,
                   c("peak", "right"), c("peak", "too low, warned"), c("peak", "WRONG"), c("peak", "none"), c("unit", "right"), c("unit", "not sure"), c("unit", "WRONG")))
    return "\n".join(out)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--films", type=int, default=60); a.add_argument("--keep"); a.add_argument("--frames", type=int, default=90); a.add_argument("--first", type=int, default=0); a.add_argument("--write", action="store_true")
    o = a.parse_args()
    folder = o.keep or tempfile.mkdtemp(); os.makedirs(folder, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(os.cpu_count()) as pool: rows = list(pool.map(one, [(k, folder, o.frames) for k in range(o.first, o.first + o.films)]))
    print(table(rows))
    for r in rows:
        if r["wrong"] or r["peak"] == "WRONG" or r["unit"] == "WRONG": print("film %d (%s%s): %d wrong %s, peak %s, unit %s" % (r["k"], r["kind"], ", hard" if r["hard"] else "", r["wrong"], r["wrongs"], r["peak"], r["unit"]))
    none = [r["k"] for r in rows if r["right"] == 0]
    print("films with no number at all: %d %s" % (len(none), none[:20]))
    if o.write:
        json.dump(rows, open(os.path.join(R.os.path.dirname(os.path.abspath(__file__)), "results_any_films.json"), "w"))
    if not o.keep: shutil.rmtree(folder)
