"""Draws the pictures of SMART_ROVER.md.   python3 tools/make_pictures.py [FOLDER WITH REAL PICTURES made by fetch_real.py]"""
import glob
import json
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import cv2  # noqa: E402
import numpy as np  # noqa: E402

from smart_rover.anchor_spot import SpotFinder  # noqa: E402
from smart_rover.camera_motion import MotionEye, follow, pick_points, solve  # noqa: E402
from smart_rover.desk import GREEN, WHITE, YELLOW, panel  # noqa: E402
from smart_rover.draw import spot_picture  # noqa: E402
from smart_rover.ground_shape import measure  # noqa: E402
from smart_rover.seeing import Look  # noqa: E402
from smart_rover.sim.scene import Scene, rover_camera  # noqa: E402
from smart_rover.stuck import StuckJudge  # noqa: E402

OUT = os.path.join(HERE, "..", "pictures")


class Nobody:                    # drawn pictures say nothing about people
    def look(self, img):
        return Look(True)


def real(folder, first=170, n=50):
    from real_video import at, camera, load
    pics, od, cm = load(folder)
    cam = camera(.71, -6)
    eye, j = MotionEye(cam), StuckJudge()
    imgs = []
    for t, f in pics[first:first + n]:
        img = cv2.imread(f)
        w = at(od, t)
        m = eye.update(img, t)
        a = j.update(t, w[0], w[1], w[0], w[1], m)
        imgs.append((img, w, m, a))
    g0, g1 = (cv2.cvtColor(q[0], cv2.COLOR_BGR2GRAY) for q in imgs[-2:])
    p, q, ok = follow(g0, g1, pick_points(g0))
    x, _, inl, _ = solve(cam, p[ok], q[ok])
    img, w, m, a = imgs[-1]
    big = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    for u, v, i in zip(p[ok] * 2, q[ok] * 2, inl):
        e = v + 2 * (v - u)
        c = (255, 200, 0) if i else (190, 190, 190)
        cv2.arrowedLine(big, tuple(int(z) for z in u), tuple(int(z) for z in e), (0, 0, 0), 5, cv2.LINE_AA, tipLength=.3)
        cv2.arrowedLine(big, tuple(int(z) for z in u), tuple(int(z) for z in e), c, 2, cv2.LINE_AA, tipLength=.3)
    s = SpotFinder(cam).suggest(img)
    return panel(big, [(f"Real robot. Its wheels say {w[0]:.2f} m/s, the camera says {m.v:.2f} m/s.  Stuck? {100 * a.p:.0f} %: {a.state}", WHITE), (s.text, YELLOW)], 120)


def garden(name, stick, *a, **k):
    cam, s = rover_camera(), Scene(*a, **k)
    r = np.random.default_rng(1)
    pics = [s.view(cam, 0, -.55 + .55 * i / 8, pitch_add=r.normal(0, .15), seed=i) for i in range(9)]
    q = SpotFinder(cam, watcher=Nobody()).suggest(pics[-1], measure(cam, pics), 0, 0, soil_checked=stick)
    print(name, q.text, q.spot and s.truth(*q.spot, .2, .32))
    cv2.imwrite(os.path.join(OUT, name), panel(spot_picture(pics[-1], cam, q), [(q.text, GREEN if q.spot else YELLOW)], 120), [1, 90])


def chart():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = json.load(open(os.path.join(HERE, "..", "results", "compare.json")))["summary"]
    ways = [("simple", "Present program", "#9c9c9c"), ("gentle", "Present program, first pull 8 N, not 15 N", "#666666"), ("smart", "Smart guide", "#257de0")]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=200)
    y, ticks = 0.0, []
    for key, title in (("free", "Rover free"), ("anchor_out", "Anchor torn out"), ("lifted", "Rear wheels lifted")):
        ax.text(0, y - .62, title, fontsize=12, fontweight="bold", color="#191919")
        for w, lab, col in ways:
            v = d["all"][w][key]
            ax.barh(y, v["percent"], height=.62, color=col)
            lo, hi = v["range95"]
            ax.plot([lo, hi], [y, y], color="#191919", lw=1)
            ax.text(max(hi, v["percent"]) + .8, y, f"{v['percent']:.0f} %" if v["percent"] >= 1 or not v["n"] else f"{v['percent']:.1f} %", va="center", fontsize=11, color="#191919")
            ticks.append((y, lab))
            y += .78
        y += .85
    ax.set_yticks([t[0] for t in ticks], [t[1] for t in ticks], fontsize=10, color="#191919")
    ax.set_xlim(0, 55)
    ax.set_ylim(y - 1.1, -1.0)
    ax.set_xticks([0, 10, 20, 30, 40, 50], [f"{v} %" for v in (0, 10, 20, 30, 40, 50)], color="#666666", fontsize=9)
    ax.xaxis.grid(True, color="#e6e6e6", lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.suptitle(f"{d['situations']} simulated stuck situations. Nothing here was measured", x=.02, ha="left", fontsize=13, color="#191919")
    fig.text(.02, .015, "Thin black line: 95 % range from the number of trials alone. The model itself can be wrong by much more.", fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, .04, 1, .97))
    fig.savefig(os.path.join(OUT, "4_pull_compared.png"))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.path.insert(0, HERE)
        cv2.imwrite(os.path.join(OUT, "1_real_robot.jpg"), real(sys.argv[1]), [1, 90])
    garden("2_garden_suggestion.jpg", False, 11, "grass", stones=9, roots=2, other=("soil", .9, 3.4, .6, .7))
    garden("3_hill_refused.jpg", False, 12, "grass", 10, 0, slope_from=1.3, stones=5, roots=1)
    chart()
