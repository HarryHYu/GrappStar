"""The second way, without a digital scale: a spring scale or a rubber band with two coloured dots of tape.

    python spring.py FILM.mp4 --cal 1.0=0 --cal 4.0=2

Stick a RED dot at the top end of the spring (or band) and a GREEN dot at the bottom end. Film so that both are always seen,
from the side, the phone not moving nearer or farther. --cal T=KG says: at second T exactly KG hung on it (0 = nothing but
the hook; 2 = a full 2 litre bottle). Give at least two. The program measures how far apart the dots are in every picture and
reads the kilos from a straight line through your weights. A rubber band is not a straight line: give three or four weights.
A picture where a dot is missing or unclear is "not sure". A pull beyond your biggest weight is marked "beyond calibration"."""
import argparse, csv, os, sys
import cv2
import numpy as np
import any_film as R

COLOURS = {"red": [((0, 110, 60), (9, 255, 255)), ((170, 110, 60), (180, 255, 255))], "green": [((40, 90, 50), (90, 255, 255))]}


def dot(hsv, name):
    """middle of the dot of that colour; None if there is none, or two that could be it"""
    m = sum(cv2.inRange(hsv, np.array(a), np.array(b)).astype(np.uint16) for a, b in COLOURS[name]).clip(0, 255).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, _, stats, centres = cv2.connectedComponentsWithStats(m)
    found = sorted(((stats[i, 4], i) for i in range(1, n) if stats[i, 4] >= 20), reverse=True)
    if not found or (len(found) > 1 and found[1][0] > 0.5 * found[0][0]): return None
    return centres[found[0][1]], float(np.sqrt(found[0][0]))


def distances(path):
    out, fps = [], 30.0
    for frame, fps, scale in R.load(path):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        a, b = dot(hsv, "red"), dot(hsv, "green")
        out.append(None if a is None or b is None else float(np.linalg.norm(a[0] - b[0])))
    return out, fps


def convert(dist, fps, cal):
    """cal: list of (second, kg). Returns kg or None per picture, and a note per picture"""
    points = []
    for t, kg in cal:
        near = [d for d in dist[max(0, int((t - 0.3) * fps)):int((t + 0.3) * fps) + 1] if d is not None]
        if len(near) < 3 or np.ptp(near) > 0.05 * np.median(near): sys.exit("at %.1f s the dots are not clear and still: take another second" % t)
        points.append((float(np.median(near)), kg))
    points.sort()
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    if len(points) < 2 or xs[-1] - xs[0] < 0.04 * xs[0] or any(b <= a for a, b in zip(ys, ys[1:])): sys.exit("the two weights stretch it too little, or the heavier one stretches it less")
    kg, note = [], []
    for i, d in enumerate(dist):
        if d is None: kg.append(None); note.append("dot not seen"); continue
        k = float(np.interp(d, xs, ys))
        if d > xs[-1]: k = ys[-1] + (d - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
        if d < xs[0]: k = ys[0]
        kg.append(round(k, 2)); note.append("beyond calibration" if d > xs[-1] * 1.02 else "sure")
    return kg, note


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("film"); a.add_argument("--cal", action="append", required=True); a.add_argument("--out")
    o = a.parse_args()
    dist, fps = distances(o.film)
    kg, note = convert(dist, fps, [tuple(float(x.replace(",", ".")) for x in c.split("=")) for c in o.cal])
    out = o.out or os.path.splitext(o.film)[0] + "_result"; os.makedirs(out, exist_ok=True)
    times = [i / fps for i in range(len(kg))]
    with open(os.path.join(out, "table.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["picture", "time_s", "kg", "state"]); w.writerows([i, "%.3f" % t, "" if k is None else k, n] for i, (t, k, n) in enumerate(zip(times, kg, note)))
    s = R.summarise(kg, fps, "kg")
    cv2.imwrite(os.path.join(out, "curve.png"), R.curve_picture(times, kg, s, os.path.basename(o.film) + ", kg over time (spring)"))
    if not s: sys.exit("NOT SURE: the dots were never both seen")
    print("highest: %.2f kg at %.2f s%s" % (s["peak"], times[s["peak_frame"]], "  (BEYOND your biggest weight: a guess)" if note[s["peak_frame"]] != "sure" else ""))
    print("after slipping: " + ("%.2f kg" % s["after"] if s["after"] is not None else "no clear drop seen"))
    print("all in " + out)
