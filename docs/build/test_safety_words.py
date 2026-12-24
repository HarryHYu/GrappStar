#!/usr/bin/env python3
"""Ten times two papers said different things about safety (docs/safety/READER_24_DEC.md, part 2). One sentence won, the loser was repaired.
This test stops when a loser comes back or a winner goes. It reads the sources and, where the student holds it, the finished page.

    python3 -m pytest -q docs/build/test_safety_words.py"""
import glob
import os
import re
import subprocess

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
N, B, D = "docs/next_version/", "docs/build/", "docs/safety/"
HOUR, SET, NAIL = N + "set_before/machine/FIRST_HOUR.pdf", N + "set_before/TEST_SHEET.pdf", N + "soil_hardness/NAIL_TEST.pdf"
BOOK, BLACK, BENCH, BUNDLE = "base/print_sets/BOOK_1_launcher_by_hand.pdf", B + "black_dart_evenings/BLACK_DART_EVENINGS.pdf", B + "ELECTRONICS_BENCH.pdf", N + "faster_print/print_these_next/00_READ_THIS_FIRST.pdf"
AWAKE, BYDA, SUN = r"awake until it ends", r"The cable plans are there \(byda\.com\.au\) and an adult shows the spot, 1 m away", r"6 to 10 in the morning or after 4"
# paper, words that must stand there, words that must not come back
RULES = {
    "1 nobody sleeps while it prints": [(BOOK, AWAKE, r"plate a night|night \d"), (B + "TODAY_2.pdf", AWAKE, r"That night"), (B + "START_HERE.pdf", r"nobody sleeps while it prints", r"first night"),
                                        (D + "FOR_A_PARENT.pdf", AWAKE, None), (N + "faster_print/BLACK_PLASTIC.pdf", r"at home and awake", None)],
    "1b the print bundle": [(BUNDLE, AWAKE, r"Runs all night")],
    "2 a battery that swells: hands off": [(D + "EMERGENCY_CARD.md", r"swells, hisses, smells, smokes or burns\W+Do not touch it", None), (BENCH, r"do not touch it", r"Puffed up: outside")],
    "3 the parent knows where a battery is": [(D + "FOR_A_PARENT.pdf", r"only with you in the room", r"no battery in use")],
    "4 no cell in the plastic dart": [(BLACK, r"Never a battery cell in the plastic dart", r"one battery cell, meter"), ("kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf", r"NO REAL CELL", None),
                                    ("kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf", r"plastic dart, also with the new cover on", None), ("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", r"Never a battery cell in a plastic \(PLA\) body", None),
                                    ("kedge/pack_v39/KEDGE_round11_build_in_pictures.pdf", r"never a battery cell in a plastic \(PLA\) one", None), ("kedge/pack_v39/KEDGE_round11_what_is_in_each_file.pdf", r"Never a battery cell in it", None),
                                    (B + "ELECTRONICS_BUILD.pdf", r"A slot alone proves nothing", None), ("firmware/dart/WIRING.md", r"also with a slot in its tail cover", None)],
    "4e only the program keeps the winch's pull low": [("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", r"first real pull of the winch is never on the dart", r"winch stalls at"), ("kedge/pack_v38/KEDGE_round10_run_sheet.pdf", r"only its program stops it", r"winch stalls at"),
                                                       ("kedge/DART_PULLTEST.md", r"first real pull of the winch is never on the dart", r"winch stalls at"), (D + "TEST_DAY_CARD_MOTOR.pdf", r"First pull ever: on a post, with the scale", None), ("docs/rover/MOUNTING_SHEET.pdf", r"very first pull is on a post", None)],
    "4c a drill fits on the wrong arm": [("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", r"Count the dimples first", None), ("kedge/pack_v39/KEDGE_round11_build_in_pictures.pdf", r"a drill fits on the wrong arm", r"caps and drills are mirror images"),
                                         ("firmware/dart/WIRING.md", r"first count the dimples", None), (B + "ELECTRONICS_BUILD.pdf", r"first count the dimples", None)],
    "4d old parts away": [("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", r"Put the plastic dart and its spare pieces into a box", None)],
    "4b the key without its finger": [("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", r"thin finger every time before you plug in", None)],
    "5 cables and pipes": [(f, BYDA, r"Ask first: no cable") for f in (HOUR, SET, NAIL)],
    "6 the soldering iron": [(B + "dart_one_evening/DART_ONE_EVENING.pdf", r"iron in its stand, window open, adult at home", None), (BLACK, r"an adult at home while the iron is on", r"nothing, it lies on")],
    "7 an adult at the hammer": [(HOUR, r"An adult is there", None)],
    "8 out of the sun": [(f, SUN, None) for f in (HOUR, SET, NAIL, N + "drill_bite/BITE_TEST.pdf")] + [(D + "SMALL_TESTS_CARD.pdf", r"before 10 or after 4", None)],
    "9 a glove at the drill": [(N + "drill_bite/BITE_TEST.pdf", r"glove on the other hand", None), (N + "drill_bite/plate/DRILL_ENDS_TEST.pdf", r"glove on the other hand", None)],
    "10 no nylon": [(f, r"no nylon, no elastic", r"strong, not elastic") for f in (N + "one_scoop/TEST_SHEET.pdf", N + "anchor_c/TEST_SHEET.pdf")],
    # ---- docs/safety/EVERY_BATTERY_MOMENT.md, the number is the row there
    "B3 loose cells in a box": [("docs/student/3_NEXT_dart_and_winch/0_OPEN_THIS_WHEN.pdf", r"round cells stay in a plastic box, tape over each button", None)],
    "B6 the meter's red lead": [(BENCH, r"red meter lead in the socket V, never in 10 A", None), (B + "one_motor/ONE_MOTOR.pdf", r"red meter lead back into V at once", None)],
    "B9 a hot battery is not carried": [(B + "ELECTRONICS_BUILD.md", r"getting bigger: do not touch it, (do not carry it, )?everybody out", r"dented or hot pack"), (B + "src/02_safety.md", r"getting bigger: do not touch it, (do not carry it, )?everybody out", r"dented or hot pack"),
                                        (B + "GrappStar_Build_Guide.pdf", r"getting bigger: do not touch it, (do not carry it, )?everybody out", r"dented or hot pack")],
    "B10 the battery goes into its bag": [(BENCH, r"lead off the battery, bare ends taped\W+It goes into its bag", None)],
    "B21 no fuse in the Y piece": [(B + "wire_guide_launcher.html", r"A free leg gets a cap or tape: no fuse protects it", None)],
    "B25 to B28 the round cells": [(B + "ELECTRONICS_BUILD.pdf", w, None) for w in (r"button to the plus sign of the charger", r"flat end to the spring, always", r"no tweezers in the battery bay", r"only wooden stick and fingers")],
    "B30 waking the battery board": [(B + "ELECTRONICS_BUILD.pdf", r"tape over charge pins 2 and 3", None)],
    "B33 card over the cells": [(B + "ELECTRONICS_BUILD.pdf", r"piece of card over the cells while you solder", None)],
    "B37 the charge clips": [(B + "ELECTRONICS_BUILD.pdf", r"both clips taped down on wood, 10 cm apart", None)],
    "B39 drilling on the rover": [("docs/rover/MOUNTING_SHEET.pdf", r"Battery off the rover before you drill or screw", None)],
}
# the owner of a paper has the sentence, it does not stand there yet: rule -> file. XPASS: repaired, take the line out
WAIT = {}

