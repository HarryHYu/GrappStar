"""python3 -m pytest -q scripts/test_after_a_test.py      about 2 minutes. Every number in here is INVENTED. The tests work in a stand-in for the project, never in the real folders."""
import glob, hashlib, json, os, re, shutil, subprocess, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); REAL = os.path.dirname(H)
import after_a_test as X, after_a_test_invented as I
def tree(d): return {os.path.relpath(os.path.join(a, f), d): hashlib.sha1(open(os.path.join(a, f), "rb").read()).hexdigest() for a, _, L in os.walk(d) for f in L if "__pycache__" not in a}
MINE = ("docs/report", "testkit/data")
@pytest.fixture
def root(tmp_path):
    """the project, with links to everything that is only read and copies of everything that may be written. No link to a PDF of the report: whoever writes through a link writes into the real file"""
    r = tmp_path / "project"; r.mkdir()
    def link(a, b, own):
        os.makedirs(b, exist_ok=True)
        for n in os.listdir(a):
            if n not in own and not os.path.lexists(os.path.join(b, n)): os.symlink(os.path.join(a, n), os.path.join(b, n))
    link(REAL, r, ("docs", "testkit", ".git")); link(REAL + "/docs", r / "docs", ("report",)); link(REAL + "/docs/report", r / "docs/report", ("GrappStar_Report.md", "GrappStar_Report.pdf", "short", "predictions", "measured", "garden")); link(REAL + "/testkit", r / "testkit", ("data", "results")); (r / "testkit/data").mkdir()
    shutil.copy(REAL + "/docs/report/GrappStar_Report.md", r / "docs/report"); shutil.copytree(REAL + "/docs/report/predictions", r / "docs/report/predictions", ignore=shutil.ignore_patterns("__pycache__")); return str(r)
def own(root): return {k: v for d in ("testkit/data", "docs/report/predictions", "docs/report/measured", "docs/report/garden") for k, v in {d + "/" + a: b for a, b in tree(os.path.join(root, d)).items()}.items()} | {"report": hashlib.sha1(open(root + "/docs/report/GrappStar_Report.md", "rb").read()).hexdigest()}
def give(tmp_path, name, text, enc="utf-8"): d = tmp_path / "downloads"; d.mkdir(exist_ok=True); f = d / name; f.write_bytes(text if isinstance(text, bytes) else text.encode(enc)); return str(f)
def go(root, *a): r = subprocess.run([sys.executable, H + "/after_a_test.py", *a, "--root", root], capture_output=True, text=True); assert "Traceback" not in r.stdout + r.stderr, r.stderr; return r.returncode, r.stdout
def stop(root, *a): before = own(root); c, t = go(root, *a); assert c == 1 and t.startswith("STOP. ") and own(root) == before, t; return t
report = lambda root: open(root + "/docs/report/GrappStar_Report.md", encoding="utf-8").read()

WANT = {("drill", "yes"): "Plan YES", ("drill", "no"): "Plan NO", ("drill", "muddle"): "Plan HALF", ("first_hour", "yes"): "3 of 3 held 2.5 kg", ("first_hour", "no"): "drop the small screw", ("first_hour", "muddle"): "do ten more with the hole", ("garden", "yes"): "held clearly more than a stick as thick as its core", ("garden", "no"): "held clearly less than a stick of its full width", ("garden", "muddle"): "No clear difference in this ground",
        ("sand1", "yes"): "less than half: the door", ("sand1", "no"): "half or more: a light anchor", ("sand1", "muddle"): "too close to call", ("sand2", "yes"): "stays in the race", ("sand2", "no"): "no scoop for a 3 kg rover", ("sand2", "muddle"): "In between"}
def test_fifteen_invented_files_are_shown_and_never_kept(root, tmp_path):
    before = own(root); L = I.write(tmp_path / "invented"); assert len(L) == 15
    for (t, k), f in L.items():
        text = X.run([f], root); assert "THESE NUMBERS ARE INVENTED" in text and WANT[t, k] in text, (t, k, text); five = [l for l in text.splitlines() if re.match(r"[1-5]\. ", l)]; assert len(five) == 5 and all(re.match(r"\d\. INVENTED: ", l) for l in five)
    assert own(root) == before
def test_invented_numbers_may_not_lie_in_the_project():
    with pytest.raises(SystemExit, match="Not inside the project"): I.write(REAL + "/testkit/data")
def test_our_own_example_without_its_mark_is_still_invented(root, tmp_path):
    f = glob.glob(REAL + "/docs/next_version/anchor_tests/first_numbers/pretend/PRETEND_garden_clear_yes.csv")[0]; t = open(f).read().replace("PRETEND", ""); before = own(root); assert "our own example" in X.run([give(tmp_path, "my_pulls.csv", t)], root) and own(root) == before
@pytest.mark.parametrize("t,k", list(WANT))
def test_as_if_real(root, tmp_path, t, k):
    """the same numbers without the mark, in the stand-in: kept, written, the second time nothing new, and taken back without a trace"""
    before = own(root); f = give(tmp_path, *I.one(t, k, mark="")); c, text = go(root, f, "--day", "2027-01-03"); assert c == 0 and WANT[t, k] in text and "INVENTED" not in text, text
    five = [l for l in text.splitlines() if re.match(r"[1-5]\. ", l)]; assert [l[3:].split(":")[0] for l in five] == ["What I got", "What came out", "What it means", "What we guessed before", "What comes next"]
    top = text[:text.index("\n\n")]; assert top.startswith("FOR THE STUDENT") and len(top.splitlines()) == 4 and not re.search(r"\w\.(pdf|md|py|csv)\b", top), top
    r = report(root); assert r.count(X.OPEN) == 1 and WANT[t, k] in r and r.index(X.OPEN) < r.index("## Appendix D."); facts = open(root + "/docs/report/measured/FACTS.md").read(); assert WANT[t, k] in facts and os.path.exists(root + "/docs/report/measured/LOGBOOK_FACTS.html") and X.NEVER in facts
    assert ("Your plan now: docs/report/after_the_drill_test/PLAN_" + WANT[t, k][5:] in text) == (t == "drill"); assert os.path.exists(root + "/docs/report/predictions/RESULT.md") and "Traceback" not in text and "did not run" not in text; mid = own(root)
    c, again = go(root, f); assert c == 0 and "I HAVE THESE NUMBERS ALREADY" in again and own(root) == mid
    c, u = go(root, "--undo"); assert c == 0 and "Taken back" in u and own(root) == before; assert "nothing to take back" in stop(root, "--undo")
def test_garden_draws_its_picture_and_names_the_page(root, tmp_path):
    """the picture comes by itself into measured, the page to print is only named, and only after round 12"""
    page = REAL + "/docs/report/is_it_normal/"; before = tree(page); c, t = go(root, give(tmp_path, *I.one("drill", "yes", mark=""))); assert c == 0 and "is_it_normal" not in t
    c, t = go(root, give(tmp_path, *I.one("garden", "yes", mark=""))); assert c == 0 and X.NORMAL in t and os.path.exists(root + "/docs/report/measured/normal.png") and "normal.png" in open(root + "/docs/report/measured/FACTS.html").read()
    sys.path.insert(0, page); import picture; own_, fake = picture.mine(root + "/docs/report/predictions/my_pulls.csv"); assert len(own_) == 3 and not fake and picture.PRED.endswith("docs/report/predictions/")
    c, t = go(root, "--undo"); assert c == 0 and "draw it once more" in t and not os.path.exists(root + "/docs/report/measured/normal.png"); c, t = go(root, "--undo"); assert c == 0 and "draw it once more" not in t; assert "is_it_normal" not in X.run([give(tmp_path, *I.one("garden", "yes"))], root) and tree(page) == before
@pytest.mark.parametrize("name,says,guess,saved", [("S8_ribs", "5 of 5 pairs: they help this cart", "Pairs won by the ribs: we said 5 of 5", "RIBS-pairs,5,5"), ("S9_small_scoop_bites", "by hand it bit in 9 of 10", "Dropped from 30 cm: we said 6", "DIGIN-SCOOP-30cm-2,6,10")])
def test_a_phone_file_with_only_ribs_or_only_the_small_scoop(root, tmp_path, name, says, guess, saved):
    """the made-up tables of the phone page: shown but never kept with their mark; without it kept, compared with our guesses, and taken back without a trace"""
    t = open(REAL + f"/testkit/tests/made_up/MADE_UP_{name}.csv").read(); before = own(root); s = X.run([give(tmp_path, name + ".csv", t)], root); assert "INVENTED" in s and says in s and own(root) == before
    c, s = go(root, give(tmp_path, name + ".csv", t.replace("MADE UP", ""))); assert c == 0 and says in s and guess in s and "INVENTED" not in s; assert saved in open(root + "/docs/report/predictions/measured.csv").read(); assert go(root, "--undo")[0] == 0 and own(root) == before
def test_a_whole_month(root, tmp_path):
    before, states = own(root), []
    for t in I.TESTS:
        n, x = I.one(t, "yes", mark="")
        if t == "garden": x1 = "\n".join(l for l in x.splitlines() if not re.match(r"settled soil,(7|8|9|1\d),", l)) + "\n"; states.append(own(root)); c, s = go(root, give(tmp_path, n, x1)); assert c == 0 and "6 of 12 rounds, go on, the answer comes after round 12." in s       # the first morning
        states.append(own(root)); c, s = go(root, give(tmp_path, n, x), "--day", I.DAY[t]); assert c == 0, s
    r = report(root); assert r.count(X.OPEN) == 1 and all(q in r for q in ("The drill by hand", "The first hour with the small screw", "The garden pulls", "Sand morning 1, the cart", "Sand morning 2, the scoop")); s = open(root + "/docs/report/predictions/sand_short.csv").read(); assert s.count("cart free") == 3 and s.count("one scoop") == 5 and s.count("cart locked") == 7
    assert "3 January 2027" in r and "10 January 2027" in r and len(glob.glob(root + "/testkit/data/*.txt")) == 2; m = open(root + "/docs/report/predictions/measured.csv").read(); assert "FIRSTHOUR-900-holds,3,3" in m
    for q in reversed(states): assert go(root, "--undo")[0] == 0 and own(root) == q
    assert own(root) == before
