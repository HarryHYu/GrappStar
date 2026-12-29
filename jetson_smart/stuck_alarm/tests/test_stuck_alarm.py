import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import sim  # noqa: E402
import stuck_alarm as A  # noqa: E402


def drive(seconds=20, dig_from=None, blind=False, amps_up=1.5, seed=0):
    """a plain drive at 0.2 m/s; from dig_from on the wheels turn and the ground speed is nearly nothing"""
    r = np.random.default_rng(seed)
    n = int(seconds * 10)
    cur, wheel = 1.0 + .03 * r.normal(size=n), .2 + .004 * r.normal(size=n)
    cam = .19 + .01 * r.normal(size=n)
    if dig_from is not None:
        k = int(dig_from * 10)
        cur[k:] *= amps_up
        cam[k:] = .005 * r.random(n - k)
    if blind:
        cam[:] = np.nan
    return cur, wheel, cam, np.zeros(n), np.full(n, .2)


@pytest.mark.parametrize("rule", [True, False])
def test_plain_driving_is_ok(rule):
    assert A.check(*drive(), rule=rule) == "ok"


@pytest.mark.parametrize("rule", [True, False])
def test_digging_is_not_ok(rule):
    assert A.check(*drive(dig_from=10), rule=rule) in ("warning", "stop")


@pytest.mark.parametrize("rule", [True, False])
def test_a_blind_camera_gives_no_alarm(rule):
    """it cannot know: it must say ok, not guess (the README says so)"""
    assert A.check(*drive(dig_from=10, blind=True), rule=rule) == "ok"


def test_a_hill_alone_is_no_alarm():
    cur, wheel, cam, pitch, cmd = drive()
    cur[100:] *= 1.8                                    # motors work harder, the rover still gets ahead
    pitch[100:] = 12
    assert A.check(cur, wheel, cam, pitch, cmd, rule=True) == "ok"


def test_standing_still_is_ok():
    z = np.zeros(100)
    assert A.check(z, z, z) == "ok"


def test_wrong_lengths_are_refused():
    with pytest.raises(ValueError):
        A.check([1, 2], [1], [1])


def test_only_the_past_is_used():
    cur, wheel, cam, pitch, cmd = drive(dig_from=10)
    cut = 95                                            # before the trouble begins
    assert A.check(cur[:cut], wheel[:cut], cam[:cut], pitch[:cut], cmd[:cut], rule=True) == "ok"


def test_simulation_is_sane():
    d = sim.simulate(60, seed=7)
    assert d["current"].shape == (60, sim.T)
    assert 0 < (d["ponr"] >= 0).mean() < 1              # some get stuck, some do not
    assert np.all(d["wheel"] >= 0) and np.all((d["depth"] >= 0) & (d["depth"] <= 1.3001))
    assert np.all(np.diff(d["turns"], axis=1) >= 0)
