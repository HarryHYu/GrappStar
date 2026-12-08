"""App pieces that need no simulator."""
from grappstar.app import App


def test_launcher_state_rules():
    """D51: telemetry carries the phase; SW_HOME (H) open counts as LOADED whatever the phase says (no de-cock: only a
    shot empties a drawn launcher)."""
    ls = App.launcher_state
    assert ls({"phase": "REST", "sw": {"H": 1, "S": 1}}, None) == "REST"
    assert ls({"phase": "COCKED", "sw": {}}, None) == "LOADED"
    assert ls({"phase": "COCKING", "sw": {}}, None) == "LOADED"
    assert ls({"phase": "FIRING", "sw": {}}, None) == "LOADED"
    assert ls({"phase": "REST", "sw": {}}, None) == "LOADED"            # carriage off its stop: drawn by the contact
    assert ls({"phase": "RESETTING", "sw": {}}, None) == "REST"         # released: the reset runs on
    assert ls({"sw": {"H": 1}}, "REST") == "REST"                       # phase from status when telemetry lacks it
    assert ls({}, None) == "UNKNOWN"


def test_act_set_caps_tensions_at_50_n():
    """D51: tow cap at the dart 50 N (the firmware refuses more)."""
    class Cfg:
        class mission:
            tow_limit_n = 40.0
    a = App.__new__(App)
    a.cfg = Cfg()
    a.target = None
    a._busy = lambda: False
    assert a.act_set("tow_limit_n", 50)["ok"] and a.cfg.mission.tow_limit_n == 50.0
    r = a.act_set("tow_limit_n", 51)
    assert not r["ok"] and "1 to 50" in r["msg"]
    assert not a.act_set("check_n", 55)["ok"]