def test_broken_empty_and_wrong_files(root, tmp_path):
    n, x = I.one("drill", "yes", mark=""); s = lambda name, t, **k: stop(root, give(tmp_path, name, t, **k))
    assert "is empty" in s("my_pulls.csv", " \n"); assert "cut off" in s(n, x[:len(x) // 2]); assert "I do not know what is in" in s("notes.txt", "Hello, this is my shopping list\nmilk"); assert "spreadsheet file" in s("my_pulls.xlsx", b"PK\x03\x04 and so on"); assert "picture or a PDF" in s("photo.jpg", b"\xff\xd8\xff\xe0 xx"); assert "the page itself" in s("ENTER_PULLS.html", "<!DOCTYPE html><html>")
    assert "cannot find the file" in stop(root, "no_such_file.csv"); assert "is a folder" in stop(root, str(tmp_path)); assert "no pull" in s("my_pulls.csv", I.HEAD + "\n"); assert "e-mail address" in s("my_pulls.csv", I.garden("yes", mark="ask me@example.com")); assert "Write the day like this" in stop(root, give(tmp_path, *I.one("sand1", "yes", mark="")), "--day", "3.1.")
    d = json.loads(x[x.index("{"):]); [r.update(mm10="deep") for r in d["rows"]["S2"]]; t = s(n, json.dumps(d)); assert "no try in this file that I can use" in t or "Not enough tries" in t
def test_comma_and_semicolon(root, tmp_path):
    n, x = I.one("garden", "yes", mark=""); comma = re.sub(r"(\d+)\.(\d+)", r"\1,\2", x); semi = "\n".join(l if l.startswith("#") else l.replace(",", ";") for l in x.splitlines()).replace(".", ","); plain = X.run([give(tmp_path, n, x)], root, look=True); pick = lambda t: [l for l in t.splitlines() if l.startswith("2. ")]
    for t in (comma, semi): r = X.run([give(tmp_path, n, t)], root, look=True); assert pick(r) == pick(plain) and "WHAT I DID TO READ IT" in r
    for w in ("sand1", "sand2"):
        n, x = I.one(w, "yes", mark=""); plain = X.run([give(tmp_path, n, x)], root, look=True); semi = "\n".join(l if l.startswith("#") else l.replace(",", ";").replace(".", ",") for l in x.splitlines()); assert pick(X.run([give(tmp_path, n, semi)], root, look=True)) == pick(plain); comma = re.sub(r"(\d+)\.(\d+)", r"\1,\2", x)
        try: assert pick(X.run([give(tmp_path, n, comma)], root, look=True)) == pick(plain)
        except X.Stop as e: assert "I cannot see which one it was" in str(e)                      # 5,3,4: nobody can know, so it stops and guesses nothing
    n, x = I.one("drill", "yes", mark=""); assert pick(X.run([give(tmp_path, n, x)], root, look=True)); c, t = go(root, give(tmp_path, "my_pulls.csv", I.garden("yes", mark="stony, but fine"))); assert c == 0 and "36 usable pulls" in t
def test_other_numbers_need_a_yes(root, tmp_path):
    n, x = I.one("garden", "yes", mark=""); assert go(root, give(tmp_path, n, x))[0] == 0; y = re.sub(r"(settled soil,3,long screw,)[\d.]+", r"\g<1>2.22", x); f = give(tmp_path, "my_pulls (1).csv", y); t = stop(root, f); assert "Round 3, long screw" in t and "2.22" in t and "--replace" in t; c, t = go(root, f, "--replace"); assert c == 0 and "2.22" in open(root + "/docs/report/predictions/my_pulls.csv").read(); assert go(root, "--undo")[0] == 0 and "2.22" not in open(root + "/docs/report/predictions/my_pulls.csv").read()
    n, x = I.one("drill", "yes", mark=""); assert go(root, give(tmp_path, n, x))[0] == 0; d = X_kit(x); d["S2"] = d["S2"][3:]; [r.update(mm40="40") for r in d["S2"][:1]]; assert "are missing in it" in stop(root, give(tmp_path, n, I_text(d)))
def X_kit(x): return json.loads(x[x.index("{"):])["rows"]
def I_text(rows): X.programs(); return X.kit_text(rows)
def test_place_and_name_are_not_kept(root, tmp_path):
    n, x = I.one("drill", "yes", mark=""); d = X_kit(x); [r.update(place="Some Street 5", who="somebody") for r in d["S2"]]; c, t = go(root, give(tmp_path, n, I_text(d))); assert c == 0 and "I left out the boxes" in t; assert not [f for f in glob.glob(root + "/testkit/data/*") + glob.glob(root + "/docs/report/measured/*") if os.path.isfile(f) and "Some Street" in open(f, errors="ignore").read()]
def test_a_crash_in_the_middle_leaves_nothing(root, tmp_path, monkeypatch):
    X.programs(); before = own(root); real = X.write
    def boom(P, L): real(P, L); raise RuntimeError("power cut")
    monkeypatch.setattr(X, "write", boom)
    with pytest.raises(X.Stop, match="Nothing was changed"): X.run([give(tmp_path, *I.one("garden", "yes", mark=""))], root)
    assert own(root) == before
def test_undo_does_not_write_over_other_work(root, tmp_path):
    assert go(root, give(tmp_path, *I.one("sand1", "yes", mark="")))[0] == 0; f = root + "/docs/report/GrappStar_Report.md"; open(f, "a").write("\nA new sentence by somebody.\n"); assert "I do not write over that" in stop(root, "--undo")
def test_a_whole_run_leaves_the_real_project_alone(root, tmp_path):
    look = lambda: {k: v for d in ("docs/report", "testkit") for k, v in tree(os.path.join(REAL, d)).items()}; a = look(); [go(root, give(tmp_path, *I.one(t, "no", mark=""))) for t in I.TESTS]; go(root, "--undo"); assert look() == a
def test_it_touches_only_its_own_places_and_no_competition_text(root, tmp_path):
    a = {k: v for k, v in tree(root).items()}; [go(root, give(tmp_path, *I.one(t, "yes", mark=""))) for t in I.TESTS]; b = tree(root); new = {k for k in b if a.get(k) != b[k]}; assert all(re.match(r"testkit/data/|docs/report/(measured/|garden/|GrappStar_Report\.md$|predictions/(my_pulls\.csv|sand_short\.csv|measured\.csv|RESULT\.md|result\.(csv|png))$)", k) for k in new), new
    s = open(root + "/docs/report/measured/FACTS.md").read(); assert not re.search(r"\b(I (learned|felt|decided)|we proved|the first ever)\b", s.replace(X.NEVER, "").replace(X.MAY_NOT["all"][1], "")) and all(q in s for q in X.ASK["garden"])
def test_the_real_folders_are_clean():
    """no invented number has ever landed beside the real ones"""
    X.programs()
    for f in glob.glob(REAL + "/testkit/data/*") + glob.glob(REAL + "/docs/report/measured/**/*", recursive=True) + [REAL + "/docs/report/predictions/" + n for n in ("my_pulls.csv", "sand_short.csv", "measured.csv")]:
        if os.path.isfile(f) and f.endswith((".csv", ".txt", ".json")) and not f.endswith("README.txt"): assert not X.F.FAKE.search(open(f, encoding="utf-8", errors="replace").read()), f


# ---------------------------------------------------------------- filled paper pages, typed in from a photo (docs/build/WHEN_A_PHOTO_COMES.md)
def fill(name, **cells):
    """the empty table with numbers in it: column = [one value for each line]"""
    L = X.EMPTY[name].splitlines(); h = next(i for i, l in enumerate(L) if not l.startswith("#")); head = L[h].split(","); o = L[:h + 1]
    if name in ("garden", "sand", "sand_old"): L[h + 1:] = sorted((re.sub(r",no\. \d+$", ",", l) for l in L[h + 1:]), key=lambda l: (int(l.split(",")[1]), ("thick stick", "long screw", "middle stick", "cart locked", "cart free", "cart turned").index(l.split(",")[2])))        # here the numbers come piece by piece
    for i, l in enumerate(L[h + 1:]):
        c = l.split(",")
        for k, v in cells.items():
            if i < len(v): c[head.index(k)] = str(v[i])
        o.append(",".join(c))
    return "\n".join(o) + "\n"
def look(tmp_path, text): f = tmp_path / "typed.csv"; f.write_text(text); return X.run([str(f)], str(tmp_path), look=True)
def test_every_empty_table_is_known_and_empty(tmp_path):
    for n in X.EMPTY:
        with pytest.raises(X.Stop): look(tmp_path, X.EMPTY[n])
def test_the_paper_tables(tmp_path):
    y = ["yes"]; n = ["no"]
    d = lambda *l: look(tmp_path, fill("drops", **{c: y * a + n * b for c, (a, b) in zip(("dropped", "set_by_hand", "by_hand_coins"), l)})); yes = "Yes: the big scoop may be printed"
    assert yes in d((0, 0), (8, 2)) and "8 of 8 so far, that is enough. Yes" in d((0, 0), (8, 0)) and "Not decided: laid down by hand, 7 bitten, 0 misses. Go on" in d((0, 0), (7, 0)) and "No: do not print the big scoop. Laid down by hand 3 misses, 8 of 10 cannot be reached" in d((0, 0), (6, 3))
    assert "Not decided: line B is missing, laid down by hand" in d((8, 2)) and yes in d((0, 3), (8, 1)) and "No: do not print" in d((8, 0), (7, 3), (8, 1))          # A and C never decide
    assert "No: do not print" in look(tmp_path, "drop,dropped,set_by_hand,note\n" + "1,no,no,\n" * 3)                    # the older table with two lines
    e = lambda a="", b="", c="": look(tmp_path, fill("drops", dropped=list(a), set_by_hand=list(b), by_hand_coins=list(c)))
    assert yes in e("", "YNYYNYYYYY") and yes in e("NNYN", "YYYYNYYYY") and "No: do not print" in e("NNN", "NYNN", "YYYYYYYY") and "5 bitten, 2 misses" in e("", "YNYYNYY") and "line B, laid down by hand, try 1. Go on until 8 Y or 3 N" in e("NNYN") and "The others are for fun" in e("NNYN")
    m = lambda t, ma=96: look(tmp_path, fill("motor", past_level=["yes", "yes yes yes", t, "yes no no", "no"], ma=[24, 71, ma, 161, ""]))
    assert "GO. The stop number is 96 mA" in m("yes yes yes") and "GO. The stop" in m("yes yes no yes yes yes") and "Not decided" in m("yes no yes yes yes") and "STOP. Try the other" in m("yes no no") and "STOP. Try the other" in m("yes yes no yes no yes") and "there is no stop number" in m("yes yes yes", "")
    assert "8 of 8 rounds" in look(tmp_path, fill("salt", blocked=[340, 372, 325, 350, 310, 330, 365, 298], turning=[165, 180, 142, 160, 155, 171, 188, 149]))
    s = look(tmp_path, fill("sand_old", kg_first_5cm=[5.2, 2.6, ""] * 6, end=["out", "out", ""] * 6).replace("# two litres showed: ", "# two litres showed: 2.0 kg").replace("# cart and load kg: ", "# cart and load kg: 5").replace("loose down to cm: ", "loose down to cm: 20")); assert "12 pulls, 6 whole rounds" in s and "Turned wheels were not pulled." in s
    d = look(tmp_path, fill("drill", mm40=[34, 28, 31, 6, 4, 5, 58, 60, 55, 24, 12, 26], going=y * 3 + n * 3 + y * 4 + n + y, pull_kg=[.8, 1.1, .9, "", "", "", 1.6, 1.4, 1.9])); assert "Plan YES" in d and "it held 0.8, 1.1, 0.9 kg (150 g)" in d
def test_a_round_done_again_counts_once(tmp_path):
    t = fill("garden", kg_first_5cm=[6.4, 5.2, 4.8] * 2 + [5.9, "", 4.4] + [6.4, 5.2, 4.8] * 3, end=["out"] * 7 + ["other"] + ["out"] * 10) + "settled soil,3,thick stick,6.2,,out,again\nsettled soil,3,long screw,5.6,,out,again\nsettled soil,3,middle stick,4.7,,out,again\n"
    s = look(tmp_path, t); assert "18 usable pulls" in s and "Round 3 was done again" in s
def test_numbers_that_cannot_be_are_asked_back_not_repaired(tmp_path):
    for t in (fill("motor", past_level=["", "", "yes yes yes"], ma=["", "", .096]), fill("salt", blocked=[.31] + [310] * 7, turning=[150] * 8), fill("drill", mm40=[34], going=["yes"], pull_kg=[12])):
        with pytest.raises(X.Stop, match="cannot be"): look(tmp_path, t)
def test_day_two_comes_on_a_second_photo(root, tmp_path):
    T = [fill("garden", kg_first_5cm=[6.4, 5.2, 4.8, 7.1, 6.2, 5.3] * 3, end=["out"] * 18)]; T.append(T[0].replace("soil,round", "SOIL")); T[1] = re.sub(r"(settled soil,)(\d+)", lambda m: m[1] + str(int(m[2]) + 6), T[0])
    assert "6 of 12 rounds, go on" in look(tmp_path, T[1]) and "times" not in look(tmp_path, T[1])                             # rounds 7 to 12 alone are six rounds, not twelve
    assert "18 usable" in X.run([give(tmp_path, "a.csv", T[0])], root); assert "36 usable" in X.run([give(tmp_path, "b.csv", T[1])], root)
    y = [30, 30, 30, 5, 5, 5, 55, 55, 55, 25, 25, 25]; g = ["yes"] * 3 + ["no"] * 3 + ["yes"] * 6
    assert "12 tries" in X.run([give(tmp_path, "c.csv", fill("drill", mm40=y, going=g))], root) and "21 tries" in X.run([give(tmp_path, "d.csv", fill("drill", mm40=y + [30] * 9, going=g + ["yes"] * 9))], root)
def test_an_empty_box_gives_no_result(tmp_path):
    s = look(tmp_path, fill("salt", blocked=[340, 372, "", 350, 310, 330, 365, 298], turning=[165, 180, 142, 160, 155, 171, 188, 149])); assert "7 of 8 rounds" in s and "No result yet" in s and "really help" not in s and "the box blocked is empty" in s
    s = look(tmp_path, fill("sand_old", kg_first_5cm=[5.2, "", ""] + [5.2, 2.6, ""] * 5, end=["out", "out", ""] * 6)); assert "Round 1, cart free: no number" in s and "11 pulls, 5 whole rounds" in s and "times its weight" not in s
def test_the_page_for_the_photo_names_every_table():
    t = open(REAL + "/docs/build/WHEN_A_PHOTO_COMES.md", encoding="utf-8").read(); assert all(f"`{n}`" in t for n in X.EMPTY)
def test_the_photo_maker_keeps_its_photos_out_of_the_project(tmp_path):
    pytest.importorskip("pymupdf", reason="only the photo maker needs it: python3 -m pip install pymupdf")
    p = [sys.executable, REAL + "/docs/build/photos/make_photos.py"]; assert subprocess.run(p + [REAL + "/docs/build/photos/x"], capture_output=True).returncode and not os.path.exists(REAL + "/docs/build/photos/x")
    assert subprocess.run(p + [str(tmp_path / "p"), "--set", "2"], capture_output=True).returncode == 0; T = json.load(open(tmp_path / "p/truth.json")); assert len(T) == 12 and all((tmp_path / "p" / n).exists() for n in T) and any(q["ask"] for v in T.values() for q in v["fields"].values())
EVE = [6.2, 7.9, 4.6, 5.8, 7.3, 4.4, 6.5, 8.4, 4.9, 6.0, 7.7, 4.3, 6.3, 7.8, 4.7, 5.9, 7.5, 4.5]
def eve(k=1, two="2.0 kg", note=""): t = fill("garden", kg_first_5cm=[f"{v * k:.1f}" for v in EVE], end=["out"] * 18, note=["", note]); assert "# two litres showed: \n" in t; return t.replace("# two litres showed: ", "# two litres showed: " + two)
def test_the_evening_after_the_first_garden_morning(root, tmp_path):
    """six rounds: safe, normal, no answer, and nowhere a word about which piece holds more, not in the report either"""
    c, t = go(root, give(tmp_path, "a.csv", eve(note='"slip 2; wobbled, garden_0412.mp4"')), "--day", "2026-12-28"); L = t.splitlines(); assert c == 0 and L[0].startswith("FOR THE STUDENT") and len([l for l in L[1:L.index("")]]) == 3
    assert L[1] == "18 pulls are in and count." and L[2] == "6 of 12 rounds, go on, the answer comes after round 12." and X.DONE["garden1"] in L[3] and "Ask what the scale" not in t
    f = open(root + "/docs/report/measured/FACTS.md").read(); assert "18 pulls that count, 6 rounds" in f and not re.search(r"\d kg", f) and not os.path.exists(root + "/docs/report/measured/normal.png") and "**Not yet:** which piece holds more" in f and "Round 1, long screw: \"slip 2; wobbled, garden_0412.mp4\"" in open(root + "/docs/report/measured/LOGBOOK_FACTS.html").read()
    assert "Garden test: the first real numbers" not in report(root) and not os.path.exists(root + "/docs/report/measured/garden.html") and X.NORMAL not in t
    c, u = go(root, "--undo"); assert c == 0 and not os.path.exists(root + "/docs/report/measured")
def test_a_scale_in_pounds(root, tmp_path):
    c, t = go(root, give(tmp_path, "a.csv", eve(2.20462, "4.4 lb"))); assert c == 0 and "Your scale showed pounds (lb), so I changed all numbers to kg" in t.splitlines()[1]
    k = open(root + "/docs/report/predictions/my_pulls.csv").read(); assert "scale showed 13.7 lb" in k and max(float(l.split(",")[3]) for l in k.splitlines() if l.startswith("settled")) < 8.5 and "two litres showed" not in k
    c, t = go(root, give(tmp_path, "a.csv", eve(2.20462, "4.4 lb"))); assert c == 0 and "I HAVE THESE NUMBERS ALREADY" in t                      # not divided twice
    for two in ("3.1", "2.0 lb", "4.4 kg"): assert "Ask before you use one number" in stop(root, give(tmp_path, "b.csv", eve(1, two)))
    s = look(tmp_path, eve(1, "4.4 lb, already kg", '"slip 2; wobbled, asked, garden_0412.mp4"')); assert "kilos look odd" not in s and "I changed nothing" in s
    
    with pytest.raises(X.Stop, match="Which letters stand beside the number"): look(tmp_path, eve(2.20462, ""))
    assert "Ask: about 2.0 is kg" in look(tmp_path, eve(1, ""))
def test_the_names_on_the_morning_page():
    t = open(REAL + "/docs/build/today_page/today.html", encoding="utf-8").read(); assert all(n in t for n in X.DONE.values())
def test_ribs_and_bites_typed_on_the_phone(root, tmp_path):
    for n, w in (("S8_ribs", "With ribs the cart came farther in"), ("S9_small_scoop_bites", " of 10")):
        t = open(f"{REAL}/testkit/tests/made_up/MADE_UP_{n}.csv", encoding="utf-8").read(); d = X.run([give(tmp_path, n + ".csv", t)], root); assert "NUMBERS ARE INVENTED" in d and w in d
def test_an_unfinished_test_gives_no_fact_to_use(root, tmp_path):
    c, t = go(root, give(tmp_path, "a.csv", fill("salt", blocked=[340] * 7, turning=[165] * 7))); f = open(root + "/docs/report/measured/FACTS.md").read(); assert c == 0 and "**Not yet:** a result of this test" in f and "We measured this on" not in f
CART = dict(L=[5.2, 4.7, 5.4, 5.6, 4.9, 5.3], F=[2.7, 3.0, 2.5, 3.2, 2.8, 2.6], T=[.9, 1.2, .8, 1.3, 1.0, .8])
def beach(T=CART["T"], k=1, skip=(), top="", **head):
    """a filled long page of sand morning 1"""
    h = dict({"two litres showed": "2.0 kg", "helper_push_kg": "0.8", "cart and load kg": "5.1", "dry and loose down to cm": "20"}, **{a.replace("_", " ") if a != "helper_push_kg" else a: b for a, b in head.items()}); v = [f"{x * k:.1f}" for r in zip(CART["L"], CART["F"], T) for x in r]; t = fill("sand_long_old", kg_first_5cm=["" if i in skip else x for i, x in enumerate(v)], end=["" if i in skip else "out" for i in range(18)])
    for a, b in h.items(): n = t.count(f"# {a}: \n") + t.count(f"# {a}=\n"); assert n == 1, a; t = t.replace(f"# {a}: \n", f"# {a}: {b}\n").replace(f"# {a}=\n", f"# {a}={b}\n")
    return top + t
def test_the_first_sand_morning(root, tmp_path):
    c, t = go(root, give(tmp_path, "a.csv", beach()), "--day", "2027-01-02"); f = open(root + "/docs/report/measured/FACTS.md").read(); assert c == 0
    for w in ("Locked wheels: 5.3 kg, 1.04 times its weight. Measured, 6 pulls. Guessed before: 4.3 kg, 0.86 times.", "Wheels that roll freely: 2.8 kg, 0.55 times", "Wheels turned by a helper with sticks, only the first 4 cm: 1.8 kg, 0.35 times its weight. Measured, 6 pulls, with the helper's own push of 0.8 kg added"): assert w in t and w in f, w
    assert "0.95 kg on the scale and the helper's push of 0.8 kg, together 1.75" in t and "less than half: the door" in t and "the scoop on sand morning 2" in t and "NOT READY" not in t
def shore(rounds=6, free=(), top="", form="sand_long", skip=(), T=CART["T"], **head):
    """sand morning 1 as it is printed since the evening of 24 December: TURNED in every round, LOCKED first and last. beach() is the older page, it must still be read"""
    W = {"cart locked": CART["L"], "cart turned": T, "cart free": free}; o = []
    for l in X.EMPTY[form].splitlines() + [f"dry sand,{i + 1},cart free,,,," for i in range(len(free))]:
        c = l.split(",")
        if c[0] == "dry sand":
            r, v = int(c[1]), W[c[2]]
            if (r <= rounds or c[2] == "cart free") and (r, c[2]) not in skip: c[3], c[5] = f"{v[r - 1]:.1f}", "out"
            l = ",".join(c)
        o.append(l)
    t = "\n".join(o) + "\n"; h = dict({"two litres showed": "2.0 kg", "helper_push_kg": "0.8", "cart and load kg": "5.1", "dry and loose down to cm": "20"}, **head)
    for a, b in h.items(): t = t.replace(f"# {a}: \n", f"# {a}: {b}\n").replace(f"# {a}=\n", f"# {a}={b}\n")
    return top + t
def test_turned_is_the_round_locked_comes_first_and_last_free_is_extra(root, tmp_path):
    ALL = "- Round 1: 5.2, 0.9\n- Round 2: 1.2\n- Round 3: 0.8\n- Round 4: 1.3\n- Round 5: 1\n- Round 6: 0.8, 5.3"; end = "# ended: dry sand\n"
    for form in ("sand", "sand_long"):
        s = look(tmp_path, shore(form=form)); assert "8 pulls, 6 whole rounds" in s and "less than half: the door" in s and "1.8 kg (wheels turned" in s and "Locked wheels: 5.3 kg" in s and "NOT READY" not in s and "Round by round" not in s and "free" not in s.split("WHAT I DID")[0].lower() and ALL in s, s
        s = look(tmp_path, shore(form=form, free=(2.7, 3.0, 2.5))); assert "11 pulls, 6 whole rounds" in s and "3 pulls with free wheels at the end: a hint for the report, no yes and no no" in s and "Only a hint: pulled at the end" in s and "Extra, FREE wheels: 2.7, 3, 2.5" in s and "Round by round" not in s and "less than half: the door" in s, s
    s = look(tmp_path, shore(**{"plain stick 20 cm deep, kg": "2.6"})); assert "plain wooden stick, 2 cm thick, 20 cm deep: 2.6 kg" in s and "a hint, no result" in s and "- S, wooden stick: 2.6" in s and "wooden stick" not in look(tmp_path, shore())
    for n in (4, 5):
        assert f"{n} of 6 rounds. Is the morning over" in look(tmp_path, shore(n)); s = look(tmp_path, shore(n, top=end)); assert f"What it means: {n} of 6 rounds, ended early: " in s and "stays open" in s and "Only one locked pull" in s, s
    last = shore(4, top=end) + "dry sand,5,cart locked,4.9,,out,\n"; s = look(tmp_path, last); assert "4 of 6 rounds, ended early" in s and "stays open" in s, s                  # stopped early: the last locked pull comes then
    assert "Ended after 3 of 6: no answer, 3 rounds kept." in look(tmp_path, shore(3, top=end)) and "3 of 6 rounds, go on" in look(tmp_path, shore(3))
    s = look(tmp_path, shore(skip=((4, "cart turned"),))); assert "round 4, turned" in s and "5 of 6 rounds. Is the morning over" in s
    s = look(tmp_path, shore(free=(2.7,))); assert "6 whole rounds" in s and "less than half: the door" in s                                    # one free pull spoils nothing
    s = look(tmp_path, shore().replace("cart locked,5.3,", "cart locked,1.6,")); assert "stays open" in s and "NOT READY" not in s, s                    # a low locked pull is a result
    s = look(tmp_path, shore(skip=((1, "cart locked"), (6, "cart locked")))); assert "stays open" in s and "No locked pull" in s, s
    c, t = go(root, give(tmp_path, "a.csv", shore(4, top=end)), "--day", "2027-01-02"); r = open(root + "/docs/report/predictions/RESULT.md").read(); assert c == 0 and re.search(r"\| SAND-turned \| 0.7 to 4.2 kg \| [\d.]+ \| 4 \| right", r), r
def test_a_trench_of_dry_sand_counts_and_says_what_is_under_it(tmp_path):
    D = "dry and loose down to cm"; S_ = "12 cm of dry sand over damp sand, not in deep dry sand"
    s = look(tmp_path, shore(**{D: "12"})); assert "less than half: the door" in s and s.count(S_) >= 2 and "NOT READY" not in s, s
    s = look(tmp_path, shore(**{D: "9"})); assert "No answer for dry sand" in s and "one trench of dry sand, 12 cm deep" in s and "stays open" not in s, s
    assert "over damp sand" not in look(tmp_path, shore())
def test_a_none_needs_sand_that_ran_flat(tmp_path):
    """over 2.9 kg: a none only if every cut with the ruler ran flat. Under it the cut changes nothing"""
    K = "every cut ran flat"; hard = [2.8, 2.4, 3.1, 2.6, 3.0, 2.5]; none = "not worth building"
    s = look(tmp_path, shore(T=hard, **{K: "yes"})); assert none in s and "do not print it" in s and "too close to call" not in s, s
    for v, w in (("no", "not every cut with the ruler ran flat"), ("not looked", "nobody wrote that every cut"), ("", "nobody wrote that every cut")):
        s = look(tmp_path, shore(T=hard, **{K: v} if v else {})); assert w in s and "too close to call" in s and none not in s and "do not print it" not in s, (v, s)
    for v in ("yes", "no"): assert "less than half: the door" in look(tmp_path, shore(**{K: v}))
def test_the_wooden_stick_is_compared_with_our_guess(root, tmp_path):
    K = "plain stick 20 cm deep, kg"; M_ = lambda: open(root + "/docs/report/predictions/measured.csv").read(); before = own(root)
    c, o = go(root, give(tmp_path, "a.csv", shore(**{K: "2,6"})), "--day", "2027-01-02"); r = open(root + "/docs/report/predictions/RESULT.md").read(); assert c == 0 and "The wooden stick, one pull: we said 6 (2.5 to 6) kg, you measured 2.6. That fits." in o and "SAND-stick-beside,2.6,1," in M_() and "| SAND-stick-beside | 2.5 to 6 kg | 2.6 | 1 | right" in r, o
    assert go(root, "--undo")[0] == 0 and own(root) == before
    c, o = go(root, give(tmp_path, "b.csv", shore(**{K: "0.4"})), "--day", "2027-01-02"); assert c == 0 and "Our guess was wrong." in o; go(root, "--undo")
    c, o = go(root, give(tmp_path, "c.csv", shore(**{K: "6"})), "--day", "2027-01-02"); assert c == 0 and "at least" in M_(), o; go(root, "--undo")
    c, o = go(root, give(tmp_path, "d.csv", shore(**{K: "2.6", "dry and loose down to cm": "8"})), "--day", "2027-01-02"); assert c == 0 and "The wooden stick, one pull" not in o; go(root, "--undo")          # damp: another ground
    lb = shore(**{K: "5.7", "two litres showed": "4.4 lb"}); lb = re.sub(r"(cart (?:locked|turned)),([\d.]+),", lambda m: f"{m[1]},{float(m[2]) * 2.20462:.1f},", lb); c, o = go(root, give(tmp_path, "e.csv", lb), "--day", "2027-01-02"); assert c == 0 and "20 cm deep: 2.59 kg" in o and "SAND-stick-beside,2.59" in M_(), o                     # pounds are changed there too
    assert "the page stops at 6" in stop(root, give(tmp_path, "f.csv", shore(**{K: "26"})))
def test_turned_wheels_are_no_easier(root, tmp_path):
    c, t = go(root, give(tmp_path, "a.csv", beach(T=[2.8, 2.4, 3.1, 2.6, 3.0, 2.5]))); assert c == 0 and "half or more: a light anchor is most likely not worth building" in t and "no scoop on sand morning 2, do not print it" in t
    s = look(tmp_path, beach(T=[1.8, 1.9, 1.7, 1.8, 1.9, 1.7])); assert "too close to call" in s and "not worth" not in s
def test_a_sand_morning_with_traps(root, tmp_path):
    s = look(tmp_path, beach(helper_push_kg="")); assert "ask for it" in s and "No answer yet. Missing: the helper's push, or D and S of the dry run." in s and "door" not in s; s = look(tmp_path, beach(helper_push_kg="not measured")); assert "ask for it" not in s and "push was not measured" in s and "NOT READY: the helper's push is only guessed (0.7 kg)" in s and "One thing before it counts" in s; s = look(tmp_path, beach(helper_push_kg="", dry_and_loose_down_to_cm="5")); assert "is GUESSED, not measured" in s
    for k, w in ((dict(skip=(10,)), "5 of 6 rounds. Is the morning over"), (dict(skip=tuple(range(9, 18))), "3 of 6 rounds, go on")):
        c, t = go(root, give(tmp_path, "a.csv", beach(**k)), "--replace"); f = open(root + "/docs/report/measured/FACTS.md").read(); r = open(root + "/docs/report/predictions/RESULT.md").read() if os.path.exists(root + "/docs/report/predictions/RESULT.md") else ""
        assert c == 0 and w in t and "Do not tap Done" in t and "times its weight" not in t + f and "Sand morning 1, the cart | 2" in report(root) and "Locked wheels:" not in report(root) and "Middle of the highest" not in t + f and not any(l.startswith("| SAND-") and "5.2" in l for l in r.splitlines()) and os.path.exists(root + "/docs/report/predictions/sand_short.csv")
    s = look(tmp_path, beach(skip=(10,))); assert "Is the morning over (10 o'clock, rain, something broke)? Then this counts" in s and "Locked wheels:" not in s and not re.search(r"5\.3|clearly", s.split("SAND MORNING")[1])
    for top in ("# no more rounds\n", "# ended: dry sand\n"):
        s = look(tmp_path, beach(skip=(10,), top=top)); assert "What it means: 5 of 6 rounds, ended early: " in s and "Locked wheels: 5.2 kg" in s and all("5 of 6 rounds, ended early." in l for l in s.splitlines() if l.startswith(("- Locked wheels", "- Wheels", "- Round by round"))) and "go on," not in s, s
        s = look(tmp_path, beach(skip=(10, 13), top=top)); assert "What it means: 4 of 6 rounds, ended early: " in s and "Locked wheels: " in s and "Round by round" in s
        s = look(tmp_path, beach(skip=(7, 10, 13), top=top)); assert "Ended after 3 of 6: no answer, 3 rounds kept." in s and "Locked wheels" not in s
    c, t = go(root, give(tmp_path, "a.csv", beach(skip=(10,), top="# ended: dry sand\n")), "--replace"); assert c == 0 and "| SAND-" in open(root + "/docs/report/predictions/RESULT.md").read()
    s = look(tmp_path, beach(dry_and_loose_down_to_cm="5")); assert "below 5 cm it was damp" in s and "times its weight" not in s and "Do not tap Done" in s
    s = look(tmp_path, beach(k=2.20462, two_litres_showed="4.4 lb")); assert "changed all numbers to kg" in s and re.search("Locked wheels: 5.[23] kg", s) and "push of 0.8 kg" in s
    over = beach().replace("cart locked,5.4,", "cart locked,17.4,"); assert "stop at 15" in stop(root, give(tmp_path, "b.csv", over)); assert "Locked wheels" in look(tmp_path, re.sub(r"(cart locked,17.4,,out,)", r"\1sure", over))
def test_the_good_days_in_a_row(root, tmp_path):
    """two garden mornings and the first sand morning: one number for one thing, both days, one page that also says what may not be written"""
    g = [[6.25, 7.90, 5.35], [5.80, 7.15, 4.95], [6.70, 8.45, 5.60], [6.05, 7.70, 4.80], [6.40, 7.35, 5.45], [5.95, 8.10, 5.10]]; one = fill("garden", kg_first_5cm=[x for r in g for x in r], end=["out"] * 18).replace("# two litres showed: ", "# two litres showed: 2.0 kg"); two = re.sub(r"(settled soil,)(\d+)(,[^,]*,)([\d.]+)", lambda m: m[1] + str(int(m[2]) + 6) + m[3] + f"{float(m[4]) + .05:.2f}", one)
    for n, t, d in (("a", one, "2026-12-28"), ("b", two, "2026-12-29"), ("c", beach(), "2027-01-02")): c, o = go(root, give(tmp_path, n + ".csv", t), "--day", d); assert c == 0, o
    f = open(root + "/docs/report/measured/FACTS.md").read(); top = f[:f.index("# The details")]; assert "28 December 2026 and 29 December 2026" in top and "## Never write" in top and "The dart was not pulled" in top and "no motor. A helper turned them" in top and "the screw was pulled in garden soil, the cart in dry sand" in top and "no anchor has pulled this cart" in top and "Round by round, locked wheels needed" in top and len(top) < 6200
    for w in (f, report(root)): k = set(re.findall(r"(?:as wide as itself: |held )(1\.\d\d) times", w)); assert len(k) == 2 and "in the middle round. Our guess" not in w, k         # one number for each of the two sticks, not 1.25 and 1.26
    assert "11.2" not in top and "5.3 kg, 1.04 times" in top and top.count("Locked wheels: 5.3 kg") == 1 == f.count("Locked wheels: 5.3 kg")
def ruler(day="2026-12-27", clock="10:0", c=(32, 33.5, 31, 32.5, 30), more=True):
    """a table of the webcam ruler, as jetson_smart/smart_rover/ruler.py writes it"""
    L = [("1", x, 5, 100, "MOVING") for x in c] + ([("2", 32, 10, 100, "MOVING")] * 3 + [("3", 33, 20, 100, "STUCK")] * 3 + [("5", .2, 10, 100, "STUCK")] * 2 if more else []); return "day,clock,push,round,true_cm,came_cm,seconds,saw_percent,word,light,counts\n" + "".join(f"{day},{clock}{i // 10}:{i % 10}0,{i},{r},{0 if r == '5' else 30},{x},{s_},{p},{w},120,yes\n" for i, (r, x, s_, p, w) in enumerate(L, 1))
def test_the_webcam_ruler(root, tmp_path):
    """docs/build/EYE_TEST.pdf: the rules are those of eye_read.py. A second start is added, a second day stands alone"""
    before = own(root); c, t = go(root, give(tmp_path, "eye_a.csv", ruler())); f = open(root + "/docs/report/measured/FACTS.md").read(); m = open(root + "/docs/report/predictions/measured.csv").read()
    assert c == 0 and "the webcam said 32.0 cm (middle of 5 pushes, 30.0 to 33.5); 4 of 5 were right" in t and "13 pushes" in t and "Still to do, on another day: round 4, 6, 7, 8" in t and "- The ruler said 30 cm" in f and "That is a mistake of the program" in f and "27 December 2026" in t and "30 cm in 5 seconds: we said 32" in t and "The camera notices when the rover is stuck" in f and "EYE-30cm,32,5" in m and "I took today" not in t
    c, t = go(root, give(tmp_path, "eye_a.csv", ruler())); assert c == 0 and "I HAVE THESE NUMBERS ALREADY" in t
    c, t = go(root, give(tmp_path, "eye_b.csv", ruler(day="2026-12-30", c=(40, 41, 42, 40, 39), more=False))); assert c == 0 and "27 December 2026: The ruler said" in t and "30 December 2026: The ruler said 30 cm, the webcam said 40.0" in t and "EYE-30cm,32,5" in open(root + "/docs/report/predictions/measured.csv").read()
    assert "already have other numbers" in stop(root, give(tmp_path, "eye_c.csv", ruler(c=(35, 33.5, 31, 32.5, 30)))); assert "a number is no number" in stop(root, give(tmp_path, "eye_d.csv", ruler(day="2026-12-31").replace(",33.5,", ",3x,")))
    s = X.run([give(tmp_path, "eye_e.csv", ruler(c=(32, 33), more=False))], root, look=True); assert "Round 1 is not finished" in s and "Do not tap Done" in s
    [go(root, "--undo") for _ in range(2)]; assert own(root) == before
    v = [32, 33.5, 31, 32.5, 30]; assert "4 of 5 were right" in look(tmp_path, fill("eye", day=["2026-12-27"] * 25, came_cm=v)) and "On the morning page" not in look(tmp_path, fill("eye", day=["2026-12-27"] * 25, came_cm=v))
    with pytest.raises(X.Stop, match="needs its day"): look(tmp_path, fill("eye", came_cm=v))
def test_a_verdict_carries_its_limit(root, tmp_path):
    """two tired writers slipped where a verdict stood alone (docs/build/photos/README.md)"""
    n = ["no"]; go(root, give(tmp_path, "a.csv", fill("drill", mm40=[3, 4, 3, 3, 2, 3, 6, 8, 7, 2, 3, 4, 6, 5, 7, 8, 9, 8, 5, 6, 5], going=n * 21, wet=["moist"] * 21)), "--day", "2026-12-26"); go(root, give(tmp_path, "b.csv", beach(T=[2.8, 2.4, 3.1, 2.6, 3.0, 2.5])), "--day", "2027-01-02"); f = open(root + "/docs/report/measured/FACTS.md").read(); top = f[:f.index("# The details")]
    assert "**Plan NO.** One drill, turned by hand" in top and "The dart itself was not tried" in top and "needed MORE pull than free wheels in 6 of 6 rounds" in top and "about 34 N" in top and "hold about 30 N at best (calculated" in top and "{" not in top and "We have not answered it" in top
def test_page_12_with_turned_wheels(root, tmp_path):
    """one number for each pull, and the helper's push in the date line"""
    t = fill("sand_old", kg_first_5cm=[x for r in zip(CART["L"], CART["F"], CART["T"]) for x in r], end=["out"] * 18, note=["", "", "slow"]); 
    for a, b in (("# two litres showed: ", "2.0"), ("# helper_push_kg=", "0,8"), ("# cart and load kg: ", "5,1"), ("# dry and loose down to cm: ", "20")): assert t.count(a + "\n") == 1; t = t.replace(a + "\n", a + b + "\n")
    c, o = go(root, give(tmp_path, "a.csv", t), "--day", "2027-01-02"); assert c == 0 and "together 1.75" in o and "less than half" in o and "round 1: marked \"slow\"" in o and "Wheels turned by a helper with sticks, only the first 4 cm: 1.8 kg" in o
def slip(day="2026-12-29", held=("5",) * 3, ruler=""):
    """a table of the slip evening, as jetson_smart/smart_rover/slip.py writes it"""
    L = [("1", 60, 58, 3, "")] * 3 + [("2", 60, 1, 98, x) for x in held] + [("3", 60, 31, 48, "6")] * 3; return "day,clock,run,round,turns,wheel_cm,came_cm,slip_percent,first_stuck_turn,counts" + (",ruler_cm" if ruler else "") + "\n" + "".join(f"{day},19:{i:02d}:00,{i},{r},8,{w},{c},{p},{f},yes" + (f",{ruler}" if ruler else "") + "\n" for i, (r, w, c, p, f) in enumerate(L, 1))
def test_the_slip_evening(root, tmp_path):
    """docs/build/SLIP_EVENING.pdf: the rules are those of slip_read.py"""
    before = own(root); c, t = go(root, give(tmp_path, "slip_a.csv", slip())); f = open(root + "/docs/report/measured/FACTS.md").read(); top = f[:f.index("# The details")]; m = open(root + "/docs/report/predictions/measured.csv").read()
    assert c == 0 and "said STUCK in 3 of 3 runs" in t and "29 December 2026" in t and "Send a photo of the paper" in t and "the program was told how far it turned" in top and "it works on sand" in top and "SLIP-held,3,3" in m and "SLIP-ruler" not in m
    assert "already have other numbers" in stop(root, give(tmp_path, "slip_a.csv", slip(ruler="57"))) and "needs its day" in stop(root, give(tmp_path, "slip_c.csv", slip(day="29 Dec"))); c, t = go(root, give(tmp_path, "slip_a.csv", slip(ruler="57")), "--replace"); assert c == 0 and "All rounds are done" in t and "SLIP-ruler" in open(root + "/docs/report/predictions/measured.csv").read()
    s = X.run([give(tmp_path, "slip_d.csv", slip(day="2026-12-30", held=()))], root, look=True); assert "Not finished: 3 of 3 free runs and 0 of 3" in s and "Do not tap Done" in s
    [go(root, "--undo") for _ in range(2)]; assert own(root) == before
def test_odd_numbers_are_named_and_stay(root, tmp_path):
    """one pull far off, a note, a pull left out: each is said, nothing is thrown away, and whether the answer hangs on that round"""
    t = beach().replace("cart locked,5.4,,out,", "cart locked,14.8,,out,"); assert t != beach(); c, o = go(root, give(tmp_path, "a.csv", t), "--day", "2027-01-02"); f = open(root + "/docs/report/measured/FACTS.md").read()
    assert c == 0 and "LOOK TWICE" in o and "Round 3, locked: 14.8 kg, but the middle one of the others is 5.2 kg, 2.8 times as much" in o and "Without this round the answers stay the same" in o and "**Look twice:** Round 3, locked: 14.8 kg" in f and "18 pulls, 6 whole rounds" in o and "14.8" in open(root + "/docs/report/predictions/sand_short.csv").read()
    s = look(tmp_path, beach().replace("cart locked,4.9,,out,", "cart locked,3.1,,out,wheels came free by themselves")); assert "Did locked wheels turn? Then this was not a locked pull: ask" in s and "It stays in" in s
    s = look(tmp_path, beach().replace("cart locked,4.9,,out,", "cart locked,3.1,,broke,wheels came free by themselves")); assert "The scale had shown 3.1 kg. Note: wheels came free by themselves" in s and "5 of 6 rounds. Is the morning over" in s
    T = [1.7, 1.7, 1.7, 2.1, 2.1, 2.1]; s = look(tmp_path, beach(T=T).replace("cart turned,1.7,,out,", "cart turned,0,,out,", 1)); assert "hangs on one round: say both" in s or "stay the same" in s
    assert "LOOK TWICE" not in look(tmp_path, beach())
def test_guessed_measured_inside(root, tmp_path):
    """the small table fills itself, and has no word about good or bad"""
    go(root, give(tmp_path, "a.csv", beach()), "--day", "2027-01-02"); f = open(root + "/docs/report/measured/FACTS.md").read(); h = open(root + "/docs/report/measured/FACTS.html").read(); L = [l for l in f.splitlines() if l.startswith("| ") and l.endswith(("yes |", "no |", "open |"))]
    assert len(L) >= 5 and any("wheels locked" in l and "4.3 (2.5 to 11.5) kg | 5.3 | yes |" in l for l in L) and "<th>Inside?</th>" in h and "right" not in "".join(L).lower() and "wrong" not in "".join(L).lower()
    go(root, "--undo"); go(root, give(tmp_path, "b.csv", beach(helper_push_kg="not measured")), "--day", "2027-01-02"); assert "helper's push not measured | open |" in open(root + "/docs/report/measured/FACTS.md").read()
def test_the_evening_of_the_first_tests(tmp_path):
    """the drill and the drops: one answer, what to do tonight, our guesses and the student's own"""
    d = lambda mm, g: fill("drill", mm40=mm, going=g).replace("own guess, how many of 3 go in: ", "own guess, how many of 3 go in: 2")
    t = look(tmp_path, d([34, 28, 31, 6, 4, 5, 58, 60, 55, 24, 27, 22, 40, 44, 38, 61, 61, 61, 30, 33, 29], ["yes"] * 3 + ["no"] * 3 + ["yes"] * 15))
    g = re.search(r"10 FLAT WITH (\d+) g", open(REAL + "/docs/next_version/drill_bite/BITE_TEST.md").read())[1]; assert set(re.findall(r"ten flat with only (\d+) g", t)) == {g} and "ten flat, 150 g" not in t and "TONIGHT" in t        # the sheet, the older program and this one say the same push and "That is enough for today" in t
    assert "Your own guess on the page: 2 of 3 go in at 150 g. Past 2 cm it was 3 of 3." in t and "written down no guess" not in t and "we said 9 (4 to 61) mm, you measured 31" in t
    t = look(tmp_path, fill("drops", set_by_hand=list("YNYYYYNYYY"))); assert "10 tries" in t and "Nothing to print today" in t and "TONIGHT" in t
    t = look(tmp_path, fill("drops", dropped=list("NNYN"), set_by_hand=list("NYNN"), by_hand_coins=list("YNNN"))); assert "Next: Do not print the big scoop." in t
def test_a_guessed_push_is_not_a_measured_one(tmp_path):
    t = look(tmp_path, beach(helper_push_kg="0.7 guess")); assert "GUESSED, not measured" in t and "The helper's push was not measured" in t
    assert "GUESSED" not in look(tmp_path, beach())
def test_the_push_goes_half_way(tmp_path):
    """own number of the dry run, half way to 0.7, once; 2.1 and 2.9 belong to "too close" """
    assert [X.halfway(x) for x in (.2, .7, 1.6)] == [.5, .7, 1.2]
    said = lambda t: "possible" if "the door to a machine for a 3 kg rover stays open" in t else "too close" if "too close to call" in t else "none" if "not worth building" in t else "?"
    want = {.2: ("possible", "too close", "too close"), .7: ("possible", "too close", "none"), 1.6: ("too close", "too close", "none")}
    for own, W in want.items():
        for t, w in zip((1.2, 1.7, 2.3), W):
            D = 1.6; S = D + own * D / 4
            ways = {"plain": beach(T=[t] * 6, helper_push_kg=f"{own} plain", cart_and_load_kg="5.0"), "halved": beach(T=[t] * 6, helper_push_kg=str(X.halfway(own)), cart_and_load_kg="5.0"), "D and S": beach(T=[t] * 6, helper_push_kg=str(X.halfway(own)), cart_and_load_kg="5.0").replace("# dry run D and S kg: ", f"# dry run D and S kg: {D} {S:.4f}")}
            for name, x in ways.items():
                o = look(tmp_path, x); assert said(o) == w, (own, t, name, o); assert f"helper's push of {X.halfway(own):g} kg" in o and "half way" in o, name; assert ("Practise the dry run" in o) == (own > 1.3), (own, name)
    o = look(tmp_path, beach(T=[2.2] * 6, cart_and_load_kg="5.1", helper_push_kg="0.7")); assert said(o) == "too close"        # 2.9, and the cart is not exactly 5 kg
    o = look(tmp_path, beach().replace("# dry run D and S kg: ", "# dry run D and S kg: 1.8 1.5")); assert "Were the two exchanged?" in o and "measure again" in o and "No answer yet. Missing: the helper's push" in o
    o = look(tmp_path, beach(helper_push_kg="1.1").replace("# dry run D and S kg: ", "# dry run D and S kg: 1.5 1,8")); assert "helper's push of 0.8 kg" in o and "The page says 1.1" in o
def test_push_on_page_sheet_and_program():
    """one rule in three places. The table of thin page 11 is looked at from the day on which it prints the halved number"""
    sheet = open(REAL + "/docs/next_version/which_ground/SAND_DAY.md").read(); assert "4 x (S - D) / D" in sheet and "half way" in sheet
    sys.path.insert(0, REAL + "/docs/build/thin"); import pages
    b = pages.PAGES[10]["body"]; t = b[b.index("S minus D<th>"):]; t = t[:t.index("</table>")]; D = [float(x) for x in re.findall(r"<th>D ~([\d.]+)~", t)]; rows = [(float(x), [None if v == "again" else float(v) for v in re.findall(r"<td[^>]*>~?([\w.]+)~?", c)]) for x, c in re.findall(r"<tr><th>~([\d.]+)~((?:<td[^>]*>~?[\w.]+~?)+)", t)]; assert len(D) > 4 and len(rows) > 4 and all(len(v) == len(D) for _, v in rows)
    if rows[0][1][0] == 0: pytest.skip("thin page 11 still prints the plain 4 x (S - D) / D: type D and S")
    for x, v in rows:
        for d, w in zip(D, v):
            if w is None: assert 4 * x / d > 1.3, (x, d); continue          # "again": the helper pushes the cart, no number
            assert 4 * x / d < 1.35 and abs(X.halfway(4 * x / d) - w) < .101 and abs((4 * x / d + .7) / 2 - w) < .051, (x, d, w)
def test_the_letter_is_ready_or_says_why_not(tmp_path):
    """each line of the letter: ready to copy, or NOT READY in front with the reason"""
    def lines(t): o = look(tmp_path, t); return [l[2:] for l in o[o.index("NUMBERS FOR THE LETTER"):].split("\n\n")[0].splitlines()[1:]]
    cut = lambda t, r: "\n".join(l for l in t.splitlines() if not any(l.startswith(f"dry sand,{q},") for q in r)) + "\n"; bad = lambda L: [l.startswith("NOT READY") for l in L]
    L = lines(beach()); assert bad(L) == [False] * 5 and L[0] == "Cart with its load: 5.1 kg." and L[1].startswith("Locked wheels: 5.3 kg, 1.04 times its weight. Measured, 6 pulls") and "push of 0.8 kg" in L[3] and "locked wheels needed 1.8 times as much pull as free wheels: more in 6 of 6 rounds" in L[4]
    assert bad(lines(beach(helper_push_kg="0.7 guess"))) == [False] * 3 + [True, False] and bad(lines(beach(helper_push_kg="1.2"))) == [False] * 3 + [True, False]
    assert bad(lines(beach(two_litres_showed="not measured"))) == [False, True, True, True, False]        # kilos or pounds? The ratio does not mind
    for k in ("two_litres_showed", "cart_and_load_kg", "dry_and_loose_down_to_cm", "helper_push_kg"): L = lines(beach(**{k: ""})); assert len(L) == 1 and "No answer yet. Missing:" in L[0]              # empty is not the same as not measured
    L = lines(beach(cart_and_load_kg="not measured")); assert bad(L) == [True] * 4 + [False] and "times its weight" not in L[1]
    assert bad(lines(beach(dry_and_loose_down_to_cm="not measured"))) == [False] + [True] * 4
    for t in (cut(beach(), [5, 6]), "# no more rounds\n" + cut(beach(), [4, 5, 6]), beach(dry_and_loose_down_to_cm="5")): L = lines(t); assert len(L) == 1 and L[0].startswith("NOT READY") and not re.search(r"\d kg", L[0])
    assert "turned wheels were not pulled" in " ".join(lines("\n".join(l for l in beach().splitlines() if "cart turned" not in l) + "\n"))
    t = beach()
    for a in ("5.4", "4.7", "5.6"): t = t.replace(f"cart locked,{a},,out", "cart locked,15,,limit", 1)
    L = lines(t); assert L[1].startswith("NOT READY") and "at least" in L[1]
def test_two_grounds_are_asked_and_kept_apart(root, tmp_path):
    t = re.sub(r"^settled soil,(\d+),", lambda m: ("dug bed," if int(m[1]) > 6 else "settled soil,") + m[1] + ",", I.one("garden", "yes", mark="")[1], flags=re.M); assert "dug bed,7," in t; f = give(tmp_path, "my_pulls.csv", t); before = own(root)
    for k in (dict(look=True), {}):
        with pytest.raises(X.Stop, match="slip of the finger"): X.run([f], root, **k)
    assert own(root) == before; b = X.run([f], root, look=True, ground="two"); assert re.search(r"^[67] of 12 rounds, go on", b, re.M) and "Two grounds, asked and answered" in b, b; a = X.run([f], root, look=True, ground="settled soil"); assert "not finished" not in a
    X.run([f], root, ground="settled soil"); s = open(X.Places(root).garden).read(); assert "asked and answered" in s and "dug bed" not in s
    assert "ALREADY" in X.run([f], root, ground="settled soil") or "settled soil" in open(X.Places(root).garden).read()
def test_the_logbook_page_is_only_facts(root, tmp_path):
    """no I, no we, no verdict and no advice. What the student noted stands in quotes. The boxes for the own words are empty"""
    d = fill("drill", mm40=[34, 28, 31, 6, 4, 5, 58, 60, 55, 24, 27, 22] + [""] * 9, going=["yes"] * 3 + ["no"] * 3 + ["yes"] * 6 + [""] * 9)
    files = [d, fill("drops", dropped=list("NNYN"), set_by_hand=list("NYNN"), by_hand_coins=list("YNNN")), eve(note='"slip 2; I think it was a root"'), beach(cart_and_load_kg="not measured").replace("cart locked,5.4,,out,", "cart locked,14.8,,out,wheels came free")]
    for i, t in enumerate(files): c, o = go(root, give(tmp_path, f"{i}.csv", t), "--day", f"2027-01-0{i + 1}"); assert c == 0, o
    h = open(root + "/docs/report/measured/LOGBOOK_FACTS.html").read(); assert h.count("FACTS FROM THE FORMS") == h.count("<section>") == 4 and h.count("<p class=b>") == 16
    import html as H
    t = H.unescape(re.sub(r"<style>.*?</style>|<p class=[bm]>.*?</p>|<[^>]+>", " ", h, flags=re.S)); assert '"slip 2; I think it was a root"' in t and '"wheels came free"' in t and "14.8" in t and "The cart was not weighed" in t
    t = re.sub(r'"[^"]*"', "", t); bad = re.findall(r".{25}\b(?:I|we|our|us|my|me|proved?|works|failed|learned|lesson|should|must|better|good|bad|door|next)\b.{25}", t, re.I); assert not bad, bad
def test_the_drill_chain_two_visits(root, tmp_path):
    """photo by photo: page 5's order (YES, NO, a line empty = no door yet, else HALF), the second visit stays beside the first, and nothing is asked twice"""
    def step(t, *a): return go(root, give(tmp_path, "d.csv", t), "--day", "2026-12-26", *a)
    G = lambda v: [("yes" if x != "" and x > 20 else "") for x in v]; F = lambda v: fill("drill", mm40=v + [""] * (21 - len(v)), going=G(v) + [""] * (21 - len(v)))
    c = [14, 23, 9, 5, 6, 4, 41, 52, 48]; o = step(F(c))[1]; assert "No door yet" in o and "150 g flat (3 tries)" in o and "Plan HALF" not in o and "Do not tap Done" in o
    c, o = step(F(c + [8, 12, 6])); assert c == 0 and "Plan HALF" in o and "10 tries with the lowest push that said yes" in o
    again = lambda R: "\n".join(X.EMPTY["drill_again"].splitlines()[:3]) + "\n" + "".join(f"repeat,{g},{p},{l},right,,,{m},{'yes' if m > 20 else 'no'},,\n" for g, p, l, m in R)
    c, o = step(again([("ordinary", 1000, 45, 40)] * 10)); assert c == 0 and "22 tries" in o and "in 10 of 10" in o and "four drill ends" in o
    c, o = step(F([14, 23, 9, 5, 6, 4, 41, 52, 48, 8, 12, 6])); assert c == 0 and "ALREADY" in o and "in 10 of 10" in o        # the first photo once more: the second visit is not lost
def test_doors_and_ten_more_reach_the_list_of_guesses(root, tmp_path):
    """page 5's door, page 6's ten more and the five only pressed: into measured.csv, but the guesses of the evening of 24 December not for a test of that day"""
    G = lambda v: ["yes" if x > 20 else "no" for x in v]; v = [40, 35, 30, 5, 6, 4, 55, 58, 60, 41, 30, 28]; page = fill("drill", mm40=v, going=G(v), pull_kg=[.1, .3, .2, "", "", "", 1.2, 1.4, 1])
    f = root + "/docs/report/predictions/measured.csv"; have = lambda: {l.split(",")[0]: l.split(",")[1:3] for l in open(f).read().splitlines()[1:]}
    c, o = go(root, give(tmp_path, "d.csv", page), "--day", "2026-12-26"); m = have(); assert c == 0 and m["DOOR-yes"] == ["1", "1"] and m["DOOR-no"] == ["0", "1"] and m["DRILLPULL-150"] == ["0.2", "3"] and m["DRILLPULL-1000"] == ["1.2", "3"] and m["FLAT-ordinary-150-A"] == ["30", "3"]
    w = [36] * 10 + [9] * 10; more = fill("drill_again", mm40=w, going=G(w)).replace("mm of the first 5: ", "mm of the first 5: 3, 4, 2, 3, 5")
    c, o = go(root, give(tmp_path, "e.csv", more), "--day", "2026-12-27"); m = have(); assert c == 0 and m["AGAIN-lean-150"] == ["1", "10"] and m["AGAIN-flat-50-start"] == ["0", "10"] and m["PRESSONLY-pairs"] == ["5", "5"] and m["PRESSONLY-depth-A"] == ["3", "5"] and m["EXPECT-ordinary-150-A"] == ["35", "3"]
def test_a_drill_test_of_24_december_counts_only_for_the_older_guesses(root, tmp_path):
    v = [40, 35, 30, 5, 6, 4, 55, 58, 60, 41, 30, 28]; go(root, give(tmp_path, "d.csv", fill("drill", mm40=v, going=["yes" if x > 20 else "no" for x in v])), "--day", "2026-12-24"); t = open(root + "/docs/report/predictions/measured.csv").read(); assert "EXPECT-ordinary-150-A" in t and "DOOR-" not in t and "FLAT-" not in t
def test_a_no_asks_only_once(tmp_path):
    n = fill("drill", mm40=[3, 4, 3, 3, 2, 3, 6, 8, 7, 2, 3, 4, 8, 6, 7, 9, 8, 9, 5, 6, 5], wet=["dry"] * 12 + ["watered"] * 9); assert "First check: two dents" in look(tmp_path, n)
    o = look(tmp_path, n.replace("(only for a NO): ", "(only for a NO): two dents, right, whole")); assert "First check" not in o and "Plan NO" in o and "The other drill in a second place" in o and "In the dug bed or bucket: with 150 g in 0 of 3" in o and "you measured 3. That fits, within what a ruler" in o
    again = "".join(f"repeat,{g},1000,45,right,,,{m},no,,\n" for g, m in (("ordinary", 6), ("bed", 12))); assert "Plan HALF" in look(tmp_path, n + again)

def test_no_door_no_from_dry_ground_alone(root, tmp_path):
    """1 kg stays out in all six tries: only moist, soaked or watered ground makes it a NO. A yes in dry ground stays a yes"""
    n = lambda a, b: fill("drill", mm40=[3, 4, 3, 3, 2, 3, 6, 8, 7, 2, 3, 4, 8, 6, 7, 9, 8, 9, 5, 6, 5], wet=[a] * 12 + [b] * 9)
    dry = "Too dry to say. Water one spot (one can, two evenings before) and try again."
    for looked in (False, True):
        see = lambda a, b: look(tmp_path, n(a, b).replace("(only for a NO): ", "(only for a NO): two dents, right, whole") if looked else n(a, b))
        o = see("dry", "dry"); assert dry in o and "Plan NO" not in o and "Water one spot, one can, two evenings before" in o
        o = see("", ""); assert "Plan NO" not in o and "was the ground dry, moist or wet" in o
        for a, b in (("dry", "moist"), ("moist", "moist"), ("dry", "watered"), ("soaked", "dry")): assert "Plan NO" in see(a, b) and dry not in see(a, b)
    again = lambda mm, wet: n("dry", "dry") + f"repeat,ordinary,1000,45,right,,,{mm},no,,,{wet}\n" * 3
    o = look(tmp_path, again(6, "watered")); assert "In moist or watered ground 1 kg did not get this drill in either: Plan NO" in o and "First check: two dents" in o
    o = look(tmp_path, again(6, "dry")); assert dry in o and "Plan NO" not in o
    o = look(tmp_path, again(14, "watered")); assert "in moist or watered ground, one try got to 1 cm or more: Plan HALF" in o
    y, x = ["yes"], ["no"]; o = look(tmp_path, fill("drill", mm40=[34, 28, 31, 6, 4, 5, 58, 60, 55, 24, 27, 22] + [""] * 9, going=y * 3 + x * 3 + y * 6 + [""] * 9, wet=["dry"] * 12)); assert "Plan YES" in o and "Too dry" not in o
    # the answer comes later: the same page with the word filled in is taken
    f = lambda t: go(root, give(tmp_path, "d.csv", t), "--day", "2026-12-26"); f(n("", "")); c, o = f(n("moist", "moist")); assert c == 0 and "Plan NO" in o

KG = {"thick stick": (6.2, 5.8, 6.5, 6.0, 6.3, 5.9), "long screw": (7.9, 7.3, 8.4, 7.7, 7.8, 7.5), "middle stick": (4.6, 4.4, 4.9, 4.3, 4.7, 4.5)}
def pulled(start=1, more=0., soil="settled soil", end=(), note="", rounds=range(6), by=1):
    """rows of garden pulls. end: {(round, piece): how it ended}"""
    return "".join(f"{soil},{i + start},{p},{'' if dict(end).get((i + start, p)) in ('stone', 'other') else round((v[i] + more) * by, 2)},,{dict(end).get((i + start, p), 'out')},{note}\n" for i in rounds for p, v in KG.items())
TOP = "# two litres showed: 2.0 kg\nsoil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n"
def test_one_page_twice_never_counts_twice(root, tmp_path):
    """the same page as day one and as day two, twice in one table, a second beach: asked back, nothing kept"""
    G = lambda t, d="2026-12-28": go(root, give(tmp_path, "g.csv", t), "--day", d)
    assert G(TOP + pulled())[0] == 0; before = own(root); c, o = G(TOP + pulled(7), "2026-12-29"); assert c and "Rounds 7 to 12 hold exactly the same kilos as rounds 1 to 6" in o and own(root) == before
    c, o = G(TOP + pulled(1, .2), "2026-12-29"); assert c and "its rounds are called 7 to 12" in o and own(root) == before
    c, o = G(TOP + pulled() + pulled()); assert c and "stand twice" in o; c, o = G(TOP + pulled(7, .2), "2026-12-29"); assert c == 0 and "36 pulls count, 12 rounds" in o
    b = beach(); rows = "".join(l + "\n" for l in b.splitlines() if l.startswith("dry sand")); seven = lambda k: re.sub(r"^dry sand,(\d+),([^,]+),([\d.]+)", lambda m: f"dry sand,{int(m[1]) + 6},{m[2]},{float(m[3]) + k:.1f}", rows, flags=re.M)
    c, o = G(b + seven(0)); assert c and "exactly the same kilos" in o; c, o = G(b + seven(.3)); assert c and "Sand morning 1 has six" in o
def test_no_answer_before_the_planned_rounds(root, tmp_path):
    """12 rounds, 8 of them whole, in the same ground, 6 with the cart, 5 with the scoop. Before that the same sentence everywhere, no kilos, no list of our guesses, and no tendency"""
    R = lambda: open(root + "/docs/report/predictions/RESULT.md").read() if os.path.exists(root + "/docs/report/predictions/RESULT.md") else ""; W = X.F.A.rounds_words if hasattr(X, "F") else __import__("garden_analyse").rounds_words
    bad = r"\d kg|\d times|clearly|middle one|more in \d|between \d"; G = lambda t, *a: go(root, give(tmp_path, "g.csv", t), "--day", "2026-12-28", *a)
    c, o = G(TOP + pulled() + pulled(7, .2, rounds=range(5))); facts = open(root + "/docs/report/measured/FACTS.md").read(); book = open(root + "/docs/report/measured/LOGBOOK_FACTS.html").read()
    assert c == 0 and W(11, 12) in o and W(11, 12) in facts and W(11, 12) in book and not re.search(bad, o) and not re.search(bad, facts) and "GARDEN-" not in R()
    c, o = G("# ended: settled soil\n" + TOP + pulled() + pulled(7, .2, rounds=range(5))); assert c == 0 and W(11, 12, True) in o and "ended: settled soil" in open(X.Places(root).garden).read() and "GARDEN-" not in R()       # the line may come later
    c, o = G(TOP + pulled(7, .2)); assert c == 0 and "held clearly more" in o and "GARDEN-long_screw-settled_soil" in R()                                              # twelve whole rounds: the line is not looked at
    c, o = go(root, give(tmp_path, "h.csv", TOP + pulled(13, -2.5, "dug bed")), "--day", "2026-12-30", "--ground", "two"); assert c == 0 and "In dug bed: " + W(6, 12) in open(root + "/docs/report/measured/FACTS.md").read() and "GARDEN-long_screw-settled_soil" in R() and "dug_bed" not in R()
def test_the_scoop_needs_five_rounds(tmp_path):
    t = fill("scoop_morning"); L = [l for l in t.splitlines() if l.startswith("dry sand")]; put = lambda l: (lambda c: ",".join([*c[:3], "4.0" if c[2] == "one scoop" else "5.1", "4.5" if c[2] == "one scoop" else "", "out", ""]))(l.split(","))
    o = look(tmp_path, "\n".join(put(l) if l in L[:8] else l for l in t.splitlines()) + "\n"); assert "4 of 5 rounds, go on, the answer comes after round 5." in o and "4.3 kg" not in o and "4.5" not in o, o
    o = look(tmp_path, "\n".join(put(l) if l in L else l for l in t.splitlines()) + "\n"); assert "No answer yet: nobody wrote what the scale showed" in o and "race" not in o, o
    kg = t.replace("# two litres showed: ", "# two litres showed: 2.0 kg"); full = "\n".join(put(l) if l in L else l for l in kg.splitlines()) + "\n"; assert "stays in the race" in look(tmp_path, full)
    with pytest.raises(X.Stop, match="Did it fall over before the cord was tight"): look(tmp_path, full.replace("4.5,out,", "0,out,fell over", 1))
def test_what_the_last_reader_of_photos_found(root, tmp_path):
    """two numbers in one line are both changed from pounds; over 20 kg says what it is; damp sand asks for nothing more; no middle in "look twice" before round 6"""
    lb = re.sub(r"(cart (?:locked|free)),([\d.]+),,", lambda m: f"{m[1]},{float(m[2]) * 2.20462:.1f},{float(m[2]) * 2:.1f},", beach(two_litres_showed="4.4 lb"))
    lb = re.sub(r"(cart turned),([\d.]+),", lambda m: f"{m[1]},{float(m[2]) * 2.20462:.1f},", lb); c, o = go(root, give(tmp_path, "s.csv", lb), "--day", "2027-01-02"); assert c == 0 and "I divided all 30 numbers" in o, o
    r = [l.split(",") for l in open(X.Places(root).sand).read().splitlines() if ",cart locked," in l]; assert all(abs(float(x[4]) / float(x[3]) - 2 / 2.20462) < .02 for x in r)
    for w in ("", "sure"): assert "over 20 kg I take no number" in stop(root, give(tmp_path, "b.csv", beach().replace("cart locked,5.4,,out,", "cart locked,35.9,,out," + w)))
    d = look(tmp_path, beach(dry_and_loose_down_to_cm="5", helper_push_kg="", cart_and_load_kg="")); assert "ask for it" not in d and "damp" in d
    o = look(tmp_path, beach(skip=(10,)).replace("cart locked,5.4,", "cart locked,14.9,")); assert "far from the others" in o and "middle one" not in o.split("NUMBERS FOR")[0] and "Without this round" not in o, o
    n = lambda w: fill("drill", mm40=[3, 4, 3, 3, 2, 3, 6, 8, 7, 2, 3, 4, 8, 6, 7, 9, 8, 9, 5, 6, 5], wet=[w] * 21); o = look(tmp_path, n("")); assert "Ask the student" not in o.split("\n\n")[1] and "boxes are open" not in o
    go(root, give(tmp_path, "d.csv", n("dry"))); c, o = go(root, give(tmp_path, "e.csv", fill("drill_watered", mm40=[6, 5, 7], going=["no"] * 3))); assert c == 0 and "In moist or watered ground 1 kg did not get this drill in either: Plan NO" in o, o
    go(root, give(tmp_path, "g.csv", "# ended: settled soil\n" + TOP + pulled(note="no. 7"))); h = open(root + "/docs/report/measured/LOGBOOK_FACTS.html").read(); assert "no. 7" not in h and "ended early, no answer" in h
def test_no_fit_while_a_line_of_the_drill_page_is_empty(root, tmp_path):
    f = lambda flat: fill("drill", mm40=[14, 23, 9, 5, 6, 4, 41, 52, 48] + flat + [""] * 9, going=["no", "yes", "no"] + ["no"] * 3 + ["yes"] * 3 + ["no"] * len(flat) + [""] * 9)
    c, o = go(root, give(tmp_path, "a.csv", f([""] * 3)), "--day", "2026-12-26"); m = root + "/docs/report/measured/"; p = root + "/docs/report/predictions/RESULT.md"
    for t in (o, open(m + "FACTS.md").read(), open(m + "LOGBOOK_FACTS.html").read(), open(p).read() if os.path.exists(p) else ""): assert "That fits" not in t and "we said" not in t and "EXPECT-ordinary" not in t and "Inside?" not in t
    assert c == 0 and "Still empty: 150 g flat (3 tries). We compare when every line is full." in o, o
    c, o = go(root, give(tmp_path, "b.csv", f([3, 4, 3])), "--day", "2026-12-26", "--replace"); assert c == 0 and "we said" in o and "EXPECT-ordinary" in open(p).read()
NODES = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip() if shutil.which("npm") else ""; PLAY = bool(shutil.which("node")) and subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, env=dict(os.environ, NODE_PATH=NODES)).returncode == 0
@pytest.mark.skipif(not PLAY, reason="needs node and playwright")
def test_the_evening_typed_on_the_phone_page(tmp_path):
    """the slips that really happen, from the page to the three lines: always one next step, never an answer too early"""
    e = subprocess.run(["node", REAL + "/docs/next_version/anchor_tests/results/evening_test.js", str(tmp_path)], capture_output=True, text=True, env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())); assert e.returncode == 0, e.stderr[-1500:]
    make = getattr(root, "__wrapped__", None) or root._get_wrapped_function(); n = [0]
    def play(*L):
        n[0] += 1; (tmp_path / str(n[0])).mkdir(); r = make(tmp_path / str(n[0])); o = []
        for f in L: c, t = go(r, str(tmp_path / (f + ".txt"))); assert c == 0, t; i = t.index("FOR THE STUDENT"); o.append(t[i:].splitlines()[1:4]); assert o[-1][2].startswith("Next") and (f == "void_two" or not re.search(r"\d times|clearly|\d kg \(", " ".join(o[-1])))
        return o
    second = "Next: the second garden morning, rounds 7 to 12, on the patch beside it. On the morning page tap Done"; six = "6 of 12 rounds, go on, the answer comes after round 12."
    a, b = play("comma", "comma"); assert a == b and a[1] == six and a[2].startswith(second)                                                                           # sent twice: the same lines once more
    a, = play("holes"); assert a[1].startswith("5 of 12") or a[1].startswith("4 of 12"); assert "round 3, no kilos at all; round 2, the long screw" in a[2] and "Forgotten: type it in" in a[2] and "Do not tap Done" in a[2]
    a, b = play("swapped", "corrected"); assert "Did you stop there? Then write \"limit\"" in a[2] and b[1] == six and b[2].startswith(second)                              # corrected on the phone: nobody is asked for --replace
    a, b = play("void_one", "void_two"); assert a[1] == six + " 1 spoiled." and a[2].startswith(second) and "held clearly more" in b[1] and "12 whole rounds" in b[0]
    a, = play("void_sheet"); assert a[1] == six and a[2].startswith(second)
    a, b = play("half", "whole"); assert a[1].startswith("3 of 12") and "from round 4 on" in a[2] and b[1] == six and b[2].startswith(second)
