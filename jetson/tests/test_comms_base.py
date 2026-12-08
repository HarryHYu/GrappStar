"""BaseClient against MockBase. The mock follows the real D51 firmware (base_logic.h, fw base-2.0.0, base/spec/D51.md):
one wiper, FORWARD cocks and fires, BACKWARD winds the spincast reel; fixed rail, no drum, no aim.

The last test runs the same scripted shot (cock, fire, tow, release, retrieve) against basesim (the real firmware logic,
jetson/tools/basesim) and against the mock and compares the event names and the final telemetry; it is skipped when
basesim cannot be built.
"""
import json
import os
import threading
import time

import pytest

from grappstar.comms.base import BaseClient, BaseDisconnected, BaseError, BaseTimeout, pipe_pair, tel_seated, \
    tel_carriage_home, TOW_LIMIT_MAX_N, tow_cap_n
from grappstar.comms.mock_base import MockBase, connected_pair, serve_pty, World, SW_KEYS, FW, COCK_STOP_DEG, \
    RELEASE_DEG, FACTORY, TOW_CAP_M40, TOW_CAP_M50, RAIL_DEG

SCALE = 20.0
TEL_KEYS = ("state", "phase", "cock_deg", "wiper_deg", "rpm", "amps", "line_m", "tension_n", "sw", "fault", "vbat")
STATUS_KEYS = ["phase", "ready", "cock_known", "taut", "near_release", "seated", "edges", "peak_a", "tension_cal",
               "fw", "ev_drops"]


def W(sim_s, scale=SCALE):
    """Wall seconds to wait for sim_s simulated seconds, with slack."""
    return sim_s / scale * 1.5 + 1.0


@pytest.fixture
def pair():
    mb, c = connected_pair(time_scale=SCALE)
    c.wait_tel(lambda t: True, 2)
    yield mb, c
    c.close()
    mb.stop()
    assert mb.tx_max <= 256, f"mock sent a {mb.tx_max} byte line"


def err_of(fn, *a, **kw):
    with pytest.raises(BaseError) as ei:
        fn(*a, **kw)
    return ei.value.err


def run(c, name, evt, sim_s, **args):
    """Send an action, expect ok, wait for its completion event."""
    m = c.event_mark()
    c.cmd(name, **args)
    return c.wait_event(evt, W(sim_s), since=m)


def rest(c, sim_s=2):
    return c.wait_tel(lambda t: t["state"] in ("IDLE", "READY", "HOLD"), W(sim_s), what="at rest", fail_on_fault=False)


def names_since(c, mark):
    return [e["evt"] for e in c.events(mark)]


def cock_ready(c):
    m = c.event_mark()
    c.cock()
    e = c.wait_event("READY", W(30), since=m)
    c.wait_tel(lambda t: t["state"] == "READY", W(2))
    return e


def shoot(mb, c):
    """cock, arm, fire; the dart lands free at the default 4.2 m."""
    cock_ready(c)
    tok = c.arm()
    m = c.event_mark()
    c.fire(tok)
    c.wait_event("RESET", W(10), since=m)
    c.wait_tel(lambda t: t["state"] == "IDLE" and t["phase"] == "REST", W(2))
    with mb.lock:
        mb.world.dart = "free"


# ---------------------------------------------------------------- basics
def test_ping_status_and_telemetry(pair):
    mb, c = pair
    r = c.ping()
    assert r["ok"] and r["fw"] == FW == "base-2.0.0" and isinstance(r["t"], int)
    assert any(e["evt"] == "HELLO" and e["fw"] == FW for e in c.events())
    boot = next(e for e in c.events() if e["evt"] == "BOOT")
    assert boot["fw"] == FW and boot["phase"] == "REST" and boot["home"] is True and boot["seated"] is True
    t = c.wait_tel(lambda t: True, 2)
    assert tuple(t) == TEL_KEYS
    assert t["state"] == "IDLE" and t["phase"] == "REST" and t["fault"] is None and t["tension_n"] is None
    # sw: the firmware's one-letter keys, closed contacts only (H home, S seated, I index cam land)
    assert set(t["sw"]) <= set(SW_KEYS) and all(v == 1 for v in t["sw"].values())
    assert {"H", "S"} <= set(t["sw"])
    assert tel_seated(t) and tel_carriage_home(t)
    s = c.status()
    assert list(s)[2:] == STATUS_KEYS
    assert s["phase"] == "REST" and s["ready"] is False and s["ev_drops"] == 0 and s["fw"] == FW


