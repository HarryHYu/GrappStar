"""The desk demo: big arrows and one big word.   python3 -m smart_rover demo

The program PRETENDS that the rover's wheels turn. Push the camera: MOVING. Stop pushing: STUCK. Cover it: CANNOT TELL.
Keys: q or Esc ends, f full screen on and off.

"rescue" in place of "demo" shows also what the program would tell the motors: forward, OFF when it digs in, then slowly back.
"probe": the program asks for 15 cm and looks how far the camera really came.
The motors are pretended. More keys there: space begins again, s = stop."""
from __future__ import annotations

import argparse
import glob
import importlib
import os
import re
import sys
import threading
import time

import cv2
import numpy as np

from .backout import ASK, BACK, DRIVE, FREE, REST, STOPPED, BackOut, PretendMotors, Probe, Rule
from .camera_motion import MotionEye
from . import desk
from .desk import camera
from .early import DigInWatch
from .still import StillEye
from .stuck import StuckConfig, StuckJudge

W, H, BAND = 1280, 960, 240                              # the canvas; BAND is the strip with the word
GREEN, RED, GREY, BLUE, INK = (70, 150, 30), (40, 40, 205), (95, 95, 95), (170, 110, 20), (255, 255, 255)
AMBER = (0, 110, 215)
FONT = cv2.FONT_HERSHEY_DUPLEX
WANT = .12                                               # m/s the wheels pretend
LOOK = .075                                              # s, at least, between two looks: the limits were tried with 10 looks a second, a webcam gives 30 or 60


def words(img, text, x, y, height, col=INK, right=None):
    """Text of a given height in pixels, made smaller when it would run out of the picture."""
    s = height / 21.0
    th = max(1, int(round(s * 1.7)))
    w = cv2.getTextSize(text, FONT, s, th)[0][0]
    room = (right or img.shape[1] - 30) - x
    if w > room:
        s *= room / w
        th = max(1, int(round(s * 1.7)))
    cv2.putText(img, text, (int(x), int(y)), FONT, s, col, th, cv2.LINE_AA)


PLAIN = {"too dark or nothing to see": "too dark, or no pattern: switch a light on",
         "too bright": "too bright: turn the camera away from the window",
         "the picture is frozen": "the picture never changes: USB plug out and in again",
         "gap in the video": "too few pictures each second: more light, or close other programs",
         "too few points to follow": "I see no pattern: put a patterned cloth under the camera",
         "too few points on the ground": "I see too little ground: tilt the camera down",
         "the points on the ground do not agree": "something else is moving in the picture"}


