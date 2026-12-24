"""The camera as a ruler: you push it 30 cm, it says how far it came.   python3 -m smart_rover ruler

SPACE on the first line, push, SPACE on the second line. Only then it tells the centimetres, so that nobody pushes until the number looks nice.
Every push is written into a table in the folder eye_test in your home folder. It moves nothing. Keys: 1 to 8 = which round, SPACE, u while you push = this push does not count, q ends.
After the number is on the screen nothing can be crossed out any more: else only the nice numbers would stay."""
from __future__ import annotations

import csv
import glob
import os
import time

import cv2

from .demo import AMBER, BAND, BLUE, GREEN, GREY, H, Demo, words
from .eye_read import NEED

COLS = ["day", "clock", "push", "round", "true_cm", "came_cm", "seconds", "saw_percent", "word", "light", "counts"]
PRACTICE = "0"                                            # said before the push, not after the number: so nothing is left out because it was ugly
STILL = "5"                                              # the round in which the camera is not pushed at all
FOLDER = os.path.join("~", "eye_test")


def pushes_today(folder):
    """{round: pushes that count} in the tables of today, from earlier starts"""
    n = {}
    for f in glob.glob(os.path.join(folder, time.strftime("eye_%Y-%m-%d_*.csv"))):
        try:
            with open(f, encoding="utf-8", newline="") as h:
                for r in csv.DictReader(h):
                    if r.get("counts") == "yes":
                        n[r.get("round")] = n.get(r.get("round"), 0) + 1
        except (OSError, UnicodeDecodeError, csv.Error):
            continue
    return n


def save_table(path, cols, rows):
    """The table after every push: the old one stays whole until the new one is on the disk. A power cut or a full disk costs one push at most."""
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


