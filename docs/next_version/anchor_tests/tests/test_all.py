"""python -m pytest -q docs/next_version/anchor_tests/tests      All pulls in here are invented."""
import json, math, os, re, shutil, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); sys.path.insert(0, K)
import garden_analyse as A
P = json.load(open(K + "/prediction.json"))
HEAD = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n"
def table(tmp_path, rows, head=HEAD): f = tmp_path / "t.csv"; f.write_text(head + "\n".join(rows)); return str(f)
def pulls(kgs, end="out", piece="thick stick", soil="dug bed"): return [dict(round=i, soil=soil, piece=piece, kg=k, first=k, late=0, end=end, note="") for i, k in enumerate(kgs, 1)]

def test_invented_file_is_marked_everywhere(tmp_path):
    f = shutil.copy(H + "/INVENTED_pulls.csv", tmp_path / "x.csv"); A.main(str(f)); assert "INVENTED" in (tmp_path / "x_result.txt").read_text(); assert (tmp_path / "x_chart.png").stat().st_size > 20000
def test_real_file_is_not_marked(tmp_path): assert A.read(table(tmp_path, ["dug bed,1,thick stick,2.0,,out,"]))[1] is False
def test_comma_as_decimal_point(tmp_path): assert A.read(table(tmp_path, ['dug bed,1,thick stick,"2,5",,out,']))[0][0]["kg"] == 2.5
def test_unused_lines_are_skipped(tmp_path): assert A.read(K + "/empty_table.csv")[0] == []
@pytest.mark.parametrize("row", ["moon,1,plate,2,,out,", "dug bed,1,spoon,2,,out,", "dug bed,1,plate,200,,out,", "dug bed,1,plate,2,,maybe,", "dug bed,x,plate,2,,out,", "dug bed,1,plate,,,out,", "dug bed,1,plate,0,,out,"])
def test_wrong_lines_are_named(tmp_path, row):
    with pytest.raises(ValueError, match="line 2"): A.read(table(tmp_path, [row]))
def test_same_piece_twice_in_a_round(tmp_path):
    with pytest.raises(ValueError, match="twice"): A.read(table(tmp_path, ["dug bed,1,plate,2,,out,", "dug bed,1,plate,3,,out,"]))
def test_stone_then_a_new_try_is_fine(tmp_path): assert len(A.read(table(tmp_path, ["dug bed,1,plate,,,stone,", "dug bed,1,plate,3,,out,"]))[0]) == 2

def test_plough_is_judged_after_60_cm(tmp_path):
    p = A.read(table(tmp_path, ["dug bed,1,flat plough,0.4,1.3,out,", "dug bed,2,flat plough,0.4,0,out,", "dug bed,1,thick stick,2,0,out,"]))[0]; assert [q["kg"] for q in p] == [1.3, 0, 2]
def test_plough_without_the_late_number_is_refused(tmp_path):
    with pytest.raises(ValueError, match="60 to 120"): A.read(table(tmp_path, ["dug bed,1,flat plough,0.4,,out,"]))
def test_both_numbers_are_told():
    P1 = [dict(p, first=1., late=2.) for p in pulls([2.] * 12, piece="flat plough")] + pulls([3.] * 12, piece="long screw"); t = A.report(P1, P, False); assert "first 5 cm 1.00 against 3.00 kg, after 60 cm 2.00 against 0.00 kg" in t
def test_long_screws():
    c = json.load(open(K + "/checks.json")); s = c["slicer_long_screws"]; assert not s["supports"] and not s["warnings"] and not s["errors"]
    for q in c["long_screws"].values(): assert q["closed"] and q["bodies"] == 1 and q["starts_in_the_air"] == 0
    for q in P["long_screw_strength"].values(): assert q["with_rod_pair_kg"] > 8 and q["rod_MPa_at_4_kg"] < 235 and q["alone_pair_kg"] > 1.5      # the guide: 4 kg with the rod, 1.5 kg without
def test_long_screw_has_the_fork_teams_thread():
    import numpy as np, trimesh
    f = K + "/../anchor_b/stl/test_screw_right.stl"
    if not os.path.exists(f): pytest.skip("anchor_b is not on this branch")
    b = trimesh.load(f); a = trimesh.load(K + "/stl/long_screw_right.stl"); top = a.bounds[1, 2]
    for d in range(30, 100, 6):
        u = a.section(plane_origin=[0, 0, top - d], plane_normal=[0, 0, 1]).vertices; v = b.section(plane_origin=[d, 0, 0], plane_normal=[1, 0, 0]).vertices; assert abs(np.hypot(u[:, 0], u[:, 1]).max() - np.hypot(v[:, 1], v[:, 2]).max()) < .3, d
