"""The letter to the police says that no part of the launcher is printed. So every paper that starts a launcher print or hangs a spring says: only after the answer. The table: docs/safety/LETTER_STAYS_TRUE.md.   python3 -m pytest -q docs/build/test_letter_stays_true.py"""
import os, re
import pytest
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def text(f):
    p = os.path.join(R, f)
    if f.endswith(".pdf"):
        import pypdf
        t = " ".join(q.extract_text() for q in pypdf.PdfReader(p).pages)
    else:
        t = open(p, encoding="utf-8").read()
    return re.sub(r"\s+", " ", t.replace("*", ""))


def test_the_letter_says_what_the_table_quotes():
    a, b = text("docs/safety/LETTER_FIREARMS_REGISTRY.md"), text("docs/safety/LETTER_STAYS_TRUE.md")
    for w in ("No part of the launcher is printed.", "Nothing has been fired.", "A third, stronger anchor with motors may be printed from mid January.", "not assembled and with the springs kept apart"):
        assert w in a and w in b, w
    assert "May the hand winch, a crank and a drum for a line, without spring or motor, be printed before your answer?" in a


@pytest.mark.parametrize("f,say", [("docs/build/winch_evening/WINCH_EVENING.pdf", "only after the police have answered the letter"), ("docs/safety/WINCH_FOR_A_PARENT.pdf", "Not before the police have answered"),
                                   ("base/print_sets/BOOK_1_launcher_by_hand.pdf", "Before plate 1: the police have answered? Then 0_try_the_keys_first"), ("base/print_sets/HOW_TO_BUILD_2_motor_side.pdf", "only after the police have answered"),
                                   ("docs/build/TODAY_2.pdf", "and the written answer of the police, also not the keys"), ("docs/build/START_HERE.md", "only after the police have answered and both competitions are handed in. Then it is the first launcher print"), ("base/print_sets/TRY_THE_KEYS_FIRST.pdf", "Only after the police have answered the letter"),
                                   ("docs/next_version/faster_print/PRINT_THESE_NEXT.pdf", "Only after the police have answered."), ("docs/build/thin/THIN_FOLDER.pdf", "Nothing of the launcher before the police have answered"), ("docs/build/thin/ONLY_DIAMOND.pdf", "the launcher after the answer of the police"),
                                   ("docs/report/after_the_drill_test/PLAN_YES.md", "anything of the launcher before the police have answered, also the small key test"), ("docs/report/after_the_drill_test/PLAN_HALF.md", "first the police answer and both hand-ins"),
                                   ("docs/build/START_HERE.md", "before any part of the launcher is printed, the winch too"),
                                   ("testkit/protocols/T8_springs.pdf", "only after the police have answered"), ("testkit/README.md", "no, only after the police have answered"), ("docs/build/today_page/facts.py", "Only after the police have answered")])
def test_the_launcher_waits(f, say):
    assert say in text(f), f


def test_nobody_offers_to_change_the_letter_instead():
    assert "Change it, or write to them again" not in text("docs/safety/WINCH_FOR_A_PARENT.md")


def test_every_launcher_print_lies_behind_the_police_in_the_print_list():
    """the big zip: files of base/print_sets/ready whose name begins with 0_, 1_, 2_ or 4_ to 6_ are launcher parts (3_ is the dart)"""
    import json
    P = json.load(open(os.path.join(R, "docs/next_version/faster_print/print_these_next/list.json"), encoding="utf-8"))["plates"]
    L = [p for p in P if re.match(r"base/print_sets/ready/[01245678]_", p["source"])]
    assert {p["tag"] for p in L} >= {"10", "9", "11a", "11b"}
    for p in L: assert p["folder"].startswith("after_15_January/only_after_the_police_have_answered"), p["file"]


def test_no_day_before_the_answer_prints_a_launcher_part():
    """the day tables of the two first pages and the ten days at the printer"""
    for f in ("docs/build/thin/THIN_FOLDER.pdf", "docs/build/thin/ONLY_DIAMOND.pdf", "docs/next_version/faster_print/ten_days/TEN_DAYS.md"):
        assert not re.search(r"bearing pieces|try_the_keys|key test|\| 10 \|", text(f)), f


def test_the_letter_is_one_page_in_the_folder():
    import glob, pypdf
    f, = glob.glob(os.path.join(R, "docs/student/1_NOW*/*letter_to_the_police*.pdf")); assert len(pypdf.PdfReader(f).pages) == 1


def test_a_lawyer_sees_the_letter_first():
    for f in ("docs/safety/FOR_A_PARENT.pdf", "docs/build/thin/THIN_FOLDER.pdf", "docs/build/START_HERE.md", "docs/build/today_page/facts.py"):
        assert re.search("[Ff]irst ask a lawyer or a free legal line", re.sub("<[^>]*>", "", text(f))) and "soon enough" not in text(f), f
