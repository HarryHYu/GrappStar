"""start.py result: everything of the webcam evening on one screen, for one photo."""
from smart_rover import result

EYE = "day,clock,push,round,true_cm,came_cm,seconds,saw_percent,word,light,counts\n"
SLIP = "day,clock,run,round,turns,wheel_cm,came_cm,slip_percent,first_stuck_turn,saw_percent,counts,hand\n"


def evening(d):
    d = d / "eye_test"
    d.mkdir()
    (d / "eye_2026-12-26_18-00-00.csv").write_text(EYE + "2026-12-26,18:00:01,1,0,30,24.0,5,100,MOVING,120,no\n" + "".join(f"2026-12-26,18:0{i}:00,{i + 2},1,30,{c},5.0,{w},MOVING,120,yes\n" for i, (c, w) in enumerate([(31, 100), (29.5, 100), (33, 71), (30, 100), (32, 100)])))
    (d / "eye_2026-12-26_18-20-00.csv").write_text(EYE + "2026-12-26,18:20:01,1,5,0,0.1,10,100,STUCK,120,yes\n2026-12-26,18:21:01,2,5,0,0.2,10,100,STUCK,120,yes\n")
    (d / "eye_2026-12-25_18-20-00.csv").write_text(EYE + "2026-12-25,18:20:01,1,1,30,77,5,100,MOVING,120,yes\n")
    (d / "slip_2026-12-26_19-00-00.csv").write_text(SLIP + "".join(f"2026-12-26,19:0{i}:00,{i + 1},4,8,60,{c},50,{t},{w},yes,yes\n" for i, (c, t, w) in enumerate([(30.2, 5.4, 100), (31, 2.0, 100), (3, 5.2, 40)])))
    return d


def test_one_screen_for_one_photo(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    assert result.main() == 2 and "First: start.py ruler" in capsys.readouterr().out
    d = evening(tmp_path)
    (d / "NOTE.txt").write_text("18:05 push 3 was bumped\n")
    before = {f.name: f.read_bytes() for f in d.iterdir()}
    assert result.main() == 0
    o = capsys.readouterr().out
    assert "webcam said 31.0 cm (middle of 5 pushes" in o and "31  29.5  33 (saw 71 %)  30  32" in o and "all of practice: 24.0 (does not count)" in o and "77" not in o
    assert "STUCK in time in 1 of 3 runs" in o and "came while the hand still pushed" in o and "more light" in o and "push 3 was bumped" in o
    assert len(o.splitlines()) <= 40 and max(map(len, o.splitlines())) <= 230
    assert str(tmp_path) not in o and "photo" in o and (d / "RESULT_2026-12-26.txt").read_text().strip() in o
    assert {k: (d / k).read_bytes() for k in before} == before


def test_only_one_half_or_a_broken_table(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    d = evening(tmp_path)
    (d / "slip_2026-12-26_19-00-00.csv").write_text("nonsense")
    assert result.main() == 0 and "This is not a table" in capsys.readouterr().out
    (d / "slip_2026-12-26_19-00-00.csv").unlink()
    assert result.main() == 0 and "nothing yet" in capsys.readouterr().out
