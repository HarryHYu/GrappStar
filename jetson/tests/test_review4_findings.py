"""Review round 4 (carried to D51): tests that show real bugs in grappstar/mission.py. Each test FAILS on the code as
reviewed and passes once the finding is fixed. A small fake base (no serial, no simulator) keeps each test under a few
seconds."""
import threading
import time

from grappstar.comms.base import BaseError, BaseTimeout
from grappstar.jlog import JLog
from grappstar.mission import Mission, MissionConfig


class FakeBase:
    """Just enough of BaseClient for Mission: records every command, telemetry under a condition variable."""

    def __init__(self, tel):
        self.cv = threading.Condition()
        self.tel = dict(tel)
        self.tel_t = time.time()
        self.session = 0
        self.connected = True
        self.sent = []                  # command names, in order
        self.vals = {"host_timeout_s": 0}
        self.in_wait_tel = threading.Event()
        self.raise_on = {}              # cmd name -> exception to raise
        self._evs = []

    # commands
    def cmd(self, name, timeout=None, check=True, **kw):
        with self.cv:
            self.sent.append(name)
        if name in self.raise_on:
            raise self.raise_on[name]
        if name == "stop":
            with self.cv:
                self.tel["state"] = "IDLE"
                self.tel_t = time.time()
                self.cv.notify_all()
        if name == "set":
            self.vals[kw["key"]] = kw["val"]
        if name == "get":
            return {"ok": True, "val": self.vals.get(kw["key"])}
        if name == "ping":
            return {"ok": True, "fw": "fake"}
        if name == "status":
            return dict(self.tel, ok=True)
        return {"ok": True}

    def ping(self, **kw): return self.cmd("ping", **kw)
    def status(self, **kw): return self.cmd("status", **kw)
    def stop(self, **kw): return self.cmd("stop", **kw)
    def clear(self, **kw): return self.cmd("clear", **kw)
    def cock(self, **kw): return self.cmd("cock", **kw)
    def retrieve(self, **kw): return self.cmd("retrieve", **kw)
    def set(self, key, val, **kw): return self.cmd("set", key=key, val=val, **kw)
    def get(self, key, **kw): return self.cmd("get", key=key, **kw)

    def safe_stop(self):
        self.stop()
        return True

    # events / telemetry
    def event_mark(self):
        return len(self._evs)

    def events(self, since=0):
        return self._evs[since:]

    def wait_event(self, names, timeout, since=None, **kw):
        time.sleep(min(timeout, 0.05))
        raise BaseTimeout("fake: no events")

    def wait_tel(self, pred, timeout, what="", fail_on_fault=True, session=None):
        t_end = time.monotonic() + timeout
        with self.cv:
            self.in_wait_tel.set()
            while True:
                if pred(self.tel):
                    return self.tel
                left = t_end - time.monotonic()
                if left <= 0:
                    raise BaseTimeout(what)
                self.cv.wait(left)


class FakeDart:
    last = {"phase": "IDLE"}
    last_t = 0.0

    def status(self):
        return {"phase": "IDLE"}

    def safe_stop(self, fast=False):
        return True

    def clock_offset(self):
        return None


def _mission(tmp_path, base, **cfg):
    c = MissionConfig(**cfg)
    return Mission(base, FakeDart(), {}, None, JLog(str(tmp_path / "m.jsonl")), cfg=c,
                   analyse=lambda *a, **k: {})


def _operator(m, answers, stop):
    """Answer each open prompt with the first matching choice from answers (else the last choice)."""
    def run():
        seen = set()
        while not stop.is_set():
            p = m.prompt
            if p is not None and p.answer is None and p.id not in seen:
                seen.add(p.id)
                pick = next((a for a in answers if a in p.choices), p.choices[-1])
                m.answer(p.id, pick)
            time.sleep(0.01)
    th = threading.Thread(target=run, daemon=True)
    th.start()
    return th


