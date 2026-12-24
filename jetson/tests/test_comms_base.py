"""BaseClient against MockBase. The mock follows the real firmware (base_logic.h, fw base-3.0.8, base/spec/D51.md v3):
one wiper motor, FORWARD cocks and fires in small steps, BACKWARD winds line on the winch drum.

The last test runs the same scripted shot (cock, fire, tow, release, retrieve) against basesim (the real firmware logic,
jetson/tools/basesim) and against the mock and compares the event names and the final telemetry; it is skipped when
basesim cannot be built.
"""
import json
import os
import re
import threading
import time

import pytest

from grappstar.comms.base import BaseClient, BaseDisconnected, BaseError, BaseTimeout, pipe_pair, tel_seated, \
    tel_carriage_home, TOW_LIMIT_MAX_N, STATES, PHASES, FAULTS, ERRORS, EVENTS, BASE_FW, DART_FW, base_fw_text, fw_age
from grappstar.comms import mock_base
from grappstar.comms.mock_base import MockBase, connected_pair, serve_pty, SW_KEYS, FW, COCK_STOP_DEG, \
    RELEASE_DEG, FACTORY, tow_cap_n

SCALE = 20.0
TEL_KEYS = ("state", "phase", "cock_deg", "wiper_deg", "rpm", "amps", "line_m", "tension_n", "sw", "fault", "vbat")
STATUS_KEYS = ["phase", "ready", "cock_known", "taut", "seated", "edges", "peak_a", "tension_cal",
               "springs", "fw", "ev_drops"]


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
    e = c.wait_event("READY", W(80), since=m)
    c.wait_tel(lambda t: t["state"] == "READY", W(2))
    return e


def shoot(mb, c):
    """cock, arm, fire; the dart lands free at the default range."""
    cock_ready(c)
    tok = c.arm()
    m = c.event_mark()
    c.fire(tok)
    c.wait_event("RESET", W(20), since=m)
    c.wait_tel(lambda t: t["state"] == "IDLE" and t["phase"] == "REST", W(2))
    with mb.lock:
        mb.world.dart = "free"


# ---------------------------------------------------------------- basics
def test_ping_status_and_telemetry(pair):
    mb, c = pair
    r = c.ping()
    assert r["ok"] and r["fw"] == FW and fw_age(FW) == "" and isinstance(r["t"], int)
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
def test_names_match_the_mock_and_the_firmware():
    """The client's lists of states, phases, faults, errors and events are the ones the firmware source uses."""
    assert (STATES, PHASES, FAULTS) == (mock_base.STATES, mock_base.PHASES, mock_base.FAULTS)
    path = os.path.join(os.path.dirname(__file__), "..", "..", "firmware", "base", "grappstar_base", "base_logic.h")
    src = open(path, encoding="utf-8").read()
    row = lambda name: tuple(re.findall(r'"([A-Z_]+)"', re.search(name + r"\[\] = \{(.*?)\};", src, re.S).group(1)))
    assert set(row("STATE_NAME")) | {"READY"} == set(STATES)
    assert row("PHASE_NAME") == PHASES and row("FAULT_NAME") == FAULTS
    assert f'"{FW}"' in src
    # every reply error in the source is known to the client, and the other way round
    errs = set(re.findall(r'(?:return|\?|:|err =) ?"([A-Z][A-Z_]{3,})"', src)) | set(re.findall(r'\\"err\\":\\"([A-Z_]+)', src))
    errs |= set(re.findall(r'r\.str\("err", "([A-Z_]+)"\)', src))
    assert errs - set(row("STATE_NAME")) - {"READY"} == set(ERRORS)
    evts = set(re.findall(r'evBegin\(o, "([A-Z]+)"\)', src)) | set(re.findall(r'evSimple\("([A-Z]+)"\)', src))
    assert evts | {"HELLO", "OVERFLOW"} == set(EVENTS)


