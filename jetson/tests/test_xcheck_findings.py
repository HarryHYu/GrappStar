"""Cross-check for the base (base-3.0.8): the mock follows the real firmware logic (refusal probes against basesim), the
seated latch, and the mission helpers that read the contacts and limits."""
import os
import threading
import time

import pytest

from grappstar.comms.base import BASE_FW, BaseError, TOW_LIMIT_MAX_N
from grappstar.comms.dart import Dart
from grappstar.comms.mock_base import (COCK_STOP_DEG, FACTORY, FW, LIMIT_MAX_N, LIMIT_N, PARAMS_VERSION, RELEASE_DEG,
                                       connected_pair)
from grappstar.jlog import JLog
from grappstar.mission import Mission, MissionConfig, dart_seated

SCALE = 20.0


def W(sim_s):
    return sim_s / SCALE * 1.5 + 1.0


def err_of(fn, *a, **kw):
    with pytest.raises(BaseError) as ei:
        fn(*a, **kw)
    return ei.value.err


def run(c, name, evt, sim_s, **args):
    m = c.event_mark()
    c.cmd(name, **args)
    return c.wait_event(evt, W(sim_s), since=m)


@pytest.fixture
def pair():
    mb, c = connected_pair(time_scale=SCALE)
    c.wait_tel(lambda t: True, 2)
    yield mb, c
    c.close()
    mb.stop()


# ------------------------------------------------------------------ the mock follows base-3.0.8
def test_mock_version_params_and_d51_settings(pair):
    mb, c = pair
    assert FW in BASE_FW and c.get("fw")["val"] == FW
    assert c.get("params")["val"] == PARAMS_VERSION and "D51" in PARAMS_VERSION
    # the mock's spec numbers come from params_gen.h (the firmware build), which the generator writes from params.py
    from grappstar.campose import load_params
    assert c.get("k_n_per_a")["val"] == FACTORY["k_n_per_a"] == pytest.approx(load_params().D51["tension"]["k_n_per_a"], abs=0.01)
    assert c.get("tension_offset_n")["val"] == FACTORY["tension_offset_n"]
    assert LIMIT_MAX_N == TOW_LIMIT_MAX_N == 50     # the tow cap at the dart (D51.md section 8; the client checks it too)
    assert c.get("limit_n")["val"] == LIMIT_N and err_of(c.set, "limit_n", TOW_LIMIT_MAX_N + 1) == "OUT_OF_RANGE"
    assert c.get("cock_stop_deg")["val"] == COCK_STOP_DEG
    assert err_of(c.set, "cock_stop_deg", RELEASE_DEG - 10) == "OUT_OF_RANGE" 
    assert c.get("takeup_n")["val"] == FACTORY["takeup_n"]
    assert c.get("require_seated")["val"] is True and c.get("require_taut")["val"] is False
    for gone in ("gap_close_deg", "aim_home_deg", "drum_deg", "wraps", "takeup_m"):
        assert err_of(c.get, gone) == "BAD_KEY"


def test_mock_seated_contact_at_home_and_the_cock_latch(pair):
    """SW_SEATED reads the dart only with the carriage home; the reading taken at the cock counts while COCKED."""
    mb, c = pair
    t = c.wait_tel(lambda t: True, 1)
    assert t["sw"].get("S") == 1 and dart_seated(t) is True
    m = c.event_mark()
    c.cock()
    assert c.wait_event("COCKED", W(90), since=m)["seated"] is True
    c.wait_event("READY", W(5), since=m)
    t = c.wait_tel(lambda t: t["state"] == "READY", 2)
    assert "S" not in t["sw"] and "H" not in t["sw"] and dart_seated(t) is None
    assert c.status()["seated"] is True and c.arm()            # the dart seated at the cock still counts
    c.stop()
    with mb.lock:
        mb.seated_at_cock = False                               # a restart while drawn loses the reading
    assert err_of(c.arm) == "NOT_SEATED"
    c.set("require_seated", False)
    assert err_of(c.arm) == "SPRINGS_NEED_DART"
    c.set("require_seated", True)
    assert c.cal("seated")["ok"] and c.arm()                    # the operator confirms it by eye


