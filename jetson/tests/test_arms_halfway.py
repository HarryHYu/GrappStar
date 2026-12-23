"""More than 5 N of pull only when the dart says arms_on_stops: true. Else the pull lands on the worm gear of the one small arm
motor (60 to 70 N mm for every newton; assumed to carry about 600 N mm, never measured). The whole mission against the mock
base and the mock dart."""
import json
import os
import re
import threading
import time
import types

import pytest

from basesim_transport import find_basesim, start_basesim
from grappstar.comms.dart import DartError
from grappstar.mission import MissionConfig
from mission_harness import Rig, ScriptRover

GENTLY = "Pull gently (5 N at most)"
QUESTION = "The dart holds, but"
FIRMWARE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "firmware", "dart")


@pytest.fixture
def make(tmp_path):
    rigs = []

    def f(**kw):
        r = Rig(tmp_path, **kw)
        r.m.cfg.tip_pull_n = 75.0       # a rover that stands firmly: 50 N allowed
        r.sent, r.peak = [], 0.0
        r.base.on_line = lambda d, o: r.sent.append(dict(o, step=r.m.step)) if d == "tx" else None
        rigs.append(r)
        return r
    yield f
    for r in rigs:
        if r.m.thread and r.m.thread.is_alive():
            r.m.abort("end of the test")
        r.close()


def pulls(r, *steps):
    """(step, max_n) of every pull on an anchored dart, or in the steps named."""
    return [(o["step"], o["max_n"]) for o in r.sent
            if o.get("cmd") in ("tow", "reel", "retrieve") and o["step"] in (steps or ("CHECK", "TOW"))]


def asked(r, sub):
    return [(t, c) for t, c in r.answers if sub in t]


@pytest.mark.parametrize("warning", ["depth_limited", "pods_time_limit"])
def test_no_full_pull_and_a_new_shot_ends_it(make, warning):
    """The three choices, release first. After the new shot (arms on their stops) the pulls are the normal ones again."""
    r = make()
    r.md.warn_anchor, r.md.arms_end = [warning], False
    choices = []

    def look(p):
        choices.append(list(p.choices))
        r.md.warn_anchor, r.md.arms_end = [], True  # the next anchor is a good one
        return p.choices[0]
    r.policy[QUESTION] = look
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert choices == [["Release and reshoot", GENTLY, "Abort"]]
    text = asked(r, QUESTION)[0][0]
    assert warning in text and "break its gear" in text and "let go" in text
    assert m.reshoots == 1 and r.steps().count("FIRE") == 2
    assert "pull_cap_n" not in m.shot                # the cap ended with the next shot
    p = pulls(r)
    assert ("CHECK", 15.0) in p and max(n for s, n in p if s == "TOW") > 20


@pytest.mark.parametrize("warning", ["depth_limited", "pods_time_limit"])
def test_gently_means_5_n_for_the_whole_shot(make, warning):
    """Check pull and every tow round at 5 N at most: also after a Retry, after the USB link was away, with a higher tow
    limit typed in on the page, and with other warnings beside it."""
    class Rover(ScriptRover):
        def tow_assist(self, mission, tension_n):
            mission.cfg.tow_limit_n = 50.0           # the page allows this during a mission
            if self.calls == 0:                      # the cable comes loose for a moment
                self.rig.base.transport.broken = True
                time.sleep(0.3)
                self.rig.base.transport.broken = False
                assert self.rig.base.wait_connected(3)
            return super().tow_assist(mission, tension_n)
    r = make()
    r.m.rover = Rover(r, rounds=3)
    r.md.warn_anchor, r.md.arms_end = [warning, "drills_stalled"], False
    r.policy[QUESTION] = GENTLY
    real, fails = r.m.anchored_check, []

    def check():
        real()
        if not fails:                                # the first check ends in an error: the operator chooses Retry
            fails.append(1)
            raise DartError("made up")
    r.m.anchored_check = check
    r.policy["CHECK failed"] = "Retry"
    m = r.run(120)
    assert m.state == "DONE", (m.error, r.answers[-3:])
    p = pulls(r)
    assert [s for s, n in p].count("CHECK") == 2 and [s for s, n in p].count("TOW") >= 3, p
    assert max(n for s, n in p) <= 5.0, p
    assert m.shot["pull_cap_n"] == 5.0 and len(asked(r, QUESTION)) == 1
    assert "a stone" in asked(r, QUESTION)[0][0]     # the other warning is explained too


