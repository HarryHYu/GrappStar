"""The slip evening: drawn runs, the keys, the table, the sentence."""
import csv
import importlib.util
import os

import pytest

from smart_rover import demo, slip_read
from smart_rover.slip import COLS, LEAD, TAIL, TURNS, Slip

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("slip_sim", os.path.join(HERE, "tools", "slip_sim.py"))
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


@pytest.mark.parametrize("name", list(sim.ROUNDS))
def test_drawn_runs(name):
    _, cam, true, said, slip, turns = sim.one((name, 3, None))
    assert abs(cam - true) < 7 and abs(said - slip) < 12
    assert (turns is None) == (name == "1 free") and (turns is None or .8 < turns < 2.6)


class Still:
    """a camera that sees nothing move"""
    ok, v, why = True, 0.0, ""


def run(s, seconds, v=0.0, undo=None):
    import numpy as np
    s.img, m = np.zeros((72, 128, 3), np.uint8), Still()
    m.v = v
    s.last_t = 0.0
    s.key("again")
    for i in range(1, int(seconds * 10) + 1):
        if undo and i == undo:
            s.key("undo")
        s.word = "MOVING"
        s.after(i / 10, m)


def test_table_stop_by_itself_and_undo(tmp_path):
    s = Slip(folder=str(tmp_path), turn=10, sound=False)
    run(s, LEAD + 4 * TURNS + TAIL + 2)                          # goes on after the end: nothing more is counted
    assert s.state == "hold" and s.say[0] == "RULER FIRST" and "0.0" not in s.say[1]
    s.key("again")
    assert s.state == "wait" and s.say[0] == "CART CAME 0.0 CM"
    s.key("3")
    s.factor = .5
    run(s, LEAD + 4 * TURNS + TAIL + 1, v=.05)
    s.key("again")
    run(s, 10, undo=60)
    q = list(csv.DictReader(open(s.file)))
    assert list(q[0]) == COLS and [x["slip_percent"] for x in q[:2]] == ["100", "-3"] and [x["counts"] for x in q] == ["yes", "yes", "no"] and [x["round"] for x in q] == ["1", "3", "3"]
    assert float(q[0]["first_stuck_turn"]) <= 2.1 and q[1]["first_stuck_turn"] == "" and "3 runs stand in" in s.end()[0]


def test_by_hand_with_books_only(tmp_path):
    """The 15 minutes after the ruler evening: no word about a cart or a stick, and it counts how often STUCK came."""
    s, seen = Slip(folder=str(tmp_path), sound=False).by_hand(), []
    for go in (.30, .30, 9):                                    # m that the hand pushes; the third time it never lets go
        import numpy as np
        s.key("4"), s.key("1")                                   # other rounds do not exist here
        s.img, m, way = np.zeros((72, 128, 3), np.uint8), Still(), 0.0
        s.last_t = 0.0
        seen.append(s.say)
        s.key("again")
        for i in range(1, int((LEAD + 4 * TURNS + TAIL + 1) * 10)):
            m.v = .01875 if s.now >= 0 and way < go else 0.0
            way += m.v / 10
            s.word = "MOVING"
            s.after(i / 10, m)
            seen.append(s.say)
    big = [a for a, _ in seen]
    assert "SLIP 0 %  ROLLS" in big and any(a.endswith("STUCK") for a in big) and "PUSH" in big and "HANDS OFF" in big and s.say[0] == "GOOD: 2 OF 3" and "did not come" in s.say[1]
    assert not [x for x in seen for w in ("cart", "stick", "turn ", "ruler", "round") if w in (x[0] + x[1]).lower()]
    assert [r["round"] for r in s.rows] == ["4"] * 3 and not slip_read.guesses(slip_read.check(s.rows))
    assert 5 < float(s.rows[0]["first_stuck_turn"]) < 6.5
    one, more = slip_read.words(slip_read.check(s.rows))
    assert one == "By hand with the books: the program said STUCK in time in 2 of 3 runs." and any("1 of 3 runs STUCK did not come" in x for x in more)
    assert slip_read.words(slip_read.check(s.rows[:2]))[0].endswith("Not finished: 3 runs are needed.")


def test_by_hand_too_early_is_not_good(tmp_path):
    s = Slip(folder=str(tmp_path), sound=False).by_hand()
    run(s, LEAD + 4 * TURNS + TAIL + 1)                          # the books never move: STUCK at turn 2
    assert s.say[0] == "GOOD: 0 OF 1" and "too early" in s.say[1]
    Still.ok = False
    try:
        run(s, LEAD + 4 * TURNS + TAIL + 1)
    finally:
        Still.ok = True
    assert s.say[0] == "GOOD: 0 OF 2" and "more light" in s.say[1]


def table(*q):
    return [dict(round=str(r), wheel_cm="60", came_cm=str(c), slip_percent=str(s), first_stuck_turn=f, ruler_cm=u, counts="yes") for r, c, s, f, u in q]


def test_the_sentence_and_the_guesses():
    rows = slip_read.check(table((1, 62, -3, "", "60"), (1, 61, -2, "", "60.5"), (1, 64, -7, "", "59"), (2, 0, 100, "2", ""), (2, 0, 100, "2", ""), (2, 1, 98, "2.1", ""), (3, 31, 48, "5", "30"), (3, 32, 47, "5", "30"), (3, 30, 50, "5", "30")))
    one, more = slip_read.words(rows)
    assert one == "The wheel turned and the cart was held: the program said STUCK in 3 of 3 runs. With a free way it said STUCK in 0 of 3, and saw -3 % slip in the middle."
    assert "at most 5.0 cm in 6 runs" in more[1] and "does not say that it saves a rover" in more[-1]
    assert slip_read.guesses(rows) == {"SLIP-free": (-3, 3), "SLIP-held": (3, 3), "SLIP-ruler": (5, 6)}
    assert slip_read.words(rows[:2])[0].startswith("Not finished: 2 of 3") and not slip_read.guesses(rows[:2])
    with pytest.raises(slip_read.Bad):
        slip_read.check([{"a": "1"}])


def test_from_the_command_line(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    assert demo.main(["--read"], show="slip") == 2 and "First the runs" in capsys.readouterr().out
    assert demo.main(["--turn", "0"], show="slip") == 2 and "Measure again" in capsys.readouterr().out
