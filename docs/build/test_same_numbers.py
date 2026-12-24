#!/usr/bin/env python3
"""One list of truth for all soil and sand tests. Every limit, distance, count, time, weight and pass mark stands here once, with the places that say it.

    python3 -m pytest -q docs/build/test_same_numbers.py      reads the numbers out of the papers, stops when two disagree (needs pypdf, a few seconds)
    python3 docs/build/test_same_numbers.py                   the same, and writes the table docs/build/TEST_NUMBERS.md

A number has changed? Change it in FACTS, run this file: it names every paper that still says the old one. Then make those papers again.
A place is (file, pattern). Each group of the pattern is one number, in the order of the value. A PDF is read as the student sees it."""
import functools
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
N, K, S = "docs/next_version/", "testkit/protocols/", "docs/student/"
GT, GP, FORM = N + "anchor_tests/GARDEN_PULL_TEST.md", N + "anchor_tests/GARDEN_PULL_TEST.pdf", N + "anchor_tests/PULL_FORM.pdf"
BT, BP, DE = N + "drill_bite/BITE_TEST.md", N + "drill_bite/BITE_TEST.pdf", N + "drill_bite/plate/DRILL_ENDS_TEST.pdf"
T1, T1P, T2, T2P, T9, T9P = K + "T1_drill_bite.md", K + "T1_drill_bite.pdf", K + "T2_pull_out.md", K + "T2_pull_out.pdf", K + "T9_stick.md", K + "T9_stick.pdf"
KIT, DP, WORDS, REP = "testkit/README.md", "kedge/DART_PULLTEST.md", "testkit/tools/enter_words.js", "docs/report/GrappStar_Report.md"
ONE, ONEP, LIGHT = N + "one_scoop/ONE_SCOOP.md", N + "one_scoop/TEST_SHEET.pdf", N + "anchor_c/TEST_SHEET.pdf"
SAND, SANDP, HOW, LONGP = N + "which_ground/SAND_DAY.md", N + "which_ground/SAND_DAY.pdf", N + "anchor_tests/results/HOW_TO.md", N + "which_ground/LONG_TEST.pdf"
MORN, SET, WEEK = "docs/report/paper/ONE_MORNING.md", N + "set_before/TEST_SHEET.md", N + "tests/WEEKEND_TEST.md"
D = "docs/report/after_the_drill_test/"
GD = N + "test_days/GARDEN_DAY.md"
YES, HALF, NO = D + "PLAN_YES.md", D + "PLAN_HALF.md", D + "PLAN_NO.md"
TODAY, TODAYP, START = "docs/build/TODAY.md", "docs/build/TODAY.pdf", "docs/build/START_HERE.md"
PS, P1 = N + "anchor_tests/prediction_scoop.json", N + "anchor_tests/prediction_one_scoop.json"
X = r"([\d.]+)"
SHORT, DARTPAPER = "docs/report/short/SHORT_REPORT.md", "docs/report/paper/paper/paper.tex"
CHANGE, CHANGED = "docs/report/WHAT_WOULD_CHANGE_THE_ANSWER.md", "docs/report/what_would_change.txt"

