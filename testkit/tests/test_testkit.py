"""Tests of the test kit. All data in here and in made_up/ are MADE UP, nothing was measured.

    cd testkit && python3 -m pytest -q tests          (the figures are only drawn when matplotlib is there)
"""
import csv
import glob
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pytest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path[:0] = [KIT, HERE]
import analyse as A                  # noqa: E402
import make_made_up as M             # noqa: E402

SC = json.load(open(os.path.join(KIT, "schema.json"), encoding="utf-8"))
near = lambda x, rel=1e-3, **k: pytest.approx(x, rel=rel, **k)


def read(*p):
    return open(os.path.join(KIT, *p), encoding="utf-8").read()


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    d = tmp_path_factory.mktemp("made_up")
    M.main(str(d))
    return str(d), A.analyse(str(d))


# ---- the sums against known values
def test_t_values():
    for v, t in ((1, 12.706), (4, 2.776), (9, 2.262), (29, 2.045)):          # printed t table
        assert A.t_value(v) == near(t)


def test_counts():
    assert A.wilson(10, 10) == near([0.7225, 1.0])
    assert A.wilson(27, 30) == near([0.7438, 0.9654])
    assert A.exact(10, 10)[0] == near(0.025 ** 0.1)                          # closed form
    assert A.exact(30, 30)[0] == near(0.025 ** (1 / 30))
    assert A.exact(0, 10)[1] == near(1 - 0.025 ** 0.1)
    lo, hi = A.exact(7, 20)
    tail = lambda p, ks: sum(math.comb(20, k) * p ** k * (1 - p) ** (20 - k) for k in ks)
    assert tail(lo, range(7, 21)) == near(0.025) and tail(hi, range(0, 8)) == near(0.025)


def test_tolerance_factor():                                                 # printed table of one sided factors, 95 % sure
    assert A.tolerance_k(10, 0.90) == near(2.355) and A.tolerance_k(10, 0.95) == near(2.911) and A.tolerance_k(5, 0.90) == near(3.407)