def test_the_sand_evenings_typed_on_the_phone_page(tmp_path):
    """both sand mornings, from the page to the three lines: nothing lost, nothing too early, what is missing is named"""
    if not PLAY: pytest.skip("needs node and playwright")
    e = subprocess.run(["node", REAL + "/docs/next_version/anchor_tests/results/sand_evening_test.js", str(tmp_path)], capture_output=True, text=True, env=dict(os.environ, NODE_PATH=NODES)); assert e.returncode == 0, e.stderr[-1500:]
    make = getattr(root, "__wrapped__", None) or root._get_wrapped_function(); n = [0]
    def play(*L, days=("2027-01-02", "2027-01-09"), code=0):
        n[0] += 1; (tmp_path / str(n[0])).mkdir(); r = make(tmp_path / str(n[0])); o = []
        for f, d in zip(L, days): c, t = go(r, str(tmp_path / (f + ".txt")), "--day", d); assert c == code, t; o.append(t if code else "\n".join(t[t.index("FOR THE STUDENT"):].splitlines()[1:4]))
        return o, r
    (a, b), _ = play("full", "full"); assert a == b and "It weighs 5.1 kg" in a and "stays open" in a and "# plain stick 20 cm deep, kg: 2.6" in open(tmp_path / "full.txt").read()
    (a,), _ = play("bare"); assert "No answer yet. Missing: what the scale showed" in a and "cart and load" in a and "how many cm deep" in a and "helper's push" in a and "Next, tonight" in a and "door" not in a and not re.search(r"\d kg", a)
    (a,), _ = play("hole"); assert "5 of 6 rounds" in a and "nothing in the table for round 4, turned" in a and "stays open" not in a
    (a,), _ = play("four_cm", code=1); assert "4 is the way in cm" in a
    (a,), _ = play("pounds"); assert "pounds (lb), so I changed all numbers" in a and "5.3 kg (wheels locked)" in a
    (a, b), r = play("void_one", "void_two"); assert "5.3 kg (wheels locked), 1.8 kg" in a and b.startswith("Sand morning 2, the scoop: 10 pulls in 5 rounds") and "stays in the race" in b
    h = open(r + "/docs/report/measured/LOGBOOK_FACTS.html").read(); assert "cart, 2 January 2027<" in h and "scoop, 9 January 2027<" in h and "fell over" in h                                # the first morning keeps its own day
