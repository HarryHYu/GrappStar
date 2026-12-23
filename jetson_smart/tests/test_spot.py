import os

import cv2
import numpy as np
import pytest

from smart_rover.anchor_spot import GRASS, SOIL, STONE, SpotFinder, ground_kind
from smart_rover.ground_shape import Shape, measure
from smart_rover.seeing import Look, Seen, Watcher
from smart_rover.sim.scene import Scene, rover_camera

CAM = rover_camera()


class Nobody:
    def look(self, img):
        return Look(True)


def drive(scene, n=9):
    r = np.random.default_rng(1)
    return [scene.view(CAM, 0, -.55 + .55 * k / (n - 1), pitch_add=r.normal(0, .15), seed=k) for k in range(n)]


@pytest.fixture(scope="module")
def lawn():
    p = drive(Scene(11, "grass", stones=0))
    return p, measure(CAM, p)


@pytest.fixture(scope="module")
def hill():
    p = drive(Scene(12, "soil", 10, 0, slope_from=1.3, stones=0))
    return p, measure(CAM, p)


def test_flat_lawn_gives_a_suggestion_for_a_person(lawn):
    s = SpotFinder(CAM, watcher=Nobody()).suggest(lawn[0][-1], lawn[1], 0, 0)
    assert s.spot and s.ground == "grass" and s.slope_deg < 4 and 1.4 < s.range_m < 5.2
    assert s.confirm_by_person is True and "a person decides" in s.text
    with pytest.raises(AttributeError):
        s.confirm_by_person = False


def test_slope_is_measured(lawn, hill):
    assert abs(lawn[1].slope(0, 2.5)[0]) < 1.5
    assert hill[1].slope(0, 2.5)[0] == pytest.approx(10, abs=2)
    s = SpotFinder(CAM, watcher=Nobody()).suggest(hill[0][-1], hill[1], 0, 0, soil_checked=True)
    assert s.spot is None or s.spot[1] < 1.6


def test_not_sure_means_no(lawn):
    f, img = SpotFinder(CAM, watcher=Nobody()), lawn[0][-1]
    assert "slope" in f.suggest(img).text                                    # nobody measured the slope
    assert f.suggest(img, lawn[1]).spot is None                              # nobody knows how the rover stands
    assert f.suggest(img, lawn[1], 9.0, 0).spot is None                      # the rover itself stands on a hill
    assert f.suggest(img, slope_by_hand_deg=9).spot is None
    assert f.suggest(img, slope_by_hand_deg=2).spot is not None
    assert not measure(CAM, [img] * 5).ok                                    # it did not drive


def test_bare_soil_needs_a_stick():
    img = Scene(3, "soil", stones=0).view(CAM)
    f = SpotFinder(CAM, watcher=Nobody())
    a = f.suggest(img, slope_by_hand_deg=0)
    assert a.spot is None and "stick" in a.text
    assert f.suggest(img, slope_by_hand_deg=0, soil_checked=True).spot


def test_paving_is_refused():
    for checked in (False, True):
        assert SpotFinder(CAM, watcher=Nobody()).suggest(Scene(4, "paving", stones=0).view(CAM), slope_by_hand_deg=0, soil_checked=checked).spot is None


def test_stones_are_avoided():
    n = bad = 0
    for seed in range(20, 26):
        s = Scene(seed, "grass", stones=10, roots=0)
        q = SpotFinder(CAM, watcher=Nobody()).suggest(s.view(CAM), slope_by_hand_deg=0)
        if q.spot:
            n, bad = n + 1, bad + (s.truth(*q.spot, .2, .32)["obstacles"] > 12)
    assert n >= 3 and bad == 0


@pytest.mark.parametrize("name,kind", [("person", "alive"), ("dog", "alive"), ("car", "car")])
def test_anybody_in_the_picture_means_no(lawn, name, kind):
    look = Look(True, "", [Seen(name, .16, (600, 200, 700, 500), kind)])
    s = SpotFinder(CAM, watcher=Nobody()).suggest(lawn[0][-1], lawn[1], 0, 0, look=look)
    assert s.spot is None and name in s.text


def test_no_eyes_means_no(lawn, tmp_path):
    img = lawn[0][-1]
    s = SpotFinder(CAM, watcher=Watcher(str(tmp_path / "missing.onnx"))).suggest(img, lawn[1], 0, 0)
    assert s.spot is None and "missing" in s.text
    wrong = tmp_path / "wrong.onnx"
    wrong.write_bytes(b"something else")
    assert not Watcher(str(wrong)).look(img).ok
    w = Watcher()
    assert w.net is not None
    assert not w.look((img * .05).astype(np.uint8)).ok                       # dark
    assert not w.look(cv2.GaussianBlur(img, (0, 0), 25)).ok                  # covered with dirt
    assert not w.look(None).ok


def test_a_bottle_blocks_its_place(lawn):
    u, v = CAM.world_to_pixel(-.19, 1.6)
    look = Look(True, "", [Seen("bottle", .5, (u - 25, v - 130, u + 25, v), "thing")])
    s = SpotFinder(CAM, watcher=Nobody()).suggest(lawn[0][-1], slope_by_hand_deg=0, look=look)
    assert s.spot is None or abs(s.spot[0] + .19) > .4 or s.spot[1] > 2.8


def test_a_small_weak_animal_is_a_thing_but_a_real_one_is_not(lawn):
    f, img = SpotFinder(CAM, watcher=Nobody()), lawn[0][-1]
    u, v = CAM.world_to_pixel(.8, 3.0)
    small = Look(True, "", [Seen("sheep", .3, (u - 12, v - 22, u + 12, v), "alive")])
    assert f.suggest(img, slope_by_hand_deg=0, look=small).spot
    sure = Look(True, "", [Seen("cat", .7, (u - 12, v - 22, u + 12, v), "alive")])
    assert f.suggest(img, slope_by_hand_deg=0, look=sure).spot is None
    cut = Look(True, "", [Seen("person", .2, (0, 300, 20, 330), "alive")])   # cut off by the edge: could be big
    assert f.suggest(img, slope_by_hand_deg=0, look=cut).spot is None


def test_colours():
    for bgr, k in (((50, 140, 70), GRASS), ((50, 75, 110), SOIL), ((130, 130, 130), STONE)):
        assert (ground_kind(np.full((40, 40, 3), bgr, np.uint8)) == k).all()


def test_nothing_here_can_throw():
    """no serial port, no network, no launcher client and no launcher command anywhere in the package"""
    root = os.path.join(os.path.dirname(__file__), "..", "smart_rover")
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".py"):
                t = open(os.path.join(d, f)).read()
                for w in ("import serial", "grappstar.comms", "BaseClient", "import socket", "urllib", "requests", "subprocess", ".fire(", ".arm(", ".cock(", ".tow("):
                    assert w not in t, f"{f}: {w}"


def test_shape_says_when_it_does_not_know():
    assert Shape(False, "x").slope(0, 3) is None
