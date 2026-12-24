"""The half sheet LOST_COMPUTER.pdf: does the habit save what it says? Played with invented files.   python3 -m pytest -q docs/build/test_lost_computer.py"""
import os
import shutil
import subprocess

import pytest

import lost_computer as L

H = os.path.dirname(os.path.abspath(__file__))


def films(x): return sum(n.startswith("film ") for n in x)


def test_the_papers_alone_lose_much_and_the_habit_nearly_nothing():
    lost = {(k, h): L.play(k, h)[0] for k in L.CASES for h in (False, True)}
    assert films(lost["mac", False]) == 45 and "Diamond film" in lost["mac", False] and lost["mac", True] == []
    assert films(lost["garden", False]) == 18 and films(lost["phone", False]) == films(lost["phone", True]) == films(lost["garden", True]) == 9
    assert not any(n.startswith(("form", "numbers")) for v in lost.values() for n in v)                                   # what was written on paper is never lost
    for k in ("chat", "net"): assert {"Diamond text", "where to hand in, account"} == set(lost[k, False]) and lost[k, True] == []


def test_without_the_chat_and_the_net_everything_for_the_hand_in_is_there():
    for k in ("chat", "net", "mac"):
        at = L.play(k, True)[1]; assert "adult phone" in at["Diamond film"] and "paper" in at["Diamond text"] and "paper" in at["where to hand in, account"], (k, at)


def test_the_sheet():
    import datetime
    assert all(datetime.date.fromisoformat(d).weekday() == 6 for d in L.SUNDAYS)
    if not shutil.which("pdftotext"): pytest.skip("needs poppler-utils")
    f = H + "/LOST_COMPUTER.pdf"; i = subprocess.run(["pdfinfo", f], capture_output=True, text=True).stdout; assert "Pages:           1" in i and "595.276 x 419.528" in i                      # half a sheet
    t = " ".join(subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True).stdout.split()); assert "27 December, 3 and 10 January" in t and "after round 3 the helper's phone films" in t and "for 000" in t and "@" not in t and "\u2014" not in t


def test_every_file_has_two_places_after_a_sunday():
    new, old = L.alone(L.evenings(True)), L.alone(L.evenings(False)); assert len(new) < len(old) and all(len(v) <= 6 for v in new.values())                                   # never longer than to the next Sunday
    assert not any(k in n for n in new for k in ("Garden", "Sand", "Diamond", "Conrad")) and len(old["Garden one: 18 films and one practice"]) == 6
    ev = L.evenings(True); assert all(len(p) > 1 for d in L.SUNDAYS for p in ev[d].values()) and all(len(p) > 1 for p in ev["2027-01-15"].values())


def test_the_list_is_the_one_that_the_program_writes(tmp_path):
    f = H + "/LOST_COMPUTER_FILES.md"; was = open(f, encoding="utf-8").read(); L.table(str(tmp_path / "t.md")); assert (tmp_path / "t.md").read_text(encoding="utf-8") == was and "\u2014" not in was


def test_a_kilo_read_live():
    pytest.importorskip("cv2"); import read_live as V
    P = V.pulls(4000); q = P[:, 1] / P[:, 0]; assert .83 < (abs(q - 1) <= .05).mean() < .91 and .91 < (abs(q - 1) <= .1).mean() < .97
    P = V.pulls(4000, wrong=0); q = P[:, 1] / P[:, 0]; assert .96 < (abs(q - 1) <= .1).mean()
    a, b = V.rounds(P, 1.5, 0), V.rounds(P, 1.5, 12); assert a - .1 < b <= a + .02 and V.rounds(P, 1, 12) < .03
