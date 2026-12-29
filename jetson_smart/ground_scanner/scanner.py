#!/usr/bin/env python3
"""The ground scanner: a webcam looks at the ground ahead, the screen shows squares lying on it, green, yellow, red or grey.

    python3 scanner.py                     the webcam, full screen
    python3 scanner.py --check             is everything there? does the camera answer?
    python3 scanner.py --video FILE        a film or a photo instead of the webcam

Keys: h = camera higher, H = lower, t = look more down, T = less, f (or r) = film on/off, p = photo, w = window / full screen, q = quit.
It only looks and draws. It is not connected to any motor or launcher and sends nothing anywhere."""
import argparse
import glob
import os
import queue
import sys
import threading
import time

try:
    import cv2
    import numpy as np
except ImportError as e:
    sys.exit("Missing: %s\nOn the Jetson type:  sudo apt install python3-opencv python3-numpy" % e.name)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from draw import screen                                   # noqa: E402
from ground import CELL_PX, COLS, Camera, ROWS                           # noqa: E402
from judge import UNKNOWN, Steady, best_spot, judge, load_network  # noqa: E402

NAME = "ground scanner (q = quit)"
FILM_FPS = 20
SETTINGS = os.path.expanduser("~/.ground_scanner.json")
OUT = os.path.expanduser("~/ground_scanner_films")

NO_CAMERA = """NO CAMERA. Do these in order:
  1. Pull the USB plug of the webcam out, put it into another USB socket (on the Jetson a blue one), wait 5 seconds.
  2. Close every other program that uses the camera (the other GrappStar programs too).
  3. Type:  ls /dev/video*     Nothing listed: the Jetson does not see the camera. Try the cable or the camera on a laptop.
  4. Listed, but still no picture: python3 ~/GrappStar/jetson_smart/start.py scan --camera 1   (or 2)"""


def looks(camera_number, width, height):
    """open one webcam and read a picture, or None"""
    cap = cv2.VideoCapture(camera_number, cv2.CAP_V4L2) if sys.platform.startswith("linux") else cv2.VideoCapture(camera_number)
    if cap.isOpened():
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        for _ in range(10):
            ok, frame = cap.read()
            if ok and frame is not None:
                return cap, frame
    cap.release()
    return None


def open_camera(number, width=1280, height=720):
    numbers = [number] if number is not None else sorted(int(p[10:]) for p in glob.glob("/dev/video*") if p[10:].isdigit()) or [0]
    for n in numbers:
        got = looks(n, width, height)
        if got:
            return got[0], got[1], n
    return None


class Source:
    """pictures from the webcam, a film, or one photo"""
    def __init__(self, video=None, number=None):
        self.number = number
        self.cap, self.still, self.live = None, None, video is None
        if video is None:
            got = open_camera(number)
            if not got:
                sys.exit(NO_CAMERA)
            self.cap, _, n = got
            self.number = n
            self.name = "camera %d" % n
        else:
            self.name = video
            self.still = cv2.imread(video)
            if self.still is None:
                self.cap = cv2.VideoCapture(video)
                if not self.cap.isOpened():
                    sys.exit("Cannot open " + video)

    def read(self):
        if self.still is not None:
            return self.still.copy()
        ok, frame = self.cap.read()
        if ok or not self.live:
            return frame if ok else None
        print("The camera stopped giving pictures, trying again ...")
        end = time.monotonic() + 8
        while time.monotonic() < end:                       # one lost picture, or a plug that moved
            ok, frame = self.cap.read()
            if ok:
                return frame
            time.sleep(0.3)
            got = open_camera(self.number)
            if got:
                self.cap.release()
                self.cap = got[0]
                return got[1]
        return None

    def close(self):
        if self.cap is not None:
            self.cap.release()


def free_name(folder, ending):
    """a name that is not taken yet: two presses in one second must not overwrite"""
    stem = os.path.join(folder, time.strftime("scan_%Y%m%d_%H%M%S"))
    path, n = stem + ending, 1
    while os.path.exists(path):
        n += 1
        path = "%s_%d%s" % (stem, n, ending)
    return path