def test_the_ten_drops_go_on_another_evening(root, tmp_path):
    f = lambda b, a="": fill("drops", dropped=[*a, *[""] * (10 - len(a))], set_by_hand=[*b, *[""] * (10 - len(b))]); G = lambda t, *k: go(root, give(tmp_path, "d.csv", t), "--day", "2026-12-27", *k)
    c, o = G(f("", "nynn")); assert c == 0 and "line B, laid down by hand, try 1" in o; c, o = G(f("nyn", "nynn")); assert c == 0 and "Next: line B, laid down by hand, try 4. Go on until 8 Y or 3 N" in o; c, o = G(f("nynyyyyyyy", "nynn")); assert c == 0 and "8 of 10. Yes" in o
    c, o = G(f("yynn", "yyyyyyyy")); assert c and "with other numbers" in o
def test_the_strip_is_read_against_the_slip_numbers(root, tmp_path):
    """no sum finds two swapped slips, two people do: kilos by slip number, as on the strip, no piece named"""
    c, o = go(root, give(tmp_path, "g.csv", TOP + pulled())); t = o[o.index("TWO MINUTES, TWO PEOPLE"):].split("\n\n")[0]; assert "1: 6.2, 2: 7.9, 3: 4.6, 4: 7.3, 5: 4.4, 6: 5.8," in t and "18: 5.9" in t and not re.search("screw|stick", t)