Q = P["pieces"]["thick_stick"]["bed_dug"]
def test_sums_can_be_proved_wrong():
    assert "holds less" in A.verdict(pulls([Q["low"] / 9.81 * .8] * 5), Q); assert "holds more" in A.verdict(pulls([Q["high"] / 9.81 * 1.2] * 5), Q); assert "inside" in A.verdict(pulls([Q["best"] / 9.81] * 5), Q); assert "too few" in A.verdict(pulls([9.] * 4), Q)
def test_limit_never_counts_as_too_weak(): assert "limit" in A.verdict(pulls([.2] * 5, "limit"), Q); assert "holds more" in A.verdict(pulls([15.] * 5, "limit"), Q)
def test_ratio_against_scipy():
    from scipy import stats
    a, b = [3., 3.4, 2.9, 4.1, 3.3, 3.8] * 2, [2., 2.5, 2.2, 2.6, 2.1, 3., 2.4, 2.3, 2.7, 2.2, 2.6, 2.9]; c = A.compare(pulls(a, piece="long screw") + pulls(b, piece="wide screw"), "long screw", "wide screw"); d = [math.log(x / y) for x, y in zip(a, b)]
    ci = stats.ttest_1samp(d, 0).confidence_interval(.95); assert c["low"] == pytest.approx(math.exp(ci.low), rel=1e-3) and c["high"] == pytest.approx(math.exp(ci.high), rel=1e-3)
def test_limits_are_left_out_and_said(): x = pulls([3.] * 5, piece="long screw") + pulls([2., 2.1, 2.2, 1.9], piece="wide screw"); x[0]["end"] = "limit"; c = A.compare(x, "long screw", "wide screw"); assert c == dict(rounds=3, lost=1)

def test_drill_and_thin_stick_stop_at_the_same_weight():
    x = pulls([3.] * 12, piece="dart's drill") + pulls([3.] * 11 + [6.5], piece="thin stick"); c = A.compare(x, "dart's drill", "thin stick"); assert c["rounds"] == 11 and c["lost"] == 1 and c["ratio"] == pytest.approx(1)
def test_empty_table_has_the_rounds_of_the_guide():
    import csv; R = {}
    for r in csv.DictReader(open(K + "/empty_table.csv")): R.setdefault(int(r["round"]), []).append(r["piece"])
    assert all(sorted(R[i]) == ["long screw", "middle stick"] + ["stick in screw hole"] * (i > 10) + ["thick stick"] for i in range(1, 13)); assert not {13, 14, 15} & set(R); assert all(sorted(R[i]) == ["dart's drill", "long screw"] + ["tent peg"] * (i < 21) + ["thin stick", "wide screw"] for i in range(16, 26))
def test_prediction_is_complete_and_in_order():
    for n in [*A.PIECES.values(), *A.EXTRAS.values()]:
        for s in A.SOILS.values(): q = P["pieces"][n][s]; assert q["low"] <= q["best"] <= q["high"], (n, s)
def test_stick_method_is_the_projects_own():
    """without point and with the cord at the ground the sums must give the project's table: 7, 33, 31, 90, 230 N"""
    for k, v in zip(("sand_dry", "sand_damp", "bed_dug", "loam_settled", "lawn_hard"), (7, 33, 31, 90, 230)): assert P["check_against_project"][k] == pytest.approx(v, rel=.09)
def test_balance_against_a_sum_by_hand():
    """even pressure, cord at the ground: the piece turns at depth L / sqrt 2 and holds (sqrt 2 - 1) x pressure x length. Bending = T^2 / (2 q)"""
    import predict as R; old = R.ST.press; R.ST.press = lambda *a: 1000.
    try: T, M, d, _ = R.balance(.1, lambda z: .02, (0, 0, 0), "x", 400, 0.)
    finally: R.ST.press = old
    assert T == pytest.approx((math.sqrt(2) - 1) * 100, rel=.01) and M == pytest.approx(T * T / 2000, rel=.02)
