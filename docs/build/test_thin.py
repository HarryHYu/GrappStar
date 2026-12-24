"""THE THIN FOLDER says the same numbers and rules as its long sheets, and its short forms are enough for the programs.   python -m pytest -q docs/build/test_thin.py
Red? A long sheet has changed. Read the line below, change pages.py if a rule is new, then: python docs/build/thin/make.py"""
import importlib.util
import os
import re
import shutil
import sys

import pytest

H = os.path.dirname(os.path.abspath(__file__)); T = H + "/thin"; R = os.path.abspath(H + "/../.."); sys.dont_write_bytecode = True
if not shutil.which("pdftotext"): pytest.skip("needs poppler-utils", allow_module_level=True)


def load(n, f):
    s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


pages = load("pages", T + "/pages.py")


@pytest.fixture
def m(monkeypatch): monkeypatch.setitem(sys.modules, "pages", pages); return load("thin_make", T + "/make.py")


def test_every_number_and_rule_is_the_one_of_the_long_sheet(m):
    bad = m.wrong(); assert not bad, "\n" + "\n".join(bad)


def test_the_pdf_is_as_new_as_its_sheets(m):
    from pypdf import PdfReader
    v, _ = m.values(); n = len(PdfReader(m.OUT).pages); assert n == len(pages.PAGES) <= 12
    import subprocess
    norm = lambda t: sorted(re.findall(r"[A-Za-z\d.]*[A-Za-z\d]", re.sub(r"(?<=[a-z])-\s*(?=[a-z])", "", t)))
    assert len(PdfReader(m.ONE).pages) == len(pages.ONLY) == 2
    for f, i, p in [(m.OUT, i, p) for i, p in enumerate(pages.PAGES, 1)] + [(m.ONE, i, p) for i, p in enumerate(pages.ONLY, 1)]:
        got = subprocess.check_output(["pdftotext", "-f", str(i), "-l", str(i), f, "-"], text=True); want = norm(re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:b|u)>", "", m.fill(p["title"] + " " + p["body"], v)).replace("&nbsp;", " ")))
        left = list(norm(got)); miss = [w for w in want if not (w in left and (left.remove(w) or True))]; assert not miss, (f"page {i} of {os.path.basename(f)} is old, run docs/build/thin/make.py", miss[:12])


@pytest.mark.parametrize("sheet, old, new", [("BITE", "until it shows 150 g", "until it shows 200 g"), ("GAR", "Pull level, 1 cm every 2 ticks", "Pull level, 1 cm every 3 ticks"), ("CARD", "both big screws, plate, ploughs | 15 kg", "both big screws, plate, ploughs | 12 kg"), ("GAR", "Never split a round", "You may split a round"), ("SAFE", "Never the cord round a hand", "The cord may go round a hand"), ("PULL", "Stop at 3 kg", "Stop when it cracks")])
def test_it_goes_red_when_a_long_sheet_changes(m, sheet, old, new):
    f = getattr(pages, sheet); before = m.text(f); v0, _ = m.values(); assert old in before; m._text[f] = before.replace(old, new); v, bad = m.values(); assert bad or m.wrong(v) or v != v0, "nobody noticed"      # another number: the PDF is then older than the sheet, the test above is red


def test_only_diamond_names_the_shots_of_the_short_film():
    pytest.importorskip("PIL"); r = load("rough_cut_thin", R + "/docs/report/rough_cut/rough_cut.py"); L = sorted(chr(65 + list(r.SHOT).index(s[1])) for _, p in r.short_cut() for s in p if s[0] == r.C)
    assert f"Film only shots {', '.join(L[:-1])} and {L[-1]}" in pages.ONLY[0]["body"].replace("<b>", "")


def test_a_typed_number_is_caught(m): assert m.typed("Stop at 15 kg, page ~4~, [[big]] kg") == ["15"]


@pytest.mark.parametrize("f", ["OUT", "ONE"])
def test_plain(m, f):
    from pypdf import PdfReader
    r = PdfReader(getattr(m, f)); t = " ".join(p.extract_text() for p in r.pages); assert "\u2014" not in t and "\u2013" not in t and "@" not in t
    fonts = {str(f.get_object()["/BaseFont"]) for p in r.pages for f in p["/Resources"]["/Font"].values()}; assert all(re.search("Liberation-?Sans|Arial", f) for f in fonts), fonts