FACTS = [
    # name, value(s), unit, places
    ("Stop: plastic (PLA) dart", (4,), "kg", [(T2, rf"\*\*Its limit is {X} kg\.\*\*"), (T2P, rf"{X} kg on PLA"), (KIT, rf"PLA dart: never over {X} kg"), (DP, rf"the stop is {X} kg, on a PLA frame and on the black one"), (WORDS, rf"PLA dart: never over {X} kg"), (REP, rf"\(PLA\) may be pulled with {X} kg, about 39 N")]),
    ("Stop: strong black dart, drills in the ground", (4,), "kg", [(T2, rf"{X} kg on the strong dart"), (T2P, rf"{X} kg on the strong dart"), (KIT, rf"Strong dart: never over {X} kg"), (DP, rf"the scale reaches \*\*{X} kg"), (WORDS, rf"Strong black dart: never over {X} kg"), ("kedge/round37.py", rf"With the drills in the ground the stop is {X} kg"), (N + "faster_print/black/BLACK_CARD.pdf", rf"Drills in the ground: {X} kg"), ("kedge/round11/first_pull/FIRST_REAL_PULL.pdf", rf"Never more than {X} kg")]),
    ("Stick on the dart's back: one drill holds alone, tip sideways over", (1,), "cm", [(T2, rf"tip more than {X} cm to the side"), (T2P, rf"tip more than {X} cm to the side"), (DP, rf"\*\*Over {X} cm: only one drill holds"), (WORDS, rf"over {X} cm to the side"), ("kedge/round11/ONE_DRILL_ALONE.md", rf"\*\*Limit: {X} cm"), ("kedge/round11/first_pull/FIRST_REAL_PULL.pdf", rf"Tip more than {X} cm to the side")]),
    ("Stop while the dart's arms are not down on their stops", (0.5,), "kg", [(T1, r"nobody pulls harder than (half a) kilo"), (T2, r"anybody pulls harder than (half a) kilo"), (KIT, r"anybody pulls harder than (half a) kilo"), (WORDS, r"anybody pulls harder than (half a) kilo"), (DP, rf"do not pull harder than {X} kg")]),
    ("Stop: the OLD two-part scoop of anchor C, 59 g (not the 104 g one)", (5,), "kg", [(PS, r'"stop_at_kg": (\d+)'), (LIGHT, rf"Stop at {X} kg"), (HOW, rf"Stop the light scoop at {X} kg"), (N + "anchor_a/LIGHT_SET.md", rf"Its stop is {X} kg, not"), (ONE, rf"So its stop is now {X} kg")]),
    ("Stop: one scoop", (7,), "kg", [(P1, r'"stop_at_kg": (\d+)'), (T2, rf"never over {X} kg\.\*\*"), (T2P, rf"The scoop: same limit as the dart, never over {X} kg"), (KIT, rf"same limit as the dart, and never over {X} kg"), (WORDS, rf"same limit as the dart, and never over {X} kg"), (ONEP, rf"Stop at {X} kg"), (HOW, rf"the one scoop at {X} kg"), (SAND, rf"\*\*Stop at {X} kg\.\*\*"), (SAND, rf"\*\*{X} kg\*\* for the scoop"), (SANDP, rf"Stop at {X} kg\. Lay"), (LONGP, rf"{X} kg \(scoop\)"), (ONE, rf"So the stop is now {X} kg"), (N + "which_ground/sand_short.py", r'"scoop stop": (\d+)')]),
    ("Stop: carts on sand", (15,), "kg", [(SAND, rf"while it still moves\. Stop at {X} kg"), (SAND, rf"stop at \*\*{X} kg\*\* for the cart"), (LONGP, rf"{X} kg \(cart of 5")]),
    ("Stop: big garden pieces", (15,), "kg", [(FORM, rf"thick stick stop {X} kg"), (MORN, rf"\*\*Stop at {X} kg,\*\*"), (N + "anchor_tests/results/core.js", r'"thick stick": (\d+), "long screw"')]),
    ("Stop: thin stick and dart's drill, both", (5,), "kg", [(GT, rf"Stop thin stick and drill both at {X} kg"), (GP, rf"Stop thin stick and drill both at {X} kg"), (MORN, rf"Then stop \*\*both\*\* at {X} kg"), (N + "anchor_tests/results/core.js", r'"thin stick": (\d+)'), (N + "anchor_tests/garden_analyse.py", r'"thin stick"\): ([\d.]+)')]),
    ("Stop: dart's drill without its nail", (1.5,), "kg", [(GT, rf"Without a nail stop at {X} kg"), (FORM, rf"only with the nail inside, {X} kg without")]),
    ("Stop: two fork screws, plain plastic / with steel rods", (1.5, 4), "kg", [(GT, rf"\*\*Stop at {X} kg\*\*, the plastic[\s\S]*?Then you may pull to {X} kg"), (N + "anchor_b/ANCHOR_B.md", rf"\*\*Stop at {X} kg, plastic breaks[\s\S]*?steel rod inside each screw: {X} kg")]),
    ("Stop: screws set before the crossing, short / long point", (5, 3), "kg", [(SET, rf"Pull with {X} kg at most, with the long point {X} kg"), (N + "set_before/TEST_SHEET.pdf", rf"Pull with {X} kg at most, with the long point {X} kg"), (N + "set_before/KIT.md", rf"at the {X} kg stop")]),
    ("Stop: wooden stick", (15,), "kg", [(T9, rf"Never over {X} kg"), (T9, rf"It still holds at {X} kg"), (WEEK, rf"It still holds at {X} kg")]),
    ("Most push on a drill in the hand", (1,), "kg", [(BT, rf"Never push harder than {X} kg"), (BP, rf"Never push harder than {X} kg"), (TODAY, rf"Never push harder than {X} kg"), (TODAYP, rf"Never push harder than {X} kg"), (DE, rf"Never push harder than {X} kg")]),

    ("Drill test, yes: past", (2,), "cm", [(BT, rf"past \*\*{X} cm\*\* and still going"), (BP, rf"past {X} cm and still going"), (TODAY, rf"Past {X} cm and still going"), (TODAYP, rf"Past {X} cm and still going"), (DE, rf"past {X} cm and still going"), (T1, rf"past {X} cm and still going"), (T1P, rf"past {X} cm and still going"), (WORDS, rf"past {X} cm and still going"), ("testkit/schema.json", rf"past {X} cm and still going"), (YES, rf"past {X} cm and still going"), (D + "THREE_DOORS.pdf", rf"past {X} cm and still going"), ("docs/build/TEST_PLAN.md", rf"past {X} cm and still going"), ("kedge/pack_v38/KEDGE_round10_run_sheet.pdf", rf"past {X} cm and still going")]),
    ("Drill test, no: still under", (1,), "cm", [(BT, rf"still under \*\*{X} cm\*\* after"), (DE, rf"under {X} cm after"), (NO, rf"stayed under {X} cm after"), (D + "THREE_DOORS.pdf", rf"under {X} cm after")]),
    ("Drill test, turns by hand at most", (40,), "turns", [(BT, r"\*\*up to (\d+) turns\*\*"), (TODAY, r"up to (\d+) turns"), (TODAYP, r"up to (\d+) turns"), (DE, r"up to (\d+) turns"), (NO, r"after (\d+) turns"), (D + "THREE_DOORS.pdf", r"after (\d+) turns")]),
    ("The same with the motor", (40,), "seconds", [(T1, r"within (\d+) seconds"), (T1P, r"within (\d+) seconds"), (WORDS, r"within (\d+) seconds"), (WORDS, r'late: (\d+), lateText: "\d+ seconds are over\. Not past'), ("testkit/tools/enter_app.js", r"means within (\d+) seconds"), ("docs/build/TEST_PLAN.md", r"still going within (\d+) s"), ("kedge/pack_v38/KEDGE_round10_run_sheet.pdf", r"Good: within (\d+) s")]),
    ("First push on one drill by hand, more than the dart has at the start", (150,), "g", [(BT, rf"\*\*What it means\.\*\* {X} g is more than the dart has"), (TODAY, rf"Push a little \({X} g"), (DE, rf"Start with {X} g"), (YES, rf"at \*\*{X} g on ordinary ground\*\*")]),
    ("Black dart past 2 cm: moist garden soil, lawns, all the way in (one sentence, the same words)", (10, 30, 4, 11, 0, 1), "of 100", [(f, r"In settled, moist garden soil the black dart gets past 2 cm in roughly (\d+) to (\d+) of 100 places by three sums, in lawns in (\d+) to (\d+), in dry ground hardly ever, and all the way in in (\d+) or (\d+)\. Nothing is tested\.") for f in ("README.md", "testkit/README.md", "docs/learn/AGAINST.md", "docs/learn/KNOW_YOUR_MACHINE.md", "docs/next_version/soil_hardness/HARDNESS.md", "docs/report/WHAT_THE_TESTS_MUST_ANSWER.md", "docs/report/WHAT_IS_IT_FOR.md", "docs/report/predictions/WHICH_SUM_WINS.md", "docs/next_version/drill_bite/LEG_OUT_PROGRAM.md")]),
    ("Garden: when the answer comes, and how many rounds must be whole (one sentence, the same words)", (12, 8), "rounds", [(f, r"The answer comes after (\d+) rounds, not earlier\. At least (\d+) of them whole\.") for f in (N + "test_days/GARDEN_DAY.md", N + "anchor_tests/GARDEN_PULL_TEST.md", N + "anchor_tests/evening_chart.py", N + "anchor_tests/make_guide.py", N + "anchor_tests/results/HOW_TO.md", N + "anchor_tests/first_numbers/from_phone.py", "docs/report/after_the_drill_test/LESS.md", "docs/report/paper/garden_pulls/README.md", "docs/build/answers/rows.py", "docs/build/fix_it/tree_c.py", "docs/build/today_page/facts.py")] + [(N + "anchor_tests/garden_analyse.py", r"PLANNED = (\d+) [^\n]*\nNEED = (\d+) "), (N + "anchor_tests/results/core.js", r"PLANNED = (\d+), NEED = (\d+),"), ("docs/report/paper/garden_pulls/eight_whole.py", r"before all (\d+) planned rounds are pulled(?:.|\n)*?NEED, RATIOS, SCATTER, WAYS = (\d+),")]),
    ("The first two sums alone, settled moist garden soil", (9, 21), "of 100", [(N + "drill_bite/WHAT_MAKES_A_YES.md", r"\*\*As it is, leg out\*\* \| \*\*(\d+) / (\d+)\*\*"), (N + "drill_bite/LEG_OUT_PROGRAM.md", r"moist garden soil \| 2 and 8 / 0 and 1 \| \*\*(\d+) and (\d+)"), ("docs/report/how_we_worked/HOW_WE_WORKED.md", r"disagree: (\d+) and (\d+) of 100 settled, moist")]),
    ("Black dart past 2 cm in a freshly dug bed", (31, 71), "of 100", [(f, r"[Ff]reshly dug beds(?: it is|:) (\d+) to (\d+) of 100") for f in ("README.md", "testkit/README.md", "docs/learn/AGAINST.md", N + "soil_hardness/HARDNESS.md")]),
    ("The same in damp sand", (86, 100), "of 100", [(f, r"in damp sands (\d+) to (\d+), by two sums") for f in ("README.md", "testkit/README.md", "docs/learn/AGAINST.md")]),
    ("Flat line of the drill test", (20,), "degrees", [(BT, rf"about {X} degrees to the ground"), (T1, rf"at {X} degrees with 150 g"), (WORDS, r'lean_deg: "(20)"')]),
    ("Time of the drill test by hand", (20,), "minutes", [(BT, r"About (\d+) minutes"), (TODAY, r"in the garden, (\d+) minutes"), (START, r"the (\d+) minute drill test"), ("docs/safety/FOR_A_PARENT.md", r"The first test, (\d+) minutes by hand"), (KIT, r"A test of (\d+) minutes by hand"), ("README.md", r"A test of (\d+) minutes by hand"), ("site/index.html", r"A (twenty) minute test by hand"), (REP, r"into the garden by hand, (\d+) minutes"), ("docs/learn/KNOW_YOUR_MACHINE.md", r"a (twenty) minute test by hand")]),
    ("Pull on the rope while the dart drills", (200, 300), "g", [(T1, r"keep it at (\d+) to (\d+) g"), (DP, r"about (\d+) to (\d+) g on the luggage scale"), (START, r"gentle pull on the rope \((\d+) to (\d+) g\)"), ("docs/build/TEST_PLAN.md", r"by hand (\d+) to (\d+) g on the rope"), (WORDS, r"gentle pull of (\d+) to (\d+) g")]),

    ("Way of the first number", (5,), "cm", [(GT, rf"the highest one in the first {X} cm"), (T2, rf"flag is at {X} cm"), (KIT, rf"before the anchor had moved {X} cm"), (LIGHT, rf"the highest in the first {X} cm"), (SAND, rf"the highest in the first {X} cm"), (MORN, rf"highest one in the first {X} cm")]),
    ("Ploughs and scoops: way to dig in, end of the pull", (60, 120), "cm", [(GT, r"the highest one between (\d+) and (\d+) cm"), (LIGHT, r"the highest between (\d+) and (\d+) cm"), (ONE, r"highest pull between (\d+) and (\d+) cm"), (ONEP, r"highest (\d+) to (\d+) cm"), (SAND, r"[Hh]ighest between (\d+) and (\d+) cm"), (SANDP, r"highest kg between (\d+) and (\d+) cm"), (HOW, r"the first 5 cm, and (\d+) to (\d+) cm")]),
    ("Dart against plough: end of the pull", (120,), "cm", [(T2, r"Stop at (\d+) cm"), (T2P, r"Stop at (\d+) cm"), (KIT, r"until it had moved (\d+) cm"), (WORDS, r"Go on to (\d+) cm"), (REP, r"when it may move up to (\d+) cm")]),
    ("Speed: ploughs, scoops, carts, dart once it moves", (1,), "cm a second", [(GT, r"For the ploughs (one) centimetre every tick"), (LIGHT, r"Pull (one) centimetre every second"), (ONEP, r"(one) centimetre every second"), (SAND, rf"{X} cm a second"), (SANDP, rf"{X} cm a second"), (T2, rf"{X} cm a second"), (T2P, rf"{X} cm a second"), (WORDS, rf"{X} cm a second")]),
    ("Speed: sticks and screws, 1 cm every", (2,), "seconds", [(GT, r"one centimetre every (two) ticks"), (MORN, rf"1 cm every {X} seconds")]),
    ("Dart and wooden stick: more pull each second", (0.5,), "kg", [(T2, r"(half a) kilo more each second"), (T9, r"(half a) kilo more each second"), (DP, rf"climbs about 5 N \({X} kg\) a second")]),
    ("Rope of the dart: hook high, scale away, stake behind it", (40, 4, 2), "cm, m, m", [(T2, rf"hook at the {X} cm mark, {X} m from the anchor\. Cord from the scale round the stake, {X} m behind the scale"), (WORDS, rf"hook {X} cm high and {X} m from the anchor\. The stake {X} m behind the scale")]),
    ("The same in the older pull sheet: stake behind the scale, scale away, scale high", (2, 4, 40), "m, m, cm", [(DP, rf"stake {X} m behind the scale, the scale {X} m from the dart[\s\S]*?Hold the scale about {X} cm above")]),
    ("Sand, dry and loose, deep at least", (18,), "cm", [(KIT, r"at least (\d+) cm deep, in a free lane"), (LIGHT, r"at least (\d+) cm deep"), (ONEP, r"sand at least (\d+) cm deep"), (SAND, r"at least (\d+) cm deep")]),
    ("From one pull to the next: garden and sand pieces", (40,), "cm", [(GT, r"(\d+) cm from any hole"), (MORN, r"(\d+) cm from every old hole"), (SAND, r"(\d+) cm from the last one"), (LIGHT, r"(\d+) cm away")]),
    ("Stop: cart with wheels turned by a helper", (6,), "kg", [(SAND, rf"\*\*Stop at {X} kg,\*\* because the helper is near"), (N + "anchor_tests/results/app.js", r'"cart turned": (\d+)'), (HOW, r"you stop at (\d+) kg because the helper is near")]),
    ("From one pull to the next: dropped pieces, 8.5 cm deep", (40,), "cm", [(N + "drop_test/DROP_TEST.md", r"New spot every time, (\d+) cm away"), (N + "drop_test/DROP_TEST.pdf", r"New spot every time, (\d+) cm away")]),
    ("From one pull to the next: screws set before, 10 cm deep", (50,), "cm", [(SET, r"new spot each time, (\d+) cm apart"), (N + "set_before/TEST_SHEET.pdf", r"new spot each time, (\d+) cm apart"), (N + "set_before/machine/FIRST_HOUR.md", r"in one straight row,[^.]{0,30}? (\d+) cm a"), (WORDS, r"New spot, (\d+) cm away\.")]),
    ("From one pull to the next: dart and wooden stick", (0.5,), "m", [(T2, r"(half a) metre from every old track"), (T9, r"(half a) metre away from any hole"), (WEEK, r"(half a) metre from the last hole"), (DP, r"(half a) metre apart")]),
    ("Scale check: 2 litres of water show", (2.0,), "kg", [(GT, rf"it should show about {X} kg"), (MORN, rf"it should show about {X} kg"), (SAND, rf"2 litres of water on the scale: about {X} kg"), (LIGHT, rf"it should show about {X} kg")]),

    ("Garden, day one: rounds, pulls", (6, 18), "", [(GT, r"rounds 1 to (\d+) on day one"), (GD, r"rounds 1 to (\d+), (\d+) pulls"), (YES, r"rounds 1 to (\d+): (\d+) pulls"), (HALF, r"rounds 1 to (\d+): (\d+) pulls"), (NO, r"rounds 1 to (\d+): (\d+) pulls"), (MORN, r"rounds 1 to (\d+), then 7 to 15")]),
    ("Garden, day two: rounds, pulls", (7, 12, 18), "", [(GT, r"rounds 1 to 6 on day one, (\d+) to (\d+) on day two"), (GD, r"rounds (7) to (\d+), (\d+) pulls"), (YES, r"rounds (7) to (\d+): (\d+) pulls"), (HALF, r"rounds (7) to (\d+): (\d+) pulls"), (NO, r"rounds (7) to (\d+): (\d+) pulls")]),
    ("Garden, both mornings: rounds, pulls of the three pieces", (12, 36), "", [(GT, r"[Rr]ounds 1 to (\d+): thick stick, long screw, middle stick\.\*\* (\d+) pulls")]),
    ("The same in the paper's page: pulls level, straight up", (24, 6), "", [(MORN, r"\*\*(\d+) pulls level, (\d+) straight up")]),
    ("Afternoon, short: rounds, pulls", (16, 20, 20), "", [(GT, r"Rounds (\d+) to (\d+), (\d+) pulls"), (YES, r"rounds (\d\d) to (\d+): (\d+) pulls"), (HALF, r"rounds (\d\d) to (\d+): (\d+) pulls"), (NO, r"rounds (\d\d) to (\d+): (\d+) pulls")]),
    ("Stop: steel tent peg or big nail from the house", (6,), "kg", [(GT, r"\*\*stop at (\d+) kg\*\*, more can bend it"), (FORM, r"tent peg \(stop at (\d+) kg\)"), (N + "anchor_tests/results/core.js", r'"tent peg": (\d+)')]),
    ("Stop: thick stick in a screw hole", (15,), "kg", [(FORM, r"in a screw hole \((\d+) kg\)"), (N + "anchor_tests/results/core.js", r'"stick in screw hole": (\d+)')]),
    ("Morning with the two pulls in a screw hole, and short afternoon together", (58,), "pulls", [(NO, r"the garden pull test, (\d+) pulls"), (NO, r"the (\d+) pulls carry the story"), (D + "THREE_DOORS.pdf", r"up to (\d+) pulls")]),
    ("Pulls with the dart and with the plough in each soil", (10,), "", [(T2, r"\*\*Main row:\*\* (\d+) pulls"), (DP, r"Repeat (\d+) times in new spots"), (WORDS, r"(\d+) pulls with each in every soil"), (REP, r"up to 120 cm \| (\d+) \|")]),
    ("Sand test, short, morning 1: rounds, pulls", (6, 8), "", [(SAND, r"Page one: (\d+) pulls"), (N + "test_days/SAND_DAY_PLAN.md", r"(\d+) rounds, and locked as first and last pull, \*\*(\d+) pulls")]),

    ("Garden plate at 15 % inside: hours, weight", (4.0, 132), "h, g", [(GT, rf"that is \*\*{X} hours and {X} g\*\*\. The stop"), (GP, rf"that is {X} hours and {X} g\. The stop"), (MORN, rf"{X} hours, {X} g\. You need only")]),
    ("Plate of the one scoop: hours, weight", (4.4, 118), "h, g", [(ONEP, rf"middle_scoop_sharp_PLA\.3mf, {X} hours, {X} g"), (SAND, rf"middle_scoop_sharp_PLA\.3mf`, {X} hours, \*\*{X} g"), (ONE, rf"scoop_edge/EDGE\.md\), {X} hours, {X} g"), (HALF, rf"middle_scoop_sharp_PLA\.3mf` \(folder scoop_edge\), {X} h, {X} g"), (NO, rf"middle_scoop_sharp_PLA\.3mf` \(folder scoop_edge\), {X} h, {X} g")]),
    ("Small scoop for the drops: weight", (27,), "g", [(ONEP, rf"hours, {X} g, 13 cm high"), (ONE, rf"quick 1\.35 hours, {X} g"), (SAND, rf"`quick_scoop` \({X} g\)")]),
    ("Plate of the light scoop: hours, weight", (1.7, 59), "h, g", [(LIGHT, rf"about {X} hours, {X} g")]),
    ("Garden plate full, 100 %: hours, weight", (5.7, 205), "h, g", [(GT, rf"it should say about \*\*{X} hours and {X} g\*\*"), (GP, rf"it should say about {X} hours and {X} g")]),
    ("Plate with four drill ends: hours, weight", (1.9, 58), "h, g", [(HALF, rf"1_with_knob_PLA\.3mf`, {X} h, {X} g"), (N + "drill_bite/plate/DRILL_ENDS_TEST.md", rf"About \*\*{X} hours, {X} g\*\*")]),

    ("Expected: light scoop in dry sand, best, lowest, highest", (3.4, 0.6, 5), "kg", [(PS, r'"from_60_to_120cm": \{\s*"dry sand": \[\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)'), (LIGHT, rf"dry sand {X} \({X} to {X}")]),
    ("Expected: one scoop in dry sand, best, lowest, highest until the stop", (5.5, 3, 7), "kg", [(KIT, rf"one scoop {X} kg \({X} to {X}, where it has to stop"), (P1, r'"from_60_to_120cm": \{\s*"dry sand": \[\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)'), (SAND, rf"Scoop, 60 to 120 cm \| \*\*{X} \({X} to {X}\)"), (LONGP, rf"Scoop, loose, 60 to 120 cm {X} \({X} to {X}\)"), (ONEP, rf"{X} kg \({X} to 7, at {X} you stop\)")]),
    ("Expected: dart in dry sand", (0.6, 0.3, 1.4), "kg", [(T2, rf"dry sand {X} kg \({X} to {X}\)"), (KIT, rf"Our sums give it {X} kg \({X} to {X}\)")]),
    ("Expected: dart in settled soil", (38, 20, 60), "N", [(KIT, rf"settled moist soil \| {X} N, likely {X} to {X} N"), ("testkit/analyse.py", r"pull_n=dict\(loam_settled=\(([\d.]+), ([\d.]+), ([\d.]+)\)")]),
    ("Measured by others: the 2025 plough, average, lowest, highest", (75, 58, 90), "N", [("README.md", rf"{X} N on average \(five level pulls, {X} to {X} N"), (ONE, rf"Rival, measured: {X} N \({X} to {X}\)"), (REP, rf"{X} N on average, {X} to {X} N")]),
    ("One scoop is dead: under, on average in dry sand", (4.3,), "kg", [(ONEP, rf"Under {X} kg on average"), (ONE, rf"averages under {X} kg in dry sand")]),
    ("One scoop is dead: nose down in so many of 10 drops or fewer", (5,), "", [(ONEP, r"(\d+) or fewer: dead"), (ONE, r"nose is down in (\d+) or fewer of 10")]),
    # the numbers the long report, the short report, the dart paper and WHAT_WOULD_CHANGE_THE_ANSWER share
    ("Dart hold at the depth the drills reach by themselves, settled soil, two sums", (2, 10), "N", [(REP, r"the middle hold in settled soil is only (\d+) or (\d+) N"), (REP, r"middle hold is only (\d+) and (\d+) N"), (SHORT, r"at the depth they reach by themselves, it is only (\d+) or (\d+) N"), (DARTPAPER, r"middle hold is only (\d+) or (\d+)\\,N")]),
    ("Dart hold with the drills all the way in: settled soil, dry sand (calculated)", (38, 6), "N", [(REP, r"\*\*(\d+) N and (\d+) N\*\*"), (SHORT, r"about (\d+) N in settled garden soil, and only about (\d+) N"), (DARTPAPER, r"about (\d+)\\,N in settled garden soil \(20 to 60\) and about (\d+)\\,N in dry sand")]),
    ("Imagined places, 3 kg rover: no machine, scoop, small screw", (58, 32, 10), "of 100", [(REP, r"In (\d+) of 100 imagined places no machine of ours is worth building, in (\d+) it is a scoop that a person lays out by hand before the crossing, and in (\d+) a small screw"), (SHORT, r"In (\d+) of 100 imagined places no machine of ours is worth building, in (\d+) it is the scoop, in (\d+) the screw"), (CHANGE, r"tries 100 imagined places: (\d+) end with none, (\d+) with a scoop laid out by hand, (\d+) with a small screw")]),
    ("What turns the answer: turned cart under", (2.5,), "kg", [(CHANGE, r"\*\*under ([\d.]+) kg\*\* \(our guess"), (CHANGED, r"turned cart needs less than: ([\d.]+) kg")]),
    ("What turns the answer: scoop holds at least", (4.4,), "kg", [(CHANGE, r"holds ([\d.]+) kg or more\*\*"), (CHANGED, r"scoop holds at least: ([\d.]+) kg")]),
    ("One number alone, no machine: cart good / not good", (39, 100), "of 100", [(CHANGE, r"cart under 2\.5 kg / 2\.5 kg or more \| (\d+) / (\d+)")]),
    ("One number alone, no machine: scoop good / not good", (32, 90), "of 100", [(CHANGE, r"scoop 4\.4 kg or more / under \| (\d+) / (\d+)")]),
    ("One number alone, no machine: screw passes / fails", (32, 63), "of 100", [(CHANGE, r"screw passes / fails \| (\d+) / (\d+)")]),
]

