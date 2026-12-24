import numpy as np
import pytest

from smart_rover import demo
from smart_rover.backout import PretendMotors, Probe
from smart_rover.camera_motion import Motion
from smart_rover.ground_ahead import LIMIT, GroundAhead
from smart_rover.sim import evening
from smart_rover.sim.scene import rover_camera
from smart_rover.sim.slip_clips import Clip


def play(slip, scale=1.0, wrong=1.0, seed=0, ok=True):
    m, r = PretendMotors(), np.random.default_rng(seed)
    p, res, v, rim = Probe(m, scale=scale), None, 0.0, 0.0
    p.start()
    for i in range(140):
        res = p.update(i / 10, Motion(wrong * v * (1 - slip) + r.normal(0, .006), sigma_v=.01, ok=ok)) or res
        v = m.v
        rim += max(0, v) * .1 * slip
        if p.state == "done":
            break
    return res, p, rim


@pytest.mark.parametrize("seed", range(4))
def test_firm_and_soft(seed):
    assert play(0, seed=seed)[0] == play(.08, seed=seed)[0] == "firm"
    for slip in (.35, .6, 1.0):
        res, p, rim = play(slip, seed=seed)
        assert res == "soft" and rim < .045 and p.state == "done" and p.motors.v == 0        # it stops early, it does not dig


def test_a_firm_place_teaches_it_a_wrong_camera_height():
    assert play(0, wrong=.7)[0] == "soft"
    assert play(0, wrong=.7, scale=.7)[0] == "firm" and play(.5, wrong=.7, scale=.7)[0] == "soft"


def test_blind():
    res, p, _ = play(0, ok=False)
    assert res == "blind" and p.motors.v == 0


@pytest.mark.parametrize("push,word", [(1.0, "FIRM"), (.4, "SET ANCHOR"), (0.0, "SET ANCHOR")])
def test_the_show_with_pictures(push, word):
    c, d, y, r, words = Clip(3), demo.ProbeShow(.415, 10), 0.0, np.random.default_rng(2), []
    for i in range(110):
        if d.word == "PUSH":
            y += .004 * push
        out = d.step(c.picture(y, *r.normal(0, .05, 3)), i / 10)
        words.append(d.word)
    assert out.shape == (demo.H, demo.W, 3) and words[0] == "GET READY" and "PUSH" in words and words[-1] == word


def test_ground_ahead():
    cam, a, b = rover_camera(w=640, h=360), Clip(0), Clip(3)              # drawn grass, drawn paving
    g = GroundAhead(cam)
    for i in range(12):
        d = g.update(a.picture(i * .05), .05)
    assert d < LIMIT
    half = a.picture(1.0)
    v = int(cam.world_to_pixel(0, 1.15)[1])
    half[:v] = b.picture(1.0)[:v]                                          # from 1.15 m on another ground
    assert g.update(half, .05) > LIMIT


def test_evening_says_what_the_page_says():
    t = evening.play(again=4)
    k = "evenings of 100 with a rescue"
    for w in ("smooth", "ribbed"):
        assert t[f"{w}, always"][k] < t[f"{w}, person"][k] < t[f"{w}, never"][k]
        assert t[f"{w}, always"]["minutes without rescues"] > t[f"{w}, person"]["minutes without rescues"]
