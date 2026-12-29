"""Draws side films of a toy car in sand with known numbers, reads them with car_film.py and counts. ALL MADE UP, NOTHING IS A MEASUREMENT.

    python made_car_films.py [films] [first seed]        (the alarm is compared too if jetson_smart/stuck_alarm_kit is there)

Kinds: drive, slip (half of the way lost), dig (drives, then spins and sinks), stand, back. Every second film is hard:
more shake, shadow, sun spot, sand on the dots, motion blur, noise."""
import collections, math, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
import car_film as C

W, H, FPS, R = 1280, 720, 30, 25.0          # picture; wheel radius in mm
KINDS = ["drive", "slip", "dig", "stand", "back"]


def motion(kind, r, n):
    """per picture: wheel angle (rad), place of the car (mm), sinkage (mm)"""
    v = r.uniform(50, 90)
    wheel, ground, sink = np.zeros(n), np.zeros(n), np.zeros(n)
    t = np.arange(n) / FPS
    go = np.clip((t - 0.8) / 0.5, 0, 1)
    if kind == "drive": wheel, ground = v * go, v * go
    if kind == "back": wheel, ground = -v * go, -v * go
    if kind == "slip": wheel, ground = v * go * 1.6, v * go * 1.6 * r.uniform(.25, .4)
    if kind == "dig":
        t0 = r.uniform(1.8, 2.6); fade = np.clip((t - t0) / 0.8, 0, 1)
        wheel = v * go * (1 + 0.6 * fade); ground = v * go * (1 - fade)
        sink = np.clip((t - t0) / (n / FPS - t0), 0, 1) * r.uniform(8, 16)
    angle = np.cumsum(wheel / R) / FPS
    way = np.cumsum(ground) / FPS
    return angle, way, sink, wheel, ground


def make(path, seed, hard, seconds=5.0):
    r = np.random.default_rng(seed)
    kind = KINDS[seed % len(KINDS)]
    n = int(seconds * FPS)
    angle, way, sink, wheel, ground = motion(kind, r, n)
    ppm = r.uniform(2.0, 2.5)                                    # pixels a mm: the picture is 50 to 65 cm wide
    base = 500                                                   # the sand, px
    left = (W - 200 * ppm) / 2
    start = (W - way[-1] * ppm) / 2                              # the car stays in the picture
    sand = np.clip(np.array([120, 165, 195]) + r.normal(0, 16, (H // 2, W // 2, 1)), 0, 255).astype(np.uint8)
    sand = cv2.resize(sand, (W, H))
    sky = np.full((H, W, 3), r.uniform(90, 200, 3), np.uint8)
    turn = r.uniform(0, 6.3, 2)
    grime = r.random((5, 40, 3))                                 # sand stuck on the dots
    shadow_x = r.uniform(200, 1000); sun = (r.uniform(200, 1100), r.uniform(330, 520))
    shake = np.zeros(2); spin = 0.0
    v = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))

    def draw(a, x, z):
        im = sky.copy()
        im[base - int(20 * ppm):] = sand[base - int(20 * ppm):]
        px = lambda mx, my: (int(round((start + mx * ppm) * 8)), int(round((base - my * ppm) * 8)))    # 1/8 pixel
        disc = lambda mx, my, rad, col: cv2.circle(im, px(mx, my), int(rad * ppm * 8), col, -1, cv2.LINE_AA, 3)
        cx = x
        body = np.array([px(cx - 80, R + 5 - z), px(cx + 80, R + 5 - z), px(cx + 70, R + 48 - z), px(cx - 60, R + 48 - z)])
        cv2.fillConvexPoly(im, body, (60, 60, 60), cv2.LINE_AA, 3)
        disc(cx, R + 30 - z, 8, (60, 200, 40))
        for i, off in enumerate((-55, 55)):
            disc(cx + off, R - z, R, (25, 25, 25)); disc(cx + off, R - z, R * .45, (170, 170, 170))
            disc(cx + off, R - z, 5.5, (210, 90, 20))
            th = a + turn[i]
            disc(cx + off + 17 * math.cos(th), R - z - 17 * math.sin(th), 5, (190, 40, 230))
        if hard:                                                 # grains of sand over the dots
            for d, (mx, my) in enumerate([(cx, R + 30 - z), (cx - 55, R - z), (cx + 55, R - z)]):
                for g in grime[d][:14]: disc(mx + (g[0] - .5) * 14, my + (g[1] - .5) * 14, .6 + g[2], (120, 160, 190))
        im[base:] = sand[base:]                                  # what has sunk is hidden
        for mx in (0, 200):                                      # the flat stick in front, with its two marks
            x0 = left
            cv2.rectangle(im, (int(x0 - 25), base + 14), (int(x0 + 200 * ppm + 25), base + 50), (90, 130, 170), -1)
        for mx in (0, 200):
            cv2.circle(im, (int((left + mx * ppm) * 8), (base + 32) * 8), int(5 * ppm * 8), (30, 30, 215), -1, cv2.LINE_AA, 3)
        return im.astype(np.float32)

    for k in range(n):
        if hard and abs(wheel[k]) > 0:                           # motion blur: the shutter is open for a part of the picture time
            d = [0.0, .2, .4]
            im = sum(draw(angle[k] + wheel[k] / R * s / FPS, way[k] + ground[k] * s / FPS, sink[k]) for s in d) / 3
        else: im = draw(angle[k], way[k], sink[k])
        if hard:
            yy, xx = np.mgrid[0:H, 0:W]
            im *= np.where(xx + 0.4 * yy < shadow_x + 200, 0.6, 1.0)[..., None]
            im += (110 * np.exp(-(((xx - sun[0]) / 90) ** 2 + ((yy - sun[1]) / 60) ** 2)))[..., None]
        shake = shake * .85 + r.normal(0, 4.0 if hard else 1.2, 2); spin = spin * .85 + r.normal(0, .35 if hard else .1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), spin, 1.0); M[:, 2] += shake
        im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        im = cv2.GaussianBlur(im, (0, 0), 1.4 if hard else .7) + r.normal(0, 7 if hard else 3, (H, W, 1))
        v.write(np.clip(im, 0, 255).astype(np.uint8))
    v.release()
    return dict(kind=kind, wheel=wheel, ground=ground, way=way, sink=sink)