class Film:
    """1080p, plays back in real time: a slow computer writes a picture twice instead of speeding the film up"""
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.path = free_name(folder, ".mp4")
        self.writer = cv2.VideoWriter(self.path, cv2.VideoWriter_fourcc(*"mp4v"), FILM_FPS, (1920, 1080))
        if not self.writer.isOpened():
            raise OSError("cannot write " + self.path)
        self.start, self.written, self.broken = None, 0, ""
        # writing runs beside the picture; if the disk or the encoder is slow, pictures are left out, the screen never waits
        self.todo = queue.Queue(maxsize=4)
        self.thread = threading.Thread(target=self._write, daemon=True)
        self.thread.start()

    def _write(self):
        while True:
            item = self.todo.get()
            if item is None:
                return
            picture, times = item
            if self.broken:
                continue
            try:
                big = fit(picture, 1920, 1080)
                for _ in range(times):
                    self.writer.write(big)
            except Exception as e:
                self.broken = "RECORDING BROKE: %s (press f twice to start again)" % str(e).split("\n")[0][:80]
                print(self.broken)

    def add(self, picture, now):
        self.start = now if self.start is None else self.start
        due = int((now - self.start) * FILM_FPS) + 1
        if due > self.written:
            try:
                self.todo.put_nowait((picture.copy(), due - self.written))
                self.written = due
            except queue.Full:
                pass                                        # the next picture fills the gap

    def close(self):
        self.todo.put(None)
        self.thread.join(timeout=30)
        self.writer.release()


def fit(picture, width, height):
    """into width x height without squeezing; black bars if the shape differs"""
    h, w = picture.shape[:2]
    if (w, h) == (width, height):
        return picture
    k = min(width / w, height / h)
    small = cv2.resize(picture, (int(round(w * k)), int(round(h * k))), interpolation=cv2.INTER_LINEAR)
    out = np.zeros((height, width, 3), np.uint8)
    y, x = (height - small.shape[0]) // 2, (width - small.shape[1]) // 2
    out[y:y + small.shape[0], x:x + small.shape[1]] = small
    return out


SURE = {"person": 0.25, "cat": 0.45, "dog": 0.45}   # stones and clumps often look like a "bird" or "sheep" to the small model


class People:
    """the project's own check for people and animals (smart_rover/seeing.py). Its rule holds here too: no eyes for people, no circle.
    With a webcam it runs beside the picture, so that the picture stays fast; with a film, every 5th picture."""
    def __init__(self, live, watcher=None):
        self.live, self.result, self.thread, self.n, self.when = live, None, None, 0, 0.0
        if watcher is None:
            sys.path.insert(0, os.path.dirname(HERE))
            try:
                from smart_rover.seeing import Watcher
                watcher = Watcher()
            except Exception as e:                        # the folder smart_rover or the model is missing
                print("The check for people does not load, so no circle is drawn:", e)
        self.watcher = watcher

    def _look(self, frame):
        try:
            look = self.watcher.look(frame)
            answer = ("" if look.ok else "no circle: " + look.why.split(":")[0], [s.box for s in look.alive() if s.score >= SURE.get(s.name, 2.0)] if look.ok else [])
        except Exception as e:
            print("The check for people failed:", e)
            answer = ("no circle: people cannot be checked", [])
        self.result, self.when = answer, time.monotonic()

    def close(self):
        """wait for a running look: ending Python in the middle of one crashes OpenCV"""
        if self.thread is not None:
            self.thread.join(timeout=10)

    def __call__(self, frame):
        """-> (why there must be no circle, or "", boxes of people and animals)"""
        if self.watcher is None:
            return "no circle: people cannot be checked", []
        if not self.live:
            if self.n % 5 == 0:
                self._look(frame)
            self.n += 1
        elif self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._look, args=(frame.copy(),), daemon=True)
            self.thread.start()
        if self.result is None or (self.live and time.monotonic() - self.when > 3):
            return "no circle: still looking for people", []
        why, boxes = self.result
        return ("a person or pet: no circle", boxes) if boxes else (why, boxes)


def hide(labels, camera, boxes, w, h):
    """squares behind a person or animal in the picture: it cannot see that ground"""
    for r in range(labels.shape[0]):
        for c in range(labels.shape[1]):
            p = camera.cell_corners(r, c, w, h)
            if p is None:
                continue
            x, y = p.mean(axis=0)
            if any(a <= x <= u and b <= y <= v for a, b, u, v in boxes):
                labels[r, c] = UNKNOWN
    return labels


