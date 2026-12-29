"""Messages between the rover computer and the dart that come late, twice, in the wrong order or not at all."""
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from grappstar.comms.dart import Dart, DartError, DartPoller
from grappstar.comms.mock_dart import MockDart
from grappstar.mission import Mission, MissionConfig, StepFailed
from mission_harness import Rig


class Line:
    """A bad radio between a client and a dart: the dart gets every request at once and acts, bad(path) says what happens to
    the answer: a number = it comes that many seconds late, "lost" = never."""

    def __init__(self, host):
        self.bad, line = (lambda path: 0.0), self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                what = line.bad(self.path)
                try:
                    with urllib.request.urlopen(f"http://{host}{self.path}", timeout=5) as r:
                        code, body = r.status, r.read()
                except urllib.error.HTTPError as e:
                    code, body = e.code, e.read()
                if what == "lost":
                    time.sleep(3.0)
                    return
                time.sleep(what)
                try:
                    self.send_response(code)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:
                    pass
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.host = f"127.0.0.1:{self.srv.server_address[1]}"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class Quiet:
    """A mission log that writes nothing."""
    def __getattr__(self, name):
        return lambda *a, **k: None


@pytest.fixture
def md():
    m = MockDart().start()
    yield m
    m.stop()


@pytest.fixture
def line(md):
    x = Line(md.host)
    yield x
    x.close()


@pytest.fixture
def make(tmp_path):
    rigs = []

    def f(**kw):
        rigs.append(Rig(tmp_path, **kw))
        return rigs[-1]
    yield f
    for r in rigs:
        if r.m.thread and r.m.thread.is_alive():
            r.m.abort("end of the test")
        r.close()


# ------------------------------------------------------------------ an answer from before the command
@pytest.mark.parametrize("before, command, phase, seq", [
    ("aborted", "auto", "ANCHORED", None),          # said "aborted", and nobody stopped the drills, which had just begun
    ("released", "release", "IDLE", "released")])   # said "released" at the start of the release: the winch pulls next
def test_a_status_from_before_the_command_does_not_end_the_wait(md, line, before, command, phase, seq):
    md.seq, md.scale = before, 2.0
    d = Dart(line.host)
    first = [0.5]
    line.bad = lambda path: first.pop() if path == "/status" and first else 0.0
    threading.Thread(target=d.status, daemon=True).start()      # the poller asks, the dart answers, the answer is slow
    time.sleep(0.1)
    getattr(d, command)()
    s = d.wait_phase(phase, 10, want_seq=seq, restart_fails=True)
    assert md.seq_t0 is None and s["seq"] == md.seq, f"/{command} was taken for finished, the dart is at {md.seq!r}"


def test_answers_in_the_wrong_order_are_not_a_restart(md, line):
    """A slow answer comes in after a newer one: the dart's clock seems to jump back."""
    md.drill_s = 5.0
    d = Dart(line.host)
    d.status()
    n = [0]

    def bad(path):
        n[0] += path == "/status"
        return 0.9 if path == "/status" and n[0] % 4 == 1 else 0.0
    line.bad = bad
    p = DartPoller(d).start()
    try:
        d.auto()
        assert d.wait_phase("ANCHORED", 10, restart_fails=True)["phase"] == "ANCHORED"
    finally:
        p.stop()


# ------------------------------------------------------------------ the dart restarts between two messages
@pytest.mark.parametrize("up_s", [30.0, 4.0])
def test_a_restart_before_the_first_answer_of_the_wait_is_seen(md, up_s):
    """The motors start, the plug bounces, no status in between. The dart is IDLE and stays so: say it now, not after 260 s.
    up_s 4: on again longer than it had been on before, so its clock alone does not go back."""
    md.t_boot -= up_s
    d = Dart(md.host, timeout=0.3, retries=0)
    d.status()
    d.auto()
    md.reboot("poweron")
    if up_s < 9:                             # it runs again, but the WiFi needs longer
        md.gap_until = time.time() + 5.0
    with pytest.raises(DartError, match="restarted"):
        d.wait_phase("ANCHORED", 9.0, restart_fails=True)


def test_a_restart_at_the_impact_that_nobody_heard_is_seen_before_the_anchor(make):
    """The plug lets go at the impact and takes the dart's WiFi with it, until the time for the landing (10 s, here 2 s)
    is over. The program must still fold the arms first (as after a restart it saw), else the anchor ends in "cannot say" and 5 N."""
    r = make()
    r.md.t_boot -= 60.0                      # on for a while: this pretend dart runs its clock 20 times too fast
    r.m.cfg.land_timeout_s = 2.0

    def land():
        r.md.reboot("brownout")
        r.md.gap_until = time.time() + 3.5
        r.world.dart, r.world.loose_m = "free", r.loose_m
    r._land = land
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert m.shot["landing_sources"] == ["operator"]
    assert [p for _, p, _ in r.md.requests if p in ("/auto", "/release")] == ["/release", "/auto", "/release"]
    assert not [t for t, _ in r.answers if "or pull gently" in t]


