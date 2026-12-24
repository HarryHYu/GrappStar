"""The boxes of page 12 stand where boxes.json says. Red: the page has changed, run python3 docs/build/photos/boxes.py and look at one photo. Needs only pypdf.   python3 -m pytest -q docs/build/photos"""
import json
import os
import re
import sys

import pytest

H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
pytest.importorskip("pypdf")
import boxes as B  # noqa: E402

KEPT = json.load(open(B.OUT))


def test_every_box_stands_where_the_list_says():
    now = B.boxes(); assert list(now) == list(KEPT), "run docs/build/photos/boxes.py"
    far = [k for k in now if now[k][0] != KEPT[k][0] or any(abs(a - b) > 1 for a, b in zip(now[k][1:], KEPT[k][1:]))]; assert not far, f"these boxes have moved, run docs/build/photos/boxes.py: {far}"


def test_the_boxes_are_inside_and_apart():
    for k, (p, x0, y0, x1, y1) in KEPT.items(): assert 0 < x0 < x1 < 595 and 0 < y0 <= y1 < 842, k
    L = [(k, *v) for k, v in KEPT.items()]
    for i, a in enumerate(L):
        for b in L[i + 1:]: assert a[1] != b[1] or abs(a[3] - b[3]) > 10 or a[4] < b[2] or b[4] < a[2], (a[0], b[0])


def test_the_photo_program_asks_only_for_names_that_exist():
    t = open(os.path.join(H, "make_photos.py"), encoding="utf-8").read(); s = t[t.index("def sand("):t.index("def salt(")]
    assert "BOX()" in s and "f.w" not in s, "page 12 is found by its names, not by words or places"
    assert {"p12." + k for k in re.search(r"in dict\((.*?)\)\.items", s)[1].replace(" ", "").replace('"', "").split(",") for k in [k.split("=")[0]]} <= set(KEPT)


def test_other_words_beside_a_box_or_a_box_too_few_stop_it(monkeypatch):
    """the names hang on the words and on how many blanks there are. A page that differs must not get the old names"""
    line = B.LINE; monkeypatch.setattr(B, "LINE", line.replace("cm high, _ cm wide", "cm wide, _ cm high")); pytest.raises(B.Moved, B.boxes)
    monkeypatch.setattr(B, "LINE", line); monkeypatch.setattr(B, "NAMES", B.NAMES[1:]); pytest.raises(B.Moved, B.boxes)


def test_locked_and_turned_stand_in_the_printed_order():
    """the page prints another order of pulling in each round: a box belongs to its letter, not to its line. The plan is ORDER in sand_short.py"""
    t = open(os.path.join(H, "../../next_version/which_ground/sand_short.py"), encoding="utf-8").read(); order = eval(re.search(r"^ORDER = (\{.*?\})", t, re.M)[1], {})
    for r in range(1, 7): assert "".join(sorted("LT", key=lambda c: KEPT[f"p12.{B.KIND[c]}.{r}"][2])) == order[r], r


def test_another_table_stops_it(monkeypatch):
    real = B.lines_and_words
    def swapped(a, b):
        monkeypatch.setattr(B, "lines_and_words", lambda p: (lambda f, w: (f, w.replace(a, b, 1)))(*real(p))); pytest.raises(B.Moved, B.boxes)
    swapped("first pull L", "first pull F"); swapped("F F F three", "F F three"); swapped("second pull", "next pull"); swapped("T, middle one", "L, middle one")
