"""BaseClient against the REAL base firmware (firmware/base base_logic.h, fw base-3.0.8, + its physics model
test/sim.h) via basesim, following the one sequence: cock (small steps, COCKED, READY), arm, fire (FIRED, RESET), the
gentle wind-in, tow (LIMIT holding), stop, the dart lets go, retrieve (SEATED).

Skipped when jetson/tools/basesim/basesim is missing and cannot be built (make -C jetson/tools/basesim, which needs the
firmware sources, see jetson/tools/basesim/README.md). Marked slow (python3 -m pytest -m slow, check_all.sh). The
simulator runs at SPEED times real time; firmware timings below are in simulated seconds and converted with T().

The tests run in file order on one simulator (one shot). They use only BaseClient.cmd / wait_event / wait_tel and the
basesim scenario lines ("#sim anchor M", "#sim free", "#sim dump").
"""
import os
import time

import pytest

from grappstar.comms.base import BaseError

from basesim_transport import find_basesim, start_basesim
from grappstar.comms.mock_base import COCK_STOP_DEG, RELEASE_DEG, TOKEN_S   # the spec numbers of the firmware build (params_gen.h)

SPEED = float(os.environ.get("GRAPPSTAR_BASESIM_SPEED", "8"))
BIN = find_basesim(build=True)
pytestmark = [pytest.mark.slow,
              pytest.mark.skipif(BIN is None, reason="basesim not built and cannot be built (no firmware sources?)")]

TEL_KEYS = ["state", "phase", "cock_deg", "wiper_deg", "rpm", "amps", "line_m", "tension_n", "sw", "fault", "vbat"]
FLIGHT_M = 3.5


def T(sim_s):
    """Wall seconds for sim_s simulated seconds, with slack for a loaded machine."""
    return sim_s / SPEED * 1.5 + 2.0


@pytest.fixture(scope="module")
def base():
    proc, c = start_basesim(BIN, speed=SPEED, flight=FLIGHT_M, creep_hold=1.5 * SPEED)   # a dart in the carriage, a free dart after the shot
    yield c
    c.close()
    assert proc.poll() is not None


def run(c, name, evt, sim_s, **args):
    """Send an action, expect ok, wait for its completion event (FAULT / ABORTED / ok:false raise BaseError)."""
    mark = c.event_mark()
    c.cmd(name, **args)
    return c.wait_event(evt, timeout=T(sim_s), since=mark)


def refused(c, name, **args):
    r = c.cmd(name, check=False, **args)
    assert r["ok"] is False, r
    return r["err"]


def at_rest(c, sim_s=2, pred=lambda t: True):
    return c.wait_tel(lambda t: t["state"] in ("IDLE", "READY", "HOLD") and pred(t), T(sim_s), what="at rest")


def truth(c):
    """The simulator's truth ("#sim dump" answers with a SIM event)."""
    m = c.event_mark()
    c.transport.sim("dump")
    return c.wait_event("SIM", 2.0, since=m)["sim"]


# ------------------------------------------------------------------------------------------------ link
def test_ping_status(base):
    r = base.cmd("ping")
    assert r["ok"] and r["fw"].startswith("base-3.") and isinstance(r["t"], int)
    s = base.cmd("status")
    assert s["phase"] == "REST" and s["seated"] is True and s["ready"] is False
    assert any(e["evt"] == "HELLO" for e in base.events()) and any(e["evt"] == "BOOT" for e in base.events())
    assert refused(base, "mode", to="LAUNCH") == "UNKNOWN_CMD"         


def test_telemetry_shape_and_rate(base):
    t = base.wait_tel(lambda t: True, 2)
    assert list(t.keys()) == TEL_KEYS
    assert t["state"] == "IDLE" and t["phase"] == "REST" and t["fault"] is None
    assert t["tension_n"] is None and t["vbat"] > 12
    assert {"H", "S"} <= set(t["sw"])
    n = [0]
    base.add_tel_callback(lambda _t: n.__setitem__(0, n[0] + 1))
    t0 = time.monotonic()
    time.sleep(2.0)
    hz = n[0] / ((time.monotonic() - t0) * SPEED)          # per simulated second
    assert 7 <= hz <= 12, hz                              # 10 Hz idle


