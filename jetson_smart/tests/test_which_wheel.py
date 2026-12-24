import numpy as np
import pytest

from smart_rover.sim import which_wheel as w


def test_the_rule_fits_the_measured_wheels():
    c, e = w.fit()
    assert len(w.MEASURED) == 18 and np.abs(e).max() < .065 and c[0] < c[1] < c[2] and c[3] > 0
    assert w.load(190, 28, 40) == pytest.approx(w.load(95, 14, 5))                    # twice as big, eight times as heavy: the same


def test_a_laboratory_left_out_is_still_found():
    """fitted without the Harbin wheels, the rule says their push within 0.08 of the weight"""
    c, _ = w.fit([m for m in w.MEASURED if not m[0].startswith("Harbin")])
    for _, D, b, h, N, p in w.MEASURED[:3]:
        assert w.push_of(D, b, h / D, N, c) == pytest.approx(p, abs=.08)


def test_what_the_page_says():
    q = {n: w.crossings(*d, 3, "dry sand", n=3000) for n, d in w.WHEELS.items()}
    h = {n: v["help"] for n, v in q.items()}
    assert abs(h["narrow, smooth"] - 53) < 5 and abs(h["narrow, low ribs"] - 10) < 4 and abs(h["wide, smooth"] - 21) < 5 and h["wide, low ribs"] < 3
    assert h["narrow, low ribs"] < h["wide, smooth"]                                   # ribs do more than width
    assert h["big and wide, low ribs"] < 1
    assert w.crossings(*w.WHEELS["wide, low ribs"], 5, "loose bed", n=3000)["help"] > 15
