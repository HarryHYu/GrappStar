import json

import pytest

from grappstar.ballistics import Ballistics

from grappstar import jlog
from grappstar.mission import MissionConfig
from mission_harness import Rig, FakeCam

# the one sequence (fixed rail)
HAPPY = ["PREFLIGHT", "AIM", "COCK", "ARM", "FIRE", "FLIGHT", "LANDING_ZONE", "ANCHOR", "CHECK", "TOW", "RELEASE",
         "RETRIEVE", "DONE"]


@pytest.fixture
def rig(tmp_path):
    r = Rig(tmp_path)
    yield r
    r.close()


def test_happy_path(rig, tmp_path):
    m = rig.run()
    assert m.state == "DONE", (m.error, rig.answers[-3:])
    assert rig.steps() == HAPPY
    # the first line with the lever closed can be from just before the base is IDLE again: wait for the state itself
    t = rig.base.wait_tel(lambda t: t["sw"].get("S") and t["state"] == "IDLE" and t["phase"] == "REST", 2, what="seated and idle")
    assert t["phase"] == "REST" and t["state"] == "IDLE" and not t["fault"]
    assert rig.md.phase == "IDLE"
    assert m.shot["check"]["held"]
    # two FIRE confirmations, both danger
    fire = [a for a in rig.answers if "FIRE" in a[0]]
    assert len(fire) == 2 and "RED BAR OUT" in fire[0][0]
    # the fixed rail: the shot pitch is the rail angle, the range the measured one of the harness
    assert m.shot["pitch_deg"] == 34 and m.shot["expected_range_m"] == 3.8
    assert "dart" in m.shot["landing_sources"]
    # log is valid JSONL with steps, prompts, base traffic
    kinds = {r["kind"] for r in jlog.read(str(tmp_path / "mission.jsonl"))}
    assert {"step", "prompt", "answer"} <= kinds
    # the turn advice was given (bearing 3 deg right)
    assert any("Turn the rover 3 degrees right" in a[0] for a in rig.answers)


def test_no_go_reshoot_then_go(tmp_path):
    r = Rig(tmp_path, verdict=["NO_GO", "GO"])
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        s = r.steps()
        assert s.count("FIRE") == 2 and s.count("RETRIEVE") == 2 and m.reshoots == 1
        i = s.index("LANDING_ZONE")
        # a NO GO brings the unanchored dart home by retrieve, then the next shot starts at AIM
        assert s[i + 1:i + 3] == ["RETRIEVE", "AIM"]
    finally:
        r.close()


def test_no_go_operator_anchors_anyway(tmp_path):
    r = Rig(tmp_path, verdict="NO_GO")
    r.policy["Landing zone"] = "Anchor anyway"
    try:
        m = r.run()
        assert m.state == "DONE" and r.steps() == HAPPY
    finally:
        r.close()


def test_abort_at_fire_confirmation(rig):
    rig.policy["Second confirmation"] = "Abort"
    m = rig.run()
    assert m.state == "ABORTED"
    assert not m.shot.get("fire_sent")                                   # never fired
    assert not any(e.get("evt") == "FIRED" for e in rig.base.events(0))
    assert "DRAWN" in m.error and "only be emptied by a shot" in m.error                 # the operator is told it stays drawn


def test_stop_during_flight_wait(tmp_path):
    r = Rig(tmp_path, flight_s=30.0)
    try:
        r.m.start()
        import time
        t0 = time.time()
        while r.m.step != "FLIGHT" and time.time() - t0 < 30:
            time.sleep(0.02)
        r.m.abort()
        r.m.thread.join(5)
        assert r.m.state == "ABORTED"
    finally:
        r.close()


def test_preflight_refuses_without_target(tmp_path):
    r = Rig(tmp_path, target=None)
    r.policy["no target"] = "Abort"
    try:
        m = r.run()
        assert m.state == "ABORTED"
        assert any("no target" in a[0] for a in r.answers)
    finally:
        r.close()