# sentences of older rules that must not come back: pattern, why
OLD = [
    (r"strong (?:black )?dart[^.|]{0,40}\b8 kg|\b8 kg[^.|]{0,20}strong (?:black )?(?:dart|one)\b", "the strong dart stops at 4 kg with its drills in the ground"),
    (r"within (?:about )?5 (?:s|seconds)\b[^.]{0,40}(?:pulls|150 g)|pulls itself in[^.]{0,20}within (?:about )?5 s", "a drill counts as yes past 2 cm within 40 turns or 40 seconds"),
    (r"120 cm in a minute", "1 cm a second"),
    (r"[Aa] ten minute test by hand", "the drill test takes about 20 minutes"),
    (r"(?:light|one) scoop[^.|]{0,40}(?:at|over) (?:8|10) kg", "light scoop 5 kg, one scoop 7 kg"),
    (r"garden[^.|]{0,40}\b50 (?:pulls|times)", "36 pulls in the morning and 2 in a screw hole, 20 or 40 in the afternoon"),
    (r"eight (?:printed )?pieces", "nine pieces, the middle stick came later"),
    (r"\b(?:44 (?:pulls|times)|3\.7 hours)\b", "58 pulls, 4.0 hours"),
    (r"its file is being repaired", "page 4 of the garden test is ready"),
]
PAPERS = sorted({f for *_, places in FACTS for f, _ in places if f.endswith((".md", ".pdf", ".js"))} | {"testkit/enter.html", K + "ALL_SHEETS.pdf", "docs/build/START_HERE.pdf", "docs/build/GrappStar_Build_Guide.md", "docs/report/GrappStar_Report.pdf", "docs/learn/AGAINST.md"})
WORD = {"half a": 0.5, "one": 1, "two": 2, "five": 5, "ten": 10, "twenty": 20}

