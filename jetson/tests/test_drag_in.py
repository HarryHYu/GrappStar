"""The gentle wind-in while the dart drills in (mission.py _DragIn, base command creep): it runs only while the dart
itself reports "deploy + drills" or "drills finishing", every end condition stops it, and the dart anchors without it."""
import time

import pytest

from grappstar.ballistics import Ballistics
from grappstar.mission import DRILL_SEQS, MissionConfig
from mission_harness import SCALE, Rig

LOOSE = Ballistics.load().with_range(3.8).at_pitch()["overrun_m"]     # what runs off the drum after a landing at the harness' 3.8 m


class DragRig(Rig):
    """Records what the dart was doing at every creep and what the base did afterwards."""

    def __init__(self, tmp_path, drill_s=60.0, **kw):
        super().__init__(tmp_path, drill_s=drill_s, **kw)
        self.sent = []
        real = self.base.creep

        def creep(*a, **k):
            self.sent.append((self.md.seq, self.md.phase, self.m.step, a))
            return real(*a, **k)
        self.base.creep = creep

    def wait_creep(self, timeout=30.0):
        t0 = time.time()
        while not (self.mb.state == "CREEP" and len(self.sent) > 1):
            assert time.time() - t0 < timeout, f"no wind-in at {self.m.step}: {self.m.error} {self.sent}"
            time.sleep(0.005)

    def wait_done(self, timeout=60.0):
        self.m.thread.join(timeout)
        assert not self.m.thread.is_alive(), self.m.step
        return self.m

    def anchored(self, timeout=60.0):
        """Run on until the anchor is done (the next step, CHECK, has begun), then end the mission: saves the retrieve."""
        if not self.m.running():
            self.m.start()
        t0 = time.time()
        while self.m.step != "CHECK":
            assert self.m.running() and time.time() - t0 < timeout, (self.m.step, self.m.error, self.answers[-3:])
            time.sleep(0.01)
        self.m.abort("test over")
        self.m.thread.join(10)
        return self.m

    def creep_events(self):
        return [e for e in self.base.events(0) if e.get("evt") == "CREEP" or
                (e.get("evt") == "ABORTED" and e.get("what") == "CREEP")]


@pytest.fixture
def make(tmp_path):
    rigs = []

    def f(**kw):
        rigs.append(DragRig(tmp_path, **kw))
        return rigs[-1]
    yield f
    for r in rigs:
        r.close()


def test_sequence(make):
    """Landed upright with 0.2 m of loose line: winds it in, then short pulses, and the mission goes on to the end."""
    r = make(loose_m=0.2)
    m = r.run(90)
    assert m.state == "DONE", (m.error, r.answers[-3:])
    assert m.shot["drag_in_end"] in ("length", "tension")
    assert 0.2 < m.shot["drag_in_m"] < LOOSE + 0.15 + 0.05
    assert len(r.creep_events()) == 1                               # one run per anchor try, no restart
    assert {s[0] for s in r.sent} <= set(DRILL_SEQS) and {s[2] for s in r.sent} == {"ANCHOR"}
    first, rest = r.sent[0], r.sent[1:]
    assert first[3][0] == pytest.approx(LOOSE, abs=0.05) and all(s[3] == () for s in rest)    # start, then keep-alives


def test_never_while_the_dart_rights_itself(make):
    r = make()
    r.md.land = lambda real=r.md.land: (real(), setattr(r.md, "orient", "inverted"))
    m = r.anchored()
    assert any(s.startswith("righting") for s in r.md.seq_log), r.md.seq_log
    assert r.sent and r.sent[0][0] == DRILL_SEQS[0]                     # started only after the righting
    assert not any(s[0].startswith("righting") for s in r.sent)


def test_never_outside_the_anchor_step(make):
    """A whole mission with a shot, check, tow and retrieve: creep is sent in no other step and never while drawn."""
    r = make(drill_s=20.0)
    phases = []
    real = r.base.creep

    def creep(*a, **k):
        phases.append((r.mb.phase, r.md.phase))
        return real(*a, **k)
    r.base.creep = creep
    m = r.run(90)
    assert m.state == "DONE", m.error
    assert phases and {p[0] for p in phases} == {"REST"} and {s[2] for s in r.sent} == {"ANCHOR"}


def test_ends_when_the_dart_is_anchored(make):
    r = make(loose_m=5.0, drill_s=12.0)                            # more loose line than it can wind in that time
    m = r.anchored()
    assert "anchored" in m.shot["drag_in_end"]
    e = r.creep_events()
    assert len(e) == 1 and e[0]["evt"] == "ABORTED"


def test_ends_when_the_line_holds(make):
    r = make(loose_m=0.0)

    def hold():
        r.wait_creep()
        with r.mb.lock:
            r.world.dart, r.world.slack_m = "anchored", 0.0         # the drills have bitten: the line comes no further
    r.m.start()
    hold()
    m = r.anchored()
    assert m.shot["drag_in_end"] == "tension"
    assert m.shot["drag_in_m"] < LOOSE                              # not all of the loose line it was told about