def test_fisher_and_the_interval_of_a_difference():
    assert A.fisher(3, 1, 1, 3) == near(0.4857)                              # the tea test: 34 / 70
    w = A.welch([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
    assert w["diff"] == -3 and w["dof"] == near(5.882) and w["ci"] == near([-3 - 2.4588 * math.sqrt(2.5), -3 + 2.4588 * math.sqrt(2.5)])     # squares 2.5 and 10, 5 each: the error is the root of 2.5


def test_rank_test_by_hand():
    """Dart 2, limit, limit against plough 0, 1, limit. Places: 0 is 1, 1 is 2, 2 is 3, the three at the limit share 4, 5, 6, so 5 each.
    Dart 3 + 5 + 5 = 13, the middle of all deals is 10.5. Of the 20 ways to give three of the places 1 2 3 5 5 5 to the dart,
    5 5 5 (1 way) and 3 5 5 (3 ways) have 13 or more, 1 2 3 (1 way) and 1 2 5 (3 ways) have 8 or less: p = 8 / 20.
    Pairs: 2 beats 0 and 1, each limit beats 0 and 1 and ties once: 2 + 2.5 + 2.5 = 7 of 9. Best that can happen: 5 5 5 or 1 2 3, 2 / 20."""
    t = A.rank_test([2, 9, 9], [0, 1, 9])
    assert t["exact"] and t["p"] == near(0.4) and t["more"] == near(7 / 9) and t["best_p"] == near(0.1)
    t = A.rank_test([4, 5, 6, 7], [1, 2, 3])                                 # no ties, all of one over all of the other: 2 of the 35 ways
    assert t["p"] == near(2 / 35) and t["more"] == 1
    assert A.rank_test([1, 2, 3], [4, 5, 6, 7])["more"] == 0 and A.rank_test([], [1]) is None


def test_rank_test_with_many_equal_values():
    """10 dart pulls, 7 at the limit and 3 that never went in, against 10 plough pulls, 2 at the limit and 8 that never held: only two kinds of
    values, so it is the table 7 3 / 2 8 and the exact test of that table by Fisher has to give the same p."""
    a, b = [39.2] * 7 + [0] * 3, [39.2] * 2 + [0] * 8
    t = A.rank_test(a, b)
    assert t["p"] == near(A.fisher(7, 3, 2, 8)) and t["more"] == near(0.75)
    z = A.rank_test(a, b, exact_up_to=0)                                     # variance with ties: 100 / 12 x (21 - (720 + 1320) / 380) = 11.41 squared
    assert not z["exact"] and z["p"] == near(math.erfc((25 - 0.5) / math.sqrt(100 / 12 * (21 - 2040 / 380)) / math.sqrt(2)))
    same = A.rank_test([39.2] * 10, [39.2] * 10)
    assert same["p"] == 1 and same["more"] == 0.5 and same["best_p"] == 1 and A.rank_test([5] * 40, [5] * 40)["p"] == 1


def test_line_and_size():
    f = A.line([0, 1, 2, 3], [1, 3, 5, 7])
    assert (f["a"], f["b"]) == near((1, 2)) and f["worst"] < 1e-12
    s = A.size([1, 2, 3, 4, 5])
    assert s["sd"] == near(math.sqrt(2.5)) and s["ci"] == near([3 - 1.9633, 3 + 1.9633])
    assert A.size([4])["ci"] is None and A.size([]) is None


def test_weibull_finds_the_truth_also_when_pulls_are_held():
    r = np.random.default_rng(1)
    x = 40 * r.weibull(6, 2000)
    f = A.weibull(x, np.zeros(2000, bool), boot=50)
    assert f["shape"] == near(6, 0.05) and f["scale"] == near(40, 0.02) and f["b10_low"] < f["b10"]
    g = A.weibull(np.minimum(x, 39), x >= 39, boot=50)
    assert g["held"] > 700 and g["shape"] == near(6, 0.07) and g["scale"] == near(40, 0.02)
    assert A.weibull([20, 30, 39, 39, 39, 39, 39, 39], [False] * 2 + [True] * 6) is None         # too few real values: no fit


# ---- the models
def test_hand_speed_is_the_same_as_in_the_launchers_physics():
    for n, v in ((1, 3.82), (2, 6.09), (3, 7.21)):                            # base/out/d51/physics/d51_physics.json, hand_check
        assert A.hand_speed(0.114, 4.0, n)[0] == near(v, 0.006)
    assert A.energy(0.114, 4.0) == near(4.93, 0.002)


def test_model_numbers_still_stand_in_the_project():
    p = os.path.join(A.ROOT, "base", "out", "d51", "physics", "d51_physics.json")
    if not os.path.exists(p):
        pytest.skip("no physics file here")
    d = json.load(open(p, encoding="utf-8"))
    assert [round(d[k]["at_34"]["v_muzzle"] if k else d["at_34"]["v_muzzle"], 2) for k in ("one_spring", "two_springs", "")] == [A.MODEL["speed"][n] for n in (1, 2, 3)]
    assert "16.6" in open(os.path.join(A.ROOT, "base", "spec", "D51.md"), encoding="utf-8").read()


def test_the_predictions_are_the_same_on_paper_and_in_the_sums():
    """The sheets say kilograms, the sums use newtons. They have to be the same promise."""
    kg = lambda n: n / 9.81
    now = read("protocols", "T2_pull_out.md").split("## You need")[0]
    for kind, words in (("sand_dry", "dry sand"), ("sand_damp", "damp sand"), ("bed_dug", "dug bed"), ("loam_settled", "[Ss]ettled moist soil")):
        best, lo, hi = (float(x) for x in re.search(words + r" ([\d.]+) kg \(([\d.]+) to ([\d.]+)\)", now).groups())
        assert [best, lo, hi] == pytest.approx([kg(v) for v in A.MODEL["pull_n"][kind]], abs=0.15), kind
    stick = read("protocols", "T9_stick.md")
    for kind, words in (("sand_dry", "dry sand"), ("sand_damp", "damp sand"), ("bed_dug", "dug bed"), ("loam_settled", "settled moist soil"), ("lawn_hard", "hard lawn")):
        lo, hi = (float(x) for x in re.search(words + r" ([\d.]+) to ([\d.]+) kg", stick).groups())
        assert [lo, hi] == pytest.approx([kg(v) for v in A.MODEL["stick_n"][kind][1:]], rel=0.05), kind
    kinds = {k for t in SC["tests"] for c in t["columns"] if c["name"] == "soil_kind" for k, _ in c["choices"]}
    assert kinds == set(A.SOIL) and set(A.MODEL["pull_n"]) <= kinds and {k for k, _ in A.BITE} <= kinds


def test_safety_lines_are_on_the_sheets():
    for f in ("T1_drill_bite.md", "T2_pull_out.md"):
        t = read("protocols", f)
        assert "fully down on their stops" in t and "harder than half a kilo" in t and "small gear of the arm motor" in t, f
    t = read("protocols", "T2_pull_out.md")
    for words in ("**Its limit is 4 kg.**", "4 kg on PLA, 4 kg on the strong dart. Never more.", "Nobody in line with the rope", "Cord from the scale round the stake", "Pull from 3 m to the side"):
        assert words in t, words


def test_the_sheet_says_how_to_read_both_numbers():
    t = read("protocols", "T2_pull_out.md")
    for words in ("**0 at the flag**", "**number 1**", "**number 2**", "flag is at 5 cm", "120 cm", "Tape measure on the boxes beside the rope", "Number 1: highest before 5 cm (kg)", "Number 2: highest up to 120 cm (kg)", "printed plough"):
        assert words in t, words


def test_report_tables_have_the_same_heads():
    rep = open(os.path.join(A.ROOT, "docs", "report", "GrappStar_Report.md"), encoding="utf-8").read()
    for head in (A.HEAD_114, A.HEAD_115):
        assert "| " + " | ".join(head) + " |" in rep
    part = rep[rep.index("| " + " | ".join(A.HEAD_114)):]
    assert re.findall(r"^\| (\d+[a-h]?) \|", part[:part.index("\n\n")], re.M) == A.ROWS_114


def test_free_flight():
    v, a, h = 5.0, math.radians(30), 0.3
    t = (v * math.sin(a) + math.sqrt((v * math.sin(a)) ** 2 + 2 * 9.81 * h)) / 9.81
    assert h + v * math.sin(a) * t - 9.81 * t * t / 2 == pytest.approx(0, abs=1e-9)
    assert A.free_flight(v, 30, h) == near(0.076 + v * math.cos(a) * t)


# ---- the made-up data: is the truth found again?
def test_truth_is_found(made):
    R, T = made[1][0], M.TRUTH
    f = R["T0"]["luggage"]["fit"]
    assert f["b"] == near(T["scale_b"], 0.01) and f["a"] == pytest.approx(T["scale_a"], abs=0.03)
    ph = R["T0"]["phone"][240.0]
    assert ph["ci"][0] < T["fps"] < ph["ci"][1] and ph["use"] == ph["mean"]
    assert R["T8"]["springs"][0]["k"] == near(T["k"], 0.02) and R["T8"]["springs"][0]["f0"] == pytest.approx(T["f0"], abs=0.3)
    assert R["T5"]["groups"][0]["size"]["mean"] == near(T["speed"], 0.02)
    p = R["T6"]["pull"]
    assert p["ci"][0] < T["winch_k"] < p["ci"][1]
    g = {(g["soil"], g["anchor"]): g for g in R["T2"]["groups"]}
    m1, _, m2, _ = T["plough_sand"]
    for who, true1, true2 in (("dart", T["sand_n"] * 0.986, T["sand_n"]), ("plough", m1, m2)):           # one dart pull in five gives 7 % less before 5 cm
        for z, true in ((g["sand_dry", who], true1), (g["sand_dry", who]["whole"], true2)):
            assert z["size"]["ci"][0] < true < z["size"]["ci"][1], (who, true)
    assert g["sand_dry", "dart"]["x"] and max(g["loam_settled", "dart"]["x"]) < 4.0 * 9.81               # 4 kg shown is a little less in truth
    s = R["T7"][0]
    assert s["water"] == near(T["water"], 0.01) and s["density"] == near(T["density"], 0.01) and s["texture"] == "loam"


def test_held_pulls_are_never_a_plain_mean(made):
    R, rows, notes, up = made[1]
    g = next(g for g in R["T2"]["groups"] if g["soil"] == "loam_settled")
    assert any(g["held"]) and "tolerance" not in g and g["want"]["verdict"].startswith("inside") and g["want"]["reach"] < 40
    assert g["number"] == 1 and g["two"] and all(a <= b for a, b in zip(g["x"], g["whole"]["x"]))
    assert g["fail"]["k"] == 2 and g["short"] == 1 and len(g["x"]) == 8                     # never went in, and arms not down: failures without a force
    assert A.inside_words(g) == f"{8 - sum(g['held'])} of 8, {sum(g['held'])} not known"
    t, _ = A.table_114(R)
    row = next(l for l in t if l.startswith("| 4a |"))
    assert "at least" in row and "not known" in row and "before 5 cm" in row and "up to 120 cm" in row
    assert "printed plough" in next(l for l in t if l.startswith("| 5b |"))


def test_measured_against_predicted(made):
    R, rows, notes, up = made[1]
    g = {g["soil"]: g for g in R["T2"]["groups"] if g["anchor"] == "dart"}
    assert g["sand_dry"]["want"]["verdict"].startswith("inside") and not g["sand_dry"]["want"]["wrong"]
    assert g["bed_dug"]["want"]["wrong"] and g["bed_dug"]["want"]["verdict"].startswith("outside")          # made up far over the prediction on purpose
    s = {q["soil"]: q for q in R["T9"]}
    for no, kind in ((1, "loam_settled"), (2, "sand_dry"), (3, "bed_dug")):
        lo, hi = s[kind]["size"]["ci"]
        assert lo * 0.95 < M.TRUTH["stick"][no] < hi * 1.05, kind                          # typed in for 25 mm, found again for 20 mm
    assert s["bed_dug"]["soil_wrong"] and not s["sand_dry"]["soil_wrong"] and g["sand_dry"]["want"]["from_stick"] == s["sand_dry"]["dart"]
    text = A.report(R, rows, notes, up, [])[0]
    assert "Measured against predicted" in text and "proves the sums wrong" in text and "not what the sums took" in text


def test_verdicts():
    s = lambda m, lo, hi: dict(mean=m, ci=[lo, hi])
    assert A.fits(s(17, 14, 20), 10, 28) == "inside the predicted range"
    assert A.fits(s(40, 35, 45), 10, 28) == "outside the predicted range"
    assert A.fits(s(26, 22, 30), 10, 28).startswith("inside, but") and A.fits(s(29, 25, 33), 10, 28).startswith("outside, but")
    assert A.share_fits(A.count(5, 5), (0.8, 1)) == "fits" and A.share_fits(A.count(9, 10), (0, 0.1)) == "outside" and A.share_fits(A.count(3, 5), (0.8, 1)) == "not clear, more tries"


def test_a_stick_too_far_from_20_mm_is_not_compared(tmp_path):
    put(tmp_path, "T9.csv", "soil_no,soil_kind,stick_mm,deep_mm,limit_kg,nr,peak_kg,stopped_by\n1,bed_dug,45,100,20,1,3,moved\n1,bed_dug,45,100,20,2,3.2,moved\n")
    g = A.analyse(str(tmp_path))[0]["T9"][0]
    assert not g["usable"] and "want" not in g and "dart" not in g


def compared(folder, text):
    for p in folder.glob("*.csv"):
        p.unlink()
    put(folder, "T2.csv", text)
    R, rows, notes, up = A.analyse(str(folder))
    return R, A.report(R, rows, notes, up, [])[0], notes


HEAD2 = "date,soil_no,soil_kind,anchor,leg,rope_height_cm,rope_dist_cm,limit_kg,nr,peak5_kg,peak_kg,stopped_by,slide_mm\n"


def lines(anchor, pulls, limit=4, day="2000-01-01"):
    """pulls: (number 1, number 2, what ended it, how far in mm)"""
    return "".join(f"{day},1,loam_settled,{anchor},{'on' if anchor == 'dart' else 'none'},40,300,{limit},{i},{a},{b},{e},{mm}\n" for i, (a, b, e, mm) in enumerate(pulls, 1))


def test_dart_against_plough_for_both_numbers(made):
    R, rows, notes, up = made[1]
    c = {q["soil"]: {n["number"]: n for n in q["numbers"]} for q in R["T2"]["compare"]}
    assert set(c) == {"sand_dry", "loam_settled"}                             # the dug bed has no plough
    assert c["sand_dry"][1]["winner"] == "dart" and c["sand_dry"][2]["winner"] == "other"            # made up that way: the plough is slow but strong
    m = c["loam_settled"][2]
    assert min(m["at_top"]) > 0 and m["zeros"] == [2, 0] and "more_n" not in m                       # limits and tries that never went in: no mean of them
    assert c["sand_dry"][1]["more_n"]["diff"] > 0 > c["sand_dry"][2]["more_n"]["diff"]
    text = A.report(R, rows, notes, up, [])[0]
    for words in ("Number 2, up to 120 cm (main question 1): ", "Number 2, up to 120 cm (main question 2): the plough holds more", "Number 1, before 5 cm: the dart holds more", "What it means:", "What it does not mean:", "share the top place", "share the last place",
                  "says nothing about the published plough", "Two main questions were chosen before the first pull", "**Main question 2 has no answer yet:** dry sand, dart against one scoop."):
        assert words in text, words
    assert text.count("(main question 1)") == 1 and text.count("(main question 2)") == 1 and "Main question 1 has no answer yet" not in text


def test_the_second_main_question_dry_sand_with_the_scoop(tmp_path):
    """Added on 24 December 2026, before the first pull. The first question stays, both have to be in the report."""
    sand = lambda t: t.replace("loam_settled", "sand_dry")
    dart, plough = [(0.6 + i / 50, 0.6 + i / 50, "nose_up", 40) for i in range(10)], [(0.5, 2 + i / 10, "moved_120", 1200) for i in range(10)]
    scoop = [(0.1, 0.3 + i / 100, "moved_120", 1200) for i in range(10)]
    R, text, notes = compared(tmp_path, HEAD2 + sand(lines("dart", dart) + lines("plough", plough) + lines("scoop", scoop)))
    c = {q["other"]: q["numbers"][1]["winner"] for q in R["T2"]["compare"]}
    assert not notes and c == {"plough": "other", "scoop": "dart"}
    assert text.count("(main question 2)") == 2 and "Main question 2 has no answer" not in text
    assert "Main question 1 has no answer yet:** settled moist soil, dart against printed plough" in text and "Dart against one scoop" in text
    assert set(A.MAIN) == {("loam_settled", "low rope", "plough", 2), ("sand_dry", "low rope", "plough", 2), ("sand_dry", "low rope", "scoop", 2)}
    for t in (read("README.md"), read("protocols", "T2_pull_out.md")):
        assert "24 December 2026" in t and "whatever comes out" in t and "loose dry sand" in t


def test_all_limits_share_the_top_and_all_misses_share_zero(tmp_path):
    dart = [(4, 4, "limit", 20)] * 5 + [(4.1, 4.1, "limit", 20), (3.0, 3.0, "nose_up", 40)] + [("", "", "not_in", "")] * 2 + [("", "", "arms_short", "")]
    plough = [(0.8, 4.0, "limit", 300)] * 6 + [(0.9, 3.5, "moved_120", 1200)] * 4
    R, text, notes = compared(tmp_path, HEAD2 + lines("dart", dart) + lines("plough", plough))
    one, two = R["T2"]["compare"][0]["numbers"]
    assert not notes and one["at_top"] == [6, 0] and two["at_top"] == [6, 6] and one["zeros"] == two["zeros"] == [3, 0]
    # number 2 by hand: dart 6 at the top, one 3.0, three 0; plough 6 at the top, four 3.5. Pairs: 6 x (4 + 6 / 2) = 42 of 100
    assert two["test"]["more"] == near(0.42) and two["winner"] == "none" and "What it does not mean: that both are equally good" in text
    assert two["middle"] == [(two["top"],) * 2, (two["top"],) * 2] and "over 39.2 | over 39.2" in text
    # number 1: every dart pull with a number beats every plough pull: 70 of 100
    assert one["test"]["more"] == near(0.70)


def test_different_limits_the_lower_one_counts(tmp_path):
    dart, plough = [(3, 3, "limit", 20)] * 4, [(1, 3.9, "moved_120", 1200), (1, 3.6, "moved_120", 1200), (1, 3.2, "moved_120", 1200), (1, 2, "moved_120", 1200)]
    two = compared(tmp_path, HEAD2 + lines("dart", dart, 3) + lines("plough", plough, 4))[0]["T2"]["compare"][0]["numbers"][1]
    assert two["top"] == near(3 * 9.81) and two["at_top"] == [4, 3]             # 3.9 kg is not better than a dart that was stopped at 3 kg


def test_a_broken_dart_does_not_share_the_top(tmp_path):
    dart, plough = [(1, 1, "broke", 10)] + [(3, 3, "nose_up", 40)] * 3, [(2, 3.5, "moved_120", 1200)] * 4
    c = compared(tmp_path, HEAD2 + lines("dart", dart) + lines("plough", plough))[0]["T2"]["compare"][0]["numbers"][0]
    assert c["top"] is None and c["test"]["more"] == near(0.75)


def test_too_few_pulls_never_give_a_winner(tmp_path):
    R, text, _ = compared(tmp_path, HEAD2 + lines("dart", [(3, 3, "nose_up", 40), (3.1, 3.1, "nose_up", 40), (3.2, 3.2, "nose_up", 40)]) + lines("plough", [(1, 2, "moved_120", 1200)] * 3, day="2000-01-08"))
    assert R["T2"]["compare"][0]["numbers"][0]["winner"] == "too few" and "too few pulls to tell" in text and "not pulled on the same days" in text
    R, text, _ = compared(tmp_path, HEAD2 + lines("dart", [(3, 3, "nose_up", 40)] * 2) + lines("plough", [(1, 2, "moved_120", 1200)] * 9))
    assert "no test" in text


def test_old_files_with_one_number(tmp_path):
    """The old sheet had one number. It is number 2, and number 1 only when the anchor never moved more than 5 cm."""
    old = HEAD2.replace("peak5_kg,", "")
    row = lambda anchor, kg, mm: f"2000-01-01,1,loam_settled,{anchor},{'on' if anchor == 'dart' else 'none'},40,300,4,1,{kg},slid,{mm}\n"
    R, text, notes = compared(tmp_path, old + "".join(row("dart", 3 + i / 10, 30) for i in range(5)) + "".join(row("plain", 1 + i / 10, 45) for i in range(5)))
    g = R["T2"]["groups"][0]
    assert not notes and g["x"] == g["whole"]["x"] and len(g["x"]) == 5 and g["one_number"] == 5 and not g["two"]
    assert [n["winner"] for n in R["T2"]["compare"][0]["numbers"]] == ["dart", "dart"] and "one number only" in text and "stopped before 120 cm" in text
    R, text, notes = compared(tmp_path, old + "".join(row("dart", 3 + i / 10, 30) for i in range(5)) + "".join(row("plain", 1 + i / 10, 45 if i else 200) for i in range(5)))
    one, two = R["T2"]["compare"][0]["numbers"]
    assert one["not_known"] == [0, 1] and "test" not in one and two["winner"] == "dart" and "Leaving them out would cheat" in text


def test_two_numbers_that_cannot_be_are_named(tmp_path):
    R, text, notes = compared(tmp_path, HEAD2 + lines("dart", [(3, 2, "slid", 80), (2, 3, "slid", 30), (2, 3, "slid", 80)]))
    assert len(R["T2"]["groups"][0]["x"]) == 1 and len([n for n in notes if "NOT USED" in n]) == 2 and "higher than number 2" in notes[0] and "have to be the same" in notes[1]


def test_left_out_rows_are_counted_and_named(made):
    R, rows, notes, up = made[1]
    assert sum(len(g["x"]) for g in R["T2"]["groups"] if g["soil"] == "sand_dry" and g["anchor"] == "dart") == 10
    assert "the rope was caught under a stone" in A.report(R, rows, notes, up, [])[0]


def test_made_up_data_stay_out_of_the_real_folder(made, tmp_path):
    d, (R, rows, notes, up) = made
    assert up
    with pytest.raises(SystemExit):
        A.main(["--data", d, "--no-figures"])
    assert not os.path.exists(os.path.join(KIT, "results", "RESULTS.md")) or "MADE UP" not in read("results", "RESULTS.md")
    assert A.main(["--data", d, "--out", str(tmp_path), "--no-figures"]) == 0
    assert "MADE UP DATA. NOT MEASURED." in (tmp_path / "RESULTS.md").read_text(encoding="utf-8")
    json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))


