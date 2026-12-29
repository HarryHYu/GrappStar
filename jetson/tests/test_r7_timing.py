"""Round 7, one lens: timing. Answers that come late, two threads at the same moment, a restart seen too late."""
import json
import threading

import pytest

from grappstar.comms.base import BaseDisconnected
from grappstar.comms.dart import Dart, DartError
from mission_harness import Rig


class SlowDart(Dart):
    """The client with a scripted dart in place of the WiFi. on[path] = a function that gives the reply (it may wait)."""

    def __init__(self, on):
        super().__init__("dart.test")
        self.on, self.sent = on, []

    def _get(self, path, timeout=None, retries=None):
        self.sent.append(path)
        f = self.on.get(path)
        return f() if f else "ok"


def test_a_status_from_before_the_command_does_not_end_the_wait():
    """The poller asked /status, the dart wrote "aborted", and that reply got through the WiFi only after /auto was
    accepted. The wait on the new anchor must not take it for the end of the new anchor."""
    new = threading.Event()             # /auto was accepted
    late = threading.Event()            # the old reply gets through now
    asked = threading.Event()

    def status():
        if new.is_set():
            return json.dumps({"phase": "ANCHORED", "seq": "anchored", "t_ms": 9000, "event": "anchored"})
        asked.set()
        late.wait(3.0)
        return json.dumps({"phase": "IDLE", "seq": "aborted", "t_ms": 5000, "event": "stop: sequence aborted"})

    d = SlowDart({"/status": status})
    th = threading.Thread(target=d.status, daemon=True)     # the poller
    th.start()
    assert asked.wait(2.0)
    d.auto()
    new.set()
    seen = []

    def old_reply_arrives(*_):          # the first thing the wait does
        late.set()
        th.join(2.0)
        return False
    cancel = threading.Event()
    cancel.is_set = old_reply_arrives
    s = d.wait_phase("ANCHORED", 5.0, poll=0.05, cancel=cancel, on_poll=seen.append)
    assert s["phase"] == "ANCHORED" and [x["seq"] for x in seen if x] == ["anchored"]


def test_a_new_stop_is_not_taken_for_answered_by_the_reply_to_an_old_one():
    """An owed STOP is on its way (the poller). The dart takes it, its reply is slow. Meanwhile a release starts and a
    second STOP does not get through: that one is still owed when the first reply comes in."""
    slow, went = threading.Event(), threading.Event()
    n = []

    def stop():
        n.append(1)
        if len(n) == 1:
            went.set()
            slow.wait(3.0)              # the reply to the owed stop
            return "ok"
        raise DartError("no answer")    # the new STOP does not get through

    d = SlowDart({"/stop": stop})
    d.stop_owed = True
    th = threading.Thread(target=d.pay_stop, daemon=True)
    th.start()
    assert went.wait(2.0)
    assert d.safe_stop(fast=True) is False and d.stop_owed
    slow.set()
    th.join(2.0)
    assert d.stop_owed, "the new STOP was forgotten: nobody sends it again"


def test_a_restart_at_the_impact_is_found_although_the_wifi_comes_back_late(tmp_path):
    """The dart restarts in the landing and its WiFi is back only after the line said "landed". The mission still has to know
    that the dart forgot where its arms are: it folds them before the anchor, as it does when it sees the restart at once."""
    r = Rig(tmp_path)
    real, gone = r.dart._get, []

    def land():
        gone.append(1)
        r.md.reboot("brownout")
        r.world.dart = "free"
    r._land = land

    def get(path, timeout=None, retries=None):
        if gone and r.m.step in ("FIRE", "FLIGHT"):
            raise DartError("no answer")
        return real(path, timeout, retries)
    r.dart._get = get
    try:
        m = r.run(120)
        paths = [p for _, p, _ in r.md.requests]
        first = [p for p in paths if p in ("/auto", "/release")][0]
        assert first == "/release", "the anchor started with arms that the dart knows nothing about"
        assert m.state == "DONE" and not m.shot.get("pull_cap_n"), m.error
    finally:
        r.close()


def test_the_check_pull_is_not_judged_on_old_telemetry(tmp_path):
    """The launcher's data stops coming right after the test pull is reached (its USB hangs, the port stays open). Two looks at
    the same old line say "the line stands still": nobody has seen whether the anchor held."""
    r = Rig(tmp_path)
    real, after, back = r.base._handle_line, [], []

    def line(raw):
        o = json.loads(raw) if raw.strip().startswith(b"{") else {}
        if r.m.step == "CHECK" and (o.get("evt") == "LIMIT" or (after and "tel" in o and "id" not in o)):
            after.append(1)
            if len(after) > 3 and not back:     # the pull is reached, two lines more, then nothing
                return
        real(raw)
    r.base._handle_line = line
    said = []

    def failed(p):
        back.append(1)                  # the data is back
        said.append(p.text)
        return "Abort"
    r.policy["CHECK failed"] = failed
    r.policy["CHECK stopped"] = failed
    try:
        m = r.run(120)
        assert not (m.shot.get("check") or {}).get("held"), "the check counts although no data came during it"
        assert said and "telemetry" in said[0], said
    finally:
        r.close()


@pytest.mark.parametrize("lost", ["k_n_per_a", "tension_cal"])
def test_a_launcher_that_does_not_answer_is_not_called_uncalibrated(tmp_path, lost):
    """The power goes just when the tow begins (seen in systest power_hold). "Not calibrated, calibrate it" sends the student to
    the wrong repair: nobody could ask."""
    r = Rig(tmp_path)
    real, said = r.base.get, []

    def get(key, *a, **k):
        if r.m.step == "TOW" and key == lost and not said:
            raise BaseDisconnected("base not connected")
        return real(key, *a, **k)
    r.base.get = get

    def failed(p):
        said.append(p.text)
        return "Retry"
    r.policy["TOW failed"] = failed
    r.policy["TOW refused"] = failed
    try:
        m = r.run(120)
        assert said and "calibrat" not in said[0] and "does not answer" in said[0], said
        assert m.step == "DONE", m.step
    finally:
        r.close()