class Demo:
    """One picture in, one finished screen out. No window and no camera in here, so it can be tested."""

    percent = arrows = True

    def __init__(self, height=.20, pitch=20.0):
        self.height, self.pitch = height, pitch
        self.size = None
        self.why = ""
        self.reset()

    def reset(self):
        self.eye = None
        self.judge = StuckJudge(StuckConfig(hold_s=.8, grace_s=.5, blind_s=1.2), prior=.4)          # it begins without an opinion
        self.word, self.last_t, self.early = "LOOK", None, DigInWatch()

    def step(self, img, t):
        size = (img.shape[1], img.shape[0])
        if self.last_t is not None and size == self.size and 0 <= t - self.last_t < LOOK:
            return self.draw(img, self.m, self.p)        # too soon to judge again: only show the new picture
        if self.eye is None or size != self.size:
            self.reset()
            self.size = size
            self.eye = MotionEye(camera(self.height, self.pitch, size))
        m = self.eye.update(img, t)
        self.stretch = .3 / max(.01, t - self.last_t) if self.last_t is not None else 1.0      # an arrow = the way in 0.3 s, at any camera speed
        self.last_t = t
        a = self.judge.update(t, WANT, 0.0, None, None, m)
        e = self.early.update(t, WANT, 0.0, m)
        self.why = ""
        if a.state == "cannot tell":
            self.word, self.why = "CANNOT TELL", PLAIN.get(m.why, m.why)
        elif a.state in ("stuck", "moving"):
            self.word = a.state.upper()
        if e.warn and self.word in ("MOVING", "DIGGING IN"):     # sooner than STUCK: the way the picture moves is dropping away
            self.word, self.why = "DIGGING IN", "it slows down although the wheels turn: stop, drive back (long grass and wind: may be wrong)"
        elif self.word == "DIGGING IN":
            self.word = "MOVING"
        if self.word == "CANNOT TELL" and a.state != "cannot tell" and m.ok:        # it sees again, but has not decided yet
            self.word = "LOOK"
        self.p, self.m = a.p, m
        self.img = img
        self.after(t, m)
        return self.draw(img, m, a.p)

    def after(self, t, m):
        """room for the show with the motors"""

    def key(self, k):
        pass

    def end(self):
        """lines to print when the show is over"""
        return []

    def draw(self, img, m, p):
        out = np.zeros((H, W, 3), np.uint8)
        r = max(W / img.shape[1], (H - BAND) / img.shape[0])
        big = cv2.resize(img, None, fx=r, fy=r)
        x0, y0 = (big.shape[1] - W) // 2, (big.shape[0] - (H - BAND)) // 2
        out[:H - BAND] = big[y0:y0 + H - BAND, x0:x0 + W]
        tr = self.eye.track if m.ok and self.arrows else None
        if tr is not None:
            k = big.shape[1] / self.eye.cam.calib_size[0]
            for u, v, ground in zip(*tr):
                u, v = u * k - (x0, y0), v * k - (x0, y0)
                e = u + self.stretch * (v - u)
                if max(u[1], e[1]) > H - BAND - 4 or not ground and np.hypot(*(e - u)) < 6:
                    continue
                a, b = tuple(int(q) for q in u), tuple(int(q) for q in e)
                if np.hypot(*(e - u)) < 6:
                    cv2.circle(out, a, 6, (0, 0, 0), -1, cv2.LINE_AA)
                    cv2.circle(out, a, 4, (0, 225, 255), -1, cv2.LINE_AA)
                    continue
                cv2.arrowedLine(out, a, b, (0, 0, 0), 9, cv2.LINE_AA, tipLength=.3)
                cv2.arrowedLine(out, a, b, (0, 225, 255) if ground else (200, 200, 200), 4, cv2.LINE_AA, tipLength=.3)
        col = {"MOVING": GREEN, "STUCK": RED, "DIGGING IN": AMBER, "BACKING OFF": BLUE, "FREE": GREEN, "GIVE UP": RED, "FIRM": GREEN, "SET ANCHOR": AMBER, "CANNOT TELL": GREY}.get(self.word, BLUE)
        out[H - BAND:] = col
        percent = self.percent and self.word != "CANNOT TELL"
        words(out, self.word, 40, H - 82, 125, right=W - 330 if percent else W - 40)
        small = self.why if self.why else f"the wheels pretend to turn, the camera sees {100 * abs(m.v) if m.ok else 0:.0f} cm/s"
        words(out, small, 44, H - 26, 26)
        if percent:
            words(out, f"{100 * p:.0f} %", W - 290, H - 120, 62)
            words(out, "chance of stuck", W - 290, H - 82, 20)
        return out


class Rescue(Demo):
    """The same, and the program gives orders to pretended motors: off when it digs in, then slowly back."""
    percent = False
    REST = 7.0                                           # s after the end until it begins again by itself

    def reset(self):
        super().reset()
        self.motors = PretendMotors()
        eye = StillEye(camera(self.height, self.pitch, (1280, 720)))
        self.out, self.t_end, self.moved = BackOut(self.motors, Rule(rover_m=.15), eye), None, False        # a short rover, for a short table
        self.said = self.motors.words

    def after(self, t, m):
        s = self.out.update(t, WANT, 0.0, m, picture=self.img)
        blind = self.word == "CANNOT TELL"
        if s.state == DRIVE:
            self.moved = self.moved or self.word == "MOVING"
            if not blind:
                self.word = "MOVING" if self.word in ("MOVING", "DIGGING IN") else "PUSH ME"
                self.why = "" if self.word == "MOVING" else "push the camera slowly forward over the cloth"
        else:
            self.word = {STOPPED: "DIGGING IN", ASK: "LOOK BEHIND", BACK: "BACKING OFF", REST: "BACKING OFF", FREE: "FREE"}.get(s.state, "GIVE UP")
            self.why = f"push {s.pushes}, came {100 * s.came_m:.0f} cm. Pull the camera slowly back." if s.state in (BACK, REST) else s.say
            if s.state in (FREE,) or self.word == "GIVE UP":
                self.t_end = t if self.t_end is None else self.t_end
                if t - self.t_end > self.REST:
                    self.key("again")
        self.said = self.motors.words

    def key(self, k):
        if k == "again":
            self.reset_show()
        elif k == "stop":
            self.out.stop()

    def reset_show(self):
        self.out.again()
        self.t_end = None
        self.judge = StuckJudge(self.judge.c, prior=.4)
        self.early = DigInWatch()
        self.word, self.why = "PUSH ME", ""

    def draw(self, img, m, p):
        return top_strip(super().draw(img, m, p), self.said)