# A battery beside metal. A page that names a cell or a pack within 90 letters of a probe, a clip, a bare wire, a spring or a tool must carry one of these sentences.
CELL, PACK = r"\b(battery cells?|round cells?|cells?|18350)\b", r"\b(battery(?! for (it|the scale))|batteries|flat pack|LiPo|XT60)\b"
METAL = r"\b(probes?|clips?|bare (wires?|ends?|metal|legs?)|battery springs?|spring|screwdrivers?|tweezers|pliers|paperclips?|wire ends?)\b"
SAFE_CELL = (r"never a real battery cell|no real cell|no cell in it|never (use )?a battery cell|no battery cell|not today:[^.]*battery cells|no metal tool|"
             r"loop plug (still )?out|with no fuse|wooden stick")
SAFE_PACK = SAFE_CELL + r"|(battery|plug) (still )?out|no battery\b|battery (unplugged|card)|yellow (battery )?plug|through (its|a|the) (10 A )?fuse|fuse stays|no bare metal"
# long books and lists of parts: the sentence once in the paper, not on every page. All other papers: on the page itself
BOOKS = ("ELECTRONICS_BUILD.pdf", "GrappStar_Build_Guide.pdf", "KEDGE_round11_run_sheet.pdf")
EXCUSED = {"KEDGE_round11_what_changed.pdf": "a picture of old and new, nothing to do by hand", "KEDGE_round11_wire_cutting_sheet.pdf": "lengths of wires, no battery on the table"}
PAPERS = ["docs/student/**/*.pdf", "kedge/pack_v39/**/*.pdf", "docs/build/**/*.pdf", "firmware/**/*.pdf", "jetson_smart/*.pdf", N + "**/*.pdf", "docs/safety/*.pdf", "docs/rover/*.pdf",
          "docs/report/after_the_drill_test/*.pdf", "base/print_sets/*.pdf", "testkit/**/*.pdf"]