def test_shot_cock_fire_tow_release_retrieve(pair):
    mb, c = pair
    steps = []
    c.add_tel_callback(lambda t: steps.append(t.get("step")) if t["state"] == "COCK" else None)
    m = c.event_mark()
    c.cock()
    r = c.wait_event("READY", W(80), since=m)
    e = c.events(m)[0]
    assert e["evt"] == "COCKED" and e["ok"] is True and e["seated"] is True
    assert e["cock_deg"] == pytest.approx(COCK_STOP_DEG, abs=3)
    assert r["ok"] is True and r["taut"] is True and 20 <= r["steps"] <= 28
    assert steps == sorted(steps) and steps[-1] >= 20            # telemetry counts the steps
    t = c.wait_tel(lambda t: t["state"] == "READY", W(2))
    assert "step" not in t and t["phase"] == "COCKED" and not tel_carriage_home(t) and c.status()["ready"] is True
    tok = c.arm()
    assert 100000 <= tok <= 999999
    m = c.event_mark()
    c.fire(tok)
    f = c.wait_event("FIRED", W(15), since=m)
    assert f["cock_deg"] == pytest.approx(RELEASE_DEG, abs=3) and f["steps"] >= 2
    c.wait_event("RESET", W(20), since=m)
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
    e = run(c, "retrieve", "SEATED", 250, max_s=250)
    t = c.wait_tel(lambda t: tel_seated(t), W(2))
    assert t["line_m"] == 0 and t["phase"] == "REST"
    assert names_since(c, 0).count("FIRED") == 1


def test_cock_without_a_line_and_require_taut(pair):
    """Nothing on the line (rubber bands, require_seated off): the take-ups end by length, and require_taut then refuses.
    With springs on a dart is needed, whatever require_seated says."""
    mb, c = pair
    assert c.get("require_taut")["val"] is False
    with mb.lock:
        mb.world.dart = "free"                          # nothing in the carriage: the tension never rises
    assert err_of(c.cock) == "NOT_SEATED"
    c.set("require_seated", False)
    assert c.get("springs")["val"] == 3 and err_of(c.cock) == "SPRINGS_NEED_DART"
    c.set("springs", 0)
    assert cock_ready(c)["taut"] is False
    assert isinstance(c.arm(), int)                     # READY is enough by default
    c.stop()
    c.set("require_taut", True)
    assert err_of(c.arm) == "NOT_TAUT"
    c.set("require_taut", False)


def test_stopped_cock_is_not_ready_and_cock_finishes_it(pair):
    mb, c = pair
    m = c.event_mark()
    c.cock()
    c.wait_tel(lambda t: t["phase"] == "COCKING" and t.get("step", 0) >= 4, W(30))
    c.stop()
    assert c.wait_event("ABORTED", W(2), since=m, fail_on_abort=False)["what"] == "COCK"
    s = c.status()
    assert s["phase"] == "COCKING" and s["ready"] is False
    assert err_of(c.arm) == "NOT_COCKED"
    assert err_of(c.jog, 1) == "WOULD_FIRE" and err_of(c.reel) == "NOT_AT_REST" and err_of(c.retrieve) == "NOT_AT_REST"
    before = c.wait_tel(lambda t: t["state"] == "IDLE", W(2))["cock_deg"]
    m = c.event_mark()
    c.cock()                                            # carries on where it stopped
    e = c.wait_event("READY", W(80), since=m)
    assert e["steps"] < 24 and before > 40 and names_since(c, m) == ["COCKED", "READY"]
    m = c.event_mark()
    c.cock()                                            # already READY: COCKED and READY at once
    assert names_since(c, m) == ["COCKED", "READY"]


# ---------------------------------------------------------------- the gentle wind-in while the dart drills
def keep(c, sim_s, every=0.5):
    """Send the keep-alive every few tenths of a simulated second. Stops early when the base says it has ended."""
    t_end = time.time() + sim_s / SCALE
    while time.time() < t_end:
        r = c.cmd("creep", check=False)
        if not r["ok"]:
            return r["err"]
        time.sleep(every / SCALE)
    return None