def test_preflight_names_an_old_program(tmp_path, monkeypatch):
    """An old program on the launcher's board: no shot (its pull limits do not fit the springs). On the dart: a warning."""
    from grappstar.comms import mock_base
    monkeypatch.setattr(mock_base, "FW", "base-3.0.6")
    r = Rig(tmp_path)
    r.md.old_fw = True
    seen = []

    def fix(p):
        seen.append(p.text)
        monkeypatch.setattr(mock_base, "FW", "base-3.0.8")
        return "Retry"
    r.policy.update({"old program (base": fix, "old program (kedge": "Abort"})
    try:
        m = r.run()
        assert len(seen) == 1 and "base-3.0.6" in seen[0] and "Load base-3.0.8" in seen[0]
        assert "kedge-dart-v4.6" in r.answers[-1][0] and "5 N at most" in r.answers[-1][0] and m.state == "ABORTED"
    finally:
        r.close()


def test_preflight_dart_unreachable_then_retry(tmp_path):
    r = Rig(tmp_path)
    r.md.down = True
    calls = []

    def fix(p):
        calls.append(1)
        r.md.down = False
        return "Retry"
    r.policy["dart unreachable"] = fix
    try:
        m = r.run()
        assert m.state == "DONE" and calls
    finally:
        r.close()


def test_far_target_tells_the_rover_to_drive_closer(tmp_path):
    """The rail is fixed, so a far target is reached by driving the rover, never by aiming."""
    r = Rig(tmp_path, target=(40.0, 0.0))
    r.policy["Rover in place"] = "Abort"
    try:
        m = r.run()
        assert m.state == "ABORTED"
        assert any("closer to the target" in a[0] and "Drive the rover 3" in a[0] for a in r.answers), r.answers
    finally:
        r.close()


def test_fault_in_retrieve_retry_clears(tmp_path):
    r = Rig(tmp_path)
    r.mb.fail_next["retrieve"] = "OVERCURRENT"
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        assert any("OVERCURRENT" in a[0] and a[1] == "Retry" for a in r.answers)
        assert r.steps().count("RETRIEVE") == 2
    finally:
        r.close()


def test_stall_while_cocking(tmp_path):
    r = Rig(tmp_path)
    r.mb.fail_next["cock"] = "STALL"
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        assert any("STALL" in a[0] for a in r.answers)
        assert r.steps().count("COCK") == 2 and r.steps().count("FIRE") == 1
    finally:
        r.close()


def test_landing_not_detected_operator_confirms(tmp_path):
    cfg = MissionConfig(land_timeout_s=1.0)
    r = Rig(tmp_path, cfg=cfg)
    r.md.no_landing = True
    r.world.flight = None
    def fire():
        r.md.launch()
        r.world.flight = lambda t: 7.0 * min(1.0, t / 1.1) + (0.5 * t if t > 1.1 else 0)  # line keeps creeping
    r.world.on_fire = fire
    try:
        def down(p):
            r.world.dart = "free"          # it is lying on the ground; only the detector missed it
            r.world.flight = lambda t: 7.0
            return "Dart is down"
        r.policy["Landing not detected"] = down
        r.policy["Landing zone"] = "Retrieve and reshoot"
        r.policy["Dart is home"] = "Abort"
        m = r.run()
        assert any("Landing not detected" in a[0] for a in r.answers)
        assert m.shot["landing_sources"] == ["operator"] or "LANDING_ZONE" in r.steps()
    finally:
        r.close()


def test_anchor_fails_release_and_reshoot(tmp_path):
    r = Rig(tmp_path)
    r.md.fail_anchor = True
    def second(p):
        r.md.fail_anchor = False
        return "Release and reshoot"
    r.policy["did not anchor"] = second
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        assert m.reshoots == 1 and r.steps().count("ANCHOR") == 2
    finally:
        r.close()


