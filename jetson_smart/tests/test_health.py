"""start.py health must never say GREEN because a fallback answered; and every weaker way of running says so on screen."""
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
import pytest

SMART = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT = os.path.dirname(SMART)
sys.path.insert(0, os.path.join(SMART, "ground_scanner"))

PEOPLE, START, FINE, LENS = "judge: people and animals", "judge: ground (scan)", "judge: ground (scan --fine)", "lens numbers"


@pytest.fixture(scope="module")
def whole(tmp_path_factory):
    d = tmp_path_factory.mktemp("copy")
    skip = shutil.ignore_patterns("__pycache__", "tests", "results", "pictures", "*.pdf", "*.mp4")
    shutil.copytree(SMART, d / "jetson_smart", ignore=skip)
    shutil.copytree(os.path.join(ROOT, "jetson", "grappstar"), d / "jetson" / "grappstar", ignore=skip)
    shutil.copytree(os.path.join(ROOT, "jetson", "calib"), d / "jetson" / "calib", ignore=skip)
    return d


def health(root, home):
    env = dict(os.environ, HOME=str(home))
    r = subprocess.run([sys.executable, "-B", str(root / "jetson_smart" / "start.py"), "health"], capture_output=True, text=True, timeout=60, env=env)
    lines = {}
    for line in r.stdout.splitlines():
        if line.split(" ")[0] in ("GREEN", "YELLOW", "GREY"):
            lines[line[8:36].strip()] = (line.split(" ")[0], line[37:])
    assert "Traceback" not in r.stdout + r.stderr, r.stdout + r.stderr
    return r.returncode, lines


def test_with_everything_there_the_judges_are_green(whole, tmp_path):
    code, lines = health(whole, tmp_path)
    assert [lines[n][0] for n in (LENS, PEOPLE, START, FINE)] == ["GREEN"] * 4, lines
    assert lines["eye: webcam"][0] in ("GREEN", "GREY")


@pytest.mark.parametrize("file, hit", [
    ("jetson_smart/models/yolox_nano.onnx", PEOPLE),
    ("jetson_smart/ground_scanner/tiny_forest.npz", START),
    ("jetson_smart/ground_scanner/tiny_net.py", START),
    ("jetson_smart/ground_scanner/ground_features.onnx", FINE),
    ("jetson_smart/ground_scanner/ground_net.npz", FINE),
    ("jetson/calib/intrinsics.json", LENS),
])
@pytest.mark.parametrize("how", ["removed", "broken"])
def test_each_model_missing_or_broken_turns_its_line_yellow(whole, tmp_path, file, hit, how):
    path = whole / file
    keep = path.read_bytes()
    try:
        if how == "removed":
            path.unlink()
        else:
            path.write_bytes(b"this is not the file\n")
        code, lines = health(whole, tmp_path)
    finally:
        path.write_bytes(keep)
    assert lines[hit][0] == "YELLOW", lines
    assert code == 1
    others = [n for n in (LENS, PEOPLE, START, FINE) if n != hit]
    if file.endswith("tiny_net.py"):                     # the fine judge borrows numbers from the start judge
        others.remove(FINE)
    assert all(lines[n][0] == "GREEN" for n in others), lines


def test_a_missing_lens_file_is_said_once(monkeypatch, capsys, tmp_path):
    from smart_rover import desk
    monkeypatch.setattr(desk, "LENS", str(tmp_path / "none.json"))
    monkeypatch.setattr(desk, "LENS_NOTE", "")
    desk.camera(0.2, 20, (1280, 720))
    desk.camera(0.2, 20, (1280, 720))
    assert capsys.readouterr().out.count("no lens calibration") == 1
    assert "standard lens" in desk.LENS_NOTE


def test_the_scanner_keeps_the_line_on_the_picture_while_something_weaker_runs(monkeypatch, tmp_path):
    import draw
    import scanner
    from ground import Camera
    said = []
    real = draw.words
    monkeypatch.setattr(draw, "words", lambda pic, text, *a, **k: (said.append(text), real(pic, text, *a, **k))[1])
    bad = tmp_path / "bad.py"
    bad.write_text("def classify(squares):\n    raise RuntimeError('layer not found')\n")
    (tmp_path / "s.json").write_text("rubbish")
    s = scanner.Scanner(Camera.load(str(tmp_path / "s.json")), str(bad))
    frame = np.full((720, 1280, 3), 90, np.uint8)
    for _ in range(3):
        said.clear()
        s(frame.copy())
        line = [t for t in said if "cannot run" in t]
        assert line and "settings not readable" in line[0]


def test_a_recording_that_breaks_says_so(tmp_path, capsys):
    import scanner
    film = scanner.Film(str(tmp_path))

    class Broken:
        def write(self, picture):
            raise OSError("disk full")

        def release(self):
            pass

    film.writer = Broken()
    film.add(np.zeros((720, 1280, 3), np.uint8), 0.0)
    film.close()
    assert "RECORDING BROKE" in film.broken and "RECORDING BROKE" in capsys.readouterr().out


def test_a_result_table_that_cannot_be_read_is_named(tmp_path, capsys):
    from smart_rover import result
    (tmp_path / "NOTE.txt").mkdir()
    assert list(result.tables([str(tmp_path / "NOTE.txt")])) == []
    assert "I cannot read" in capsys.readouterr().out
    result.text(str(tmp_path))


def test_digin_without_a_film_says_what_to_type():
    r = subprocess.run([sys.executable, "-B", os.path.join(SMART, "start.py"), "digin"], capture_output=True, text=True, timeout=30)
    assert r.returncode == 2 and "digin --film" in r.stdout and "usage:" not in r.stdout + r.stderr


def test_no_person_model_no_spot_and_it_says_why(tmp_path):
    from smart_rover.anchor_spot import SpotFinder
    from smart_rover.desk import camera
    from smart_rover.seeing import Watcher
    s = SpotFinder(camera(0.4, 20, (1280, 720)), watcher=Watcher(str(tmp_path / "none.onnx"))).suggest(np.full((720, 1280, 3), 90, np.uint8))
    assert s.spot is None and any("model that looks for people is missing" in r for r in s.refused)


def test_the_box_without_orders_says_that_it_cannot_save_by_itself(monkeypatch):
    from smart_rover import box, demo
    said = []
    monkeypatch.setattr(demo, "words", lambda pic, text, *a, **k: said.append(text))
    box.screen(np.zeros((720, 1280, 3), np.uint8), box.Box(tell=lambda s: None), None, True, 0.0, False)
    assert any("orders: none, I can't save by myself" in t for t in said)


def test_a_demo_film_that_cannot_be_written_is_said(monkeypatch, capsys, tmp_path):
    from smart_rover import demo
    shown = []
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    monkeypatch.setattr(demo, "found", lambda: [])
    for n in ("namedWindow", "resizeWindow", "setWindowProperty", "destroyAllWindows"):
        monkeypatch.setattr(demo.cv2, n, lambda *a: None)
    monkeypatch.setattr(demo.cv2, "imshow", lambda *a: shown.append(1))
    monkeypatch.setattr(demo.cv2, "waitKey", lambda _: ord("q") if len(shown) >= 5 else -1)
    monkeypatch.setattr(demo.cv2, "getWindowProperty", lambda *a: 1.0)
    assert demo.main(["--save", str(tmp_path / "no_such_folder" / "x.mp4")]) == 0
    assert "I can't write the film" in capsys.readouterr().out