class ProbeShow(Demo):
    """Try the ground: the program asks for 15 cm, the person pushes the camera, the camera says how far it came."""
    percent = False

    def reset(self):
        super().reset()
        self.motors = PretendMotors()
        self.probe, self.t_ready, self.t_done, self.word = Probe(self.motors), None, None, "GET READY"

    def after(self, t, m):
        p = self.probe
        if self.t_ready is None:
            self.t_ready = t
        if p.state == "ready":
            left = 4 - (t - self.t_ready)
            self.word, self.why = "GET READY", f"put the camera on the first line. In {max(0, left):.0f} s: push it 15 cm, in 4 s"
            if left <= 0:
                p.start()
        r = p.update(t, m)
        if p.state == "forward":
            self.word, self.why = "PUSH", f"asked {100 * p.asked:.0f} cm, came {100 * max(0, p.came):.0f} cm"
        elif r or p.state in ("looking", "back", "done"):
            self.word = {"firm": "FIRM", "soft": "SET ANCHOR"}.get(p.result, "CANNOT TELL")
            self.why = (f"asked {100 * p.asked:.0f} cm, came {100 * max(0, p.came):.0f} cm: " + {"firm": "drive on", "soft": "3 cm are missing, it is soft here"}.get(p.result, "")
                        if p.result != "blind" else "I did not see the ground: more light, more pattern")
        if p.state == "done":
            self.t_done = self.t_done or t
            if t - self.t_done > 7:
                self.key("again")

    def key(self, k):
        self.probe.stop()
        if k == "again":
            self.t_ready = self.t_done = None

    def draw(self, img, m, p):
        return top_strip(super().draw(img, m, p), self.motors.words)


def top_strip(out, said):
    cv2.rectangle(out, (0, 0), (W, 92), (25, 25, 25), -1)
    words(out, said, 40, 68, 50, {"MOTORS OFF": (110, 110, 255), "MOTORS FORWARD": (120, 235, 120)}.get(said, (255, 190, 90)), right=W - 260)
    words(out, "(pretended)", W - 235, 62, 26, (190, 190, 190))
    return out


def message(title, lines, col=GREY):
    """A screen without a picture: what is wrong and what to do."""
    out = np.zeros((H, W, 3), np.uint8)
    out[:] = col
    words(out, title, 60, 250, 110)
    for i, s in enumerate(lines):
        words(out, s, 64, 400 + 80 * i, 36)
    return out


def found():
    return sorted((int(m.group(1)) for d in glob.glob("/dev/video*") if (m := re.fullmatch(r"/dev/video(\d+)", d))))


def users(i, root="/proc"):
    """Which other programs hold camera i? Only those of the same user can be seen. Ubuntu's own picture and sound service (pipewire) can keep
    a camera open without using it: it does not count."""
    out = []
    for p in glob.glob(root + "/[0-9]*"):
        pid = os.path.basename(p)
        if pid == str(os.getpid()):
            continue
        try:
            if any(os.readlink(f) == f"/dev/video{i}" for f in glob.glob(p + "/fd/*")):
                with open(p + "/cmdline", "rb") as c:
                    q = c.read().decode(errors="replace").split("\0")
                name = " ".join(os.path.basename(w) for w in q[:4] if w and w != "-m")
                if not name.startswith(("pipewire", "wireplumber")):
                    out.append(f"{name[:34]} (number {pid})")
        except OSError:
            continue
    return out


def shut(i):
    """The camera is there, but this user may not open it (not in the group video)."""
    d = f"/dev/video{i}"
    return os.path.exists(d) and not os.access(d, os.R_OK | os.W_OK)


def number(src):
    """camera number of "0" or "/dev/video0", None for a file"""
    m = re.fullmatch(r"(?:/dev/video)?(\d+)", str(src))
    return int(m.group(1)) if m else None


