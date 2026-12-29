"""python3 -m pytest test_scanner.py     (needs numpy and OpenCV only; no camera, no Blender)"""
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scanner                                                        # noqa: E402
from ground import CELL, COLS, ROWS, Camera                           # noqa: E402
from judge import GRASS, SOFT, STONE, UNKNOWN, Steady, best_spot, judge, load_network  # noqa: E402

W, H = 1280, 720
EARTH, LEAF, ROCK = (45, 75, 130), (30, 130, 45), (170, 170, 170)    # BGR


def plain(colour, noise=6, seed=0):
    r = np.random.default_rng(seed)
    pic = np.full((H, W, 3), colour, np.int16) + r.integers(-noise, noise + 1, (H, W, 1))
    return np.clip(pic, 0, 255).astype(np.uint8)


def put(pic, cam, row, col, colour, part=0.7):
    """paint a patch lying on the ground, in the middle of one square"""
    x, z = cam.cell_centre(row, col, W, H)
    d = CELL * part / 2
    pts = [cam.project(x + a, z + b, W, H) for a, b in ((-d, -d), (d, -d), (d, d), (-d, d))]
    cv2.fillConvexPoly(pic, np.array(pts, np.int32), colour)


def look(pic, cam):
    view, inside = cam.top_view(pic)
    return judge(view, inside, [cam.pixels_per_cell(r, W, H) for r in range(ROWS)])


def seen_values(labels):
    return set(labels[labels != UNKNOWN].tolist())


def test_nearer_ground_is_lower_in_the_picture_and_horizon_is_above():
    cam = Camera(0.5, 25)
    near, far = cam.project(0, 0.6, W, H), cam.project(0, 3.0, W, H)
    assert near[1] > far[1] > cam.horizon(W, H)
    assert abs(cam.project(0, 1000, W, H)[1] - cam.horizon(W, H)) < 1
    assert cam.project(0.3, 1, W, H)[0] > W / 2                       # right stays right


def test_the_view_from_above_finds_a_patch_in_its_square():
    cam = Camera(0.6, 30)
    pic = plain(EARTH, 0)
    put(pic, cam, 3, 7, (255, 255, 255))
    view, _ = cam.top_view(pic)
    assert view[int(3.5 * 32), int(7.5 * 32)].min() > 240
    assert view[int(3.5 * 32), int(5.5 * 32)].max() < 160


def test_earth_is_soft_and_never_anything_else():
    labels = look(plain(EARTH), Camera())
    assert seen_values(labels) == {SOFT}
    assert (labels == SOFT).sum() > 30


def test_grass_stone_and_their_places():
    cam = Camera(0.6, 30)
    pic = plain(EARTH)
    put(pic, cam, 3, 3, LEAF, 0.9)
    put(pic, cam, 3, 6, ROCK, 0.6)
    labels = look(pic, cam)
    assert labels[3, 3] == GRASS
    assert labels[3, 6] == STONE
    assert labels[3, 1] == SOFT


@pytest.mark.parametrize("colour", [(12, 12, 14), (255, 255, 255), (150, 150, 150), (200, 120, 40)])
def test_dark_white_grey_floor_and_blue_are_never_called_soft(colour):
    assert SOFT not in seen_values(look(plain(colour, 2), Camera()))


def test_squares_outside_the_picture_are_unknown():
    labels = look(plain(EARTH), Camera(0.5, 25, near=0.05))
    assert (labels[0] == UNKNOWN).all()


def test_best_spot_needs_room_around_it():
    cam = Camera()
    labels = np.full((ROWS, COLS), SOFT, np.uint8)
    r, c = best_spot(labels, cam, W, H)
    assert 1 <= r <= ROWS - 2 and 1 <= c <= COLS - 2
    labels[r, c + 1] = STONE
    assert best_spot(labels, cam, W, H) != (r, c)
    assert best_spot(np.full((ROWS, COLS), UNKNOWN, np.uint8), cam, W, H) is None
    assert best_spot(np.full((ROWS, COLS), GRASS, np.uint8), cam, W, H) is None