def test_creep_ends_by_length(pair):
    mb, c = pair
    assert err_of(c.creep, 0.5) == "DART_SEATED"         # nothing to pull: the dart is in the carriage
    shoot(mb, c)
    with mb.lock:
        mb.world.loose_m = 0.3
    assert err_of(c.creep) == "NOT_RUNNING"             # a keep-alive never starts it
    assert err_of(c.creep, 2.5) == "BAD_ARG" and err_of(c.creep, 0.5, 13) == "BAD_ARG"
    c.set("line_m", 7.0)
    m = c.event_mark()
    c.creep(0.3)
    assert err_of(c.creep, 0.3) == "BUSY" and err_of(c.tow) == "BUSY"
    assert c.wait_tel(lambda t: t["state"] == "CREEP", W(2))["phase"] == "REST"
    assert keep(c, 60) == "NOT_RUNNING"
    e = c.wait_event("CREEP", W(2), since=m)
    assert e["why"] == "length" and 0.4 < e["wound_m"] < 0.5   # the loose 0.3 m and 0.15 m more, never beyond
    assert c.wait_tel(lambda t: t["state"] == "IDLE", W(2))["line_m"] == pytest.approx(7.0 - e["wound_m"], abs=0.02)


def test_creep_ends_when_the_line_holds(pair):
    mb, c = pair
    shoot(mb, c)
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.1
    m = c.event_mark()
    c.creep(0.4, max_n=5)
    assert keep(c, 60) == "NOT_RUNNING"
    e = c.wait_event("CREEP", W(2), since=m)
    assert e["why"] == "tension" and 0.1 < e["wound_m"] < 0.16 and e["tension_n"] >= 5


def test_creep_stops_without_the_host_and_by_stop(pair):
    mb, c = pair
    shoot(mb, c)
    mb.creep_hold_s = 1.5                               # base time (the mock counts host silence in real time)
    m = c.event_mark()
    c.creep(0.5)
    e = c.wait_event("CREEP", W(4), since=m)            # nobody keeps it alive: over after 1.5 s
    assert e["why"] == "host silent" and e["wound_m"] < 0.12
    c.creep(0.5)
    m = c.event_mark()
    c.stop()
    assert c.wait_event("ABORTED", W(2), since=m, fail_on_abort=False)["what"] == "CREEP"
    assert err_of(c.creep) == "NOT_RUNNING"


def test_creep_never_runs_while_drawn_or_holding(pair):
    mb, c = pair
    cock_ready(c)
    assert err_of(c.creep, 0.3) == "NOT_AT_REST"
    c.fire(c.arm())
    assert err_of(c.creep, 0.3) == "BUSY"
    c.wait_event("RESET", W(20))
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.1
    run(c, "tow", "LIMIT", 60, max_n=20)
    assert err_of(c.creep, 0.3) == "HOLDING"


def test_version_on_the_board():
    """3.0.7 and 3.0.8 fit. An older one is named to the operator, with what to load; the mock says the version of the firmware
    source beside it."""
    assert [fw_age(v) for v in ("base-3.0.7", "base-3.0.8", None)] == ["", "", ""] == [base_fw_text(v) for v in BASE_FW + (None,)]
    assert [fw_age(v) for v in ("base-3.0.6", "base-2.9.9", "c1-1.0", "base-3.0.10", "base-3.1.0")] == ["old"] * 3 + ["new"] * 2
    assert "base-3.0.6" in base_fw_text("base-3.0.6") and "Load base-3.0.8" in base_fw_text("base-3.0.6")
    assert [fw_age(v, DART_FW) for v in ("kedge-dart-v4.7", "kedge-dart-v4.9", "kedge-dart-v5.0-mock", "kedge-dart-v4.6", "kedge-dart-v5.3")] == ["", "", "", "old", "new"]


def test_arm_and_fire_refusals_and_token(pair):
    mb, c = pair
    assert err_of(c.arm) == "NOT_COCKED"
    assert err_of(c.fire, 123456) == "NOT_ARMED"
    cock_ready(c)
    tok = c.arm()
    assert err_of(c.fire, tok + 1 if tok < 999999 else tok - 1) == "BAD_TOKEN"
    assert err_of(c.fire, tok) == "NOT_ARMED"           # a bad token cancels the arm
    tok = c.arm()
    time.sleep((mock_base.TOKEN_S + 0.2) / SCALE + 0.3)
    assert err_of(c.fire, tok) == "TOKEN_EXPIRED"
    tok = c.arm()
    assert err_of(c.fire, "x") == "BAD_ARG"
    assert c.fire(str(tok))["ok"]                       # a numeric string token works
    c.wait_event("RESET", W(20))