def test_marks_are_honest():
    for n, q in P["strength"].items(): assert q["marked_N"] <= q["reaches_15_MPa_at_N"] or n == "dart_drill", n        # the drill: only with the nail, and the guide says so
    for n, v in P["strength_blades_MPa"].items(): assert v < 15, n
def test_plate_file():
    c = json.load(open(K + "/checks.json")); s = c["slicer"]; assert s["hours"] <= 4.2 and s["grams"] <= 150 and not s["supports"] and not s["warnings"] and not s["errors"] and not s["not_closed"]
    for n, q in c["pieces"].items(): assert q["closed"] and q["bodies"] == 1 and q["starts_in_the_air"] == 0, n
def test_fair_fronts():
    import numpy as np, pieces as Q
    for n in ("thick_stick", "long_screw", "wide_screw"): assert Q.UP[n]["w"] * Q.UP[n]["deep"] == pytest.approx(Q.AREA, rel=.001)
    assert Q.blade_shape().area() == pytest.approx(Q.AREA, rel=.001); c = json.load(open(K + "/checks.json"))["pieces"]; assert abs(c["flat_plough"]["grams"] - c["folded_plough"]["grams"]) < 1
def test_middle_stick_is_the_core_of_the_long_screw():
    """the control the review asked for: as thick as the core, as deep as the screw, measured on the printed shapes"""
    import numpy as np, pieces as Q, trimesh
    a, b = trimesh.load(K + "/stl/middle_stick.stl"), trimesh.load(K + "/stl/long_screw.stl"); assert Q.UP["middle_stick"]["deep"] == Q.UP["long_screw"]["deep"]
    for d in range(Q.GROUND.__ceil__() + 5, int(Q.GROUND) + 45, 8):
        ra, rb = (np.hypot(*(v - m.bounds.mean(0)[:2]).T) for m in (a, b) for v in [m.section(plane_origin=[0, 0, m.bounds[1, 2] - d], plane_normal=[0, 0, 1]).vertices[:, :2]]); assert abs(ra.max() - rb.min()) < .5, (d, ra.max(), rb.min())
def test_every_stick_and_screw_carries_its_name_and_the_stop_of_the_form():
    import re, make_guide as M, pieces as Q; W = re.findall(r"<th>([^<]+)<br><small>stop (\d+)", M.form()); T = {n: int(k) for n, k in W}
    assert set(Q.NAME) == set(Q.UP) - {"dart_drill"} and len(set(Q.NAME.values())) == 5
    for n, k in A.PIECES.items(): assert T[n] == (Q.UP[k]["kg"] if k in Q.UP else 15), n
def test_evening_chart(tmp_path):
    """one page, and it stands on the prediction"""
    from pypdf import PdfReader; p = PdfReader(K + "/EVENING_CHART.pdf").pages; assert len(p) == 1; t = p[0].extract_text()
    for w in ("What the garden day will show", "stop 15", "stop 5", "stop 6", "MIDDLE", "in 10 of 12, 10 of 11, 9 of 10, 8 of 9 or 8 of 8", "After day one: no answer"): assert w in t, w
    assert "6 of 6" not in t
    import evening_chart as E
    for _, k, stop in E.MAIN + E.LATER: assert P["pieces"][k]["loam_settled"]["best"] / 9.81 < stop, k
def test_extras_are_never_missed(tmp_path):
    p = A.read(table(tmp_path, [f"dug bed,{i},{n},{k},,out," for i in range(1, 25) for n, k in (("tent peg", 1), ("thick stick", 2))]))[0]; t = A.report(p, P, False); assert "tent peg: middle 1.00 kg" in t and "screw hole" not in t; assert "tent peg" not in A.report(p[1::2], P, False)
    assert P["pieces"]["tent_peg_bends_at_kg"] > 6 if "tent_peg_bends_at_kg" in P["pieces"] else P["tent_peg_bends_at_kg"] > 6
def test_drill_is_the_darts_drill():
    """core and thread of the hand drill against the dart's real file, every 5 mm from the point"""
    import numpy as np, trimesh
    a, b = trimesh.load(K + "/stl/dart_drill.stl"), trimesh.load(K + "/../../../kedge/pack_v38/drill_leg_R_auger.stl"); b.apply_translation([-9.35, -9.35, 0])
    ax = 0 if np.argmax(b.extents) == 0 else 2; assert ax == 2
    for up in range(6, 50, 5):
        r = []
        for m in (a, b):
            p = m.section(plane_origin=[0, 0, m.bounds[1, 2] - up], plane_normal=[0, 0, 1]).vertices; d = np.hypot(p[:, 0], p[:, 1]); d = d[d > 1.8]; r.append((d.min(), d.max()))
        assert abs(r[0][1] - r[1][1]) < .35 and abs(r[0][0] - r[1][0]) < .35, (up, r)
