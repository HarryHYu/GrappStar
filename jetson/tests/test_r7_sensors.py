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
