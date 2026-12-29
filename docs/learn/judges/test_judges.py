"""Checks the words and numbers of judges.html. Run: kedge/.venv/bin/python -m pytest -q docs/learn/judges/test_judges.py

When a number of the project changes: change it in the table here, run this, and it names every place on the page that is now wrong.
"""
import json
import pathlib
import re

import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAGE = (HERE / "judges.html").read_text(encoding="utf-8")
BANK = json.loads(re.search(r'<script type="application/json" id="bank">(.*?)</script>', PAGE, re.S)[1])
Q = {q["id"]: q for q in BANK["q"]}

# The project's common numbers of 24 December 2026: number, kind, words of which one must stand in the same fact.
# Kinds: c calculated, m measured (by others), g guess, z goal, p put in by hand, d set in the program, "" plain fact.
COMMON = [
    ("38 N", "c", ["settled, moist garden soil"]), ("20 to 60 N", "c", ["settled, moist garden soil"]),
    ("6 N", "c", ["dry sand"]), ("3 to 14 N", "c", ["dry sand"]),
    ("75 N", "m", ["dry beach sand"]), ("60 cm", "", ["dragged"]), ("2025", "", ["university", "the rover of 2025"]),
    ("25 N", "p", ["typed into the simulation for each drill"]), ("49 N", "p", ["came back out", "stood in the papers", "was put in"]),
    ("40 N", "d", ["limit in the winch program"]), ("50 N", "d", ["program allows", "never over 50 N"]),
    ("6 kg", "c", ["without battery and dart"]), ("3.9 kg", "c", ["printed parts alone"]), ("1.3 kg", "g", ["motor"]), ("258 g", "c", ["the black dart"]),
    ("5 to 6 kg", "c", ["30 degree slope with freely rolling wheels, launcher included"]), ("30 degree", "c", ["freely rolling wheels"]),
    ("4.8 m", "c", ["three springs", "throw"]), ("1.7 m", "c", ["one spring"]), ("3.5 m", "c", ["Two springs"]), ("5.8 m", "c", ["Before"]),
    ("14.8 J", "c", ["three springs"]), ("18.1 J", "c", ["old sum"]), ("6.7 J", "c", ["flying dart with three springs"]),
    ("38.4 N", "", ["maker's limit"]), ("302 mm", "", ["maker's limit"]),
    ("55 cm", "c", ["above the ground"]), ("27 N", "c", ["rear wheels of a 5 kg rover with 30 cm between the axles"]), ("5 kg", "c", ["rear wheels"]), ("30 cm", "c", ["between the axles"]),
    ("20 x 10 m", "", ["free zone"]), ("9 m", "", ["line on the drum"]), ("A$956", "", ["parts"]), ("A$2,420", "g", ["work and failed prints"]), 
    ("24 December 2026", "", ["nothing"]),
]
# Numbers that are not in the common list. The last entry is how the public file of the project writes them.
GUIDE, SAFE, PRACTICE = "docs/learn/KNOW_YOUR_MACHINE.md", "docs/safety/HAZARD_ANALYSIS.md", "docs/learn/practice/content.js"
REPORT, LIST, LESS, AGAIN = "docs/report/GrappStar_Report.md", "docs/NUMBERS.md", "docs/report/after_the_drill_test/LESS.md", "REPRODUCE.md"
WAY, GARDEN, SAND = "docs/next_version/which_way/README.md", "docs/next_version/anchor_tests/GARDEN_PULL_TEST.md", "docs/next_version/which_ground/SAND_DAY.md"
OTHER = [
    ("15 N", "d", ["test pull"], GUIDE, "15 N for 2 s"), ("2 seconds", "d", ["test pull"], GUIDE, "15 N for 2 s"),
    ("543 g", "m", ["university launcher"], GUIDE, "0.543 kg"), ("330 N", "c", ["50 kg rover"], GUIDE, "A 50 kg rover needs 330 N"), ("50 kg", "c", ["slope"], GUIDE, "A 50 kg rover needs 330 N"),
    ("22,000", "m", ["orders"], GUIDE, "about 22,000 orders"), ("10 minutes", "m", ["orders"], GUIDE, "talked for 10 minutes"),
    ("10 minutes", "", ["brake test"], SAFE, "The 10 minute brake test"), ("2 minutes", "", ["nobody moves"], SAFE, "nobody moves for 2 minutes"),
    ("3 m", "", ["string on a plug"], SAFE, "3 m or longer"), ("3 m", "", ["to the side of the line"], SAFE, "stand 3 m to the SIDE of the rope"), ("3 m", "", ["behind the launcher"], SAFE, "3 m behind"),
    ("20 x 10 m", "", ["free zone"], SAFE, "The free zone is 20 m long and 10 m wide"), ("15 m", "", ["solid end"], SAFE, "15 m is enough only if a solid end"), ("2 m", "", ["solid end"], SAFE, "at least 2 m high"),
    ("40 teams", "", ["Australian rover contest for 2027"], PRACTICE, "40 teams are on the list of the Australian contest for 2027"), ("2027", "", ["Australian rover contest"], PRACTICE, "the Australian contest for 2027"),
    ("10 percent", "", ["price of help"], PRACTICE, "10 percent in Australia, 20 percent in Utah"), ("20 percent", "", ["In Utah"], PRACTICE, "10 percent in Australia, 20 percent in Utah"),
    ("A$50", "g", ["cheap tests"], PRACTICE, "cost under A$50"),
    ("2 or 10 N", "c", ["really stop"], LIST, "2 or 10 N, by two sums"), ("2 cm", "c", ["dry ground hardly ever"], REPORT, "it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever"),
    ("149 to 202 N", "c", ["Without the program"], LIST, "pulls 149 to 202 N"), ("258 g", "c", ["the black dart"], "docs/build/DART_NUMBERS.md", "257.6 g is written as 258 g"),
    ("3.6 to 5.2 m", "c", ["brake on the drum"], REPORT, "the distance falls from 5.2 to 3.6 m"),
    ("0.8 kg", "c", ["lighter launcher", "at most"], REPORT, "at most 0.8 kg for a rover of up to 5 kg, the line 12 cm above the sand or lower"), ("5 kg", "c", ["up to 5 kg"], REPORT, "at most 0.8 kg for a rover of up to 5 kg"), ("12 cm", "c", ["above the sand"], REPORT, "the line 12 cm above the sand or lower"),
    ("58 of 100", "c", ["no machine is worth building"], LIST, "no machine 58, scoop laid by hand 32, screw 10"), ("3 kg", "c", ["rover of 3 kg"], LIST, "Of 100 imagined places, 3 kg rover"), ("32", "c", ["scoop that a person lays down"], LIST, "scoop laid by hand 32"), ("10", "c", ["a small screw"], LIST, "screw 10"),
    ("112 of 610", "c", ["nobody had ordered"], REPORT, "112 of 610 draws ended in a shot nobody had ordered. None in 2,440 after the repair"), ("2,440", "c", ["after the repair"], REPORT, "None in 2,440 after the repair"),
    ("20 minutes", "g", ["by hand"], REPORT, "| 20 minutes | if the drills are out"), ("150 g", "", ["push by hand", "push of your hand"], REPORT, "150 g is more than the dart has: at the start 26 g, or about 50 g with its leg out in front"), ("26 g", "c", ["The dart has"], REPORT, "at the start 26 g"), ("50 g", "c", ["leg out"], REPORT, "about 50 g with its leg out"),
    ("25", "", ["public reports"], REPORT, "we read 25 public reports of robots that got stuck"), ("3", "", ["loose soil"], REPORT, "only 3 in loose soil"), ("9", "", ["hard things"], REPORT, "9 were caught on hard things"),
    ("54 of 100", "c", ["older sum"], LIST, "54 of 100 | 9 to 13 of 100 with today's light scoop"), ("9 to 13", "c", ["thrown scoop"], LIST, "9 to 13 of 100 free it"),
    ("12 rounds", "", ["in the garden", "fixed before"], GARDEN, "Rounds 1 to 12"), ("36 pulls", "", ["in the garden"], REPORT, "12 rounds, 36 pulls"), ("8", "", ["in the garden, 36 pulls"], GARDEN, "At least 8 of them whole"), ("6 rounds", "", ["with the cart in sand"], SAND, "6 rounds of 1 = 6"), ("5", "", ["with the scoop"], SAND, "5 rounds of 2 = 10"),
    ("75", "", ["gave the saved numbers"], AGAIN, "75 calculations gave the saved numbers"), ("1", "", ["gave another"], AGAIN, "1 gave another number"), ("3", "", ["could not run"], AGAIN, "3 could not run"),
    ("1409 or 1410", "c", ["landings"], LIST, "1409 or 1410 of 1410 landings"), ("1410", "c", ["landings"], LIST, "1409 or 1410 of 1410 landings"), ("15 degrees", "c", ["smooth ground"], LIST, "up to 15 degrees"), ("12 degrees", "c", ["last digits"], AGAIN, "one landing on a 12 degree slope slides away on one computer and stands on another"),
    ("45 of 60", "c", ["bumps"], REPORT, "only 45 of 60 on bumps of 20 mm and 42 of 90 in furrows"), ("20 mm", "c", ["bumps"], REPORT, "on bumps of 20 mm"), ("42 of 90", "c", ["furrows"], REPORT, "42 of 90 in furrows"),
    ("3 of 100", "c", ["plain luck"], LESS, "Luck does that in 3 of 100 tests"), ("53 of 100", "c", ["half as much again"], LESS, "6 rounds show it in 53 of 100 tests, 12 in 90"), ("90", "c", ["Twelve rounds"], LESS, "12 in 90"), ("18 pulls", "", ["no winner"], LESS, "the list of all 18 pulls"),
    ("29 to 100", "c", ["Three good tries"], LESS, "| True may be, of 100 | 29 to 100 |"), ("100", "c", ["Three good tries"], LESS, "29 to 100"), ("25 of 100", "c", ["half the time"], LESS, "gets a YES in 25 of 100 cases. With the ten more in 10"), ("10", "c", ["ten more tries"], LESS, "With the ten more in 10"),
    ("0.43", "g", ["sunk to its axles"], REPORT, "The newer study uses 0.43"), ("0.3", "g", ["slowly turning wheels"], REPORT, "here we used 0.3 times the weight (our judgement, 0 to 0.8)"), ("0 to 0.8", "g", ["Judged"], REPORT, "our judgement, 0 to 0.8"), ("89 of 100", "c", ["as much as locked ones"], WAY, "rises to 89 or 98 if turned wheels need as much as blocked ones"), ("58", "c", ["Now: 58"], WAY, "No machine, 58"),
    ("5 kg", "", ["the cart"], REPORT, "A stuck cart of 5 kg in dry sand"),
]
TABLE = COMMON + [o[:3] for o in OTHER]
# Numbers inside questions and traps, where no kind is shown.
SPOKEN = {"38 newtons", "49 newtons", "75 newtons", "6 kilos", "5 metres", "27 to 60 kilos", "40 percent", "38"}
# Old numbers of docs/NUMBERS.md: a fact may name one only as a mistake of the past.
PAST = r"old|Before|earlier|typed|came back out|stood in the papers|had been put in|was put in"
UNIT = r"N m|N|kg|km|cm|mm|m|J|g|percent|degrees|degree|seconds|minutes|rounds|teams|pulls|times|newtons|kilos|metres|December 2026"
NUMBER = re.compile(rf"(?:A\$)?\d[\d.,]*(?: (?:to|x|or|of) \d[\d.,]*)?(?: (?:{UNIT})\b)?")


