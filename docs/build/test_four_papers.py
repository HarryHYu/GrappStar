#!/usr/bin/env python3
"""The numbers that SHORT_REPORT, WHICH_WAY, PRINT_THESE_NEXT, the garden test and the long report share, and the sheets behind them. A reader found them
contradicting each other on 24 December 2026. Every finished paper is read as the student sees it; two different numbers stop the test.

    python3 -m pytest -q docs/build/test_four_papers.py

A guess has changed? Change it in the sheet it comes from, make the papers again, then put the new number here."""
import re

import pytest
import test_same_numbers as same

N = "docs/next_version/"
SHORT, WAY, PRINT, GARDEN = "docs/report/short/SHORT_REPORT.pdf", N + "which_way/WHICH_WAY.pdf", N + "faster_print/PRINT_THESE_NEXT.pdf", N + "anchor_tests/GARDEN_PULL_TEST.pdf"
SAND, SCREW, SCOOP, HOUR, WHEEL, WHEELP, REPORT, SANDP, HOLD, CLASS, WORK, HOURMD = N + "which_ground/SAND_DAY.md", N + "set_before/TEST_SHEET.pdf", N + "one_scoop/ONE_SCOOP.md", N + "set_before/machine/FIRST_HOUR.pdf", N + "wheel_test/WHEEL_TEST.md", N + "wheel_test/WHEEL_TEST_SHEET.pdf", "docs/report/GrappStar_Report.pdf", N + "which_ground/SAND_DAY.pdf", N + "set_before/hold_checked/README.md", "docs/classpack/README.md", "docs/report/how_we_worked/HOW_WE_WORKED.pdf", N + "set_before/machine/FIRST_HOUR.md"
X = r"(\d+(?:\.\d+)?)"

