"""python -m pytest -q docs/next_version/anchor_tests/first_numbers      Everything in here is made up."""
import glob, json, os, re, subprocess, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import from_phone as F
PRE = {k: open(f"{H}/pretend/PRETEND_garden_{k}.csv", encoding="utf-8").read() for k in ("clear_yes", "clear_no", "muddle")}
def change(t, rnd, piece, new):
    """one line of the table written anew; None takes it out"""
    o, n = [], 0
    for l in t.splitlines():
        if re.match(rf"[^,]*,{rnd},{piece},", l): n += 1; l = new
        if l is not None: o.append(l)
    assert n == 1; return "\n".join(o) + "\n"
def go(tmp, text, name="PRETEND_t.csv", **k): f = tmp / name; f.write_text(text, encoding="utf-8"); return F.run(str(f), out=str(tmp / "o"), **k)
def said(r, *w): t = "\n".join(r["said"]); assert all(x in t for x in w), t; return t
Y = PRE["clear_yes"]; L = lambda r, p, kg, end="out", soil="settled soil", note="PRETEND": f"{soil},{r},{p},{kg},0,{end},{note}"

@pytest.mark.parametrize("k,want", [("clear_yes", "yes"), ("clear_no", "no"), ("muddle", "stop")])
def test_three_gardens(tmp_path, k, want):
    r = go(tmp_path, PRE[k]); assert r["kind"] == want and r["fake"] and len(r["may"]) == 5 and len(F.NEVER[want]) == 5
    names = [os.path.basename(f) for f in glob.glob(str(tmp_path / "o" / "**"), recursive=True) if os.path.isfile(f)]; assert len(names) >= 8 and all(n.startswith("PRETEND_") for n in names), names
    for n in ("RESULT.html", "result.txt", "table.md"): assert "PRETEND" in (tmp_path / "o" / f"PRETEND_{n}").read_text()
    assert all(l[3:].startswith("PRETEND: ") for l in r["text"].split("YOU MAY WRITE")[1].split("NEVER")[0].splitlines()[1:] if l)
    from PIL import Image
    for f in ("PRETEND_figure.png", "for_the_paper/PRETEND_one_morning.png"): m = Image.open(tmp_path / "o" / f).convert("RGB"); assert m.getpixel((5, 5)) == (193, 18, 31), f      # the red band
def test_same_answer_as_the_two_other_programs(tmp_path):
    r = go(tmp_path, Y); q = r["Q"][0]; t = (tmp_path / "o/for_the_paper/PRETEND_one_morning.txt").read_text(); assert f"{q['ratio']:.2f} times" in t and f", {q['rounds']} rounds" in t
    p, inv = F.A.read(glob.glob(str(tmp_path / "o/*clean_table.csv"))[0]); assert inv and f"long screw / middle stick: {r['Q'][1]['ratio']:.2f} times" in F.A.report(p, F.A.prediction(), inv)
def test_pretend_never_gets_into_the_report(tmp_path):
    with pytest.raises(F.Stop, match="made up"): go(tmp_path, Y, report=True, root=str(tmp_path))
    bare = Y.replace("PRETEND", ""); assert go(tmp_path, bare, "my_pulls.csv")["fake"]                                 # the mark taken off: our own examples are known
    with pytest.raises(F.Stop, match="made up"): go(tmp_path, bare, "my_pulls.csv", report=True, root=str(tmp_path))
    one = change(Y, 3, "long screw", L(3, "long screw", 6, note="practice")).replace("PRETEND", ""); assert go(tmp_path, one, "my_pulls.csv")["fake"]
def other():                                             # numbers that are none of our examples, to play the real case inside a temporary folder
    return "\n".join(l if i < 2 else re.sub(r"(,[a-z ]+,)(\d+\.\d+)", lambda m: m[1] + f"{float(m[2]) * .871 + .013:.2f}", l) for i, l in enumerate(Y.replace("PRETEND", "").splitlines())) + "\n"
