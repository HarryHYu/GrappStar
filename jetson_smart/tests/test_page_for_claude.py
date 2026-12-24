"""jetson/FOR_THE_CLAUDE_ON_THE_JETSON.md leads through the first evening: do its lines and limits still fit the programs?"""
import os
import re

from smart_rover import __main__ as m
from smart_rover import eye_read, slip, slip_read
from smart_rover.ruler import PRACTICE, STILL

PAGE = open(os.path.join(os.path.dirname(__file__), "..", "..", "jetson", "FOR_THE_CLAUDE_ON_THE_JETSON.md"), encoding="utf-8").read()
EVENING = PAGE.split("## The first evening")[1].split("## Where you may work")[0]


def test_every_line_can_be_typed():
    lines = re.findall(r"python3 (~/GrappStar/jetson_smart/start\.py)(?: (\w+))?((?: --\w+)*)", EVENING)
    assert {w for _, w, _ in lines} == {"check", "ruler", "slip", "result"} and any(o.strip() == "--hand" for _, w, o in lines if w == "slip")
    for _, w, _ in lines:
        assert '"%s"' % w in open(m.__file__, encoding="utf-8").read()


def test_the_limits_are_those_of_the_programs():
    assert PRACTICE == "0" and "Key 0, practice" in EVENING and STILL == "5" and "Key 5, do not touch" in EVENING
    assert eye_read.NEED["1"] == 5 and "Five pushes" in EVENING and eye_read.NEED["5"] == 2 and "Twice." in EVENING
    assert slip.TURNS * 4 == 32 and "click 32" in EVENING and 14 <= 4 * slip_read.EARLY <= 15 and slip_read.NEED == 3 and "Three runs" in EVENING and "Every fourth click is higher" in EVENING


def test_steps_and_no_forbidden_things():
    assert [int(n) for n in re.findall(r"^\| (\d+) \|", EVENING, re.M)] == list(range(1, 12))
    assert not re.search(r"serve|rm -|sudo|reset|desk\b", EVENING) and "\u2014" not in PAGE and "\u2013" not in PAGE
