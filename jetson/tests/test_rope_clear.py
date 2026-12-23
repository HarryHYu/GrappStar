"""Before the winch pulls after a shot somebody must say that nobody stands at the rope: before the drills (the wind-in), before the check pull
and before the dart is brought home. "Wait" keeps everything still, no answer is no yes, STOP ends it."""
import io
import time

import pytest

from grappstar import cli
from grappstar.mission import DRILLS_PULL, ROPE_Q, MissionConfig
from mission_harness import Rig

PULLS = ("reel", "tow", "retrieve", "creep", "jog")
PLACES = {"ANCHOR": DRILLS_PULL, "CHECK": "It tests the anchor", "RETRIEVE": "It pulls the dart home"}


@pytest.fixture
def make(tmp_path):
    rigs = []

    def f(**kw):
        r = Rig(tmp_path, **kw)
        r.log2 = []                             # commands, and the answers to the question, in their order
        r.base.on_line = lambda d, o: r.log2.append(o.get("cmd")) if d == "tx" else None
        rigs.append(r)
        return r
    yield f
    for r in rigs:
        if r.m.running():
            r.m.abort("end of the test")
        r.close()


def pulls(r):
    return [c for c in r.log2 if c in PULLS]


def answer(r, a):
    def f(p):
        r.log2.append(a)
        return a
    return f


def wait_prompt(r, text, s=60):
    t0 = time.time()
    while not (r.m.prompt and text in r.m.prompt.text):
        assert r.m.running() and time.time() - t0 < s, (r.m.step, r.m.error)
        time.sleep(0.005)


def test_yes_comes_before_each_pull(make):
    r = make(drill_s=20.0)
    r.policy[ROPE_Q] = answer(r, "Pull")
    m = r.run(90)
    assert m.state == "DONE", m.error
    seq = [c for c in r.log2 if c in PULLS + ("Pull",)]
    first = [seq[i + 1] for i, c in enumerate(seq) if c == "Pull"]
    assert first == ["creep", "reel", "reel"] and seq[0] == "Pull"
    assert [t for t, _ in r.answers if ROPE_Q in t][0].startswith(ROPE_Q)


@pytest.mark.parametrize("step", list(PLACES))
def test_wait_then_yes(make, step):
    r = make()
    n = []

    def f(p):
        assert p.choices == ["Pull", "Wait"] and p.danger
        n.append((p.text, len(pulls(r))))
        return "Wait" if len(n) < 3 else "Pull"
    r.policy[PLACES[step]] = f
    m = r.run(90)
    assert m.state == "DONE", m.error
    assert len(n) == 3 and len({k for _, k in n}) == 1          # nothing was pulled between the first question and the yes
    assert "nothing moves" in n[1][0] and ROPE_Q in n[1][0]


@pytest.mark.parametrize("step", list(PLACES))
def test_no_answer_is_no_yes_and_stop_ends_it(make, step):
    r = make()
    r._stop.set()                               # the scripted operator goes; answered by hand below
    r._op.join(2)
    r._stop.clear()
    import threading
    threading.Thread(target=r._sync, daemon=True).start()
    r.m.start()
    t0 = time.time()
    while not (r.m.prompt and PLACES[step] in r.m.prompt.text):
        assert r.m.running() and time.time() - t0 < 90, (r.m.step, r.m.error)
        p = r.m.prompt
        if p is not None and p.answer is None and PLACES[step] not in p.text:
            r.m.answer(p.id, p.choices[0])
        time.sleep(0.005)
    n, drills = len(pulls(r)), r.md.phase
    time.sleep(1.5)                             # 30 s for the mock base and dart
    assert r.m.step == step and r.m.prompt is not None and len(pulls(r)) == n
    assert r.mb.state in ("IDLE", "READY", "HOLD") and r.md.phase == drills
    r.m.abort("operator STOP")
    r.m.thread.join(20)
    assert r.m.state == "ABORTED" and len(pulls(r)) == n


def test_without_the_wind_in_the_drills_need_no_question(make):
    r = make(cfg=MissionConfig(drag_in=False))
    m = r.run(90)
    assert m.state == "DONE", m.error
    asked = [t for t, _ in r.answers if ROPE_Q in t]
    assert len(asked) == 2 and not any(DRILLS_PULL in t for t in asked) and "creep" not in r.log2


def test_wind_in_switched_on_later_does_not_pull_without_the_question(make):
    r = make(cfg=MissionConfig(drag_in=False), drill_s=20.0)
    r.m.start()
    t0 = time.time()
    while r.md.phase != "ANCHORING":
        assert r.m.running() and time.time() - t0 < 60, (r.m.step, r.m.error)
        time.sleep(0.005)
    r.m.cfg.drag_in = True
    r.m.thread.join(90)
    assert r.m.state == "DONE" and "creep" not in r.log2


def test_not_anchored_and_brought_home_asks_too(make):
    r = make(verdict=["NO GO", "GO"])
    r.policy["NO GO"] = lambda p: next(c for c in p.choices if "eshoot" in c)
    r.policy["Dart is home"] = "Abort"
    r.m.start()
    r.m.thread.join(90)
    asked = [t for t, _ in r.answers if ROPE_Q in t]
    assert len(asked) == 1 and "brings" not in asked[0] and PLACES["RETRIEVE"] in asked[0], r.answers


# ------------------------------------------------ the console
class Client:
    connected, tel = True, {"state": "IDLE", "phase": "REST", "sw": {"H": 1}}

    def __init__(self): self.sent, self.cbs = [], []
    def add_evt_callback(self, cb): self.cbs.append(cb)
    def add_tel_callback(self, cb): pass

    def cmd(self, name, **kw):
        if name != "status":
            self.sent.append(name)
        return {"ok": True}


def console(lines, shot=True):
    c, out = Client(), io.StringIO()

    def feed():
        yield "status\n"
        if shot:
            [cb({"evt": "RESET", "ok": True}) for cb in list(c.cbs)]
        yield from (x + "\n" for x in lines)
    cli.base_console(c, feed(), out)
    return c.sent, out.getvalue()


def test_console():
    sent, said = console(["tow max_n=15", "pull", "tow max_n=20"])
    assert sent == ["tow", "tow"] and said.count(ROPE_Q) == 1            # the first pull after the shot
    sent, said = console(["retrieve", "wait", "wait", "pull"])
    assert sent == ["retrieve"] and said.count(ROPE_Q) == 3
    for lines, want in ((["tow max_n=15"], []), (["tow max_n=15", "stop", "pull"], ["stop"]), (["tow max_n=15", "yes", "pull"], []),
                        (["jog dir=-1 ms=300"], []), (["jog dir=1 ms=300"], ["jog"])):
        assert console(lines)[0] == want, lines
    assert console(["reel max_n=20"], shot=False)[0] == ["reel"]         # on the bench without a shot: as before
