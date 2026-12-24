"""ANCHORED has to be earned (docs/test_runs/HARD_GROUND.md): one test for each of its six findings, against the mock base and
the mock dart. All of them fail on the program before dart 4.9. The dart's own verdict is tested in firmware/dart/test."""
import pytest

from grappstar.mission import HAND_ANCHOR, ground_of
from mission_harness import Rig

GENTLY = "Pull gently (5 N at most)"


@pytest.fixture
def make(tmp_path):
    rigs = []

    def f(**kw):
        r = Rig(tmp_path, **kw)
        r.m.cfg.tip_pull_n = 75.0
        r.sent = []
        r.base.on_line = lambda d, o: r.sent.append(dict(o, step=r.m.step)) if d == "tx" else None
        rigs.append(r)
        return r
    yield f
    for r in rigs:
        if r.m.thread and r.m.thread.is_alive():
            r.m.abort("end of the test")
        r.close()


def pulls(r):
    return [(o["step"], o["cmd"], o["max_n"]) for o in r.sent
            if o.get("cmd") in ("tow", "reel", "creep") and "max_n" in o and o["step"] in ("CHECK", "TOW")]


def texts(r, sub):
    return [t for t, _ in r.answers if sub in t]


def fooled_by_the_motor_start(r):
    """The real base: under about 7 N the motor's own start reads over the limit, and a tow says "holding" on a loose line."""
    real = r.mb._reel_step

    def step(dt):
        if r.mb.state == "TOW" and r.mb.op["max_n"] < 7.0:
            r.mb.tension = 4.8
            r.mb._enter_limit("tension limit", True)
            return
        real(dt)
    r.mb._reel_step = step


def test_1_a_gentle_hold_is_only_counted_on_a_tight_line(make):
    r = make(loose_m=0.8)
    fooled_by_the_motor_start(r)
    r.m.cfg.drag_in = False                       # all 0.8 m still lies loose at the check
    r.md.warn_anchor, r.md.arms_end = ["depth_limited"], False
    r.policy["pull gently"] = GENTLY
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert not [p for p in pulls(r) if p[1] != "creep"], pulls(r)     # no low "tow": it cannot be trusted
    assert m.shot["check"]["held"] and m.shot["check"]["line_in_m"] > 0.7, m.shot["check"]


def test_1b_a_line_that_never_gets_tight_is_not_held(make):
    r = make(anchor_holds=False)                  # the dart just comes along
    r.m.cfg.max_reshoots = 1
    r.md.warn_anchor, r.md.arms_end = ["depth_limited"], False
    r.policy["pull gently"] = GENTLY
    r.policy["failed"] = "Release and reshoot"
    m = r.run(120)
    assert m.state == "ABORTED" and "TOW" not in r.steps(), (m.state, m.error)


@pytest.mark.parametrize("s,ground", [({"ground": "in"}, "in"), ({"ground": "not_in", "ground_why": "x"}, "not_in"),
                                      ({"ground": None}, "not_sure"), ({}, "not_sure"), ({"warnings": ["tail_up"]}, "not_in")])
def test_2_anchored_alone_is_not_in_the_ground(s, ground):
    assert ground_of(dict(s, phase="ANCHORED"))[0] == ground


def test_3_drills_that_turned_free_are_never_towed(make):
    """The tips slid: tail down, no tail warning. Only the dart's verdict says it."""
    r = make()
    r.md.ground, r.md.ground_why = "not_in", "the drills turned freely, they did not bite"
    r.m.cfg.max_reshoots = 1
    m = r.run(120)
    assert not pulls(r) and m.state == "ABORTED", (pulls(r), m.state)
    assert "NOT in the ground (the drills turned freely" in texts(r, "NOT in the ground")[0]


def test_4_no_tow_anyway(make):
    r = make()
    r.md.warn_anchor = ["tail_up"]
    seen = []
    r.policy["NOT in the ground"] = lambda p: seen.append(list(p.choices)) or HAND_ANCHOR
    m = r.run(120)
    assert seen == [["Release and reshoot", HAND_ANCHOR, "Abort"]]
    assert not pulls(r) and m.state == "ABORTED" and "hand anchor" in m.error
    assert r.world.dart == "seated"               # brought home all the same


def test_5_retry_after_a_failed_check_starts_from_zero(make):
    r = make()
    real, hit = r.m.sleep, []

    def sleep(sec):
        if sec == r.m.cfg.check_hold_s and r.m.step == "CHECK" and not hit:
            hit.append(1)
            with r.mb.lock:
                r.mb.tension = 2.0                    # the first check: the pull falls away during the hold
        real(sec)
    r.m.sleep = sleep
    r.policy["CHECK failed"] = "Retry"
    m = r.run(120)
    assert len(texts(r, "CHECK failed")) == 1, r.answers
    paths = [path for _, path, _ in r.md.requests if path in ("/auto", "/release")]
    assert paths[:3] == ["/auto", "/release", "/auto"], paths      # let go and anchored anew before the next pull
    assert m.state == "DONE" and [s for s, c, n in pulls(r)].count("CHECK") == 2, m.error


def test_6_after_two_failures_the_ground_is_named(make):
    r = make()
    r.md.warn_anchor = ["tail_up"]
    m = r.run(200)
    asked = texts(r, "NOT in the ground")
    assert len(asked) == 4 and "too hard" not in asked[0] and all("too hard" in t for t in asked[1:])
    assert m.state == "ABORTED" and "reshoot limit" in m.error and "Aim at a softer spot" in m.error


def test_a_sound_anchor_is_as_before(make):
    r = make()
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert not texts(r, "pull gently") and ("CHECK", "reel", 15.0) in pulls(r)
    assert max(n for s, c, n in pulls(r) if s == "TOW") > 20


@pytest.mark.parametrize("note, top", [("", 40.0), ("yes", 40.0), ("2027-01-10 3", 40.0), ("2027-13-01 6", 40.0), ("2027-01-10 4.5", 44.1),
                                       ("2027-01-10 6", 50.0)])
def test_one_pull_limit_of_4_kg_unless_the_drills_are_proven(note, top):
    from grappstar.mission import MissionConfig, pull_ceiling_n
    assert MissionConfig().drills_proven == ""                       # off as delivered
    assert pull_ceiling_n(MissionConfig(drills_proven=note)) == top