def test_guide_has_four_pages_and_the_form_one():
    from pypdf import PdfReader
    p = [q.extract_text().strip()[:12] for q in PdfReader(K + "/GARDEN_PULL_TEST.pdf").pages]; assert len(p) == 4 and p[1].startswith("4.") and p[2].startswith("7.") and p[3].startswith("9."), p; assert len(PdfReader(K + "/PULL_FORM.pdf").pages) == 2
def test_table_in_the_guide_is_the_prediction():
    import make_guide as M; t = open(K + "/GARDEN_PULL_TEST.md").read(); assert M.table() in t
def test_files_are_whole_for_strict_programs():
    import glob, pieces as Q
    F = glob.glob(K + "/stl/*.stl") + glob.glob(K + "/*.3mf"); assert len(F) == 12
    for f in F: assert Q.bad_edges(f) == 0, f
def test_the_file_was_opened_by_the_real_bambu_studio():
    """checks.json holds what Bambu Studio said about exactly this file. Failed? python pieces.py bambu, then make_guide.py"""
    import hashlib; b = json.load(open(K + "/checks.json"))["bambu_studio"]; import pieces as Q
    assert b["sha256"] == hashlib.sha256(open(K + "/" + Q.FILE, "rb").read()).hexdigest(); assert set(b["pieces"]) == set(Q.PLACE) and not b["outside"] and not b["supports"] and not b["warnings"] and b["hours"] < 6
def test_solid_print():
    c = json.load(open(K + "/checks.json"))
    for k in ("slicer_solid", "slicer_long_screws_solid"): assert not c[k]["supports"] and not c[k]["warnings"] and not c[k]["errors"]
    assert c["slicer_solid"]["hours"] < 5.5; assert c["slicer_solid"]["grams"] > sum(q["grams_solid"] for q in c["pieces"].values()) - 1
def test_every_piece_is_a_real_closed_solid():
    """the check of the coordinating team: load the file, join equal points, then watertight and a volume; one body; no edge with more or fewer than two faces"""
    import glob, trimesh; from collections import Counter
    F = sorted(glob.glob(K + "/stl/*.stl")); assert len(F) == 11
    for f in F:
        m = trimesh.load(f); m.merge_vertices(); assert m.is_watertight and m.is_volume and m.body_count == 1, f; assert set(Counter(map(tuple, m.edges_sorted)).values()) == {2}, f
    for f in glob.glob(K + "/*.3mf"):
        for n, m in trimesh.load(f).geometry.items(): m = m.copy(); m.merge_vertices(); assert m.is_volume and set(Counter(map(tuple, m.edges_sorted)).values()) == {2}, (f, n)
@pytest.mark.parametrize("n", list(A.SCOOPS))
def test_scoops(tmp_path, n):
    Q9 = A.prediction(); b = Q9["pieces"][A.ALL[n]]["sand_dry"]; assert all(q["low"] <= q["best"] <= q["high"] for q in Q9["pieces"][A.ALL[n]].values()) and len(Q9["pieces"][A.ALL[n]]) == 5
    k = b["best"] / 9.81; p = A.read(table(tmp_path, [f"dry sand,{i},{n},0.1,{k * f:.2f},out,flat" for i, f in enumerate((.3, .9, 1, 1.1, 2), 1)]))[0]; t = A.report(p, Q9, False); assert f"{n}: middle {k:.2f} kg" in t and "inside the predicted range" in t and f"every pull in kg: {k * .3:.2f}" in t
    A.chart(p, Q9, str(tmp_path / "c.png"), False); assert (tmp_path / "c.png").stat().st_size > 5000
    with pytest.raises(ValueError, match="60 to 120"): A.read(table(tmp_path, [f"dry sand,1,{n},0.1,,out,"]))