def numbers(text):
    return [n.rstrip(".,") for n in NUMBER.findall(text)]


def facts():
    for q in BANK["q"]:
        for n, t, k in q["f"]:
            yield q["id"], n, t, k
    for title, n, t, k in BANK["pitch"]:
        yield "pitch: " + title, n, t, k


def test_every_number_in_the_facts_is_in_the_table():
    wrong = []
    for where, n, t, k in facts():
        if n and numbers(n) != [n]:
            wrong.append(f"{where}: cannot read {n!r}")
        here = ([n] if n else []) + numbers(t)
        if len(set(here)) < len(here):
            wrong.append(f"{where}: the same number twice in one fact, {here}")
        for i, x in enumerate(here):
            rows = [r for r in TABLE if r[0] == x and any(w in t for w in r[2])]
            if where.startswith("pitch") and x in ("49", "6 N"):   # said in passing, with the word beside it
                assert "The 49 had been put in" in t or "6 N, calculated" in t
                continue
            if not rows:
                wrong.append(f"{where}: {x} beside {t!r} is not in the table")
            elif i == 0 and n and not any(r[1] == k for r in rows):
                wrong.append(f"{where}: {x} is marked {k!r}, the table says {rows[0][1]!r}")
    assert not wrong, "\n".join(wrong)


