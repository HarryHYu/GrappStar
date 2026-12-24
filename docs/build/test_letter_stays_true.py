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
    for w in ("No part of the launcher is printed, except perhaps a small piece that tests if a steel bearing fits.", "Nothing has been fired.", "not assembled and with the springs kept apart"):
        assert w in a and w in b, w
    assert "May the hand winch, a crank and a drum for a line, without spring or motor, be printed before your answer?" in a


@pytest.mark.parametrize("f,say", [("docs/build/winch_evening/WINCH_EVENING.pdf", "only after the police have answered the letter"), ("docs/safety/WINCH_FOR_A_PARENT.pdf", "Not before the police have answered"),
                                   ("base/print_sets/BOOK_1_launcher_by_hand.pdf", "and the police have answered? Then plate 1"), ("base/print_sets/HOW_TO_BUILD_2_motor_side.pdf", "only after the police have answered"),
                                   ("docs/build/TODAY_2.pdf", "and for the written answer of the police"), ("docs/build/START_HERE.md", "before any part of the launcher is printed, the winch too"),
                                   ("testkit/protocols/T8_springs.pdf", "only after the police have answered"), ("testkit/README.md", "no, only after the police have answered"), ("docs/build/today_page/facts.py", "Only after the police have answered")])
def test_the_launcher_waits(f, say):
    assert say in text(f), f


def test_nobody_offers_to_change_the_letter_instead():
    assert "Change it, or write to them again" not in text("docs/safety/WINCH_FOR_A_PARENT.md")
