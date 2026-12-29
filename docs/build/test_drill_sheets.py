"""The drill sheets: how many pages, what must stand on page 1, and the same numbers as the sums behind them.  python -m pytest docs/build/test_drill_sheets.py"""
import json, os, re
import pytest
from pypdf import PdfReader
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "next_version", "drill_bite")
pages = lambda f: [re.sub(r"\s+", " ", p.extract_text()) for p in PdfReader(os.path.join(D, f)).pages]
read = lambda f: open(os.path.join(D, f), encoding="utf-8").read()

@pytest.mark.parametrize("name, n", [("BITE_TEST.pdf", 4), ("PULL_IT_THERE.pdf", 1), ("expect/EXPECT.pdf", 1), ("plate/DRILL_ENDS_TEST.pdf", 2), ("tricks/THREE_TRICKS.pdf", 1)])
def test_pages(name, n):
    assert len(pages(name)) == n

def test_the_hand_test_is_whole_on_page_1():
    p = pages("BITE_TEST.pdf")
    assert "Never push harder than 1 kg" in p[0] and "EXPECT.pdf" in p[0] and "WRONG way" in p[0], "page 1 has run over: shorten a sentence"
    assert p[1].startswith("What if?") and p[2].startswith("The same test with the printed guide")

def test_pull_sheet_stops_at_3_kg_and_has_the_numbers_of_the_sum():
    J, t = json.loads(read("pull_there/pull.json")), read("PULL_IT_THERE.md")
    assert "**Stop at 3 kg,**" in t and "Glasses on" in pages("PULL_IT_THERE.pdf")[0]
    n = lambda x: "0" if x < .05 else f"{x:.1f}"
    for name, g in (("Ordinary garden ground", "settled loam"), ("Bed, dug that day", "dug bed"), ("Dry sand", "dry sand")):
        cells = [c.strip() for c in re.search(rf"^\| {name} \|(.*)\|$", t, re.M)[1].split("|")]
        for c, k in zip(cells, (1, 2, 3, 4), strict=True):
            lo, hi = min(J[f"{g}|{s}"]["loose"][k][1] for s in (0, 1)), max(J[f"{g}|{s}"]["firm"][k][1] for s in (0, 1))
            assert c == (n(hi) if n(lo) == n(hi) else f"{n(lo)} to {n(hi)}"), (name, k)

def test_drill_ends_have_the_numbers_of_the_sum():
    E, t = json.loads(read("turning/ends.json")), read("plate/DRILL_ENDS_TEST.md")
    for e in ("TODAY", "THIN", "LIPS", "WIRE"):
        assert f"| {e} | " + " | ".join(f"{E[f'{e}|{g}|first'][i]} / {E[f'{e}|{g}|second'][i]}" for g in ("settled loam", "dug bed") for i in range(3)) + " |" in t