# what is not the same on purpose, or still has to be decided: thing, who says what, the answer proposed and why
OPEN = [
    ("Second number of a plough: 0 to 120 cm or 60 to 120 cm?", "T2: the highest of the whole way. Garden test, scoops, sand test: the highest after 60 cm", "**Leave both, never mix them.** T2 compares with the dart, which holds at once. The others compare with the 2025 plough, which was measured after 60 cm. For a plough the first is never lower than the second"),
    ("Flat plough: stop at 15 or 3 kg?", "garden test 15 kg, sand test 3 kg", "**15 kg for the garden plate, 3 kg for the sand plate.** Same shape, but the sand plate is printed with 3 walls and 10 % inside. Do not take that one to the garden. Expected in sand: under 1 kg, so 3 kg is never reached"),
    ("Speed: 1 cm every 2 seconds or half a kilo each second?", "garden pieces: by way. Dart and wooden stick: by force", "**Leave it.** The garden pieces sit on a marked board, the dart is pulled round a stake. Within one test all pieces are pulled the same way, and only those are compared"),
    ("How many pulls?", "dart and plough 10, stick and screw 12, afternoon pieces 10 or 5, sand 5, screws set before 10, weekend stick 3", "**Leave it.** Fixed before each test for its own question. Under 5 no paper gives a verdict, except the weekend stick, which shows only a difference of 4 times"),
    ("Weight of the dart in the drop test", "drop test 255 g, newest dart 253 g", "**Leave 255 g.** 1 % is less than the ruler can see"),
]
ORDER = [
    ("One free hour", "1. the drill test by hand, 20 minutes (`BITE_TEST.pdf`). 2. the rod on the same spot, 30 minutes (`NAIL_TEST.pdf`): it says why. 3. start the garden plate and the soil jar, 10 minutes"),
    ("One free afternoon", "1. the drill test, if it is not done. 2. garden test, rounds 1 to 6: thick stick, long screw, middle stick, 18 pulls. Rounds 7 to 12 on the next free afternoon. In summer do it in the early morning instead"),
    ("One free day", "1. drill test and rod in both grounds. 2. garden test, rounds 1 to 6, early in the morning. Rounds 7 to 12 the next day, 16 to 25 later: tired arms spoil them. 3. only with dry sand in reach: the short sand test, 18 pulls, about 3.5 hours, so on its own day. Without sand: plate and ploughs in a bed dug that day"),
]