def test_the_one_hour_test_stands_alone(tmp_path):
    """pulls 81 to 87 of the thick stick, ONE_HOUR.md: same words on the phone page, never a part of the twelve rounds, the limits are the ones of the sum"""
    import subprocess, one_hour as H
    core = os.path.join(os.path.dirname(A.__file__), "results/core.js"); J = lambda f, w: subprocess.run(["node", "-e", f"const c=require(process.argv[1]),fs=require('fs'),r=c.read(fs.readFileSync(process.argv[2],'utf8'));process.stdout.write(String({w}))", core, str(f)], capture_output=True, text=True, check=True).stdout
    row = lambda s, i, k, e="out": f"{s},{i},thick stick,{k},,{e},"
    for s, K, w in (("settled soil", (5.9, 7.1, 4.4, 6.6, 2.8), "all over 2.7 kg. Nearer to our high sum (6.4 kg)"), ("settled soil", (1.2, 2.1, 2.7, 1.9, 1.4, .9), "none over 2.7 kg. Nearer to our low sum (1.6 kg)"), ("firm lawn", (9, 12, 6.1, 15, 8), "4 over 6.4 kg, 1 not. Not decided"), ("dug bed", (2, 2, 2, 2), "under 5 there is no answer"), ("dry sand", (.4,) * 5, "no limit for dry sand")):
        f = table(tmp_path, [row(s, 81 + i, k) for i, k in enumerate(K)] + [row(s, 90, "", "stone")]); p = A.read(f)[0]; assert w in A.early(p) and A.early(p) == J(f, "c.early(r.pulls)") and A.next_step(p) is None and A.chart(p, P, str(tmp_path / "x.png"), False) is False
        t = A.report(p, P, False); assert w in t and "12 rounds" not in t and t == J(f, f"c.report(r.pulls, {json.dumps(P)}, false)")
    T3 = (("thick stick", 5), ("long screw", 9), ("middle stick", 3)); L = [f"settled soil,{i},{n},{k + i / 50},,out," for i in range(1, 13) for n, k in T3]; a, b = A.read(table(tmp_path, L))[0], A.read(table(tmp_path, L + [row("settled soil", 81 + i, 1.) for i in range(7)]))[0]
    ra, rb = A.report(a, P, False), A.report(b, P, False); assert "One hour test, 7 pulls" in rb and "\n".join(l for l in rb.splitlines() if "One hour" not in l) == ra
    for s, (lim, hi, lo) in A.HOUR_LIMIT.items(): k_ = A.SOILS[s]; h, l = H.sums(k_); assert abs(H.limit(k_) / lim - 1) < .06 and abs(float(np_median(h)) / hi - 1) < .06 and abs(float(np_median(l)) / lo - 1) < .06
def np_median(v): import statistics; return statistics.median(float(x) for x in v)
def test_nobody_looks_while_round_twelve_is_typed(tmp_path):
    """found on 24 December by a player: two rounds spoiled, and the page gave the verdict with the first pull of round 12. The phone page counts the same"""
    import subprocess, json; T3 = ("thick stick", "long screw", "middle stick"); row = lambda i, n, e="out": f"dug bed,{i},{n},{'' if e == 'stone' else 5 + i / 50},,{e},"
    L = [row(i, n, "stone" if i in (2, 5) and n == "long screw" else "out") for i in range(1, 12) for n in T3]; seen = []
    for n in T3:
        L.append(row(12, n)); f = table(tmp_path, L); py = A.early(A.read(f)[0]); js = subprocess.run(["node", "-e", "const c=require(process.argv[1]),r=c.read(require('fs').readFileSync(process.argv[2],'utf8'));process.stdout.write(c.early(r.pulls))", os.path.join(os.path.dirname(A.__file__), "results/core.js"), str(f)], capture_output=True, text=True, check=True).stdout; assert py == js; seen.append(py)
    assert "11 of 12 rounds, go on" in seen[0] and "11 of 12 rounds, go on" in seen[1] and seen[2] == ""
def test_a_film_nobody_has_is_a_missing_pull(tmp_path):
    """found on 24 December by a reader who played both mornings: two empty lines for the thinner stick, and the program said "Finished, no clear winner" without its main comparison"""
    L = lambda gone: [f"dug bed,{i},{n},{k + i / 50},,out," for i in range(1, 13) for n, k in (("thick stick", 5), ("long screw", 9), ("middle stick", 3)) if (i, n) not in gone]
    say = lambda *r: (lambda p: (A.whole_rounds(p)[0], A.report(p, P, False)))(A.read(table(tmp_path, L({(i, "middle stick") for i in r})))[0])
    n, t = say(7, 10); assert n == 10 and "Finished after 12 rounds" in t and "in 10 of 10 rounds" in t          # ten whole rounds are enough, the main comparison is there
    assert say(12)[0] == 11 and "Finished" in say(1, 2, 3, 4)[1]; t = say(1, 2, 3, 4, 5)[1]; assert "All 12 rounds are pulled, but only 7 are whole. At least 8 are needed: 1 more on a third morning, then the answer comes." in t and "times" not in t; assert say(8, 9, 10, 11, 12)[0] == 12                 # five in a row at the end: that stick broke, the other two still answer
