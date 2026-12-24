import cv2
import numpy as np
import pytest

from smart_rover import demo
from smart_rover.desk import camera
from smart_rover.sim.scene import Scene


def blanket():
    s, r = Scene(3, "grass", stones=0, bumps_m=0), np.random.default_rng(1)
    s.img = np.full((s.H, s.W, 3), (90, 60, 140), np.uint8)
    for _ in range(26000):
        cv2.circle(s.img, (int(r.integers(s.W)), int(r.integers(s.H))), int(r.integers(1, 4)), tuple(int(v) for v in r.integers(30, 240, 3)), -1)
    s.z[:] = 0
    c = camera(.20, 20, (640, 360))
    c.dist = None
    return s, c


def test_push_stop_cover():
    s, c = blanket()
    d, r, y, words, img = demo.Demo(), np.random.default_rng(0), 0.0, [], None
    for i in range(130):
        t = i / 10
        push = 2 <= t < 5
        y += .012 * push
        if push or img is None:
            img = s.view(c, 0, y, noise=0).astype(np.int16)
        f = np.clip(img + r.normal(0, 2, img.shape), 0, 255).astype(np.uint8)
        out = d.step(f if t < 10 else f // 25, t)
        words.append(d.word)
        assert out.shape == (demo.H, demo.W, 3)
    assert words[0] == "LOOK"
    assert words[49] == "MOVING" and "MOVING" not in words[:15]
    assert words[95] == "STUCK"
    assert "DIGGING IN" in words[50:95]                  # the earlier warning, on the way from MOVING to STUCK
    assert words[-1] == "CANNOT TELL" and "dark" in d.why


def test_camera_numbers(monkeypatch):
    img = np.full((360, 640, 3), 90, np.uint8)

    class Cap:
        def read(self):
            return True, img

        def release(self):
            pass
    monkeypatch.setattr(demo, "found", lambda: [0, 1, 2])
    monkeypatch.setattr(demo, "open_one", lambda i: (Cap(), img) if i == 2 else (None, None))      # 0 and 1 are there but give no picture
    for want, note in ((None, ""), ("2", ""), ("7", "camera 7 is not there, using 2")):
        s = demo.Source.__new__(demo.Source)
        s.want, s.note = want, ""
        assert s._open()[0] is not None and s.note == note


def test_no_camera(monkeypatch):
    monkeypatch.setattr(demo, "found", lambda: [])
    assert demo.open_one(7) == (None, None) and demo.open_one("/dev/nothing") == (None, None)
    assert demo.message("NO CAMERA", ["a"]).shape == (demo.H, demo.W, 3)


def test_no_monitor(monkeypatch, capsys):
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    assert demo.main([]) == 2 and "monitor" in capsys.readouterr().out


@pytest.mark.parametrize("text", ["STUCK", "a very long line " * 12])
def test_words_stay_in_the_picture(text):
    a = np.zeros((200, 1280, 3), np.uint8)
    demo.words(a, text, 30, 150, 100)
    assert a.any() and not a[:, -20:].any()
