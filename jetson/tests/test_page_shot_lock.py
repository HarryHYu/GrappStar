"""The operator page after a fire whose shot nobody saw: the same lock as the console (comms/shot_lock.py). Every command that moves or
clears is refused, from every button and from the mission, until a person has said twice that the sled is at the front."""
import time
import types

import pytest

from basesim_transport import find_basesim, start_basesim
from grappstar.app import App, AppConfig
from grappstar.comms.base import BaseError
from grappstar.comms.shot_lock import ShotLock
from grappstar.mission import AT_FRONT, look_first
from mission_harness import Rig

GONE, TWICE = "Is the dart gone", "Say it a second time"
MOVES = ("clear", "cock", "arm", "fire", "jog", "reel", "tow", "retrieve", "creep", "cal")
ENDS = {"one spring": ("BAD_STATE", "fire cycle took too long"), "two springs": ("OVERCURRENT", "wiper over 5.0 A"),
        "three springs": ("BAD_STATE", "no release seen (SW_HOME did not close)")}


@pytest.fixture
def rig(tmp_path):
    r = Rig(tmp_path)
    r.lock = ShotLock(r.base).guard()
    r.sent = []
    r.base.on_line = lambda d, o: r.sent.append(o) if d == "tx" else None
    yield r
    if r.m.thread and r.m.thread.is_alive():
        r.m.abort("end of the test")
    r.close()


def until(cond, s=10):
    t0 = time.time()
    while not cond():
        assert time.time() - t0 < s
        time.sleep(0.01)


def moved(r, n=0):
    return [o["cmd"] for o in r.sent[n:] if o.get("cmd") in MOVES]


def missing_shot(r, code, why, home=False):
    """fire was sent, no shot was seen. home: the sled is at the front after all."""
    r.base.cock()
    r.base.wait_event("READY", timeout=30)
    r.base.fire(r.base.arm())
    assert r.lock.why
    with r.mb.lock:
        r.mb.phase, r.mb.op = "COCKED", None
        r.mb.cock_deg = 0.0 if home else r.mb.cock_deg
        r.mb.seated_at_cock = r.mb.cock_known = False
        if home:
            r.world.dart, r.world.line_m = "free", 3.0
        r.mb.raise_fault(code, why=why)
    until(lambda: (r.base.tel or {}).get("state") == "FAULT")


def recover(r):
    r.m.start(recover=True)
    r.m.thread.join(90)
    assert not r.m.thread.is_alive(), r.answers[-3:]
    return r.m


@pytest.mark.parametrize("end", list(ENDS))
def test_every_move_is_refused_and_not_sent(rig, end):
    missing_shot(rig, *ENDS[end])
    n = len(rig.sent)
    b = rig.base
    for f in (b.clear, b.cock, b.arm, lambda: b.fire(1), lambda: b.jog(-1), b.reel, b.tow, b.retrieve, b.creep, b.cal_rest, b.cal_seated):
        with pytest.raises(BaseError, match="NO_SHOT_SEEN"):
            f()
    assert not moved(rig, n)
    assert b.status()["ok"] and b.stop()["ok"]
    assert look_first(b.status(), b.tel)[0] == "unseen"


@pytest.mark.parametrize("end", list(ENDS))
def test_dart_still_in_it_leads_to_the_emergency_words(rig, end):
    missing_shot(rig, *ENDS[end])
    n = len(rig.sent)
    rig.policy[GONE] = "Dart is still in it"
    for _ in range(2):                          # pressed again: the same question, never a shot
        m = recover(rig)
        assert m.state == "ABORTED" and "EMERGENCY CARD, box 4" in m.error and "yellow plug out" in m.error
        assert "Recover dart offers it" not in m.error
    assert not moved(rig, n) and rig.lock.why
    assert not any("Fire" in c for _, c in rig.answers)


def test_one_tap_is_not_enough(rig):
    missing_shot(rig, *ENDS["two springs"], home=True)
    n = len(rig.sent)
    rig.policy[TWICE] = "No, I am not sure"
    m = recover(rig)
    assert [c for _, c in rig.answers[-2:]] == [AT_FRONT, "No, I am not sure"]
    assert m.state == "ABORTED" and "EMERGENCY CARD" in m.error and not moved(rig, n) and rig.lock.why


def test_said_twice_it_goes_on(rig):
    missing_shot(rig, *ENDS["two springs"], home=True)
    n = len(rig.sent)
    m = recover(rig)
    assert m.state == "DONE", m.error
    asked = [t for t, _ in rig.answers]
    assert sum(GONE in t for t in asked) == 1 and sum(TWICE in t for t in asked) == 1
    assert moved(rig, n)[:2] == ["cal", "clear"] and "fire" not in moved(rig, n)
    assert not rig.lock.why and not rig.lock.seen and rig.world.dart == "seated"


def test_the_lever_at_the_front_says_no(rig):
    """Said twice, but the sled is not there: the launcher refuses it, and the lock is shut again."""
    missing_shot(rig, *ENDS["three springs"])
    n = len(rig.sent)
    m = recover(rig)
    assert m.state == "ABORTED" and "contact does not say so" in m.error
    assert moved(rig, n) == ["cal"] and rig.lock.why