def test_hand_laid_tries_are_never_called_landings(made):
    t, _ = A.table_114(made[1][0])
    assert "LAID DOWN BY HAND" in next(l for l in t if l.startswith("| 2a |"))


def test_figures(made, tmp_path):
    pytest.importorskip("matplotlib")
    R, rows, notes, up = made[1]
    assert A.figures(R, str(tmp_path), up) == ["T1_bite.png", "T2_pull.png", "T3_placed.png", "T4_distance.png", "T5_speed.png", "T6_winch.png", "T8_springs.png", "T9_stick.png"]


# ---- reading
def put(folder, name, text):
    (folder / name).write_text(text, encoding="utf-8")


HEAD = "soil_no;soil_kind;anchor;leg;rope_height_cm;rope_dist_cm;limit_kg;nr;peak_kg;stopped_by;left_out\n"


def test_semicolon_and_comma_numbers(tmp_path):
    put(tmp_path, "T2 sunday.csv", "\ufeff" + HEAD + "1;sand_dry;dart;on;40;300;4;1;1,75;slid;\n1;Dry sand;dart;on;40;300;4;2;1.85;slid;no\n")
    rows, notes, up = A.read_all(str(tmp_path))
    assert [r["peak_kg"] for r in rows["T2"]] == [1.75, 1.85] and rows["T2"][1]["soil_kind"] == "sand_dry" and not notes and not up


