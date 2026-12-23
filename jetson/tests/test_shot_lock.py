"""After a fire without a seen shot the console refuses clear, cock and everything that moves, until a person says what they saw."""
import io
import json
import os
import subprocess
import sys
import time

import pytest

from basesim_transport import find_basesim, start_basesim
from grappstar import cli
from grappstar.comms.shot_lock import FRONT, GEAR, HARD, LEVER, Locked, ShotLock

MOVES = ("clear", "cock", "arm", "fire", "jog", "reel", "tow", "retrieve", "creep", "cal")
OK = ("status", "ping", "get", "set", "stop", "estop")


class Base:
    """A base that answers what it is told to; sent: what really went out."""

    def __init__(self, home=False, why="", reply=None):
        self.sent, self.cbs, self.why, self.reply = [], [], why, reply or {"ok": True}
        self.tel = {"state": "FAULT", "phase": "COCKED", "sw": {"H": 1} if home else {}}

    def add_evt_callback(self, cb): self.cbs.append(cb)
    def add_tel_callback(self, cb): pass
    def evt(self, **e): [cb(e) for cb in self.cbs]

    def cmd(self, name, **kw):
        if name == "status":
            return {"ok": True, "why": self.why} if self.why else {"ok": True}
        self.sent.append(name)
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


def tried(lock, name):
    try:
        lock.cmd(name)
        return True
    except Locked:
        return False


def test_free_before_a_shot_and_after_a_seen_one():
    b = Base(); k = ShotLock(b)
    assert all(tried(k, n) for n in MOVES if n != "fire")
    k.cmd("fire", token=1)
    b.evt(evt="FIRED")
    assert not tried(k, "cock")                                 # FIRED alone proves nothing
    b.evt(evt="RESET", ok=True)
    assert tried(k, "cock") and not os.path.exists(k.path)


@pytest.mark.parametrize("why", ["no release seen (SW_HOME did not close)", "wiper over 5.0 A", "fire cycle took too long"])
def test_the_three_ends_of_a_jammed_shot_lock(why):
    b = Base(); k = ShotLock(b)
    k.cmd("fire", token=1)
    b.evt(evt="FAULT", code="BAD_STATE", why=why); b.why = why
    n = len(b.sent)
    assert not any(tried(k, x) for x in MOVES) and len(b.sent) == n     # nothing went out
    assert all(tried(k, x) for x in OK)
    with pytest.raises(Locked) as e:
        k.cmd("cock")
    assert "NO SHOT SEEN" in str(e.value) and FRONT in str(e.value) and "NOT sent" in str(e.value)


def test_it_survives_a_closed_console_and_a_broken_file(tmp_path):
    b = Base(); ShotLock(b).cmd("fire", token=1)
    k = ShotLock(Base())
    assert not tried(k, "clear")
    open(k.path, "w").write("{half")
    assert not tried(ShotLock(Base()), "clear")


def test_refused_fire_does_not_lock_but_a_lost_answer_does():
    k = ShotLock(Base(reply={"ok": False, "err": "NOT_SEATED"}))
    assert k.cmd("fire", token=1)["err"] == "NOT_SEATED" and not k.why
    k = ShotLock(Base(reply=TimeoutError()))
    with pytest.raises(TimeoutError):
        k.cmd("fire", token=1)
    assert k.why


def test_a_missing_shot_of_another_program_is_seen_in_the_status():
    k = ShotLock(Base(why="no release seen (SW_HOME did not close)"))
    assert not tried(k, "clear") and not tried(ShotLock(Base()), "cock")


def test_only_the_right_sentence_opens_and_it_must_fit_the_lever():
    b = Base(home=False, why="no release seen (SW_HOME did not close)"); k = ShotLock(b)
    k.shut(b.why)
    for s in ("i looked", "I looked, all fine", "yes", "the sled is there", FRONT):     # the lever says: not at the front
        k.looked(s)
        assert not tried(k, "cock"), s
    assert k.looked("cock") is None and k.looked("status") is None
    assert "20 cm" in k.looked(FRONT)
    assert "cuts the line BETWEEN DRUM AND RAIL" in k.looked(HARD) and not tried(k, "clear")
    assert "LOADED" in k.looked("I looked. The sled is on the gear, the line is soft!")
    assert tried(k, "clear")                                    # the base still shows the old fault: it must not lock again
    assert tried(ShotLock(b), "clear")                          # nor in the next single command
    b.why = ""
    assert tried(k, "cock")
    b.why = "no release seen (SW_HOME did not close)"
    assert not tried(k, "cock")                                 # a new one locks


