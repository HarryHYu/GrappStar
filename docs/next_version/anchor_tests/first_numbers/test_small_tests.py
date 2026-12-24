"""python -m pytest -q docs/next_version/anchor_tests/first_numbers      Every number is made up."""
import os, re, subprocess, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import from_phone as F, small_tests as M
T = F.kit_program(); words = lambda s: re.sub(r"[\s*_<>|]+", " ", re.sub(r"</?b>", "", s)).strip()
def paper(name, text): return M.from_paper("\n".join([",".join(M.HEADS[name])] + text), T)
def sheet(f):
    if f.endswith(".pdf"): return words(subprocess.run(["pdftotext", os.path.join(M.REPO, f), "-"], capture_output=True, text=True, check=True).stdout) + " " + words(subprocess.run(["pdftotext", "-layout", os.path.join(M.REPO, f), "-"], capture_output=True, text=True, check=True).stdout)
    return words(open(os.path.join(M.REPO, f), encoding="utf-8").read())
@pytest.mark.parametrize("k", M.RULES)
def test_the_rule_stands_on_the_sheet(k):
    f, w = M.RULES[k]
    if not os.path.exists(os.path.join(M.REPO, f)): pytest.skip("sheet not in this checkout")
    t = sheet(f); assert words(w) in t, (f, w)
def test_every_rule_is_used():
    s = open(H + "/small_tests.py").read(); assert not [k for k in M.RULES if s.count(f'"{k}"') < 1]

def drill(right=30, wrong=5, flat=28, bed=40, kg=45, go="yes", w=True, m40=True, wet="moist"):
    L = []; line = lambda g, p, l, way, d: f"{g},{p},{l},{way},{d // 2},{d * 3 // 4},{d if m40 else ''},{go if d > 20 else ''},{wet}"
    for d in (0, 1, 2): L += [line("ordinary", 150, 45, "right", right + d), line("ordinary", 150, 20, "right", flat + d), line("ordinary", 1000, 45, "right", kg + d), line("bed", 1000, 45, "right", max(kg, 1) + d), line("bed", 150, 45, "right", bed), line("bed", 150, 20, "right", bed)] + ([line("ordinary", 150, 45, "wrong", wrong + d)] if w else [])
    return M.from_paper("\n".join([",".join(M.HEADS["drill"]) + ",wet"] + L), T)[0]["sentence"]
def test_a_no_needs_moist_ground():
    """no door NO from dry ground alone. The paper table says it in a column wet, a table without it is asked back"""
    def say(ordinary, bed):
        L = [f"first,{g},{p},{l},{w},,,4,no,{x}" for g, p, l, w, x in (("ordinary", 150, 45, "right", ordinary), ("ordinary", 150, 20, "right", ordinary), ("ordinary", 150, 45, "wrong", ordinary), ("ordinary", 1000, 45, "right", ordinary), ("bed", 1000, 45, "right", bed)) for _ in range(3)]
        return M.from_paper("part," + ",".join(M.HEADS["drill"]) + ",wet\n" + "\n".join(L), T)[0]["sentence"]
    assert "Plan NO" in say("moist", "moist") and "Plan NO" in say("watered", "dry") and "Plan NO" in say("dry", "soaked"); assert "Too dry to say. Water one spot (one can, two evenings before) and try again." in say("dry", "dry"); assert "Not decided" in say("", "")
    with pytest.raises(M.Bad, match="wet"): say("damp", "damp")
def test_drill():
    assert "Plan YES" in drill() and "ten more tries" in drill(); assert "does not count yet" in drill(w=False) and "WRONG way" in drill(w=False); assert "Your hand pushed it in" in drill(wrong=24)
    assert "Your hand" in drill(right=30, wrong=21) and "Plan YES" in drill(right=30, wrong=20)                                            # exactly 1 cm deeper counts
    assert "Plan HALF, road A" in drill(right=12) and "Plan HALF, road B" in drill(right=12, bed=12); assert "Plan NO" in drill(right=4, flat=3, kg=5, bed=5); assert "Plan HALF" in drill(flat=8)
    with pytest.raises(M.Bad, match="still going"): paper("drill", ["ordinary,150,45,right,5,25,,"])
    with pytest.raises(M.Bad, match="less deep"): paper("drill", ["ordinary,150,45,right,15,5,,"])