def test_impossible_and_missing_values_are_named_and_not_used(tmp_path):
    put(tmp_path, "T2.csv", HEAD + "1;sand_dry;dart;on;40;300;4;1;170;slid;\n1;sand_dry;dart;on;40;300;4;2;;slid;\n1;sand_dry;dart;on;40;300;4;3;;not_in;\n1;sand_dry;dart;on;40;300;4;4;1.7;jumped;\n1;sand_dry;dart;on;40;300;4;5;;arms_short;\n")
    rows, notes, _ = A.read_all(str(tmp_path))
    assert [q["stopped_by"] for q in rows["T2"]] == ["not_in", "arms_short"]
    assert len([n for n in notes if "NOT USED" in n]) == 3 and "line 2" in notes[0]


def test_json_of_the_page_and_no_double_rows(tmp_path):
    row = dict(soil_no="1", soil_kind="sand_dry", anchor="dart", leg="on", rope_height_cm="40", rope_dist_cm="300", limit_kg="4", nr="1", peak_kg="1.7", stopped_by="slid", left_out="no", row_id="a1")
    put(tmp_path, "all.json", json.dumps(dict(kit="grappstar_testkit", rows=dict(T2=[row]))))
    put(tmp_path, "T2.csv", ",".join(row) + "\n" + ",".join(row.values()) + "\n")
    put(tmp_path, "other.json", "[1]")
    rows, notes, _ = A.read_all(str(tmp_path))
    assert len(rows["T2"]) == 1 and len(notes) == 1 and "other.json" in notes[0]