def open_one(src):
    is_file = isinstance(src, str) and os.path.isfile(src)
    if isinstance(src, int) and (src not in found() or users(src)) or isinstance(src, str) and not os.path.exists(src):
        return None, None                                # not there, or another program has it
    cap = cv2.VideoCapture(src) if not isinstance(src, int) else cv2.VideoCapture(src, cv2.CAP_V4L2)
    if not is_file and cap.isOpened():
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    if cap.isOpened():
        for _ in range(1 if is_file else 5):             # some cameras need a moment, some numbers give no picture at all
            ok, img = cap.read()
            if ok and img is not None:
                return cap, img
    cap.release()
    return None, None


def why_none(want):
    """The screen lines for "no picture"."""
    have = found()
    if not have:
        return "NO CAMERA", ["I see no camera on the USB plugs.", "Pull the webcam's USB plug and put it in again.", "I keep looking. q ends."]
    if all(shut(i) for i in have):
        return "NOT ALLOWED", ["Ubuntu does not let you use the camera yet.", "q ends. Then type: sudo adduser $USER video",
                               "Restart the Jetson, then start me again."]
    for i in have:
        u = users(i)
        if u and "grappstar serve" in u[0]:
            return "CAMERA BUSY", [f"The GrappStar window still has camera {i}. Close it.",
                                   'No such window? Press q, then type: pkill -f "grappstar serve"', "and start me again."]
        if u:
            return "CAMERA BUSY", [f"{u[0]} uses camera {i}.", "Close that program. I go on by myself.", "q ends."]
    return "NO PICTURE", ["Cameras found: " + ", ".join(map(str, have)) + ", but none gives a picture.", "Close other camera programs,",
                          "then USB plug out and in again.", "I keep looking. q ends."]


def screen_problem():
    """None when a window can be opened, else the sentence. Tried in a second Python: a bad screen kills the program that asks."""
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return "I find no monitor. Sit at the Jetson's own screen, open a terminal there and type the same line (over ssh it can't work)."
    code = ("import os\nd=os.open(os.devnull,2)\nos.dup2(d,1);os.dup2(d,2)\nimport cv2\n"
            "try:\n cv2.namedWindow('x');cv2.destroyAllWindows()\nexcept cv2.error as e:\n"
            " os._exit(4 if 'not implemented' in str(e) else 3)\nos._exit(0)")
    pid = os.spawnv(os.P_NOWAIT, sys.executable, [sys.executable, "-c", code])
    t0 = time.monotonic()
    p, st = 0, 1
    while time.monotonic() - t0 < 15 and not p:
        p, st = os.waitpid(pid, os.WNOHANG)
        time.sleep(.05)
    if not p:
        os.kill(pid, 9)
        os.waitpid(pid, 0)
        st = 1
    if st == 0:
        return None
    if os.WIFEXITED(st) and os.WEXITSTATUS(st) == 4:
        return ("This OpenCV can't open windows. Type: python3 -m pip uninstall opencv-python-headless opencv-python "
                "(then NVIDIA's own one is used; on another computer: python3 -m pip install opencv-python).")
    return "I can't reach the monitor. Sit at the Jetson's own screen, open a terminal there and type the same line (over ssh it can't work)."


class Source:
    """The newest picture, always. Looks for the camera, looks for it again when it goes away."""

    def __init__(self, want=None):
        self.want, self.note, self.img, self.t, self.n = want, "", None, 0.0, 0
        self.state = "looking"                           # looking, running, none, ended
        self.stop = False
        self.lock = threading.Lock()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _open(self):
        w = self.want
        if w is not None and number(w) is None:
            return open_one(w)
        w = None if w is None else number(w)
        have = found()
        tries = ([w] if w is not None else []) + have
        for i in dict.fromkeys(tries):
            cap, img = open_one(i)
            if cap is not None:
                self.note = f"camera {w} is not there, using {i}" if w is not None and w != i else ""
                return cap, img
        return None, None

    def _run(self):
        while not self.stop:
            try:
                self._watch()
                if self.state == "ended":
                    return
            except Exception:                            # a camera that is pulled out can make OpenCV fail in many ways
                self.state = "none"
                time.sleep(.5)

    def _watch(self):
        while not self.stop:
            cap, img = self._open()
            if cap is None:
                self.state = "none"
                for _ in range(10):
                    if self.stop:
                        return
                    time.sleep(.1)
                continue
            is_file = isinstance(self.want, str) and os.path.isfile(self.want)
            fps = min(60.0, cap.get(cv2.CAP_PROP_FPS) or 30.0) if is_file else 0
            self.state, bad, t0, k = "running", 0, time.monotonic(), 0
            while not self.stop and bad < 20:
                if img is not None:
                    with self.lock:
                        self.img, self.n = img, self.n + 1
                        self.t = k / fps if is_file else time.monotonic()
                    k, bad = k + 1, 0
                    if is_file:
                        time.sleep(max(0, t0 + k / fps - time.monotonic()))
                ok, img = cap.read()
                if not ok:
                    if is_file:
                        self.state = "ended"
                        cap.release()
                        return
                    img, bad = None, bad + 1
                    time.sleep(.05)
            cap.release()

    def newest(self):
        with self.lock:
            return self.img, self.t, self.n