def test_the_short_forms_are_enough_for_the_programs(tmp_path):
    """one number for each try is left. The programs must still give their answer"""
    sys.path[:0] = [R + "/testkit", R + "/docs/next_version/anchor_tests/first_numbers"]; import analyse as A, small_tests as S
    row = lambda g, p, l, mm, go, way="right", wet="moist": dict(wet=wet, part="first", ground=g, push_g=p, lean_deg=l, way=way, mm10=None, mm20=None, mm40=mm, going=go)
    three = lambda *a, **k: [row(*a, **k)] * 3; clean = lambda rows: [{k: x for k, x in r.items() if x is not None} for r in rows]; say = lambda rows: S.bite(clean(rows), A)["sentence"]
    low = three("ordinary", 150, 45, 4, "no") + three("ordinary", 150, 20, 3, "no") + three("ordinary", 150, 45, 3, "no", way="wrong")
    assert "Plan YES" in say(three("ordinary", 150, 45, 41, "yes") + three("ordinary", 150, 20, 33, "yes") + three("ordinary", 150, 45, 4, "no", way="wrong") + three("ordinary", 1000, 45, 60, "yes"))
    assert "Plan NO" in say(low + three("ordinary", 1000, 45, 8, "no") + three("bed", 1000, 45, 9, "no")) and "Too dry to say" in say(low + three("ordinary", 1000, 45, 8, "no", wet="dry") + three("bed", 1000, 45, 9, "no", wet="dry")) and "Plan HALF" in say(low + three("ordinary", 1000, 45, 30, "yes") + three("bed", 1000, 45, 60, "yes"))
    assert "really help" in str(S.wheel([dict(blocked=340, turning=170, weight=240)] * 8, "table"))
    sand = load("sand_short_thin", R + "/docs/next_version/which_ground/sand_short.py"); f = tmp_path / "s.csv"; f.write_text(",".join(sand.COL) + "\n" + "".join(",".join(dict(round=str(i), soil="dry sand", piece=p, kg_first_5cm=k, end="out").get(c, "") for c in sand.COL) + "\n" for i in range(1, 6) for p, k in (("cart locked", "5.1"), ("cart free", "2.6")))); rows = sand.read(str(f)); assert len(rows) == 10 and "YES" in sand.says(sand.ratio(rows, "cart locked", "cart free")[0], "yes", 1.5)


def test_the_table_for_the_helpers_push(m):
    """page 11, SAND_DAY page 3 and scripts/after_a_test.py give the same number: half way between 4 x (S - D) / D and 0.7, halved once. No number, only "again", where the dry run alone is over 1.3"""
    X = load("after_a_test_push", R + "/scripts/after_a_test.py"); b = pages.PAGES[10]["body"]; t = b[b.index("S minus D<th>"):b.index("</table>", b.index("S minus D<th>"))]; D = [float(x) for x in re.findall(r"<th>D ~([\d.]+)~", t)]; rows = re.findall(r"<tr><th>~([\d.]+)~((?:<td[^>]*>~?[\w.]+~?)+)", t); assert len(D) == 8 and len(rows) == 6
    for x, c in rows:
        for d, v in zip(D, re.findall(r"<td[^>]*>~?([\w.]+)~?", c), strict=True): own = 4 * float(x) / d; assert v == "again" if own > 1.3 + 1e-9 else abs(float(v) - (own + .7) / 2) < .0501 and float(v) == X.halfway(own), (x, d, v)
    import pypdf; PR = load("push_rule_thin", R + "/docs/next_version/which_ground/push_rule.py"); p3 = pypdf.PdfReader(R + "/docs/next_version/which_ground/SAND_DAY.pdf").pages[2].extract_text()
    for x in PR.XS: assert f"{float(x):.1f} " + " ".join(PR.box(x, d) for d in PR.DS) in re.sub(r"\s+", " ", p3), x


def test_the_sand_answers_page_says_what_the_program_says():
    """the invented examples of SAND_ANSWERS, judged by the program for the real pulls, and still one page"""
    import pypdf; d = R + "/docs/next_version/which_ground/"; load("sand_answers", d + "sand_answers.py").check(); assert len(pypdf.PdfReader(d + "SAND_ANSWERS.pdf").pages) == 1