def test_empty_folder(tmp_path):
    R, rows, notes, up = A.analyse(str(tmp_path))
    text, filled = A.report(R, rows, notes, up, [])
    assert not filled and "Nothing yet" in text and "| 4a |  |  |  |  |  |" in text


def test_every_test_alone(made, tmp_path):
    """One test without the others has to work: nobody does all ten at once."""
    for p in glob.glob(os.path.join(made[0], "*.csv")):
        d = tmp_path / os.path.basename(p)[8:10]
        d.mkdir()
        (d / os.path.basename(p)).write_bytes(open(p, "rb").read())
        A.report(*A.analyse(str(d)), [])


def test_one_try_only(made, tmp_path):
    for p in glob.glob(os.path.join(made[0], "*.csv")):
        l = open(p, encoding="utf-8").read().splitlines()
        for i in range(1, len(l)):
            put(tmp_path, os.path.basename(p), l[0] + "\n" + l[i] + "\n")
            A.report(*A.analyse(str(tmp_path)), [])
        os.remove(tmp_path / os.path.basename(p))


# ---- the parts of the kit fit together
def test_templates_page_and_schema_are_the_same():
    for t in SC["tests"]:
        want = (["part"] if t["parts"] else []) + [c["name"] for c in t["columns"]]
        assert next(csv.reader(open(os.path.join(KIT, "templates", t["file"] + ".csv"), encoding="utf-8-sig"))) == want
        for c in want:
            assert f"`{c}`" in read("templates", "COLUMNS.md")
    page = read("enter.html")
    assert json.dumps(SC, ensure_ascii=False, separators=(",", ":")) in page or all(f'"{c["name"]}"' in page for t in SC["tests"] for c in t["columns"])
    assert not re.search(r"(src|href)\s*=\s*[\"']?https?:|fetch\(|XMLHttp|@import", page)                      # really offline


def test_the_page_is_built_from_its_sources():
    sys.path.insert(0, os.path.join(KIT, "tools"))
    import make_sheets as S
    page = read("enter.html")
    assert S.enter_html(SC) == page, "run tools/make_sheets.py"
    assert page.index("<title>") < page.index('name="claude:search"') < page.index("<style>")
    P = S.predictions()                                                            # what the page promises is what analyse.py promises
    for k in ("pull_n", "stick_n", "speed", "range_rope", "range_free"):
        assert P["MODEL"][k] == A.MODEL[k]


def test_sums_of_the_page():
    from shutil import which
    if not which("node"):
        pytest.skip("node is missing")
    r = subprocess.run(["node", os.path.join(HERE, "enter_sums_test.js")], capture_output=True, text=True, env=dict(os.environ, PYTHON=sys.executable))
    assert r.returncode == 0, r.stderr[-1500:]


def test_check_code_names_a_changed_file(tmp_path):
    rows = {"T9": [dict(date="2000-01-01", soil_no="1", soil_kind="bed_dug", stick_mm="20", deep_mm="100", limit_kg="20", nr=str(i), peak_kg="1." + str(i), stopped_by="moved", left_out="no", changed="", note="MADE UP", row_id=str(i)) for i in range(1, 4)]}
    d = dict(kit="grappstar_testkit", check=A.check_code(rows), rows=rows)
    put(tmp_path, "a.json", json.dumps(d))
    assert not [n for n in A.analyse(str(tmp_path))[2] if "check code" in n]
    rows["T9"][1].update(peak_kg="1.9", changed="2000-01-02 10:00 peak_kg was 1.2")
    put(tmp_path, "a.json", json.dumps(d))
    notes = A.analyse(str(tmp_path))[2]
    assert [n for n in notes if "check code" in n] and [n for n in notes if "put right after it was saved, 2000-01-02 10:00 peak_kg was 1.2" in n]


# ---- the small tests
def small(tmp_path, tid, rows):
    json.dump(dict(kit="grappstar_testkit", rows={tid: [dict(dict(date="2000-01-01", nr=str(i + 1), left_out="no", row_id=str(i)), **r) for i, r in enumerate(rows)]}), open(tmp_path / "x.json", "w"))
    return A.analyse(str(tmp_path))[0][tid]


def cups(shape, g, how="dug", material="salt", extra="none"):
    return [dict(material=material, tin_l="30", tin_w="20", tin_d="5", shape=shape, extra=extra, guess="100", cup_g=str(x), how=how) for x in g]


@pytest.mark.parametrize("g, how, material, want", [((150, 160), "dug", "salt", "few"), ((150, 160, 170), "dug", "salt", "digs"), ((40, 45, 50), "dug", "salt", "weak"), ((10, 12, 15), "dug", "salt", "slides"),
                                                    ((90, 95, 99), "slid", "salt", "slides"), ((65, 65, 65), "dug", "sand", "weak"), ((50, 50, 50), "dug", "sugar", "digs")])
def test_verdicts_of_the_kitchen_table(tmp_path, g, how, material, want):
    assert small(tmp_path, "S1", cups("scoop", g, how, material))[0]["shapes"][0]["verdict"] == want


def test_the_kitchen_table_calculates_up(tmp_path):
    a = small(tmp_path, "S1", cups("scoop", (180, 192, 200), material="sand") + cups("small", (80, 80, 80), material="sand") + cups("plough", (96, 96, 96), material="sand"))[0]
    assert a["big_kg"] == near(192 / 1.2 / 30) and a["cubed"] == near(2.4) and a["plough_over"] == near(0.5)
    assert small(tmp_path, "S1", cups("scoop", (180, 192, 200), material="rice"))[0]["big_kg"] is None


def bites(ground, push, lean, depths, part="first", wet="moist"):
    return [dict(wet=wet, part=part, dents="two", ground=ground, push_g=str(push), lean_deg=str(lean), guess="1", mm10="0", mm40=str(d), going="yes" if d > 20 else "") for d in depths]


@pytest.mark.parametrize("a, flat, one, bed, door", [((30, 30, 3), (30, 30, 3), (30,) * 3, (30,) * 3, "yes"), ((30, 3, 3), (30,) * 3, (30,) * 3, (30,) * 3, "half"), ((3,) * 3, (3,) * 3, (3,) * 3, (3,) * 3, "no"),
                                                     ((3,) * 3, (3,) * 3, (3,) * 3, (3, 3, 10), "half"), ((3,) * 3, (3,) * 3, (3,) * 3, (3, 3), "few"), ((30,) * 3, (30,) * 2, (30,) * 3, (30,) * 3, "few"), ((30,) * 3, (30,) * 3, (3,) * 3, (3,) * 3, "check")])
def test_the_three_doors(tmp_path, a, flat, one, bed, door):
    assert small(tmp_path, "S2", [dict(q, turned="wrong") for q in bites("ordinary", 150, 45, (2, 3, 4))] + bites("ordinary", 150, 45, a) + bites("ordinary", 150, 20, flat) + bites("ordinary", 1000, 45, one) + bites("bed", 1000, 45, bed))["door"] == door