@pytest.mark.parametrize("warning", ["tail_up", "drills_stalled", "depth_limited"])
def test_other_warnings_as_before(make, warning):
    """depth_limited while the drills finish: the arms are down already, arms_on_stops stays true. Then no cap."""
    r = make()
    r.md.warn_anchor = [warning]
    choices = []

    def look(p):
        choices.append(list(p.choices))
        return "Tow anyway"
    r.policy["WITH WARNINGS"] = look
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert choices == [["Tow anyway", "Release and reshoot", "Abort"]] and not asked(r, QUESTION)
    p = pulls(r)
    assert ("CHECK", 15.0) in p and max(n for s, n in p if s == "TOW") > 20


def test_a_retry_that_finds_the_dart_anchored_asks_too(make):
    """The wait for the anchor broke off (WiFi), the dart anchored meanwhile: Retry must not go on with a full pull."""
    r = make()
    r.md.warn_anchor, r.md.arms_end = ["depth_limited"], False
    real, n = r.m._wait_anchored, []

    def wait():
        s = real()
        if not n:
            n.append(1)
            raise DartError("dart unreachable")
        return s
    r.m._wait_anchored = wait
    r.policy.update({"did not anchor": "Retry", QUESTION: GENTLY})
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert len(asked(r, QUESTION)) == 1 and max(x for s, x in pulls(r)) <= 5.0


def test_no_gentle_pull_without_a_calibrated_base(make):
    """An uncalibrated base cannot keep to 5 N: the check pull is refused, the dart is released."""
    r = make()
    r.mb.tension_cal = False
    r.md.warn_anchor, r.md.arms_end = ["depth_limited"], False
    r.policy[QUESTION] = GENTLY
    m = r.run(120)
    assert not pulls(r) and any("not calibrated" in t for t, _ in r.answers)
    assert m.state == "DONE" and "RETRIEVE" in r.steps()


def test_wind_in_is_soft_while_the_arms_swing_down(make):
    """The arms are half way during the whole wind-in: it must not wait for the firmware's 6 N (peaks of 10 to 14 N)."""
    r = make(loose_m=5.0, drill_s=12.0)
    m = r.run(120)
    assert m.state == "DONE", m.error
    creeps = [o for o in r.sent if o.get("cmd") == "creep"]
    assert creeps[0]["slack_m"] > 0.5 and creeps[0]["max_n"] == 4.0          # the motor's run-up, no drill in the ground yet
    assert [o["max_n"] for o in creeps[1:] if "max_n" in o] == [2.5]         # then the soft limit, to the end


@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
@pytest.mark.parametrize("cmd,stiff", [("creep", 200), ("creep", 1500), ("tow", 200), ("tow", 1500)])
def test_true_peak_in_the_firmware_simulator(cmd, stiff):
    """The real base firmware against a dart that holds (stiff: N per m of line): the highest pull at the dart stays under the
    9 N that the arm motor's gear is assumed to carry. (With the firmware's own 6 N the wind-in reached 10 to 14 N.)"""
    c, speed, ev = MissionConfig(), 8, []
    proc, b = start_basesim(speed=speed, dart_out=5.0, creep_hold=1.5 * speed)
    b.add_evt_callback(ev.append)
    try:
        b.cmd("clear", check=False)
        b.cmd("set", key="k_n_per_a", val=b.cmd("get", key="k_n_per_a")["val"])
        b.cmd("set", key="line_m", val=5.0)
        b.transport.sim(f"set anchorK {stiff}")
        b.transport.sim("anchor 4.9")
        time.sleep(0.1)
        b.creep(0.1, c.drag_in_max_n) if cmd == "creep" else b.tow(max_n=c.gentle_pull_n, duty=c.reel_duty)
        t0 = time.time()
        while time.time() - t0 < 10 and not any(e.get("evt") in ("CREEP", "LIMIT") for e in ev):
            if cmd == "creep":
                b.cmd("creep", check=False)
            time.sleep(0.03)
        b.transport.sim("dump")
        time.sleep(0.2)
        sim = next(e for e in ev if e.get("evt") == "SIM")["sim"]
        peak = next(v for k, v in sim.items() if "peak" in k.lower())
        assert 1.5 < peak < 9.0, (peak, ev)
    finally:
        b.close()


