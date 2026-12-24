"""The camera ruler of the sheet EYE_TEST: drawn pushes, the keys, the table, and the sentence that comes out."""
import csv
import importlib.util
import os

import numpy as np
import pytest

from smart_rover import demo, eye_read
from smart_rover.camera_motion import Motion
from smart_rover.ruler import COLS, Ruler

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ruler_sim", os.path.join(HERE, "tools", "ruler_sim.py"))
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)
IMG = np.full((72, 128, 3), 120, np.uint8)


def push(r, v, s, ok=True, t0=0.0):
    r.last_t = t0
    r.key("again")
    for i in range(1, int(s * 10) + 1):
        r.word, r.img = "MOVING", IMG
        r.after(t0 + i / 10, Motion(v, ok=ok))
    r.key("again")


def test_a_drawn_push_comes_out_right():
    _, cm, saw, word, _ = sim.one(("1 pattern, 5 s", 0))
    assert abs(cm - 30) < 4 and saw > 95 and word == "MOVING"
    _, cm, _, word, _ = sim.one(("5 still, 10 s", 0))
    assert abs(cm) < .5 and word == "STUCK"


def test_sum_table_and_undo(tmp_path):
    r = Ruler(folder=str(tmp_path))
    push(r, .06, 5)
    push(r, .06, 5, ok=False)
    push(r, .06, .3)                                         # too short: no line
    r.key("5")
    push(r, 0, 10)
    r.key("undo")                                            # too late: he has seen the number
    r.last_t = 0.0
    r.key("again")
    for i in range(1, 30):
        r.word, r.img = "MOVING", IMG
        r.after(i / 10, Motion(.05, ok=True))
    r.key("undo")                                            # in time, and the number stays hidden
    assert r.say[0] == "DOES NOT COUNT" and "14" not in r.say[1]
    q = list(csv.DictReader(open(r.file)))
    assert list(q[0]) == COLS and [x["came_cm"] for x in q] == ["30.0", "0.0", "0.0", "14.5"] and [x["saw_percent"] for x in q] == ["100", "0", "100", "100"]
    assert [x["round"] for x in q] == ["1", "1", "5", "5"] and q[2]["true_cm"] == "0" and [x["counts"] for x in q] == ["yes", "yes", "yes", "no"]
    assert "4 pushes stand in" in r.end()[0]


def test_the_number_is_hidden_while_he_pushes_and_a_lost_camera_ends_the_push(tmp_path):
    r = Ruler(folder=str(tmp_path))
    r.last_t = 0.0
    r.key("again")
    r.word, r.img = "MOVING", IMG
    r.after(.1, Motion(.06, ok=True))
    assert r.say[0] == "PUSH" and not any(c.isdigit() for c in r.say[1].replace("line 2", ""))
    r.reset()
    assert r.state == "wait" and r.say[0] == "ONCE MORE" and not r.rows


def test_all_keys_through_the_window(monkeypatch, tmp_path, capsys):
    keys = iter([-1] * 40 + [ord("4"), ord(" ")] + [-1] * 90 + [ord("u"), ord("q")])
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(demo, "screen_problem", lambda: None)
    for f in ("namedWindow", "resizeWindow", "setWindowProperty", "imshow", "destroyAllWindows"):
        monkeypatch.setattr(demo.cv2, f, lambda *a: None)
    monkeypatch.setattr(demo.cv2, "waitKey", lambda n: demo.time.sleep(.02) or next(keys))
    r = np.random.default_rng(0)
    w = demo.cv2.VideoWriter(str(tmp_path / "f.mp4"), demo.cv2.VideoWriter_fourcc(*"mp4v"), 30, (640, 360))
    base = r.integers(0, 255, (360, 640, 3), dtype=np.uint8)
    ten = [np.clip(base.astype(int) + r.integers(-3, 4, base.shape), 0, 255).astype(np.uint8) for _ in range(10)]
    for i in range(1200):                                        # 40 s: on a busy computer 10 s were over before the last key
        w.write(ten[i % 10])
    w.release()
    assert demo.main(["--camera", str(tmp_path / "f.mp4")], show="ruler") == 0
    f = os.listdir(tmp_path / "eye_test")
    q = list(csv.DictReader(open(tmp_path / "eye_test" / f[0])))
    assert len(f) == 1 and q[0]["round"] == "4" and q[0]["counts"] == "no" and "1 pushes stand in" in capsys.readouterr().out


def table(**rounds):
    return [dict(round=k[1:], came_cm=str(c), saw_percent=str(s), word=w, light="100", seconds="5", counts="yes") for k, v in rounds.items() for c, s, w in v]