def test_stop_during_the_fire_locks_as_well(rig):
    rig.m.start()
    until(lambda: rig.mb.state == "FIRE", 60)
    rig.m.abort("operator STOP")
    rig.base.safe_stop()
    rig.m.thread.join(20)
    assert rig.lock.why and rig.m.state == "ABORTED" and "Go and look" in rig.m.error and "offers it" not in rig.m.error
    n = len(rig.sent)
    rig.policy[GONE] = "Dart is still in it"
    assert recover(rig).state == "ABORTED" and not moved(rig, n)


def test_a_good_mission_never_sees_the_lock(rig):
    m = rig.run(90)
    assert m.state == "DONE", m.error
    assert not rig.lock.why and not any(GONE in t for t, _ in rig.answers)


def test_wiper_over_its_limit_counts_only_with_the_launcher_drawn():
    for phase, kind in (("COCKED", "unseen"), ("FIRING", "unseen"), ("REST", ""), ("COCKING", "")):
        assert look_first({"why": "wiper over 5.0 A", "phase": phase})[0] == kind, phase


# ------------------------------------------------ the buttons of the page
def app(tmp_path, tel, status):
    a = App(AppConfig(runs_dir=str(tmp_path)))
    a.sent = []

    def cmd(name, *x, **kw):
        a.sent.append(name)
        return {"ok": True}
    b = types.SimpleNamespace(tel=tel, tel_t=time.time(), connected=True, stop_owed="", link=lambda: {"connected": True}, cmd=cmd,
                              add_evt_callback=lambda cb: None)
    b.clear, b.cock = (lambda: b.cmd("clear")), (lambda: b.cmd("cock"))
    b.jog, b.retrieve = (lambda *x: b.cmd("jog")), (lambda **k: b.cmd("retrieve"))
    a.base, a.base_status = b, status
    a.dart = types.SimpleNamespace(last=None, stop_owed=False, link=lambda: {"connected": False})
    ShotLock(b).guard()
    return a


@pytest.mark.parametrize("fault", ["OVERCURRENT", ""])
def test_the_buttons(tmp_path, fault):
    """Also without a fault: a STOP or a clear of another program took it away, the launcher may even say READY."""
    a = app(tmp_path, {"phase": "COCKED", "state": "FAULT" if fault else "READY", "fault": fault, "sw": {}},
            {"why": "wiper over 5.0 A", "phase": "COCKED"})
    a.base.shot_lock.shut("fire was sent and no shot was seen")
    for name, args in (("clear", {}), ("cock", {}), ("retrieve", {}), ("jog", {"dir": -1}), ("jog", {"dir": 1}), ("start", {})):
        r = a.action(name, args)
        assert not r["ok"] and "Recover dart" in r["msg"], (name, r)
    assert not a.sent and a.mission is None
    b = a.status()["base"]
    assert b["look"] and b["launcher"] == "LOADED"
    a.base.tel = {"phase": "REST", "state": "IDLE", "sw": {"H": 1}}
    assert a.status()["base"]["launcher"] == "NOT_KNOWN_SAFE"
    a.base.shot_lock.open()
    assert a.status()["base"]["launcher"] == "REST" and not a.status()["base"]["look"]


def test_clear_fault_waits_for_the_look_without_a_lock_file(tmp_path):
    """Two springs, shot by another program: only the reason tells it."""
    a = app(tmp_path, {"phase": "COCKED", "state": "FAULT", "fault": "OVERCURRENT", "sw": {}}, {"why": "wiper over 5.0 A", "phase": "COCKED"})
    assert not a.base.shot_lock.why
    r = a.action("clear")
    assert not r["ok"] and "Go and look" in r["msg"] and not a.sent


def test_the_page_finds_the_lock_of_the_console(tmp_path):
    a = app(tmp_path, {}, {})
    a.base.shot_lock.shut("x")
    b = app(tmp_path, {"phase": "REST", "state": "IDLE", "sw": {"H": 1}}, {})
    assert not b.action("cock")["ok"] and not b.sent


def test_the_simulator_leaves_no_file():
    import os
    from grappstar.comms.shot_lock import default_path
    b = types.SimpleNamespace(tel={}, cmd=lambda n, **k: {"ok": True}, add_evt_callback=lambda cb: None)
    k = ShotLock(b, "").guard()
    b.cmd("fire", token=1)
    assert k.why and not os.path.exists(default_path())
    k.open()


@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
def test_the_real_firmware_opens_it_with_reset():
    proc, b = start_basesim(speed=10)
    try:
        k = ShotLock(b).guard()
        b.cock()
        b.wait_event("READY", timeout=60)
        b.fire(b.arm())
        with pytest.raises(BaseError, match="NO_SHOT_SEEN"):
            b.clear()
        b.wait_event("RESET", timeout=60)
        until(lambda: not k.why)
        assert b.clear()["ok"]
    finally:
        b.close()
