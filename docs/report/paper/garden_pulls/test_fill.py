"""python3 -m pytest -q docs/report/paper/garden_pulls     does fill.py say what the fixed program says, and does the plan say what the garden sheet says?"""
import math, os, re, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import fill, two_steps as TS
R = os.path.join(H, *[".."] * 4); T = lambda f: re.sub(r"\s+", " ", open(os.path.join(R, f), encoding="utf-8").read()); TEX = re.sub(r"\s+", " ", open(os.path.join(H, "garden_pulls.tex"), encoding="utf-8").read())
@pytest.mark.parametrize("k", ("yes", "no", "muddle"))
def test_invented_tables_stay_marked_and_reach_the_right_paragraph(k, tmp_path):
    f = os.path.join(fill.FIRST, "pretend", f"PRETEND_garden_{'clear_' if k != 'muddle' else ''}{k}.csv")
    if not os.path.exists(f): pytest.skip("first_numbers is not here")
    g = tmp_path / os.path.basename(f); g.write_text(open(f, encoding="utf-8").read(), encoding="utf-8"); o, fig, fake = fill.numbers(str(g))
    assert fake and o["kind"] == ("stop" if k == "muddle" else k) and os.path.exists(fig) and all("\\pretend{" in o[q] for q in ("nUse", "rThick", "cMid", "rScat"))
    assert o["tabrounds"].count("\\\\") >= 12
def test_every_answer_has_its_paragraph(): assert re.findall(r"\\branch\{(\w+)\}", TEX) == ["yes", "no", "between", "stop", "muddle"]
def test_the_plan_is_the_plan_of_the_garden_sheet():
    G = T("docs/next_version/anchor_tests/GARDEN_PULL_TEST.md"); D = T("docs/next_version/test_days/GARDEN_DAY.md")
    assert "**Rounds 1 to 12: thick stick, long screw, middle stick.** 36 pulls on two mornings: rounds 1 to 6 on day one, 7 to 12 on day two" in G and "Rounds 1 to 6 are pulled on day one, 7 to 12 on day two" in TEX
    assert "one centimetre every two ticks" in G and "1\\,cm every 2 seconds" in TEX; assert "40 cm from any hole" in G and "40\\,cm from any hole" in TEX
    assert "**One pull: at 15 kg**" in D and "We stop at 15\\,kg" in TEX; assert "Only then open the form" in D and "Only then is the form opened" in TEX
    for n, w in (("thick stick", "6.1 (1.5 to 11)"), ("long screw", "6.1 (1.1 to 11)"), ("middle stick", "5.0 (1.2 to 9.4)")):
        b, z = w.split(" ", 1); row = re.search(rf"\| \*\*{n}\*\* \|(.*?)\| \*\*[a-z]", G).group(1); assert f"**{b}** {z}" in row and w in TEX and fill.GUESS[n] == w
def test_the_two_marks():
    """equal pieces look different in 5 of 100 gardens over both steps, in two ways of counting; 95 % at both looks would be 8"""
    assert abs(TS.by_integral() - 5) < .05 and abs(TS.clear_at_either(0.) - 5) < .15 and TS.by_integral(.95) > 7.9
    assert f"{TS.t_mark(12):.3f}" in TEX and f"{TS.t_mark(20):.3f}" in TEX
    wrong_yes = TS.play(1., .28)[0] + TS.play(1., .28)[2]; assert wrong_yes < 3
def test_the_answers():
    assert TS.answer((.8, .95), (.9, 1.1)) == "no" and TS.answer((.9, 1.1), (1.05, 1.3)) == "yes" and TS.answer((.8, .95), (1.05, 1.3)) == "between" and TS.answer((.9, 1.1), (.9, 1.1)) == "not decided"
def test_the_table_is_the_one_of_the_program():
    P = open(os.path.join(H, "two_steps.txt"), encoding="utf-8").read(); q = [re.search(rf"scatter {s} %, whole width counts +: (\d+) / \d+ / \d+ / (\d+) \| (\d+)", P).groups() for s in (20, 28, 40)]
    for label, k in (("Right answer", 0), ("Not decided at the end", 1), ("Need step 2", 2)): assert f"{label} & " + " & ".join(x[k] for x in q) + "\\\\" in TEX, label
    z = re.findall(r"scatter \d+ %: ([\d.]+) times as much", P); assert "Found in 80 of 100 gardens: & " + " & ".join(z) in TEX
    a = TS.play(TS.THICK, .28); assert abs(a[0] - 46) < 1.5 and abs(a[3] - 52) < 1.5