def test_retrieve_is_gentle_until_the_dart_says_folded(make):
    """The release ran into its time limit: the arms may still be part way out. Lift the dart out by hand, then 5 N."""
    r = make()
    r.md.warn_release = ["pods_time_limit"]
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert len(asked(r, "arms may still be out")) == 1
    assert pulls(r, "RETRIEVE") == [("RETRIEVE", 5.0)]


def test_retrieve_after_a_good_release_as_before(make):
    r = make()
    m = r.run(120)
    assert m.state == "DONE" and not asked(r, "arms may still be out")
    assert pulls(r, "RETRIEVE") == [("RETRIEVE", 20.0)]


def test_recover_with_a_silent_dart_pulls_gently(make):
    r = make()
    r.m.dart._get = lambda *a, **k: (_ for _ in ()).throw(DartError("dart unreachable"))
    r.world.dart = "free"
    r.world.line_m = 3.0
    r.m.start(recover=True)
    r.m.thread.join(60)
    assert len(asked(r, "arms may still be out")) == 1, r.answers
    assert pulls(r, "RETRIEVE")[0][1] == 5.0


def test_buttons_under_manual(tmp_path):
    """Retrieve and the backward jog by hand follow the same rule."""
    from grappstar.app import App, AppConfig
    a = App(AppConfig(runs_dir=str(tmp_path)))
    sent = []

    class Base:
        def retrieve(self, **k): sent.append(("retrieve", k["max_n"]))
        def jog(self, *k): sent.append(("jog",) + k)

    class Dart:
        last, up = {"phase": "IDLE", "seq": "released", "arms_on_stops": False, "warnings": []}, True
        def link(self): return {"connected": self.up}
    a.cfg.mission.tip_pull_n = 75.0
    a.base, a.dart = Base(), Dart()
    assert a.act_retrieve()["ok"] and a.act_jog(-1)["ok"] and sent == [("retrieve", 20.0), ("jog", -1, 300)]
    good = Dart.last
    for last, up in (({"phase": "ANCHORED", "warnings": ["depth_limited"]}, True), (dict(good, warnings=["pods_time_limit"]), True),
                     (good, False), (dict(good, seq="idle", arms_on_stops=None), True)):       # the last: it restarted
        sent.clear()
        a.dart.last, a.dart.up = last, up
        r = a.act_retrieve()
        assert r["ok"] and "arms" in r["msg"] and sent == [("retrieve", 5.0)]
    a.dart.last = {"phase": "ANCHORED", "warnings": ["depth_limited"]}
    sent.clear()
    r = a.act_jog(-1)
    assert not r["ok"] and "Recover dart" in r["msg"] and not sent
    assert a.act_jog(1)["ok"]                         # forward pulls no line


# ------------------------------------------------ arms_on_stops (dart firmware v4.7)
@pytest.mark.parametrize("case", ["false", "null", "old program"])
def test_no_true_no_pull_over_5_n(make, case):
    """No warning at all, but the dart does not say true: the check pull (15 N) is already too much."""
    r = make()
    r.md.arms_end, r.md.old_fw = {"false": False}.get(case), case == "old program"
    r.policy[QUESTION] = GENTLY
    m = r.run(120)
    assert m.state == "DONE", m.error
    text = asked(r, QUESTION)[0][0]
    assert ("too old" in text) == (case == "old program") and ("cannot say" in text) == (case == "null")
    p = pulls(r)
    assert "CHECK" in [s for s, n in p] and max(n for s, n in p) <= 5.0, p