def kit():
    for p in (os.environ.get("ALARM_KIT"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "jetson_smart", "stuck_alarm_kit")):
        if p and os.path.exists(os.path.join(p, "replay.py")):
            sys.path.insert(0, p)
            import replay
            return replay


def one(job):
    seed, hard, folder = job
    cv2.setNumThreads(1)
    path = os.path.join(folder, "car_%03d.mp4" % seed)
    true = make(path, seed, hard)
    seen, fps = C.watch(path, 2 * R)
    rows = C.numbers(seen, fps, 2 * R)
    c = collections.Counter()
    half = int(round(C.HALF * fps))
    for row in rows:
        i = min(int(round(row["t_s"] * fps)), len(true["way"]) - 1)
        span = slice(max(0, i - half), i + half + 1)
        for k, key, tol in (("wheel", "wheel", lambda t: max(15, .1 * abs(t))), ("ground", "ground", lambda t: max(15, .1 * abs(t))),
                            ("way", "way", lambda t: max(5, .03 * abs(t))), ("sink", "sink", lambda t: 3.0)):
            t = float(np.mean(true[key][span])) if key in ("wheel", "ground") else float(true[key][i])
            if key == "way": t -= float(np.median(true["way"][:int(fps / 2)]))
            got = row[k]
            c[k, "not sure" if got is None else "right" if abs(got - t) <= tol(t) else "wrong"] += 1
    calls = None
    replay = kit()
    if replay:
        csv_ = path + ".csv"; C.write(rows, csv_)
        truth_log = []
        for k in range(len(rows)):
            span = slice(max(0, k * 3 - half), k * 3 + half + 1)
            truth_log.append((k * .1, int(round(np.mean(true["wheel"][span]))), int(round(np.mean(true["ground"][span])))))
        first = lambda log: next((t for t, s, *_ in replay.replay(log, radius=R / 1000) if s == "stop now"), None)
        a, b = first(truth_log), first(replay.read(csv_))
        calls = "both quiet" if a is None and b is None else "both call, within 0.5 s" if a is not None and b is not None and abs(a - b) <= 0.5 else \
                "missed" if b is None else "false call" if a is None else "call at another time"
    os.remove(path)
    return dict(seed=seed, hard=hard, kind=true["kind"], c=c, calls=calls)


if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    with tempfile.TemporaryDirectory() as d, ProcessPoolExecutor() as ex:
        rows = list(ex.map(one, [(first + i, i % 2 == 1, d) for i in range(many)]))
    print("%d films, seeds %d.." % (many, first))
    print("| What | films | right | wrong | not sure |\n|---|---|---|---|---|")
    for name, pick in (("all", lambda r: True), ("easy", lambda r: not r["hard"]), ("hard", lambda r: r["hard"])):
        c = sum((r["c"] for r in rows if pick(r)), collections.Counter())
        for k in ("wheel", "ground", "way", "sink"):
            n = sum(c[k, s] for s in ("right", "wrong", "not sure"))
            print("| %s, %s | %d | %.1f %% | %.1f %% | %.1f %% |" % (name, dict(wheel="wheel rim speed", ground="car speed", way="way", sink="sinkage")[k],
                  sum(pick(r) for r in rows), *[100 * c[k, s] / n for s in ("right", "wrong", "not sure")]))
    if rows[0]["calls"]:
        print("\n'stop now' of the alarm, from the film against from the truth:", dict(collections.Counter(r["calls"] for r in rows)))
        print("by kind:", {k: dict(collections.Counter(r["calls"] for r in rows if r["kind"] == k)) for k in KINDS})
    bad = [(r["seed"], r["kind"], r["hard"], {k: r["c"][k, "wrong"] for k in ("wheel", "ground", "way", "sink") if r["c"][k, "wrong"]}) for r in rows]
    print("films with wrong lines:", [b for b in bad if b[3]][:20])
