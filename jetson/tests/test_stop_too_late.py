"""base-3.0.6, PROTOCOL.md part 3: a STOP less than 0.2 s before the release can come too late. The base then says SWITCH_DISAGREE
"SW_HOME closed while cocked" and stays in that fault until somebody has looked. The page must say "the dart probably flew: go
and look", and Recover dart must lead out of it."""
import time
import types

import pytest

from basesim_transport import find_basesim, start_basesim
from grappstar.app import App, AppConfig
from grappstar.comms.base import BaseError
from grappstar.mission import probably_flew
from mission_harness import Rig

WHY = "SW_HOME closed while cocked"
QUESTION = "Is the dart gone"


@pytest.fixture
def rig(tmp_path):
    r = Rig(tmp_path)
    r.sent = []
    r.base.on_line = lambda d, o: r.sent.append(o) if d == "tx" else None
    yield r
    if r.m.thread and r.m.thread.is_alive():
        r.m.abort("end of the test")
    r.close()


def stop_too_late(r):
    """A mission up to the running fire, STOP, and the shot comes all the same."""
    r.m.start()
    t0 = time.time()
    while r.mb.state != "FIRE":
        assert r.m.running() and time.time() - t0 < 60, (r.m.step, r.m.error)
        time.sleep(0.002)
    r.m.abort("operator STOP")
    r.base.safe_stop()
    with r.mb.lock:
        r.mb.phase, r.mb.cock_deg = "COCKED", 0.0       # the count says drawn, the carriage is at the front
        r.world.dart, r.world.line_m = "free", 3.8
        r.mb.raise_fault("SWITCH_DISAGREE", why=WHY)
    r.m.thread.join(20)
    assert not r.m.thread.is_alive()
    return r.m


def test_which_faults_mean_go_and_look():
    assert probably_flew({"phase": "COCKED", "why": WHY})            # a status reply has no fault code, only the reason
    assert probably_flew({"fault": "SWITCH_DISAGREE", "why": WHY})
    assert probably_flew({"code": "SWITCH_DISAGREE", "why": WHY})
    assert probably_flew({"fault": "SWITCH_DISAGREE", "why": "SW_HOME closed but the saved state is cocked"})      # restart
    for why in ("SW_HOME closed while cocking: look first", "SW_HOME contact chattering", "", None):
        assert not probably_flew({"fault": "SWITCH_DISAGREE", "why": why}), why
    assert not probably_flew({"fault": "STALL", "why": WHY}) and not probably_flew(None)


def test_the_stopped_mission_says_go_and_look_and_recover_brings_it_home(rig):
    m = stop_too_late(rig)
    assert m.state == "ABORTED" and "probably flew" in m.error and "Go and look" in m.error
    assert "spring is DRAWN" not in m.error
    assert not [o for o in rig.sent if o.get("cmd") == "cal"]       # nobody has looked yet
    with pytest.raises(BaseError):
        rig.base.clear()                                            # the base keeps the fault until then
    m.start(recover=True)
    m.thread.join(60)
    asked = [t for t, _ in rig.answers if QUESTION in t]
    assert len(asked) == 1 and "2 m away" in asked[0]
    assert m.state == "DONE", m.error
    assert [o["what"] for o in rig.sent if o.get("cmd") == "cal"] == ["rest"]
    assert not any("DRAWN and can only be emptied by a shot" in t for t, _ in rig.answers)      # no second shot offered
    assert rig.world.dart == "seated"


def test_dart_still_in_it_is_a_bad_switch(rig):
    m = stop_too_late(rig)
    rig.policy[QUESTION] = "Dart is still in it"
    m.start(recover=True)
    m.thread.join(30)
    assert m.state == "ABORTED" and "spring is drawn" in m.error and "Red safety bar" in m.error
    assert "probably flew" not in m.error
    assert not [o for o in rig.sent if o.get("cmd") == "cal"] and rig.mb.state == "FAULT"


@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
def test_the_real_firmware_says_it_like_this():
    proc, b = start_basesim(speed=10)
    try:
        b.cock()
        b.wait_event("READY", timeout=60)
        b.transport.sim("set swStuckClosed 1")          # the contact at the front closes while the launcher is drawn
        t0 = time.time()
        while not probably_flew(b.status()):
            assert time.time() - t0 < 10, b.status()
            time.sleep(0.05)
        assert probably_flew([e for e in b.events(0) if e.get("evt") == "FAULT"][-1])
        with pytest.raises(BaseError, match="STILL_PRESENT"):
            b.clear()
        assert b.cal_rest()["ok"] and b.clear()["ok"] and b.status()["phase"] == "REST" and not probably_flew(b.status())
    finally:
        b.close()


def test_page_and_clear_button(tmp_path):
    import os
    a = App(AppConfig(runs_dir=str(tmp_path)))
    cleared = []
    a.base = types.SimpleNamespace(tel={"fault": "SWITCH_DISAGREE", "phase": "COCKED", "sw": {"H": 1}}, tel_t=time.time(), connected=True,
                                   stop_owed="", link=lambda: {"connected": True}, clear=lambda: cleared.append(1))
    a.dart = types.SimpleNamespace(last=None, stop_owed=False, link=lambda: {"connected": False})
    a.base_status = {"why": WHY, "phase": "COCKED"}
    b = a.status()["base"]
    assert b["flew"] is True and b["launcher"] == "LOADED"         # loaded until somebody has looked
    r = a.act_clear()
    assert not r["ok"] and "probably flew" in r["msg"] and "Recover dart" in r["msg"] and not cleared
    a.base_status = {"why": "SW_HOME contact chattering", "phase": "COCKED"}
    assert a.status()["base"]["look"] and not a.act_clear()["ok"] and not cleared      # drawn and at the front: the base would refuse
    a.base.tel["sw"] = {}
    assert a.status()["base"]["flew"] is False and a.act_clear()["ok"] and cleared
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "grappstar")
    js, desk = open(os.path.join(d, "ui", "static", "app.js")).read(), open(os.path.join(d, "desk.py")).read()
    assert "THE DART PROBABLY FLEW. Go and look." in js and "THE DART PROBABLY FLEW" in desk


@pytest.mark.parametrize("cmd, step", [("auto", "ANCHOR"), ("release", "RELEASE")])
def test_stop_that_overtakes_a_dart_command_still_stops_the_dart(tmp_path, cmd, step):
    """STOP and the mission talk to the dart in two threads. The STOP that came just before /auto left the dart anchoring by itself (found 24 December 2026)."""
    r = Rig(tmp_path, drill_s=60 if cmd == "auto" else 3.4)
    real, sent = getattr(r.dart, cmd), []

    def late(*a, **k):
        if not sent:                                    # what App.act_stop does, while the command is on its way
            r.m.abort("operator STOP")
            r.base.safe_stop()
            assert r.dart.safe_stop(fast=True)
        sent.append(real(*a, **k))
        return sent[-1]

    setattr(r.dart, cmd, late)
    try:
        r.run()
        assert len(sent) == 1 and r.m.state == "ABORTED" and r.m.step == step
        assert r.md.phase not in ("ANCHORING", "RELEASING")
        assert not r.mb.moving()
    finally:
        r.close()