def test_dart_restarts_while_anchored(make):
    """Its phase is IDLE then and arms_on_stops null: 5 N, and the program remembers that the dart must be released."""
    r = make()
    r.policy[QUESTION] = GENTLY
    real = r.m.anchored_check

    def check():
        r.md.reboot("brownout")
        return real()
    r.m.anchored_check = check
    m = r.run(120)
    assert m.state == "DONE", (m.error, r.answers[-3:])
    assert len(asked(r, QUESTION)) == 1 and "cannot say" in asked(r, QUESTION)[0][0]
    assert max(n for s, n in pulls(r)) <= 5.0
    assert any(path == "/release" for _, path, _ in r.md.requests) and r.world.dart != "anchored"
    # after a restart the dart cannot promise that a release folded the arms either: look, lift it out, 5 N
    assert asked(r, "arms may still be out") and pulls(r, "RETRIEVE") == [("RETRIEVE", 5.0)]


def test_dart_restarts_during_the_tow(make):
    class Rover(ScriptRover):
        def tow_assist(self, mission, tension_n):
            if self.calls == 0:
                self.rig.sent.clear()
                self.rig.md.reboot("poweron")
            return super().tow_assist(mission, tension_n)
    r = make()
    r.m.rover = Rover(r, rounds=3)
    m = r.run(120)
    assert m.state == "DONE", m.error
    p = pulls(r, "TOW")
    assert len(p) == 2 and max(n for s, n in p) <= 5.0, p


def test_dart_restarts_while_it_anchors(make):
    """Said at once (not after 260 s). Retry folds the arms first, so that the dart knows them again: then a full pull."""
    r = make(drill_s=8.0)
    r.m.cfg.anchor_timeout_s = 60
    real, t = r.m._wait_anchored, []

    def wait():
        if not t:
            t.append(time.time())
            threading.Timer(0.25, r.md.reboot, ["software"]).start()
        return real()
    r.m._wait_anchored = wait
    fail = []

    def retry(p):
        fail.append((time.time() - t[0], p.text))
        return "Retry"
    r.policy["did not anchor"] = retry
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert len(fail) == 1 and "restarted" in fail[0][1] and fail[0][0] < 5
    paths = [path for _, path, _ in r.md.requests if path in ("/auto", "/release")]
    assert paths == ["/auto", "/release", "/auto", "/release"]
    assert not asked(r, QUESTION) and ("CHECK", 15.0) in pulls(r)


def test_dart_restarts_at_the_impact(make):
    """The plug lets go at the impact: /auto straight away would end without arms_on_stops true (real firmware: tested below)."""
    r = make()

    def land():
        r.md.reboot("brownout")
        r.world.dart, r.world.loose_m = "free", r.loose_m
    r._land = land
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert [path for _, path, _ in r.md.requests if path in ("/auto", "/release")] == ["/release", "/auto", "/release"]
    assert not asked(r, QUESTION) and ("CHECK", 15.0) in pulls(r)


@pytest.mark.parametrize("program", ["same", "restarted too"])
def test_recover_remembers_the_anchored_dart(make, program):
    """STOP while the dart is anchored, the dart restarts (IDLE), then Recover dart: it must let go before the line pulls."""
    from grappstar.mission import Mission
    r = make()
    r.md.launch(), r.md.reboot("brownout"), r.md._stop(True)
    r.world.dart, r.world.line_m = "anchored", 3.0
    time.sleep(0.2)
    old = Mission(r.base, r.dart, {}, None, r.log)
    old.dart_anchored, old.knows_dart, old.shot = True, True, {"arms_out": True}
    if program == "same":
        r.m.remember(old)
    r.m.start(recover=True)
    r.m.thread.join(60)
    assert r.m.state == "DONE", (r.m.error, r.answers[-3:])
    t_rel = next(t for t, path, _ in r.md.requests if path == "/release")
    assert t_rel and pulls(r, "RETRIEVE") == [("RETRIEVE", 5.0)]


@pytest.mark.parametrize("dart", ["restarted", "in FAULT", "silent"])
def test_no_drills_in_a_drawn_launcher(make, dart):
    """Recover dart with the launcher part drawn and the dart in it: its drills and arms must not run there. The shot into a
    clear area comes first; its arms are folded then, so it comes home without a release."""
    r = make()
    m0 = r.base.event_mark()
    r.base.cock()
    r.base.wait_tel(lambda t: t["state"] == "COCK" and (t.get("cock_deg") or 0) > 150, 10)
    r.base.stop()
    r.base.wait_event("ABORTED", 2, since=m0, fail_on_abort=False)
    if dart == "silent":
        r.m.dart._get = lambda *a, **k: (_ for _ in ()).throw(DartError("dart unreachable"))
    else:
        r.md.reboot("poweron" if dart == "restarted" else "brownout")
    r.m.start(recover=True)
    r.m.thread.join(90)
    assert r.m.state == "DONE", (r.m.error, r.answers[-3:])
    assert "fire" in [o.get("cmd") for o in r.sent] and pulls(r, "RETRIEVE") == [("RETRIEVE", 20.0)]
    assert not [path for _, path, _ in r.md.requests if path in ("/release", "/auto")]