def test_real_numbers_go_into_the_report_and_only_once(tmp_path):
    d = tmp_path / "docs/report"; d.mkdir(parents=True); rep = open(F.REPO + "/docs/report/GrappStar_Report.md", encoding="utf-8").read(); f = d / "GrappStar_Report.md"; f.write_text(rep, encoding="utf-8")
    for _ in range(2): r = go(tmp_path, other(), "my_pulls.csv", report=True, root=str(tmp_path)); assert not r["fake"]
    t = f.read_text(encoding="utf-8"); assert t.count("### Garden test: the first real numbers") == 1 and (d / "garden/figure.png").stat().st_size > 20000 and "PRETEND" not in t and "![Garden test." in t
    a, b = t.index(F.MARK[0]), t.index(F.MARK[1]) + len(F.MARK[1]); assert (t[:a] + t[b:].lstrip("\n")).replace("\n\n", "\n") == rep.replace("\n\n", "\n") or F.MARK[0] in rep       # nothing else in the report was touched
    assert not [n for n in os.listdir(tmp_path / "o") if "PRETEND" in n]
def test_the_real_report_holds_no_pretend():
    t = open(F.REPO + "/docs/report/GrappStar_Report.md", encoding="utf-8").read(); assert not re.search(r"PRETEND|INVENTED", t)
    for f in glob.glob(F.REPO + "/docs/report/garden/*"): assert "PRETEND" not in os.path.basename(f)

def test_missing_rounds(tmp_path):
    t = Y
    for p in F.THREE: t = change(t, 4, p, None)
    said(go(tmp_path, change(t, 8, "long screw", None)), "The thick stick has no line in round 4.", "The long screw has no line in rounds 4, 8.")
def test_comma_for_point(tmp_path):
    a = go(tmp_path, Y); semi = "\n".join(l if l.startswith("#") else re.sub(r"(\d)\.(\d)", r"\1,\2", l.replace(",", ";")) for l in Y.splitlines()); b = go(tmp_path, semi); assert [q["ratio"] for q in a["Q"]] == [q["ratio"] for q in b["Q"]]       # a spreadsheet's table
    quoted = re.sub(r",(\d+)\.(\d+),", r',"\1,\2",', Y); assert go(tmp_path, quoted)["Q"][0]["ratio"] == a["Q"][0]["ratio"]
    torn = go(tmp_path, change(Y, 2, "long screw", "settled soil,2,long screw,5,68,0,out,PRETEND")); said(torn, "torn a number in two", "Left out"); assert torn["Q"][0]["rounds"] == a["Q"][0]["rounds"] - 1
    said(go(tmp_path, change(Y, 2, "long screw", "settled soil,2,long screw,5,68,,out,PRETEND")), "read 5.68 kg. The comma was a decimal point")
def test_soil_values(tmp_path):
    said(go(tmp_path, Y), "No soil values are noted"); r = go(tmp_path, change(Y, 1, "thick stick", L(1, "thick stick", 5, note="PRETEND SOIL VALUES: jar A; rod 4 mm: 1 1 2 1 1 kg"))); said(r, "Soil, noted with round 1: jar A; rod 4 mm"); assert "No soil values" not in "".join(r["said"])
def test_newtons(tmp_path):
    r = go(tmp_path, change(Y, 2, "long screw", L(2, "long screw", "55 N"))); said(r, "55 N are newtons, I used 5.61 kg")
    said(go(tmp_path, change(Y, 2, "long screw", L(2, "long screw", "55"))), "55 kg cannot be", 'write "55 N"', "Left out")
    said(go(tmp_path, change(PRE["muddle"], 7, "thick stick", L(7, "thick stick", "14.8"))), "round 7, thick stick, 14.80 kg is far from", "In newtons it would fit", "It stays in")