def get_judge(wanted):
    """-> (judge, how often it looks, one line if the wanted one cannot run). Falls back: wanted -> start judge -> rules"""
    problem = ""
    for path in dict.fromkeys([wanted, NET] if wanted else [None]):
        if path is None:
            break
        try:
            net = load_network(path)
            px = net.px                                       # one trial on a plain picture: does it really run here?
            trial = np.random.default_rng(0).integers(60, 120, (ROWS * px, COLS * px, 3), np.uint8)
            net(trial, np.full(trial.shape[:2], 255, np.uint8), [100.0] * ROWS)
            return net, 3, problem
        except Exception as e:
            print("%s cannot run here: %s" % (os.path.basename(path), str(e).strip().split("\n")[0][:150]))
            problem = "%s cannot run here, using %s" % (os.path.basename(path), "the start judge" if path != NET else "the rules")
    return judge, 1, problem


class Scanner:
    """one picture in, one finished screen out"""
    def __init__(self, camera, network=None, people=None):
        self.camera, self.people = camera, people
        self.judge, self.every, self.warning = get_judge(network)
        self.n = 0                                          # the learned judge is slower: it looks at every 3rd picture
        self.steady = Steady(3 if self.every > 1 else 5)
        self.labels, self.spot = None, None

    def __call__(self, frame, note="", show_horizon=False):
        if frame.shape[1] > 1280:
            frame = fit(frame, 1280, int(round(frame.shape[0] * 1280 / frame.shape[1])))
        h, w = frame.shape[:2]
        now = (self.camera.height, self.camera.tilt, w, h)
        if self.labels is None or self.n % self.every == 0 or now != self.seen:
            view, inside = self.camera.top_view(frame, getattr(self.judge, "px", CELL_PX))
            widths = [self.camera.pixels_per_cell(r, w, h) for r in range(ROWS)]
            self.judged = self.steady(self.judge(view, inside, widths))
            self.seen = now
        self.n += 1
        self.labels = self.judged
        why, boxes = self.people(frame) if self.people else ("", [])
        if boxes:
            self.labels = hide(self.labels.copy(), self.camera, boxes, w, h)
        self.spot = None if why else best_spot(self.labels, self.camera, w, h)
        return screen(frame, self.camera, self.labels, self.spot, note, show_horizon, why or "no good spot seen",
                      "  |  ".join(t for t in (self.warning, getattr(self.camera, "problem", "")) if t))


def key(k, camera):
    """the two setting keys; True if something changed"""
    steps = {ord("h"): ("height", 0.05), ord("H"): ("height", -0.05), ord("t"): ("tilt", 2.0), ord("T"): ("tilt", -2.0)}
    if k not in steps:
        return False
    what, step = steps[k]
    low, high = (0.10, 2.0) if what == "height" else (5.0, 70.0)
    setattr(camera, what, round(min(max(getattr(camera, what) + step, low), high), 3))
    return True


NET = os.path.join(HERE, "tiny_net.py")          # the start setting: it did better than the rules on real photos (README)


def which_judge(a):
    """the file that judges, or None for the colour and outline rules"""
    if a.net:
        return a.net
    if a.fine:
        return os.path.join(HERE, "ground_net.py")          # second learned judge: finer squares, slower (README)
    if a.rules:
        return None
    return NET