def test_anchor_slips_on_check(tmp_path):
    r = Rig(tmp_path, anchor_holds=False)     # dart says anchored but the line just drags it home
    r.policy["Release and reshoot"] = "Release and reshoot"
    try:
        m = r.run(90)
        s = r.steps()
        assert "CHECK" in s and "TOW" not in s
        assert m.state == "ABORTED" and "reshoot limit" in m.error     # never DONE: nothing ever held
        assert "ground here is probably too hard" in m.error and s.count("FIRE") == 4
        assert r.base.tel["sw"].get("S")
    finally:
        r.close()


def test_snag_on_retrieve_then_retry(tmp_path):
    r = Rig(tmp_path)
    state = {"n": 0}
    orig = r.m.retrieve
    def retrieve():
        if state["n"] == 0:
            state["n"] = 1
            import time; time.sleep(0.1)     # let the rig's phase sync settle first
            r.world.dart = "anchored"; r.world.slack_m = 0.0     # line caught on a rock
            try:
                return orig()
            finally:
                r.world.dart = "free"
        return orig()
    r.m.retrieve = retrieve
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        assert any("snag" in a[0] for a in r.answers)
    finally:
        r.close()


def test_release_fault_then_manual_retry(tmp_path):
    r = Rig(tmp_path)
    r.md.fail_release = True
    def fix(p):
        r.md.fail_release = False
        return "Retry"
    r.policy["release did not finish"] = fix
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
    finally:
        r.close()


def test_base_disconnect_mid_mission_abort(tmp_path):
    r = Rig(tmp_path)
    def pull(p):
        r.base.transport.broken = True
        return "Rover in place"
    r.policy["Rover in place"] = pull
    r.policy["failed"] = "Abort"
    try:
        m = r.run()
        assert m.state == "ABORTED"
        assert any("COCK failed" in a[0] for a in r.answers)
    finally:
        r.close()


def test_base_fault_during_tow(tmp_path):
    r = Rig(tmp_path)
    r.mb.fail_next["reel"] = "OVERCURRENT"     # the check pull faults
    r.policy["failed"] = "Abort"
    try:
        m = r.run()
        assert m.state == "ABORTED"
        assert any("OVERCURRENT" in a[0] for a in r.answers)
        import time; time.sleep(0.3)
        assert r.base.tel["state"] in ("FAULT", "IDLE", "HOLD")       # nothing left running
    finally:
        r.close()


def test_preflight_warns_without_video(tmp_path):
    r = Rig(tmp_path, cams={"dart": FakeCam(False), "rover": FakeCam(False)})
    try:
        m = r.run()
        assert m.state == "DONE"
        assert any("video not connected" in a[0] for a in r.answers)
    finally:
        r.close()


def test_auto_anchor_on_landing_mode(tmp_path):
    r = Rig(tmp_path, cfg=MissionConfig(auto_anchor_on_landing=True))
    try:
        m = r.run()
        assert m.state == "DONE", m.error
        assert any(path == "/arm" and "auto=1" in q for _, path, q in r.md.requests)
    finally:
        r.close()


def test_dart_reboot_at_impact_counts_as_landing(tmp_path):
    r = Rig(tmp_path)
    def land():
        r.md.reboot("brownout")          # power plug dropout at impact: no LANDED, no flight log
        r.world.dart = "free"
    r._land = land
    try:
        m = r.run(120)
        assert m.state == "DONE", m.error
        assert "dart" in m.shot.get("landing_sources", [])
    finally:
        r.close()


def test_tow_refused_with_an_uncalibrated_pull(tmp_path):
    r = Rig(tmp_path)
    r.mb.tension_cal = False                     # k_n_per_a is still the factory value
    r.policy["TOW refused"] = "Release the dart"
    try:
        m = r.run(120)
        assert any("TOW refused" in a[0] for a in r.answers)
        assert m.state == "DONE"                 # released and brought home instead
        assert "RELEASE" in r.steps()
    finally:
        r.close()