def test_answer_that_hangs_on_one_odd_number(tmp_path):
    base = ["soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"]
    for i, (a, b) in enumerate(((5, 5.5), (5, 6), (5.2, 5.8), (4.8, 5.3), (5.1, 5.9), (5, 5.6)) * 2, 1): base += [L(i, "thick stick", a), L(i, "long screw", b), L(i, "middle stick", a * .98)]
    assert go(tmp_path, "\n".join(base))["Q"][0]["says"] == "more"; r = go(tmp_path, change("\n".join(base), 6, "long screw", L(6, "long screw", .5))); assert r["Q"][0]["says"] == "shaky" and "hangs on one odd number" in r["text"] and r["kind"] == "stop"
def test_swapped_names(tmp_path):
    r = go(tmp_path, change(Y, 6, "middle stick", L(6, "thick stick", 3.6))); said(r, "Round 6: the thick stick is there 2 times", "the middle stick is missing. One of the two names is probably wrong", "both are left out")
    said(go(tmp_path, change(Y, 6, "middle stick", L(6, "MID", 3.6))), '"MID" read as middle stick'); said(go(tmp_path, change(Y, 6, "middle stick", L(6, "stick", 3.6))), 'I do not know a piece called "stick"')
def test_stone_jerk_and_broken(tmp_path):
    r = go(tmp_path, change(Y, 6, "middle stick", L(6, "middle stick", 3.6, "stone"))); said(r, "round 6, middle stick): left out, it was called a stone"); said(go(tmp_path, change(Y, 6, "middle stick", L(6, "middle stick", 3.6, "jerk"))), "it was called a jerk"); said(go(tmp_path, change(Y, 6, "middle stick", L(6, "middle stick", "", "stone", note="PRETEND slipped"))), "the cord slipped off")
    t = change(Y, 8, "middle stick", L(8, "middle stick", "", "broke"))
    for i in range(9, 14): t = change(t, i, "middle stick", None)
    r = go(tmp_path, t); said(r, "round 8, middle stick): left out, something broke", "The middle stick has no line in rounds 9, 10, 11, 12, 13"); assert r["Q"][1]["rounds"] == 7 and r["Q"][1]["says"] == "few" and r["Q"][0]["rounds"] == 12
def test_turning_on_the_spot_is_a_result(tmp_path):
    r = go(tmp_path, change(Y, 6, "long screw", L(6, "long screw", 1.1, "stone", note="PRETEND turns on the spot"))); said(r, "That is a result, so it counts"); assert r["Q"][0]["rounds"] == 12
def test_rain_and_another_soil_on_day_two(tmp_path):
    said(go(tmp_path, PRE["muddle"]), "Rain is noted in rounds 7, 8", "The ground changed between the days", "Day two begins at round 7")
    t = "\n".join(re.sub(r"^settled soil,(\d+)", lambda m: ("dug bed," if int(m[1]) > 6 else "settled soil,") + m[1], l) for l in Y.splitlines()); 
    with pytest.raises(F.Ask, match="rounds 1 to 6 in settled soil, rounds 7 to 13 in dug bed.*slip of the finger"): go(tmp_path, t)
    r = go(tmp_path, t, ground="two"); said(r, "Two grounds", "Each ground counts alone", "In settled soil: 6 of 12 rounds, go on, the answer comes after round 12. 1 spoiled."); assert r["words"].startswith("7 of 12 rounds, go on, the answer comes after round 12.") and r["kind"] == "early"
    s = go(tmp_path, t, ground="settled soil"); assert s["Q"] == go(tmp_path, Y)["Q"] and s["Q"][1]["rounds"] == 13                  # a slip: the same answer as from the right table
    with pytest.raises(F.Stop, match="say two, or one of"): go(tmp_path, t, ground="lawn")
    said(go(tmp_path, change(Y, 9, "thick stick", L(9, "thick stick", 6, soil="dug bed"))), "Round 9: two different soils in one round")
