"""The black box on real drives: does it keep the moment when a robot gets stuck?   python3 tools/box_trial.py FOLDER [--json F]     (folder: tools/fetch_slip.py)

1. All drives, only numbers: at which moments would the box save, is the whole dig-in in the film (30 s before, 5 s after)?
2. The dig-ins with pictures: runs the real box, then opens its films again.
Data: "FoMo", Norlab, Universite Laval, CC BY 4.0, https://registry.opendata.aws/fomo-norlab/"""
import json
import os
import sys
import tempfile

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real_slip import HZ, digs, load, tuned  # noqa: E402

from smart_rover.box import AFTER_S, BACK_S, FPS, Box, TurnsBack  # noqa: E402


def saves(when):
    """moments when a new film begins: what comes in the 5 s after goes into the same one"""
    out = []
    for i in when:
        if not out or i - out[-1] > AFTER_S * HZ:
            out.append(i)
    return out


def turns_back(q):
    r = TurnsBack()
    return saves([i for i, t in enumerate(q["t"]) if r.update(t, q["order"][i])])


def stands_still(q, s=3.0):
    """the other rule: told to drive, but it stands still for 3 s"""
    out, n = [], 0
    for i in range(len(q["t"])):
        n = n + 1 if q["ok"][i] and q["seen"][i] < .08 and abs(q["order"][i]) > .02 else 0
        if n == int(s * HZ):
            out.append(i)
    return saves(out)


def main():
    folder, res = sys.argv[1], {}
    Q = {n: load(os.path.join(folder, "drives", n)) for n in sorted(os.listdir(os.path.join(folder, "drives")))}
    Q = {n: q for n, q in Q.items() if q is not None and q["order"] is not None}
    b, a = int(BACK_S * HZ), int(AFTER_S * HZ)
    for part, pick in (("all", lambda n: True), ("November to January", tuned), ("March to November", lambda n: not tuned(n))):
        for name, rule in (("told to go back", turns_back), ("stands still 3 s", stands_still)):
            k = dict.fromkeys(("dig-ins", "all of it in a film", "films", "films with a real loss (half of the way, 0.5 s)", "minutes", "minutes filmed"), 0)
            for n, q in Q.items():
                if not pick(n):
                    continue
                ev, lost, on = digs(q)
                s, cover = rule(q), np.zeros(len(on), bool)
                for i in s:
                    cover[max(0, i - b):i + a] = True
                    k["films with a real loss (half of the way, 0.5 s)"] += int(np.convolve((on & (lost > .5))[max(0, i - b):i + a], np.ones(5), "same").max() >= 5)
                k["dig-ins"] += len(ev)
                k["all of it in a film"] += sum(any(i - b <= x and y <= i + a for i in s) for x, y in ev)
                k["films"] += len(s)
                k["minutes"] += len(on) / HZ / 60
                k["minutes filmed"] += cover.sum() / HZ / 60
            res[f"{part}: {name}"] = k = {x: round(y, 1) for x, y in k.items()}
            print(f"{part}: {name}", k)
    pics = os.path.join(folder, "pictures")
    for f in sorted(os.listdir(pics)) if os.path.isdir(pics) else ():
        n, stop = f.rsplit("_", 1)
        q, stop = Q[n], float(stop) - Q[n]["abs0"]
        with tempfile.TemporaryDirectory() as d:
            box, m = Box(d, lambda s: None), 0
            for g in sorted(os.listdir(os.path.join(pics, f))):
                t = int(g[:-4]) / 1e6 - q["abs0"]
                box.add(t, cv2.imread(os.path.join(pics, f, g)), float(q["order"][int(np.clip(round(t * HZ), 0, len(q["t"]) - 1))]))
                m, t0 = m + 1, t if m == 0 else t0
            box.close()
            r = []
            for film in box.saved:
                c, k = cv2.VideoCapture(film), 0
                while c.read()[0]:
                    k += 1
                r.append(round(k / FPS, 1))
        res["pictures: " + f] = {"pictures": m, "seconds with pictures": round(t - t0, 1), "after the stop": round(t - stop, 1), "films, seconds": r}
        print(f, res["pictures: " + f])
    if "--json" in sys.argv:
        json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()
