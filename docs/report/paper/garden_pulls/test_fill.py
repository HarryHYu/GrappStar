"""python3 -m pytest -q docs/report/paper/garden_pulls     does fill.py say what the fixed program says, and does the plan say what the garden sheet says?"""
import glob, os, re, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import fill, power
R = os.path.join(H, *[".."] * 4); T = lambda f: re.sub(r"\s+", " ", open(os.path.join(R, f), encoding="utf-8").read()); TEX = re.sub(r"\s+", " ", open(os.path.join(H, "garden_pulls.tex"), encoding="utf-8").read())
@pytest.mark.parametrize("k", ("yes", "no", "muddle"))
def test_invented_tables_stay_marked_and_reach_the_right_paragraph(k, tmp_path):
    f = os.path.join(fill.FIRST, "pretend", f"PRETEND_garden_{'clear_' if k != 'muddle' else ''}{k}.csv")
    if not os.path.exists(f): pytest.skip("first_numbers is not here")
    g = tmp_path / os.path.basename(f); g.write_text(open(f, encoding="utf-8").read(), encoding="utf-8"); o, fig, fake = fill.numbers(str(g))
    assert fake and o["kind"] == k and os.path.exists(fig) and all("\\pretend{" in o[q] for q in ("nUse", "rThick", "cMid", "rScat"))
    assert o["tabrounds"].count("\\\\") >= 12
def test_every_answer_has_its_paragraph(): assert re.findall(r"\\branch\{(\w+)\}", TEX) == ["yes", "no", "between", "muddle"]
def test_the_plan_is_the_plan_of_the_garden_sheet():
    G = T("docs/next_version/anchor_tests/GARDEN_PULL_TEST.md"); D = T("docs/next_version/test_days/GARDEN_DAY.md")
    assert "**Rounds 1 to 12: thick stick, long screw, middle stick.** 36 pulls on two mornings: rounds 1 to 6 on day one, 7 to 12 on day two" in G and "36 pulls in all" in TEX and "Rounds 1 to 6 are pulled on day one, 7 to 12 on day two" in TEX
    assert "one centimetre every two ticks" in G and "1\\,cm every 2 seconds" in TEX; assert "40 cm from any hole" in G and "40\\,cm from any hole" in TEX
    assert "**One pull: at 15 kg**" in D and "We stop at 15\\,kg" in TEX; assert "Only then open the form" in D and "Only then is the form opened" in TEX
    for n, w in (("thick stick", "6.1 (1.5 to 11)"), ("long screw", "6.1 (1.1 to 11)"), ("middle stick", "5.0 (1.2 to 9.4)")):
        b, z = w.split(" ", 1); row = re.search(rf"\| \*\*{n}\*\* \|(.*?)\| \*\*[a-z]", G).group(1); assert f"**{b}** {z}" in row and w in TEX and fill.GUESS[n] == w
def test_the_power_table_is_the_one_of_the_program():
    P = open(os.path.join(H, "power.txt"), encoding="utf-8").read(); q = [re.search(rf"^{s} % \| ([\d.]+) \| (\d+) / .*? / (\d+) \| .*? \| .*? \| (\d+) /", P, re.M).groups() for s in (20, 28, 40)]
    for label, k in (("Ratio known to a factor of", 0), ("(A) or (B) is true: right answer", 1), ("(A) or (B) is true: muddle", 2), ("Screw 1.5 times the thick stick: yes", 3)): assert f"{label} & " + " & ".join(x[k] for x in q) + "\\\\" in TEX, label
    a = power.run(power.THICK, .28, tries=20000); assert abs(a[0] - 33) < 2 and abs(a[3] - 65) < 2
def test_no_invented_number_is_in_the_paper():
    pypdf = pytest.importorskip("pypdf"); t = " ".join(p.extract_text() for p in pypdf.PdfReader(os.path.join(H, "garden_pulls.pdf")).pages); assert "PRETEND" not in t and "[MEASURE" in t and "Nothing has been pulled" in t