def test_spoiled_pulls_that_would_change_the_answer(tmp_path):
    """the hole the critical reader found: calling the bad rounds "stone" must not make a winner"""
    base = ["soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"]
    for i, b in enumerate((5.9, 6, 5.8, 6.1, 5.9, 6.2, 6, 5.9, 5.8, 6.1, 6, 5.9, 1, 1.1), 1): base += [L(i, "thick stick", 5 + i * .01), L(i, "long screw", b, "stone" if i > 12 else "out"), L(i, "middle stick", 5)]
    r = go(tmp_path, "\n".join(base)); assert r["Q"][0]["says"] == "spoiled" and r["kind"] == "muddle" and "left out the answer would be another one" in r["may"][1]
    ok = go(tmp_path, "\n".join(base).replace(",1,0,stone", ",,0,stone").replace(",1.1,0,stone", ",,0,stone")); assert ok["Q"][0]["says"] == "more"                       # nobody wrote the kilos down: nothing to compare
def test_days(tmp_path):
    said(go(tmp_path, Y, two=8), "Day two begins at round 8, as you told me"); assert F.TWO[0] == 8; r = go(tmp_path, Y.split("\n", 1)[1]); said(r, "I count from round 7 on as day two", "--day-two-from")
def test_limit(tmp_path):
    t = change(Y, 1, "thick stick", L(1, "thick stick", 15, "limit")); r = go(tmp_path, t); assert r["Q"][0]["lost"] == 1 and r["Q"][0]["rounds"] == 11 and "1 ended at the 15 kg stop" in r["may"][4]
    said(go(tmp_path, change(Y, 1, "thick stick", L(1, "thick stick", 7, "limit"))), 'it says "limit", but only 7.00 kg')
def test_one_day_only(tmp_path):
    t = "\n".join(l for l in Y.splitlines() if not re.match(r"settled soil,(\d+)", l) or int(l.split(",")[1]) < 5); r = go(tmp_path, t); assert r["kind"] == "early" and r["words"] == "4 of 12 rounds, go on, the answer comes after round 12." and len(r["may"]) == 1 and r["words"] in r["text"]
def test_no_answer_and_no_tendency_before_twelve_whole_rounds(tmp_path):
    """six rounds as clear as can be: no kilos, no ratio, no picture, in no file. Twelve pulled and up to four of them spoiled: an answer. Five spoiled: a third morning"""
    six = garden(range(1, 7), lambda r: 1.4); r = go(tmp_path, six); assert r["words"] == "6 of 12 rounds, go on, the answer comes after round 12."
    for f in ("result.txt", "RESULT.html", "table.md", "result.json"): t = (tmp_path / "o" / f"PRETEND_{f}").read_text(); assert not re.search(r"\d kg|times|clearly|higher|ratio|range|middle one|day one", t), (f, t)
    assert not glob.glob(str(tmp_path / "o/*figure.png")) and not os.path.exists(tmp_path / "o/for_the_paper")
    e = go(tmp_path, "# ended: settled soil\n" + six); assert e["words"] == "Ended after 6 of 12: no answer, 6 rounds kept." and e["kind"] == "early"
    assert go(tmp_path, "# ended: dug bed\n" + six)["words"] == r["words"]; twelve = garden(ONE, lambda r: 1.4); assert go(tmp_path, "# ended: settled soil\n" + twelve)["kind"] == "yes"
    k = next(l for l in twelve.splitlines() if re.match("[^,]*,3,long screw,", l)); bad = twelve
    for i in range(3, 8): bad = change(bad, i, "long screw", L(i, "long screw", "", "stone")); s = go(tmp_path, bad); assert s["kind"] == ("yes" if i < 7 else "early") and (i == 7 or s["Q"][0]["rounds"] == 14 - i)
    assert s["words"] == "All 12 rounds are pulled, but only 7 are whole. At least 8 are needed: 1 more on a third morning, then the answer comes."
    assert go(tmp_path, bad + "\n".join(L(13, n, k_) for n, k_ in (("thick stick", 5), ("long screw", 7), ("middle stick", 5))) + "\n")["kind"] == "yes"
    assert go(tmp_path, twelve.replace(k, L(3, "long screw", "", "stone") + "\n" + k))["kind"] == "yes"                                      # done again: whole
    real = "\n".join(l for l in other().splitlines() if not re.match(r"settled soil,(\d+)", l) or int(l.split(",")[1]) < 7) + "\n"
    with pytest.raises(F.Stop, match="Nothing goes into the report"): go(tmp_path, real, "my_pulls.csv", report=True, root=str(tmp_path))