def test_the_garden_order_is_printed_once_and_the_same():
    """nobody throws a die: the boxes of page 8 stand in the order of garden_order.py, the slips run on, each order once a morning"""
    M = load("garden_order", R + "/docs/next_version/anchor_tests/garden_order.py"); b = pages.PAGES[7]["body"]; c = re.findall(r"<b>(THICK|LONG|MIDDLE)</b> no\. ~(\d+)~/~(\d+)~", b); D = dict(T="THICK", L="LONG", M="MIDDLE")
    assert c == [(D[x], str(3 * r + j + 1), str(3 * r + j + 19)) for r in range(6) for j, x in enumerate(M.ORDER[r + 1])] and len({M.ORDER[r] for r in range(1, 7)}) == 6 and all(M.ORDER[r] == M.ORDER[r + 6] for r in range(1, 7))
    assert M.SAY in open(R + "/docs/next_version/test_days/GARDEN_DAY.md", encoding="utf-8").read() and " die" not in b and " die" not in pages.PAGES[6]["body"]
def test_one_printed_order_in_every_sand_paper():
    """nobody draws slips on the sand. The order stands in sand_short.py, all others say the same"""
    O = load("sand_order", R + "/docs/next_version/which_ground/sand_short.py").ORDER; rd = lambda f: open(R + "/" + f, encoding="utf-8").read(); say = lambda i: ", ".join(O[i])
    assert [re.findall(r"<b>([LFT])</b> <i>", l) for l in pages.PAGES[11]["body"].split("<tr>") if l.startswith("<th>pull<td")] == [list("".join(O[i] for i in range(1, 7)))] and "".join(O[i] for i in range(1, 7)) == "LTTTTTTL"          # one row of boxes, from left to right
    assert list(pages.ORD2) == [O[i] for i in range(7, 12)]
    import json; Z = json.loads(rd("docs/next_version/anchor_tests/results/pieces.json"))["sand"]; W = dict(L="locked", F="free", T="turned", S="one scoop", C="cart locked"); assert Z["order"] == [[W[c] for c in O[i]] for i in range(1, 7)] and Z["order2"] == [[W[c] for c in O[i]] for i in range(7, 12)]
    assert all(f"Round {i}: {say(i)}." in rd("docs/next_version/which_ground/SAND_DAY.md") for i in O)
    import subprocess
    t = subprocess.check_output(["pdftotext", "-layout", R + "/docs/next_version/which_ground/SAND_DAY.pdf", "-"], text=True); L = [re.findall(r"[LFTSC](?:, [LFTSC])+", l) for l in t.splitlines()]; assert re.search(r"Order in the round\s+" + r"\s+".join(say(i) for i in range(1, 7)) + r"\s", t) and [say(i) for i in range(7, 12)] in L
    for f in ("docs/next_version/which_ground/SAND_DAY.md", "docs/next_version/test_days/SAND_DAY_PLAN.md", "docs/report/paper/CART_PAPER_PROTOCOL.md"): assert not re.search(r"order (?:of the three )?(?:comes )?from (?:a|the) cup|Toss a coin", rd(f).split("## 3")[0]), f


def test_every_page_sends_him_only_to_papers_he_can_find():
    """he holds the thin folder, the zips, the phone page and the help page. Nobody gave him envelopes. A sheet that a page names lies in the zip it names, a file of the project in its folder"""
    import glob, zipfile
    Z = {n: {os.path.basename(x)[:-4] for x in zipfile.ZipFile(R + f"/docs/next_version/faster_print/{n}.zip").namelist() if "/sheets/" in x} for n in ("First_week", "Print_these_next", "Later")}
    for i, p in enumerate(pages.PAGES + pages.ONLY, 1):
        t = re.sub(r"<[^>]+>|~", "", p["body"] + " " + p["more"]); assert "nvelope" not in t, i
        for s, z in re.findall(r"sheet (\w+) in (\w+)\.zip", t): assert s in Z[z], (i, s, z)
        for a, b in re.findall(r"docs/student, folder (\d), files? (\d\d?)", t): assert glob.glob(R + f"/docs/student/{a}_*/{b}_*") + glob.glob(R + f"/docs/student/{a}_*/{int(b)}_*"), (i, a, b)