def test_no_half_while_a_line_of_ordinary_ground_is_open(tmp_path):
    """page 5 of the thin folder, in this order: YES, NO, a line of ordinary ground still empty: no door yet, else HALF"""
    wrong = lambda d: [dict(q, turned="wrong") for q in bites("ordinary", 150, 45, (d,) * 3)]; say = lambda *L: small(tmp_path, "S2", sum(L, []))["door"]; a, b, c = (lambda d: bites("ordinary", 150, 45, (d,) * 3)), (lambda d: bites("ordinary", 150, 20, (d,) * 3)), (lambda d: bites("ordinary", 1000, 45, (d,) * 3))
    assert say(a(30), b(30), wrong(3)) == "yes" and say(c(3), bites("bed", 1000, 45, (3,) * 3)) == "no"                       # these two do not wait for the rest
    H = [a(12), b(12), c(30), wrong(3)]; assert say(*H) == "half"
    for k in range(4): assert say(*[q[:2] if i == k else q for i, q in enumerate(H)]) == "few", k
    assert say(a(30), b(30), wrong(28)) == "few" and say(a(30), b(30), c(30), wrong(28)) == "hand"


@pytest.mark.parametrize("ordinary, bed, door", [("dry", "dry", "dry"), ("", "", "ask"), ("dry", "moist", "no"), ("watered", "dry", "no")])
def test_no_door_no_from_dry_ground_alone(tmp_path, ordinary, bed, door):
    r = [dict(q, turned="wrong") for q in bites("ordinary", 150, 45, (2, 3, 4))] + [q for push, lean in ((150, 45), (150, 20), (1000, 45)) for q in bites("ordinary", push, lean, (3,) * 3, wet=ordinary)]
    assert small(tmp_path, "S2", r + bites("bed", 1000, 45, (3,) * 3, wet=bed))["door"] == door


@pytest.mark.parametrize("wrong, door", [((), "few"), ((25, 26, 27), "hand"), ((19, 20, 21), "yes"), ((3, 3), "few")])
def test_a_yes_needs_the_thread_and_not_the_hand(tmp_path, wrong, door):
    r = bites("ordinary", 150, 45, (30,) * 3) + bites("ordinary", 150, 20, (30,) * 3) + bites("ordinary", 1000, 45, (30,) * 3) + bites("bed", 1000, 45, (30,) * 3) + [dict(q, turned="wrong") for q in bites("ordinary", 150, 45, wrong)]
    assert small(tmp_path, "S2", r)["door"] == door


def test_spoiled_tries_are_counted_the_other_way_too(tmp_path):
    ok, bad = cups("scoop", (150, 160, 170)), [dict(q, left_out="yes", why_left_out="x", spoiled_when="after") for q in cups("scoop", (5, 6, 7, 8), "slid")]
    early = [dict(cups("scoop", ("",))[0], how="", left_out="yes", why_left_out="slipped", spoiled_when="before")]
    small(tmp_path, "S1", ok + bad + early)
    R, rows, notes, up = A.analyse(str(tmp_path))
    assert R["ends"] == {"without": {"S1|salt|scoop|none": "digs"}, "with": {"S1|salt|scoop|none": "slides"}} and A.changed_by_spoiled(R["ends"]) == ["S1|salt|scoop|none"]
    text = A.report(R, rows, notes, up, [])[0]
    assert "**5 spoiled tries, 4 of them marked after the number was seen**" in text and "OPEN" in text and not any("NOT USED" in n for n in notes)
    small(tmp_path, "S1", ok + early)
    assert "No answer changes" in A.report(*A.analyse(str(tmp_path)), [])[0]


def test_a_spoiled_pull_without_a_number_that_needs_none(tmp_path):
    """the drill never went in: no kilos, and that is a whole result. It has to count when the spoiled ones are counted too"""
    r = [dict(anchor="dart", leg="on", soil_no="1", soil_kind="bed_dug", rope_height_cm="40", rope_dist_cm="400", limit_kg="4", nr=str(i), stopped_by="not_in", left_out="yes" if i > 2 else "no", why_left_out="x") for i in range(1, 6)]
    small(tmp_path, "T2", r)
    rows = A.read_all(str(tmp_path))[0]["T2"]
    assert len(rows) == 5 and not any(q.get("incomplete") for q in rows)


def test_a_drill_that_stopped_past_2_cm_is_no_yes():
    assert [A.bite_of(q) for q in (dict(mm10=25.0, going="yes"), dict(mm10=25.0, going="no"), dict(mm10=20.0, mm20=20.0, mm40=20.0, going="yes"), dict(mm10=3.0), dict(mm10=3.0, mm20=4.0, mm40=9.0))] == ["yes", "between", "between", "between", "no"]


@pytest.mark.parametrize("short, long, want", [((3, 3), (), "few"), ((3, 2.5, 1), (), "slide"), ((3, 2.4, 1), (), "long"), ((1, 1, 1), (3, 3, 2.5), "slide_long"), ((1, 1, 1), (3, 3, 2.4), "stop")])
def test_the_small_screw(tmp_path, short, long, want):
    rows = [dict(soil_no="1", soil_kind="loam_settled", rover_kg="3", tip=t, guess="3", depth_cm="8", stopped="stood", peak_kg=str(x), ended="moved") for t, l in (("short", short), ("long", long)) for x in l]
    assert small(tmp_path, "S3", rows)[0]["next"] == want


@pytest.mark.parametrize("rover, short, long, want", [("5", (3, 3, 3), (), "stop"), ("5", (4, 4.5, 1), (), "slide"), ("", (3, 3, 3), (), "stop"), ("5", (3, 3, 3), (3, 3, 3), "stop"), ("2", (1.8, 1.9, 0), (), "slide"), ("2", (1, 1, 1), (1.8, 1.8, 2), "slide_long")])
def test_push_and_mark_of_the_small_screw_belong_together(tmp_path, rover, short, long, want):
    """1.5 kg of push is a 5 kg rover, and that one has to be held with 4 kg, not with 2.5"""
    rows = [dict(soil_no="1", soil_kind="loam_settled", rover_kg=rover, tip=t, guess="3", depth_cm="8", stopped="stood", peak_kg=str(x), ended="moved") for t, l in (("short", short), ("long", long)) for x in l]
    assert small(tmp_path, "S3", rows)[0]["next"] == want


def hour(**k):
    return [dict(soil_no="1", soil_kind="loam_settled", press_kg=p, hole=h, nr=str(i + 1), guess="3", depth_cm="4", line="loose", turning_g="90", key="off", peak_kg=str(x), ended="moved") for (p, h), l in ((("0.6", "no"), k["a"]), (("0.9", "no"), k["b"]), (("1.5", "no"), (1, 1, 1)), (("0.9", "yes"), k["c"])) for i, x in enumerate(l)]