def test_spoiled_rounds_are_not_whole_rounds(root, tmp_path):
    """an answer always says how many rounds are whole; a round done again on the next morning takes the place of the spoiled one"""
    G = lambda t, d: go(root, give(tmp_path, "g.csv", t), "--day", d); lost = {(1, "long screw"): "stone", (2, "thick stick"): "other", (3, "middle stick"): "broke"}
    c, o = G(TOP + pulled(end=lost), "2026-12-28"); assert c == 0 and "6 of 12 rounds, go on, the answer comes after round 12. 3 spoiled." in o and "3 were left out" in o and "Only 3 of the 6 rounds are whole" in o and "3 rounds are not whole: do them once more in the rows \"again\" of page 8, if there is time" in o
    c, o = G(TOP + pulled(7, .2), "2026-12-29"); assert c == 0 and "only 9 of 12 rounds are whole: always say that beside the answer" in o and "Second garden morning" in o and "go on" not in o.split("WHAT I DID")[0], o
    c, o = G(TOP + pulled(more=.1, note="again", rounds=range(3)), "2026-12-29"); assert c == 0 and "36 pulls count, 12 rounds" in o and "are whole: always" not in o, o
def test_a_third_morning_when_fewer_than_eight_are_whole(root, tmp_path):
    lost = {(r, "long screw"): "stone" for r in (1, 2, 3, 4, 5)}; c, o = go(root, give(tmp_path, "g.csv", TOP + pulled(end=lost) + pulled(7, .2)), "--day", "2026-12-29"); three = o.split("THE GARDEN")[0]
    assert c == 0 and "only 7 are whole. At least 8 are needed: 1 more on a third morning" in o and "a third morning in the same ground: 1 more round, in the rows \"again\" of page 8" in three and "Do not tap Done" in three and "times" not in three, o