# ------------------------------------------------------------------ the WiFi is away for two seconds
class GentleBase:
    """Only the base's gentle wind-in: feels the line after 4 s, and ends it itself after 1.5 s without a word (PROTOCOL.md)."""
    tel = {"state": "IDLE", "phase": "REST", "line_m": 3.0, "sw": "H"}

    def __init__(self):
        self.t0 = self.word = 0.0
        self.end = None

    def event_mark(self):
        return 0

    def creep(self, slack=None, max_n=None):
        now = time.monotonic()
        if slack is not None:
            self.t0, self.end = now, None
        elif now - self.word > 1.5:
            self.end = self.end or "host silent"
        self.word = now

    def events(self, mark):
        if not self.end and time.monotonic() - self.t0 > 4.0:
            self.end = "tension"
        return [{"evt": "CREEP", "why": self.end, "wound_m": 0.1, "tension_n": 5.0}] if self.end else []


def test_a_short_wifi_gap_in_a_gentle_tow_does_not_condemn_the_anchor(md):
    """The gentle wind-in lives on a word every 1.5 s. The question "does the anchor move?" must not hold that up."""
    md.seq = "anchored"
    d = Dart(md.host, timeout=1.0)                              # as in the App
    p = DartPoller(d).start()
    m = Mission(GentleBase(), d, {}, None, Quiet())
    m.shot["pull_cap_n"] = 5.0
    threading.Timer(0.5, lambda: setattr(md, "gap_until", time.time() + 2.5)).start()
    try:
        assert m.take_up(5.0, moving=True, rover_moved=True)["evt"] == "LIMIT"
    finally:
        p.stop()


def test_a_silent_dart_that_anchors_by_itself_is_not_pulled(make):
    """It was told to anchor on landing. "Retrieve and reshoot" while its WiFi is away: nobody knows, so no pull before the release."""
    r = make(verdict="NO_GO", cfg=MissionConfig(auto_anchor_on_landing=True))
    pulls = []
    r.base.on_line = lambda d, o: pulls.append((r.md.phase, o["max_n"])) if o.get("until") == "seated" else None

    def verdict(p):
        if not pulls and not r.md.gap_until:
            r.md.gap_until = time.time() + 2.5
            return "Retrieve and reshoot"
        return "Abort"
    r.policy["Landing zone:"] = verdict
    r.policy["Dart is home"] = "Abort"
    r.policy["dart unreachable for release"] = "Retry"
    r.policy["RETRIEVE failed"] = "Abort"
    r.run(120)
    assert pulls and pulls[0][0] != "ANCHORED", f"pulled at (dart phase, N): {pulls}"


def test_a_jerk_of_the_anchor_between_two_answers_stops_the_tow(make):
    """`moving` is true only while the dart shakes (from 0.2 s on). When that falls between two answers, the dart still says
    afterwards that it is no longer surely in: the round must not pull on to its limit."""
    r = make()
    r.dart.auto()
    assert r.dart.wait_phase("ANCHORED", 10)["ground"] == "in"
    r.md.gap_until = time.time() + 0.6                          # it jerks now, and nobody hears it
    r.md.ground, r.md.ground_why = "not_sure", "it moved when it was pulled"
    with pytest.raises(StepFailed, match="MOVING"):
        r.m._wait_limit_watching_anchor(r.base.event_mark(), 4.0)
    r.m.shot["pull_cap_n"] = 5.0                                # a gentle pull on a dart that was never sure: goes on
    assert not r.m._anchor_moving()


def test_a_dart_that_anchored_by_itself_and_restarted_is_released_first(make):
    """Told to anchor on landing, it did, then its plug bounced: it says IDLE and knows nothing. The program must remember."""
    r = make(verdict="NO_GO", cfg=MissionConfig(auto_anchor_on_landing=True))
    pulls = []
    r.base.on_line = lambda d, o: pulls.append((r.world.dart, o["max_n"])) if o.get("until") == "seated" else None

    def verdict(p):
        if pulls:
            return "Abort"
        while r.world.dart != "anchored":
            time.sleep(0.01)
        r.md.reboot("poweron")
        time.sleep(0.5)
        return "Retrieve and reshoot"
    r.policy["Landing zone:"] = verdict
    r.policy["Dart is home"] = "Abort"
    r.policy["RETRIEVE failed"] = "Abort"
    r.run(120)
    assert pulls and pulls[0][0] != "anchored", f"pulled at (dart, N): {pulls}"