@functools.lru_cache(None)
def text(f):
    p = os.path.join(ROOT, f)
    if f.endswith(".pdf"):
        import pypdf
        t = " ".join(q.extract_text() for q in pypdf.PdfReader(p).pages).replace("\u00a0", " ")
        return re.sub(r"\s+", " ", t)
    t = open(p, encoding="utf-8").read()
    return t if f.endswith((".json", ".js", ".py")) else re.sub(r"[ \t]*\n[ \t]*", " ", t)


@functools.lru_cache(None)
def left_out(f):
    """A small checkout (the check on GitHub) has only some folders. True: git knows this paper, it is only not here. A paper that was thrown away or renamed is not left out."""
    return not os.path.exists(os.path.join(ROOT, f)) and subprocess.run(["git", "-C", ROOT, "ls-files", "-t", "--error-unmatch", f], capture_output=True, text=True).stdout.startswith("S")


def number(s):
    s = s.strip().lower()
    return float(WORD[s]) if s in WORD else float(s.rstrip("."))


def read(f, pattern):
    """every set of numbers that the pattern finds in the paper"""
    return [tuple(number(g) for g in m.groups() if g is not None) for m in re.finditer(pattern, text(f)) if any(m.groups())]


def problems(facts=FACTS):
    out = []
    for name, value, unit, places in facts:
        want = tuple(float(v) for v in value)
        for f, p in places:
            if left_out(f):
                continue
            if not os.path.exists(os.path.join(ROOT, f)):
                out.append(f"{name}: {f} is gone")
                continue
            got = read(f, p)
            if not got:
                out.append(f"{name}: {f} does not say it any more (looked for: {p})")
            for g in got:
                if not (g == want or len(g) < len(want) and set(g) <= set(want)):
                    out.append(f"{name}: should be {show(value, unit)}, but {f} says {' / '.join(f'{x:g}' for x in g)}")
    return out