NAME = "GrappStar desk demo"


def window_state():
    """What OpenCV says about the window: (full screen, visible). GTK (NVIDIA's OpenCV) may say -1 to the second, Qt knows both."""
    out = []
    for p in (cv2.WND_PROP_FULLSCREEN, cv2.WND_PROP_VISIBLE):
        try:
            out.append(cv2.getWindowProperty(NAME, p))
        except cv2.error:
            out.append(-1.0)
    return out


def was_closed(before, now):
    """Only what was there before can be gone: an OpenCV that knows nothing about its window never ends the show."""
    return before[0] >= 0 > now[0] or before[1] >= 1 > now[1]


def typed(t):
    """a number behind a word like --turn: a comma is a point"""
    t = t.strip().replace(",", ".")
    if not re.fullmatch(r"[+-]?(\d*\.?\d+|\d+\.)", t):
        raise ValueError(t)
    return float(t)


def main(argv=None, show="demo"):
    from . import watch
    is_watch = show == "watch"
    text = watch.__doc__ if is_watch else importlib.import_module("." + show, __package__).__doc__ if show in ("ruler", "slip") else __doc__
    p = argparse.ArgumentParser(prog="python3 -m smart_rover " + show, description=text, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--camera", help="number of the camera, or a video file (default: the first one that gives a picture)")
    p.add_argument("--height", type=typed, default=.40 if is_watch else .20, help="lens above the ground, m")
    p.add_argument("--pitch", type=float, default=15 if is_watch else 20, help="camera looks down by this many degrees")
    p.add_argument("--window", action="store_true", help="a window, not the whole screen")
    p.add_argument("--save", help="also write the screen into this video file (.mp4 or .avi; only an .avi can still be opened after a power cut)")
    p.add_argument("--seconds", type=float, default=1e9, help=argparse.SUPPRESS)
    if is_watch:
        p.add_argument("--read", nargs="+", metavar="FILE", help="read notes of earlier walks, no camera needed")
        p.add_argument("--speed", type=float, default=.2, help="walking speed, m/s")
        p.add_argument("--quiet", action="store_true", help="no clicks from the speaker")
    if show == "slip":
        p.add_argument("--turn", type=typed, default=7.5, help="string for one full turn of the stick, cm: measure ten turns and divide by ten")
        p.add_argument("--hand", action="store_true", help="only the books and two lines, no stick: your hand pushes 30 cm, then lets go")
        p.add_argument("--factor", type=typed, default=1, help="30 divided by the middle number of round 1 of the ruler")
        p.add_argument("--read", nargs="*", metavar="FILE", help="read the tables of the last day, or these files. No camera needed")
    if show == "ruler":
        p.add_argument("--way", type=typed, default=30, help="how far you push, cm")
        p.add_argument("--read", nargs="*", metavar="FILE", help="read the tables of the last day, or these files. No camera needed")
    a = p.parse_args(argv)
    if show == "slip" and a.read is not None:
        from . import slip_read
        return slip_read.main(a.read)
    if show == "ruler" and a.read is not None:
        from . import eye_read
        return eye_read.main(a.read)
    if is_watch and not .02 <= a.speed <= 1:
        print("--speed must be 0.02 to 1 (metres each second).")
        return 2
    if is_watch and a.read:
        return watch.read(a.read, a.speed)
    if show == "slip" and not (3 <= a.turn <= 30 and .5 <= a.factor <= 2) or show == "ruler" and not 5 <= a.way <= 1000:
        print("--turn must be 3 to 30 (ONE turn, not ten), --way 5 to 1000 (centimetres), --factor 0.5 to 2. Measure again.")
        return 2
    if a.camera is not None and number(a.camera) is None:
        if not os.path.isfile(a.camera):
            print(f"I find no video file {a.camera}. Look at its name, or leave out --camera.")
            return 2
        cap, _ = open_one(a.camera)
        if cap is None:
            print(f"{a.camera} is no video that I can play. Take an .mp4 file, or leave out --camera.")
            return 2
        cap.release()
    if not .02 <= a.height <= 3 or not -30 <= a.pitch <= 80:
        print("--height must be 0.02 to 3 (metres) and --pitch -30 to 80 (degrees down). Measure again.")
        return 2
    bad = screen_problem()
    if bad:
        print(bad)
        return 2
    cv2.namedWindow(NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(NAME, W, H)
    full = not a.window
    cv2.setWindowProperty(NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
    is_film = a.camera is not None and number(a.camera) is None
    if is_watch:
        demo = watch.Watch(a.height, a.pitch, a.speed, a.camera if is_film else "")
        tick = None if is_film or a.quiet else watch.Ticker(a.speed)
        if demo.log.problem:
            print(demo.log.problem)
    else:
        from .ruler import Ruler
        from .slip import Slip
        more = {"way": a.way} if show == "ruler" else {"turn": a.turn, "factor": a.factor} if show == "slip" else {}
        demo, tick = {"rescue": Rescue, "probe": ProbeShow, "ruler": Ruler, "slip": Slip}.get(show, Demo)(a.height, a.pitch, **more), None
        if show == "slip" and a.hand:
            demo.by_hand()
    src, last, t0, film, said = Source(a.camera), 0, time.monotonic(), None, ""
    win = None
    fresh = time.monotonic()
    from .check import HOT, chip_c
    look_heat, told_hot = fresh, False
    screen = message("ONE MOMENT", ["looking for the camera"], BLUE)
    try:
        while time.monotonic() - t0 < a.seconds:
            img, t, n = src.newest()
            todo = ""
            if n != last:
                last, fresh = n, time.monotonic()
                screen = demo.step(img, t)
                if src.note or desk.LENS_NOTE:
                    words(screen, src.note or desk.LENS_NOTE, 30, 50 if show in ("demo", "watch", "ruler") else 230 if show == "slip" else 130, 28, (0, 225, 255))
                word = demo.word
            elif src.state == "ended":
                break
            elif src.state == "none":
                word, lines = why_none(a.camera)
                screen, todo = message(word, lines), " ".join(lines)
                demo.reset()
            elif time.monotonic() - fresh > 1.5 and last:
                screen, word = message("CAMERA GONE", ["No new picture from it.", "Is the plug still in? I keep looking."]), "CAMERA GONE"
                demo.reset()
            else:
                word = said or "ONE MOMENT"
            if time.monotonic() > look_heat:                     # two hours of camera on a hot day
                look_heat, c = time.monotonic() + 20, chip_c()
                if c is not None and c >= HOT and not told_hot:
                    told_hot = True
                    print(f"The Jetson is hot: {c:.0f} degrees. From 99 it slows down, at 104 it switches off. End with q and let it cool: out of the sun, its fan free.", flush=True)
            if word != said:
                more = todo or (demo.why if word == demo.word else "")
                print(f"{time.monotonic() - t0:6.1f} s  {word}  {more}".rstrip(), flush=True)
                said = word
            if a.save:
                if film is None:
                    film, due = cv2.VideoWriter(a.save, cv2.VideoWriter_fourcc(*("MJPG" if a.save.lower().endswith(".avi") else "mp4v")), 15, (W, H)), time.monotonic()
                    if not film.isOpened():
                        print(f"I can't write the film {a.save}. I go on without it.")
                        a.save, film = None, None
                        continue
                while due <= time.monotonic():
                    film.write(screen)
                    due += 1 / 15
            cv2.imshow(NAME, screen)
            k = cv2.waitKey(15) & 0xFF
            now = window_state()
            if k in (ord("q"), 27) or win and was_closed(win, now):       # closed with the mouse: imshow would open it again
                break
            win = now
            if k == ord(" "):
                demo.key("again")
            if k == ord("s"):
                demo.key("stop")
            if k == ord("u"):
                demo.key("undo")
            if ord("0") <= k <= ord("8"):
                demo.key(chr(k))
            if tick is not None and time.monotonic() - t0 > 2 and not tick.playing():
                print("No sound comes out. Walk by the yellow dot on the screen: one blink = one second.")
                tick.stop()
                tick = None
            if k == ord("f"):
                full = not full
                cv2.setWindowProperty(NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        src.stop = True
        if tick is not None:
            tick.stop()
        for line in demo.end():
            print(line, flush=True)
        src.thread.join(2)
        if film is not None:
            film.release()
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