# what, the number, how far a rounded one may be off, who says it (one group of the pattern is one number)
SHARED = [
    ("the rover all this is counted for, kg", (3,), 0, [(SHORT, rf"all our guesses for a robot of {X} kilograms"), (WAY, rf"By our guesses, for a {X} kg rover")]),
    ("of 100 places: no machine", (58,), 0, [(SHORT, rf"In {X} of 100 imagined places no machine"), (WAY, rf"No machine {X}(?: |$)"), (REPORT, rf"In {X} of 100 imagined places no machine"), (WORK, rf"the likeliest answer \({X}\)")]),
    ("of 100 places: the screw", (10,), 0, [(SHORT, rf"the scoop, in {X} the screw"), (REPORT, rf"laid out by hand, and in {X} the screw"), (WORK, rf"it is last \({X}\)"), (WAY, rf"Set a screw first {X} of 100")]),
    ("of 100 places: the scoop, thrown and laid out together", (32,), 0, [(SHORT, rf"in {X} it is the scoop"), (REPORT, rf"in {X} it is the scoop")]),
    ("of 100 places: the scoop, each way", (16,), 0, [(WAY, rf"Throw a scoop {X}"), (WAY, rf"no launcher\) {X}")]),
    ("weight of the test cart, kg", (5,), 0, [(SHORT, rf"A cart of {X} kilograms, sunk in dry sand"), (WAY, rf"Cart of {X} kg, 5 rounds"), (SAND, rf"\*\*Prediction in kg, {X} kg cart")]),
    ("guess, cart with locked wheels, kg", (5,), 0, [(SHORT, rf"locked wheels {X} kilograms"), (SAND, rf"\*\*locked\*\*, printed cart [^|]*\| \*\*{X} \(")]),
    ("guess, cart with free wheels, kg", (2.8,), 0, [(WHEEL, rf"Turning freely \|[^|]*\|[^|]*= {X} kg"), (WHEELP, rf"turning {X} \(1\.3 to 5\.5\)"), (SHORT, rf"wheels free {X} kilograms"), (SAND, rf"Wheels \*\*free\*\* \| \*\*{X} \("), (SANDP, rf"Free,? highest(?: / / / / /)? ?{X} \(1\.3 to 5\.5\)")]),
    ("pulls measured by others that check our formula", (66,), 0, [(HOLD, rf"44 cases \({X} pulls\)"), (CLASS, rf"checked against {X} pulls measured by others"), (WORK, rf"compared with {X} pulls that others had measured")]),
    ("guess, cart with turned wheels, kg", (1.7,), 0, [(SHORT, rf"turns the wheels {X} kilograms"), (SAND, rf"with the push added \*\*{X} kg")]),
    ("guess, scoop laid out by hand, kg", (5.5,), 0, [(SHORT, rf"same sand {X} kilograms"), (SAND, rf"Scoop, 60 to 120 cm \| \*\*{X} \(")]),
    ("door: turned wheels must need less, kg (half of the cart)", (2.5,), 0, [(WAY, rf"under half the weight: {X} kg"), (SAND, rf"\*\*under {X} kg = the door to a machine for a 3 kg rover")]),
    ("door: the scoop holds at least, kg", (4.3,), 0, [(SHORT, rf"scoop holds less than {X} kilograms"), (WAY, rf"Scoop under {X} kg"), (SCOOP, rf"averages under {X} kg in dry sand")]),
    ("door: the small screw holds, kg", (2.5,), 0, [(SHORT, rf"screw does not hold {X} kilograms"), (WAY, rf"2 of 3 hold {X} kg"), (SCREW, rf"2 of 3 hold {X} kg: passed")]),
    ("mark for the small screw, rover of 3 and 2 kg, kg", (2.5, 1.8), 0, [(SCREW, rf"2 of 3 hold {X} kg: passed[^.]*\. That is the mark for a 3 kg rover\. For 2 kg it is {X} kg"), (HOURMD, rf"Needed pull: {X} kg for a 3 kg rover, {X} kg for a 2 kg rover")]),
    ("push on the screw like a rover of 3 kg, kg", (.9,), 0, [(SHORT, rf"robot can, {X} kilograms"), (WAY, rf"rover, {X} for 3 kg")]),
    ("push on the screw for a rover of 2, 3, 5 kg, kg", (.6, .9, 1.5), 0, [(WAY, rf"{X} kg for a 2 kg rover, {X} for 3 kg, {X} for 5 kg"), (SCREW, rf"{X} kg for a 2 kg rover, {X} kg for 3 kg, {X} kg for 5 kg")]),
    ("push in the first hour for a rover of 3, 2, 5 kg, g", (900, 600, 1500), 0, [(HOUR, rf"until it shows {X} g\. That is all a 3 kg rover can give\. A 2 kg rover: {X} g\. A 5 kg rover: {X} g")]),
    ("guess, depth of the small screw, cm", (2, 4), 0, [(SHORT, rf"gets it only {X} to {X} centimetres deep"), (SHORT, rf"How deep\? {X} to {X} cm"), (WAY, rf"We guess {X} to {X} cm"), (REPORT, rf"gets it only {X} to {X} cm into settled soil")]),
    ("print of the screws of the test sheet, g", (33,), 0, [(SCREW, rf"by_hand_PLA\.3mf \(1\.2 hours, {X} g")]),
    ("print of the screw of the first hour, minutes, g", (46, 21), 0, [(PRINT, rf"One small screw and a key .{{0,60}}? {X} minutes, {X} g"), (HOUR, rf"plate_PLA\.3mf, {X} minutes, {X} g"), (WAY, rf"Print {X} min, {X} g")]),
    ("push in the first hour, g, like a rover of kg", (900, 3), 0, [(HOUR, rf"until it shows {X} g\. That is all a {X} kg rover can give")]),
    ("print of the garden pieces, g", (205,), 1, [(PRINT, rf"Both files together 5\.8 hours, {X} g"), (GARDEN, rf"about 5\.7 hours and {X} g")]),
    ("print of the garden pieces, hours", (5.65,), .1, [(GARDEN, rf"about {X} hours and 205 g")]),          # one plate, rim 5 mm: 205 g. The two halves in the zip have a rim of 8 mm: 206 g
]


def wrong(text=same.text):
    out = []
    for name, want, off, places in SHARED:
        for f, p in places:
            if same.left_out(f):
                continue
            got = [tuple(float(q) for q in m.groups() if q) for m in re.finditer(p, text(f))]
            if not got:
                out.append(f"{name}: {f} does not say it any more (looked for: {p})")
            out += [f"{name}: should be {want}, but {f} says {g}" for g in got if len(g) != len(want) or any(abs(a - b) > off + 1e-9 for a, b in zip(g, want))]
    return out


def test_the_papers_share_one_set_of_numbers():
    assert not wrong(), "\n" + "\n".join(wrong())


def test_the_two_scoops_add_up():
    v = {n: w[0] for n, w, _, _ in SHARED}
    assert 2 * v["of 100 places: the scoop, each way"] == v["of 100 places: the scoop, thrown and laid out together"]
    assert 99 <= sum(v["of 100 places: " + k] for k in ("no machine", "the screw", "the scoop, thrown and laid out together")) <= 101      # rounded


@pytest.mark.parametrize("paper, a, b", [(SHORT, "In 58 of 100", "In 39 of 100"), (WAY, "Scoop under 4.3 kg", "Scoop under 3.4 kg"), (SHORT, "wheels free 2.8 kilograms", "wheels free 2.5 kilograms"), (SHORT, "gets it only 2 to 4", "gets it only 4 to 10"), (PRINT, "5.8 hours, 206 g", "5.8 hours, 132 g")])
def test_a_wrong_number_is_seen(paper, a, b):
    assert a in same.text(paper), (paper, a)
    assert any(paper in q for q in wrong(lambda f: same.text(f).replace(a, b) if f == paper else same.text(f)))