def test_one_wrong_look_does_not_flicker():
    steady = Steady()
    soft, stone = np.full((ROWS, COLS), SOFT, np.uint8), np.full((ROWS, COLS), STONE, np.uint8)
    for _ in range(4):
        steady(soft)
    assert (steady(stone) == SOFT).all()
    steady(stone)
    assert (steady(stone) == STONE).all()


def test_the_two_setting_keys_and_the_file(tmp_path):
    cam = Camera(0.5, 25)
    assert scanner.key(ord("h"), cam) and cam.height == 0.55
    assert scanner.key(ord("T"), cam) and cam.tilt == 23
    assert not scanner.key(ord("x"), cam)
    path = str(tmp_path / "s.json")
    cam.save(path)
    again = Camera.load(path)
    assert (again.height, again.tilt) == (0.55, 23)
    with open(path, "w") as f:
        f.write("rubbish")
    assert Camera.load(path).height == 0.50


def test_a_photo_and_a_film_go_through(tmp_path):
    photo, film, out = str(tmp_path / "g.png"), str(tmp_path / "g.avi"), str(tmp_path / "o.mp4")
    cv2.imwrite(photo, plain(EARTH))
    settings = ["--settings", str(tmp_path / "s.json")]
    assert scanner.main(["--video", photo, "--save", str(tmp_path / "o.png")] + settings) == 0
    assert cv2.imread(str(tmp_path / "o.png")).shape == (H, W, 3)
    w = cv2.VideoWriter(film, cv2.VideoWriter_fourcc(*"MJPG"), 10, (W, H))
    for i in range(6):
        w.write(plain(EARTH, seed=i))
    w.release()
    assert scanner.main(["--video", film, "--save", out] + settings) == 0
    cap = cv2.VideoCapture(out)
    assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) == 6


def test_the_recorded_film_is_1080p_and_keeps_real_time(tmp_path):
    film = scanner.Film(str(tmp_path))
    for i in range(10):                                               # 10 pictures, one every 0.1 s
        film.add(plain(EARTH), i * 0.1)
    film.close()
    cap = cv2.VideoCapture(film.path)
    assert (cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) == (1920, 1080)
    assert abs(cap.get(cv2.CAP_PROP_FRAME_COUNT) / scanner.FILM_FPS - 0.9) <= 0.1


def test_a_network_file_can_take_over(tmp_path):
    path = tmp_path / "net.py"
    path.write_text("def classify(squares):\n    return [3 for s in squares]\n")
    cam = Camera()
    view, inside = cam.top_view(plain(EARTH))
    got = load_network(str(path))(view, inside, [cam.pixels_per_cell(r, W, H) for r in range(ROWS)])
    assert seen_values(got) == {STONE}
    path.write_text("x = 1\n")
    with pytest.raises(ValueError):
        load_network(str(path))


def test_no_camera_says_what_to_do(monkeypatch, tmp_path):
    monkeypatch.setattr(scanner, "open_camera", lambda *a, **k: None)
    with pytest.raises(SystemExit) as e:
        scanner.main(["--settings", str(tmp_path / "s.json")])
    assert "ls /dev/video*" in str(e.value)


def test_it_cannot_move_or_send_anything():
    here = os.path.dirname(os.path.abspath(__file__))
    for name in ("scanner.py", "ground.py", "judge.py", "draw.py"):
        with open(os.path.join(here, name)) as f:
            src = f.read()
        for word in ("import serial", "import socket", "urllib", "requests", "grappstar", "subprocess"):
            assert word not in src, (name, word)