def test_calculated_numbers_say_so():
    """A small number in the text of a fact may be calculated while the big one is measured: then the text must say it."""
    hidden = [(w, x) for w, n, t, k in facts() for x in numbers(t) if k not in ("c", "g", "z", "p") and any(r[0] == x and r[1] == "c" and any(v in t for v in r[2]) for r in TABLE) and "calculated" not in t]
    assert not hidden


@pytest.mark.parametrize("row", OTHER, ids=lambda r: r[0] + " " + r[2][0][:18])
def test_other_numbers_stand_in_the_public_files(row):
    text = re.sub(r"[*`]", "", (ROOT / row[3]).read_text(encoding="utf-8"))
    assert row[4] in text, f"{row[3]} no longer says {row[4]!r}"


def test_numbers_in_questions_and_traps():
    known = {r[0] for r in TABLE} | SPOKEN
    wrong = [f"{q['id']}: {n}" for q in BANK["q"] for n in numbers(q["q"] + " " + q["x"]) if n not in known]
    assert not wrong


def test_every_question_is_complete():
    assert 45 <= len(BANK["q"]) <= 55 and len(Q) == len(BANK["q"])
    for q in BANK["q"]:
        assert set(q) <= {"id", "j", "q", "f", "x", "own", "s"} and q["j"] in BANK["judges"], q["id"]
        assert q["q"].endswith(("?", ".")) and len(q["q"]) <= 80, q["id"]
        assert 2 <= len(q["f"]) <= 4 and all(t.strip() and k in ("", *"cmgzpdo") for _, t, k in q["f"]), q["id"]
        assert len(q["x"]) > 20 and all(k in BANK["own"] for k in q.get("own", [])), q["id"]
    assert len({q["q"] for q in BANK["q"]}) == len(BANK["q"]) and len(BANK["pitch"]) == 10
    for j in BANK["judges"]:
        assert sum(q["j"] == j for q in BANK["q"]) >= 8, j