def test_a_pair_needs_its_own_twelve_rounds(tmp_path):
    twelve = garden(ONE, lambda r: 1.4); r = go(tmp_path, "\n".join(l for l in twelve.splitlines() if not re.match("[^,]*,(8|9|10|11|12),middle stick,", l)) + "\n")
    assert r["Q"][1]["rounds"] == 7 and r["Q"][1]["says"] == "few" and "ratio" not in r["Q"][1] and r["Q"][0]["rounds"] == 12 and r["Q"][0]["says"] != "few"
def test_rubbish_stops_in_plain_words(tmp_path):
    for t in ("", "hello", "soil;round;piece\nx;1;y"):
        with pytest.raises(F.Stop, match="Please save|no usable"): go(tmp_path, t)
    with pytest.raises(F.Stop, match="no usable pull"): go(tmp_path, Y.splitlines()[1] + "\nmoon,1,spoon,2,0,out,")
    f = tmp_path / "x.csv"; f.write_text("hello"); r = subprocess.run([sys.executable, H + "/from_phone.py", str(f)], capture_output=True, text=True); assert r.returncode and "Traceback" not in r.stderr and "Please save the table" in r.stderr
def test_pasted_text_with_the_pulls_straight_up(tmp_path):
    up = "\nstraight up:\nsoil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + "\n".join(L(r, p, k) for r in (13, 14, 15) for p, k in (("thick stick", 1.1), ("long screw", 3))) + "\n"; r = go(tmp_path, Y + up); assert "Straight up the long screw held more than the thick stick in 3 of 3 rounds." in r["text"]; assert r["Q"][0]["ratio"] == go(tmp_path, Y)["Q"][0]["ratio"]
KIT = glob.glob(H + "/pretend/PRETEND_GrappStar_tests_*.txt")[0]
def play(*a): return subprocess.run([sys.executable, H + "/from_phone.py", *map(str, a)], capture_output=True, text=True)
def test_the_text_file_of_the_other_page(tmp_path):
    """written by the real page (make_pretend_kit.js), with the name the page gives it"""
    import shutil; f = tmp_path / os.path.basename(KIT).replace("PRETEND_", ""); assert re.fullmatch(r"GrappStar_tests_\d{4}-\d\d-\d\d\.txt", f.name); shutil.copy(KIT, f); r = play(f); assert not r.returncode, r.stderr
    assert "PRETEND: 96 tries used" in r.stdout and "ENTER_PULLS.html" in r.stdout; o = tmp_path / ("PRETEND_" + f.stem + "_ready"); n = os.listdir(o); assert "PRETEND_RESULTS.md" in n and "PRETEND_T9_stick.png" in n and all(x.startswith("PRETEND_") for x in n); t = (o / "PRETEND_RESULTS.md").read_text(); assert "(PRETEND_T9_stick.png)" in t and t.startswith("**PRETEND")
    f.write_text(re.sub("PRETEND|MADE UP", "", f.read_text())); assert F.run_kit(str(f), str(tmp_path / "x"))["fake"]
    with pytest.raises(F.Stop, match="made up"): F.run_kit(str(f), str(tmp_path / "x"), True, str(tmp_path))
