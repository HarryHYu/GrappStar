"""Was every printed sheet built from its text of today?   python -m pytest docs/build/test_pdf_is_new.py     A few seconds.

On 24 December 2026 two safety sheets were old: the text had a new sentence, the PDF did not. SMALL_TESTS_CARD had lost "Nothing printed, no battery in a closed car", THROWN_POINTS the 8.5 J.
Here the words of X.md are counted against the words of X.pdf beside it. Order and layout do not matter, a missing or an extra word does. It does not see pictures, bold letters or two words that changed places."""
import html, importlib.util, os, re, shutil, subprocess, sys
from collections import Counter

import pytest

R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../.."); W = "docs/next_version/which_ground/"
if not shutil.which("pdftotext"): pytest.skip("needs poppler-utils", allow_module_level=True)
FIVE = ("docs/safety", "docs/next_version/test_days", "docs/next_version/which_ground", "docs/next_version/drill_bite", "docs/next_version/anchor_tests")          # only these: elsewhere many a PDF is a short page with its own text, and its .md is the long paper behind it
OTHER = {W + "SAND_DAY.pdf": "its text stands in make_sand_pdf.py, see the last test"}                 # a PDF that is NOT the print of the .md beside it: with its reason
NO_TEXT = {"docs/next_version/test_days/TEN_MINUTES.pdf", W + "LONG_TEST.pdf", "docs/next_version/anchor_tests/EVENING_CHART.pdf", "docs/next_version/anchor_tests/strip/STRIP.pdf", "docs/next_version/anchor_tests/first_numbers/SENTENCES.pdf", "docs/next_version/anchor_tests/PULL_FORM.pdf"}          # made by a program, no .md beside them: NOT checked here (LONG_TEST is, in the last test)


def words(t): return Counter(re.findall(r"[a-z]+|[0-9]+", t.lower().replace("\u00ad", "").replace("\ufb01", "fi").replace("\ufb02", "fl")))
def plain(t):
    for a, b in ((r"<!--.*?-->|<style.*?</style>|!\[[^\]]*\]\([^)]*\)|<img[^>]*>", " "), (r"\[([^\]]*)\]\([^)]*\)", r"\1"), (r"<[^>]+>", " ")): t = re.sub(a, b, t, flags=re.S)
    return html.unescape(t)
def printed(f): return subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True, check=True).stdout
def pdfs(dirs): return sorted(os.path.relpath(os.path.join(p, f), R) for d in dirs for p, _, fs in os.walk(os.path.join(R, d)) for f in fs if f.endswith(".pdf"))
PAIRS = [f for f in pdfs(FIVE) if os.path.exists(os.path.join(R, f[:-4] + ".md")) and f not in OTHER]


def differs(text, pdf, title=""):
    """(words the print has lost, words the text has no more). A footer may repeat the title and count pages, a long table may repeat its first row"""
    a, b = words(text), words(pdf); return dict(a - b), {k: n for k, n in (b - a).items() if k not in words(title) and not k.isdigit() and k != "page"}


@pytest.mark.parametrize("f", PAIRS)
def test_the_print_has_the_words_of_the_text(f):
    t = open(os.path.join(R, f[:-4] + ".md"), encoding="utf-8").read(); lost, old = differs(plain(t), printed(os.path.join(R, f)), t.lstrip().split("\n")[0] + " " + " ".join(re.findall(r"^(\|.*)\n\|[ :|-]+$", t, re.M)))
    assert not lost and not old, f"{f} is old: build it again from its .md. Only in the text: {list(lost)[:12]}. Only in the print: {list(old)[:12]}"


def test_no_sheet_slips_through():
    assert len(PAIRS) >= 20 and {f for f in pdfs(FIVE) if not os.path.exists(os.path.join(R, f[:-4] + ".md"))} <= NO_TEXT, "a new PDF without a .md beside it: add it to NO_TEXT and say who checks it"
    assert all(os.path.exists(os.path.join(R, f)) for f in [*OTHER, *NO_TEXT])


def test_a_lost_sentence_is_seen():
    t = "# Card\n\nStop at **15 kg**. [Nothing printed](x.md) in a closed car.\n"; p = "Card\nStop at 15 kg. Nothing printed in a closed car.\nCard page 1"
    assert differs(plain(t), p, "# Card") == ({}, {}) and differs(plain(t), p.replace("15", "10"), "# Card")[0] == {"15": 1}
    assert set(differs(plain(t), p.replace(" Nothing printed in a closed car.", ""), "# Card")[0]) == {"nothing", "printed", "in", "a", "closed", "car"} and differs(plain(t.replace("closed ", "")), p, "# Card")[1] == {"closed": 1}


def test_the_two_sand_sheets_made_by_a_program():
    s = importlib.util.spec_from_file_location("sand_pdf_text", os.path.join(R, W, "make_sand_pdf.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    a = open(os.path.join(R, W, "SAND_ANSWERS.md"), encoding="utf-8").read()
    for f, t in ((W + "SAND_DAY.pdf", " ".join((m.SHORT, a, m.TURN, m.ADULT, m.SUMS, m.MORN2))), (W + "LONG_TEST.pdf", m.LONG)):
        assert differs(plain(t), printed(os.path.join(R, f))) == ({}, {}), f"{f} is old: run {W}make_sand_pdf.py"
