"""Round 7, one lens: timing. Answers that come late, two threads at the same moment, a restart seen too late."""
import json
import threading

from grappstar.comms.dart import Dart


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
