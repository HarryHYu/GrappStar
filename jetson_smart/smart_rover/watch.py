"""A person with one button.   python3 -m smart_rover watch [--camera film.mp4]

Look at the picture that a rover would send. You think soft ground comes: press SPACE. Nothing moves, the program only writes down when.
Keys: SPACE = I would set a screw here, s = I am stuck, q ends. The second person: 1, 2, 3 = a patch (kind 1, 2, 3) touches the lower edge of the picture now.
Afterwards:   python3 -m smart_rover watch --read FILE [FILE ...]"""
from __future__ import annotations

import csv
import os
import shutil
import tempfile
import time
import wave

import cv2
import numpy as np

from .demo import AMBER, BAND, BLUE, GREEN, H, RED, W, Demo, words

LINE = 4.0                                               # m of line behind the screw
BEFORE, PATCH = .4, 1.0                                  # m: the screw goes in this far before the patch; so long is a patch
EDGE = .5                                                # m from the lens to the lower edge of the picture: 40 cm up, 15 degrees down (calculated)
KINDS = {"1": "bare spot in green", "2": "other ground, no green", "3": "looks like the rest"}


def window(speed):
    """(latest, earliest) good moment, seconds before the patch: not later than BEFORE, and the line must reach over the patch"""
    return BEFORE / speed, (LINE - PATCH) / speed


class Log:
    """One line for each key, on the disk at once. Never writes over an old file."""

    def __init__(self, folder=None, film=""):
        folder = folder or os.path.join(os.path.expanduser("~"), "smart_rover_walks")
        self.rows, self.f, self.path, self.problem = [], None, None, ""
        try:
            os.makedirs(folder, exist_ok=True)
            name = os.path.join(folder, time.strftime("walk_%Y-%m-%d_%H-%M-%S"))
            for i in range(1, 100):
                self.path = name + (f"_{i}" if i > 1 else "") + ".csv"
                try:
                    self.f = open(self.path, "x", newline="")
                    break
                except FileExistsError:
                    continue
        except OSError:
            pass
        if self.f is None:
            self.path, self.problem = None, f"I can't write into {folder}. Copy the lines from this window."
        self.put("second", "what", "way since the screw, m", "way, m", "note", keep=False)

    def put(self, *row, keep=True):
        if keep:
            self.rows.append(row)
        if self.f:
            try:
                csv.writer(self.f).writerow(row)
                self.f.flush()
            except OSError:
                self.f, self.problem = None, "The disk is full. Copy the lines from this window."
        return row


