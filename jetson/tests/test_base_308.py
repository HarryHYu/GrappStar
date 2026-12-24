"""base-3.0.8 (firmware/base/PROTOCOL.md section 10): what the launcher program does differently, in the simulated base and on the
operator's side: nobody is told that the launcher is empty before it says so, and every case where nobody knows whether the
spring is drawn ends in a question that a person answers after looking."""
import json
import time
import types

import pytest

from basesim_transport import find_basesim, start_basesim
from grappstar.app import App, AppConfig
from grappstar.comms.base import BaseError
from grappstar.mission import Aborted, base_err_text, look_first, seat_stuck
from mission_harness import Rig


@pytest.fixture
def rig(tmp_path):
    r = Rig(tmp_path)
    r.sent = []
    r.base.on_line = lambda d, o: r.sent.append(o) if d == "tx" else None
    yield r
    if r.m.thread and r.m.thread.is_alive():
        r.m.abort("end of the test")
    r.close()


def until(fn, t=20.0):
    t0 = time.time()
    while not fn():
        assert time.time() - t0 < t
        time.sleep(0.005)


def fault(b, why, t=20.0):
    until(lambda: (b.tel or {}).get("state") == "FAULT", t)
    st = b.status()
    assert st["why"].startswith(why[:30]), st
    return st


# ------------------------------------------------ the simulated base
def test_current_reading_at_rest_over_half_an_ampere_lets_nothing_run(rig):
    rig.mb.idle_amps = 0.4
    rig.base.jog(-1, ms=50)
    until(lambda: rig.mb.state == "IDLE")
    rig.mb.idle_amps = 0.6
    with pytest.raises(BaseError) as e:
        rig.base.cock()
    assert e.value.err == "CURRENT_SENSOR" and "current board" in base_err_text(e.value)


def test_fire_stopped_at_full_draw_needs_somebody_to_look(rig):
    b, mb = rig.base, rig.mb
    b.cock()
    b.wait_event("READY", timeout=30)
    b.fire(b.arm())
    until(lambda: mb.cock_deg >= 425.0 or mb.phase == "RESETTING")
    b.stop()
    assert mb.phase == "COCKED", "stopped too late for this test"
    m = b.event_mark()
    b.cock()                                         # winds the line in again
    b.wait_event("READY", timeout=30, since=m)
    with pytest.raises(BaseError, match="NOT_SEATED"):
        b.arm()
    b.cal_seated()
    assert b.arm()


@pytest.mark.parametrize("line", [b'{"id":1,"cmd":"stop"', b'STOP', b'{"id":1,"cmd":"STOP"}', b'{"id":2,"cmd":"tow"{"id":3,"cmd":"stop"}'])
def test_a_damaged_stop_stops(rig, line):
    rig.base.cock()
    until(lambda: rig.mb.state == "COCK")
    r = json.loads(rig.mb.handle_line(line))
    assert r["ok"] is False and rig.mb.state == "IDLE"


@pytest.mark.parametrize("line", [b'{"id":1,"cmd":"get","key":"cock_stop_deg"}', b'{"id":1,"cmd":"set","key":"cock_stop_deg","val":1}', b'{"id":1,"cmd":"sta'])
def test_other_lines_do_not(rig, line):
    rig.base.cock()
    until(lambda: rig.mb.state == "COCK")
    rig.mb.handle_line(line)
    assert rig.mb.state == "COCK"


def test_our_own_lines_never_stop_by_accident(rig):
    """status, set and get lines go out all the time, also with keys and steps that have "stop" in them."""
    rig.base.cock()
    until(lambda: rig.mb.state == "COCK")
    for _ in range(5):
        rig.base.status()
        rig.base.cmd("get", key="cock_stop_deg", check=False)
        rig.base.ping()
    assert rig.mb.state == "COCK"


def test_stuck_front_contact_ends_forward_jogs(rig):
    rig.mb.home_stuck = True
    for _ in range(400):
        if rig.base.cmd("jog", dir=1, ms=1500, check=False).get("err") == "FAULTED":
            break
        time.sleep(0.01)
    st = fault(rig.base, "SW_HOME never opened: may be DRAWN, look")
    assert st["phase"] == "COCKED" and look_first(st)[0] == "front"


