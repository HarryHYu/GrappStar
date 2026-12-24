"""The phone that pressed the last button goes away (locked, WiFi, battery) while a motor turns: everything stops, the line is held, and it asks. Pretend parts."""
import http.client
import json
import threading
import time

import pytest

import mission_harness as H
import stop_bench as B
from grappstar import app as app_mod
from grappstar.ui.server import make_server


@pytest.fixture
def rig(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "SCALE", 6.0)
    monkeypatch.setattr(app_mod, "GONE_S", 0.6)
    r = H.Rig(tmp_path, drill_s=20)
    a = B.make_app(r, tmp_path)
    r.app, r.there = a, True
    end = threading.Event()

    def page():                                     # the page of phone A asks for the status, as long as it is there
        while not end.wait(.05):
            if r.there:
                a.page_seen("A")
    a.page_seen("A")
    a.operator = "A"
    threading.Thread(target=page, daemon=True).start()
    yield r
    end.set()
    a.watch_stop()
    a.dart_poller.stop()
    r.m.cancel.set()
    r.close()


def works(r):
    return r.mb.moving() or r.md.phase in ("ANCHORING", "RELEASING")


def until(f, s=40):
    t = time.monotonic()
    while time.monotonic() - t < s:
        if f():
            return True
        time.sleep(.005)
    return False


def go_away_at(r, step, before=None):
    r.policy["was gone"] = None                      # nobody answers this one
    ask, real = [], r.m.answer
    r.m.answer = lambda pid, c, **k: ask.append(r.m.prompt.text) if r.m.prompt and "was gone" in r.m.prompt.text else real(pid, c, **k)
    r.m.start()
    assert until(lambda: r.m.step == step and works(r) and r.m.prompt is None), r.m.step
    r.there = False
    if before:
        before()
    t = time.monotonic()
    return t, real


@pytest.mark.parametrize("step", ["COCK", "ANCHOR", "TOW", "RELEASE", "RETRIEVE"])
def test_the_motors_stop_the_line_is_held_and_it_asks(rig, step):
    r = rig
    t, real = go_away_at(r, step)
    assert until(lambda: r.m.away, 3) and until(lambda: not works(r), 1) and time.monotonic() - t < 1.5
    assert until(lambda: r.m.prompt is not None, 5)
    p, line = r.m.prompt, r.mb.line_m
    assert r.m.running() and "was gone" in p.text and "holds the line" in p.text and {"Retry", "Abort"} <= set(p.choices)
    for _ in range(100):
        assert not works(r)
        time.sleep(.01)
    assert abs(r.mb.line_m - line) < 1e-6            # nothing paid out
    r.there = True                                  # he is back and looks first: only his answer moves something
    time.sleep(.3)
    assert not works(r)
    r.m.answer = real
    assert real(p.id, "Retry")
    r.m.thread.join(60)
    assert r.m.state == "DONE", (r.m.step, r.m.error)


def test_a_locked_phone_says_so_and_need_not_be_waited_for(rig, monkeypatch):
    monkeypatch.setattr(app_mod, "GONE_S", 30.0)
    t, _ = go_away_at(rig, "COCK", before=lambda: rig.app.page_seen("A", there=False))
    assert until(lambda: not works(rig), 1)


def test_go_on_is_a_choice(rig):
    assert rig.app.act_set("phone_gone", "nonsense")["ok"] is False
    assert rig.app.act_set("phone_gone", "go_on")["ok"]
    go_away_at(rig, "COCK")
    time.sleep(1.2)
    assert not rig.m.away and rig.m.running()
    assert until(lambda: rig.m.step != "COCK", 30)


def test_nothing_stops_while_nothing_turns(rig):
    """An open question: the phone may go and come back."""
    ans = rig.m.answer
    rig.m.answer = lambda *a, **k: False
    rig.m.start()
    assert until(lambda: rig.m.prompt is not None)
    n = len(rig.mb.received)
    rig.there = False
    time.sleep(1.2)
    assert rig.m.prompt is not None and not rig.m.away and not [c for c in rig.mb.received[n:] if c["cmd"] in ("stop", "estop")]
    rig.m.answer = ans


def test_a_drawing_launcher_without_a_mission_stops_too(rig):
    rig.app.mission = None
    assert rig.app.action("cock", {})["ok"] and until(rig.mb.moving, 3)
    rig.there = False
    assert until(lambda: not rig.mb.moving(), 1.5)


def test_who_counts_as_the_one_who_must_stay(rig):
    """The page that pressed the last moving button. Not one that only looks, not one that was refused, not one that pressed STOP."""
    a = rig.app
    a.operator, a.mission = None, None
    s = make_server(a, "127.0.0.1", 0)
    threading.Thread(target=s.serve_forever, kwargs={"poll_interval": .05}, daemon=True).start()

    def ask(way, path, page):
        c = http.client.HTTPConnection("127.0.0.1", s.server_address[1], timeout=5)
        c.request(way, path, body=b"{}" if way == "POST" else None, headers={"X-GrappStar-Token": s.session_token, "X-GrappStar-Page": page})
        j = json.loads(c.getresponse().read())
        c.close()
        return j
    try:
        ask("GET", "/api/status?page=look&seen=1", "")
        ask("POST", "/api/action/stop", "halt")
        assert a.operator is None
        assert ask("POST", "/api/action/cock", "one")["ok"] and a.operator == "one"
        assert not ask("POST", "/api/action/retrieve", "two")["ok"] and a.operator == "one"
        ask("GET", "/api/status?page=one&seen=1", "")
        assert not a.operator_gone()
        ask("GET", "/api/status?page=one&seen=0", "")
        assert a.operator_gone()
        ask("POST", "/api/action/stop", "halt")
        ask("POST", "/api/action/cock", "")
        assert a.operator.startswith("ip ")
    finally:
        s.shutdown()
        s.server_close()
