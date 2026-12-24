"""The dart's weight, length, drill angle, drill depth, leg angle and push are read out of the drawing (kedge/out37, kedge/out39) and the papers must say the same.
python3 -m pytest -q docs/build/test_dart_numbers.py      Red? Correct the paper named, or run docs/build/dart_numbers.py when the drawing changed."""
import os, re, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dart_numbers as D


@pytest.mark.parametrize("key", D.PLACES)
def test_the_papers_say_what_the_drawing_says(key):
    assert not D.faults({key: D.PLACES[key]})


def test_no_other_paper_says_something_else():
    assert not D.stray()



def test_50_g_is_the_push_only_with_the_leg_out():
    """about 25 g today, about 50 g at best, with its leg out in front: that part of the dart's program is still switched off"""
    assert not D.best_without_leg()


def test_the_old_sentences_are_found():
    for old in ("150 g is more than the dart has at the start (about 50 g).", "At the start the dart has only about 50 g for each drill.", "The dart itself has only about 50 g on each drill.", "10 flat, only 50 g, as the dart starts", "flat with 50 g, which is about what the dart has there"):
        assert D.no_leg(old), old
    for good in ("At the start the dart gives each drill about 25 g today, about 50 g at best, with its leg out in front (calculated).", "Block on top, 50 g of coins in it.", "10 flat tries with only 50 g, learn that on the scale."): assert not D.no_leg(good), good
    assert D.fits("push", "25", (dict(push=(D.PLAS["push"] + D.NEW["push"]) / 2),)) and D.half_up(D.PLAS["push_leg"] / 10) == D.half_up(D.NEW["push_leg"] / 10) == 5          # "about 25" stands for both darts, "about 50" too


def test_the_table_is_the_newest():
    assert open(os.path.join(D.ROOT, D.OUT), encoding="utf-8").read() == D.page(), "run docs/build/dart_numbers.py"


def test_a_wrong_number_is_found():
    """258 g since the stronger drill sockets, 253 before; and the black dart's drills go 50 mm deep, not 46"""
    assert D.half_up(D.NEW["mass"]) == 258 and not D.fits("mass", "253")
    assert D.fits("depth", "46") and not D.fits("depth", "46", (D.NEW,)) and D.fits("depth", "50", (D.NEW,))
    assert D.faults({"depth": [("kedge/round11/first_pull/x", r"about (\d+) mm")]}, lambda f: "about 46 mm")


def test_both_black_rolls_say_the_same():
    """BLACK_ROLL (which roll) and WHICH_BLACK (what if a print fails) count the same prints"""
    a = D.text("kedge/round11/BLACK_ROLL.md"); b = D.text("docs/next_version/faster_print/black_roll/WHICH_BLACK.md"); n = lambda t, rx: int(re.search(rx, t)[1])
    dart, again, motor, everything = n(a, r"nothing goes wrong \| (\d+) g"), n(a, r"three reprints\*\* \| (\d+) g"), n(a, r"strong parts \| (\d+) g"), n(a, r"not one reprint \| (\d+) g")
    hand, plain, side, total = n(b, r"worked by hand \((\d+) g\)"), n(b, r"Without them it is (\d+) g"), n(b, r"Launcher, motor side \| (\d+) g"), n(b, r"All black prints together: (\d+) g")
    assert everything == total and abs(hand - (plain + again - dart)) <= 1 and abs(motor - (hand + side)) <= 1
