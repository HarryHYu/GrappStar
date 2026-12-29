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


def moving_pictures(speeds, seed=0):
    """a webcam 20 cm up, 60 degrees down, over a speckled ground: one picture every 1/15 s"""
    cv2 = pytest.importorskip("cv2")
    import eye as E
    r = np.random.default_rng(seed)
    ground = cv2.GaussianBlur(r.integers(0, 255, (3000, 1200)).astype(np.uint8), (0, 0), 3)
    ground = cv2.normalize(ground, None, 20, 235, cv2.NORM_MINMAX)
    cam, ppm, x = E.webcam(640, 480, .20, 60), 1000.0, 0.0
    R = cam.rotation()
    for i, v in enumerate(speeds):
        x += v / 15
        H = cam.K() @ np.column_stack([R.T[:, 0], R.T[:, 1], R.T @ np.array([0, -x, -.20])])
        T = np.array([[1 / ppm, 0, -.6], [0, -1 / ppm, 2.6], [0, 0, 1]])
        yield cv2.warpPerspective(ground, H @ T, (640, 480)), i / 15


def test_the_eye_sees_the_speed():
    import eye as E
    e = E.eye()
    got = [e.update(img, t) for img, t in moving_pictures([.2] * 30)]
    assert got[-1].ok and abs(got[-1].v - .2) < .02


def test_the_alarm_from_pictures():
    import eye as E
    a = E.Alarm()
    states = [a.update(img, t, .2) for img, t in moving_pictures([.2] * 60 + [.02] * 45)]
    assert set(states[20:60]) == {"ok"} and states[-1] in ("warning", "stop")


def test_a_covered_lens_is_blind_not_stuck():
    import eye as E
    a = E.Alarm()
    states = [a.update(img if i < 45 else np.full((480, 640), 8, np.uint8), t, .2) for i, (img, t) in enumerate(moving_pictures([.2] * 90))]
    assert states[-1] == "blind" and "warning" not in states and "stop" not in states
