#!/usr/bin/env python3
"""The day the photos of the wiper motor arrive, played through with a pretended motor. Nothing goes into the repository.

    PYTHONPATH=<folder with cv2> kedge/.venv/bin/python testkit/motor_day/rehearse.py A FOLDER          a motor that differs from our guess but fits (about 5 minutes)
    ...                                                                               B FOLDER          a motor that can not fit (about 2 minutes)

One Python with everything: the CAD's own, with opencv-python-headless in a folder beside it (pip install --target FOLDER opencv-python-headless).
Steps, the same commands as on the real day: photos (drawn) -> photo.py clean -> photo.py motor find -> points.json -> photo.py motor solve --write -> tools.motor_day --make."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
VIEWS = ("top", "left", "front")


def run(cmd, cwd, **env):
    r = subprocess.run([sys.executable, *cmd], cwd=cwd, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **env), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return r.returncode, r.stdout


def points(which, px):
    """A: what a reader wrote down with the eye on the zoomed pictures. B: the true edges, three pixels wrong at random."""
    if which == "A":
        d = json.load(open(os.path.join(HERE, "read_A.json")))
        return {k: d[k] for k in ("circles", "lines", "caliper", "ears_fixed")}
    import numpy as np
    rng = np.random.default_rng(5)
    jt = lambda v, s=3.0: (np.asarray(v) + rng.normal(0, s / 2, np.shape(v))).round(1).tolist()
    side = lambda n: VIEWS if n not in ("rim_in", "wheel") else ("top", "left")
    names = [n for n in px["top"] if not n.startswith("can_")]
    return dict(circles={n: {p: jt(px[p][n][::6]) for p in side(n)} for n in names}, lines={k: {"top": jt(px["top"][k])} for k in ("can_edge_a", "can_edge_b")}, caliper={}, ears_fixed="own")


def sizes(which, folder):
    """photos to motor.json, with the commands of the page. Returns its name."""
    import pretend
    work = os.path.join(folder, "work")
    px = pretend.photos(which, os.path.join(folder, "photos"))
    ph = os.path.join(REPO, "testkit", "photo_sizes")
    c, t = run(["photo.py", "clean", *[os.path.join(folder, "photos", v + ".jpg") for v in VIEWS], "--out", work], ph)
    assert c == 0, t
    c, t = run(["photo.py", "motor", "find", *[os.path.join(work, v + ".png") for v in VIEWS], "--out", work], ph)
    assert c == 0 and t.count("74 of 74 dots") == 3, t
    fn = os.path.join(work, "points.json")
    doc = json.load(open(fn))
    doc.update(points(which, px))
    json.dump(doc, open(fn, "w"))
    out = os.path.join(work, "motor.json")
    c, t = run(["photo.py", "motor", "solve", fn, "--write", out], ph)
    assert c == 0, t
    return out


def main(which, folder):
    folder = os.path.abspath(folder)
    fn = sizes(which, folder)
    c, t = run(["-m", "tools.motor_day", fn, "--make", "--out", os.path.join(folder, "day")], os.path.join(REPO, "base"), GRAPPSTAR_BUILD="D51")
    return c, t, json.load(open(fn))


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    code, text, _ = main(sys.argv[1], sys.argv[2])
    print(text, "\nexit code", code)