def test_a_scale_that_comes_back_in_pounds(root, tmp_path):
    c, o = go(root, give(tmp_path, "g.csv", TOP + pulled(more=-2) + pulled(7, -1.8, rounds=range(3)) + pulled(7, -1.8, rounds=range(3, 6), by=2.205)), "--day", "2026-12-29"); f = open(root + "/docs/report/measured/FACTS.md").read(); assert c == 0 and "rounds 10 to 12: every piece about 2.2 times" in o and "kilos of this test are not ready" in f and "The middle one of all pulls" not in f
    t = beach()
    for a, b in (("6,cart locked,5.3", "6,cart locked,11.7"), ("6,cart free,2.6", "6,cart free,5.7")): t = t.replace(a, b)
    o = look(tmp_path, t); assert "come back in pounds" in o and "NOT READY: the scale seems to have changed its unit" in o; assert "come back in" not in look(tmp_path, beach()) and "come back in" not in look(tmp_path, TOP + pulled() + pulled(7, 1.5))
def test_a_line_above_the_table_may_come_later(root, tmp_path):
    """the dry run or the weight of the cart is measured afterwards: the number must land, and another number is asked back"""
    G = lambda t: go(root, give(tmp_path, "s.csv", t), "--day", "2027-01-02"); c, o = G(beach(helper_push_kg="not measured", cart_and_load_kg="not measured")); assert "NOT READY: the cart was not weighed" in o and "only guessed" in o
    c, o = G(beach(helper_push_kg="1.0", cart_and_load_kg="5.6")); assert c == 0 and "helper's push of 1 kg" in o and "0.95 times its weight" in o and "NOT READY" not in o, o
    c, o = G(beach(helper_push_kg="0.6", cart_and_load_kg="5.6")); assert c and "I already have 1.0, the new table says 0.6" in o
