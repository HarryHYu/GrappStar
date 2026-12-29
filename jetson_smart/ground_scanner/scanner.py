#!/usr/bin/env python3
"""The ground scanner: a webcam looks at the ground ahead, the screen shows squares lying on it, green, yellow, red or grey.

    python3 scanner.py                     the webcam, full screen
    python3 scanner.py --check             is everything there? does the camera answer?
    python3 scanner.py --video FILE        a film or a photo instead of the webcam

Keys: h = camera higher, H = lower, t = look more down, T = less, f = full screen, r = record on/off, p = photo, q = quit.
It only looks and draws. It is not connected to any motor or launcher and sends nothing anywhere."""
import argparse
import glob
import os
import sys
import time

try:
    import cv2
    import numpy as np
except ImportError as e:
    sys.exit("Missing: %s\nOn the Jetson type:  sudo apt install python3-opencv python3-numpy" % e.name)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from draw import screen                                   # noqa: E402
from ground import Camera, ROWS                           # noqa: E402
from judge import Steady, best_spot, judge, load_network  # noqa: E402

NAME = "ground scanner (q = quit)"
FILM_FPS = 20
SETTINGS = os.path.expanduser("~/.ground_scanner.json")
OUT = os.path.expanduser("~/ground_scanner_films")

NO_CAMERA = """NO CAMERA. Do these in order:
  1. Pull the USB plug of the webcam out, put it into another USB socket (on the Jetson a blue one), wait 5 seconds.
  2. Close every other program that uses the camera (the other GrappStar programs too).
  3. Type:  ls /dev/video*     Nothing listed: the Jetson does not see the camera. Try the cable or the camera on a laptop.
  4. Listed, but still no picture: python3 scanner.py --camera 1   (or 2)"""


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
        self.cap, self.still, self.live = None, None, video is None
        if video is None:
            got = open_camera(number)
            if not got:
                sys.exit(NO_CAMERA)
            self.cap, _, n = got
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
        return frame if ok else None

    def close(self):
        if self.cap is not None:
            self.cap.release()


class Film:
    """1080p, plays back in real time: a slow computer writes a picture twice instead of speeding the film up"""
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.path = os.path.join(folder, time.strftime("scan_%Y%m%d_%H%M%S.mp4"))
        self.writer = cv2.VideoWriter(self.path, cv2.VideoWriter_fourcc(*"mp4v"), FILM_FPS, (1920, 1080))
        if not self.writer.isOpened():
            raise OSError("cannot write " + self.path)
        self.start, self.written = None, 0

    def add(self, picture, now):
        self.start = now if self.start is None else self.start
        due = int((now - self.start) * FILM_FPS) + 1
        big = fit(picture, 1920, 1080)
        while self.written < due:
            self.writer.write(big)
            self.written += 1

    def close(self):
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


class Scanner:
    """one picture in, one finished screen out"""
    def __init__(self, camera, network=None):
        self.camera, self.steady = camera, Steady()
        self.judge = load_network(network) if network else judge
        self.labels, self.spot = None, None

    def __call__(self, frame, note="", show_horizon=False):
        if frame.shape[1] > 1280:
            frame = fit(frame, 1280, int(round(frame.shape[0] * 1280 / frame.shape[1])))
        h, w = frame.shape[:2]
        view, inside = self.camera.top_view(frame)
        widths = [self.camera.pixels_per_cell(r, w, h) for r in range(ROWS)]
        self.labels = self.steady(self.judge(view, inside, widths))
        self.spot = best_spot(self.labels, self.camera, w, h)
        return screen(frame, self.camera, self.labels, self.spot, note, show_horizon)


def key(k, camera):
    """the two setting keys; True if something changed"""
    steps = {ord("h"): ("height", 0.05), ord("H"): ("height", -0.05), ord("t"): ("tilt", 2.0), ord("T"): ("tilt", -2.0)}
    if k not in steps:
        return False
    what, step = steps[k]
    low, high = (0.10, 2.0) if what == "height" else (5.0, 70.0)
    setattr(camera, what, round(min(max(getattr(camera, what) + step, low), high), 3))
    return True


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
    s = Scanner(Camera.load(a.settings, height=a.height, tilt=a.tilt, hfov=a.hfov))
    t = time.perf_counter()
    for _ in range(20):
        s(frame.copy())
    print("camera   %d, %d x %d" % (n, frame.shape[1], frame.shape[0]))
    print("speed    %.0f pictures a second can be judged and drawn" % (20 / (time.perf_counter() - t)))
    print("ALL THERE. Start:  python3 scanner.py")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="ground scanner")
    p.add_argument("--video", help="film or photo instead of the webcam")
    p.add_argument("--camera", type=int, help="number of the webcam (/dev/videoN)")
    p.add_argument("--height", type=float, help="camera above the ground, metres")
    p.add_argument("--tilt", type=float, help="camera looks down by this many degrees")
    p.add_argument("--hfov", type=float, help="opening of the lens from left to right, degrees (standard 72)")
    p.add_argument("--net", help="a python file with classify(squares), used instead of the rules")
    p.add_argument("--check", action="store_true")
    p.add_argument("--save", help="write the scanned film to this file and open no window")
    p.add_argument("--window", action="store_true", help="a window, not full screen")
    p.add_argument("--settings", default=SETTINGS, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.check:
        return check(a)
    camera = Camera.load(a.settings, height=a.height, tilt=a.tilt, hfov=a.hfov)
    scanner = Scanner(camera, a.net)
    source = Source(a.video, a.camera)
    if a.save:
        return to_file(scanner, source, a.save)

    cv2.namedWindow(NAME, cv2.WINDOW_NORMAL)
    full = not a.window
    if full:
        cv2.setWindowProperty(NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    film, set_until, message, message_until, frame = None, 0.0, "", 0.0, None
    try:
        while True:
            new = source.read()
            if new is None:
                if frame is None or source.live:
                    print("The camera or film gave no more pictures.")
                    break
                break
            frame = new
            now = time.monotonic()
            out = scanner(frame, message if now < message_until else "", now < set_until)
            if film:
                film.add(out, now)
            shown = out
            if film:                                        # the red dot is only on the screen, not in the film
                shown = out.copy()
                cv2.circle(shown, (shown.shape[1] - 30, 30), 11, (40, 40, 230), -1, cv2.LINE_AA)
            cv2.imshow(NAME, shown)
            k = cv2.waitKey(1) & 0xFF
            if k in (ord("q"), 27):
                break
            if key(k, camera):
                camera.save(a.settings)
                scanner.steady.clear()
                set_until = message_until = now + 4
                message = "camera %.2f m high, looks down %.0f degrees" % (camera.height, camera.tilt)
            elif k == ord("f"):
                full = not full
                cv2.setWindowProperty(NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
            elif k == ord("r"):
                if film:
                    film.close()
                    message, film = "saved " + film.path, None
                else:
                    film = Film(OUT)
                    message = "recording"
                print(message)
                message_until = now + 2
            elif k == ord("p"):
                os.makedirs(OUT, exist_ok=True)
                path = os.path.join(OUT, time.strftime("scan_%Y%m%d_%H%M%S.png"))
                ok = cv2.imwrite(path, fit(out, 1920, 1080))
                message = ("saved " if ok else "COULD NOT SAVE ") + path
                print(message)
                message_until = now + 2
            if cv2.getWindowProperty(NAME, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        if film:
            film.close()
            print("saved", film.path)
        source.close()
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