def test_ends_when_the_dart_aborts(make):
    r = make(loose_m=5.0)
    r.policy["did not anchor"] = "Abort"
    r.m.start()
    r.wait_creep()
    r.md.fault, r.md.seq, r.md.seq_t0, r.md.seq_kind = "NO_CURRENT", "aborted", None, None
    t0 = time.time()
    while r.mb.state == "CREEP":
        assert time.time() - t0 < 1.5
        time.sleep(0.01)
    assert r.wait_done().state == "ABORTED"
    assert "FAULT" in r.m.shot["drag_in_end"]


def test_ends_on_a_lost_dart_link(make):
    """No answer from the dart: stopped by the mission, or at the latest by the base after 1.5 s without a keep-alive.
    The dart anchors by itself meanwhile, and the mission goes on when the WiFi is back."""
    r = make(loose_m=5.0, drill_s=50.0, cfg=MissionConfig(drag_in_slack_m=1.0))
    r.mb.creep_hold_s = 0.7 * SCALE                                 # (at 20x speed the length cap comes after 2 s)
    r.m.start()
    r.wait_creep()
    r.md.gap_until = time.time() + 2.5
    n = len(r.sent)
    t0 = time.time()
    while r.mb.state == "CREEP":
        assert time.time() - t0 < 2.2
        time.sleep(0.01)
    assert len(r.sent) - n <= 1                                     # no keep-alive on old news
    m = r.wait_done(90)
    assert m.state == "DONE", m.error
    assert [s[2] for s in r.sent if s[3]].count("ANCHOR") == 1      # not started again when the link came back (the check has its own)
    assert m.shot["drag_in_end"] in ("no answer from the dart", "host silent")


def test_ends_on_a_lost_base_link(make):
    """The cable to the base comes loose for a moment: the base stops by itself; the anchor is not disturbed."""
    r = make(loose_m=5.0, drill_s=50.0)
    r.mb.creep_hold_s = 0.5 * SCALE
    r.m.start()
    r.wait_creep()
    r.base.transport.broken = True
    t0 = time.time()
    while r.mb.state == "CREEP":
        assert time.time() - t0 < 1.5
        time.sleep(0.01)
    r.base.transport.broken = False
    m = r.anchored()
    assert m.shot.get("anchor_warnings") == [] and r.steps().count("ANCHOR") == 1


def test_switch_off_during_the_wind_in(make):
    r = make(loose_m=5.0)
    r.m.start()
    r.wait_creep()
    r.m.cfg.drag_in = False                                         # App.act_set drag_in
    m = r.anchored()
    assert m.shot["drag_in_end"] == "switched off" and len(r.creep_events()) == 1


def test_the_dart_anchors_without_it(make):
    r = make(cfg=MissionConfig(drag_in=False), drill_s=20.0)
    m = r.anchored()
    assert not r.sent and "drag_in_m" not in m.shot


@pytest.mark.parametrize("err", ["UNKNOWN_CMD", "SWITCH_DISAGREE", "FAULTED"])
def test_a_refusing_base_never_fails_the_anchor(make, err):
    from grappstar.comms.base import BaseError
    r = make(drill_s=20.0)
    n = []

    def creep(*a, **k):
        n.append(a)
        raise BaseError("creep", err, {})
    r.base.creep = creep
    m = r.anchored()
    assert len(n) == 1                                              # not asked again


def test_waits_for_the_launcher_reset(make):
    """BUSY (the launcher is still resetting after the shot): asked again at the next poll."""
    from grappstar.comms.base import BaseError
    r = make()
    real, n = r.base.creep, []

    def creep(*a, **k):
        n.append(a)
        if len(n) <= 2:
            raise BaseError("creep", "BUSY", {})
        return real(*a, **k)
    r.base.creep = creep
    m = r.anchored()
    assert len(n) > 3 and m.shot["drag_in_m"] > 0.2, m.shot              # it did run after all


def test_stop_ends_it_with_one_stop(make):
    """STOP on the page: the wind-in stops at once and nothing is sent to the motor afterwards."""
    r = make(loose_m=5.0)
    r.m.start()
    r.wait_creep()
    r.m.abort("operator STOP")
    r.base.safe_stop()
    m = r.wait_done(10)
    assert m.state == "ABORTED"
    time.sleep(0.3)
    cmds = [c["cmd"] for c in r.mb.received]
    assert r.mb.state == "IDLE" and "creep" not in cmds[cmds.index("stop"):]


def test_no_wind_in_with_the_leg_out_first(make):
    """Dart 5.0 with the switch on: the rope stays loose while the drills go in."""
    r = make(loose_m=0.2)
    r.md.leg_front = True
    m = r.run(90)
    assert m.state == "DONE", (m.error, r.answers[-3:])
    assert not [s for s in r.sent if s[3] and s[2] == "ANCHOR"]