@pytest.mark.parametrize("a, b, c, want", [((0, 0, 0), (0, 0), (3, 3, 3), "few"), ((0, 0, 0), (2.5, 3, 0), (0, 0, 0), "ten"), ((1.8, 2, 0), (0, 0, 0), (0, 0, 0), "ten"), ((0, 0, 0), (3,) * 11 + (0, 0), (0, 0, 0), "go"), ((0, 0, 0), (3,) * 10 + (0, 0, 0), (0, 0, 0), "cannot"),
                                           ((0, 0, 0), (0, 0, 0), (3, 3, 0), "ten"), ((0, 0, 0), (0, 0, 0), (3,) * 11 + (0, 0), "hole"), ((0, 0, 0), (0, 0, 0), (3,) * 9 + (0,) * 4, "nohole"), ((0, 0, 0), (1, 1, 2), (0, 0, 3), "drop"), ((0, 0, 0), (1.5, 2.4, 0), (0, 0, 0), "wheel"), ((0, 0, 0), (0, 2, 3), (0, 0, 0), "mixed")])
def test_the_first_hour(tmp_path, a, b, c, want):
    assert small(tmp_path, "S5", hour(a=a, b=b, c=c))[0]["next"] == want


@pytest.mark.parametrize("yes, n, want", [(9, 9, "few"), (5, 10, "dead"), (6, 10, "again"), (7, 10, "again"), (8, 10, "passed")])
def test_the_ten_drops(tmp_path, yes, n, want):
    assert small(tmp_path, "S6", [dict(ground="sand", nr=str(i + 1), guess="6", nose="yes" if i < yes else "no") for i in range(n)])["verdict"] == want


@pytest.mark.parametrize("ratio, want", [((2,) * 7, "few"), ((2.1,) * 7 + (0.9,), "two"), ((1.5,) * 8, "helps"), ((1.1,) * 8, "low"), ((1.4,) * 5 + (0.9,) * 3, "more"), (((1.4,) * 5 + (0.9,) * 3) * 2, "open"), ((2,) * 5 + (0.9,) * 3, "open")])
def test_the_wheel_test(tmp_path, ratio, want):
    rows = [dict(material="salt", friction_g="85", wheels=k, round=str(i + 1), nr=str(i + 1), guess="9", cup_g=str(round(100 * (x if k == "blocked" else 1)))) for i, x in enumerate(ratio) for k in ("turning", "blocked")]
    a = small(tmp_path, "S7", rows)[0]
    assert a["verdict"] == want and a["share"] == near(100 / (185 * 1.7 ** 0.5))


@pytest.mark.parametrize("a, b, want", [(7, 8, "passed"), (7, 7, "dead"), (6, 9, "passed"), (6, 8, "dead")])
def test_twenty_drops(tmp_path, a, b, want):
    assert small(tmp_path, "S6", [dict(ground="sand", nr=str(i + 1), guess="6", nose="yes" if i < a or 10 <= i < 10 + b else "no") for i in range(20)])["verdict"] == want


@pytest.mark.parametrize("pairs, want", [([(1, 8)] * 2, "few"), ([(1, 8)] * 4, "few"), ([(1, 8)] * 5, "helps"), ([(8, 1)] * 3 + [(1, 8)] * 2, "wrong"), ([(1, 8)] * 4 + [(5, 5)], "open"), ([(9, 11)] * 5, "easy"), ([(1, 8)] * 5 + [(9, 1)] * 5, "helps")])
def test_ribs(tmp_path, pairs, want):
    rows = [dict(wheels=k, round=str(i + 1), nr=str(i + 1), guess="3", way_cm=str(x)) for i, p in enumerate(pairs) for k, x in zip(("smooth", "ribs"), p)]
    assert small(tmp_path, "S8", rows)["verdict"] == want


@pytest.mark.parametrize("k, want", [(dict(air30=8), "strong"), (dict(air30=7), "few"), (dict(air30=7, hand=8), "lies"), (dict(air30=7, hand=7), "few"), (dict(air30=7, hand=7, coins=8), "weak"), (dict(air30=7, hand=7, coins=7), "no"), (dict(hand=10), "few"), (dict(air100=10), "few")])
def test_does_the_small_scoop_bite(tmp_path, k, want):
    rows = [dict(material="salt", start=s, nr=str(i + 1), guess="5", bite="yes" if i < n else "slid") for s, n in k.items() for i in range(10)]
    assert small(tmp_path, "S9", rows)[0]["next"] == want


@pytest.mark.parametrize("k, want, say", [(["y" * 8], "strong", "8 of 8 bitten so far, that is enough"), (["y" * 7], "few", "7 of 7 bitten so far, still open"), (["nnn"], "few", "0 of 3 bitten. 3 misses, 8 of 10 cannot be reached"), (["yyyynyyn"], "few", "6 of 8 bitten so far, still open"),
                                          (["nyyyyyyyny"], "strong", "8 of 10 bitten"), (["nnn", "yyyyyyynny"], "lies", "8 of 10 bitten"), (["nnn", "nnyn", "yyyyyyyy"], "weak", "8 of 8 bitten so far, that is enough"), (["nnn", "nnn", "nn"], "few", "0 of 2 bitten so far, still open"), (["nnn"] * 3, "no", "0 of 3 bitten. 3 misses, 8 of 10 cannot be reached")])
def test_a_line_of_drops_ends_early(tmp_path, k, want, say):
    rows = [dict(material="salt", start=s, nr=str(i + 1), guess="5", bite="yes" if c == "y" else "slid") for s, l in zip(("air30", "hand", "coins"), k) for i, c in enumerate(l)]
    a = small(tmp_path, "S9", rows)[0]
    assert a["next"] == want and next(q["say"] for q in a["lines"] if q["start"] == a["row"] or len(k) == 1) == say


def test_stopping_early_never_changes_the_answer():
    """all 1024 rows of ten: cut off where the page says stop, the answer is that of all ten"""
    for m in range(1024):
        l = [dict(material="salt", start="air30", nr=i + 1, bite="yes" if m >> i & 1 else "slid", date="2000-01-01", left_out="no") for i in range(10)]
        cut = next(n for n in range(1, 11) if A.do_s9(l[:n])[0]["lines"][0]["over"])
        assert (A.do_s9(l[:cut])[0]["next"], A.do_s9(l[:cut])[0]["row"]) == (A.do_s9(l)[0]["next"], A.do_s9(l)[0]["row"])


def test_a_spoiled_pull_takes_its_whole_round_with_it(tmp_path):
    rows = [dict(material="salt", wheels=k, round=str(i), nr=str(i), guess="9", cup_g="200" if k == "blocked" else "100") for i in range(1, 9) for k in ("turning", "blocked")]
    rows[0].update(left_out="yes", why_left_out="x", spoiled_when="after")
    assert small(tmp_path, "S7", rows)[0]["verdict"] == "few" and small(tmp_path, "S7", rows + [dict(r, round="9", left_out="") for r in rows[2:4]])[0]["used"] == 8


