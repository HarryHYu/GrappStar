"""Round 5: RETRIEVE must not wait out the reset timeout for a RESET that already came; the firmware alone computes the
retrieve time limit; the tow follows the base's tension_cal flag."""
from mission_harness import Rig


def test_retrieve_leaves_the_time_limit_to_the_firmware(tmp_path):
    """One formula in one place: the mission sends no max_s, the firmware computes it from line_m."""
    r = Rig(tmp_path)
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        sent = [c for c in r.mb.received if c.get("until") == "seated"]
        assert sent and all("max_s" not in c for c in sent), sent
    finally:
        r.close()


def test_retrieve_does_not_wait_for_a_reset_that_already_came(tmp_path):
    """The first wait for the launcher RESET consumes the shot mark; a later step (TOW, RETRIEVE) must not wait for a
    NEW RESET event and sit out the whole reset timeout (30 s on hardware)."""
    r = Rig(tmp_path)
    try:
        m = r.run(90)
        assert m.state == "DONE", m.error
        t = {h["state"]: h["t"] for h in m.history}
        assert t["RETRIEVE"] - t["RELEASE"] < 8.0, t["RETRIEVE"] - t["RELEASE"]
    finally:
        r.close()


def _tow_rig(tmp_path, set_k=None, flag_supported=True):
    r = Rig(tmp_path)
    if set_k is not None:
        with r.mb.lock:
            assert r.mb._c_set({"key": "k_n_per_a", "val": set_k}, {}) is None   # CALIBRATION (f): tension_cal true
    if not flag_supported:
        real_get = r.base.get
        def get(key, *a, **kw):
            if key == "tension_cal":
                from grappstar.comms.base import BaseError
                raise BaseError("get", "BAD_KEY", {})
            return real_get(key, *a, **kw)
        r.base.get = get
    r.policy["TOW refused"] = "Release the dart"
    return r


def test_tow_follows_the_base_tension_cal_flag(tmp_path):
    # calibrated on the bench to a value that happens to equal the default: the flag says calibrated, so tow
    r = _tow_rig(tmp_path, set_k=13.1)
    try:
        m = r.run(120)
        assert m.state == "DONE", m.error
        assert not any("TOW refused" in a[0] for a in r.answers) and "TOW" in r.steps()
    finally:
        r.close()


def test_tow_refused_when_the_flag_cannot_be_read(tmp_path):
    """No answer to get tension_cal: treated as not calibrated, whatever k_n_per_a is."""
    r = _tow_rig(tmp_path, set_k=11.3, flag_supported=False)
    try:
        m = r.run(120)
        assert any("TOW refused" in a[0] for a in r.answers)
        assert m.state == "DONE" and "RELEASE" in r.steps()
    finally:
        r.close()


def test_f22_tow_rounds_stop_before_a_new_tow(tmp_path):
    """systest F22: the HOLD keeps its held estimate at the limit; a tow re-sent from HOLD
    answers LIMIT "already at the limit" and never takes up the rover's slack. Each later round must send stop
    (and see ABORTED) before its new tow, and must not skip the pull because of the held estimate."""
    from mission_harness import ScriptRover
    r = _tow_rig(tmp_path, set_k=11.3)                 # calibrated: the tow is allowed
    r.m.rover = ScriptRover(r, rounds=3)
    sent = []
    real = r.base.cmd
    def cmd(name, *a, **kw):
        if name in ("stop", "reel"):
            sent.append((name, kw.get("until")))
        return real(name, *a, **kw)
    r.base.cmd = cmd
    try:
        m = r.run(120)
        assert m.state == "DONE", m.error
        hist = r.steps()
        assert "TOW" in hist
        tows = [i for i, x in enumerate(sent) if x == ("reel", "tension")]
        assert len(tows) >= 3, sent                     # every round pulls (none skipped on the held estimate)
        for i in tows[1:]:
            assert sent[i - 1][0] == "stop", sent       # stop right before each later tow
    finally:
        r.close()