def test_line_length_limit_ids_and_parse_errors(pair):
    mb, c = pair
    for _ in range(5):
        c.ping()
    ids = [m["id"] for m in mb.received]
    assert len(set(ids)) == len(ids)
    with pytest.raises(ValueError):
        c.cmd("set", key="x" * 300, val=1)
    assert mb.handle_line(b"garbage") == '{"id":null,"ok":false,"err":"BAD_JSON"}'
    long = json.dumps({"id": 1, "cmd": "ping", "x": "a" * 260}).encode()
    assert json.loads(mb.handle_line(long))["err"] == "TOO_LONG"
    assert json.loads(mb.handle_line(b'{"id":2}'))["err"] == "NO_CMD"
    assert json.loads(mb.handle_line(b'{"id":"abc","cmd":"ping"}'))["id"] == "abc"
    assert mb.handle_line(b'{"id":1.5,"cmd":"ping"}') == '{"id":null,"ok":false,"err":"BAD_ID"}'
    assert json.loads(mb.handle_line(b'{"id":3,"cmd":"bogus"}'))["err"] == "UNKNOWN_CMD"
    for gone in ("mode", "aim", "wrap", "unwrap", "tidy", "decock"):          # D50 commands are gone in D51
        assert json.loads(mb.handle_line(json.dumps({"id": 9, "cmd": gone}).encode()))["err"] == "UNKNOWN_CMD"
    # get: val before ok (firmware field order)
    assert list(json.loads(mb.handle_line(b'{"id":4,"cmd":"get","key":"limit_n"}'))) == ["id", "val", "ok"]
    # worst case telemetry still fits 256 bytes (lean form: null fields left out)
    with mb.lock:
        mb.cock_deg, mb.wiper_deg, mb.rpm, mb.amps = 432.67, -4096000.0, -400.0, 19.9
        mb.line_est, mb.tension, mb.fault = 99.99, 1234.5, "SWITCH_DISAGREE"
        line = mb.telemetry_line()
        assert len(line) <= 256
        mb.fault, mb.cock_deg, mb.line_est, mb.tension = None, 0.0, 0.0, 0.0


def test_lean_telemetry_leaves_nulls_out(pair):
    mb, c = pair
    with mb.lock:
        lean = mb.telemetry(lean=True)
        mb.line_known = False
        lean2 = mb.telemetry(lean=True)
        mb.line_known = True
    assert lean["lean"] is True and list(lean)[-1] == "lean"
    assert "line_m" in lean and "line_m" not in lean2 and "tension_n" not in lean


def test_id_null_reply_goes_to_the_waiting_command(pair):
    mb, c = pair
    mb.ignore.add("ping")
    threading.Timer(0.15, lambda: c.transport.write(b"not json\n")).start()
    r = c.ping(timeout=2, check=False)
    mb.ignore.clear()
    assert r is None or r.get("ok") in (True, False)