def test_front_and_broken_lever():
    k = ShotLock(Base(home=True)); k.shut("x")
    assert "IS at the front" in k.looked(GEAR) and k.why
    assert "cal rest" in k.looked("I LOOKED the sled is at the front") and not k.why
    k = ShotLock(Base(home=False)); k.shut("x")
    assert "Not opened" in k.looked(FRONT) and "repair the lever" in k.looked(LEVER) and not k.why


def test_not_while_the_shot_runs_and_not_without_data():
    b = Base(); k = ShotLock(b); k.cmd("fire", token=1); b.tel["state"] = "FIRE"
    assert "still running" in k.looked(GEAR) and k.why
    with pytest.raises(Locked, match="still running"):
        k.cmd("clear")
    b.tel = None
    assert "no data" in k.looked(GEAR) and k.why


def test_in_the_console():
    b = Base(); ShotLock(b).cmd("fire", token=1); b.sent.clear()
    out = io.StringIO()
    cli.base_console(b, io.StringIO(f"clear\ncock\ncal seatd\nstop\n{GEAR}\nclear\nquit\n"), out)
    t = out.getvalue()
    assert b.sent == ["stop", "clear"] and t.count("LOCKED") == 3 and "LOOKED Opened" in t and "ERROR" in t and "seated" in t


def _run(port, *args):
    r = subprocess.run([sys.executable, "-m", "grappstar", "base", *args, "--port", port], capture_output=True, text=True, timeout=60,
                       cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return r.returncode, r.stdout + r.stderr


def test_single_commands(tmp_path):
    from grappstar.comms.mock_base import serve_pty
    mb = serve_pty(time_scale=10)
    try:
        rc, t = _run(mb.pty_path, "cmd", "cal", "seatd")
        assert rc == 2 and "seated" in t
        rc, t = _run(mb.pty_path, "cmd", "get", "springs")
        assert rc == 0 and '"val"' in t, t
        with open(os.environ["GRAPPSTAR_SHOT_LOCK"], "w") as f:
            json.dump({"why": "no release seen"}, f)
        for a in (["cock"], ["clear"], ["cmd", '{"cmd": "cock"}'], ["reel"], ["tow"]):
            rc, t = _run(mb.pty_path, *a)
            assert rc == 3 and "NO SHOT SEEN" in t, (a, t)
        assert _run(mb.pty_path, "stop")[0] == 0
        rc, t = _run(mb.pty_path, "looked", FRONT)
        assert rc == 0 and "Opened" in t, t
        assert _run(mb.pty_path, "clear")[0] == 0
    finally:
        mb.stop()


@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
def test_with_the_real_program():
    """A shot that is seen opens the lock by itself; one that the front lever does not see keeps it shut."""
    proc, c = start_basesim(speed=10)
    try:
        for seen in (True, False):
            k = ShotLock(c)
            m = c.event_mark()
            assert k.cmd("cock", check=False)["ok"]
            c.wait_event("READY", timeout=60, since=m)
            if not seen:
                c.transport.sim("set swStuckOpen 1")            # the front lever stays silent: like a sled that hangs
            tok = k.cmd("arm", check=False)["token"]
            m = c.event_mark()
            assert k.cmd("fire", token=tok)["ok"] and k.why
            t0 = time.time()
            while time.time() - t0 < 60 and not [e for e in c.events(m) if e["evt"] in ("RESET", "FAULT")]:
                time.sleep(0.02)
            time.sleep(0.2)
            if seen:
                assert not k.why, c.events(m)
                c.transport.sim("load"); time.sleep(0.5)
            else:
                assert k.why and not tried(k, "clear") and not tried(k, "cock")
                assert "Opened" in k.looked(LEVER) and tried(k, "clear")
    finally:
        c.close()
