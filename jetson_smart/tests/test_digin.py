import json
import os

import cv2
import numpy as np
import pytest

from smart_rover import digin
from smart_rover.__main__ import main
from smart_rover.sim import dig_film


def read(turns, n=None, **k):
    tr = dig_film.truth(turns_to_stuck=turns, n_turns=n or .5 + turns + .6)
    t = digin.follow(dig_film.frames(tr, fps=40, **k))
    return digin.curve(t), dig_film.expected(tr[0], tr[3]), t, tr


@pytest.mark.parametrize("turns,k", [(1.0, {}), (.4, dict(shake=3, seed=1)), (1.0, dict(light=.25, warm=1, seed=2)), (.4, dict(direction=-1)),
                                     (1.0, dict(shake=2, light=.35, warm=1, gap=.12, tilt=3, seed=3))])
def test_reads_what_is_in_the_film(turns, k):
    c, true, t, tr = read(turns, **k)
    assert c.stuck == pytest.approx(true, abs=.08)
    assert t.way[-1] == pytest.approx(tr[1][-1], rel=.04) and t.sink[-1] == pytest.approx(tr[2][-1], abs=.8)
    assert (c.unsure > 0) == bool(k.get("gap"))


@pytest.mark.parametrize("k", [dict(slow_start=1.0), dict(slow_start=1.0, start_slip=.25, direction=-1)])
def test_a_slow_start_is_no_slip(k):
    """the motor board of evening D needs a second to full speed, 66 turns a minute, and the wheel may spin a little before it gets going"""
    c, true, t, _ = read(1.0, turns_s=1.1, **k)
    assert c.stuck == pytest.approx(true, abs=.08) and not c.from_start


def test_long_cover_is_told():
    c, _, _, _ = read(.6, gap=.4)
    assert c.unsure > .3


def test_without_green_dots_it_says_so():
    assert "stood still" in read(.4, green=False)[2].notes[0]


def test_never_stuck():
    c = digin.curve(digin.Track(np.arange(0, 2, .01), np.arange(0, 2, .01), np.arange(0, 2, .01) * np.pi * 40 * .95, np.zeros(200)))
    said = []
    assert c.stuck is None and digin.report([c], c, 100, said.append) is None and "never slipped" in said[0]


def test_no_dots():
    grey = [(i / 30, np.full((360, 640, 3), 120, np.uint8)) for i in range(40)]
    with pytest.raises(digin.Bad, match="can't find the dots"):
        digin.follow(grey)
    with pytest.raises(digin.Bad, match="too short"):
        digin.follow(grey[:5])


def made(turns):
    q, way, sink, _ = dig_film.truth(turns_to_stuck=turns, n_turns=.5 + turns + .8)
    return digin.curve(digin.Track(q, q, way, sink))


def test_warning_the_page_says_the_same():
    """the table in DIG_IN.md"""
    def yes(turns, v, who):
        return digin.judge(made(turns), n=40, speeds=(v,))[0][who]["in time"] >= 90
    assert not yes(.45, .1, "program") and yes(.8, .1, "program") and not yes(.8, .2, "program")          # argument is a little more than the turns to stuck
    assert yes(1.6, .2, "program") and not yes(1.6, .4, "program") and yes(2.9, .4, "program")
    assert not yes(.8, .1, "person") and yes(1.5, .1, "person") and yes(2.4, .2, "person") and not yes(2.9, .4, "person")
    q = digin.judge(made(1.3), n=40, speeds=(.2,))[0]["program"]["back"]
    assert abs(q["smooth"] - 80) < 6 and abs(q["ribbed"] - 14) < 6
    assert digin.back_s() == pytest.approx(9, abs=.1)


def test_faster_is_never_better():
    J = digin.judge(made(1.2), n=40)
    n = [q["program"]["in time"] for q in J]
    assert n == sorted(n, reverse=True) and J[0]["seconds"] == pytest.approx(4 * J[2]["seconds"])


def film(path, turns=.6, **k):
    v = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, (dig_film.W, dig_film.H))
    for _, im in dig_film.frames(dig_film.truth(turns_to_stuck=turns, n_turns=1.6), fps=30, **k):
        v.write(im)
    v.release()


def test_the_whole_command(tmp_path, capsys):
    film(tmp_path / "a.mp4")
    film(tmp_path / "b.mp4", turns=.7, seed=4)
    assert main(["digin", "--film", str(tmp_path / "a.mp4"), str(tmp_path / "b.mp4")]) == 0
    out = capsys.readouterr().out
    assert "SECONDS FROM THE FIRST SLIP TO STUCK" in out and "0.4 m/s" in out and "NO" in out
    assert len(json.load(open(tmp_path / "a_digin.json"))["stuck_after_turns"]) == 2
    assert os.path.getsize(tmp_path / "a_digin.png") > 10000 and os.path.getsize(tmp_path / "a_digin.csv") > 500


def test_counts_turns(tmp_path, capsys):
    v = cv2.VideoWriter(str(tmp_path / "c.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (dig_film.W, dig_film.H))
    for _, im in dig_film.frames(dig_film.truth(n_turns=8), fps=30):
        v.write(im)
    v.release()
    assert main(["digin", "--count", "--film", str(tmp_path / "c.mp4")]) == 0
    out = capsys.readouterr().out
    assert abs(float(out.split(": ")[1].split(" turns")[0]) - 8) <= .11 and not os.path.exists(tmp_path / "c_digin.csv")


def test_wrong_files_and_numbers(tmp_path, capsys):
    (tmp_path / "x.mp4").write_text("no film")
    assert main(["digin", "--film", "nothing.mp4"]) == 2 and "I find no film" in capsys.readouterr().out
    assert main(["digin", "--film", str(tmp_path / "x.mp4")]) == 2 and "no film that I can play" in capsys.readouterr().out
    assert main(["digin", "--film", str(tmp_path / "x.mp4"), "--dot", "50"]) == 2 and "--dot" in capsys.readouterr().out
