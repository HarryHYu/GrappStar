"""Numbers and words that stand twice, in the program of the dart and in this one: they must not drift apart. Read from the source of the dart."""
import os
import re

import pytest

from grappstar import cli, mission
from grappstar.comms import dart

LOGIC = os.path.join(os.path.dirname(__file__), "..", "..", "firmware", "dart", "kedge_dart", "kedge_logic.h")
pytestmark = pytest.mark.skipif(not os.path.exists(LOGIC), reason="the dart's program is not in this checkout")


def source():
    with open(LOGIC, encoding="utf-8") as f:
        return re.sub(r"//[^\n]*", "", f.read())


def number(name):
    m = re.search(r"\b" + name + r" = ([\d.]+)", source())
    assert m, f"{name} is gone from kedge_logic.h"
    return float(m.group(1))


def test_the_waits_are_longer_than_the_limits_of_the_dart():
    c = mission.MissionConfig()
    assert c.anchor_timeout_s > number("autoMaxMs") / 1000
    assert c.release_timeout_s > number("releaseMaxMs") / 1000


def test_the_battery_line_for_arming_is_the_one_of_the_dart():
    assert mission.MissionConfig().dart_rail_min_v == number("armMinV")


def test_the_help_texts_name_the_limits_of_the_dart():
    h = mission.DART_FAULT_HELP
    assert f"{number('autoMaxMs') / 1000:g} s" in h["SEQ_TIMEOUT"] and f"{number('releaseMaxMs') / 1000:g} s" in h["SEQ_TIMEOUT"]
    assert f"{number('kickMaxMs') / 1000:g} s" in h["KICK_TIMEOUT"]
    assert f"{number('tripMa') / 1000:g} A" in h["OVERCURRENT"]
    assert f"{number('lowRailV'):g} V" in h["LOW_RAIL"]
    assert f"{number('rightTries'):g} moves" in h["NOT_UPRIGHT"]


def test_every_fault_step_and_phase_that_is_compared_here_exists_in_the_dart():
    s = source()
    for word in (*mission.DART_FAULT_HELP, *mission.DRILL_SEQS, *mission.HALFWAY_WARNINGS, *dart.PHASES, "released", "aborted"):
        assert f'"{word}"' in s, word


def test_the_base_watchdog_is_the_same_on_the_command_line_and_in_the_app():
    assert cli.HOST_TIMEOUT_S == mission.MissionConfig().host_timeout_s