def show(value, unit):
    return " / ".join(f"{v:g}" for v in value) + (f" {unit}" if unit else "")


def table():
    o = ["# The numbers of all soil and sand tests, in one list", "", "Made by `docs/build/test_same_numbers.py` from its list. **Change nothing here by hand.** The test reads every number out of the papers named here and stops when one disagrees. All numbers are limits, plans or calculated. Nobody has pulled anything yet.", "",
         "## Which test first?", ""] + [f"- **{a}:** {b}." for a, b in ORDER] + ["", "## The same everywhere", "", "| What | Number | Papers that say it |", "|---|---|---|"]
    for name, value, unit, places in FACTS:
        o.append(f"| {name} | **{show(value, unit)}** | {', '.join(dict.fromkeys(os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f) if os.path.basename(f) in ('README.md', 'TEST_SHEET.pdf', 'TEST_SHEET.md') and os.path.dirname(f) else os.path.basename(f) for f, _ in places))} |")
    o += ["", "## Different on purpose, or still to be decided", "", "| Question | Who says what | Proposed answer, and why |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in OPEN]
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------------------------------------------------------- the tests
def test_all_papers_say_the_same():
    p = problems()
    assert not p, "\n" + "\n".join(p)


def test_no_old_rule_is_left():
    bad = [f"{f}: '{m.group(0)}' ({why})" for f in PAPERS if not left_out(f) for p, why in OLD for m in [re.search(p, text(f))] if m]
    assert not bad, "\n" + "\n".join(bad)


def test_the_student_holds_the_same_sheets():
    """the copies in docs/student: the pages with a limit on them"""
    d = os.path.join(ROOT, S)
    want = {"Small_tests_card_read_before_you_pull.pdf": r"5 kg, drill without a nail 1\.5 kg", "Does_one_drill_bite.pdf": r"past 2 cm and still going", "Pull_the_dart_out.pdf": r"The scoop: same limit as the dart, never over 7 kg", "One_drill_in_the_soil.pdf": r"within 40 seconds", "Sand_test_two_mornings.pdf": r"Stop at 7 kg", "Sand_days_step_by_step.pdf": r"scoop at 7 kg"}
    have = [os.path.relpath(os.path.join(a, q), ROOT) for a, _, c in os.walk(d) for q in c if q.endswith(".pdf")]
    for w, p in want.items():
        f = [q for q in have if q.endswith(w)]
        assert f, w
        for q in f:
            assert re.search(p, text(q)), (q, p, "run docs/build/make_student_set.py")


def test_the_check_itself_can_see_a_wrong_number(monkeypatch):
    """one paper is changed in memory: the test has to find it"""
    real = text
    for f, a, b in ((SAND, "**Stop at 7 kg.**", "**Stop at 8 kg.**"), (T1, "within 40 seconds", "within 5 seconds"), (YES, "rounds 1 to 6: 18 pulls", "rounds 1 to 6: 30 pulls")):
        assert a in real(f)
        monkeypatch.setitem(globals(), "text", lambda q, f=f, a=a, b=b: real(q).replace(a, b) if q == f else real(q))
        assert any(f in p for p in problems()), f
    monkeypatch.setitem(globals(), "text", lambda q: real(q).replace("**Its limit is 4 kg.**", "") if q == T2 else real(q))
    assert any("does not say it any more" in p for p in problems())


def test_the_list_is_up_to_date():
    assert open(os.path.join(HERE, "TEST_NUMBERS.md"), encoding="utf-8").read() == table(), "run python3 docs/build/test_same_numbers.py"


if __name__ == "__main__":
    p = problems()
    print("\n".join(p) or f"{len(FACTS)} numbers in {sum(len(q[3]) for q in FACTS)} places: all the same")
    open(os.path.join(HERE, "TEST_NUMBERS.md"), "w", encoding="utf-8").write(table())
    sys.exit(bool(p))
