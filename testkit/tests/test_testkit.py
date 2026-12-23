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


def test_fisher_and_welch():
    assert A.fisher(3, 1, 1, 3) == near(0.4857)                              # the tea test: 34 / 70
    w = A.welch([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
    assert w["diff"] == -3 and w["dof"] == near(5.882) and w["p"] == near(0.1075, 0.01)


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
    assert [round(d[k]["at_34"]["v_muzzle"] if k else d["at_34"]["v_muzzle"], 2) for k in ("one_spring", "two_springs", "")] == [3.85, 6.07, 7.28]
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
    assert "**Its limit is 4 kg.**" in read("protocols", "T2_pull_out.md")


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
    lo, hi = g["sand_dry", "dart"]["size"]["ci"]
    assert lo < T["sand_n"] < hi
    assert g["sand_dry", "dart"]["x"] and max(g["loam_settled", "dart"]["x"]) < 4.0 * 9.81               # 4 kg shown is a little less in truth
    s = R["T7"][0]
    assert s["water"] == near(T["water"], 0.01) and s["density"] == near(T["density"], 0.01) and s["texture"] == "loam"


def test_held_pulls_are_never_a_plain_mean(made):
    R, rows, notes, up = made[1]
    g = next(g for g in R["T2"]["groups"] if g["soil"] == "loam_settled")
    assert any(g["held"]) and "tolerance" not in g and g["want"]["verdict"].startswith("inside") and g["want"]["reach"] < 40
    assert g["fail"]["k"] == 2 and g["short"] == 1 and len(g["x"]) == 8                     # never went in, and arms not down: failures without a force
    assert A.inside_words(g) == f"{8 - sum(g['held'])} of 8, {sum(g['held'])} not known"
    t, _ = A.table_114(R)
    row = next(l for l in t if l.startswith("| 4a |"))
    assert "at least" in row and "not known" in row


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


def test_committed_made_up_files_are_marked_and_fresh(made):
    names = sorted(os.listdir(os.path.join(HERE, "made_up")))
    assert len(names) == 10 and all(n.startswith("MADE_UP_") for n in names)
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