# ---------------------------------------------------------------- the shot (D51.md section 6)
def test_d51_shot_cock_fire_tow_release_retrieve(pair):
    mb, c = pair
    m = c.event_mark()
    c.cock()
    e = c.wait_event("COCKED", W(15), since=m)
    assert e["ok"] is True and e["cock_deg"] == pytest.approx(COCK_STOP_DEG, abs=2) and e["seated"] is True
    assert c.wait_tel(lambda t: t["state"] == "TAKE_UP", W(2))["phase"] == "COCKED"
    r = c.wait_event("READY", W(20), since=m)
    assert r["ok"] is True and r["by"] in ("length", "tension") and 0 < r["wound_m"] <= 0.27
    t = c.wait_tel(lambda t: t["state"] == "READY", W(2))
    assert t["phase"] == "COCKED" and not tel_carriage_home(t) and c.status()["ready"] is True
    tok = c.arm()
    assert 100000 <= tok <= 999999
    m = c.event_mark()
    c.fire(tok)
    f = c.wait_event("FIRED", W(5), since=m)
    assert f["cock_deg"] == pytest.approx(RELEASE_DEG, abs=3)
    c.wait_event("RESET", W(10), since=m)
    t = c.wait_tel(lambda t: t["state"] == "IDLE" and t["phase"] == "REST", W(2))
    assert t["line_m"] is None and tel_carriage_home(t) and not tel_seated(t)
    # landed and anchored 0.3 m of slack out: tow holds at its limit
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.3
    c.set("line_m", 4.2)
    e = run(c, "tow", "LIMIT", 60, max_n=30)
    assert e["holding"] is True and e["tension_n"] >= 30 and e["max_n"] == 30
    assert c.wait_tel(lambda t: t["state"] == "HOLD", W(2))["tension_n"] >= 30
    m = c.event_mark()
    c.stop()
    assert c.wait_event("ABORTED", W(2), since=m, fail_on_abort=False)["what"] == "HOLD"
    # the dart lets go: retrieve brings it home tail first into the carriage
    with mb.lock:
        mb.world.dart = "free"
    e = run(c, "retrieve", "SEATED", 120, max_s=120)
    t = c.wait_tel(lambda t: tel_seated(t), W(2))
    assert t["line_m"] == 0 and t["phase"] == "REST"
    assert names_since(c, 0).count("FIRED") == 1


def test_take_up_by_length_and_require_taut(pair):
    """D51.md state 3: the take-up stops by wound length (0.26 m); 3 N only stops it early. require_taut is a bench
    option (off by default)."""
    mb, c = pair
    assert c.get("require_taut")["val"] is False and c.get("takeup_m")["val"] == 0.26
    with mb.lock:
        mb.world.dart = "free"                          # nothing on the line: the tension never rises
    assert err_of(c.cock) == "NOT_SEATED"
    c.set("require_seated", False)
    r = cock_ready(c)
    assert r["by"] == "length" and r["taut"] is False and r["wound_m"] >= 0.26
    assert isinstance(c.arm(), int)                     # READY is enough by default
    c.stop()
    c.set("require_taut", True)
    assert err_of(c.arm) == "NOT_TAUT"
    c.set("require_taut", False)


def test_stopped_take_up_is_not_ready_and_cock_finishes_it(pair):
    mb, c = pair
    m = c.event_mark()
    c.cock()
    c.wait_tel(lambda t: t["state"] == "TAKE_UP", W(15))
    c.stop()
    assert c.wait_event("ABORTED", W(2), since=m, fail_on_abort=False)["what"] == "TAKE_UP"
    assert c.status()["phase"] == "COCKED" and c.status()["ready"] is False
    assert err_of(c.arm) == "NOT_READY"
    assert err_of(c.jog, 1) == "WOULD_FIRE"
    m = c.event_mark()
    c.cock()                                            # only the take-up runs (no forward drive when drawn)
    c.wait_event("READY", W(20), since=m)
    assert names_since(c, m) == ["COCKED", "READY"]
    m = c.event_mark()
    c.cock()                                            # already READY: COCKED and READY at once
    assert names_since(c, m) == ["COCKED", "READY"]


def test_arm_and_fire_refusals_and_token(pair):
    mb, c = pair
    assert err_of(c.arm) == "NOT_COCKED"
    assert err_of(c.fire, 123456) == "NOT_ARMED"
    cock_ready(c)
    tok = c.arm()
    assert err_of(c.fire, tok + 1 if tok < 999999 else tok - 1) == "BAD_TOKEN"
    assert err_of(c.fire, tok) == "NOT_ARMED"           # a bad token cancels the arm
    tok = c.arm()
    time.sleep(3.2 / SCALE + 0.3)
    assert err_of(c.fire, tok) == "TOKEN_EXPIRED"
    tok = c.arm()
    assert err_of(c.fire, "x") == "BAD_ARG"
    assert c.fire(str(tok))["ok"]                       # a numeric string token works
    c.wait_event("RESET", W(10))