def test_lever_that_never_opened_is_not_a_dart(rig):
    """After a shot with the lever stuck: cock refuses, retrieve refuses while the line is out, and the words say which lever."""
    b, mb = rig.base, rig.mb
    b.cock()
    b.wait_event("READY", timeout=30)
    mb.seat_stuck = True
    m = b.event_mark()
    b.fire(b.arm())
    b.wait_event("RESET", timeout=30, since=m)
    with pytest.raises(BaseError) as e:
        b.cock()
    assert e.value.err == "NOT_SEATED" and "lever" in base_err_text(e.value)
    b.set("line_m", 3.0)
    until(lambda: seat_stuck(b.tel))
    with pytest.raises(BaseError) as e:
        b.retrieve()
    assert e.value.err == "SWITCH_DISAGREE" and "stuck" in base_err_text(e.value)
    b.set("line_m", 0.5)
    b.retrieve()                                     # close by it is believed


# ------------------------------------------------ the mission
def test_mission_does_not_take_a_stuck_lever_for_a_dart_at_home(rig):
    """The old program ended "DONE: dart home" with the dart still lying outside."""
    seen = []

    def stuck(e):
        if e.get("evt") == "FIRED":
            rig.mb.seat_stuck = True
    rig.base.add_evt_callback(stuck)

    ask0 = rig.m.ask

    def ask(q, choices, **k):
        if "is the dart in the launcher?" in q:
            return "Dart is outside"
        if "lever" in q and "Free it by hand" in q:
            seen.append(1)
            rig.mb.seat_stuck = False
            return "Retry"
        return ask0(q, choices, **k)
    rig.m.ask = ask
    m = rig.run(120)
    assert m.state != "DONE"                        # nothing was ever towed (the lever sticks again after every shot)
    assert seen and rig.world.dart == "seated"


def test_fault_right_after_fired_is_not_a_flight(rig):
    """The motor still pulls after FIRED: the contact lied. The launcher counts as loaded and nobody is sent to the dart."""
    with rig.mb.lock:
        rig.mb.phase, rig.mb.cock_deg = "COCKED", 430.0
        rig.mb.raise_fault("SWITCH_DISAGREE", why="SW_HOME closed but the spring still pulls")
    until(lambda: (rig.base.tel or {}).get("state") == "FAULT")
    rig.m.shot["t_fire"] = time.time()
    with pytest.raises(Aborted, match="counts as loaded"):
        rig.m.wait_landing()
    assert not rig.answers


@pytest.mark.parametrize("answer,state,cal", [("I looked: the sled is at the front", "DONE", ["rest"]), ("It is drawn", "ABORTED", [])])
def test_recover_asks_what_a_person_sees(rig, answer, state, cal):
    with rig.mb.lock:
        rig.mb.phase, rig.mb.cock_deg = "COCKED", 0.0
        rig.world.dart, rig.world.line_m = "free", 3.0
        rig.mb.raise_fault("SWITCH_DISAGREE", why="SW_HOME never opened: may be DRAWN, look")
    until(lambda: (rig.base.tel or {}).get("state") == "FAULT")
    rig.policy["Does the carriage rest at the front"] = answer
    rig.m.start(recover=True)
    rig.m.thread.join(60)
    assert rig.m.state == state, rig.m.error
    assert [o["what"] for o in rig.sent if o.get("cmd") == "cal"] == cal
    if state == "ABORTED":
        assert "Red safety bar" in rig.m.error and "EMERGENCY CARD" in rig.m.error and rig.mb.state == "FAULT"


def test_swapped_motor_wires_end_the_mission_with_what_to_do(rig):
    rig.mb.wires_swapped = True
    rig.world.dart, rig.world.line_m = "free", 3.0
    rig.base.retrieve()
    fault(rig.base, "SW_HOME opened while winding: motor wires?")
    n = len(rig.sent)
    rig.m.start(recover=True)
    rig.m.thread.join(30)
    assert rig.m.state == "ABORTED" and "swap the two motor wires" in rig.m.error and "red safety bar" in rig.m.error
    assert not [o for o in rig.sent[n:] if o.get("cmd") in ("cock", "fire", "arm", "retrieve", "tow", "creep", "jog", "cal", "clear")]