def test_no_answer_before_twelve_whole_rounds(tmp_path):
    """the words of the phone page and of all programs. Each ground counts alone, a round with a stone is not whole, a pull at the limit is"""
    row = lambda s, r, n, k, e="out": f"{s},{r},{n},{k if e != 'stone' else ''},,{e},"; T3 = (("thick stick", 5), ("long screw", 9), ("middle stick", 3)); R = lambda s, a, b, e="out": [row(s, i, n, k + i / 50, e) for i in range(a, b + 1) for n, k in T3]
    def say(rows, top=""): f = table(tmp_path, rows); t = open(f).read(); open(f, "w").write(top + t); p, inv = A.read(f); return A.report(p, P, inv, A.ended(f)), p, f
    t, p, _ = say(R("dug bed", 1, 6)); assert t.endswith("\n  6 of 12 rounds, go on, the answer comes after round 12.") and "thick stick: 6 pulls kept." in t; assert not re.search(r" kg|times|range|WRONG|helps|middle \d", t); assert A.chart(p, P, str(tmp_path / "no.png"), False) is False and not (tmp_path / "no.png").exists() and A.whole_rounds(p) == (6, 0, 0)
    assert "\n  Ended after 6 of 12: no answer, 6 rounds kept." in say(R("dug bed", 1, 6), "# ended: Dug bed\n")[0] and "go on" in say(R("dug bed", 1, 6), "# ended: settled soil\n")[0] and "Ended after 1 of 12: no answer, 1 round kept." in say(R("dug bed", 1, 1), "# ended: dug bed\n")[0]
    t = say(R("dug bed", 1, 6) + R("settled soil", 7, 12))[0]; assert t.count("6 of 12 rounds, go on") == 2 and "Rounds 1 to 6 are missing here" in t and "Finished" not in t      # two grounds: each needs its own twelve
    t = say(R("dug bed", 1, 11) + [row("dug bed", 12, "thick stick", 5), row("dug bed", 12, "long screw", 9, "stone")])[0]; assert "Finished after 12 rounds" in t          # all 12 pulled, 11 whole
    t = say(R("dug bed", 1, 9) + [row("dug bed", 10, "thick stick", 5), row("dug bed", 10, "long screw", 9, "stone")] + R("dug bed", 16, 17))[0]; assert "10 of 12 rounds, go on, the answer comes after round 12. 1 spoiled." in t and "times" not in t          # two done again before round 11 and 12: nobody looks yet
    t = say(R("dug bed", 1, 11) + R("dug bed", 41, 48))[0]; assert "11 of 12" in t and "Finished" not in t
    t, p, f = say(R("dug bed", 1, 11) + R("dug bed", 12, 12, "limit"), "# ended: dug bed\n"); assert "Finished after 12 rounds" in t and "Ended" not in t and A.whole_rounds(p)[0] == 12 and A.chart(p, P, str(tmp_path / "yes.png"), False) is True
    assert A.rounds_words(4, 6) == "4 of 6 rounds, go on, the answer comes after round 6." and A.rounds_words(6, 6) == "" == A.rounds_words(13)
    t = say([f"dry sand,{i},one scoop,1,{i},out," for i in (7, 8, 9, 10)])[0]; assert "4 of 5 rounds, go on, the answer comes after round 5." in t
def test_one_term_makes_the_low_sum_low():
    """two_sums.py: only the cohesion factor, and the tines of others that fit the low sum"""
    import two_sums as T
    low, high, one, weight = (T.stick(T.terms(a, b), 15) for a, b in (("low", "low"), ("high", "high"), ("low", "high"), ("high", "low"))); assert high > 3 * low and abs(one / high - 1) < .05 and abs(weight / low - 1) < .1
    for w, m in T.TINE["newton"].items(): assert .8 < m[1] / T.tine(w, "broms") < 1.4 and m[2] / T.tine(w, "hansen") < .4
