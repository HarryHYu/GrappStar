"""Drawn runs for the sheet SLIP_EVENING. Every number is made up; the guesses on the sheet come from it.

    python3 tools/slip_sim.py [RUNS] [--film out.mp4]        writes results/slip_sim.json

By lot: height, angle and lens as in ruler_sim.py; the hand turns early, late and unevenly; the string creeps a little; ten turns were measured to 2 %."""
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
from ruler_sim import CX, CY, FX, FY, floor  # noqa: E402

from smart_rover.slip import LEAD, TAIL, TURNS, Slip  # noqa: E402

BEAT = 4.0
ROUNDS = {"1 free": 9, "2 against the wall": 0, "3 wall on the way": .30}           # where the wall stands, m


def one(job):
    name, seed, film = job
    r = np.random.default_rng([seed, int(name[0]), 7])
    turn = 7.5
    h, p, k = .20 + r.uniform(-.01, .01), np.radians(20 + r.uniform(-3, 3)), 1 + r.uniform(-.03, .03)
    real = turn / 100 * (1 + r.uniform(-.02, .02)) * (1 - r.uniform(0, .06))         # creep of the string: always a little less
    tex = floor(r, 30)
    u, v = np.meshgrid(np.arange(640) * 2 + .5, np.arange(360) * 2 + .5)
    x, y = (u - CX) / (FX * k), (v - CY) / (FY * k)
    down, ok = y * np.cos(p) + np.sin(p), None
    ok = down > .05
    q = h / np.maximum(down, .05)
    X, Z0 = (q * x * 1000 + 600).astype(np.float32), q * (np.cos(p) - y * np.sin(p)) * 1000
    blur = np.clip(q * 1.2, .3, 6)
    show = Slip(folder=tempfile.mkdtemp(), turn=turn, sound=False)
    show.write = lambda: None
    fps, d, late, wob = 15, 0.0, r.uniform(-.2, .5), r.uniform(0, 6)
    out = cv2.VideoWriter(film, cv2.VideoWriter_fourcc(*"mp4v"), fps, (1280, 960)) if film else None
    raw, bump = [], None
    for i in range(int((1 + LEAD + TURNS * BEAT + TAIL + .5) * fps)):
        t = i / fps
        s = t - 1 - LEAD - late                                                    # seconds since the hand began
        if 0 < s < TURNS * BEAT:
            d += real / BEAT / fps * (1 + .6 * np.sin(2 * np.pi * s * 4 / BEAT + wob))          # a hand turns by quarters, with a rest between
            if d >= ROUNDS[name]:
                d, bump = ROUNDS[name], bump if bump is not None else s / BEAT
        g = cv2.remap(tex, X, (Z0 + d * 1000).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        g = np.where(ok, 120 + g / np.maximum(1, blur), 170) + r.normal(0, 2, g.shape)
        img = cv2.merge([cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_LINEAR)] * 3)
        scr = show.step(img, t)
        if i == fps:
            show.key("again")
        if out:
            out.write(scr)
    if out:
        out.release()
    q = show.rows[-1]
    true = 100 * (1 - 100 * d / (turn * TURNS))
    f = float(q["first_stuck_turn"]) if q["first_stuck_turn"] else None
    return name, float(q["came_cm"]), 100 * d, float(q["slip_percent"]), true, None if f is None or bump is None else f - bump - late / BEAT


if __name__ == "__main__":
    if "--film" in sys.argv:
        print(one(("3 wall on the way", 1, sys.argv[sys.argv.index("--film") + 1])))
        sys.exit()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for name, *q in ex.map(one, [(k, s, None) for k in ROUNDS for s in range(n)]):
            out.setdefault(name, []).append(q)
    R, pc = {}, lambda v: [round(float(np.percentile(v, z)), 1) for z in (10, 50, 90)]
    for name, q in out.items():
        late = [a[4] for a in q if a[4] is not None]
        R[name] = dict(runs=n, slip_percent=pc([a[2] for a in q]), true_slip=pc([a[3] for a in q]), camera_minus_true_points=pc([a[2] - a[3] for a in q]), stuck_said_in=len(late), turns_until_stuck=pc(late) if late else None)
        print(name, R[name])
    json.dump(R, open(os.path.join(HERE, "results", "slip_sim.json"), "w"), indent=1)