def test_dry_or_moist_goes_to_the_test_kit():
    """the word beside the drill lines reaches the test kit, which decides about dry ground (no door NO from dry ground alone)"""
    head = ",".join(M.HEADS["drill"]) + ",wet\n"; read = lambda w: M.table(head + f"ordinary,1000,45,right,2,3,4,,{w}")
    assert [read(w)[1][0]["wet"] for w in ("dry", "Moist", "wet", "soaked", "watered", "")] == ["dry", "moist", "soaked", "soaked", "watered", ""]; assert not read("rainy")[1] and "wet" in read("rainy")[2][0]
    assert M.table(",".join(M.HEADS["drill"]) + "\nordinary,1000,45,right,2,3,4,")[1][0]["wet"] == ""                       # an old table without the column is still read
def test_drill_ten_more():
    base = M.from_paper("part," + ",".join(M.HEADS["drill"]) + ",note\n" + "\n".join(f"first,ordinary,150,{l},{w},10,20,{d},{'yes' if d > 20 else ''}," for l, w, d in ((45, "right", 40), (20, "right", 40), (45, "wrong", 5)) for _ in range(3)) + "\n" + "\n".join(f"repeat,ordinary,150,{l},right,10,12,{40 if i < k else 12},{'yes' if i < k else ''}," for l, k in ((45, 8), (20, 4)) for i in range(10)), T)[0]; assert "less than 5 times" in base["sentence"] and "Plan HALF" in base["sentence"]

def hour(a, b, c, h, ten=(), press=.9, hole="no", turn=80, key="off", line="loose"):
    L = [f"{i + 1},{(.6, .9, 1.5)[i % 3]},no,4,{turn},{line},{key},{(a, b, c)[i % 3][i // 3]}" for i in range(9)] + [f"{10 + i},.9,yes,10,{turn},loose,off,{x}" for i, x in enumerate(h)] + [f"{13 + i},{press},{hole},4,80,loose,off,{x}" for i, x in enumerate(ten)]; return paper("first_hour", L)[0]
def test_first_hour():
    lo, no = (.3, .4, .5), (.5, .7, 1.)
    s = lambda *a, **k: hour(*a, **k)["sentence"]; assert "3 kg rover: set ten more" in s(lo, (2.6, "3+", 1), lo, no); assert "2 kg rover: set ten more" in s((1.8, 1.9, .2), no, lo, no)
    assert "can set this screw" in s(lo, (2.6, 3, 1), lo, no, [2.5] * 8 + [1] * 2) and "Only 7 of 10" in s(lo, (2.6, 3, 1), lo, no, [2.5] * 7 + [1] * 3) and "5 of the ten more" in s(lo, (2.6, 3, 1), lo, no, [2.5] * 5)
    assert "with a hole 2 of 3" in s(lo, no, lo, (3, 3, 1)) and "worth a drawing" in s(lo, no, lo, (3, 3, 1), [3] * 8 + [1] * 2, hole="yes") and "not worth" in s(lo, no, lo, (3, 3, 1), [3] * 7 + [1] * 3, hole="yes")
    assert "cannot set this screw in this soil, and with the hole" in s(lo, no, lo, no) and "wheel test first" in s(lo, (1.6, 2, 1), lo, no) and "no rule for that" in s(lo, (1, 2, 2.6), lo, no); assert "Not all 12" in s(lo, no, lo, no[:2])
    r = hour(lo, no, lo, no, turn=250, key="stuck"); t = " ".join(r["notes"]); assert "more than 200 g to turn in 12" in t and "stuck 9 times" in t; assert "Plan" not in r["sentence"] and "1.5" in hour((.1, .1, .1), no, (3, 3, 3), no)["notes"][2] and "drop the small screw" in hour((.1, .1, .1), no, (3, 3, 3), no)["sentence"]      # a pass at 1.5 kg helps no rover of 2 or 3 kg

