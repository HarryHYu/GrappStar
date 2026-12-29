"""Round 7: wrong sensor values. A picture, a tilt log or a calibration file that is wrong must never look like an answer."""
import json
import os
import sys
import time

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(__file__))
from grappstar.app import App, AppConfig                     # noqa: E402
from grappstar.sim.flight_video import render_flight         # noqa: E402


def _flight(seed=3):
    return render_flight(seed=seed, size=(360, 240), landing_class="hard_ground", pitch_deg=34)


# ---------------------------------------------------------------- the picture stops before the landing

@pytest.mark.parametrize("log", [True, False])
@pytest.mark.parametrize("after_s", [0.35, 0.75])
def test_no_go_from_pictures_taken_in_flight(log, after_s):
    """The video stops in the air (a loose plug, a stalled capture stick). The last picture shows good ground from high
    up, somewhere on the way: that is not the place where the dart lies, so it cannot give GO."""
    from grappstar.analysis import run_post_flight
    frames, truth = _flight()
    cut = [f for f in frames if f.t < truth["t_launch"] + after_s]
    assert cut[-1].t < truth["t_impact"]
    res = run_post_flight(cut, truth["flightlog"] if log else None, None, do_mosaic=False, aim_pitch_deg=34.0,
                          clock_offset_s=truth["clock_offset_s"] if log else None)
    assert res["terrain"]["verdict"] == "UNSURE", (res["terrain"]["verdict"], res["terrain"]["cls"], res["terrain"]["score"])
    assert res["terrain"]["used_frames"] == []


def test_no_go_from_the_picture_on_the_rail():
    """The jerk of the shot pulls the camera plug: there are only pictures from before the shot."""
    from grappstar.analysis import run_post_flight
    frames, truth = _flight()
    cut = [f for f in frames if f.t > truth["t_impact"] + 0.4]          # good ground in front of the rail
    t_fire = cut[-1].t + 0.05
    res = run_post_flight(cut, None, None, t_fire=t_fire, do_mosaic=False, aim_pitch_deg=34.0)
    assert res["terrain"]["verdict"] == "UNSURE", (res["terrain"]["verdict"], res["terrain"]["cls"], res["terrain"]["score"])


# ---------------------------------------------------------------- the attitude in the flight log stands still

@pytest.mark.parametrize("quat", ["last", "start", "zero"])
def test_stuck_attitude_does_not_bend_the_range(quat):
    """The rotation report of the BNO085 stops while the accelerometer goes on: every row holds the same attitude (or the
    start value 1, 0, 0, 0). The nose then seems never to go down and the range came out half as long again."""
    from grappstar.vision.flight import analyze_flight
    from grappstar.ballistics import Ballistics
    frames, truth = _flight()
    fl = truth["flightlog"]
    q = {"last": fl["samples"][0][1:5], "start": [1, 0, 0, 0], "zero": [0, 0, 0, 0]}[quat]
    bad = dict(fl, samples=[[r[0]] + list(q) + list(r[5:]) for r in fl["samples"]])
    kw = dict(clock_offset_s=truth["clock_offset_s"], ballistics=Ballistics.load(), aim_pitch_deg=34.0)
    good, res = analyze_flight(frames, fl, **kw), analyze_flight(frames, bad, **kw)
    assert res.range_m == pytest.approx(good.range_m, rel=0.12), (res.range_m, res.launch_pitch_deg, res.v0)
    assert res.launch_pitch_deg == pytest.approx(34.0, abs=1.0), (res.range_m, res.launch_pitch_deg, res.v0)
    assert res.v0 == pytest.approx(good.v0, rel=0.12)