@pytest.mark.parametrize("q", BANK["q"], ids=lambda q: q["id"])
def test_every_question_names_its_source(q):
    """"file section": the file is there, and so is the heading"""
    assert 1 <= len(q["s"]) <= 2
    for s in q["s"]:
        f, _, part = s.partition(" ")
        text = (ROOT / f).read_text(encoding="utf-8")
        assert not part or re.search(rf"^#+ (Appendix )?{re.escape(part)}\.? ", text, re.M), f"{f} has no section {part}"


def test_old_numbers_are_called_old():
    for where, n, t, _ in facts():
        for x in ("49 N", "18.1" + " J", "5.8" + " m", "54 of 100"):          # in two pieces: test_machine_numbers.py looks for old numbers here too
            assert x not in [n, *numbers(t)] or re.search(PAST, t) or x == "49 N" and where in ("e-49", "t-wrong"), f"{where}: {t}"


def test_the_main_answer_of_the_project_is_on_the_page():
    """most likely no machine: in the pitch and in at least two questions"""
    assert sum("no machine is worth building" in t for _, _, t, _ in facts()) >= 3 and any(n == "58 of 100" for _, n, _, _ in BANK["pitch"])


def test_facts_are_notes_and_not_an_answer_to_recite():
    for where, _, t, _ in facts():
        assert not re.search(r"\b([Ww]e|[Oo]urs?|us|I|[Mm]y)\b", re.sub(r'"[^"]*"', "", t)), f"{where}: {t}"
        assert len(t) <= 125, f"{where}: {len(t)} letters"


def test_words():
    assert not re.search("[\u2013\u2014]|&[mn]dash;", PAGE), "long dash"
    assert "@" not in json.dumps(BANK), "mail address"
    praise = r"\b(first of its kind|only one|nobody has done|every week|tells you that it holds|revolutionary|unique|passionate)\b"
    for where, _, t, _ in facts():
        assert not re.search(praise, t, re.I), f"{where}: {t}"
    for word in ("alert(", "confirm(", "prompt(", "getUserMedia", "download", "innerHTML", "fetch("):
        assert word not in PAGE, word
    assert "<title>Judge practice</title>\n<meta name=\"claude:search\"" in PAGE


def test_nothing_from_outside_but_the_fonts():
    hosts = set(re.findall(r"https?://([^/\"' >]+)", PAGE))
    assert hosts <= {"fonts.googleapis.com", "fonts.gstatic.com", "www.w3.org"}