def test_drops():
    s = lambda k, n=10: paper("drops", [f"{i + 1},{'yes' if i < k else 'no'}" for i in range(n)])[0]["sentence"]; assert "dead" in s(5) and "ten more" in s(6) and "ten more" in s(7) and "passed" in s(8) and "go on to ten" in s(4, 6)
    two = lambda a, b, n=10: paper("drops", [f"{i + 1},{'yes' if i < a or 10 <= i < 10 + b else 'no'}" for i in range(10 + n)])[0]["sentence"]; assert "passed" in two(7, 8) and "dead" in two(7, 7) and "passed" in two(6, 9) and "dead" in two(6, 8) and "4 of the ten more" in two(7, 4, 4)
def test_scoop_pulls():
    s = lambda v, e="out": paper("scoop_pulls", [f"{i + 1},{x},{e}" for i, x in enumerate(v)])[0]["sentence"]; assert "dead" in s([4, 4, 4, 4, 5]) and "stays in the race" in s([4.3] * 5) and "go on to five" in s([5] * 4)
    r = paper("scoop_pulls", ["1,0,out", "2,0,out", "3,0,out", "4,7,limit", "5,7,limit"])[0]["sentence"]; assert "no rule for that" in r
def test_wheel_outside_has_six_rounds():
    s = lambda b, n=6: paper("wheel", [f"outside,{i + 1},{b[i % len(b)]},2.5,5" for i in range(n)])[0]["sentence"]
    assert "twice as strong" in s([5]) and "half as strong again" in s([4]) and "In between" in s([3]) and "twice as strong" in s([5, 5, 5, 5, 5, 2]) and "In between" in s([5, 5, 2]) and "we were wrong" in s([2]) and "3 of 6" in s([5], 3) and "rule for 6" in s([5], 8)
def test_wheel():
    s = lambda b, t=100, n=8, w="table", c=240: paper("wheel", [f"{w},{i + 1},{b[i % len(b)]},{t},{c}" for i in range(n)])[0]; assert "twice as strong" in s([200])["sentence"] and s([150])["sentence"] == "Turning wheels really help." and "does not help much" in s([110])["sentence"]
    assert "eight more rounds" in s([150, 150, 150, 80])["sentence"] and "Not shown: either" in s([300, 300, 300, 90])["sentence"] and "do all eight" in s([200], n=7)["sentence"]; assert "0.42" in " ".join(s([200])["notes"]) and "2 and 3 kg" in " ".join(s([200])["notes"])
    with pytest.raises(M.Bad): paper("wheel", ["outside,1,5,2.5,"])
    two = paper("wheel", [f"table,{i},300,200,240" for i in range(1, 9)] + [f"outside,{i},5,1.5,5" for i in range(1, 7)]); assert len(two) == 2 and "believe the big one" in " ".join(two[1]["notes"])
