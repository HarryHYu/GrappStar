#!/usr/bin/env python3
"""A side film of a toy car in sand -> how fast the wheel rim goes, how fast the car goes, how deep it has sunk.

    python car_film.py drive.mp4 --wheel 5          (wheel diameter over the tyre, in cm)

Dots: GREEN on the body, BLUE on each wheel hub, PINK near the tyre of each wheel, two RED marks 20 cm apart on a flat stick.
The CSV can go straight into jetson_smart/stuck_alarm_kit/replay.py. Where it cannot see, it says so: no number is made up."""
import argparse, csv, math, os, sys
import cv2
import numpy as np

# colour ranges in OpenCV's HSV (hue 0..180)
COLOURS = dict(red=[(0, 8), (173, 180)], green=[(40, 90)], blue=[(95, 130)], pink=[(138, 171)])
STEP = 0.1          # one line of the log every this many seconds
HALF = 0.15         # half of the window that a speed is taken over, s


def blobs(hsv, colour):
    """round spots of one colour: list of (x, y, radius)"""
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    hue = np.zeros(h.shape, bool)
    for a, b in COLOURS[colour]: hue |= (h >= a) & (h < b)
    m = (hue & (s > 105) & (v > 55)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, w, hh, area = st[i]
        if area < 25 or area > 0.01 * h.size or max(w, hh) > 1.9 * min(w, hh): continue
        if area < 0.55 * w * hh: continue                       # half covered or ragged: the middle would be wrong
        out.append((float(cen[i][0]), float(cen[i][1]), math.sqrt(area / math.pi)))
    return out


class Tracker:
    """follows the dots of one film. All places are given in mm in the frame of the stick: x along it, y down"""

    def __init__(self, marks_mm, wheel_mm):
        self.marks, self.R = marks_mm, wheel_mm / 2
        self.stick = None; self.scale = []; self.last = {}; self.age = {}; self.off = {}

    def find_stick(self, reds):
        best = None
        for i, a in enumerate(reds):
            for b in reds[i + 1:]:
                p, q = sorted([a, b])
                dx, dy = q[0] - p[0], q[1] - p[1]
                if dx < 100 or abs(dy) > 0.25 * dx or max(p[2], q[2]) > 1.6 * min(p[2], q[2]): continue
                if self.stick is None: score = dx
                else: score = -(math.hypot(p[0] - self.stick[0][0], p[1] - self.stick[0][1]) + math.hypot(q[0] - self.stick[1][0], q[1] - self.stick[1][1]))
                if best is None or score > best[0]: best = (score, p[:2], q[:2])
        return None if best is None else (np.array(best[1]), np.array(best[2]))

    def near(self, name, found, gate):
        """the spot that goes on from where this one was; any single one if it was lost for long"""
        if name in self.last and self.age.get(name, 0) < 6:
            d = [(np.linalg.norm(p - self.last[name]), k) for k, p in enumerate(found)]
            d = [x for x in d if x[0] < gate * (1 + self.age.get(name, 0))]
            return found[min(d)[1]] if d else None
        return found[0] if len(found) == 1 else None

    def frame(self, img):
        """-> dict name -> np.array(x, y) in mm, only what was seen surely"""
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        stick = self.find_stick(blobs(hsv, "red"))
        for k in self.age: self.age[k] += 1
        if stick is None: return {}
        a, b = stick
        length = float(np.linalg.norm(b - a))
        if len(self.scale) >= 10 and abs(length / np.median(self.scale) - 1) > 0.05: return {}      # one mark is not the mark
        self.scale.append(length); self.scale = self.scale[-90:]; self.stick = stick
        u = (b - a) / length; v = np.array([-u[1], u[0]]); ppm = length / self.marks
        to = lambda s: np.array([np.dot(np.array(s[:2]) - a, u), np.dot(np.array(s[:2]) - a, v)]) / ppm
        got = {}
        body = self.near("body", [to(s) for s in blobs(hsv, "green")], 25)
        if body is not None: got["body"] = body
        blue = [to(s) for s in blobs(hsv, "blue")]
        pink = [to(s) for s in blobs(hsv, "pink")]
        hubs = {}
        if all(n in self.last and self.age.get(n, 0) < 6 for n in ("left", "right")):
            for n in ("left", "right"):
                p = self.near(n, blue, 25)
                if p is not None: hubs[n] = p
        else:                                            # first pictures, or lost for long: the two blue spots at one height
            pairs = [(abs(p[1] - q[1]), i, j) for i, p in enumerate(blue) for j, q in enumerate(blue) if p[0] < q[0] - 2 * self.R and abs(p[1] - q[1]) < self.R]
            if pairs:
                _, i, j = min(pairs); hubs = dict(left=blue[i], right=blue[j])
            elif body is not None:                       # only one hub shows: the body dot, between the wheels, says which
                for p in blue:
                    dx, dy = p - body
                    if self.R < abs(dx) < 6 * self.R and 0 < dy < 4 * self.R and any(0.35 * self.R < np.linalg.norm(q - p) < 1.1 * self.R for q in pink):
                        hubs["left" if dx < 0 else "right"] = p
        if body is not None:                              # a hub under sand or shadow: it sits fixed to the body
            for n in hubs: self.off[n] = hubs[n] - body
        for n in ("left", "right"):
            h = hubs.get(n)
            if h is None and body is not None and n in self.off: h = body + self.off[n]
            if h is None: continue
            if n in hubs: got[n] = h
            rim = [p for p in pink if 0.35 * self.R < np.linalg.norm(p - h) < 1.1 * self.R]
            if len(rim) == 1: got[n + "_rim"] = rim[0]; got[n] = h
        for n in ("body", "left", "right"):
            if n in got: self.last[n] = got[n]; self.age[n] = 0
        return got


def watch(path, wheel_mm, marks_mm=200.0, check=None):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened(): sys.exit("cannot open " + path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    t, seen, best = Tracker(marks_mm, wheel_mm), [], None
    while True:
        ok, img = cap.read()
        if not ok: break
        if img.shape[1] > 1920: img = cv2.resize(img, None, fx=1920 / img.shape[1], fy=1920 / img.shape[1])
        seen.append(t.frame(img))
        if check and (best is None or len(seen[-1]) > best[0]): best = (len(seen[-1]), img.copy())
    if check and best:                                   # the picture with the most dots, every spot named: look at it
        pic = best[1].copy()
        hsv = cv2.cvtColor(best[1], cv2.COLOR_BGR2HSV)
        for name in COLOURS:
            for x, y, r in blobs(hsv, name):
                cv2.circle(pic, (int(x), int(y)), int(r) + 5, (0, 0, 0), 2); cv2.putText(pic, name, (int(x) + 8, int(y) - 8), 0, 0.5, (0, 0, 0), 1)
        cv2.imwrite(check, pic)
    return seen, fps


def numbers(seen, fps, wheel_mm):
    """the lines of the log, one every 0.1 s. None where it is not sure"""
    n = len(seen); R = wheel_mm / 2
    turns = {}                                           # per wheel: angle step (rad) from picture i-1 to i, or nan
    for w in ("left", "right"):
        arm = [s[w + "_rim"] - s[w] if w + "_rim" in s else None for s in seen]
        lengths = [np.linalg.norm(a) for a in arm if a is not None]
        usual = np.median(lengths) if lengths else 0
        ang = [None if a is None or abs(np.linalg.norm(a) / usual - 1) > 0.2 else math.atan2(a[1], a[0]) for a in arm]
        step = np.full(n, np.nan)
        for i in range(1, n):
            if ang[i] is None: continue
            gap = next((g for g in (1, 2) if i >= g and ang[i - g] is not None), None)     # one hidden picture may be bridged
            if gap is None: continue
            d = (ang[i] - ang[i - gap] + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < (2.1 if gap == 1 else 1.6):      # a third of a turn and more between two pictures: which way round?
                step[i - gap + 1:i + 1] = d / gap
        turns[w] = step
    body = np.array([s.get("body", (np.nan, np.nan)) for s in seen], float)
    first = body[:int(0.8 * fps)]                        # "zero" is where it stood at the start; seen later is too late
    first = first[~np.isnan(first[:, 0])]
    x0, y0 = (np.median(first[:, 0]), np.median(first[:, 1])) if len(first) >= 5 else (np.nan, np.nan)
    rows, total = [], 0.0
    half = max(2, int(round(HALF * fps)))
    for k in range(int((n - 1) / fps / STEP) + 1):
        t = k * STEP; c = int(round(t * fps))
        lo, hi = max(0, c - half), min(n, c + half + 1)
        speeds = []
        for w, step in turns.items():
            part = step[lo + 1:hi]; good = part[~np.isnan(part)]
            if len(part) and len(good) >= max(3, 0.7 * len(part)):
                if len(good) > 2 and np.max(np.abs(good - np.median(good))) > 1.2: continue        # jumps: a wrong spot
                speeds.append(float(np.mean(good)) * fps * R)
        wheel = max(speeds, key=abs) if speeds else None            # if one wheel spins faster, that is the one that digs
        ii = np.arange(lo, hi); ok = ~np.isnan(body[lo:hi, 0])
        ground = way = sink = None
        if ok.sum() >= max(4, 0.7 * len(ii)):
            ground = float(np.polyfit(ii[ok] / fps, body[lo:hi, 0][ok], 1)[0])
            if not np.isnan(x0):
                way = float(np.median(body[lo:hi, 0][ok] - x0 - ground * (ii[ok] / fps - t)))
                sink = float(np.median(body[lo:hi, 1][ok]) - y0)
        if wheel is not None: total += wheel * STEP / (2 * math.pi * R)
        rows.append(dict(t_s=round(t, 1), wheel=wheel, ground=ground, way=way, sink=sink, turns=total, wheels=len(speeds)))
    return rows


def write(rows, out):
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "wheel_mm_s", "ground_mm_s", "wheel_known", "way_mm", "sink_mm", "turns"])
        for r in rows:
            # the alarm's program wants a whole number for the wheel: 0 (it then says nothing) and wheel_known = 0
            w.writerow(["%.1f" % r["t_s"], 0 if r["wheel"] is None else round(r["wheel"]), "" if r["ground"] is None or r["wheel"] is None else round(r["ground"]),
                        0 if r["wheel"] is None else 1, "" if r["way"] is None else round(r["way"]), "" if r["sink"] is None else round(r["sink"], 1), round(r["turns"], 2)])


def curve(rows, out):
    W, H = 1200, 700
    im = np.full((H, W, 3), 255, np.uint8)
    end = max(rows[-1]["t_s"], 0.1)
    def panel(top, keys, label):
        vals = [r[k] for r in rows for k, _ in keys if r[k] is not None]
        lo, hi = min(vals + [0]), max(vals + [1]); span = hi - lo or 1
        Y = lambda v: int(top + 280 - (v - lo) / span * 250); X = lambda t: int(80 + t / end * (W - 110))
        cv2.line(im, (80, Y(0)), (W - 30, Y(0)), (200, 200, 200), 1)
        for v in (lo, hi): cv2.putText(im, "%.0f" % v, (10, Y(v) + 5), 0, 0.6, (60, 60, 60), 1)
        cv2.putText(im, label, (90, top + 20), 0, 0.65, (0, 0, 0), 1, cv2.LINE_AA)
        for k, colour in keys:
            for r in rows:
                if r[k] is not None: cv2.circle(im, (X(r["t_s"]), Y(r[k])), 3, colour, -1, cv2.LINE_AA)
        for r in rows:
            if any(r[k] is None for k, _ in keys): cv2.line(im, (X(r["t_s"]), top + 285), (X(r["t_s"]), top + 295), (0, 140, 255), 2)
    panel(20, [("wheel", (200, 80, 160)), ("ground", (60, 150, 40))], "mm/s: wheel rim (pink), car (green). Orange ticks: not sure")
    panel(370, [("sink", (30, 30, 30))], "sunk, mm (up = deeper). Time 0 to %.1f s" % end)
    cv2.imwrite(out, im)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("film"); a.add_argument("--wheel", type=float, required=True, help="diameter over the tyre, cm")
    a.add_argument("--marks", type=float, default=20.0, help="between the two red marks, cm"); a.add_argument("--out")
    o = a.parse_args(argv)
    out = o.out or os.path.splitext(o.film)[0] + "_result"
    os.makedirs(out, exist_ok=True)
    check = os.path.join(out, "check.jpg")
    if os.path.exists(check): os.remove(check)
    seen, fps = watch(o.film, o.wheel * 10, o.marks * 10, check)
    if not seen: sys.exit("the film has no pictures")
    rows = numbers(seen, fps, o.wheel * 10)
    write(rows, os.path.join(out, "drive.csv")); curve(rows, os.path.join(out, "curve.png"))
    n = len(rows); know = lambda k: sum(r[k] is not None for r in rows)
    sinks = [r["sink"] for r in rows if r["sink"] is not None]
    print("lines: %d (%.1f s). Sure: wheel %d, car %d, sinkage %d" % (n, rows[-1]["t_s"], know("wheel"), know("ground"), know("sink")))
    if sinks: print("deepest: %.0f mm" % max(sinks))
    if not sinks or know("wheel") < 0.8 * n: print("CHECK: much is not sure. Look at check.jpg (is every dot named?) and do not trust the alarm's replay.")
    print("all in " + out + ". Alarm: python replay.py %s --radius %.3f" % (os.path.join(out, "drive.csv"), o.wheel / 200))


if __name__ == "__main__":
    main()