def test_mock_refusals_match_basesim():
    """The same refusal probes and short sequences against the real firmware logic (basesim) and the mock."""
    from basesim_transport import find_basesim, start_basesim
    binary = find_basesim(build=True)
    if binary is None:
        pytest.skip("basesim not built and cannot be built (make -C jetson/tools/basesim)")
    speed = 20.0

    def ans(c, name, **a):
        r = c.cmd(name, check=False, **a)
        out = "ok" if r.get("ok") else r.get("err")
        time.sleep(0.25)
        if (c.tel or {}).get("state") not in ("IDLE", "READY", None):
            c.cmd("stop", check=False)
            time.sleep(0.4)
        return out

    def go(c, name, evt, sim_s, **a):
        m = c.event_mark()
        c.cmd(name, **a)
        return c.wait_event(evt, sim_s / speed * 2 + 3, since=m)

    def probe(c, dart):
        res = {}
        res["REST arm"] = ans(c, "arm")
        res["REST fire"] = ans(c, "fire", token=123456)
        res["REST reel max_n 60"] = ans(c, "reel", max_n=60)
        res["REST tow max_n 0"] = ans(c, "tow", max_n=0)
        res["REST retrieve max_s 2"] = ans(c, "retrieve", max_s=2)
        res["REST reel until x"] = ans(c, "reel", until="x")
        res["REST jog dir 0"] = ans(c, "jog", dir=0)
        res["set takeup_n 200"] = ans(c, "set", key="takeup_n", val=200)
        res["creep slack 2"] = ans(c, "creep", slack_m=2)
        res["creep alone"] = ans(c, "creep")
        res["creep seated"] = ans(c, "creep", slack_m=0.1)
        res["set limit_n 51"] = ans(c, "set", key="limit_n", val=51)
        res["get drum_deg"] = ans(c, "get", key="drum_deg")
        res["cal seated at rest"] = ans(c, "cal", what="seated")
        m = c.event_mark()
        res["seated retrieve"] = ans(c, "retrieve")
        res["seated retrieve events"] = [e.get("evt") for e in c.events(m)]
        dart("unload")
        time.sleep(0.4)
        res["no dart cock"] = ans(c, "cock")
        c.cmd("set", key="require_seated", val=False, check=False)
        res["no dart cock, require_seated off"] = ans(c, "cock")
        c.cmd("set", key="require_seated", val=True, check=False)
        dart("load")
        time.sleep(0.4)
        res["READY ok"] = go(c, "cock", "READY", 100).get("ok")
        time.sleep(0.4)
        res["COCKED retrieve"] = ans(c, "retrieve")
        res["COCKED creep"] = ans(c, "creep", slack_m=0.1)
        res["COCKED jog +1"] = ans(c, "jog", dir=1, ms=200)
        res["COCKED cal rest"] = ans(c, "cal", what="rest")
        res["COCKED set k busy?"] = ans(c, "set", key="k_n_per_a", val=c.cmd("get", key="k_n_per_a", check=False).get("val"))
        m = c.event_mark()
        c.cmd("cock")
        time.sleep(0.3)
        res["READY cock events"] = [e.get("evt") for e in c.events(m)]
        tok = c.cmd("arm")["token"]
        res["bad token"] = ans(c, "fire", token=tok + 1 if tok < 999999 else tok - 1)
        res["after bad token"] = ans(c, "fire", token=tok)
        for k in ("fw", "params", "require_taut", "takeup_n", "k_n_per_a", "limit_n", "cock_stop_deg"):
            res["get " + k] = c.cmd("get", key=k, check=False).get("val")
        caps = []                                     # the close-tow cap at a few line_m, compared with a tolerance
        for line in (0.4, 0.8, 1.0, 1.3, 3.5):
            c.cmd("stop", check=False)
            c.cmd("set", key="line_m", val=line, check=False)
            caps.append(c.cmd("get", key="tow_cap_n", check=False).get("val"))
        res["_caps"] = caps
        return res

    proc, real = start_basesim(binary, speed=speed)
    try:
        real.wait_tel(lambda t: True, 3)
        r_real = probe(real, lambda what: real.transport.sim(what))
    finally:
        real.close()
    mb, c = connected_pair(time_scale=speed)
    try:
        c.wait_tel(lambda t: True, 3)

        def dart(what):
            with mb.lock:
                mb.world.dart = "free" if what == "unload" else "seated"
        r_mock = probe(c, dart)
    finally:
        c.close()
        mb.stop()
    caps_real, caps_mock = r_real.pop("_caps"), r_mock.pop("_caps")
    assert all(isinstance(a, (int, float)) for a in caps_real)
    assert caps_mock == pytest.approx(caps_real, abs=0.15), (caps_mock, caps_real)
    assert r_mock == r_real
    assert r_real["no dart cock"] == "NOT_SEATED" and r_real["no dart cock, require_seated off"] == "SPRINGS_NEED_DART"
    assert r_real["COCKED jog +1"] == "WOULD_FIRE"
    assert r_real["seated retrieve events"] == ["SEATED"] and r_real["READY cock events"] == ["COCKED", "READY"]


