"""The black box: it always keeps the last 30 seconds of the camera and writes them down when something went wrong.

    python3 -m smart_rover box                      SPACE = save the last 30 seconds and the next 5. q ends
    python3 -m smart_rover box --no-screen          on the rover, over ssh: ENTER saves, Ctrl+C ends
    python3 -m smart_rover box --orders FILE        saves by itself when the rover was told to drive forward and then has to go back

FILE: your driving program writes the ordered speed into it, at least twice a second, a number and nothing else: 0.2 forward, 0 stop, -0.2 back.
The box only films. It gives no order to anything."""
from __future__ import annotations

import argparse
import collections
import csv
import os
import select
import shutil
import sys
import threading
import time

import cv2
import numpy as np

BACK_S, AFTER_S, FPS = 30.0, 5.0, 15
LEAST_FREE = 500e6                                       # bytes that must stay free on the disk


class TurnsBack:
    """Told to go forward for a second or longer, then told to go back within 3 s. On real drives that found 17 of 18 dig-ins (tools/box_trial.py)."""

    def __init__(self, forward_s=1.0, within_s=3.0, least=.02):
        self.forward_s, self.within, self.least = forward_s, within_s, least
        self.since = self.good = None

    def update(self, t, order):
        """order: ordered speed, None = not known. True once, at the moment it is told to go back"""
        if order is not None and order > self.least:
            self.since = t if self.since is None else self.since
            if t - self.since >= self.forward_s - 1e-6:
                self.good = t
            return False
        self.since = None
        if order is not None and order < -self.least and self.good is not None:
            hit, self.good = t - self.good <= self.within, None
            return hit
        return False


class Orders:
    """the last number in a small text file, None when it is older than 2 s or no number"""

    def __init__(self, path):
        self.path = path

    def read(self):
        try:
            if time.time() - os.stat(self.path).st_mtime > 2:
                return None
            with open(self.path) as f:
                v = float(f.read(200).split()[-1])
            return v if abs(v) < 100 else None
        except (OSError, ValueError, IndexError):
            return None


class Box:
    def __init__(self, folder=None, tell=print, back=BACK_S, after=AFTER_S):
        self.folder = folder or os.path.join(os.path.expanduser("~"), "smart_rover_box")
        self.tell, self.back, self.after = tell, back, after
        self.ring, self.rule = collections.deque(), TurnsBack()
        self.events, self.due, self.jobs, self.saved, self.problem = [], None, [], [], ""

    def add(self, t, img, order=None):
        """one picture. t: seconds, only forward"""
        if self.ring and t < self.ring[-1][0]:                                    # a film that began again: another clock
            self.finish()
            self.ring.clear()
            self.rule = TurnsBack()
        if self.rule.update(t, order):
            self.save(t, "told to go back")
        if not self.ring or t - self.ring[-1][0] >= .9 / FPS:
            ok, b = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 85])     # as JPEG: 30 s fit into about 100 MB
            if ok:
                self.ring.append((t, b, order))
        while self.ring[-1][0] - self.ring[0][0] > self.back + (self.after + 1 if self.due else 0):
            self.ring.popleft()
        if self.due is not None and t >= self.due:
            self.finish()

    def save(self, t, why):
        """keep what was, and go on for some seconds. A second reason in these seconds goes into the same film"""
        if self.due is None:
            self.due = t + self.after
            self.first = t
            self.tell(f"KEEPING the last {min(self.back, t - self.ring[0][0] if self.ring else 0):.0f} seconds: {why}. {self.after:.0f} more seconds, then I write it.")
        self.events.append((t, why))

    def finish(self):
        """hand the pictures to the writer. Also at the end, when the 5 seconds are not over yet"""
        if self.due is None:
            return
        part, ev = [x for x in self.ring if x[0] >= self.first - self.back], self.events
        self.events, self.due = [], None
        if not part:
            self.tell("There was no picture to save.")
            return
        j = threading.Thread(target=self._write, args=(part, ev, time.strftime("%Y-%m-%d_%H-%M-%S")))
        self.jobs = [x for x in self.jobs if x.is_alive()] + [j]
        j.start()

    def _write(self, part, ev, name):
        d = None
        try:
            os.makedirs(self.folder, exist_ok=True)
            if shutil.disk_usage(self.folder).free < LEAST_FREE:
                raise OSError("full")
            for i in range(1, 100):
                try:
                    d = os.path.join(self.folder, name + (f"_{i}" if i > 1 else ""))
                    os.mkdir(d)
                    break
                except FileExistsError:
                    d = None
            t0, k, img = part[0][0], -1, None
            first = cv2.imdecode(part[0][1], cv2.IMREAD_COLOR)
            size = first.shape[1], first.shape[0]
            tmp, film = os.path.join(d, "not_finished.mp4"), os.path.join(d, "film.mp4")
            v = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, size)
            if not v.isOpened():
                raise OSError("film")
            for f in range(int(round((part[-1][0] - t0) * FPS)) + 1):              # real time: where pictures are missing the last one stays
                n = k
                while n + 1 < len(part) and part[n + 1][0] - t0 <= f / FPS + .5 / FPS:
                    n += 1
                if n != k:
                    k, img = n, cv2.imdecode(part[n][1], cv2.IMREAD_COLOR)
                    img = img if (img.shape[1], img.shape[0]) == size else cv2.resize(img, size)
                v.write(img)
            v.release()
            with open(os.path.join(d, "notes.csv"), "w", newline="") as o:
                w = csv.writer(o)
                w.writerow(["second in the film", "ordered speed", "what"])
                rows = [(t - t0, "" if q is None else q, "") for t, _, q in part] + [(t - t0, "", why) for t, why in ev]
                w.writerows((f"{a:.2f}", b, c) for a, b, c in sorted(rows, key=lambda r: r[0]))
                o.flush()
                os.fsync(o.fileno())
            fd = os.open(tmp, os.O_RDONLY)                                        # really on the disk before it gets its name
            os.fsync(fd)
            os.close(fd)
            os.rename(tmp, film)
            self.saved.append(film)
            self.tell(f"SAVED {part[-1][0] - t0:.0f} seconds: {film}")
        except (OSError, cv2.error, AttributeError) as e:
            self.problem = "The disk is full, nothing saved. Delete old films in " + self.folder if str(e) == "full" or getattr(e, "errno", 0) == 28 else "I can't write into " + self.folder + ". Nothing saved."
            self.tell(self.problem)

    def close(self):
        self.finish()
        for j in self.jobs:
            j.join()