def test_half_way_by_hand_is_half_way_by_the_program():
    """the two products of the README and the nearness of two_steps say the same in 4000 invented gardens, and its two examples are right"""
    r = __import__("random").Random(8); seen = set()
    for _ in range(4000):
        v = [[1.21 * math.exp(.28 * r.gauss(0, 1)), 1.1 * math.exp(.28 * r.gauss(0, 1)), math.exp(.28 * r.gauss(0, 1))] for _ in range(12)]; t, m = TS.ratio_range([(x[1], x[0]) for x in v]), TS.ratio_range([(x[1], x[2]) for x in v])
        assert TS.goes_on(t, m) == (TS.nearness(t, m) >= .5); seen.add(TS.goes_on(t, m))
    assert seen == {True, False}; R = T("docs/report/paper/garden_pulls/README.md"); assert TS.goes_on(None, (1.2, .9, 1.6)) and not TS.goes_on((.95, .70, 1.29), (1.1, .8, 1.51)); assert "1.20 x 0.90 = 1.08" in R and "0.88, and thick stick 0.95 (0.70 to 1.29): 1.23" in R
    w = "Under half way after round 12 = stop, answer: no clear difference in this ground"; assert w in R and w in TEX
def test_step_two_is_used_only_when_step_one_does_not_decide():
    F = type("F", (), {"odd": staticmethod(lambda g: [])}); r = __import__("random").Random(3)
    def pulls(rounds, screw): return [dict(round=k, piece=n, kg=v * math.exp(.1 * r.gauss(0, 1)), end="out") for k in rounds for n, v in (("thick stick", 6.), ("long screw", screw), ("middle stick", 5.))]
    a, b = list(range(1, 13)), list(range(41, 49)); clear = fill.steps(F, pulls(a, 9.) + pulls(b, 1.)); assert clear[1:3] == ("yes", 1) and len(clear[3]) == 36
    x = fill.steps(F, pulls(a, 5.5)); y = fill.steps(F, pulls(a, 5.45)); g = [dict(p) for p in pulls(a, 5.)]; [p.update(kg=p["kg"] * (1.6 if p["round"] % 2 else .625)) for p in g if p["piece"] == "long screw"]; z = fill.steps(F, g + pulls(b, 5.)); assert x[2] == y[2] == 1 and z[1:3] == ("stop", 1) and len(z[3]) == 36         # under half way: stop, and rounds from 41 on are not used
    h = [dict(p, kg=5.75 * (1.25 if p["round"] % 2 else .8)) if p["piece"] == "long screw" else p for p in pulls(a, 5.)]; w = fill.steps(F, h + pulls(b, 5.5)); assert fill.steps(F, h)[1:3] == ("muddle", 1) and w[2] == 2 and len(w[3]) == 60     # half way: all 20 rounds count
def test_worth_a_third_morning():
    import third_morning as W; M = open(os.path.join(H, "WORTH_A_THIRD_MORNING.md"), encoding="utf-8").read(); o = W.odds()
    for sd in W.SCATTER: assert f"| {100*sd:.0f} % | {o['whole width counts', sd][0]:.0f}" in M and f"| {o['half way', sd][0]:.0f} |" in M
    b = W.table(); under, over = b[:2], b[2:]; c = lambda v: sum(a * d for *_, a, d in v) / sum(a for *_, a, _ in v); assert f"**{c(under):.0f} of 100**" in M and f"**{c(over):.0f} of 100**" in M and f"| {sum(a for *_, a, _ in under):.0f} |" in M
    r = [(5.2, 5.), (5.9, 5.), (5.0, 5.2), (5.8, 5.)]; q = TS.ratio_range(r); n = TS.nearness((1., .9, 1.1), q); assert 0 < n < 1 and q[1] < 1; assert TS.nearness((1.1, .9, 1.3), (.9, .8, 1.01)) == 0
def test_no_invented_number_is_in_the_paper():
    pypdf = pytest.importorskip("pypdf"); t = " ".join(p.extract_text() for p in pypdf.PdfReader(os.path.join(H, "garden_pulls.pdf")).pages); assert "PRETEND" not in t and "[MEASURE" in t and "Nothing has been pulled" in t
@pytest.mark.parametrize("pulled, spoiled", ((11, 0), (12, 5)))
def test_no_answer_before_the_rule_of_the_sheet(tmp_path, pulled, spoiled):
    """not all 12 rounds pulled, or fewer than 8 whole: the phone page says nothing yet, so the paper says nothing either"""
    if not os.path.exists(os.path.join(fill.FIRST, "from_phone.py")): pytest.skip("first_numbers is not here")
    broke = {(r, "long screw") for r in range(1, spoiled + 1)}; lines = ["soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"]
    lines += [f"settled soil,{r},{n},{v + .1 * (r % 3):.2f},0,{'broke' if (r, n) in broke else 'out'},INVENTED" for r in range(1, pulled + 1) for n, v in (("thick stick", 6.0), ("long screw", 6.6), ("middle stick", 4.6))]
    f = tmp_path / "PRETEND_short.csv"; f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="No answer yet"):
        fill.numbers(str(f))
