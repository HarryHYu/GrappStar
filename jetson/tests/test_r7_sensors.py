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


# ---------------------------------------------------------------- calibration files with nonsense

def _dart_file(**kw):
    return dict({"model": "fisheye", "K": [[305.6, 0, 359.5], [0, 271.6, 239.5], [0, 0, 1]], "D": [0, 0, 0, 0],
                 "size": [720, 480]}, **kw)


@pytest.mark.parametrize("d", [
    _dart_file(K=[[float("nan"), 0, 359.5], [0, 271.6, 239.5], [0, 0, 1]]),
    _dart_file(K=[[None, 0, 359.5], [0, 271.6, 239.5], [0, 0, 1]]),
    _dart_file(K=[[0, 0, 359.5], [0, 271.6, 239.5], [0, 0, 1]]),
    _dart_file(K=[[305.6, 0, 5000], [0, 271.6, 239.5], [0, 0, 1]]),
    _dart_file(D=[float("nan")] * 4),
    _dart_file(size=[7200, 4800]),
    _dart_file(size=[0, 0]),
    {"fx": 900, "fy": 900},
], ids=["nan", "null", "zero", "centre outside", "nan bend", "wrong size", "no size", "rover file"])
def test_broken_dart_lens_file_is_not_used(tmp_path, d):
    """A calibration that went wrong writes NaN. Every picture then turned black: NO GO, "flat black screen", for each
    landing, however good. Such a file counts as missing, and the page says so."""
    from grappstar.vision.lens import DartLens
    p = tmp_path / "dartcam.json"
    p.write_text(json.dumps(d))
    a = App(AppConfig(runs_dir=str(tmp_path), dart_cam_calib=str(p)))
    a._load_dart_lens()
    lens = a.cfg.mission.dart_lens
    assert lens is not None and lens.hfov_deg() == pytest.approx(DartLens.equidistant().hfov_deg(), abs=0.5), \
        lens and lens.hfov_deg()
    assert any("dartcam.json" in n for n in a.cfg.notes)
    ground = np.random.default_rng(1).integers(60, 200, (480, 720, 3), dtype=np.uint8)
    assert lens.rectify(ground).mean() > 40


def _rover_file(**kw):
    return dict({"fx": 900.0, "fy": 900.0, "cx": 639.5, "cy": 359.5, "height_m": 0.4, "pitch_deg": 10.0,
                 "calib_size": [1280, 720]}, **kw)


@pytest.mark.parametrize("d", [_rover_file(height_m=None), _rover_file(pitch_deg=float("nan")), _rover_file(fx=0),
                               _rover_file(dist=[0.1, float("nan"), 0, 0]), _rover_file(height_m=-0.4), {}],
                         ids=["null", "nan", "zero", "nan bend", "under the ground", "empty"])
def test_broken_rover_camera_file_gives_no_false_target(tmp_path, d):
    """rovercam.json with NaN or null: a tap gave a target "NaN m" that counts as "the rover stands right", or no answer."""
    p = tmp_path / "rovercam.json"
    p.write_text(json.dumps(d))
    a = App(AppConfig(runs_dir=str(tmp_path), calib_path=str(p)))
    a._load_cam_model()
    r = a.act_target_click(0.5, 0.9)
    assert r["ok"] and 0.1 < r["target"]["range_m"] < 20, r
    assert a.cam_model.uncalibrated
    assert any("rovercam.json" in n for n in a.cfg.notes)


# ---------------------------------------------------------------- a rover picture that stands still

def test_no_target_from_a_picture_that_stands_still(tmp_path):
    """The camera hangs but its driver goes on sending the last picture: frames arrive, everything reads green, and the
    rover has moved since. No target from that. A live camera always has some noise."""
    from grappstar.sim.world import default_rover_model
    from grappstar.video.camera import Camera
    from grappstar.video.frame import Frame
    rng = np.random.default_rng(0)
    img = rng.integers(0, 255, (720, 1280, 3), dtype=np.uint8)
    cam = Camera("rover", lambda: None, quality=False, start=False)
    a = App(AppConfig(runs_dir=str(tmp_path)))
    a.cam_model, a.cams = default_rover_model(1280, 720), {"rover": cam}
    now = time.time()
    for k in range(60):                                  # live: a little noise in each picture
        cam._handle(Frame(img=img ^ rng.integers(0, 2, img.shape, dtype=np.uint8), t=now - 8 + k / 15, idx=k), now=now - 8 + k / 15)
    for k in range(60, 121):                             # hangs for 4 s
        cam._handle(Frame(img=img.copy(), t=now - 8 + k / 15, idx=k), now=now - 8 + k / 15)
    r = a.act_target_click(0.5, 0.9)
    assert not r["ok"] and "old" in r["msg"], r
    assert not a.act_target_auto()["ok"] and a.target is None
    cam._handle(Frame(img=img[::-1].copy(), t=now, idx=200), now=now)      # it lives again
    assert a.act_target_click(0.5, 0.9)["ok"]


# ---------------------------------------------------------------- a target without a distance

@pytest.mark.parametrize("rng", [None, 0, float("nan")])
def test_a_target_without_a_distance_is_not_in_place(rng):
    """AIM says "tap the target again". The tap lands on the sky: no distance. The card then said "The rover stands right
    for this target"."""
    from grappstar.mission import placement
    assert "tap" in placement({"ok": False, "range_m": rng, "bearing_deg": None}, 4.8, 0.6)
    assert placement({"range_m": 4.8, "bearing_deg": 0.0}, 4.8, 0.6) == ""


def test_aim_after_a_tap_on_the_sky(tmp_path):
    from mission_harness import Rig
    r = Rig(tmp_path, target=(9.0, 0.0))
    try:
        texts = []

        def place(p):
            texts.append(p.text)
            if len(texts) == 1:
                r.target = {"ok": False, "range_m": None, "bearing_deg": None, "msg": "above the horizon", "t": time.time()}
                t_end = time.time() + 1.0
                while time.time() < t_end and r.m.prompt is not None and r.m.prompt.id == p.id:
                    time.sleep(0.01)
            return p.choices[0]
        r.policy = {"Rover in place": place}
        r.m.aim()
        assert len(texts) == 2 and "stands right" not in texts[1], texts
    finally:
        r.close()
