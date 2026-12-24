"""The page "Is this piece good?" fits its numbers, the print files and the other papers.   python3 -m pytest -q docs/build/test_good_piece.py"""
import importlib.util
import json
import os
import re
import shutil
import subprocess

import pytest

B = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(os.path.dirname(B), "next_version"); G = W + "/faster_print/good_piece"
s = importlib.util.spec_from_file_location("good_piece_page", G + "/page.py"); P = importlib.util.module_from_spec(s); s.loader.exec_module(P)
read = lambda f: open(f, encoding="utf-8").read()
flat = lambda t: re.sub(r"[\s*]+", " ", re.sub(r"</?b>", "", t))


def test_the_page_is_new():
    assert read(G + "/GOOD_PIECE.md") == P.md(), "run good_piece/page.py"
    if shutil.which("pdftotext"):
        t = flat(subprocess.run(["pdftotext", "-raw", G + "/GOOD_PIECE.pdf", "-"], capture_output=True, text=True, check=True).stdout)
        for w in [P.HONEST, P.CORD, P.WATER, *P.SMALL, *(r[3] for r in P.ROWS), *(e[1] for e in P.EVENING)]: assert flat(w).strip() in t, w


def test_full_and_hollow_garden_pieces_break_where_the_other_paper_says():
    """HANDS.md: full, the unkind case first in hands.txt"""
    t = read(W + "/anchor_tests/hands/hands.txt")
    for n, (kg, _) in P.F["breaks_at_kg"]["full"].items(): assert abs(kg - float(re.search(rf"{n} .*? = +(\d+) kg;", t)[1])) <= 1, n


def test_water_tells_full_from_hollow():
    for n, w in P.F["water"].items(): assert w["full"] > 1.1 and w["hollow"] < .8, n


def test_the_same_words_as_the_other_pages():
    t = flat(read(W + "/faster_print/print_these_next.py")); h = flat(P.md())
    for w in ("Only the tip gone? File it sharp and write it down. Broken in the thread? Print that one again",): assert w in t and w in h
    assert "through the hole in the head" in read(W + "/test_days/GARDEN_DAY.md") and "never through the hole in the head" in h


def test_no_paper_calls_the_head_hole_a_hole_for_the_rope():
    pytest.importorskip("pypdf") if not shutil.which("pdftotext") else None
    a, b = W + "/faster_print/look/WHAT_IT_SHOULD_LOOK_LIKE.pdf", W + "/faster_print/print_these_next/sheets/What_it_should_look_like.pdf"
    assert "for the rope" not in read(W + "/faster_print/look/make.py") and open(a, "rb").read() == open(b, "rb").read()


def test_the_photo_paper_names_the_page_and_asks_once():
    t = read(B + "/WHEN_A_PHOTO_COMES.md"); t = t[t.index("**10. "):t.index("**Never:** repair")]
    assert "GOOD_PIECE.pdf" in t and "**One question at most, the first that fits:**" in t and "never proves a piece good" in t
    said = {r["file"][:3].strip("_"): r["g"] for r in json.load(open(W + "/faster_print/what_did_he_change/said.json"))["said"] if r["did"] == "nothing"}
    assert f"01a {said['01a']:.0f}, 02 {said['02']:.0f} is right" in t