# ------------------------------------------------------------------ R4-1: a fault in a drawn step: ask, then the warning
def test_fault_while_cocking_asks_and_warns_the_launcher_is_drawn(tmp_path):
    """A fault during COCK leaves the spring part drawn. _do must ask Retry / Abort with the drawn warning (no de-cock
    in D51), and an Abort ends ABORTED (not FAILED) with the drawn message in the error."""
    base = FakeBase({"state": "FAULT", "phase": "COCKING", "fault": "STALL", "sw": {}})
    m = _mission(tmp_path, base, host_timeout_s=0)

    def cock():
        raise BaseError("cock", "STALL")
    m._sequence = lambda: m._do("COCK", cock)
    stop = threading.Event()
    texts = []

    def run():
        seen = set()
        while not stop.is_set():
            p = m.prompt
            if p is not None and p.answer is None and p.id not in seen:
                seen.add(p.id)
                texts.append(p.text)
                m.answer(p.id, "Abort")
            time.sleep(0.01)
    threading.Thread(target=run, daemon=True).start()
    m.start()
    m.thread.join(10)
    stop.set()
    assert m.state == "ABORTED", f"{m.state}: {m.error}"
    assert texts and "no de-cock" in texts[0], texts
    assert "DRAWN" in m.error and "shot into a clear area" in m.error, m.error
    assert "cock" not in base.sent and "decock" not in base.sent


# ------------------------------------------------------------------ R4-2: STOP ends base_idle's wait, then a motion
def test_stop_during_base_idle_wait_sends_no_motion(tmp_path):
    """base_idle waits for the base to rest (a RESET still running) before the next motion. The page STOP
    (act_stop: mission.abort, then base stop) itself makes the base IDLE, which ends that wait: the mission thread
    must not send the motion after STOP."""
    base = FakeBase({"state": "FIRE", "phase": "RESETTING", "sw": {}})   # the reset still running
    m = _mission(tmp_path, base, host_timeout_s=0)

    def seq():
        m.base_idle(timeout=5)
        m.go.cock()
    m._sequence = seq
    m.start()
    assert base.in_wait_tel.wait(3)
    time.sleep(0.05)
    # App.act_stop
    m.abort("operator STOP")
    base.safe_stop()
    i_stop = len(base.sent)
    m.thread.join(5)
    after = base.sent[i_stop:]
    assert "cock" not in after, f"motion command after STOP: {after}"


# ------------------------------------------------------------------ R4-3: host_timeout_s restore keeps a leaked value
def test_host_timeout_not_left_on_after_a_crashed_mission(tmp_path):
    """The keep-alive restores whatever host_timeout_s it read at start. If an earlier mission never restored it (the
    App crashed or was killed, which is exactly what the watchdog is for), the next mission reads the mission value
    1.5 and puts 1.5 back: from then on every manual move from the page longer than 1.5 s (cock, retrieve, jog) is
    ABORTED "host silent", because nothing pings the base outside a mission. The value is not in NVS, so it lasts
    until the base is power cycled."""
    base = FakeBase({"state": "IDLE", "phase": "REST", "sw": {"H": 1, "S": 1}})
    crashed = _mission(tmp_path, base, host_timeout_s=1.5)
    crashed._keepalive_start()          # mission 1: the process dies here (no _keepalive_stop)
    crashed._ka_stop.set()
    assert base.vals["host_timeout_s"] == 1.5
    m = _mission(tmp_path, base, host_timeout_s=1.5)
    m._sequence = lambda: None          # mission 2 after the App restart, ends normally
    m.start()
    m.thread.join(5)
    assert base.vals["host_timeout_s"] in (0, None), \
        f"host watchdog left at {base.vals['host_timeout_s']} s with no keep-alive running"


# ------------------------------------------------------------------ R4-4: recover with everything already home
def test_recover_with_the_dart_seated_at_rest_moves_nothing(tmp_path):
    """Recover with the dart seated and the launcher at rest: nothing to release, fire or retrieve. It must end DONE
    without any motion command."""
    base = FakeBase({"state": "IDLE", "phase": "REST", "sw": {"H": 1, "S": 1}, "line_m": 0})
    m = _mission(tmp_path, base, host_timeout_s=0)
    stop = threading.Event()
    _operator(m, ["Base may move", "Abort"], stop)
    m.start(recover=True)
    m.thread.join(10)
    stop.set()
    moves = [c for c in base.sent if c in ("cock", "arm", "fire", "reel", "tow", "retrieve", "jog")]
    assert m.state == "DONE" and not moves, f"{m.state}: {m.error} / {base.sent}"
