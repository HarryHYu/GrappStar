import csv
import os
import time

import cv2
import numpy as np
import pytest

from smart_rover import box as B


def pic(i, w=160, h=120):
    return np.full((h, w, 3), i % 200 + 20, np.uint8)


def run(tmp, seconds=60, fps=10, orders=lambda t: None, press=(), **k):
    said = []
    b = B.Box(str(tmp), said.append, **k)
    for i in range(int(seconds * fps)):
        t = 1000 + i / fps
        b.add(t, pic(i), orders(t - 1000))
        if any(abs(t - 1000 - p) < .01 for p in press):
            b.save(t, "key")
    b.close()
    return b, said


def length(film):
    c, n, first = cv2.VideoCapture(film), 0, None
    while True:
        ok, im = c.read()
        if not ok:
            return n / B.FPS, first
        n, first = n + 1, im.mean() if first is None else first


def test_a_key_keeps_30_seconds_before_and_5_after(tmp_path):
    b, said = run(tmp_path, press=[40])
    s, first = length(b.saved[0])
    assert len(b.saved) == 1 and s == pytest.approx(35, abs=.3) and first == pytest.approx(100 + 20, abs=4)      # begins with the picture of second 10
    rows = list(csv.reader(open(os.path.join(os.path.dirname(b.saved[0]), "notes.csv"))))
    assert [r for r in rows if r[2] == "key"][0][0] == "30.00"
    assert not [f for _, _, fs in os.walk(tmp_path) for f in fs if "not_finished" in f]


def test_saves_when_told_to_go_back(tmp_path):
    b, said = run(tmp_path, orders=lambda t: .2 if t < 40 else 0 if t < 41 else -.2)
    assert len(b.saved) == 1 and "told to go back" in said[0]


@pytest.mark.parametrize("orders", [lambda t: .2, lambda t: None, lambda t: 0, lambda t: -.2 if t > 5 else 0, lambda t: .2 if t < 20 else 0 if t < 25 else -.2,
                                    lambda t: None if t % 2 < 1 else .2, lambda t: .2 if 10 < t < 10.5 else -.2])
def test_other_orders_save_nothing(tmp_path, orders):
    assert run(tmp_path, orders=orders)[0].saved == []


def test_two_reasons_one_film_and_quitting_too_early(tmp_path):
    b, _ = run(tmp_path, seconds=42, press=[40, 41])
    assert len(b.saved) == 1 and length(b.saved[0])[0] == pytest.approx(32, abs=.3)


def test_memory_stays_small_and_a_gap_keeps_the_time(tmp_path):
    b = B.Box(str(tmp_path), lambda s: None)
    for i in range(3000):
        b.add(i / 30, pic(i))
    assert len(b.ring) <= 31 * B.FPS
    b.add(3000 / 30 + 4, pic(1))                                  # the camera was away for 4 s
    b.save(104, "key")
    b.close()
    assert length(b.saved[0])[0] == pytest.approx(30, abs=.3)


def test_full_disk_and_forbidden_folder_say_so(tmp_path, monkeypatch):
    f = tmp_path / "file"
    f.write_text("x")
    b, said = run(f, press=[5])
    assert b.saved == [] and "I can't write" in b.problem
    monkeypatch.setattr(B.shutil, "disk_usage", lambda p: type("U", (), {"free": 1e6}))
    b, said = run(tmp_path / "q", press=[5])
    assert "disk is full" in b.problem


def test_orders_file(tmp_path):
    f = tmp_path / "o.txt"
    o = B.Orders(str(f))
    assert o.read() is None
    for text, v in (("0.2\n", .2), ("-0.2", -.2), ("", None), ("abc", None), ("nan", None)):
        f.write_text(text)
        assert o.read() == v
    f.write_text("0.2")
    os.utime(f, (time.time() - 5,) * 2)
    assert o.read() is None


def test_the_whole_command_without_a_screen(tmp_path):
    film = str(tmp_path / "in.mp4")
    v = cv2.VideoWriter(film, cv2.VideoWriter_fourcc(*"mp4v"), 20, (160, 120))
    for i in range(60):
        v.write(pic(i))
    v.release()
    r, w = os.pipe()
    old = B.sys.stdin
    B.sys.stdin = os.fdopen(r)
    try:
        os.write(w, b"\n")
        assert B.main(["--no-screen", "--camera", film, "--folder", str(tmp_path / "out")]) == 0
    finally:
        os.close(w)
        B.sys.stdin.close()
        B.sys.stdin = old
    assert B.main(["--camera", "no.mp4"]) == 2