@pytest.mark.parametrize("tied, free, want", [((0,), ((50, 2),) * 4, "few"), ((0,), ((50, 2),) * 4 + ((10, 2),), "works"), ((0,), ((50, 2),) * 3 + ((50, 12), (10, 0)), "open"), ((0,), ((40, 9),) * 2 + ((39, 0),) * 3, "fails"),
                                              ((3,), ((50, 2),) * 5, "cure"), ((3, 1), ((50, 2),) * 5, "works"), ((0,), ((50, 2),) * 8 + ((0, 0),) * 2, "works")])
def test_the_winch_rescue(tmp_path, tied, free, want):
    rows = [dict(soil_no="1", soil_kind="bed_dug", kind=k, guess="2", peak_kg="1.5", cart_cm=str(c), slip_cm=str(s), gave="nothing") for k, c, s in [("tied", c, 0) for c in tied] + [("free", c, s) for c, s in free]]
    assert small(tmp_path, "S4", rows)[0]["verdict"] == want


def test_the_text_comes_back_from_a_chat(tmp_path):
    kit = dict(kit="grappstar_testkit", rows=dict(S1=[dict(r, row_id=str(i), note='a "{" in it') for i, r in enumerate(cups("scoop", (150, 160, 170)))], S99=[dict(nr="1")]))
    kit["check"] = A.check_code(kit["rows"])
    put(tmp_path, "chat.txt", "Hello {you}, my numbers:\n```json\n" + json.dumps(kit, indent=1) + "\n```\nIs that good?")
    put(tmp_path, "words.txt", "no numbers here")
    R, rows, notes, _ = A.analyse(str(tmp_path))
    assert R["S1"][0]["shapes"][0]["verdict"] == "digs" and not any("check code" in n for n in notes) and any("S99" in n and "NOT READ" in n for n in notes)


def test_small_predictions_are_those_of_the_sheets():
    d = os.path.join(KIT, "..", "docs", "next_version")
    if not os.path.isdir(d):
        pytest.skip("only the test kit is here")
    p = json.load(open(os.path.join(d, "table_test", "prediction_table.json"), encoding="utf-8"))
    for k, n in dict(scoop="scoop", plough="plough", plate="plate", block="block with 50 g of coins", small="small scoop", flat="flat scoop").items():
        assert list(A.SMALL["cup"][k]) == p[n]
    assert [A.SMALL["grains"][k] for k in ("sand", "sugar", "rice")] == [p["other_materials_times"][k] for k in ("dry sand", "sugar", "rice")]
    b = open(os.path.join(d, "drill_bite", "BITE_TEST.md"), encoding="utf-8").read()
    on_sheet = re.findall(r"\| (\d to \d of 3) \|", b)
    assert b.index("| **Ordinary ground**") < b.index("| **Bed,**") and len(on_sheet) == 7          # the sheet starts with ordinary ground, the list in analyse.py with the bed
    # since 24 December the sheet has three tries turned the WRONG way in place of ordinary ground at 300 g; analyse.py still knows that push, the phone page shows that line only when somebody typed it
    assert re.search(r"\| 150 g, \*\*WRONG way\*\* \|.*\| 0 of 3 \|", b)
    bite = [f"{x} to {y} of 3" for x, y in A.SMALL["bite"].values()]
    assert bite[:4] + [bite[4]] + bite[6:] == on_sheet[3:] + on_sheet[:3]
    h = open(os.path.join(d, "set_before", "machine", "FIRST_HOUR.md"), encoding="utf-8").read()
    assert all(f"{k[:3]} kg {v} cm" in h.replace("goes ", "").replace(" deep", "") for k, v in A.SMALL["hour_depth_cm"].items() if v) and "2 of 3** at 0.9 kg hold **2.5 kg**" in h and "8 of 10 hold it: go on" in h and "Stop at 3 kg" in h and "200 g is the limit" in h
    s = open(os.path.join(d, "set_before", "TEST_SHEET.md"), encoding="utf-8").read()
    assert "0.6 kg for a 2 kg rover, 0.9 kg for 3 kg, 1.5 kg for 5 kg" in s and "For 2 kg it is 1.8 kg. A 5 kg rover would need 4 kg" in s and "2.5 kg: passed" in s and "0.4 (0 to 1.5) / 0.9 (0.2 to 3+)" in s and "1.0 (0.2 to 5) / 2.4 (0.6 to 3+)" in s
    r = open(os.path.join(d, "wheels_first", "rib_ring", "RIB_RING.md"), encoding="utf-8").read()
    assert "smooth 0 to 4 cm, ribs 6 to 10" in r and "Fewer than 5 pairs: no answer yet, go on." in r and "good sign" not in r and "Both come 8 cm or more: too easy" in r and "We expect ribs farther in 5 of 5" in r
    w = open(os.path.join(d, "which_way", "DOES_IT_DIG_IN.md"), encoding="utf-8").read().replace("*", "")
    assert "6 of 10 from 30 cm (2 to 9)" in w and "A: 8 or more: print the big one" in w
    q = open(os.path.join(d, "one_scoop", "make_sheet.py"), encoding="utf-8").read()
    assert "7 of 10" in q and "8 or more: passed. 5 or fewer: dead.</b> 6 or 7: ten more drops, and 15 of all 20 must be a yes. Fewer: dead." in q


def test_committed_made_up_files_are_marked_and_fresh(made):
    names = sorted(os.listdir(os.path.join(HERE, "made_up")))
    assert len(names) == 19 and all(n.startswith("MADE_UP_") for n in names)
    for n in names:
        assert read("tests", "made_up", n) == open(os.path.join(made[0], n), encoding="utf-8").read()
        assert all("MADE UP" in l for l in read("tests", "made_up", n).splitlines()[1:])


def test_no_made_up_data_in_the_data_folder():
    for p in glob.glob(os.path.join(KIT, "data", "*.csv")) + glob.glob(os.path.join(KIT, "data", "*.json")):
        assert "MADE UP" not in open(p, encoding="utf-8", errors="replace").read().upper()


def test_words():
    for p in glob.glob(os.path.join(KIT, "protocols", "*.md")) + glob.glob(os.path.join(KIT, "*.md")) + glob.glob(os.path.join(KIT, "templates", "*.md")) + [os.path.join(KIT, "enter.html")]:
        s = open(p, encoding="utf-8").read()
        assert "\u2014" not in s and "\u2013" not in s, p
        assert not re.search(r"@\w+\.\w+|\bthe first\b[^.]{0,20}\bever\b", s), p


def test_pdfs():
    from shutil import which
    if not which("pdfinfo"):
        pytest.skip("pdfinfo is missing")
    for p in glob.glob(os.path.join(KIT, "protocols", "*.pdf")):
        s = subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout
        assert int(re.search(r"Pages:\s+(\d+)", s)[1]) == (20 if "ALL" in p else 2), p
        text = subprocess.run(["pdftotext", p, "-"], capture_output=True, text=True).stdout
        assert "free on this page" not in text and "\u2014" not in text, p