class Ticker:
    """A click each second from the speaker, a high one each metre. One long sound, so it keeps time by itself."""

    def __init__(self, speed=.2, minutes=15):
        self.pid, self.file = None, None
        tool = shutil.which("aplay") or shutil.which("paplay")
        if not tool:
            return
        rate, beat = 8000, int(round(1 / speed))
        t = np.arange(int(.04 * rate)) / rate
        one = np.zeros((beat, rate), np.int16)
        for i in range(beat):
            one[i, :len(t)] = 20000 * np.sin(2 * np.pi * (1760 if i == 0 else 880) * t) * np.exp(-t * 90)
        try:
            fd, self.file = tempfile.mkstemp(suffix=".wav")
            os.close(fd)
            with wave.open(self.file, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(np.tile(one.ravel(), int(np.ceil(minutes * 60 / beat))).tobytes())
            null = [(os.POSIX_SPAWN_OPEN, n, os.devnull, os.O_RDWR, 0) for n in (0, 1, 2)]
            self.pid = os.posix_spawn(tool, [tool, self.file], os.environ, file_actions=null)
        except OSError:
            self.pid = None

    def playing(self):
        if self.pid is None:
            return False
        try:
            if os.waitpid(self.pid, os.WNOHANG)[0]:
                self.pid = None
        except ChildProcessError:
            self.pid = None
        return self.pid is not None

    def stop(self):
        if self.playing():
            os.kill(self.pid, 15)
            os.waitpid(self.pid, 0)
            self.pid = None
        if self.file and os.path.exists(self.file):
            os.remove(self.file)


class Watch(Demo):
    percent = arrows = False                             # nothing over the ground: the person must see it

    def __init__(self, height=.40, pitch=15.0, speed=.2, film="", folder=None, tell=print):
        self.speed, self.film, self.tell = speed, os.path.basename(film), tell
        self.since = self.way = 0.0
        self.t0, self.t, self.flash, self.seen = None, 0.0, (-9.0, "", GREEN), True
        self.log = Log(folder)
        super().__init__(height, pitch)

    def reset(self):
        """the camera was away: look anew, but keep the way and the notes"""
        super().reset()
        self.word = "WATCH"

    def step(self, img, t):
        if self.t0 is None:
            self.t0 = 0.0 if self.film else t                              # a film has its own clock: two runs of it fit together
            self.note("start", self.film or "camera")
        return super().step(img, t)

    def after(self, t, m):
        now = t - self.t0
        dt, self.t = max(0.0, now - self.t), now
        self.seen = bool(m.ok)
        d = (max(0.0, m.v) if self.seen else self.speed) * dt              # blind: count as if walking on
        self.since, self.way = self.since + d, self.way + d
        self.word, self.why = "WATCH", ""

    def note(self, what, note=""):
        self.log.put(f"{self.t:.2f}", what, f"{self.since:.2f}", f"{self.way:.2f}", note)

    def key(self, k):
        if self.t0 is None:
            return
        if k == "again":
            self.note("here")
            self.tell(f"{self.t:6.1f} s  SET HERE, {self.since:.1f} m after the last one")
            self.flash, self.since = (self.t, "SCREW HERE", GREEN), 0.0
        elif k == "stop":
            self.note("stuck")
            self.tell(f"{self.t:6.1f} s  I AM STUCK")
            self.flash = (self.t, "STUCK, WRITTEN DOWN", RED)
        elif k in KINDS:
            self.note("patch", k)
            self.tell(f"{self.t:6.1f} s  patch at the lower edge, kind {k}: {KINDS[k]}")
            self.flash = (self.t, f"PATCH, KIND {k}", BLUE)

    def draw(self, img, m, p):
        out = super().draw(img, m, p)
        out[H - BAND:] = (35, 35, 35)
        y0, y1, x0, x1 = H - 150, H - 80, 40, W - 40
        full = min(1.0, self.since / LINE)
        col = GREEN if full < .75 else AMBER if full < 1 else RED
        big = self.t - self.flash[0] < 1.5
        words(out, self.flash[1] if big else "way since the last screw", 40, H - 176, 40, right=W - 330)
        words(out, f"{self.since:.1f} m", W - 270, H - 176, 48)
        cv2.rectangle(out, (x0, y0), (x1, y1), (80, 80, 80), -1)
        cv2.rectangle(out, (x0, y0), (int(x0 + full * (x1 - x0)), y1), self.flash[2] if big else col, -1)
        for i in range(1, int(LINE)):
            x = int(x0 + i / LINE * (x1 - x0))
            cv2.line(out, (x, y0), (x, y1), (200, 200, 200), 2)
        if full >= 1:
            words(out, "the line would be all out: set a new screw", x0 + 20, y1 - 22, 34, right=x1 - 20)
        words(out, "SPACE = set here     s = I am stuck     q = end" + ("" if self.seen else "     (way counted by the clock)"), 40, H - 30, 26)
        if self.t % 1.0 < .15 and not self.film:                           # the beat to look at, when there is no sound
            cv2.circle(out, (W - 60, 60), 34, (0, 225, 255), -1, cv2.LINE_AA)
        return out

    def end(self):
        if self.t0 is None:                                                # there was never a picture: leave no empty file behind
            if self.log.f:
                self.log.f.close()
                os.remove(self.log.path)
            return []
        self.note("end")
        if self.log.f:
            self.log.f.close()
        if self.log.path and not self.log.problem:
            return [f"Written down in {self.log.path}", f"Read it: python3 ~/GrappStar/jetson_smart/start.py watch --read {self.log.path}"]
        return [self.log.problem] + [",".join(r) for r in self.log.rows]


# ---------------------------------------------------------------------------------------------------------------- reading it afterwards
def load(path):
    """(film or "", [(second, what, note)]). ValueError when it is no notes file"""
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    if not rows or rows[0][:2] != ["second", "what"]:
        raise ValueError
    ev = [(float(r[0]), r[1], r[4]) for r in rows[1:] if len(r) >= 5]
    film = next((n for _, w, n in ev if w == "start"), "camera")
    return ("" if film == "camera" else film), ev


def judge(here, patches, speed=.2):
    """[(kind, seconds before or None, verdict)] for each patch, and the number of presses that belong to no patch"""
    late, early = window(speed)
    left, out = sorted(here), []
    for at, kind in sorted(patches):
        good = [h for h in left if late <= at - h <= early]
        near = [h for h in left if -PATCH / speed <= at - h < late]
        if good:
            h, verdict = max(good), "in time"
        elif near:
            h, verdict = min(near), "too late"
        else:
            h, verdict = None, "not seen"
        if h is not None:
            left.remove(h)
        out.append((kind, None if h is None else at - h, verdict))
    return out, len(left)


def by_luck(here, patches, end, speed=.2):
    """how many patches would be "in time" with the same presses at other moments: all of them pushed along together, round and round"""
    if not here or end <= 0:
        return 0.0
    return float(np.mean([sum(v == "in time" for _, _, v in judge([(h + s) % end for h in here], patches, speed)[0]) for s in np.linspace(0, end, 200, endpoint=False)]))


def read(files, speed=.2, tell=print):
    walks = {}
    for f in files:
        try:
            film, ev = load(f)
        except (OSError, ValueError, IndexError, UnicodeDecodeError):
            tell(f"{f} is no file with notes from watch. Look into the folder smart_rover_walks.")
            return 2
        walks.setdefault(film or f, []).extend(ev)                         # two runs of one film belong together
    rows, extra, luck, secs = [], 0, 0.0, 0.0
    for name, ev in walks.items():
        here = [t for t, w, _ in ev if w == "here"]
        patches = [(t + EDGE / speed, n) for t, w, n in ev if w == "patch"]      # when the lens is over it
        end = max([t for t, _, _ in ev] + [t for t, _ in patches], default=0)
        r, e = judge(here, patches, speed)
        rows, extra, luck, secs = rows + r, extra + e, luck + by_luck(here, patches, end, speed), secs + end
    if not rows:
        tell("No patch is marked in these notes. The second person must press 1, 2 or 3 when a patch begins: in the same walk, or in a second run of the same film.")
        return 2
    late, early = window(speed)
    tell(f"In time = {late:.0f} to {early:.0f} seconds before the patch, at {speed:g} m/s.")
    for i, (k, lead, v) in enumerate(rows, 1):
        tell(f"patch {i:2d}, {KINDS.get(k, '?'):24s} {v:9s}" + (f" {lead:5.1f} s before" if lead is not None and lead >= 0 else f" {-lead:5.1f} s after" if lead is not None else ""))
    for k, name in KINDS.items():
        n = [v for q, _, v in rows if q == k]
        if n:
            tell(f"{name}: {n.count('in time')} of {len(n)} in time")
    good = [x for _, x, v in rows if v == "in time"]
    tell(f"All: {len(good)} of {len(rows)} in time. The same presses at chance moments: {luck:.1f}.")
    if good:
        tell(f"Middle of the good ones: {np.median(good):.1f} s before the patch.")
    tell(f"Presses where no patch came: {extra} in {secs / 60:.1f} minutes.")
    return 0