def test_reel_tow_and_retrieve_refusals(pair):
    mb, c = pair
    assert err_of(c.cmd, "reel", until="sideways") == "BAD_ARG"
    assert err_of(c.tow, max_n=TOW_LIMIT_MAX_N + 1) == "BAD_ARG"   # tow cap at the dart (D51.md section 8)
    assert err_of(c.cmd, "reel", duty=1.5) == "BAD_ARG"
    assert err_of(c.retrieve, max_s=2) == "BAD_ARG"
    m = c.event_mark()
    assert c.retrieve()["ok"] and names_since(c, m) == ["SEATED"]   # already seated
    cock_ready(c)
    assert err_of(c.retrieve) == "NOT_AT_REST"           # the dart seats into the carriage at HOME only
    with mb.lock:
        mb.near_release = True
    assert err_of(c.reel) == "NEAR_RELEASE" and err_of(c.jog, -1) == "NEAR_RELEASE"


def test_reel_until_stop_limit_does_not_hold_and_tow_holds(pair):
    mb, c = pair
    shoot(mb, c)
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.2
    e = run(c, "reel", "LIMIT", 60, max_n=15)
    assert e["holding"] is False
    assert rest(c)["state"] == "IDLE"
    e = run(c, "tow", "LIMIT", 60, max_n=20)
    assert e["holding"] is True and c.wait_tel(lambda t: t["state"] == "HOLD", W(2))
    m = c.event_mark()
    c.tow(max_n=20)                                     # re-sent while holding at the limit: stays in HOLD
    assert c.wait_event("LIMIT", W(2), since=m)["why"] == "already at the limit"


def test_close_tow_is_capped(pair):
    """D51g (params tension.tow_cap_m): with the dart close, the line's turn over the lip roller would push the carriage
    off its stop, so a tow or reel in is capped by the line out (40 N only beyond 1.6 m, 50 N beyond 2.4 m)."""
    mb, c = pair
    cap = lambda line: tow_cap_n(line, TOW_CAP_M40, TOW_CAP_M50, RAIL_DEG)
    assert cap(TOW_CAP_M40 + 0.3) == pytest.approx(40, abs=0.5) and cap(TOW_CAP_M50 + 0.3) == pytest.approx(50, abs=0.5)
    assert cap(None) < cap(0.8) < cap(1.5) < 40 and cap(6.0) == 50
    shoot(mb, c)
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.1
    c.set("line_m", 1.0)
    assert c.get("tow_cap_n")["val"] == pytest.approx(cap(1.0), abs=0.11)
    e = run(c, "tow", "LIMIT", 60, max_n=45)
    # the cap follows line_m down while the slack comes in
    assert e["capped"] is True and cap(0.8) <= e["max_n"] <= cap(1.0) + 0.1 and e["holding"] is True
    c.stop()
    c.set("line_m", 4.0)
    e = run(c, "tow", "LIMIT", 60, max_n=45)
    assert "capped" not in e and e["max_n"] == 45


def test_retrieve_dart_stuck_over_the_approach_limit(pair):
    mb, c = pair
    shoot(mb, c)
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.2       # the dart did not let go
    m = c.event_mark()
    c.retrieve()
    with pytest.raises(BaseError) as ei:
        c.wait_event("SEATED", W(60), since=m)
    assert ei.value.err == "DART_STUCK"
    assert c.wait_tel(lambda t: t["state"] == "FAULT", W(2), fail_on_fault=False)["fault"] == "DART_STUCK"
    assert c.clear()["ok"]