def test_line_out_uses_video_range_only_with_imu(tmp_path):
    """R2-C2: a video-only range (9.2 m) must not become line_m; the solver's line out is used, capped by the table."""
    from grappstar.mission import Mission
    sent = {}

    class B:
        def set(self, k, v):
            sent[k] = v
    m = Mission(B(), None, {}, None, type("L", (), {"info": lambda *a, **k: None, "warn": lambda *a, **k: None,
                                                     "write": lambda *a, **k: None})(),
                analyse=lambda *a, **k: {})
    m.shot = {"solution": {"line_out_m": 4.6, "range_max_m": 4.9}}
    m.tell_line_out({"flight": {"range_m": 9.2, "source": "video"}})
    assert sent["line_m"] == 4.6
    m.tell_line_out({"flight": {"range_m": 4.2, "source": "video+imu"}})
    loose = Ballistics.load().at_pitch()["overrun_m"]          # the line the drum still gives off after the landing
    assert loose > 0.5 and abs(sent["line_m"] - (4.2 * 1.05 + 0.3 + loose)) < 0.01
    m.tell_line_out({"flight": {"range_m": 12.0, "source": "imu"}})
    assert sent["line_m"] <= 4.9 * 1.1 * 1.05 + 0.3 + loose + 0.01


def test_estop_is_not_followed_by_a_mission_stop(tmp_path):
    """r3_M #2: an ESTOP from the page must not be followed by the aborting mission's own stop (one stop event, the
    estop, in the log)."""
    import time
    r = Rig(tmp_path)
    r.policy["Rover in place"] = lambda p: (time.sleep(0.3), "Rover in place")[1]
    try:
        r.m.start()
        t0 = time.time()
        while r.m.step != "AIM" and time.time() - t0 < 30:
            time.sleep(0.01)
        r.m.abort("operator ESTOP", base_stop=False)
        r.base.estop(timeout=1.0)
        r.m.thread.join(10)
        cmds = [c["cmd"] for c in r.mb.received]
        i = len(cmds) - 1 - cmds[::-1].index("estop")
        assert "stop" not in cmds[i + 1:], cmds[i:]
        assert r.m.state == "ABORTED"
    finally:
        r.close()


def test_tow_max_n_follows_the_close_tow_cap(tmp_path):
    """The mission asks the base for its own cap (get tow_cap_n), so its log and numbers say what the base will really
    pull. No answer: the wanted value goes out and the firmware caps it."""
    from grappstar.comms.base import BaseTimeout
    from grappstar.mission import Mission
    cap = {"val": 22.4}

    class B:
        tel = {"line_m": 0.5}

        def get(self, key):
            assert key == "tow_cap_n"
            if cap["val"] is None:
                raise BaseTimeout("no reply")
            return {"val": cap["val"]}
    infos = []
    log = type("L", (), {"info": lambda self, m, **k: infos.append(m), "warn": lambda *a, **k: None,
                         "write": lambda *a, **k: None})()
    dart = type("D", (), {"status": lambda self: {"phase": "ANCHORED", "arms_on_stops": True, "ground": "in"}})()
    m = Mission(B(), dart, {}, None, log, analyse=lambda *a, **k: {})
    m.cfg.tip_pull_n = 75.0         # a rover that stands firmly
    assert m.tow_max_n(40) == 22.4 == m.shot["tow_capped_n"]
    assert any("capped" in i for i in infos)
    assert m.tow_max_n(15) == 15
    cap["val"] = 50.0
    assert m.tow_max_n(40) == 40 and m.tow_max_n(60) == 40       # one limit, 4 kg, while the drills are in the ground
    m.cfg.drills_proven = "2027-01-10 6"
    assert m.tow_max_n(60) == 50
    m.cfg.drills_proven = ""
    cap["val"] = None
    assert m.tow_max_n(40) == 40
