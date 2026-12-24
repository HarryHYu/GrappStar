import csv
import os
import stat
import time

import numpy as np
import pytest

from smart_rover import demo, watch
from smart_rover.sim import screws
from smart_rover.sim.slip_clips import Clip


def walk(folder, presses=(), n=60, blind=(), film=""):
    c, d, r = Clip(3), watch.Watch(.415, 10, film=film, folder=str(folder), tell=lambda s: None), np.random.default_rng(1)
    for i in range(n):
        img = c.picture(.02 * i, *r.normal(0, .05, 3))
        out = d.step(np.zeros_like(img) if i in blind else img, (0 if film else 1e9) + i / 10)
        for at, k in presses:
            if at == i:
                d.key(k)
    return d, out


def test_the_way_and_the_notes(tmp_path):
    d, out = walk(tmp_path, [(30, "again"), (40, "stop"), (50, "2")])
    assert out.shape == (demo.H, demo.W, 3)
    assert d.way == pytest.approx(1.18, abs=.15) and d.since == pytest.approx(.58, abs=.12)      # 0.2 m/s; new count from the press
    assert "--read" in d.end()[1]
    rows = list(csv.reader(open(d.log.path)))
    assert [r[1] for r in rows[1:]] == ["start", "here", "stuck", "patch", "end"]
    assert float(rows[2][0]) == pytest.approx(3.0, abs=.01) and rows[4][4] == "2"


def test_blind_counts_by_the_clock_and_a_lost_camera_keeps_the_way(tmp_path):
    d, _ = walk(tmp_path, blind=range(20, 60))
    assert not d.seen and d.way == pytest.approx(1.18, abs=.15)
    way = d.way
    d.reset()
    assert d.way == way and len(d.log.rows) == 1


def test_never_writes_over_and_leaves_no_empty_file(tmp_path):
    a, b = watch.Log(str(tmp_path)), watch.Log(str(tmp_path))
    assert a.path != b.path
    d = watch.Watch(folder=str(tmp_path / "x"))
    d.key("again")                                                   # no picture yet: nothing happens
    assert d.end() == [] and not os.listdir(tmp_path / "x")


def test_folder_not_writable(tmp_path):
    (tmp_path / "file").write_text("")
    d, _ = walk(tmp_path / "file", [(5, "again")], n=10)
    lines = d.end()
    assert "can't write" in lines[0] and any(",here," in s for s in lines)


def test_judge():
    p = [(100, "1"), (200, "1"), (300, "2"), (400, "3")]
    r, extra = watch.judge([90, 199, 303, 350], p)                   # 10 s before; 1 s before; 3 s after; nothing near
    assert [v for _, _, v in r] == ["in time", "too late", "too late", "not seen"] and extra == 1
    assert watch.judge([80, 90], [(100, "1")]) == ([("1", 10, "in time")], 1)
    assert watch.window(.2) == pytest.approx((2, 15))
    every = list(range(0, 500, 10))                                  # who presses all the time hits much by luck, and the program says so
    assert watch.by_luck(every, p, 500) > 3.8 and watch.by_luck([90], p, 500) < .2


def test_read_joins_two_runs_of_one_film(tmp_path):
    a, _ = walk(tmp_path, [(10, "again")], film="garden.mp4")
    b, _ = walk(tmp_path, [(50, "1")], film="garden.mp4")
    a.end(), b.end()
    said = []
    assert watch.read([a.log.path, b.log.path], tell=said.append) == 0
    text = "\n".join(said)
    assert "6.5 s before" in text and "All: 1 of 1 in time" in text and "no patch came: 0" in text
    assert watch.read([a.log.path], tell=said.append) == 2 and "No patch is marked" in said[-1]
    (tmp_path / "x.csv").write_text("hello")
    assert watch.read([str(tmp_path / "x.csv")], tell=said.append) == 2 and "no file with notes" in said[-1]
    assert demo.main(["--read", a.log.path, b.log.path], show="watch") == 0


@pytest.mark.parametrize("body,plays", [("sleep 9", True), ("exit 1", False)])
def test_ticker(tmp_path, monkeypatch, body, plays):
    f = tmp_path / "aplay"
    f.write_text("#!/bin/sh\nexec " * (body != "exit 1") + "#!/bin/sh\n" * (body == "exit 1") + body + "\n")
    f.chmod(f.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    t = watch.Ticker(.2, minutes=1)
    assert os.path.getsize(t.file) > 60 * 16000
    time.sleep(.4)
    assert t.playing() is plays
    t.stop()
    assert not t.playing() and not os.path.exists(t.file)


def test_no_player(monkeypatch):
    monkeypatch.setenv("PATH", "")
    t = watch.Ticker()
    assert not t.playing()
    t.stop()


def test_screws_say_what_the_page_says():
    t = screws.play(again=4, width=52)
    k = "evenings of 100 with a rescue"
    for w in ("smooth", "ribbed"):
        q = {n: t[f"{w}, {n}"] for n, _ in screws.WAYS}
        assert q["hand"][k] < .5 * q["leave"][k] and q["leave"][k] < q["never"][k]              # a person screws them in, not the rover
        assert q["line"]["minutes lost"] < q["leave"]["minutes lost"] < q["moved"]["minutes lost"]
        assert q["hand"]["enough for 95 of 100 evenings"] == 5
    wet = screws.play(g=screws.G(good=.94, good_hand=.98), again=4, width=52)
    assert abs(wet["smooth, leave"][k] - wet["smooth, hand"][k]) <= 3