def test_stop_during_retrieve_raises_aborted_in_wait(pair):
    mb, c = pair
    shoot(mb, c)
    with mb.lock:
        mb.line_m = 30.0
    m = c.event_mark()
    c.retrieve()
    threading.Timer(0.2, c.stop).start()
    with pytest.raises(BaseError) as ei:
        c.wait_event("SEATED", W(60), since=m)
    assert ei.value.err == "ABORTED"


def test_jog(pair):
    mb, c = pair
    m = c.event_mark()
    assert c.jog(1, ms=200)["ok"]                       # forward at rest: toward the first tooth
    time.sleep(W(0.4) - 0.9)
    rest(c)
    assert c.jog(-1, ms=200)["ok"]
    time.sleep(W(0.4) - 0.9)
    rest(c)
    with pytest.raises(ValueError):
        c.jog(0)
    assert err_of(c.cmd, "jog", dir=0) == "BAD_ARG"
    cock_ready(c)
    assert err_of(c.jog, 1) == "WOULD_FIRE"             # never forward from COCKED
    # backward against the seated dart: stops at the jog tension (10 N)
    c.jog(-1, ms=1500)
    e = c.wait_event("ABORTED", W(3), since=m, fail_on_abort=False, pred=lambda e: e["what"] == "JOG")
    assert e["why"] == "tension limit"


def test_faults_clear_and_estop(pair):
    mb, c = pair
    mb.fail_next["cock"] = "STALL"
    m = c.event_mark()
    c.cock()
    with pytest.raises(BaseError) as ei:
        c.wait_event("READY", W(20), since=m)
    assert ei.value.err == "STALL"
    t = c.wait_tel(lambda t: t["state"] == "FAULT", W(2), fail_on_fault=False)
    assert t["fault"] == "STALL" and "STALL" in names_since(c, m)
    assert err_of(c.cock) == "FAULTED" and err_of(c.reel) == "FAULTED"
    mb.inject_fault("BROWNOUT", present=True)          # already faulted: the first fault stays
    assert c.status()["why"]
    mb.fault_present = True
    assert err_of(c.clear) == "STILL_PRESENT"
    mb.fault_present = False
    assert c.clear()["ok"]
    t = c.wait_tel(lambda t: t["state"] != "FAULT", W(2), fail_on_fault=False)
    assert t["phase"] in ("COCKING", "REST")
    assert c.estop()["ok"] and c.stop()["ok"]


def test_fault_while_firing_keeps_the_launcher_cocked(pair):
    mb, c = pair
    cock_ready(c)
    mb.fail_next["fire"] = "ANGLE_SENSOR"
    tok = c.arm()
    m = c.event_mark()
    c.fire(tok)
    with pytest.raises(BaseError):
        c.wait_event("FIRED", W(5), since=m)
    c.clear()
    s = c.status()
    assert s["phase"] == "COCKED" and s["near_release"] is True
    assert err_of(c.reel) == "NEAR_RELEASE"            # no backward run this close to the release (pickup pin)


def test_settings_and_cal(pair):
    mb, c = pair
    assert c.get("fw")["val"] == FW and c.get("rail_deg")["val"] == 34     # the fixed rail (params D51)
    assert c.set("limit_n", 35)["ok"] and c.get("limit_n")["val"] == 35
    assert err_of(c.set, "limit_n", 60) == "OUT_OF_RANGE"
    assert err_of(c.set, "drum_deg", 1) == "BAD_KEY"
    assert err_of(c.get, "aim_deg") == "BAD_KEY"
    assert c.set("takeup_m", 0.3)["ok"] and err_of(c.set, "takeup_m", 2) == "OUT_OF_RANGE"
    assert c.get("tension_cal")["val"] is False
    c.set("k_n_per_a", 13.0)
    assert c.get("tension_cal")["val"] is True
    assert c.cal("factory")["ok"] and c.get("k_n_per_a")["val"] == FACTORY["k_n_per_a"] and c.get("takeup_m")["val"] == 0.26
    c.cock()
    assert err_of(c.set, "k_n_per_a", 12) == "BUSY"     # never under a running motor
    assert err_of(c.cal, "rest") == "BUSY"
    c.wait_event("READY", W(30))
    assert err_of(c.cal, "rest") == "SWITCH_DISAGREE"   # drawn: SW_HOME open
    assert c.cal("seated")["ok"]


