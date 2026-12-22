"""The shot table (grappstar/ballistics.py): numbers of the base physics at the fixed 34 deg rail."""
import json
import os

import pytest

from grappstar import ballistics
from grappstar.ballistics import FALLBACK, RAIL_DEG, REPO_TABLE, Ballistics


@pytest.fixture(autouse=True)
def no_site_tuning(monkeypatch, tmp_path):
    monkeypatch.setenv("GRAPPSTAR_FLIGHT_TUNING", str(tmp_path / "none.json"))
    monkeypatch.delenv("GRAPPSTAR_BALLISTICS", raising=False)


def test_the_default_table_is_todays_launcher():
    """The rail, the finger on the drum and the numbers come from the present base physics file, not from an older launcher."""
    b = Ballistics.load()
    assert b.source == REPO_TABLE and os.path.exists(REPO_TABLE)
    d = json.load(open(REPO_TABLE))
    row = next(r for r in d["table"] if r["pitch_deg"] == RAIL_DEG)
    j = d["pads_n"].index(d["pad_n"])
    s = b.at_pitch()
    for k in ("v_muzzle", "range_m", "t_flight_s", "apex_m", "overrun_m"):
        assert s[k] == pytest.approx(row[k][j]), k
    assert 4 < s["range_m"] < 9 and 6 < s["v_muzzle"] < 12


def test_fewer_springs_take_their_own_table():
    """The base says how many springs are fitted ("set springs"); the shot is shorter with two, very short with one."""
    d = json.load(open(REPO_TABLE))
    b = Ballistics.load()
    assert b.with_springs(None) is b and b.with_springs(0) is b and b.with_springs(3) is b
    for n, name in ((2, "two_springs"), (1, "one_spring")):
        for t in (b.with_springs(n), Ballistics(FALLBACK).with_springs(n)):
            s, at = t.at_pitch(), d[name]["at_34"]
            assert t.springs == n
            for k, kj in (("v_muzzle", "v_muzzle"), ("range_m", "range_m"), ("t_flight_s", "t_flight_s"), ("apex_m", "apex_m"),
                          ("overrun_m", "overrun_after_landing_m")):
                assert s[k] == pytest.approx(at[kj], rel=0.03), (n, k)
    assert b.with_springs(2).with_range(5.0).at_pitch()["range_m"] == pytest.approx(5.0)       # a measured distance still wins


def test_the_rail_angle_is_the_built_one():
    from grappstar.campose import load_params
    assert load_params().D51["rail_deg"] == RAIL_DEG


def test_built_in_numbers_follow_the_physics_file(monkeypatch):
    """Only used when base/ is not on the rover: they must not drift away from the file."""
    monkeypatch.setattr(ballistics, "REPO_TABLE", "/nonexistent/table.json")
    f = Ballistics.load()
    monkeypatch.undo()
    assert f.source == "built-in numbers" and f.data is FALLBACK
    real = Ballistics(json.load(open(REPO_TABLE)))
    for p in (28.0, 34.0, 40.0):
        for k in ("v_muzzle", "range_m", "t_flight_s", "apex_m", "overrun_m"):
            assert f.at_pitch(p)[k] == pytest.approx(real.at_pitch(p)[k], rel=0.03, abs=0.02), (p, k)
    with pytest.raises(OSError):
        Ballistics.load("/nonexistent/other.json")          # a path the operator typed must exist


def _table():
    return {"pads_n": [0.5, 1.0], "table": [
        {"pitch_deg": 30, "v_muzzle": 9.0, "range_m": [7.0, 6.0], "t_flight_s": [1.0, 0.9], "apex_m": [1.5, 1.4]},
        {"pitch_deg": 20, "v_muzzle": 8.0, "range_m": [5.0, 4.0], "t_flight_s": [0.8, 0.7], "apex_m": [0.9, 0.8]}]}


def test_interpolation_and_edges():
    b = Ballistics(_table())
    assert b.at_pitch(25, 0.75) == pytest.approx({"pitch_deg": 25, "v_muzzle": 8.5, "range_m": 5.5, "t_flight_s": 0.85,
                                                  "apex_m": 1.15})
    assert b.at_pitch(5)["pitch_deg"] == 20 and b.at_pitch(80)["pitch_deg"] == 30      # stays inside the table
    assert b.at_pitch(30, 9.0)["range_m"] == 6.0 and b.at_pitch(30, 0.0)["range_m"] == 7.0
    assert b.speeds == [8.0, 9.0]


def test_a_broken_table_is_refused():
    d = _table()
    d["table"][0]["range_m"] = [7.0]
    with pytest.raises(ValueError):
        Ballistics(d)
    with pytest.raises(ValueError):
        Ballistics({"pads_n": [1.0], "table": _table()["table"][:1]})


def test_measured_distance_scales_the_table():
    b = Ballistics.load()
    m = b.with_range(5.9)
    assert m.at_pitch()["range_m"] == pytest.approx(5.9)
    half = b.with_range(b.at_pitch()["range_m"] / 2).at_pitch()                 # lands short = was slower
    assert half["v_muzzle"] == pytest.approx(b.at_pitch()["v_muzzle"] * 0.5 ** 0.5) and half["overrun_m"] == pytest.approx(b.at_pitch()["overrun_m"] / 2)
    assert min(b.with_range(3.0).speeds) < min(b.speeds)
    assert m.with_range(6.4).at_pitch()["range_m"] == pytest.approx(6.4)       # not scaled twice


def test_env_override(tmp_path, monkeypatch):
    p = tmp_path / "t.json"
    p.write_text(json.dumps(_table()))
    monkeypatch.setenv("GRAPPSTAR_BALLISTICS", str(p))
    assert Ballistics.load().source == str(p)