def check(a):
    print("python  ", sys.version.split()[0])
    print("opencv  ", cv2.__version__)
    print("numpy   ", np.__version__)
    cameras = glob.glob("/dev/video*")
    print("devices ", " ".join(sorted(cameras)) or "none listed")
    got = open_camera(a.camera)
    if not got:
        print(NO_CAMERA)
        return 1
    cap, frame, n = got
    cap.release()
    s = Scanner(Camera.load(a.settings, height=a.height, tilt=a.tilt, hfov=a.hfov), which_judge(a), People(True))
    print("judge    %s" % (s.warning or (os.path.basename(which_judge(a)) if which_judge(a) else "rules")))
    t = time.perf_counter()
    for _ in range(20):
        s(frame.copy())
    s.people.close()
    print("camera   %d, %d x %d" % (n, frame.shape[1], frame.shape[0]))
    print("speed    %.0f pictures a second can be judged and drawn" % (20 / (time.perf_counter() - t)))
    print("people   %s" % ("can be checked" if s.people.watcher and s.people.watcher.net is not None else "CANNOT be checked: no circle will be drawn"))
    print("ALL THERE. Start:  python3 ~/GrappStar/jetson_smart/start.py scan")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="ground scanner")
    p.add_argument("--video", help="film or photo instead of the webcam")
    p.add_argument("--camera", type=int, help="number of the webcam (/dev/videoN)")
    p.add_argument("--height", type=float, help="camera above the ground, metres")
    p.add_argument("--tilt", type=float, help="camera looks down by this many degrees")
    p.add_argument("--hfov", type=float, help="opening of the lens from left to right, degrees (standard 72)")
    p.add_argument("--net", help="a python file with classify(squares) to judge the squares")
    p.add_argument("--fine", action="store_true", help="the second learned judge: better grass, less wrong red on earth, slower")
    p.add_argument("--rules", action="store_true", help="the colour and outline rules instead of the small learned judge")
    p.add_argument("--check", action="store_true")
    p.add_argument("--save", help="write the scanned film to this file and open no window")
    p.add_argument("--window", action="store_true", help="a window, not full screen")
    p.add_argument("--settings", default=SETTINGS, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.check:
        return check(a)
    camera = Camera.load(a.settings, height=a.height, tilt=a.tilt, hfov=a.hfov)
    source = Source(a.video, a.camera)
    scanner = Scanner(camera, which_judge(a), People(source.live))
    if a.save:
        return to_file(scanner, source, a.save)

    cv2.namedWindow(NAME, cv2.WINDOW_NORMAL)
    full = not a.window
    if full:
        cv2.setWindowProperty(NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    film, set_until, message, message_until = None, 0.0, "", 0.0
    seen_window = False
    try:
        while True:
            frame = source.read()
            if frame is None:
                if source.live:
                    print(NO_CAMERA)
                break
            now = time.monotonic()
            out = scanner(frame, message if now < message_until else "", now < set_until)
            if film:
                film.add(out, now)
                if film.broken:
                    message, message_until = film.broken, now + 2
            shown = out
            if film:                                        # the red dot is only on the screen, not in the film
                shown = out.copy()
                cv2.circle(shown, (shown.shape[1] - 30, 30), 11, (40, 40, 230), -1, cv2.LINE_AA)
            cv2.imshow(NAME, shown)
            k = cv2.waitKey(1) & 0xFF
            if k in (ord("q"), ord("Q"), 27):
                break
            if key(k, camera):
                try:
                    camera.save(a.settings)
                except OSError as e:
                    print("settings not saved:", e)
                scanner.steady.clear()
                set_until = message_until = now + 4
                message = "camera %.2f m high, looks down %.0f degrees" % (camera.height, camera.tilt)
            elif k in (ord("w"), ord("W")):
                full = not full
                cv2.setWindowProperty(NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
            elif k in (ord("f"), ord("F"), ord("r"), ord("R")):
                if film:
                    film.close()
                    message, film = "saved " + film.path, None
                else:
                    try:
                        film = Film(OUT)
                        message = "recording"
                    except OSError as e:
                        message = "COULD NOT RECORD: %s" % e
                print(message)
                message_until = now + 2
            elif k in (ord("p"), ord("P")):
                try:
                    os.makedirs(OUT, exist_ok=True)
                    path = free_name(OUT, ".png")
                    ok = cv2.imwrite(path, fit(out, 1920, 1080))
                    message = ("saved " if ok else "COULD NOT SAVE ") + path
                except OSError as e:
                    message = "COULD NOT SAVE: %s" % e
                print(message)
                message_until = now + 2
            visible = cv2.getWindowProperty(NAME, cv2.WND_PROP_VISIBLE)
            if seen_window and visible == 0:
                break
            seen_window = seen_window or visible >= 1
    finally:
        if film:
            film.close()
            print("saved", film.path)
        source.close()
        if scanner.people:
            scanner.people.close()
        cv2.destroyAllWindows()
    return 0


def to_file(scanner, source, path):
    """no window: every picture of a film (or one photo) scanned and written"""
    if source.live:
        sys.exit("--save needs --video")
    if source.still is not None:
        out = scanner(source.read())
        if not cv2.imwrite(path, out):
            sys.exit("cannot write " + path)
        return 0
    fps = source.cap.get(cv2.CAP_PROP_FPS) or FILM_FPS
    writer, n, t = None, 0, time.perf_counter()
    while True:
        frame = source.read()
        if frame is None:
            break
        out = scanner(frame)
        if writer is None:
            writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (out.shape[1], out.shape[0]))
            if not writer.isOpened():
                sys.exit("cannot write " + path)
        writer.write(out)
        n += 1
    source.close()
    if writer is None:
        sys.exit("no pictures in " + source.name)
    writer.release()
    print("%d pictures, %.1f a second, written to %s" % (n, n / (time.perf_counter() - t), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