def test_256_byte_line_is_legal(pair):
    mb, c = pair
    base = len(json.dumps({"id": c._next_id, "cmd": "ping", "x": ""}, separators=(",", ":")))
    r = c.cmd("ping", x="a" * (256 - base))
    assert r["ok"]
    assert max(len(json.dumps(m, separators=(",", ":"))) for m in mb.received) == 256
    with pytest.raises(ValueError):
        c.cmd("ping", x="a" * 300)


def test_hello_fails_pending_commands_and_waits(pair):
    mb, c = pair
    mb.ignore.add("ping")
    threading.Timer(0.15, lambda: mb._send({"evt": "HELLO", "fw": FW, "reset": "WATCHDOG"})).start()
    with pytest.raises(BaseError) as ei:
        c.ping(timeout=2)
    assert ei.value.err == "BASE_RESET"
    mb.ignore.clear()
    m = c.event_mark()
    threading.Timer(0.1, lambda: mb._send({"evt": "HELLO", "fw": FW, "reset": "BROWNOUT"})).start()
    with pytest.raises(BaseError) as ei:
        c.wait_event("READY", 2, since=m)
    assert ei.value.err == "BASE_RESET"


def test_host_watchdog_stops_a_retrieve(pair):
    mb, c = pair
    shoot(mb, c)
    with mb.lock:
        mb.line_m = 30.0
    c.set("host_timeout_s", 2)
    m = c.event_mark()
    c.cmd("retrieve")
    e = c.wait_event("ABORTED", W(4), since=m, fail_on_abort=False, pred=lambda e: e["what"] == "HOST")
    assert e["why"] == "host silent"
    assert [(x["what"], x["why"]) for x in c.events(m)] == [("RETRIEVE", "stop"), ("HOST", "host silent")]


def test_timeout_when_no_reply(pair):
    mb, c = pair
    mb.ignore.add("ping")
    with pytest.raises(BaseTimeout):
        c.ping(timeout=0.3)
    mb.ignore.clear()
    assert c.ping()["ok"]


def test_disconnect_and_reconnect():
    a, b = pipe_pair()
    mb = MockBase(a, time_scale=10).start()
    c = BaseClient(b, reconnect_s=0.05).start()
    try:
        assert c.wait_connected(2)
        assert c.ping()["ok"]
        b.broken = True           # cable pulled
        t0 = time.time()
        while c.connected and time.time() - t0 < 2:
            time.sleep(0.01)
        assert not c.connected
        with pytest.raises(BaseDisconnected):
            c.ping()
        b.broken = False          # plugged back in
        assert c.wait_connected(2)
        assert c.ping()["ok"]
        assert c.reconnects >= 1
    finally:
        c.close(); mb.stop()


def test_garbage_lines_ignored(pair):
    mb, c = pair
    mb.tr.write(b"ESP-ROM:esp32s3-20210327\n{not json\n[1,2]\n")
    time.sleep(0.1)
    assert c.ping()["ok"]
    assert c.errors >= 1


def test_callbacks(pair):
    mb, c = pair
    got_t, got_e = [], []
    c.add_tel_callback(got_t.append)
    c.add_evt_callback(got_e.append)
    cock_ready(c)
    assert got_t and any(e["evt"] == "COCKED" and isinstance(e["t"], int) for e in got_e)


def test_telemetry_rate_doubles_while_moving():
    mb, c = connected_pair(time_scale=1.0)
    try:
        n = []
        c.add_tel_callback(lambda t: n.append(time.time()))
        time.sleep(1.0)
        idle_n = len(n)
        n.clear()
        c.cock()            # the draw takes a couple of seconds
        time.sleep(0.6)
        moving = len(n) / 0.6
        assert 7 <= idle_n <= 13
        assert moving >= 14
        c.stop()
    finally:
        c.close(); mb.stop()