def screen(img, box, order, use_orders, now, flash):
    from . import demo as d
    k = min(d.W / img.shape[1], d.H / img.shape[0])
    s = cv2.resize(img, None, fx=k, fy=k)
    out = np.zeros((d.H, d.W, 3), np.uint8)
    out[(d.H - s.shape[0]) // 2:(d.H - s.shape[0]) // 2 + s.shape[0], (d.W - s.shape[1]) // 2:(d.W - s.shape[1]) // 2 + s.shape[1]] = s
    out[d.H - 150:] = (35, 35, 35)
    have = min(box.back, box.ring[-1][0] - box.ring[0][0]) if box.ring else 0
    if box.problem:
        big, col = box.problem.split(".")[0], d.RED
    elif box.due is not None:
        big, col = f"KEEPING IT, {max(0, box.due - now):.0f} more seconds", d.AMBER
    elif flash:
        big, col = "SAVED", d.GREEN
    else:
        big, col = f"BLACK BOX: the last {have:.0f} seconds are in here", d.INK
    d.words(out, big, 40, d.H - 85, 52, col, right=d.W - 40)
    t = "SPACE = save     q = end" + ("" if not use_orders else "     orders: none, I can't save by myself" if order is None else f"     told to drive: {order:+.2f}")
    d.words(out, t, 40, d.H - 28, 30, right=d.W - 40)
    return out


def main(argv=None):
    from . import demo as d
    p = argparse.ArgumentParser(prog="python3 -m smart_rover box", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--camera", help="number of the camera, or a video file (default: the first one that gives a picture)")
    p.add_argument("--orders", metavar="FILE", help="a small text file with the ordered speed")
    p.add_argument("--folder", help="where the films go (default: smart_rover_box in your home folder)")
    p.add_argument("--no-screen", action="store_true", help="no window. ENTER in the terminal saves")
    p.add_argument("--window", action="store_true", help="a window, not the whole screen")
    p.add_argument("--seconds", type=float, default=1e9, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.camera is not None and d.number(a.camera) is None and not os.path.isfile(a.camera):
        print(f"I find no video file {a.camera}. Look at its name, or leave out --camera.")
        return 2
    show = not a.no_screen
    if show:
        bad = d.screen_problem()
        if bad:
            print(bad + "\nI go on without a picture: ENTER saves, Ctrl+C ends.")
            show = False
        else:
            cv2.namedWindow(d.NAME, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(d.NAME, d.W, d.H)
            if not a.window:
                cv2.setWindowProperty(d.NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    box, orders = Box(a.folder, lambda s: print(s, flush=True)), Orders(a.orders) if a.orders else None
    src, last, t0, fresh, state, order, t, win, seen = d.Source(a.camera), 0, time.monotonic(), time.monotonic(), "", None, 0.0, None, (0, -9.0)
    pic, keys = d.message("ONE MOMENT", ["looking for the camera"], d.BLUE), sys.stdin is not None and not sys.stdin.closed
    try:
        while time.monotonic() - t0 < a.seconds:
            img, t1, n = src.newest()
            new = "running"
            if n != last:
                last, t, fresh = n, t1, time.monotonic()
                order = orders.read() if orders else None
                box.add(t, img, order)
                if len(box.saved) > seen[0]:
                    seen = (len(box.saved), time.monotonic())
                if show:
                    pic = screen(img, box, order, orders is not None, t, time.monotonic() - seen[1] < 3)
            elif src.state == "ended":
                break
            elif src.state == "none" or last and time.monotonic() - fresh > 1.5:
                new = "NO PICTURE from the camera. Is the plug in? I keep looking. What I have, I keep."
                if box.due is not None and time.monotonic() - fresh > box.after:
                    box.finish()                                                  # the camera is gone: write down what there is
                pic = d.message("NO PICTURE", ["Is the plug still in? I keep looking.", "What I have, I keep."])
            elif not last:
                new = ""
            if new != state:
                state = new
                print({"running": f"The black box runs. {'SPACE' if show else 'ENTER'} saves the last {BACK_S:.0f} seconds."}.get(new, new), flush=True) if new else None
            press = False
            if show:
                cv2.imshow(d.NAME, pic)
                k = cv2.waitKey(15) & 0xFF
                now = d.window_state()
                if k in (ord("q"), 27) or win and d.was_closed(win, now):
                    break
                win, press = now, k in (32, 13, 10)
            else:
                time.sleep(.01)
                try:
                    if keys and select.select([sys.stdin], [], [], 0)[0]:
                        line = sys.stdin.readline()
                        keys, press = bool(line), bool(line)                      # an empty answer: nobody is typing there any more
                except (OSError, ValueError):
                    keys = False
            if press:
                box.save(t, "key")
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        src.stop = True
        box.close()
        src.thread.join(2)
        if show:
            cv2.destroyAllWindows()
    return 0
