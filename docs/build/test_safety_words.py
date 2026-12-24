#!/usr/bin/env python3
"""Ten times two papers said different things about safety (docs/safety/READER_24_DEC.md, part 2). One sentence won, the loser was repaired.
This test stops when a loser comes back or a winner goes. It reads the sources and, where the student holds it, the finished page.

    python3 -m pytest -q docs/build/test_safety_words.py"""
import os
import re
import subprocess

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
N, B, D = "docs/next_version/", "docs/build/", "docs/safety/"
HOUR, SET, NAIL = N + "set_before/machine/FIRST_HOUR.pdf", N + "set_before/TEST_SHEET.pdf", N + "soil_hardness/NAIL_TEST.pdf"
BOOK, BLACK, BENCH, BUNDLE = "base/print_sets/BOOK_1_launcher_by_hand.pdf", B + "black_dart_evenings/BLACK_DART_EVENINGS.pdf", B + "ELECTRONICS_BENCH.pdf", N + "faster_print/print_these_next/00_READ_THIS_FIRST.pdf"
AWAKE, BYDA, SUN = r"awake until it ends", r"An adult has opened byda\.com\.au and shows the spot, 1 m away", r"6 to 10 in the morning or after 4"
# paper, words that must stand there, words that must not come back
RULES = {
    "1 nobody sleeps while it prints": [(BOOK, AWAKE, r"plate a night|night \d"), (B + "TODAY_2.pdf", AWAKE, r"That night"), (B + "START_HERE.pdf", r"nobody sleeps while it prints", r"first night"),
                                        (D + "FOR_A_PARENT.pdf", AWAKE, None), (N + "faster_print/BLACK_PLASTIC.pdf", r"at home and awake", None)],
    "1b the print bundle": [(BUNDLE, AWAKE, r"Runs all night")],
    "2 a battery that swells: hands off": [(D + "EMERGENCY_CARD.md", r"hisses, swells, smokes or burns\W+Do not touch it", None), (BENCH, r"do not touch it", r"Puffed up: outside")],
    "3 the parent knows where a battery is": [(D + "FOR_A_PARENT.pdf", r"only with you in the room", r"no battery in use")],
    "4 no cell in the plastic dart": [(BLACK, r"Never a battery cell in the plastic dart", r"one battery cell, meter"), ("kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf", r"NO REAL CELL", None)],
    "5 cables and pipes": [(f, BYDA, r"Ask first: no cable") for f in (HOUR, SET, NAIL)],
    "6 the soldering iron": [(B + "dart_one_evening/DART_ONE_EVENING.pdf", r"iron in its stand, window open, adult at home", None), (BLACK, r"an adult at home while the iron is on", r"nothing, it lies on")],
    "7 an adult at the hammer": [(HOUR, r"An adult is there", None)],
    "8 out of the sun": [(f, SUN, None) for f in (HOUR, SET, NAIL, N + "drill_bite/BITE_TEST.pdf")] + [(D + "SMALL_TESTS_CARD.pdf", r"before 10 or after 4", None)],
    "9 a glove at the drill": [(N + "drill_bite/BITE_TEST.pdf", r"glove on the other hand", None), (N + "drill_bite/plate/DRILL_ENDS_TEST.pdf", r"glove on the other hand", None)],
    "10 no nylon": [(f, r"no nylon, no elastic", r"strong, not elastic") for f in (N + "one_scoop/TEST_SHEET.pdf", N + "anchor_c/TEST_SHEET.pdf")],
    # ---- docs/safety/EVERY_BATTERY_MOMENT.md, the number is the row there
    "B3 loose cells in a box": [("docs/student/3_NEXT_dart_and_winch/0_OPEN_THIS_WHEN.pdf", r"round cells stay in a plastic box, tape over each button", None)],
    "B6 the meter's red lead": [(BENCH, r"red meter lead in the socket V, never in 10 A", None), (B + "one_motor/ONE_MOTOR.pdf", r"red meter lead back into V at once", None)],
    "B9 a hot battery is not carried": [(B + "ELECTRONICS_BUILD.md", r"getting bigger: do not touch it, everybody out", r"dented or hot pack"), (B + "src/02_safety.md", r"getting bigger: do not touch it, everybody out", r"dented or hot pack"),
                                        (B + "GrappStar_Build_Guide.pdf", r"getting bigger: do not touch it, everybody out", r"dented or hot pack")],
    "B10 the battery goes into its bag": [(BENCH, r"lead off the battery, bare ends taped\W+It goes into its bag", None)],
    "B21 no fuse in the Y piece": [(B + "wire_guide_launcher.html", r"A free leg gets a cap or tape: no fuse protects it", None)],
    "B25 to B28 the round cells": [(B + "ELECTRONICS_BUILD.pdf", w, None) for w in (r"button to the plus sign of the charger", r"flat end to the spring, always", r"no tweezers in the battery bay", r"only wooden stick and fingers")],
    "B30 waking the battery board": [(B + "ELECTRONICS_BUILD.pdf", r"tape over charge pins 2 and 3", None)],
    "B33 card over the cells": [(B + "ELECTRONICS_BUILD.pdf", r"piece of card over the cells while you solder", None)],
    "B37 the charge clips": [(B + "ELECTRONICS_BUILD.pdf", r"both clips taped down on wood, 10 cm apart", None)],
    "B39 drilling on the rover": [("docs/rover/MOUNTING_SHEET.pdf", r"Battery off the rover before you drill or screw", None)],
}
# the owner of the paper has the sentence. When it stands there this test says XPASS: then take the line out
WAIT = {}


def words(f):
    f = os.path.join(ROOT, f)
    t = subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True, check=True).stdout if f.endswith(".pdf") else open(f, encoding="utf-8").read()
    return re.sub(r"[\s|*]+", " ", t)


@pytest.mark.parametrize("rule", [pytest.param(r, marks=[pytest.mark.xfail(strict=True, reason=f"waits for {WAIT[r]}, repaired? Take it out of WAIT")] if r in WAIT else []) for r in RULES])
def test_one_sentence_wins(rule):
    bad = []
    for f, must, never in RULES[rule]:
        t = words(f)
        bad += [f"{f}: does not say '{must}'"] * (not re.search(must, t, re.I)) + [f"{f}: says again '{never}'"] * bool(never and re.search(never, t, re.I))
    assert not bad, "\n".join(bad)