def test_reel_tow_and_retrieve_refusals(pair):
    mb, c = pair
    assert err_of(c.cmd, "reel", until="sideways") == "BAD_ARG"
    assert err_of(c.tow, max_n=TOW_LIMIT_MAX_N + 1) == "BAD_ARG"   # tow cap at the dart (D51.md section 8)
    assert err_of(c.cmd, "reel", duty=1.5) == "BAD_ARG"
    assert err_of(c.retrieve, max_s=2) == "BAD_ARG"
    m = c.event_mark()
    assert c.retrieve()["ok"] and names_since(c, m) == ["SEATED"]   # already seated
    cock_ready(c)
    for cmd in (c.retrieve, c.reel, c.tow):              # drawn: the dart sits in the carriage, nothing to pull
        assert err_of(cmd) == "NOT_AT_REST"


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
    """With the dart close, the line's turn over the front of the launcher would push the carriage off its stop, so a
    tow or reel in is capped by the line out (three springs: 40 N only from about 2.3 m, 50 N from about 3.8 m; two hold two thirds of that)."""
    mb, c = pair
    cap = tow_cap_n
    assert cap(2.3) == pytest.approx(40, abs=1) and cap(4.0) == pytest.approx(50, abs=0.5)
    assert cap(2.3, 2) == pytest.approx(27, abs=0.5) and cap(4.3, 2) == pytest.approx(35, abs=0.5)      # PROTOCOL.md: the dart 2 and 4 m away
    assert cap(None) < cap(0.5) < cap(0.9) < 40 and cap(6.0) == 50
    shoot(mb, c)
    with mb.lock:
        mb.world.dart, mb.world.slack_m = "anchored", 0.1
    c.set("line_m", 0.9)
    assert c.get("tow_cap_n")["val"] == pytest.approx(cap(0.9), abs=0.11)
    e = run(c, "tow", "LIMIT", 60, max_n=45)
    # the cap follows line_m down while the slack comes in
    assert e["capped"] is True and cap(0.6) <= e["max_n"] <= cap(0.9) + 0.1 and e["holding"] is True
    c.stop()
    c.set("line_m", 6.0)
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
    assert c.jog(1, ms=200)["ok"]                       # forward at rest: toward the first tooth
    time.sleep(W(0.4) - 0.9)
    rest(c)
    assert c.jog(-1, ms=200)["ok"]
    time.sleep(W(0.4) - 0.9)
    rest(c)
    with pytest.raises(ValueError):
        c.jog(0)
    assert err_of(c.cmd, "jog", dir=0) == "BAD_ARG"
    # forward ends by itself where the carriage leaves its stop: a jog never draws the spring
    m = c.event_mark()
    while c.cmd("jog", dir=1, ms=1500, check=False)["ok"]:
        time.sleep(0.02)
    e = c.wait_event("ABORTED", W(3), since=m, fail_on_abort=False, pred=lambda e: e["what"] == "JOG")
    assert "use cock" in e["why"]
    t = c.wait_tel(lambda t: t["state"] == "IDLE", W(2))
    assert t["phase"] == "COCKING" and t["cock_deg"] < 15
    assert err_of(c.jog, 1) == "WOULD_FIRE"
    cock_ready(c)
    assert err_of(c.jog, 1) == "WOULD_FIRE"             # never forward from COCKED
    # backward against the seated dart: stops at the jog tension (10 N)
    m = c.event_mark()
    c.jog(-1, ms=1500)
    e = c.wait_event("ABORTED", W(3), since=m, fail_on_abort=False, pred=lambda e: e["what"] == "JOG")
    assert e["why"] == "tension limit"


def test_faults_clear_and_estop(pair):
    mb, c = pair
    mb.fail_next["cock"] = "STALL"
    m = c.event_mark()
    c.cock()
    with pytest.raises(BaseError) as ei:
        c.wait_event("READY", W(80), since=m)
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
    assert s["phase"] == "COCKED" and s["cock_known"] is False   # the angle count is lost: drawn, take up first
    assert err_of(c.arm) == "NOT_READY" and err_of(c.reel) == "NOT_AT_REST"
    m = c.event_mark()
    c.cock()                                            # only the take-up: no forward drive any more
    c.wait_event("READY", W(20), since=m)
    assert isinstance(c.arm(), int)


