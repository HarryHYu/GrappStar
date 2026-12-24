"""Everything a desk can do to the demo. Every case must end in one plain sentence that says what to do, never in a stack trace."""
import os
import signal
import subprocess
import sys
import time

import cv2
import numpy as np
import pytest

from smart_rover import __main__ as entrance
from smart_rover import check, demo

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMALL = np.random.default_rng(0).integers(0, 255, (90, 160, 3), dtype=np.uint8)
IMG = cv2.resize(SMALL, (640, 360), interpolation=cv2.INTER_CUBIC)


def run(args, env=None, cwd=HERE, first="", timeout=60):
    """start the program as he would; first: python lines that break something beforehand"""
    e = dict(os.environ, PYTHONPATH=HERE, **(env or {}))
    e = {k: v for k, v in e.items() if v is not None}
    code = first + "\nimport sys\nfrom smart_rover.__main__ import main\nsys.exit(main(%r))" % (args,)
    p = subprocess.run([sys.executable, "-c", code], env=e, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def plain(out, err=""):
    assert "Traceback" not in out + err and "Error:" not in out + err, out + err
    assert out.strip()


class Cap:
    """a stand-in for a webcam: a list of what happens at each read"""
    opened = 0

    def __init__(self, reads, is_open=True):
        self.reads, self.is_open, self.released = list(reads), is_open, False

    def isOpened(self):
        return self.is_open

    def set(self, *_):
        return True

    def get(self, _):
        return 30.0

    def read(self):
        if not self.reads:
            time.sleep(.005)
            return True, IMG
        r = self.reads.pop(0)
        if isinstance(r, Exception):
            raise r
        return r is not None, r

    def release(self):
        self.released = True


def wait(f, s=5.0):
    t0 = time.time()
    while time.time() - t0 < s:
        if f():
            return True
        time.sleep(.01)
    return False


# ---- the camera
def test_no_webcam(monkeypatch):
    monkeypatch.setattr(demo, "found", lambda: [])
    word, lines = demo.why_none(None)
    assert word == "NO CAMERA" and "USB plug" in " ".join(lines)
    s = demo.Source()
    assert wait(lambda: s.state == "none")
    s.stop = True


def test_wrong_number(monkeypatch):
    monkeypatch.setattr(demo, "found", lambda: [0])
    monkeypatch.setattr(demo, "users", lambda i: [])
    monkeypatch.setattr(demo.cv2, "VideoCapture", lambda *a: Cap([]))
    s = demo.Source("7")
    assert wait(lambda: s.n > 2)
    assert s.note == "camera 7 is not there, using 0"
    s.stop = True


@pytest.mark.parametrize("how", ["reads nothing", "OpenCV fails"])
def test_pulled_out_and_put_back(monkeypatch, how):
    plugged, caps = [True], []

    class Webcam(Cap):
        def read(self):
            if not plugged[0]:
                if how == "OpenCV fails":
                    raise cv2.error("device gone")
                return False, None
            time.sleep(.005)
            return True, IMG
    monkeypatch.setattr(demo, "found", lambda: [len(caps) % 2] if plugged[0] else [])      # it can come back under another number
    monkeypatch.setattr(demo, "users", lambda i: [])
    monkeypatch.setattr(demo.cv2, "VideoCapture", lambda *a: caps.append(Webcam([])) or caps[-1])
    s = demo.Source()
    assert wait(lambda: s.n > 3)
    plugged[0] = False
    assert wait(lambda: s.state == "none", 8)
    n = s.n
    plugged[0] = True
    assert wait(lambda: s.n > n + 3 and s.state == "running", 8)
    s.stop = True


def test_busy_in_another_program(monkeypatch, tmp_path):
    d = tmp_path / "4242" / "fd"
    d.mkdir(parents=True)
    (d / "5").symlink_to("/dev/video0")
    (tmp_path / "4242" / "cmdline").write_bytes(b"/usr/bin/cheese\0--x\0")
    u = demo.users(0, str(tmp_path))
    assert u and "cheese" in u[0] and "4242" in u[0]
    assert demo.users(1, str(tmp_path)) == []
    monkeypatch.setattr(demo, "found", lambda: [0])
    monkeypatch.setattr(demo, "users", lambda i: u)
    assert demo.open_one(0) == (None, None)                      # not even tried: OpenCV would hang on it
    word, lines = demo.why_none(None)
    assert word == "CAMERA BUSY" and "cheese" in lines[0] and "Close that program" in lines[1]


def test_opens_but_gives_no_picture(monkeypatch):
    monkeypatch.setattr(demo, "found", lambda: [0])
    monkeypatch.setattr(demo, "users", lambda i: [])
    monkeypatch.setattr(demo.cv2, "VideoCapture", lambda *a: Cap([None] * 50))
    assert demo.open_one(0) == (None, None)
    assert demo.why_none(None)[0] == "NO PICTURE"


# ---- what the camera sees
def see(pics, dt=.1):
    d = demo.Demo()
    for i, p in enumerate(pics):
        out = d.step(p, i * dt)
    assert out.shape == (demo.H, demo.W, 3)
    return d


def noisy(img, n, s=2, seed=0):
    r = np.random.default_rng(seed)
    return [np.clip(img + r.normal(0, s, img.shape), 0, 255).astype(np.uint8) for _ in range(n)]


def test_camera_group(monkeypatch, capsys):
    """/dev/video0 is there, but the user is not in the group video"""
    monkeypatch.setattr(demo, "found", lambda: [0, 1])
    monkeypatch.setattr(demo, "users", lambda i: [])
    real = os.access
    monkeypatch.setattr(demo.os, "access", lambda p, m: False if str(p).startswith("/dev/video") else real(p, m))
    there = os.path.exists
    monkeypatch.setattr(demo.os.path, "exists", lambda p: True if str(p).startswith("/dev/video") else there(p))
    word, lines = demo.why_none(None)
    assert word == "NOT ALLOWED" and "sudo adduser $USER video" in lines[1] and "Restart the Jetson" in lines[2]
    assert "adduser" in check.try_camera() and "Restart the Jetson" in check.try_camera()


def test_numpy_too_new_is_one_sentence():
    """OpenCV built for numpy 1 with numpy 2: a page of English on the screen, seen with OpenCV 4.8.0 and numpy 2.2.6"""
    first = ("import sys, os\nimport numpy\nnumpy.__version__ = '2.2.6'\nclass H:\n    def find_spec(s, n, *a):\n        if n == 'cv2':\n"
             "            os.write(2, b'Traceback: A module that was compiled using NumPy 1.x\\n' * 40); raise ImportError('numpy.core.multiarray failed to import')\nsys.meta_path.insert(0, H())\n")
    for a in (["demo"], ["check"]):
        c, o, e = run(a, first=first)
        plain(o, e)
        assert "pip uninstall -y numpy" in o and "NumPy 1.x" not in e and c in (1, 2)


def test_another_python(tmp_path):
    """an Anaconda or venv Python without OpenCV, while the computer's own has it"""
    own = tmp_path / "python3"
    own.write_text("#!/bin/sh\nexit 0\n")
    own.chmod(0o755)
    assert f"Type {own} in place of python3" in entrance.without_opencv(ImportError("No module named 'cv2'"), str(own))
    own.write_text("#!/bin/sh\nexit 1\n")
    assert "install.sh" in entrance.without_opencv(ImportError("No module named 'cv2'"), str(own))


def test_the_terminal_says_what_to_do(monkeypatch, capsys):
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    monkeypatch.setattr(demo, "found", lambda: [])
    for f in ("namedWindow", "resizeWindow", "setWindowProperty", "imshow", "destroyAllWindows"):
        monkeypatch.setattr(demo.cv2, f, lambda *a: None)
    monkeypatch.setattr(demo.cv2, "waitKey", lambda n: time.sleep(.01) or -1)
    demo.main(["--seconds", "1.5"])
    assert "Pull the webcam's USB plug" in capsys.readouterr().out


def test_dark_room():
    d = see(noisy(IMG // 30, 30))
    assert d.word == "CANNOT TELL" and "light" in d.why


def test_very_bright_window():
    d = see(noisy(np.full_like(IMG, 252), 30, 1))
    assert d.word == "CANNOT TELL" and "window" in d.why
    half = IMG.copy()
    half[:200] = 255                                             # the window in the upper half, the cloth below still visible
    assert see(noisy(half, 60)).word == "STUCK"


def test_still_picture():
    d = see([IMG] * 30)
    assert d.word == "CANNOT TELL" and "USB plug" in d.why


def test_a_person_walks_through():
    """the camera stands still, somebody covers a third of the picture and walks across: never MOVING"""
    r, words = np.random.default_rng(1), []
    d, body = demo.Demo(), cv2.resize(r.integers(0, 255, (60, 30, 3), dtype=np.uint8), (200, 340), interpolation=cv2.INTER_CUBIC)
    for i in range(110):
        f = IMG.copy()
        x = -200 + 14 * (i - 40)                                 # begins after 4 s
        a, b = max(0, x), min(640, x + 200)
        if b > a:
            f[10:350, a:b] = body[:, a - x:b - x]
        d.step(noisy(f, 1, seed=i)[0], i / 10)
        words.append(d.word)
    assert "MOVING" not in words and words[-1] == "STUCK"


def test_low_frame_rate():
    d = see(noisy(IMG, 12), dt=1.0)                              # one picture a second
    assert d.word == "CANNOT TELL" and "too few pictures" in d.why
    assert see(noisy(IMG, 30), dt=.33).word == "STUCK"           # three a second are enough to stand still


def test_every_reason_is_in_plain_words():
    src = open(os.path.join(HERE, "smart_rover", "camera_motion.py")).read()
    import re
    for w in set(re.findall(r'why="([^"]+)"', src)) | {"too bright"}:
        if w not in ("first picture", "no picture"):
            assert w in demo.PLAIN or "too bright" in w, w


# ---- the computer
def test_no_screen_over_ssh():
    c, o, e = run(["demo"], {"DISPLAY": None, "WAYLAND_DISPLAY": None})
    plain(o, e)
    assert c == 2 and "monitor" in o
    c, o, e = run(["demo"], {"DISPLAY": ":77", "WAYLAND_DISPLAY": None})       # a screen setting that leads nowhere: OpenCV would crash
    plain(o, e)
    assert c == 2 and ("monitor" in o or "can't open windows" in o)


def test_no_internet():
    no = "import socket\ndef f(*a, **k): raise OSError('no internet')\nsocket.socket = socket.create_connection = socket.getaddrinfo = f\n"
    c, o, e = run(["demo", "--height", "9"], first=no)
    plain(o, e)
    assert "--height" in o                                       # it got as far as reading its settings
    c, o, e = run(["check"], first=no)
    plain(o, e)
    assert "Answer" in o


@pytest.mark.parametrize("args", [["demo"], ["check"], ["--camera", "0"]])
@pytest.mark.parametrize("part,word", [("cv2", "OpenCV"), ("numpy", "numpy"), ("grappstar", "folder jetson")])
def test_missing_parts(args, part, word):
    hide = f"import sys\nclass H:\n    def find_spec(s, n, *a):\n        if n.split('.')[0] == '{part}': raise ImportError(n)\nsys.meta_path.insert(0, H())\n"
    c, o, e = run(args, first=hide)
    plain(o, e)
    assert c in (1, 2) and (word in o or args == ["check"] and "NO" in o)


def test_old_python(monkeypatch):
    for v in ((3, 6, 9), (2, 7, 18)):
        monkeypatch.setattr(entrance.sys, "version_info", v)
        assert "too old" in entrance.missing()
    monkeypatch.undo()
    assert entrance.missing() is None                            # this one: 3.8, 3.10 and 3.13 were tried by hand


def test_wrong_folder(tmp_path):
    p = subprocess.run([sys.executable, os.path.join(HERE, "start.py"), "help"], cwd=str(tmp_path), capture_output=True, text=True)
    assert p.returncode == 0 and "demo" in p.stdout
    c, o, e = run(["demo", "--camera", "no_such.mp4"])
    plain(o, e)
    assert c == 2 and "no video file" in o


def test_wrong_word_and_wrong_numbers():
    for a in (["dmeo"], ["demo", "--height", "0"], ["demo", "--pitch", "95"], ["demo", "--camera", os.path.join(HERE, "pytest.ini")], ["check", "x"]):
        c, o, e = run(a)
        plain(o, e)
        assert c == 2
    c, o, e = run([])
    assert c == 0 and "check" in o


@pytest.mark.parametrize("after", [0.0, .15, .6])
def test_ctrl_c(after):
    code = ("import sys\nprint('go', flush=True)\nfrom smart_rover.__main__ import main\nimport smart_rover.__main__ as m\n"
            "import threading\nsys.exit(main(['check']))")
    p = subprocess.Popen([sys.executable, "-c", code], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p.stdout.readline()
    time.sleep(.1 + after)
    p.send_signal(signal.SIGINT)
    o, e = p.communicate(timeout=30)
    plain(o, e)
    assert "Stopped." in o or "Answer" in o


def test_ctrl_c_in_the_demo(monkeypatch, capsys):
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    monkeypatch.setattr(demo, "found", lambda: [])
    for n in ("namedWindow", "resizeWindow", "setWindowProperty", "imshow", "destroyAllWindows"):
        monkeypatch.setattr(demo.cv2, n, lambda *a: None)

    def key(_):
        raise KeyboardInterrupt
    monkeypatch.setattr(demo.cv2, "waitKey", key)
    assert demo.main([]) == 0
    assert "Stopped." in capsys.readouterr().out


def test_anything_else_is_still_one_sentence(tmp_path):
    c, o, e = run(["demo"], {"HOME": str(tmp_path)}, first="import smart_rover.demo as d\ndef f(a): raise ZeroDivisionError('x')\nd.main = f\n")
    plain(o, e)
    assert c == 1 and "Something went wrong" in o and (tmp_path / "smart_rover_problem.txt").exists()


# ---- the self check
def test_check_with_a_camera(monkeypatch, capsys):
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    monkeypatch.setattr(demo, "found", lambda: [0])
    monkeypatch.setattr(demo, "users", lambda i: [])
    monkeypatch.setattr(demo.cv2, "VideoCapture", lambda *a: Cap([]))
    assert check.main([]) == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 11 and "READY" in out[-1] and "640 x 360" in out[5]      # one line before, then ten
    assert not any(s.startswith("NO") for s in out)


def test_check_without_anything(monkeypatch, capsys):
    monkeypatch.setattr(demo, "screen_problem", lambda: "I find no monitor.")
    monkeypatch.setattr(demo, "found", lambda: [])
    assert check.main([]) == 1
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 11 and "NOT READY" in out[-1] and "Screen, Camera" in out[-1]


def test_memory(tmp_path):
    f = tmp_path / "m"
    f.write_text("MemTotal: 8388608 kB\nMemAvailable: 4194304 kB\n")
    assert check.memory_gb(str(f)) == (4.0, 8.0)
    assert check.memory_gb(str(tmp_path / "none")) is None


def test_heat(monkeypatch, tmp_path, capsys):
    def zones(**k):
        for i, (n, t) in enumerate(k.items()):
            d = tmp_path / f"thermal_zone{i}"
            d.mkdir(exist_ok=True)
            (d / "type").write_text(n.replace("_", "-") + "\n")
            (d / "temp").write_text(t)
        return check.chip_c(str(tmp_path))
    assert check.chip_c(str(tmp_path / "none")) is None
    assert zones(cpu_thermal="52000", tj_thermal="53500", cv0_thermal="", PMIC_Die="100000") == 53.5      # a sleeping part and the power chip do not count
    for c, ok, word in ((53.5, True, "54 degrees"), (88.0, None, "nothing on it")):
        monkeypatch.setattr(check, "chip_c", lambda: c)
        monkeypatch.setattr(check, "look_ms", lambda: 20)
        monkeypatch.setattr(demo, "screen_problem", lambda: None)
        monkeypatch.setattr(demo, "found", lambda: [])
        line = [q for q in check.report() if q[1] == "Speed"][0]
        assert line[0] is ok and word in line[2]
    monkeypatch.setattr(check, "chip_c", lambda: 97.0)
    for f in ("namedWindow", "resizeWindow", "setWindowProperty", "imshow", "destroyAllWindows"):
        monkeypatch.setattr(demo.cv2, f, lambda *a: None)
    monkeypatch.setattr(demo.cv2, "waitKey", lambda n: time.sleep(.01) or -1)
    demo.main(["--seconds", ".5"])
    assert capsys.readouterr().out.count("The Jetson is hot: 97 degrees") == 1


def test_the_desk_test_does_not_fill_the_disk(tmp_path, capsys):
    from smart_rover.desk import Folder
    (tmp_path / "old.jpg").write_bytes(b"his")
    f = Folder(str(tmp_path), keep=3)
    for i in range(8):
        f.add(f"{i}.jpg", IMG)
    assert sorted(os.listdir(tmp_path)) == ["5.jpg", "6.jpg", "7.jpg", "newest.jpg", "old.jpg"] and capsys.readouterr().out.count("I keep only") == 1
