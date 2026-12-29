"""LESS.md says what less.py calculates and what the sheets it stands on say.   python -m pytest docs/report/after_the_drill_test/test_less.py"""
import json, os, re, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "../.."); sys.path.insert(0, H)
import less as L
rd = lambda f: open(os.path.join(D, f), encoding="utf-8").read(); T = rd("report/after_the_drill_test/LESS.md"); flat = re.sub(r"[*\s]+", " ", T)


def test_garden_numbers():
    assert f"a factor of {L.factor(6):.2f} up or down, with 12 rounds {L.factor(12):.2f}" in flat and f"a factor of {L.factor(6, pair=False):.2f} up or down" in flat
    assert f"6 rounds show it in {L.sees(1.5, 6):.0f} of 100 tests, 12 in {L.sees(1.5, 12):.0f}" in flat and round(200 / 64) == 3 and "Luck does that in 3 of 100" in flat
    assert L.sees(1.5, 12) == pytest.approx(88, abs=3) and L.factor(8) == pytest.approx(1.38, abs=.015)                       # ONE_MORNING.md, another program
    p = json.loads(rd("next_version/anchor_tests/prediction.json"))["pieces"]["thick_stick"]["loam_settled"]; assert [round(p[k] / 9.81, 1) for k in ("best", "low", "high")] == pytest.approx([6.1, 1.5, 11.2], abs=.06) and "6.1 kg, and the range is 1.5 to 11" in flat


def test_no_tendency_before_round_12():
    """the phone page and garden_analyse.py give no answer before 12 rounds: this page must not either"""
    p = T[T.index("## 1."):T.index("## 2.")]; said = " ".join(l.split("|")[1] for l in p.splitlines() if l.startswith("|")); assert not re.search(r"middle|won|ratio|winner", said) and "Only if the test is ended for good" in said
    assert "End the test here" in p and "End the test here" in rd("next_version/anchor_tests/results/app.js") and re.search(r"^PLANNED = 12\b", rd("next_version/anchor_tests/garden_analyse.py"), re.M)


def test_drill_numbers():
    v = [f"{a:.0f} to {b:.0f}" for a, b in (L.count(*x) for x in ((3, 3), (2, 3), (0, 3), (10, 10), (5, 10), (0, 10)))]; assert "| " + " | ".join(v) + " |" in T
    r = next(l for l in rd("report/paper/RULES_CHECKED.md").splitlines() if l.startswith("| **Drill by hand**")); assert r.split("|")[3].strip() == "10" and "wrong yes comes in 25" in r and "YES in 25 of 100 cases. With the ten more in 10." in flat


def test_facts_of_the_report():
    r = rd("report/GrappStar_Report.md"); s = "the black dart may get past 2 cm hardly ever"; assert s in flat and "gets past 2 cm somewhere between hardly ever and nearly always" in r and "nine faults found" in r and "v37 | printed, not put together yet" in r and "All five motors" in r
    assert "Two real tests?" in rd("build/today_page/facts.py") and "two real tests" in T


def test_pages():
    from pypdf import PdfReader
    d = PdfReader(os.path.join(H, "LESS.pdf")).pages; t = [re.sub(r"\s+", " ", p.extract_text()) for p in d]; assert len(d) == 2 and "1. Only one garden morning" in t[0] and "2. Only the drill by hand" in t[0] and "3. Nothing tested" in t[1] and "##" not in "".join(t)
    assert "1.52" in t[0] and "29 to 100" in t[0] and "\u2014" not in T and "The sentences must be yours" in flat