def test_the_sentence_and_the_guesses():
    M, S = "MOVING", "STUCK"
    rows = eye_read.check(table(r1=[(32, 100, M), (33.5, 100, M), (31, 99, M), (32.5, 100, M), (30, 100, M)], r2=[(32, 100, M)] * 3, r3=[(35.2, 100, S), (33, 100, S), (31, 100, M)], r4=[(0, 0, "CANNOT TELL")] * 3, r5=[(.2, 100, S), (-.4, 100, S)]))
    one, more = eye_read.words(rows)
    assert one == "The ruler said 30 cm, the webcam said 32.0 cm (middle of 5 pushes, 30.0 to 33.5); 4 of 5 were right to 3 cm."
    assert "said STUCK in 2 of 3" in more[1] and "0 of 3" in more[2] and "on 8 real recordings" in more[-1]
    assert eye_read.guesses(rows) == {"EYE-30cm": (32.0, 5), "EYE-spread": (3.5, 5), "EYE-10s": (32.0, 3), "EYE-10s-stuck": (0, 3), "EYE-20s": (33.0, 3), "EYE-20s-stuck": (2, 3), "EYE-dark": (0, 3), "EYE-still": (.4, 2)}
    assert "not finished" in eye_read.words(rows[:3])[0] and not eye_read.guesses(rows[:3]) and not eye_read.guesses(rows[5:])


def test_reading_takes_the_last_day(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    assert eye_read.main([]) == 2
    (tmp_path / "eye_test").mkdir()
    for n, cm in (("eye_2026-12-24_10-00-00", 99), ("eye_2026-12-25_10-00-00", 30), ("eye_2026-12-25_11-00-00", 31)):
        (tmp_path / "eye_test" / (n + ".csv")).write_text("round,came_cm,counts\n" + f"1,{cm},yes\n" * 3)
    assert demo.main(["--read"], show="ruler") == 0 and "30.5 cm (middle of 6 pushes, 30.0 to 31.0)" in capsys.readouterr().out


@pytest.mark.parametrize("bad,word", [([dict(a="1")], "not a table"), (table(r1=[("x", 1, "")]), "no number"), (table(r9=[(1, 1, "")]), "does not exist"), (table(r1=[(900, 1, "")]), "cannot be")])
def test_a_wrong_table_is_one_sentence(bad, word):
    with pytest.raises(eye_read.Bad, match=word):
        eye_read.check(bad)


def test_a_full_disk_or_a_power_cut_costs_no_old_push(tmp_path, monkeypatch):
    """The whole table is written after every push. It was emptied first: a full disk then took all pushes of the evening."""
    from smart_rover import ruler
    p = str(tmp_path / "t.csv")
    ruler.save_table(p, ["a"], [{"a": 1}, {"a": 2}])

    def full(fd):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(ruler.os, "fsync", full)
    with pytest.raises(OSError):
        ruler.save_table(p, ["a"], [{"a": 1}, {"a": 2}, {"a": 3}])
    assert [r["a"] for r in csv.DictReader(open(p))] == ["1", "2"]


def test_a_practice_push_shows_its_number_and_never_counts(tmp_path):
    r = Ruler(folder=str(tmp_path))
    r.last_t = 0.0
    r.key("0")
    assert r.say[0] == "PRACTICE, SPACE"
    r.word, r.img = "MOVING", IMG
    r.key("again")
    for i in range(1, 51):
        r.after(i / 10, Motion(.06, ok=True))
    r.key("again")
    assert r.say[0] == "PRACTICE: 30.0 CM" and [q["counts"] for q in r.rows] == ["no"]
    r.key("1")
    assert "round 1, push 1" in r.say[1] and not eye_read.check(r.rows)


def test_it_says_when_a_round_is_done(tmp_path):
    r = Ruler(folder=str(tmp_path))
    r.last_t, r.word, r.img, said = 0.0, "MOVING", IMG, []
    for _ in range(5):
        r.key("again")
        for i in range(1, 51):
            r.after(i / 10, Motion(.06, ok=True))
        r.last_t = 0.0
        r.key("again")
        said.append(r.say[1])
    assert "Push 1 of 5. Line 1, SPACE" in said[0] and "ROUND 1 IS DONE. Next: key 5" in said[4]


def test_after_ctrl_c_it_goes_on_counting(tmp_path):
    from smart_rover import ruler
    a = Ruler(folder=str(tmp_path))
    a.rows = [dict(round="1", counts="yes"), dict(round="1", counts="no"), dict(round="1", counts="yes"), dict(round="5", counts="yes")]
    a.write()
    b = Ruler(folder=str(tmp_path))
    assert b.earlier == {"1": 2, "5": 1} and "round 1, push 3" in b.say[1] and not b.rows and ruler.pushes_today(str(tmp_path / "no")) == {}
