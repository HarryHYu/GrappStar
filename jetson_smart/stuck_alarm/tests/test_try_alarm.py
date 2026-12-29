import os
import subprocess
import sys

import pytest

pytest.importorskip("cv2")
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, HERE)
import try_alarm as T  # noqa: E402


def run(trial, seconds, speed, t):
    """seconds of pictures at 15 a second with this camera speed; -> (time after, words, calls)"""
    words, calls = [], 0
    for _ in range(int(seconds * 15)):
        t += 1 / 15
        w, call = trial.picture(t, speed)
        words.append(w)
        calls += call
    return t, words, calls


def ready(tmp_path):
    trial = T.Trial(str(tmp_path / "a.csv"), "s")
    t, _, _ = run(trial, 1.5, .2, 0.0)
    assert "Wheel speed: 0.20" in trial.key("c", t)
    return trial, t


def test_a_dig_in_is_called_before_D_and_counted(tmp_path):
    trial, t = ready(tmp_path)
    trial.key(" ", t)
    t, words, calls = run(trial, 4, .2, t)
    assert calls == 0 and set(words) == {"OK"}
    t, words, calls = run(trial, 3, .01, t)
    assert calls >= 1 and words[-1] in ("WARNING", "STOP")
    trial.key("d", t)
    x = T.table(trial.path)
    assert x["dug_in_runs"] == 1 and x["called_in_time"] == 1 and 0 < x["seconds_before_D"] < 3 and x["false_calls"] == 0


def test_warning_first_then_stop_and_one_call(tmp_path):
    trial, t = ready(tmp_path)
    trial.key(" ", t)
    t, _, _ = run(trial, 4, .2, t)
    t, words, calls = run(trial, 8, .01, t)
    assert words.index("WARNING") < words.index("STOP") and words[-1] == "STOP" and calls == 2      # two beeps, one call
    trial.key("d", t)
    assert [r["event"] for r in T.read(trial.path)].count("call") == 1


def test_a_call_in_a_good_run_is_false_and_a_dig_in_without_call_is_missed(tmp_path):
    trial, t = ready(tmp_path)
    trial.key(" ", t)
    t, _, _ = run(trial, 3, .2, t)
    t, _, _ = run(trial, 2, .01, t)                       # stood for a moment, then drove on
    t, _, _ = run(trial, 25, .2, t)
    trial.key("n", t)
    trial.key(" ", t)
    t, _, _ = run(trial, 3, .2, t)
    trial.key("d", t)                                     # he saw it dug in, nothing had called
    x = T.table(trial.path)
    assert x["fine_runs"] == 1 and x["false_calls"] == 1 and x["false_calls_per_minute"] == pytest.approx(2.0, abs=.2)
    assert x["dug_in_runs"] == 1 and x["called_in_time"] == 0


def test_a_blind_camera_and_a_stopped_motor_call_nothing(tmp_path):
    trial, t = ready(tmp_path)
    t, words, calls = run(trial, 3, .0, t)                # motor off, the cart stands
    assert calls == 0 and set(words) == {"MOTOR OFF"}
    trial.key(" ", t)
    t, words, calls = run(trial, 4, None, t)
    assert calls == 0 and set(words) == {"BLIND"}


def test_without_a_wheel_speed_no_run_starts(tmp_path):
    trial = T.Trial(str(tmp_path / "a.csv"), "s")
    assert "press C" in trial.key(" ", 1.0) and not trial.on
    assert "too little" in trial.key("c", 1.0)


def test_runs_add_up_over_sessions_and_a_thrown_run_does_not_count(tmp_path):
    for k in ("a", "b"):
        trial = T.Trial(str(tmp_path / "a.csv"), k)
        trial.wheel = .2
        trial.key(" ", 0.0)
        run(trial, 2, .2, 0.0)
        trial.key("d", 2.0)
    trial.key(" ", 3.0)
    trial.key(" ", 4.0)                                   # thrown away
    assert T.table(trial.path)["dug_in_runs"] == 2 and trial.run == 3


def test_the_demo_runs_from_start_to_end(tmp_path):
    p = subprocess.run([sys.executable, os.path.join(HERE, "try_alarm.py"), "--demo", "--no-window", "--csv", str(tmp_path / "d.csv")],
                       capture_output=True, text=True, timeout=200)
    assert p.returncode == 0 and "CALLED IN TIME: 1 of 1" in p.stdout and "False calls: 0" in p.stdout


@pytest.mark.parametrize("args", [["--height", "9"], ["--tilt", "5"], ["--wheel", "0"]])
def test_wrong_numbers_are_refused(args):
    assert T.main(args + ["--no-window", "--demo"]) == 2


def test_the_ruler_test_on_drawn_pushes(tmp_path):
    p = subprocess.run([sys.executable, os.path.join(HERE, "try_alarm.py"), "--ruler", "--demo", "--no-window", "--csv", str(tmp_path / "r.csv")],
                       capture_output=True, text=True, timeout=200)
    rows = T.read(str(tmp_path / "r.csv"))
    assert p.returncode == 0 and len(rows) == 3 and all(abs(float(r["off_percent"])) < 5 for r in rows), p.stdout
    assert "Good enough" in p.stdout


def test_the_ruler_suggests_the_height_when_all_pushes_are_off_alike(tmp_path):
    r = T.Ruler(str(tmp_path / "r.csv"), 1.0, .20, "s")
    t = 0.0
    for _ in range(3):
        r.key(" ", t)
        for _ in range(75):
            t += 1 / 15
            r.picture(t, .25)                              # 1.25 m seen for 1 m pushed: the lens is lower than said
        r.key(" ", t)
    assert "--height 0.160" in r.words()