def test_all_files_at_once_in_any_order(tmp_path):
    sand = tmp_path / "sand_short.csv"; sand.write_text("soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\ndry sand,1,cart locked,5,4,out,PRETEND\n"); up = tmp_path / "my_pulls_up.csv"; up.write_text("soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + L(13, "thick stick", 1) + "\n" + L(13, "long screw", 3) + "\n"); g = tmp_path / "my_pulls.csv"; g.write_text(Y)
    r = play(up, sand, KIT, g, "--out", tmp_path / "o"); assert not r.returncode, r.stderr; assert "in 1 of 1 rounds" in r.stdout and "No round is complete yet" in r.stdout and "96 tries used" in r.stdout and "clearly more than a stick as thick" in r.stdout
    r = play(up); assert r.returncode and "only the pulls straight up" in r.stderr; h = tmp_path / "my_pulls (1).csv"; h.write_text(Y); r = play(g, h); assert r.returncode and "only the newest one" in r.stderr; r = play(tmp_path / "nothing.csv"); assert "cannot find the file" in r.stderr
def test_real_numbers_of_the_other_page_fill_the_results_table(tmp_path):
    """the made-up tables of the test kit without their mark, in the form of the phone's text file, into a copy of the report"""
    import csv; rows = {}
    for f in glob.glob(F.REPO + "/testkit/tests/made_up/*.csv"): rows[re.search(r"_([TS]\d)_", f)[1]] = [{k: re.sub("MADE UP", "", v or "") for k, v in r.items() if k} for r in csv.DictReader(l for l in open(f, encoding="utf-8-sig") if not l.startswith("#"))]
    f = tmp_path / "GrappStar_tests_2026-12-30.txt"; f.write_text("Some words of the page.\n\n" + json.dumps(dict(kit="grappstar_testkit", rows=rows)), encoding="utf-8")
    d = tmp_path / "docs/report"; d.mkdir(parents=True); p = d / "GrappStar_Report.md"; rep = open(F.REPO + "/docs/report/GrappStar_Report.md", encoding="utf-8").read(); p.write_text(rep, encoding="utf-8"); r = F.run_kit(str(f), str(tmp_path / "o"), True, str(tmp_path)); assert not r["fake"] and r["used"] > 100
    a, b = rep.splitlines(), p.read_text(encoding="utf-8").splitlines(); assert len(a) == len(b); new = [y for x, y in zip(a, b) if x != y]; assert len(new) >= 10 and all(re.match(r"\| \d+[a-h]? \| \S", y) for y in new) and any("n = 10" in y for y in new)
def test_sentences_page():
    from pypdf import PdfReader; import make_sentences as M; p = PdfReader(H + "/SENTENCES.pdf").pages; assert len(p) == 1; t = re.sub(r"\s+", " ", p[0].extract_text())
    for k, (_, _, m) in M.MAY.items(): assert len(m) == 5 and len(F.NEVER[k]) == 5
    assert "Clear yes" in t and "Muddle" in t and not re.search(r"held \d", t)

# ---- the two steps: 12 rounds, and 8 more (41 to 48) only if the first 12 did not decide
def garden(rounds, screw=lambda r: 1., wob=.1):
    o = ["soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"]
    for i, r in enumerate(rounds): w = (1 + wob, 1 - wob)[i % 2]; o += [L(r, "thick stick", 5), L(r, "long screw", f"{5 * screw(r) * w:.3f}"), L(r, "middle stick", 4.9)]
    return "\n".join(o) + "\n"
ONE, TWO_, NEAR = range(1, 13), range(41, 49), lambda r: 1.035      # NEAR: not decided, but more than half way against the middle stick
def test_half_way_is_the_rule_of_the_paper():
    sys.path.insert(0, F.REPO + "/docs/report/paper/garden_pulls"); import random, two_steps as TS
    if not hasattr(TS, "goes_on"): pytest.skip("the paper has the older rule")
    d = lambda r, l, h: dict(ratio=r, low=l, high=h); assert F.A.goes_on({}, d(1.2, .9, 1.6))[0] and not F.A.goes_on(d(.95, .7, 1.29), d(1.1, .8, 1.51))[0] and not F.A.goes_on({}, {})[0]
    q = random.Random(2)
    for _ in range(2000): t, m = ([q.uniform(.8, 1.2), q.uniform(.6, 1), q.uniform(1, 1.6)] for _ in "ab"); assert F.A.goes_on(d(*t), d(*m))[0] == TS.goes_on(t, m)
def test_step_two_counts_only_if_step_one_did_not_decide(tmp_path):
    a = go(tmp_path, garden(ONE, NEAR)); assert a["kind"] == "muddle" and a["step"] == 1 and "numbers 41 to 48" in a["text"]; said(a, "Half way or more", "ong screw / middle stick")
    s = go(tmp_path, garden([*ONE, *TWO_], lambda r: 1. if r < 41 else 1.4)); assert s["kind"] == "stop" and s["step"] == 1 and s["Q"][0]["rounds"] == 12 and "no clear difference in this ground" in s["text"]; said(s, "Under half way: stop", "from 41 on are not used")
    b = go(tmp_path, garden([*ONE, *TWO_], lambda r: 1.4 if r > 40 else NEAR(r))); assert b["step"] == 2 and b["Q"][0]["rounds"] == 20 and "on day three" in b["may"][3]; said(b, "did not decide, so the rounds from 41 on count too"); assert "no line in" not in "\n".join(b["said"])
    c = go(tmp_path, garden([*ONE, *TWO_], lambda r: .5 if r > 40 else 1.4)); d = go(tmp_path, garden(ONE, lambda r: 1.4)); assert c["kind"] == d["kind"] == "yes" and c["step"] == 1 and c["Q"] == d["Q"]; said(c, "The rounds from 41 on are not used")
    e = go(tmp_path, garden([*ONE, *range(41, 45)], NEAR)); said(e, "Only 4 of the 8 more rounds are there: go on"); assert e["step"] == 1 and e["Q"] == a["Q"]; f = go(tmp_path, garden([*ONE, *TWO_], lambda r: NEAR(r) if r < 41 else .93)); assert f["kind"] == "muddle" and "last look" in f["text"]
    assert go(tmp_path, garden(range(1, 7), lambda r: 1.4))["kind"] == "early"
def test_the_range_is_97_percent_and_the_other_pairs_keep_95(tmp_path):
    from scipy import stats
    for n in range(1, 31): assert abs(F.A.T985[n] - stats.t.ppf(.985, n)) < 6e-4 and abs(F.A.T975[n] - stats.t.ppf(.975, n)) < 6e-3
    q = go(tmp_path, garden(ONE))["Q"][0]; import math, statistics as st; d = [math.log(1.1), math.log(.9)] * 6; w = stats.t.ppf(.985, 11) * st.stdev(d) / 12 ** .5; assert abs(q["low"] / math.exp(st.mean(d) - w) - 1) < 2e-3
    assert [F.A.level(*p) for p in F.A.PAIRS] == [95, 97, 95, 95, 97, 95]
def test_the_other_program_takes_the_same_rounds(tmp_path):
    f = tmp_path / "INVENTED_x.csv"
    for scr, n in ((lambda r: 1.4 if r < 41 else .5, 12), (lambda r: NEAR(r), 20), (lambda r: 1., 12)): f.write_text(garden([*ONE, *TWO_], scr)); p, _ = F.A.read(str(f)); assert F.A.compare(p, "long screw", "thick stick")["rounds"] == n and ("41 on are not used" in F.A.report(p, F.A.prediction(), True)) == (n == 12)
def test_look_at_the_film_says_which_film(tmp_path):
    """the slip is said aloud in the film and printed on page 8. Round 2, long screw is slip 4, the middle stick of round 8 slip 23"""
    from garden_order import ORDER, film
    assert film(2, "long screw") == " (its film: slip 4)" and film(8, "middle stick") == " (its film: slip 23)" and film(16, "long screw") == "" == film(1, "plate") and "slip 52" in film(16, "long screw", "again, slip 52")
    N = dict(T="thick stick", L="long screw", M="middle stick"); K = dict(T=6, L=5, M=4); L = [f"settled soil,{r},{N[c]},{1.2 if (r, c) == (2, 'L') else K[c] + r / 20:.2f},0,{'limit' if (r, c) == (3, 'T') else 'out'},MADE UP" for r in range(1, 7) for c in ORDER[r]]
    said = " ".join(F.clean("soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + "\n".join(L))[2]); assert "(its film: slip 4)" in said and "Please look at the film (its film: slip 8)." in said, said