def words(f):
    f = os.path.join(ROOT, f)
    t = subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True, check=True).stdout if f.endswith(".pdf") else open(f, encoding="utf-8").read()
    return re.sub(r"[ \t\n\r|*]+", " ", t)


def battery_beside_metal(pages, book=False):
    """[(page, what is missing, the words)]"""
    bad, whole = [], " ".join(pages)
    for i, t in enumerate(pages, 1):
        t = re.sub(r"luggage scale, spare battery for it", "luggage scale", t)       # the small battery of a bought scale is no danger
        for what, name, safe in (("cell", CELL, SAFE_CELL), ("pack", PACK, SAFE_PACK)):
            near = [t[max(0, m.start() - 90):m.end() + 90] for m in re.finditer(name, t, re.I)]
            near = [q for q in near if re.search(METAL, q, re.I)]
            if near and not re.search(safe, whole if book else t, re.I):
                bad.append((i, f"names a {what} beside metal and has no safe sentence", near[0]))
    return bad


@pytest.mark.parametrize("rule", [pytest.param(r, marks=[pytest.mark.xfail(strict=True, reason=f"waits for {WAIT[r]}, repaired? Take it out of WAIT")] if r in WAIT else []) for r in RULES])
def test_one_sentence_wins(rule):
    bad = []
    for f, must, never in RULES[rule]:
        t = words(f)
        bad += [f"{f}: does not say '{must}'"] * (not re.search(must, t, re.I)) + [f"{f}: says again '{never}'"] * bool(never and re.search(never, t, re.I))
    assert not bad, "\n".join(bad)


def test_the_bad_page_of_24_december_is_caught():
    """The page that reached the student: a bare cell in an open box, meter tips beside it."""
    page = ("The open box for ONE battery cell, with the soft bridge. Hard? Push the cell down, pull the strip out. your meter (volts, one probe on the spring, one on the plate) never drops. "
            "Never let one piece of metal touch spring and plate together. It covers the rim, because the rim is minus.")
    assert battery_beside_metal([page])
    assert not battery_beside_metal([page + " NO REAL CELL in this open box."])


def test_every_battery_beside_metal_has_its_sentence():
    files = sorted({os.path.relpath(f, ROOT) for p in PAPERS for f in glob.glob(os.path.join(ROOT, p), recursive=True)})
    assert len(files) > 100
    bad = [f"{f} page {i}: {what}: ...{q}..." for f in files if os.path.basename(f) not in EXCUSED for i, what, q in battery_beside_metal(words(f).split("\f"), os.path.basename(f) in BOOKS)]
    assert not bad, "\n".join(bad)