class FakeWatcher:
    def __init__(self, ok=True, boxes=(), name="person", score=0.6):
        self.ok, self.boxes, self.net, self.name, self.score = ok, boxes, 1, name, score

    def look(self, img):
        from types import SimpleNamespace as N
        return N(ok=self.ok, why="too dark or covered: x", alive=lambda: [N(box=b, name=self.name, score=self.score) for b in self.boxes])


def test_a_person_takes_the_circle_away_and_greys_the_squares_behind():
    pic = plain(EARTH)
    free = scanner.Scanner(Camera(), people=scanner.People(False, FakeWatcher()))
    free(pic.copy())
    assert free.spot is not None
    one = scanner.Scanner(Camera(), people=scanner.People(False, FakeWatcher(boxes=[(0, 0, W / 2, H)])))
    one(pic.copy())
    assert one.spot is None
    assert (one.labels[:, 0:3][free.labels[:, 0:3] == SOFT] == UNKNOWN).any() and (one.labels[:, 6:] == SOFT).any()


def test_no_eyes_for_people_no_circle():
    s = scanner.Scanner(Camera(), people=scanner.People(False, FakeWatcher(ok=False)))
    s(plain(EARTH))
    assert s.spot is None


def test_the_project_start_command_knows_scan(tmp_path):
    photo, out = str(tmp_path / "g.png"), str(tmp_path / "o.png")
    cv2.imwrite(photo, plain(EARTH))
    start = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "start.py")
    import subprocess
    r = subprocess.run([sys.executable, "-B", start, "scan", "--video", photo, "--save", out, "--settings", str(tmp_path / "s.json")], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert os.path.exists(out)


def test_dim_and_blurred_pictures_do_not_hide_stones_as_soft():
    cam = Camera(0.6, 30)
    pic = plain(EARTH, 10)
    put(pic, cam, 3, 6, (25, 45, 75), 0.6)                            # a dark brown stone
    for light in (1.0, 0.7, 0.45):
        assert look((pic * light).astype(np.uint8), cam)[3, 6] != SOFT, light
    assert SOFT not in seen_values(look(cv2.GaussianBlur(pic, (0, 0), 5), cam))


def test_wild_numbers_are_pulled_back(tmp_path):
    cam = Camera.load(str(tmp_path / "none.json"), height=-1.0, tilt=float("nan"), hfov=0.0)
    assert (cam.height, cam.tilt, cam.hfov) == (0.10, 25.0, 30.0)


def test_one_lost_picture_does_not_end_it():
    good = plain(EARTH)

    class Cap:
        answers = [(False, None), (True, good)]

        def read(self):
            return self.answers.pop(0)

        def release(self):
            pass

    s = scanner.Source.__new__(scanner.Source)
    s.cap, s.still, s.live, s.number = Cap(), None, True, 0
    assert s.read() is not None


def test_a_stone_that_looks_like_a_bird_does_not_hide_the_circle():
    s = scanner.Scanner(Camera(), people=scanner.People(False, FakeWatcher(boxes=[(0, 0, W, H)], name="bird", score=0.7)))
    s(plain(EARTH))
    assert s.spot is not None


def test_the_second_judge_runs_and_sees_finer_squares():
    from judge import NAMES
    net = load_network(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ground_net.py"))
    assert net.px == 64
    s = scanner.Scanner(Camera(), os.path.join(os.path.dirname(os.path.abspath(__file__)), "ground_net.py"))
    s(plain(EARTH))
    assert set(s.labels.ravel().tolist()) <= set(NAMES)


def test_a_judge_that_cannot_run_falls_back_and_says_so(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text("def classify(squares):\n    raise RuntimeError('layer not found')\n")
    s = scanner.Scanner(Camera(), str(bad))
    assert "cannot run" in s.warning and "start judge" in s.warning
    s(plain(EARTH))
    assert s.labels is not None


def test_no_judge_needs_cv2_ml(monkeypatch):
    monkeypatch.delattr(cv2, "ml", raising=False)
    assert scanner.get_judge(scanner.NET)[2] == ""