def test_sand(tmp_path):
    def s(lock, free, scoop, turn=None, n=6, top=""): f = tmp_path / "s.csv"; f.write_text(top + "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + "".join(f"dry sand,{i},cart locked,{lock},4,out,\ndry sand,{i},cart free,{free},1,out,\ndry sand,{i},one scoop,,{scoop},out,\n" + (f"dry sand,{i},cart turned,{turn},,out,\n" if turn is not None else "") for i in range(1, n + 1))); return {q["test"]: q["sentence"] for q in M.sand(str(f))}
    a = s(5, 2.4, 5.5, 1); assert "twice as strong" in a["Sand day: free wheels"] and "half as strong again" in s(5, 2.9, 5.5)["Sand day: free wheels"] and "In between" in s(5, 3.6, 5.5)["Sand day: free wheels"] and "first rule" in a["Sand day: free wheels"] and "clearly more" in a["Sand day: the scoop against the cart with free wheels"] and "In between" in a["Sand day: the scoop against the cart with locked wheels"] and "stays open" in a["Sand day: wheels turned by a helper"]
    assert "too close" in s(5, 2.4, 5.5, 1.8)["Sand day: wheels turned by a helper"] and "closed" in s(5, 2.4, 5.5, 2.6)["Sand day: wheels turned by a helper"] and "do not help" in s(4, 4.2, 5)["Sand day: free wheels"]
    e = s(5, 2.4, 5.5, 1, n=3); assert "a hint for the report" in e["Sand day: free wheels"] and e["Sand day: wheels turned by a helper"] == "3 of 6 rounds, go on, the answer comes after round 6." and e["Sand day: the scoop against the cart with locked wheels"] == "3 of 5 rounds, go on, the answer comes after round 5."      # no tendency before the planned number
    for n in (4, 5): e = s(5, 2.4, 5.5, 1, n=n, top="# ended: dry sand\n"); assert "Is the morning over" in s(5, 2.4, 5.5, 1, n=n)["Sand day: free wheels"] and "twice as strong" in e["Sand day: free wheels"] and "stays open" in e["Sand day: wheels turned by a helper"]          # 4 or 5 of 6: only when the morning was over
    assert s(5, 2.4, 5.5, 1, n=3, top="# ended: dry sand\n")["Sand day: wheels turned by a helper"] == "Ended after 3 of 6: no answer, 3 rounds kept."; assert not any(q["notes"] for q in M.sand(str(tmp_path / "s.csv")))
def test_half_speed(tmp_path):
    def s(h, t=1): f = tmp_path / "s.csv"; f.write_text("soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + "".join(f"dry sand,{i},cart half speed,{h},{h},out,\ndry sand,{i},cart turned,{t},,out,\n" for i in range(1, 6))); return {q["test"]: q["sentence"] for q in M.sand(str(f))}["Sand day: wheels turned too slowly"]
    assert "must run faster" in s(4) and "does not matter" in s(2) and "In between" in s(2.5)
def cup(g, screw=None, n=5, how="dug", mat="salt"): return M.cup(T.do_s1([dict(material=mat, shape="scoop", extra="none", cup_g=float(g), how=how, left_out="no", date="2026-12-28")] * n + ([dict(material=mat, shape="scoop", extra="screw", cup_g=float(screw), how="slid" if screw < 25 else "dug", left_out="no", date="2026-12-28")] * 5 if screw else []))[0])["sentence"]
def test_table():
    assert "about 5 kg" in cup(160) and "weaker" in cup(75) and "the ten drops decide" in cup(45) and "tape the small screw" in cup(20, how="slid") and "The ten drops decide" in cup(20, 20, how="slid") and "the ten drops decide" in cup(20, 90, how="slid") and "3 of 5" in cup(160, n=3); assert "weaker" in cup(96, mat="sand")
def test_three_screws():
    def s(short, long=(), **r): return M.set_before(dict(tips=[dict(tip="short", x=list(short))] + ([dict(tip="long", x=list(long))] if long else []), **r))["sentence"]
    five, three = {}, dict(rover="3", push=.9, mark=2.5)
    assert "passed for such a rover" in s((4, 4.5, 1)) and s((2.6, 3.1, 1.4)).endswith("not passed, stop here.") and "finish the three" in s((4, 4)) and "not passed" in s((1, 1, 1), (3, 3, 3))      # 2.5 kg is no pass for the 5 kg rover
    assert "2 of 3 held the 2.5 kg that a 3 kg rover" in s((2.6, 1.4, 3.1), **three) and "three more with the long point" in s((1, 1, 3), **three) and "use the long point" in s((1, 1, 3), (2.6, 2.7, 3), **three) and "with the long point 2 of 3" in s((1, 1, 3), (2.6, 2.7, 1), **three) and "1.8 kg that a 2 kg rover" in s((1.8, 1.9, 1), rover="2", push=.6, mark=1.8)
def test_winch():
    s = lambda k, n, v: M.winch(dict(verdict=v, kinds=[dict(kind="free", good=dict(k=k, n=n))]))["sentence"]; assert "it works" in s(4, 5, "works") and "under 4 of 5" in s(3, 5, "open") and "hand pushes" in s(5, 5, "cure") and "go on to five" in s(2, 3, "few")
def test_wrong_lines_are_named_and_the_forms_are_empty(tmp_path):
    k, r, said = M.table("drop,nose_down\n1,yes\n2,perhaps\n3,no,1\n"); assert len(r) == 1 and "Line 3" in said[0] and "too many commas" in said[1]
    for n in M.HEADS:
        t = open(f"{H}/paper/{n}.csv").read(); assert M.kind(t) == n and M.table(t)[1:] == ([], [])
    old = {n: open(f"{H}/paper/{n}.csv").read() for n in M.HEADS}; M.write_paper(); assert old == {n: open(f"{H}/paper/{n}.csv").read() for n in M.HEADS}
def test_one_command(tmp_path):
    a, b = tmp_path / "drops.csv", tmp_path / "my_wheel.csv"; a.write_text("drop,nose_down,note\n" + "".join(f"{i},yes,PRETEND\n" for i in range(10))); b.write_text(",".join(M.HEADS["wheel"]) + "\n" + "".join(f"table,{i},200,100,240\n" for i in range(8)))
    r = subprocess.run([sys.executable, H + "/from_phone.py", a, b], capture_output=True, text=True); assert not r.returncode, r.stderr; assert "PRETEND: The nose" in r.stdout and "Turning wheels really help" in r.stdout and "Rule: TEST_SHEET.pdf" in r.stdout; assert "PRETEND" in (tmp_path / "small_tests_ready/PRETEND_SMALL_TESTS.html").read_text()
    a.write_text("drop,nose_down\n1,perhaps\n"); r = subprocess.run([sys.executable, H + "/from_phone.py", a], capture_output=True, text=True); assert r.returncode and "Traceback" not in r.stderr and "perhaps" in r.stderr
def test_wrong_way_on_paper_joins_the_phone(tmp_path):
    import glob; f = tmp_path / "drill.csv"; f.write_text("ground,push_g,lean_deg,way,mm10,mm20,mm40,going,note\n" + "".join(f"ordinary,150,45,wrong,4,5,{6 + i},,PRETEND\n" for i in range(3))); k = glob.glob(H + "/pretend/PRETEND_GrappStar*.txt")[0]
    r = subprocess.run([sys.executable, H + "/from_phone.py", f, k, "--out", tmp_path / "o"], capture_output=True, text=True); assert not r.returncode, r.stderr; assert "Plan YES" in r.stdout and "right way 29 mm, wrong way 7 mm" in r.stdout and r.stdout.count("THE DRILL BY HAND") == 1

def test_ribs_and_bites_of_the_kit():
    """S8 and S9: every verdict of testkit/analyse.py has its sentence, and the numbers in it are the right ones"""
    way = lambda s, r: dict(smooth=dict(size=dict(median=s)), ribs=dict(size=dict(median=r)))
    for v, n, k, w in (("few", 2, 2, "2 of 5 pairs, go on, the answer comes after pair 5."), ("easy", 5, 5, "too easy"), ("helps", 5, 5, "5 of 5 pairs: they help this cart"), ("wrong", 5, 2, "only 2 of 5 pairs: we were wrong"), ("open", 5, 4, "no rule")): assert w in M.ribs(dict(way(2, 8), n=n, wins=k, verdict=v))["sentence"]
    line = lambda s, y, n=10: dict(start=s, yes=y, n=n)
    for nx, row, L, w in (("few", "air30", [line("air30", 4, 6)], "Not decided: dropped from 30 cm, 4 bitten, 2 misses. Go on until 8 bites or 3 misses"), ("few", "hand", [line("air30", 5)], "Not decided: 5 misses, 8 of 10 cannot be reached. Now up to ten tries, set down by hand."), ("few", "hand", [line("air30", 6, 9)], "3 misses, 8 of 10 cannot be reached"), ("few", "coins", [line("air30", 5), line("hand", 2), line("coins", 2, 4)], "Not decided: set down by hand with 8 g of coins, 2 bitten"), ("strong", "air30", [line("air30", 8)], "bit in 8 of 10: a strong yes"), ("strong", "air30", [line("air30", 8, 8)], "8 of 8 so far, that is enough: a strong yes"),
                          ("lies", "hand", [line("air30", 5), line("hand", 9)], "by hand it bit in 9 of 10"), ("weak", "coins", [line("air30", 5), line("hand", 2), line("coins", 8)], "a weak yes"), ("no", "coins", [line("air30", 5), line("hand", 2), line("coins", 3)], "Also with coins 7 misses, 8 of 10 cannot be reached: do not print")): assert w in M.bites(dict(material="salt", lines=L, next=nx, row=row))["sentence"], (nx, row)
    if hasattr(T, "do_s8"):                                                     # the kit knows them: from its rows to the sentence
        row = lambda i, **k: dict(date="2000-01-01", left_out="no", nr=float(i), **k); S8 = [row(i, round=float(i), wheels=w, way_cm=c) for i in range(1, 6) for w, c in (("smooth", 2.), ("ribs", 7.))]; S9 = [row(i, material="salt", start=s, bite="yes" if i <= k else "slid") for s, k in (("air30", 6), ("hand", 9)) for i in range(1, 11)]
        R = dict(S1=[], S3=[], S4=[], S8=T.do_s8(S8), S9=T.do_s9(S9)); o = M.from_kit(R, dict(S8=S8, S9=S9), T); assert "they help this cart" in o[0]["sentence"] and "by hand it bit in 9 of 10" in o[1]["sentence"]
        g = M.kit_guesses(R); assert g == {"RIBS-smooth": (2, 5), "RIBS-ring": (7, 5), "RIBS-pairs": (5, 5), "DIGIN-SCOOP-30cm-2": (6, 10)}
    assert M.kit_guesses({}) == {}
def test_the_new_boxes_of_the_kit():
    """first hour, drops, wheels and three screws typed into the other page: 300 made-up tables get the same verdict here and in testkit/analyse.py"""
    import random; r = random.Random(3); seen = set()
    says = dict(S5=dict(few="Not all 12", ten="ten more", go="can set this screw", cannot="cannot set this screw in this soil.", hole="is worth a drawing", nohole="not worth a drawing", drop="A rover of 3 kg cannot", wheel="do the wheel test first", mixed="no rule"), S6=dict(few="go on to ten", dead="dead", again="ten more", passed="passed"),
                S7=dict(few="rounds are complete", over="rounds are complete", low="does not help much", two="twice as strong", helps="Turning wheels really help.", more="eight more rounds", open="scatter too much"), S3=dict(few="finish the three", slide="passed for", slide_long="use the long point", long="three more with the long point", stop="stop here"))
    for i in range(300):
        c = dict(soil_no=1., soil_kind="loam_settled", date="2000-01-01", left_out="no"); mid = r.choice((1, 1.6, 2, 2.6, 3)); kg = lambda: round(min(3, max(.1, r.gauss(mid, .6))), 1); L = [(p, h) for p, h in ((.6, "no"), (.9, "no"), (1.5, "no"), (.9, "yes")) for _ in range(r.choice((3, 3, 3, 13, 5)) - (r.random() < .05))]
        S5 = [dict(c, press_kg=p, hole=h, nr=float(n), depth_cm=5., line="loose", key="off", turning_g=60., peak_kg=kg(), ended="moved") for n, (p, h) in enumerate(L)]; q = r.choice((.4, .65, .75, .9)); S6 = [dict(c, nr=float(n), nose="yes" if r.random() < q else "no") for n in range(r.choice((7, 10, 14, 20)))]; f = r.choice((1, 1.3, 1.5, 2.2))
        S7 = [dict(c, material="salt", friction_g=85., round=float(n), nr=float(n), wheels=w, cup_g=round(150 * (f if w == "blocked" else 1) * r.gauss(1, .2))) for n in range(r.choice((6, 8, 8, 16))) for w in ("blocked", "turning")]; rov = r.choice("235"); S3 = [dict(c, rover_kg=rov, tip=t, nr=float(n), depth_cm=5., peak_kg=kg() + (rov == "5"), ended="moved") for t in ("short", "long")[:r.choice((1, 2))] for n in range(3)]
        rows = dict(S5=S5, S6=S6, S7=S7); R = dict(S1=[], S4=[], S3=T.do_s3(S3, {}), S5=T.do_s5(S5, {}), S6=T.do_s6(S6), S7=T.do_s7(S7)); o = M.from_kit(R, rows, T); assert len(o) == 4
        for k, a, v in zip(("S5", "S6", "S7", "S3"), o, (R["S5"][0]["next"], R["S6"]["verdict"], R["S7"][0]["verdict"], R["S3"][0]["next"])): seen.add((k, v)); assert says[k][v] in a["sentence"], (k, v, a["sentence"], a["notes"])
        assert f"share, turning: {R['S7'][0]['share']:.2f}" in "".join(o[2]["notes"]) or R["S7"][0]["verdict"] == "few"
    assert len(seen) >= 18, sorted(seen)