def test_current_wire_off_refuses_every_motion(pair):
    """A stopped motor that seems to draw current: the current wire is loose, no trip would work."""
    mb, c = pair
    mb.idle_amps = 9.0
    for cmd in (c.cock, c.tow, lambda: c.jog(-1), c.arm):
        assert err_of(cmd) == "CURRENT_SENSOR"
    mb.idle_amps = 0.0
    assert c.jog(-1, ms=100)["ok"]


def test_settings_and_cal(pair):
    mb, c = pair
    assert c.get("fw")["val"] == FW and c.get("rail_deg")["val"] == 34     # the fixed rail (params D51)
    assert c.set("limit_n", 35)["ok"] and c.get("limit_n")["val"] == 35
    assert err_of(c.set, "limit_n", 60) == "OUT_OF_RANGE"
    assert err_of(c.set, "drum_deg", 1) == "BAD_KEY"
    assert err_of(c.get, "aim_deg") == "BAD_KEY"
    assert err_of(c.set, "takeup_m", 0.3) == "BAD_KEY" and err_of(c.set, "cock_stop_deg", 420) == "OUT_OF_RANGE"
    assert c.get("tension_cal")["val"] is False
    c.set("k_n_per_a", 13.0)
    assert c.get("tension_cal")["val"] is True
    assert c.cal("factory")["ok"] and c.get("k_n_per_a")["val"] == FACTORY["k_n_per_a"]
    c.cock()
    assert err_of(c.set, "k_n_per_a", 12) == "BUSY"     # never under a running motor
    assert err_of(c.cal, "rest") == "BUSY"
    c.wait_event("READY", W(80))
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
    c.set("host_timeout_s", 2 / SCALE)                  # real time in the mock
    m = c.event_mark()
    c.cmd("retrieve")
    e = c.wait_event("ABORTED", W(4), since=m, fail_on_abort=False, pred=lambda e: e["what"] == "HOST")
    assert e["why"] == "host silent"
    assert [(x["what"], x["why"]) for x in c.events(m)] == [("RETRIEVE", "stop"), ("HOST", "host silent")]


def test_client_keepalive_sets_the_watchdog_and_survives_a_restart():
    """BaseClient(keepalive_s): the base's host watchdog is set by itself at every (re)connect and base restart, and the
    pings keep it quiet; when the program stalls (or is killed), the motor stops."""
    a, b = pipe_pair()
    mb = MockBase(a, time_scale=1.0).start()
    c = BaseClient(b, reconnect_s=0.05, keepalive_s=1.2).start()
    try:
        assert c.wait_connected(2)
        until = lambda f, s=3.0: any(f() or time.sleep(0.02) for _ in range(int(s / 0.02)))
        assert until(lambda: mb.settings["host_timeout_s"] == 1.2)
        with mb.lock:
            mb.world.dart, mb.line_m = "free", 30.0
        m = c.event_mark()
        c.retrieve()
        time.sleep(2.0)
        assert c.tel["state"] == "RETRIEVE"            # the pings alone keep it running
        # the base restarts without a link drop: the setting is back to 0 and is set again
        mb.settings["host_timeout_s"] = 0.0
        mb._send({"evt": "HELLO", "fw": FW, "reset": "WATCHDOG"})
        assert until(lambda: mb.settings["host_timeout_s"] == 1.2)
        # the program dies (no goodbye): the motor stops
        c._stop.set()
        assert until(lambda: mb.state == "IDLE", 4.0)
    finally:
        c.close(); mb.stop()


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

    act("cock", "READY", 130)
    tok = c.cmd("arm")["token"]
    act("fire", "RESET", 40, token=tok)
    c.wait_tel(lambda t: t["state"] == "IDLE", w(2))
    c.cmd("set", key="line_m", val=4.0)
    scenario("anchor")
    act("tow", "LIMIT", 60, max_n=20)
    act("stop", "ABORTED", 2)
    scenario("free")
    act("retrieve", "SEATED", 150, max_s=150)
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
    mb.world.flight = lambda t: 4.0 * min(1.0, t)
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