class Ruler(Demo):
    percent = False

    def __init__(self, height=.20, pitch=20.0, way=30.0, name="1", folder=FOLDER):
        self.way, self.name, self.rows, self.state = way, name, [], "wait"
        self.folder = os.path.expanduser(folder)
        self.file = os.path.join(self.folder, time.strftime(("eye" if way == 30 else "cart") + "_%Y-%m-%d_%H-%M-%S.csv"))
        self.earlier = {} if way != 30 else pushes_today(self.folder)      # it was ended in the middle: go on counting
        self.problem = ""
        self.judged = "LOOK"
        self.ready()
        super().__init__(height, pitch)

    def reset(self):
        super().reset()
        if self.state == "push":                          # the camera was away in the middle of a push: a sum with a hole is no measurement
            self.state, self.say = "wait", ("ONCE MORE", "the camera was away. Back to line 1, then SPACE")

    def ready(self):
        if self.name == PRACTICE:
            self.say = ("PRACTICE, SPACE", "books at line 1. These pushes do not count. Then key 1: now they count")
            return
        self.say = ("LINE 1, THEN SPACE", f"round {self.name}, push {1 + self.earlier.get(self.name, 0) + sum(r['round'] == self.name and r['counts'] == 'yes' for r in self.rows)}. Another round: keys 1 to 8")

    def step(self, img, t):
        self.word = self.judged                          # what the program thinks. The big word on the screen is another one
        out = super().step(img, t)
        self.word, self.why = self.say
        return out

    def begin(self):
        self.state, self.cm, self.sec, self.blind, self.light, self.said, self.t_last = "push", 0.0, 0.0, 0.0, [], [], self.last_t

    def after(self, t, m):
        if self.state == "push":
            dt = t - self.t_last if self.t_last is not None else 0.0
            self.t_last = t
            self.sec += dt
            if m.ok:
                self.cm += 100 * m.v * dt
            else:
                self.blind += dt
            self.said.append((self.sec, "MOVING" if self.word == "DIGGING IN" else self.word))
            self.light.append(float(self.img[::8, ::8].mean()))
            self.say = ("DO NOT TOUCH IT", "wait 10 s, then SPACE") if self.name == STILL else ("PUSH", "to line 2, then SPACE. Bumped it? Key u, before you see the number")
        self.judged = self.word

    def finish(self, counts="yes"):
        self.state = "wait"
        practice = self.name == PRACTICE
        if practice:
            counts = "no"
        if self.sec < 1:
            self.say = ("ONCE MORE", "that was too short. Back to line 1, then SPACE")
            return
        mid = [w for s, w in self.said if .4 * self.sec <= s <= .85 * self.sec]       # not the start and not the end: there the hand is slow
        word = max(sorted(set(mid)), key=mid.count) if mid else "LOOK"
        saw = 100 * (1 - self.blind / self.sec)
        r = dict(day=time.strftime("%Y-%m-%d"), clock=time.strftime("%H:%M:%S"), push=len(self.rows) + 1, round=self.name, true_cm="0" if self.name == STILL else f"{self.way:g}", came_cm=f"{round(self.cm, 1) + 0:.1f}", seconds=f"{self.sec:.1f}",
                 saw_percent=f"{saw:.0f}", word=word, light=f"{sum(self.light) / len(self.light):.0f}", counts=counts)
        self.rows.append(r)
        self.write()
        if practice and self.sec >= 1:
            self.say = (f"PRACTICE: {r['came_cm']} CM", "does not count. Once more: line 1, SPACE. Ready? Books to line 1, key 1, then five pushes that count")
            print(f"practice  came {r['came_cm']} cm  in {r['seconds']} s", flush=True)
            return
        if counts == "no":
            self.say = ("DOES NOT COUNT", "I keep the number to myself. Back to line 1, then SPACE")
            return
        self.say = (f"{r['came_cm']} CM", f"{r['seconds']} s, saw the ground {r['saw_percent']} % of the time, thought {word}, light {r['light']}. {self.next_step()}")
        print(f"push {r['push']}  round {self.name}  came {r['came_cm']} cm  in {r['seconds']} s  saw {r['saw_percent']} %  said {word}  light {r['light']}", flush=True)

    def next_step(self):
        n, need = self.earlier.get(self.name, 0) + sum(r["round"] == self.name and r["counts"] == "yes" for r in self.rows), NEED[self.name]
        if self.way != 30 or n < need:
            return f"Push {n} of {need}. Line 1, SPACE" if self.way == 30 else "Write it down, then line 1, SPACE"
        return f"ROUND {self.name} IS DONE. " + ("Next: key 5, hands off" if self.name == "1" else "Another round: keys 1 to 8. End: q")

    def write(self):
        try:
            os.makedirs(self.folder, exist_ok=True)
            save_table(self.file, COLS, self.rows)
        except OSError:
            self.problem = "I can't write the table. The paper is enough, go on."

    def key(self, k):
        if k == "again":
            if self.state == "push":
                self.finish()
            elif self.last_t is not None:
                self.begin()
        elif k in tuple("012345678") and self.state == "wait":
            self.name = k
            self.ready()
        elif k == "undo" and self.state == "push":
            self.finish("no")

    def end(self):
        if self.problem:
            return [self.problem]
        return [f"{len(self.rows)} pushes stand in {self.file}"] if self.rows else []

    def draw(self, img, m, p):
        out = super().draw(img, m, p)
        big, small = self.say
        out[H - BAND:] = AMBER if self.state == "push" else GREEN if big.endswith(" CM") else GREY if big == "DOES NOT COUNT" else BLUE
        words(out, big, 40, H - 82, 125)
        words(out, small, 44, H - 26, 26)
        y, x = (H - BAND) // 2, out.shape[1] // 2         # the middle of the picture: the coin must lie here
        for a, b in (((x - 30, y), (x + 30, y)), ((x, y - 30), (x, y + 30))):
            for c, w in (((0, 0, 0), 7), ((255, 255, 255), 3)):
                cv2.line(out, a, b, c, w)
        return out
