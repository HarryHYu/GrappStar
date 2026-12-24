"""LOW_ROPE.md against its sums, and the sums against the older ones (ROVER_FIT.md).   python3 -m pytest docs/rover/sums/test_low_rope.py"""
import json
import os
import sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import low_rope as L  # noqa: E402

PAGE = open(H + "/../LOW_ROPE.md", encoding="utf-8").read()


def test_the_stored_numbers_are_the_sums():
    r, old = L.main(), json.load(open(H + "/low_rope.json"))
    for m in ("3", "5", "10"):
        for k, v in r["tips_at_n"][m].items():
            assert abs(v - old["tips_at_n"][m][k]) < 0.1


def test_the_same_as_the_older_three_dimensional_sum():
    for m, n in ((3, 22), (5, 27), (10, 40)):
        assert abs(L.tips_at(m, L.NOSE, L.AXLE) - n) < 1


def test_the_page_says_what_the_sums_say():
    r = json.load(open(H + "/low_rope.json"))
    for m in ("3", "5", "10"):
        t, a = r["tips_at_n"][m], r["allowed_two_thirds_n"][m]
        row = next(q for q in PAGE.splitlines() if q.startswith(f"| {m} kg |"))
        for v in (t["now"], a["now"], t["sticks"], a["sticks"]):
            assert f"| {v:.0f} N |" in row, (m, v, row)
    lo, hi = r["friction"]["0.25"], r["friction"]["0.15"]
    assert f"only {lo['at_the_dart_of_40_hook']:.0f} to {hi['at_the_dart_of_40_hook']:.0f} N arrive" in PAGE
    assert r["friction"]["0.15"]["sled_pushed_back_at"]["2"]["hook"] < 5 and r["sand_carries_n"]["printed shoe 60 x 78"] > 1.25 * r["on_sticks_n"]["3"]["40"] / 2
    assert "\u2014" not in PAGE
