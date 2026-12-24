"""What a real webcam and a real screen do and a drawn film does not. Found in a dry run of the evening sheet with Python 3.10."""
import os
import re
import subprocess
import sys

import numpy as np
import pytest

from smart_rover import __main__ as entrance
from smart_rover import check, demo
from smart_rover.camera_motion import Motion

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = np.full((90, 160, 3), 90, np.uint8)


@pytest.mark.parametrize("hz", [7, 10, 15, 30, 60])
def test_digging_in_stays_on_the_screen_at_any_camera_speed(monkeypatch, hz):
    """At 30 pictures a second the orange word was gone after one picture: the judges were tried with 10 looks a second."""
    looks, r = [], np.random.default_rng(0)

    class Eye:
        track = None

        def __init__(self, cam):
            pass

        def update(self, img, t):
            looks.append(t)
            return Motion((.12 if t < 8 else 0) + r.normal(0, .004), 0.0, sigma_v=.01, ok=True)
    monkeypatch.setattr(demo, "MotionEye", Eye)
    d, words = demo.Demo(), []
    for i in range(16 * hz):
        assert d.step(IMG, i / hz).shape == (demo.H, demo.W, 3)
        words.append(d.word)
    assert len(looks) <= 16 * 13                                 # a new picture is shown each time, but not judged each time
    assert 1.5 <= words.count("DIGGING IN") / hz <= 5
    assert words[int(7.5 * hz)] == "MOVING" and words[-1] == "STUCK"


def show(monkeypatch, state, keys=()):
    """run the demo without a screen; state: what OpenCV says about the window at each look. Returns how many pictures were shown"""
    shown, keys = [], list(keys)
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    monkeypatch.setattr(demo, "found", lambda: [])
    for n in ("namedWindow", "resizeWindow", "setWindowProperty", "destroyAllWindows"):
        monkeypatch.setattr(demo.cv2, n, lambda *a: None)
    monkeypatch.setattr(demo.cv2, "imshow", lambda *a: shown.append(1))
    monkeypatch.setattr(demo.cv2, "waitKey", lambda _: ord("q") if len(shown) >= 40 else -1)

    def prop(_, p):
        v = state(len(shown))[0 if p == demo.cv2.WND_PROP_FULLSCREEN else 1]
        if v is None:
            raise demo.cv2.error("NULL window")
        return v
    monkeypatch.setattr(demo.cv2, "getWindowProperty", prop)
    assert demo.main([]) == 0
    return len(shown)


@pytest.mark.parametrize("is_open,closed", [((1, 1), (-1, 0)), ((0, 1), (None, None)), ((1, -1), (-1, -1))])      # Qt; one that complains; GTK
def test_closing_the_window_with_the_mouse_ends_it(monkeypatch, is_open, closed):
    assert show(monkeypatch, lambda n: is_open if n < 10 else closed) == 10


@pytest.mark.parametrize("always", [(-1, -1), (float("nan"), float("nan")), (None, None)])
def test_an_opencv_that_knows_nothing_goes_on_until_q(monkeypatch, always):
    assert show(monkeypatch, lambda n: always) == 40
    assert show(monkeypatch, lambda n: (n % 2, 1)) == 40         # full screen on and off is not closing


def test_the_clock_is_set_right_in_the_middle(monkeypatch):
    """no internet: the Jetson begins in the wrong year, and the clock jumps when the WiFi comes"""
    now = iter(range(0, 10 ** 13, 10 ** 10))
    monkeypatch.setattr(demo.time, "time", lambda: next(now))
    assert show(monkeypatch, lambda n: (1, 1)) == 40


def test_ubuntus_own_service_is_not_a_busy_camera(tmp_path):
    for pid, name in ((11, b"/usr/bin/pipewire\0"), (12, b"/usr/bin/pipewire-media-session\0"), (13, b"/usr/bin/wireplumber\0"), (14, b"/usr/bin/cheese\0")):
        (tmp_path / str(pid) / "fd").mkdir(parents=True)
        (tmp_path / str(pid) / "fd" / "5").symlink_to("/dev/video0")
        (tmp_path / str(pid) / "cmdline").write_bytes(name)
    assert demo.users(0, str(tmp_path)) == ["cheese (number 14)"]


def test_the_window_of_step_2_still_has_the_camera(monkeypatch):
    monkeypatch.setattr(demo, "found", lambda: [0])
    monkeypatch.setattr(demo, "users", lambda i: ["python3 grappstar serve (number 77)"])
    word, lines = demo.why_none(None)
    assert word == "CAMERA BUSY" and "Close it" in lines[0] and 'pkill -f "grappstar serve"' in lines[1]


def test_printed_commands_work_from_the_home_folder(monkeypatch, tmp_path):
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    monkeypatch.setattr(check, "try_camera", lambda want: ("", 1280, 720, 30.0, 100.0))
    ready = check.report()[-1]
    text = entrance.HELP + "\n" + ready[2]
    assert ready[0] and "python3 -m smart_rover" not in text
    said = re.findall(r"python3 ~/GrappStar/(\S+)", text)
    assert len(said) >= 7
    for f in set(said):
        p = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), f), "help"], cwd=str(tmp_path), capture_output=True, text=True)
        assert p.returncode == 0 and "demo" in p.stdout


def test_it_says_something_before_the_big_parts_load():
    code = "import sys\nsys.modules['numpy'] = None\nfrom smart_rover.__main__ import main\nsys.exit(main(['demo']))"
    p = subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True)
    first, second = p.stdout.strip().splitlines()
    assert "One moment" in first and "press q" in first and "numpy is missing" in second


def test_the_sheets_name_only_words_that_exist():
    n = 0
    for f in sorted(os.listdir(HERE)):
        if not f.endswith(".md"):
            continue
        for w in re.findall(r"start\.py (\w+)", open(os.path.join(HERE, f), encoding="utf-8").read()):
            n += 1
            assert w + " " in entrance.HELP, (f, w)
    assert n > 8
