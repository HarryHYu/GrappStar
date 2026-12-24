"""Drawn pushes for the sheet EYE_TEST: what will the program probably say? Every number here is made up; the guesses on the sheet come from it.

    python3 tools/ruler_sim.py [RUNS]        writes results/ruler_sim.json

Not known and therefore drawn by lot: height 20 cm +- 1, angle +- 3 degrees (the coin), lens +- 3 %, the hand (starts and stops not on the line), wobble, noise."""
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from smart_rover.ruler import Ruler  # noqa: E402

FX, FY, CX, CY = 861.1, 859.1, 641.3, 362.2
ROUNDS = {"1 pattern, 5 s": (5, 30, 38, 120, 2), "2 pattern, 10 s": (10, 30, 38, 120, 2), "3 pattern, 20 s": (20, 30, 38, 120, 2), "6 plain cloth, 5 s": (5, 30, (.4, 3), 120, 2), "7 table, 5 s": (5, 30, (.6, 8), 120, 2),
          "8 carpet, 5 s": (5, 30, (4, 18), 110, 2), "4 dark, 5 s": (5, 30, 38, (4, 30), 6), "5 still, 10 s": (10, 0, 38, 120, 2)}         # seconds, cm, contrast (grey levels), light, noise


def floor(r, contrast):
    a = sum(cv2.resize(r.normal(0, 1, (1800 // k, 1200 // k)).astype(np.float32), (1200, 1800), interpolation=cv2.INTER_CUBIC) for k in (3, 6, 14, 40))       # 1 mm a point
    return a / a.std() * contrast


def one(job):
    name, seed = job
    sec, cm, contrast, light, noise = ROUNDS[name]
    r = np.random.default_rng([seed, int(name[0])])
    contrast, light = (float(np.exp(r.uniform(*np.log(q)))) if isinstance(q, tuple) else q for q in (contrast, light))       # a cloth nobody has seen yet
    h, p, k = .20 + r.uniform(-.01, .01), np.radians(20 + r.uniform(-3, 3)), 1 + r.uniform(-.03, .03)
    tex = floor(r, contrast)
    u, v = np.meshgrid(np.arange(640) * 2 + .5, np.arange(360) * 2 + .5)
    x, y = (u - CX) / (FX * k), (v - CY) / (FY * k)
    way = cm + (r.normal(0, .4) if cm else 0)
    show = Ruler(folder=tempfile.mkdtemp())
    show.write = lambda: None
    fps, lead = (10 if light < 50 else 15), 2.0           # a webcam gives fewer pictures in the dark
    total = lead + 1 + sec + 1
    gain, began, at = light / 120, False, 0.0
    phase = r.uniform(0, 6, 3)
    for i in range(int(total * fps)):
        t = i / fps
        s = np.clip((t - lead - .5) / sec, 0, 1)
        d = way / 100 * (s - np.sin(2 * np.pi * s) / 2 / np.pi * .5)              # a hand starts and stops softly
        busy = 0 < s < 1 and cm > 0
        a = p + (np.radians(.25) * np.sin(6 * t + phase[0]) if busy else 0)       # books wobble
        z = h + (.0008 * np.sin(7 * t + phase[1]) if busy else 0)
        down = y * np.cos(a) + np.sin(a)
        ok = down > .05
        q = z / np.maximum(down, .05)
        X = (q * x * 1000 + 600).astype(np.float32)
        Z = (q * (np.cos(a) - y * np.sin(a)) * 1000 + d * 1000).astype(np.float32)
        g = cv2.remap(tex, X, Z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        blur = np.clip(q * 1.2, .3, 6)                                            # far away one picture point covers more ground
        g = np.where(ok, 120 + g / np.maximum(1, blur), 170) * gain + r.normal(0, noise, g.shape)
        img = cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_LINEAR)
        show.step(cv2.merge([img] * 3), t)
        if not began and t >= lead:
            show.key("again")
            began = True
    show.key("again")
    q = show.rows[-1]
    return name, float(q["came_cm"]), float(q["saw_percent"]), q["word"], float(q["light"])


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for name, *q in ex.map(one, [(k, s) for k in ROUNDS for s in range(n)]):
            out.setdefault(name, []).append(q)
    R = {}
    for name, q in out.items():
        c = [a[0] for a in q]
        R[name] = dict(runs=n, came_cm=[round(float(np.percentile(c, z)), 1) for z in (10, 50, 90)], saw_percent=[round(float(np.percentile([a[1] for a in q], z))) for z in (10, 50, 90)],
                       words={w: sum(a[2] == w for a in q) for w in sorted({a[2] for a in q})})
        print(name, R[name])
    json.dump(R, open(os.path.join(HERE, "results", "ruler_sim.json"), "w"), indent=1)