# ------------------------------------------------------------------------------------------------ the shot
def test_cock_ready(base):
    mark = base.event_mark()
    base.cmd("cock")
    t = base.wait_tel(lambda t: t["state"] == "COCK" and t.get("step"), T(20))
    assert list(t.keys()) == TEL_KEYS + ["step"]            # the step key comes last, only while cocking or firing
    e = base.wait_event("COCKED", T(90), since=mark)
    assert e["ok"] and abs(e["cock_deg"] - COCK_STOP_DEG) < 3 and e["seated"] is True
    r = base.wait_event("READY", T(5), since=mark)
    assert r["ok"] and 20 <= r["steps"] <= 32
    t = at_rest(base, pred=lambda t: t["state"] == "READY")
    assert t["phase"] == "COCKED" and "H" not in t["sw"] and "S" not in t["sw"]
    assert base.cmd("status")["ready"] is True
    assert refused(base, "retrieve") == "NOT_AT_REST" and refused(base, "creep", slack_m=0.1) == "NOT_AT_REST"
    assert refused(base, "jog", dir=1) == "WOULD_FIRE"
    assert refused(base, "cal", what="rest") == "SWITCH_DISAGREE"
    tr = truth(base)
    # the count only errs ahead: the true big gear angle is at or a little short of the cock stop, never past it
    assert tr["slack"] < 0.01 and tr["shots"] == 0 and COCK_STOP_DEG - 40 < tr["cock_ph"] <= COCK_STOP_DEG + 1


def test_arm_bad_token_then_fire(base):
    tok = base.cmd("arm")["token"]
    assert isinstance(tok, int) and 100000 <= tok <= 999999
    assert refused(base, "fire", token=tok + 1 if tok < 999999 else tok - 1) == "BAD_TOKEN"
    assert refused(base, "fire", token=tok) == "NOT_ARMED"   # a wrong token burns the arm
    r = base.cmd("arm")
    assert r["valid_ms"] == 1000 * TOKEN_S
    mark = base.event_mark()
    base.cmd("fire", token=r["token"])
    f = base.wait_event("FIRED", T(60), since=mark)
    assert RELEASE_DEG - 12 < f["cock_deg"] < RELEASE_DEG + 40   # the count only errs ahead (up to about 36 deg)
    base.wait_event("RESET", T(10), since=mark)
    t = at_rest(base, pred=lambda t: t["phase"] == "REST")
    assert t["line_m"] is None and "H" in t["sw"] and "S" not in t["sw"]
    tr = truth(base)
    assert tr["shots"] == 1 and tr["dart_in"] is False and tr["dry_fires"] == 0
    assert tr["slack_at_shot"] < 0.01                       # the line was tight at the shot


def test_gentle_wind_in(base):
    """creep winds the loose line in and ends by itself; only the simulated host silence differs from a real one (the
    deadman is lengthened: the client pings in real time)."""
    base.cmd("set", key="line_m", val=FLIGHT_M)
    mark = base.event_mark()
    base.creep(0.1)
    t0 = time.time()
    while True:
        time.sleep(0.05)
        r = base.cmd("creep", check=False)
        if not r["ok"]:
            assert r["err"] == "NOT_RUNNING"
            break
        assert time.time() - t0 < T(60)
    e = base.wait_event("CREEP", T(2), since=mark)
    assert e["why"] in ("length", "tension") and 0.08 < e["wound_m"] < 0.27


def test_tow_holds_at_the_limit(base):
    base.cmd("set", key="line_m", val=FLIGHT_M)
    base.transport.sim(f"anchor {FLIGHT_M - 0.3}")         # the dart anchored, 0.3 m of slack
    e = run(base, "tow", "LIMIT", 60, max_n=30)
    assert e["holding"] is True and e["max_n"] == 30 and e["tension_n"] >= 29
    t = base.wait_tel(lambda t: t["state"] == "HOLD", T(2))
    assert t["tension_n"] >= 29
    tr = truth(base)
    assert tr["tension_n"] < 40                             # calibrated: the estimate is close to the truth
    m = base.event_mark()
    base.cmd("tow", max_n=30)                               # re-sent at the limit: stays held
    assert base.wait_event("LIMIT", T(2), since=m)["why"] == "already at the limit"
    assert refused(base, "tow", max_n=51) == "BAD_ARG"      # the tow cap at the dart


def test_stop_release_and_retrieve(base):
    e = run(base, "stop", "ABORTED", 2)
    assert e["what"] == "HOLD"
    base.transport.sim("free")                              # the dart lets go
    e = run(base, "retrieve", "SEATED", 150, max_s=150)
    t = base.wait_tel(lambda t: "S" in t["sw"], T(2))
    assert t["line_m"] == 0 and t["phase"] == "REST" and t["state"] == "IDLE"
    tr = truth(base)
    assert tr["dart_in"] is True and tr["peak_n"] < 45


def test_second_cock_after_the_reload(base):
    e = run(base, "cock", "READY", 100)
    assert e["ok"]
    assert base.cmd("status")["ready"] is True and base.cmd("status")["seated"] is True