def test_the_one_hour_is_a_test_of_its_own(root, tmp_path):
    H = "# typed on 2026-12-29\n" + TOP + "".join(f"settled soil,{81 + i},thick stick,{k},0,{'stone' if not k else 'out'},{'no film' if not k else ''}\n" for i, k in enumerate((5.9, 7.1, "", 4.4, 6.6, 8.2, 5.1)))
    c, o = go(root, give(tmp_path, "my_pulls.csv", H)); assert c == 0 and "6 pulls of the thick stick: all over 2.7 kg" in o and "29 December 2026" in o and "I took today" not in o and "tap Done" not in o and "12 rounds" not in o, o
    f = open(root + "/docs/report/measured/FACTS.md").read(); assert "between 4.4 and 8.2 kg" in f and "1 left out (pull 83: no film)" in f and "<td>7.1</td>" in open(root + "/docs/report/measured/LOGBOOK_FACTS.html").read() and not os.path.exists(X.Places(root).garden)
    c, o = go(root, give(tmp_path, "g.csv", H + pulled().split("\n", 0)[0]), "--day", "2026-12-30"); assert c == 0 and "6 of 12 rounds, go on" in o and "81" not in open(X.Places(root).garden).read(), o          # both in one file: each goes its own way
    c, o = go(root, give(tmp_path, "p.csv", "hour_pull,ground,hour_kg,end,note\n81,settled soil,17.2,out,\n"), "--day", "2026-12-30"); assert c and "stop at 15" in o
