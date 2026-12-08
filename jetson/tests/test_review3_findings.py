"""Review round 3: tests that show real bugs in grappstar/mission.py against the base firmware (basesim) and the
mock base. Each test FAILS on the code as reviewed and passes once the finding is fixed."""
import threading
import time

import pytest

from grappstar.mission import MissionConfig
from mission_harness import Rig

import test_mission_realsim as RS
from basesim_transport import find_basesim

needs_basesim = pytest.mark.skipif(find_basesim() is None, reason="basesim not built")


def _tx_log(base):
    out = []

    def on_line(d, o):
        if d == "tx" or "evt" in o or ("id" in o and o.get("ok") is False):
            out.append((d, o))
    base.on_line = on_line
    return out


# ------------------------------------------------------------------ F2: tow rounds with the rover driving in
@pytest.mark.slow       # a whole mission on the real firmware: check_all.sh runs it
@needs_basesim
def test_tow_rounds_with_slack_do_not_fail(tmp_path):
    """The rover drives in between tow rounds (the held line goes slack); the next round sends tow again. The firmware
    must accept it (no BUSY), so TOW never fails with a fault prompt on a slack round."""
    r = RS.RealRig(tmp_path)

    class DriveRover(RS.RoverDrive):
        calls = 0

        def tow_assist(self, m, tn):
            self.calls += 1
            if self.calls >= 3:
                return "done"
            r.base.transport.sim(f"anchor {r.line_out - r.slack - 0.5 * self.calls}")   # rover drove 0.5 m in
            time.sleep(3.0 / RS.SPEED)
            return "slack"
    r.m.rover = DriveRover()
    try:
        r.m.start()
        r.m.thread.join(240)
        failed = [a for a in r.answers if "failed" in a[1]]
        assert not failed, failed
        assert r.m.state == "DONE", r.m.error
    finally:
        r.close()


# ------------------------------------------------------------------ F3: STOP while cocking: the drawn warning
@needs_basesim
def test_stop_while_cocking_warns_the_launcher_is_drawn(tmp_path):
    """STOP during COCK leaves the spring part drawn (phase COCKING). D51 has no de-cock: the end-of-mission error must
    say the launcher is drawn and that only a shot into a clear area empties it."""
    r = RS.RealRig(tmp_path)
    try:
        r.m.start()
        t0 = time.time()
        while r.m.step != "COCK":
            assert time.time() - t0 < 60
            time.sleep(0.005)
        r.base.wait_tel(lambda t: t.get("state") == "COCK" and (t.get("cock_deg") or 0) > 60, 20)
        r.m.abort("operator STOP")
        r.base.safe_stop()                         # what App.act_stop does next
        r.m.thread.join(20)
        assert r.base.status()["phase"] == "COCKING"
        assert r.m.state == "ABORTED"
        assert "DRAWN" in r.m.error and "no de-cock" in r.m.error, r.m.error
    finally:
        r.close()


# ------------------------------------------------------------------ F5: reshoot limit abandons the dart
def test_reshoot_limit_still_retrieves_the_dart(tmp_path):
    """reshoot() counts and aborts BEFORE bringing the dart home: past max_reshoots a NO GO leaves the dart on the
    ground with the line out (D22: a no-go retrieves the unanchored dart)."""
    r = Rig(tmp_path, verdict="NO_GO", cfg=MissionConfig(max_reshoots=0))
    r.policy["Landing zone"] = "Retrieve and reshoot"
    try:
        m = r.run()
        # D51: a NO GO comes home by retrieve (full duty, then the approach into the carriage)
        assert "RETRIEVE" in r.steps(), (m.state, m.error, r.steps())
        t = r.base.wait_tel(lambda t: t["sw"].get("S"), 2, what="seated")
        assert t["sw"].get("S"), "dart must be seated before the reshoot limit ends the mission"
    finally:
        r.close()
