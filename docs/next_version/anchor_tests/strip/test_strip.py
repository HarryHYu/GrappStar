"""python -m pytest -q docs/next_version/anchor_tests/strip      The numbers and words of the strip are those of the sheets."""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import make_strip as M
T = lambda f: re.sub(r"\s+", " ", open(os.path.join(H, f), encoding="utf-8").read()); G, D, W = T("../GARDEN_PULL_TEST.md"), T("../../test_days/GARDEN_DAY.md"), T("make_strip.py").replace('" "', ""); S = " ".join([M.TOP, *M.CAP, M.END])
def test_same_numbers():
    sys.path.insert(0, os.path.join(H, "..")); from garden_order import ORDER, SAY; assert "in the order printed on the page of the day (GARDEN_DAY)" in G and SAY in D and "Round 1: thick, long, middle" in S and ORDER[1] == "TLM"
    for strip, day in (("32 short twigs", "Marks 32 places with short twigs, laid flat"), ("40 cm apart", "40 cm apart"), ("30 litres a square metre, 16 cans or a hose", "30 litres a square metre, in three goes, an hour apart. The field of one day with its edge is about 5 square metres (3.2 x 1.6 m): a hose, or 16 cans"), ("STOP** at 15 kg", 'calls "STOP" at 15 kg'), ("upper ring", "upper ring"), ("push the head round in a circle", "push the head round in a circle"), ("never twist", "never twist"), ("Cord slack, then off", "cord slack, then off"), ("A clack?", "A clack while you hammer"), ("soft wood", "soft wood"), ("No adult, no pull", "No adult: no pulls"), ("Never split a round", "Never split a round"), ("No nylon, no elastic", "no nylon, no elastic"), ("Phone on a stand", "Phone 1 on its stand")): assert strip in S and day in D, (strip, day)
    assert "1 cm every 2 seconds" in W and "1 cm every 2 ticks" in D and "(7 mm)" in W and "(7 mm)" in G and "2 m of cord" in W and "2 m, a loop in each end" in D and "last twig of the near row" in D
def test_one_page_without_forbidden_signs():
    from pypdf import PdfReader; p = PdfReader(H + "/STRIP.pdf").pages; assert len(p) == 1; t = p[0].extract_text(); assert "\u2014" not in t and "\u2013" not in t and "nobody has done it yet" in re.sub(r"\s+", " ", t)
def test_drawn_depth_is_the_real_one(): import pieces as Q; assert Q.GROUND == 21.5 and Q.CORD == 16.5 and abs(Q.GROUND - 14.5 - 7) < .6
