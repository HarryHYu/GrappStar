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
}
# the owner of the paper has the sentence. When it stands there this test says XPASS: then take the line out
WAIT = {"1b the print bundle": "faster_print/print_these_next.py", "2 a battery that swells: hands off": "docs/build/make_electronics_bench.py"}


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
