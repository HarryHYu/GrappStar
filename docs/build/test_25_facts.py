"""25 facts where an old value would hurt somebody or ruin a print. The list, the search and the table live in docs/safety/facts_25.py.

Red? Read which fact and which file. Is the value in the file old: repair the file. Did the right value change: change FACTS, then every paper it names.
About 40 seconds: it reads every text, web page, PDF, zip and print project in git."""
import os, re, sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../safety"))
import facts_25 as F


def test_there_are_25_and_each_says_something():
    assert len(F.FACTS) == 25 and len({n for n, *_ in F.FACTS}) == 25
    assert all(right or n.startswith("Print projects") for n, _, right, _ in F.FACTS)


def test_every_right_value_stands_in_its_paper():
    assert F.missing(F.everything()) == []


def test_no_old_value_in_a_paper_in_use():
    new = [x for x in F.old_ones(F.everything()) if not F.OLD.match(x[1]) and (x[0], x[1]) not in F.WAIT]
    assert new == [], "\n".join(map(str, new))


def test_the_heat_inside_every_print_project():
    assert F.wrong_heat(F.projects()) == []
    assert sum(1 for f, c in F.projects().items() if c and not F.OLD.match(f)) > 100


def test_no_new_print_project_without_settings():
    """the table names the ones of 24 December (without .3mf, so that test_settings_inside does not read it as: print this)"""
    known = open(os.path.join(F.HERE, "THE_25_FACTS.md")).read()
    assert [f for f, c in F.projects().items() if c is None and not F.OLD.match(f) and f"`{f[:-4]}`" not in known] == []


COLD = 80          # apart from its words: test_black_plastic reads this file too
PLANTED = [("Black plastic: drying", "Black PPA-CF: dry the roll 8 h at %d °C first" % COLD), ("Black plastic: drying", "filament dried (%d C, 8 h) and fed from a dry box" % COLD), ("Black plastic: nozzle and bed", "Nozzle 290 to 320 C, bed 100"),
           ("Hot iron for the brass inserts", "iron 290 to 300 °C for PPA-CF"), ("Flat battery of the rover, empty", "Under 8.0 V at rest: do not recharge it"), ("Dart battery before it is used", "under 7.0 V: charge first"),
           ("Push on a drill in the hand", "Never push harder than 2 kg"), ("Dart, drills in the ground", "4 kg on PLA, 8 kg on the strong dart"), ("Winch", "only its program stops it, at 55 N"), ("Scoop in the sand", "The scoop: never over 10 kg"), ("Scoop in the sand", "Smaller scoop (104 g with coins): stop at 2.5 kg too, never over 7 kg"),
           ("Big garden pieces", "Garden, the three big pieces 20 kg"), ("Small red screw", "Small red screw 5 kg"), ("Behind and beside a tight rope", "Is everybody 2 m away from the rope?"), ("Free space in front of the launcher", "free zone 15 x 10 m"),
           ("Each spring before it is used", "Each spring hung with 3 kg: 30 to 36 cm long"), ("Motor after shots with springs", "After 5 shots with springs the motor rests 10 minutes"), ("Screws and water", "Water it: 10 litres a square metre"),
           ("Too hot to test", "over 40 °C: not today"), ("Before any spring", "No answer from the police is a yes")]


@pytest.mark.parametrize("fact,words", PLANTED)
def test_a_planted_old_value_is_found(fact, words):
    assert [n for n, *_ in F.old_ones({"docs/new_sheet.md": words})] == [fact]
    assert [n for n, *_ in F.old_ones({"docs/x.zip!sheet.pdf": words})] == [fact]


def test_every_old_look_was_tried():
    assert {n for n, _ in PLANTED} == {n for n, _, _, rx in F.FACTS if rx}


def test_a_lost_right_value_and_wrong_heat_are_found():
    t = dict(F.everything())
    t[F.B3] = t[F.B3].replace("36 to 42 cm", "30 to 42 cm")
    assert [n for n, *_ in F.missing(t)] == ["Each spring before it is used"]
    cold = {"filament_type": ["PPA-CF"], "nozzle_temperature": ["260"], "textured_plate_temp": ["100"]}
    assert F.wrong_heat({"a.3mf": cold}) and not F.wrong_heat({"a.3mf": dict(cold, nozzle_temperature=["290"])})