def test_the_logbook_page_shows_the_kilos_of_the_garden(root, tmp_path):
    """found on 24 December by two players: the sheet on the phone page writes 0 for the kilos at 60 to 120 cm, and the logbook page showed that 0 for every pull. The slip check says what is not in it"""
    t = "\n".join(re.sub(r"^((?:[^,]*,){4})[^,]*,", r"\g<1>0,", l) for l in pulled().splitlines()); t += "\n" + "\n".join(f"settled soil,16,{p},{k},0,out," for p, k in (("thick stick", 6.1), ("long screw", 7.7), ("middle stick", 4.8))) + "\nsettled soil,2,thick stick,,,stone,no film\n"
    c, o = go(root, give(tmp_path, "g.csv", TOP + t), "--day", "2026-12-28"); h = open(root + "/docs/report/measured/LOGBOOK_FACTS.html").read(); assert c == 0, o
    assert "<td>7.9</td>" in h and "<td>7.7</td>" in h and "<td>0</td>" not in h and "Not in this list: the rows \"again\"" in o and "there is no film of it" in o, o
def test_two_grounds_stay_apart_everywhere(root, tmp_path):
    t = TOP + pulled() + pulled(7, .2) + pulled(13, -2.5, "dug bed"); c, o = go(root, give(tmp_path, "g.csv", t), "--day", "2026-12-30"); assert c and "--ground two" in o
    c, o = go(root, give(tmp_path, "g.csv", t), "--day", "2026-12-30", "--ground", "two"); m = root + "/docs/report/measured/"; f, h = open(m + "FACTS.md").read(), open(m + "LOGBOOK_FACTS.html").read(); assert c == 0 and "36 pulls count" in o and "only the ones from the settled soil" in f and "Dug bed" not in f and "13, dug bed" in h and "1, settled soil" in h
def test_the_phone_page_starts_a_new_ground_at_round_one(root, tmp_path):
    """same round numbers in two grounds: kept apart under numbers of their own, and the same file may come again. 6.2 on the phone and 6.20 on paper are one pull"""
    G = lambda t, *a: go(root, give(tmp_path, "my_pulls.csv", t), "--day", "2026-12-30", *a); t = TOP + pulled() + pulled(7, .2) + pulled(1, -2.35, "dug bed")
    c, o = G(t); assert c and "rounds 1 to 12 in settled soil, rounds 21 to 26 in dug bed" in o
    c, o = G(t, "--ground", "two"); assert c == 0 and "36 pulls count, 12 rounds" in o and "I call them 21 to 26" in o, o
    c, o = G(t + pulled(7, -2.15, "dug bed")); assert c == 0 and "36 pulls count, 12 rounds" in o and "slip of the finger" not in o, o; go(root, "--undo")                      # asked once
    c, o = G(t.replace(",6.2,", ",6.20,")); assert c == 0 and "36 pulls count" in o or "ALREADY" in o; assert len(re.findall("^dug bed,", open(X.Places(root).garden).read(), re.M)) == 18

def test_letters_behind_a_number_and_reasons_of_the_form(root, tmp_path):
    """over 15 kg is asked back; 17.2 lb in one box is changed here, once; a slip number is no slipped cord; "note:" lines reach the pages"""
    G = lambda t: go(root, give(tmp_path, "g.csv", t), "--day", "2026-12-28"); end = {(1, "long screw"): "stone", (3, "middle stick"): "other"}; top = "# note: letters of round 4 unknown\n" + TOP
    c, o = G(top + pulled(end=end, rounds=range(4)) + pulled(rounds=range(4, 6), by=2.20462)); assert c and "stop at 15" in o and "17.2 lb" in o
    t = top + pulled(end=end, rounds=range(4), note="slip 7") + re.sub(r"^([^,]*,\d+,[^,]*,[\d.]+),", r"\1 lb,", pulled(rounds=range(4, 6), by=2.20462), flags=re.M) + pulled(more=.1, rounds=range(1), note="again; slip 19")
    c, o = G(t); f, h = (open(root + "/docs/report/measured/" + n).read() for n in ("FACTS.md", "LOGBOOK_FACTS.html")); assert c == 0 and "that is 7.80 kg" in o and "6 of 12 rounds, go on" in o and "come back in" not in o
    assert "Written on the form: letters of round 4 unknown" in f and "letters of round 4 unknown" in h and "the cord slipped off" not in f + h and "the whole round was done again" in f and '"other" on the form: the scale went off or the cord slipped' in f
def test_nobody_turned_the_wheels(root, tmp_path):
    c, o = go(root, give(tmp_path, "s.csv", "\n".join(l for l in beach().splitlines() if "cart turned" not in l) + "\n"), "--day", "2027-01-02"); f = open(root + "/docs/report/measured/FACTS.md").read()
    assert c == 0 and "stays open" in o.split("\n\n")[0] and "Nobody turned the wheels" in f and "A helper turned them" not in f and "NOT READY: turned wheels were not pulled" in o

def test_the_empty_tables_go_as_the_boxes_go(tmp_path):
    """page 8 and page 12: line by line the same piece, round and slip as box by box on the printed page"""
    subprocess.run(["pdftotext", "-layout", REAL + "/docs/build/thin/THIN_FOLDER.pdf", str(tmp_path / "t.txt")], check=True); P = open(tmp_path / "t.txt").read().split("\f"); W = dict(THICK="thick stick", LONG="long screw", MIDDLE="middle stick")
    boxes = [(W[a], int(b), int(c)) for a, b, c in re.findall(r"(THICK|LONG|MIDDLE)\s+no\. (\d+)/(\d+)", P[7])]; assert len(boxes) == 18
    for name, k, more in (("garden", 1, 0), ("garden_two", 2, 6)): T_ = [l.split(",") for l in X.EMPTY[name].splitlines() if l.startswith("settled")]; assert [(c[2], int(c[6][4:])) for c in T_] == [(b[0], b[k]) for b in sorted(boxes, key=lambda b: b[1])] and [int(c[1]) for c in T_] == [r + more for r in range(1, 7) for _ in range(3)]
    m = re.search(r"^\s*pull\s+L\s+((?:T\s+){6})L\s*$", P[11], re.M); o = ["L", *m[1].split(), "L"]; assert re.search(r"at the end\s+S\s", P[11]); T_ = [l.split(",")[2][5].upper() for l in X.EMPTY["sand"].splitlines() if l.startswith("dry sand")]; assert T_ == o and len(T_) == 8
def test_the_state_for_a_new_chat(root, tmp_path):
    """--state says nothing is measured, then the drill and its plan, never writes, and the page for a new chat stays short and without a person"""
    before = own(root); s = X.state(root, "2026-12-27"); assert "- Nothing. No result file" in s and "drill again" in s.split("- today: ")[1].split("\n")[0] and "2027-01-15 at 09:00" in s and own(root) == before
    assert go(root, give(tmp_path, *I.one("drill", "yes", mark="")))[0] == 0; s = X.state(root, "2027-01-16"); assert "- Nothing" not in s and "The drill by hand" in s and "Plan YES" in s and s.count("(over)") == 3
    t = open(REAL + "/docs/build/NEW_CHAT.md", encoding="utf-8").read(); assert len(t) < 9000 and "- 24 Dec 2026: " in s and "@" not in t and not re.search(r"\bHarry\b", t) and "docs/build/NEW_CHAT.md" in open(REAL + "/CLAUDE.md").read()
    for f in re.findall(r"`((?:docs|scripts)/[^` ]+)`", t): assert os.path.exists(REAL + "/" + f), f
def test_numbers_that_a_photo_gives_wrong(root, tmp_path):
    """340 for 34, centimetres for mm: refused. One try or pull far from the others: said, never taken out, and silent when nothing is odd"""
    H = "part,ground,push_g,lean_deg,way,mm10,mm20,mm40,going,pull_kg,note,wet\n"; L = [("150,45,right", (34, 28, 31)), ("150,45,wrong", (5, 6, 4)), ("1000,45,right", (52, 48, 55)), ("150,20,right", (24, 9, 26))]; T_ = lambda ch={}: H + "".join(f"first,ordinary,{k},,,{ch.get((i, j), x)},{'yes' if x > 20 else 'no'},,,moist\n" for i, (k, v) in enumerate(L) for j, x in enumerate(v))
    say = lambda t: go(root, "--look", give(tmp_path, "t.csv", t))[1]
    assert "far from" not in say(T_()) and "340 mm cannot be" in stop(root, "--look", give(tmp_path, "t.csv", T_({(0, 0): 340}))) and "Centimetres?" in stop(root, "--look", give(tmp_path, "t.csv", T_({(2, 0): 5.2}))); s = say(T_({(1, 1): 66})); assert "the WRONG way, ordinary ground, try 2: 66 mm, far from the other 2" in s and "It stays in" in s
    g = X.EMPTY["garden"].replace("two litres showed: ", "two litres showed: 2.0 kg"); V = iter([6.1, 7.6, 4.7, 1.2, 4.4, 5.8, 4.9, 6.3, 7.9, 5.7, 4.2, 7.1, 7.4, 6.6, 4.8, 4.3, 7.7, 6.0]); f = lambda z: "\n".join(",".join(c[:3] + [str(z(next(V)))] + ["", "out"] + c[6:]) if (c := l.split(","))[0] == "settled soil" else l for l in g.split("\n")); a = say(f(lambda x: x))
    assert "Round 2, long screw: 1.2 kg, far from the other pulls" in a and "slip 4" in a and "18 pulls are in and count" in a
def test_a_number_said_in_passing(root, tmp_path):
    """kept word for word, shown by --state, never in the facts, not lost by --undo, and no address gets in"""
    c, t = go(root, "--said", "garden, scale shows 3.4, letters not known", "--day", "2026-12-28"); assert c == 0 and "not as a result" in t; c, t = go(root, "--said", "garden, scale shows 3.4, letters not known", "--day", "2026-12-28"); assert "already" in t; go(root, "--said", "drill, about 3 cm, then the tip snapped", "--day", "2026-12-28")
    s = X.state(root, "2026-12-29"); assert s.count("- 2026-12-28: ") == 2 and "- Nothing. No result file" in s; f = root + "/" + X.SAID; keep = open(f).read()
    assert "Nothing was kept" in stop(root, "--said", "mail me at a@b.de") and "Nothing was kept" in stop(root, "--said", "3.4"); assert go(root, give(tmp_path, *I.one("drill", "yes", mark="")))[0] == 0 and "3.4" not in open(root + "/docs/report/measured/FACTS.md").read(); assert go(root, "--undo")[0] == 0 and open(f).read() == keep