def test_unseen_shot_with_the_dart_still_in_it_is_never_fired_again(rig):
    """ "no release seen": the sled may hang on the tight line. No button helps then: the page gives the emergency words, not a shot."""
    b, mb = rig.base, rig.mb
    b.cock()
    b.wait_event("READY", timeout=30)
    with mb.lock:
        mb.seated_at_cock = mb.cock_known = False
        mb.raise_fault("BAD_STATE", why="no release seen (SW_HOME did not close)")
    until(lambda: (b.tel or {}).get("state") == "FAULT")
    rig.policy["Is the dart gone"] = "Dart is still in it"
    n = len(rig.sent)
    rig.m.start(recover=True)
    rig.m.thread.join(90)
    assert rig.m.state == "ABORTED" and "EMERGENCY CARD, box 4" in rig.m.error and "Recover dart offers it" not in rig.m.error
    assert not [o for o in rig.sent[n:] if o.get("cmd") in ("cal", "clear", "cock", "arm", "fire", "jog", "retrieve")]
    assert not any("Fire it now" in t for t, _ in rig.answers)


# ------------------------------------------------ the page
def _app(tmp_path, tel, status=None):
    a = App(AppConfig(runs_dir=str(tmp_path)))
    a.cleared = []
    a.base = types.SimpleNamespace(tel=tel, tel_t=time.time(), connected=True, stop_owed="", link=lambda: {"connected": True},
                                   clear=lambda: a.cleared.append(1))
    a.dart = types.SimpleNamespace(last=None, stop_owed=False, link=lambda: {"connected": False})
    a.base_status = status or {}
    return a


def test_page_does_not_call_the_launcher_safe_between_fired_and_reset(tmp_path):
    a = _app(tmp_path, {"phase": "RESETTING", "state": "FIRE", "sw": {"H": 1}})
    assert a.status()["base"]["launcher"] == "NOT_KNOWN_SAFE"
    a.base.tel = {"phase": "REST", "state": "IDLE", "sw": {"H": 1}}
    assert a.status()["base"]["launcher"] == "REST"


@pytest.mark.parametrize("code,why", [("SWITCH_DISAGREE", "SW_HOME never opened: may be DRA"), ("SWITCH_DISAGREE", "SW_HOME closed but the spring st"),
                                      ("SWITCH_DISAGREE", "SW_HOME opened while winding: mo"), ("BAD_STATE", "no release seen (SW_HOME did not"),
                                      ("STALL", "wiper stalled")])
def test_page_says_go_and_look_and_clear_does_not_hide_it(tmp_path, code, why):
    a = _app(tmp_path, {"fault": code, "state": "FAULT", "phase": "COCKED", "sw": {"H": 1}}, {"why": why, "phase": "COCKED"})
    b = a.status()["base"]
    assert b["look"] and not b["flew"] and b["launcher"] == "LOADED"
    r = a.act_clear()
    assert not r["ok"] and "Recover dart" in r["msg"] and not a.cleared


def test_a_normal_fault_can_still_be_cleared(tmp_path):
    for tel, st in (({"fault": "STALL", "state": "FAULT", "phase": "REST", "sw": {"H": 1}}, {"why": "wiper stalled", "phase": "REST"}),
                    ({"fault": "STALL", "state": "FAULT", "phase": "COCKED", "sw": {}}, {"why": "wiper stalled", "phase": "COCKED"}),
                    ({"fault": "BAD_STATE", "state": "FAULT", "phase": "REST", "sw": {"H": 1}}, {"why": "fire cycle took too long", "phase": "REST"})):
        a = _app(tmp_path, tel, st)
        assert not a.status()["base"]["look"] and a.act_clear()["ok"] and a.cleared


# ------------------------------------------------ the real program
@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
@pytest.mark.parametrize("stop", ['{"id":9,"cmd":"stop"', "STOP"])
def test_the_real_firmware_obeys_a_damaged_stop(stop):
    proc, b = start_basesim(speed=5)
    try:
        b.cock()
        until(lambda: (b.tel or {}).get("state") == "COCK")
        b.transport.write((stop + "\n").encode())
        until(lambda: (b.tel or {}).get("state") == "IDLE", 5)
    finally:
        b.close()


@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
def test_the_real_firmware_with_a_stuck_front_contact():
    proc, b = start_basesim(speed=8)
    try:
        b.transport.sim("set swStuckClosed 1")
        time.sleep(0.1)
        b.cock()
        until(lambda: (b.tel or {}).get("state") == "FAULT", 30)
        kind, text = look_first(b.status(), b.tel)
        assert kind == "front" and "contact" in text, b.status()
    finally:
        b.close()
