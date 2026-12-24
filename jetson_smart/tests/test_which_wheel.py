import numpy as np
import pytest

from smart_rover.sim import which_wheel as w


def test_the_rule_fits_the_measured_wheels():
    c, e = w.fit()
    assert np.abs(e).max() < .03 and c[0] < c[1] < c[2] and c[3] > 0
    assert w.load(190, 28, 40) == pytest.approx(w.load(95, 14, 5))                    # twice as big, eight times as heavy: the same


def test_a_laboratory_left_out_is_still_found():
    """fitted without the Harbin wheels, the rule says their push within 0.08 of the weight"""
    c, _ = w.fit([m for m in w.MEASURED if not m[0].startswith("Harbin")])
    for _, D, b, h, N, p in w.MEASURED[:3]:
        assert np.dot(w.shape(h / D), c[:3]) - c[3] * np.sqrt(w.load(D, b, N)) == pytest.approx(p, abs=.08)


def test_what_the_page_says():
    q = {n: w.crossings(*d, 3, "dry sand", n=3000) for n, d in w.WHEELS.items()}
    h = {n: v["help"] for n, v in q.items()}
    assert h["narrow, smooth"] > 80 and h["wide, smooth"] > 2 * h["wide, low ribs"] > h["wide, high ribs"]
    assert h["big and wide, low ribs"] < 1 and h["big and wide, high ribs"] < .5
    assert q["wide, low ribs"]["back works"] < q["wide, smooth"]["back works"]          # ribs dig faster, and win all the same
    assert w.crossings(*w.WHEELS["big and wide, high ribs"], 5, "loose bed", n=3000)["help"] > 4
