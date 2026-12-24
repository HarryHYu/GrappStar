"""STOP on bad lines: a short choice of tests/stop_bench.py (the long run is in STOP_TABLE.md). Pretend launcher, dart, WiFi and cable."""
import pytest

import stop_bench as B

pytestmark = pytest.mark.slow

# step, s of STOP against the command (minus: the command is still on its way), trouble, stop or estop, last movement allowed (s after STOP)
CASES = [
    ("COCK", 0.0, "none", "stop", .5), ("ANCHOR", -.2, "none", "estop", .5), ("RELEASE", .02, "none", "stop", .5), ("RETRIEVE", .1, "none", "estop", .5),
    ("COCK", .02, "launcher answers late", "stop", .5),          # it waited behind the command: 0.8 s
    ("FIRE", -.05, "launcher answers late", "estop", .5),
    ("ANCHOR", 0.0, "dart answers late", "stop", .5),
    ("ANCHOR", -.05, "dart command twice", "stop", .9),          # the second /auto arrives 0.3 s later and is stopped again
    ("ANCHOR", -.5, "dart answers late", "stop", 1.1),           # the command itself arrives 0.5 s after STOP
    ("ANCHOR", .1, "dart WiFi lost 1 s", "stop", 2.2),           # nobody can reach it for 1 s
    ("ANCHOR", .1, "Jetson restarts", "stop", 3.5),              # the new program finds the dart working and stops it
]


@pytest.mark.parametrize("step, at, trouble, how, limit", CASES)
def test_nothing_goes_on_after_stop(step, at, trouble, how, limit):
    x = B.one(step, at, trouble, how, seed=1)
    assert not x.get("skipped") and x["moved"] <= limit and not x["still"], x
