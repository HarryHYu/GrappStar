"""App pieces that need no simulator."""
import time

import pytest

from grappstar.app import App


class _Base:
    def __init__(self, age=0.0, connected=True):
        self.connected, self.tel_t = connected, (time.time() - age if age is not None else 0.0)


def _app(**kw):
    a = App.__new__(App)
    a.base = _Base(**kw)
    return a


def test_launcher_state_rules():
    """Telemetry carries the phase; the carriage contact H open counts as LOADED whatever the phase says (only a shot
    empties a drawn launcher)."""
    ls = _app().launcher_state
    assert ls({"phase": "REST", "sw": {"H": 1, "S": 1}}, None) == "REST"
    assert ls({"phase": "COCKED", "sw": {}}, None) == "LOADED"
    assert ls({"phase": "COCKING", "sw": {}}, None) == "LOADED"
    assert ls({"phase": "FIRING", "sw": {}}, None) == "LOADED"
    assert ls({"phase": "REST", "sw": {}}, None) == "LOADED"            # carriage off its stop: drawn by the contact
    assert ls({"phase": "RESETTING", "sw": {}}, None) == "NOT_KNOWN_SAFE"      # FIRED proves nothing, only RESET does (base-3.0.8)
    assert ls({"sw": {"H": 1}}, "REST") == "REST"                       # phase from status when telemetry lacks it
    assert ls({}, None) == "UNKNOWN"


def test_launcher_counts_as_loaded_from_the_first_move_of_a_cock():
    """A wrong mechanism number could release during the cock: the page warns before SW_HOME opens."""
    assert _app().launcher_state({"state": "COCK", "phase": "REST", "sw": {"H": 1}}, None) == "LOADED"


@pytest.mark.parametrize("kw", [dict(age=10.0), dict(age=0.5, connected=False)])
def test_launcher_state_without_fresh_data_is_not_known_safe(kw):
    """An old REST says nothing about now; an old LOADED stays LOADED."""
    ls = _app(**kw).launcher_state
    assert ls({"phase": "REST", "sw": {"H": 1}}, None) == "NOT_KNOWN_SAFE"
    assert ls({"phase": "COCKED", "sw": {}}, None) == "LOADED"


def test_act_set_range_and_drag_in():
    from grappstar.ballistics import Ballistics
    from grappstar.mission import MissionConfig

    class Cfg:
        mission = MissionConfig()
    a = _app()
    a.cfg, a.bal0 = Cfg(), Ballistics.load()
    near = round(a.bal.at_pitch()["range_m"] + 0.3, 1)
    a.target = {"range_m": near, "bearing_deg": 0.0}
    busy = [False]
    a._busy = lambda: busy[0]
    assert a.act_set("range_m", near - 1.6)["ok"] and a._expected_m() == pytest.approx(near - 1.6)
    assert a.target["in_place"] is False and "Drive the rover 1.6 m closer" in a.target["move"]
    for bad in (0.5, 13.0, -1):
        assert not a.act_set("range_m", bad)["ok"]
    assert a.act_set("range_m", 0)["ok"] and a._expected_m() == pytest.approx(near - 0.3, abs=0.06) and a.target["in_place"] is True

    class TwoSprings:
        springs = 2
    a.base = TwoSprings()                                # the base says two springs are fitted: a shorter shot
    assert 3.5 < a._expected_m() < 5.5
    busy[0] = True                                       # during a mission: only the two that make it gentler
    assert not a.act_set("range_m", 5.0)["ok"] and not a.act_set("check_n", 10)["ok"]
    assert a.act_set("drag_in", False)["ok"] and Cfg.mission.drag_in is False
    assert a.act_set("drag_in", True)["ok"] and Cfg.mission.drag_in is True
    assert a.act_set("tow_limit_n", 20)["ok"]
    assert not a.act_set("drag_n", 0.3)["ok"]            # gone with the payout brake


def test_act_set_caps_tensions_at_4_kg():
    """One limit at the dart, 4 kg (40 N); 50 N only with the drills proven."""
    class Cfg:
        class mission:
            tow_limit_n = 40.0
    a = App.__new__(App)
    a.cfg = Cfg()
    a.target = None
    a._busy = lambda: False
    assert a.act_set("tow_limit_n", 40)["ok"] and a.cfg.mission.tow_limit_n == 40.0
    r = a.act_set("tow_limit_n", 41)
    assert not r["ok"] and "1 to 40" in r["msg"] and "4 kg (40 N)" in r["msg"]
    assert not a.act_set("check_n", 45)["ok"]
    a.cfg.mission.drills_proven = "2027-01-10 5.5"
    assert a.act_set("tow_limit_n", 50)["ok"] and not a.act_set("tow_limit_n", 51)["ok"]


def test_an_old_launcher_program_is_named_on_the_page():
    from types import SimpleNamespace as N
    a = _app()
    a.dart, a.mlog, a.syslog, a.cfg = N(last=None), None, N(error_text=""), N(notes=[])
    for fw, said in (("base-3.0.6", True), ("base-3.0.7", False), ("base-3.0.8", False), (None, False)):
        a.base_status = {"fw": fw}
        assert ("old program" in a.warning()) is said, fw
