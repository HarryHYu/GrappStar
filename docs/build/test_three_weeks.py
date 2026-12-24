"""Three weeks of prints: the page fits its program, no roll is promised too much, one failed print a week is carried.   python3 -m pytest -q docs/build/test_three_weeks.py"""
import json
import os
import sys

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "next_version/faster_print")
sys.path.insert(0, F + "/ten_days")
import three_weeks as W  # noqa: E402


def test_the_page_is_new():
    assert open(F + "/ten_days/THREE_WEEKS.md", encoding="utf-8").read() == W.paper(), "run ten_days/three_weeks.py"


def test_every_choice_leaves_100_g_and_the_garden_pieces_come_first():
    for w in W.WAYS:
        for r in W.ROLLS:
            x, again = W.room(w, r); s = sum(map(W.g, x))
            assert s + 100 <= r and {"1a", "13c"} <= set(x) and ("13a" in x) == ("13b" in x)
            assert not again or s + max(map(W.g, x)) + 100 <= r


def test_one_failed_print_a_week_and_nothing_over_night():
    for w in W.WAYS:
        assert not W.bad_luck(w)[1]
        for f in (t for _, t in W.WAYS[w]):
            for t, a, e, _ in W.run(w, [f]): assert 7 <= a.hour and e.date() == a.date() and e.hour < 22, (t, a)


def test_the_later_files_weigh_what_the_page_says():
    P = {p["tag"]: p["grams"] for p in json.load(open(F + "/print_these_next/list.json"))["plates"]}
    for t, (full, hollow) in W.HOLLOW.items(): assert abs(P[t] - full) < .6 and hollow < .75 * full, t


def test_the_ruler_never_promises_a_kilo_too_early():
    assert W.left(8, 8, 6) == 0 and 100 < W.left(10, 8, 6) < 200 < W.left(12, 8, 6)