def test_the_app_hands_the_memory_on(tmp_path):
    from grappstar.app import App, AppConfig
    a = App(AppConfig(runs_dir=str(tmp_path)))
    for k in ("base", "dart", "cams", "bal0", "rover", "terrain_model"):
        if not hasattr(a, k):
            setattr(a, k, types.SimpleNamespace())
    a.mission = a._make_mission()
    assert not a.mission.knows_dart
    a.mission.dart_anchored = a.mission.knows_dart = True
    a.mission.shot = {"arms_out": True, "pull_cap_n": 5.0}
    m = a._make_mission()
    assert m.dart_anchored and m.knows_dart and m.shot == {"arms_out": True}


def test_time_limits_are_longer_than_the_darts():
    """Read from the firmware's source: a wait that gives up before the dart does would hide the dart's own fault."""
    p = os.path.join(FIRMWARE, "kedge_dart", "kedge_logic.h")
    if not os.path.exists(p):
        pytest.skip("firmware source not here")
    src = open(p, encoding="utf-8").read()
    auto_s, release_s = (int(re.search(rf"\b{k} = (\d+)", src).group(1)) / 1000 for k in ("autoMaxMs", "releaseMaxMs"))
    c = MissionConfig()
    assert c.anchor_timeout_s > auto_s + 5 and c.release_timeout_s > release_s + 5, (auto_s, release_s)


def test_the_mock_has_every_status_field(make):
    p = os.path.join(FIRMWARE, "API.md")
    if not os.path.exists(p):
        pytest.skip("API.md not here")
    text = open(p, encoding="utf-8").read()
    example = json.loads(text[text.index('{"fw":'):].split("```")[0])
    assert set(example) - set(make().dart.status()) == set()


@pytest.mark.slow
@pytest.mark.skipif(not os.path.exists(os.path.join(FIRMWARE, "sim", "kedge_sim")), reason="dart simulator not built")
@pytest.mark.parametrize("fold_first,arms", [(False, None), (True, True)])
def test_real_dart_program_after_a_brownout(fold_first, arms):
    """Why the mission folds the arms before /auto after a restart. Needs dart firmware v4.7 (kedge_sim, real time)."""
    import socket
    import subprocess
    from grappstar.comms.dart import Dart
    with socket.socket() as k:
        k.bind(("127.0.0.1", 0))
        port = k.getsockname()[1]
    p = subprocess.Popen([os.path.join(FIRMWARE, "sim", "kedge_sim"), "--port", str(port), "--reset", "brownout"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        d = Dart(f"127.0.0.1:{port}", timeout=1.0)
        for _ in range(50):
            try:
                s = d.status()
                break
            except DartError:
                time.sleep(0.2)
        if "arms_on_stops" not in s:
            pytest.skip("dart firmware before v4.7")
        assert s["arms_on_stops"] is None
        d.stop()
        if fold_first:
            d.release()
            assert "pods_time_limit" in d.wait_phase("IDLE", 60, want_seq="released")["warnings"]
        d.auto()
        s = d.wait_phase("ANCHORED", 120)
        assert s["arms_on_stops"] is arms and ("pods_time_limit" in s["warnings"]) == (arms is None)
    finally:
        p.terminate()
        p.wait(5)


def test_a_tail_in_the_air_is_not_called_holding(make):
    """Hard ground: arms half way AND tail_up. The question must not tell the student that the dart holds."""
    r = make()
    r.md.warn_anchor, r.md.arms_end = ["depth_limited", "tail_up"], False
    r.policy["may not hold"] = GENTLY
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert not asked(r, QUESTION) and "probably not in the ground" in asked(r, "may not hold")[0][0]
    assert max(n for s, n in pulls(r)) <= 5.0