# ------------------------------------------------------------------ mission helpers
class FakeDart:
    last = {"phase": "IDLE"}

    def status(self):
        return {"phase": "IDLE"}

    def safe_stop(self, **k):
        return True


def test_recover_fires_a_drawn_launcher_into_a_clear_area(tmp_path):
    """Recover dart with the launcher part drawn (STOP during the cock) offers only a shot into a clear area (tether on),
    then retrieves the dart into the carriage."""
    mb, c = connected_pair(time_scale=SCALE)
    try:
        c.wait_tel(lambda t: True, 2)
        m0 = c.event_mark()
        c.cock()
        c.wait_tel(lambda t: t["state"] == "COCK" and (t.get("cock_deg") or 0) > 150, W(60))
        c.stop()                                                   # left part drawn
        c.wait_event("ABORTED", W(2), since=m0, fail_on_abort=False)

        def landed():
            with mb.lock:
                mb.world.dart = "free"
        mb.world.on_fire = lambda: threading.Timer(0.2, landed).start()
        cfg = MissionConfig(reset_timeout_s=5)
        m = Mission(c, FakeDart(), {}, None, JLog(str(tmp_path / "m.jsonl")), cfg=cfg, analyse=lambda *a, **k: {})
        m.start(recover=True)
        seen = []
        t_end = time.time() + 60
        while m.running() and time.time() < t_end:
            p = m.prompt
            if p is not None and p.answer is None and p.id not in [s[0] for s in seen]:
                seen.append((p.id, list(p.choices)))
                want = [ch for ch in p.choices if ch != "Abort" and "Retry" not in ch]
                m.answer(p.id, want[0] if want else "Abort")
            time.sleep(0.02)
        m.thread.join(5)
        cmds = [r.get("cmd") for r in mb.received]
        assert any("Fire into a clear area" in ch for _, ch in seen), seen
        assert "fire" in cmds and "decock" not in cmds
        assert c.status()["phase"] == "REST"
    finally:
        c.close()
        mb.stop()


def test_dart_seated_reads_only_at_home():
    assert dart_seated({"sw": {"H": 1, "S": 1}}) is True
    assert dart_seated({"sw": {"H": 1}}) is False
    assert dart_seated({"sw": {"I": 1}}) is None                    # carriage drawn: unreadable
    assert dart_seated({}) is None


# ------------------------------------------------------------------ dart polling (fw-10)
def test_wait_phase_reads_the_poller_cache():
    """fw-10: with the App's 5 Hz poller running, wait_phase reads its cache instead of adding GETs (at most the first
    read, while the cache still predates the wait: a status from before the command never counts)."""
    from grappstar.comms.dart import DartError
    d = Dart("127.0.0.1:9", timeout=0.2, retries=0)
    gets = []

    def no_dart(path, timeout=None, retries=None):
        gets.append(path)
        raise DartError("no dart here")
    d._get = no_dart
    stop = threading.Event()

    def poller():                                                    # stands in for DartPoller
        while not stop.is_set():
            with d._lock:
                d.last, d.last_t = {"phase": "ANCHORED", "seq": "anchored", "event": "x"}, time.time()
            time.sleep(0.05)
    threading.Thread(target=poller, daemon=True).start()
    try:
        time.sleep(0.1)
        assert d.wait_phase("ANCHORED", 2.0)["phase"] == "ANCHORED"
        assert len(gets) <= 1, gets
        assert d.status_cached(0.3)["phase"] == "ANCHORED" and len(gets) <= 1
    finally:
        stop.set()
    time.sleep(0.1)
    with d._lock:
        d.last_t = time.time() - 1.0                                 # stale: a real GET
    with pytest.raises(DartError):
        d.status_cached(0.3)


# ------------------------------------------------------------------ the page
def test_page_has_no_d50_controls():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "grappstar", "ui", "static",
                     "index.html")
    html = open(p, encoding="utf-8").read()
    assert "under the front of the rail" in html
    assert "D51" not in html and "D29" not in html              # no document numbers on the page
    for gone in ("aim", "wrap", "unwrap", "tidy", "decock", "mode"):
        assert f'data-action="{gone}"' not in html
    assert 'data-action="cock"' in html and 'data-action="retrieve"' in html
