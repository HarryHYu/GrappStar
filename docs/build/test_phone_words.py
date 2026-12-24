"""The papers quote the dart's own web page. Here the words are read out of the program, so a new program version can not make the papers wrong unseen.
python3 -m pytest -q docs/build/test_phone_words.py      Red? Correct the paper named (first_pull: python3 kedge/round11/first_pull/make_card.py)."""
import os, re, subprocess, sys
import pytest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, ROOT + "/kedge/round11")
import phone_words as W
CARD, PULL, T2 = "kedge/round11/first_pull/FIRST_REAL_PULL.pdf", "kedge/DART_PULLTEST.md", "testkit/protocols/T2_pull_out"
SAY = {CARD: (W.PHASE, W.GOOD, W.ARMS, W.NOT_SURE, W.GENTLY, W.AUTO, W.RELEASE, W.STOP, W.MOTOR), PULL: (W.PHASE, W.GOOD, W.ARMS, W.NOT_SURE, W.NOT_IN, W.RELEASE),
       T2 + ".md": (W.GOOD, W.ARMS, W.RELEASE), T2 + ".pdf": (W.GOOD, W.ARMS), "testkit/tools/enter_words.js": (W.GOOD, W.ARMS), "testkit/enter.html": (W.GOOD, W.ARMS),
       "docs/student/6_LATER_the_real_dart_and_the_rover/4b_First_real_pull_of_the_black_dart.pdf": (W.GOOD, W.ARMS)}
# what a page of the dart said before: a line in capitals that the program does not have any more
SHOUT = re.compile(r"\b(?:IN THE GROUND|ARMS DOWN[A-Z, ]*[A-Z]|NOT SURE[a-z ]*|NOT IN the [a-z]+)")


def words(f):
    p = os.path.join(ROOT, f)
    t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout if f.endswith(".pdf") else open(p, encoding="utf-8").read()
    return " ".join(t.replace("`", "").replace("**", "").split())


def faults(f, t):
    bad = [f"{f} does not say: {w}" for w in SAY[f] if w not in t]
    ok = (W.GOOD, W.NOT_SURE, W.NOT_IN)
    return bad + [f"{f} says: {m.group(0)} (the program does not)" for m in SHOUT.finditer(t) if not any(m.group(0).strip().startswith(o) or o.startswith(m.group(0).strip()) for o in ok)]


@pytest.mark.parametrize("f", SAY)
def test_the_paper_says_what_the_phone_says(f):
    assert not faults(f, words(f))


def test_the_button_that_moves_a_motor_is_never_a_sign():
    """'the page says "pods down"' stood in three papers: that is a button"""
    for f in SAY: assert not re.search(r'(?:page|phone) (?:must )?says? \\?"' + W.MOTOR, words(f)), f


def test_the_bench_test_names_the_version_of_the_program():
    assert f"v{W.VERSION}" in open(ROOT + "/firmware/dart/BENCH_TEST.md", encoding="utf-8").readline()


def test_it_sees_an_old_word():
    t = words(CARD); assert not faults(CARD, t)
    assert faults(CARD, t.replace(W.GOOD, "IN THE GROUND")) and faults(CARD, t + " the phone says IN THE GROUND")