@pytest.mark.skipif(not hasattr(os, "openpty"), reason="no pty")
def test_pty_with_real_serial_transport():
    pytest.importorskip("serial")
    mb = serve_pty(time_scale=10)
    c = BaseClient(mb.pty_path, reconnect_s=0.1).start()
    try:
        assert c.wait_connected(3)
        assert c.ping(timeout=2)["ok"]
        assert c.wait_tel(lambda t: True, 2)["phase"] == "REST"
    finally:
        c.close(); mb.stop()


def test_reply_is_written_before_the_events_it_caused(pair):
    mb, c = pair
    cock_ready(c)
    seen = []
    c.on_line = lambda d, obj: seen.append(obj) if d == "rx" and "tel" not in obj else None
    m = c.event_mark()
    r = c.cock()                                        # already READY: ok, then COCKED and READY at once
    c.wait_event("READY", 1, since=m)
    i_rep = next(i for i, o in enumerate(seen) if o.get("id") == r["id"])
    i_evt = next(i for i, o in enumerate(seen) if o.get("evt") == "COCKED")
    assert i_rep < i_evt


# ---------------------------------------------------------------- mock against the real firmware (basesim)
CMP_SPEED = 40.0
COMPARE = ("state", "phase", "line_m", "fault")


def _shot_script(c, scale, scenario):
    """D51.md section 6: cock, arm, fire, tow to the limit, stop, release, retrieve. Returns (events, tel)."""
    w = lambda s: s / scale * 1.5 + 2.0
    mark = c.event_mark()

    def act(name, evt, sim_s, **a):
        m = c.event_mark()
        c.cmd(name, **a)
        return c.wait_event(evt, w(sim_s), since=m, fail_on_abort=evt != "ABORTED")

    act("cock", "READY", 40)
    tok = c.cmd("arm")["token"]
    act("fire", "RESET", 20, token=tok)
    c.wait_tel(lambda t: t["state"] == "IDLE", w(2))
    c.cmd("set", key="line_m", val=4.0)
    scenario("anchor")
    act("tow", "LIMIT", 60, max_n=20)
    act("stop", "ABORTED", 2)
    scenario("free")
    act("retrieve", "SEATED", 120, max_s=120)
    c.wait_tel(lambda t: t["state"] == "IDLE", w(2))
    time.sleep(0.3)
    return [e["evt"] for e in c.events(mark)], c.tel


def test_shot_sequence_mock_matches_basesim():
    from basesim_transport import find_basesim, start_basesim
    binary = find_basesim(build=True)
    if binary is None:
        pytest.skip("basesim not built and cannot be built (make -C jetson/tools/basesim)")
    proc, real = start_basesim(binary, speed=CMP_SPEED, flight=4.0)
    try:
        def sim_real(what):
            real.transport.sim("anchor 3.8" if what == "anchor" else "free")
        ev_real, tel_real = _shot_script(real, CMP_SPEED, sim_real)
        # compare major.minor only: the real firmware moves on in patch releases
        mm = lambda v: ".".join(str(v).split(".")[:2])
        assert mm(real.cmd("ping")["fw"]) == mm(FW)
    finally:
        real.close()
    mb, c = connected_pair(time_scale=CMP_SPEED)
    try:
        c.wait_tel(lambda t: True, 2)

        def sim_mock(what):
            with mb.lock:
                if what == "anchor":
                    mb.world.dart, mb.world.slack_m = "anchored", 0.2
                else:
                    mb.world.dart = "free"
        ev_mock, tel_mock = _shot_script(c, CMP_SPEED, sim_mock)
    finally:
        c.close(); mb.stop()
    assert ev_mock == ev_real
    assert ev_real == ["COCKED", "READY", "FIRED", "RESET", "LIMIT", "ABORTED", "SEATED"]
    assert {k: tel_mock.get(k) for k in COMPARE} == {k: tel_real.get(k) for k in COMPARE}
    assert set(tel_mock["sw"]) - {"I"} == set(tel_real["sw"]) - {"I"}
    assert list(tel_mock) == list(tel_real)
