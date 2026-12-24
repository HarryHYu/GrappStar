"""python3 -m pytest -q testkit/film_reader          Everything in here is MADE UP. About a minute: a few films are drawn. How often it is right on many: trial.py"""
import csv, os, re, sys
import pytest
cv2 = pytest.importorskip("cv2")
if not hasattr(getattr(cv2, "aruco", None), "DICT_4X4_100"):
    pytest.skip("this OpenCV has no aruco", allow_module_level=True)
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import board as B, made_films as M, read_film as R


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    """one scale, learned from 0.00, and films of some kinds"""
    d = str(tmp_path_factory.mktemp("films"))
    r = np.random.default_rng(3)
    s = M.Display(r)
    M.film(os.path.join(d, "learn.mp4"), r, "clean", s, learn=True)
    L, name = R.learn(os.path.join(d, "learn.mp4"), "0.00", os.path.join(d, "scale.json"))
    assert os.path.exists(name)
    os.remove(os.path.join(d, "learn.mp4")), os.remove(name)
    truth = {}
    for i, k in enumerate(("shake", "hold", "pounds", "late start", "no slip", "display off", "dim"), 1):
        s.unit = "lb" if k == "pounds" else "kg"
        truth[k] = M.film(os.path.join(d, f"{i}_{k.replace(' ', '_')}.mp4"), r, k, s, slip=i)
    return d, R.load_scale(os.path.join(d, "scale.json")), truth


def test_a_day(day):
    d, L, truth = day
    with open(os.path.join(d, "form.csv"), "w") as f:
        f.write("slip,soil,round,piece,end,note\n1,settled soil,1,thick stick,out,MADE UP INVENTED\n2,settled soil,1,long screw,out,\n7,settled soil,2,thick stick,out,INVENTED\n")
    R_, allowed = R.folder(d, L, os.path.join(d, "form.csv"))
    got = {re.sub(r"^\d_|\.mp4", "", f).replace("_", " "): r for f, r in R_}
    assert not allowed and os.path.exists(os.path.join(d, "NOT_YET_my_pulls.csv")) and not os.path.exists(os.path.join(d, "my_pulls.csv"))
    for k in ("shake", "dim"):
        assert not got[k]["sure"] or abs(got[k]["kg"] - truth[k]) <= R.SAME
    assert got["shake"]["sure"] and got["shake"]["slip"] == 1, got["shake"]["why"]
    for k, w in (("hold", "never falls"), ("pounds", "signs beside"), ("late start", "starts too late"), ("no slip", "slip"), ("display off", "")):
        assert not got[k]["sure"] and w in "; ".join(got[k]["why"]), (k, got[k]["why"])
    rows = R.table(os.path.join(d, "NOT_YET_my_pulls.csv"))
    assert {r["read"] for r in rows} == {"by program", "by eye"} and all((r["read"] == "by program") == bool(r["kg_first_5cm"]) for r in rows) and all(r["note"].startswith("READ IT YOURSELF") for r in rows if r["read"] == "by eye")
    page = open(os.path.join(d, "CHECK.html"), encoding="utf-8").read()
    assert page.count("<section") == 7 and page.count("READ IT YOURSELF") >= 5 and "data:image/jpeg" in page and "By eye stays the rule" in page and "http" not in page
    curve = R.table(os.path.join(d, "curves", "1_shake.csv"))
    assert max(float(r["kg"]) for r in curve if r["kg"]) >= truth["shake"] - .001 and max(float(r["cm"]) for r in curve if r["cm"]) > 5.5


def test_the_garden_program_takes_the_table(day):
    d, _, truth = day
    sys.path.insert(0, os.path.join(HERE, "..", "..", "docs", "next_version", "anchor_tests"))
    A = pytest.importorskip("analyse")
    if not hasattr(A, "ALL"):
        pytest.skip("another analyse.py")
    lines = [l for l in open(os.path.join(d, "NOT_YET_my_pulls.csv"), encoding="utf-8").read().splitlines() if not l.startswith((",", "\""))]
    f = os.path.join(d, "INVENTED_t.csv")
    open(f, "w").write("\n".join(lines) + "\n")
    p, invented = A.read(f)
    assert invented and [q["piece"] for q in p][0] == "thick stick" and abs(p[0]["kg"] - truth["shake"]) <= R.SAME


def rows(n, off=0.0, unsure=0):
    return [(f"{i}.mov", dict(sure=i >= unsure, kg=5 + (off if i == n - 1 else 0), why=[])) for i in range(n)]


@pytest.mark.parametrize("n, off, unsure, ok, word", [(9, 0, 0, False, "NOT YET"), (10, 0, 0, True, "ALLOWED"), (10, 0, 2, True, "ALLOWED"), (10, 0, 3, False, "seldom"), (10, .06, 0, False, "wrong"), (12, .05, 0, True, "ALLOWED")])
def test_the_rule_of_ten(tmp_path, n, off, unsure, ok, word):
    (tmp_path / "by_eye.csv").write_text("film,kg\n" + "".join(f"{i}.mov,5\n" for i in range(n)))
    a, s, _ = R.compare(rows(n, off, unsure), str(tmp_path / "by_eye.csv"))
    assert a is ok and word in s


def test_every_digit_in_many_fonts_and_never_half_a_digit():
    """no film: only the display. A digit between two numbers has to give nothing, not a third number"""
    wrong = read = 0
    for seed in range(6):
        r = np.random.default_rng(seed)
        s = M.Display(r)
        small = lambda a: cv2.GaussianBlur(cv2.resize(a, None, fx=R.PX / M.Q, fy=R.PX / M.Q, interpolation=cv2.INTER_AREA), (0, 0), 1.5).clip(0, 255).astype(np.uint8)
        L = R.fit(small(s.draw("0.00")), "0.00")
        assert L, seed
        L.update(contrast=s.paper - s.ink, turned=False)
        for t in ("1.23", "4.56", "7.89", "0.07", "11.11", "14.74", "9.61"):
            assert R.look(small(s.draw(t)), L)[0] == t, (seed, t)
        for a, b in (("1.99", "2.00"), ("5.65", "5.80"), ("9.98", "10.01"), ("6.08", "8.36")):
            for mix in (.15, .3, .45, .6, .8):
                g = R.look(small(s.draw(b, a, mix)), L)[0]
                read += g is not None
                wrong += g not in (None, a, b)
    assert wrong == 0, (wrong, read)


def test_the_printed_sheet_is_true_to_size(tmp_path):
    pytest.importorskip("reportlab")
    pdfium = pytest.importorskip("pypdf")
    f = str(tmp_path / "b.pdf")
    B.pdf(f)
    p = pdfium.PdfReader(f).pages
    assert [round(float(p[0].mediabox.width) / 72 * 25.4), round(float(p[0].mediabox.height) / 72 * 25.4)] == [297, 210] and len(p) == 4
    assert open(f, "rb").read() == open(os.path.join(HERE, "FILM_BOARD.pdf"), "rb").read(), "run board.py"
    t = p[0].extract_text() + p[1].extract_text()
    assert "10.0 cm" in t and "By eye stays the rule" in t and "pip install opencv-python" in t


def test_what_is_written_about_the_trial_is_what_came_out():
    f = os.path.join(HERE, "trial.csv")
    t = R.table(f)
    said = [r for r in t if r["result"] in ("right", "WRONG, NOT SAID")]
    k = sum(r["result"] != "right" for r in said)
    s = open(os.path.join(HERE, "RESULTS.md"), encoding="utf-8").read()
    assert f"{len(t)} films" in s and f"a number {len(said)} times" in s and f"{k} of these" in s and min(int(r["display"]) for r in t) >= 1000


def test_a_folder_as_a_phone_makes_it(tmp_path):
    """the films lie one folder deeper, copied twice, changed on the phone, with things beside them that are no films"""
    d = tmp_path / "100APPLE"
    d.mkdir()
    for n, b in {"IMG_0412.MOV": b"a" * 50, "IMG_0413.MOV": b"b" * 50, "IMG_0413 2.MOV": b"b" * 50, "IMG_E0412.MOV": b"c" * 40, "IMG_0414.mov": b"", "._IMG_0412.MOV": b"x", "IMG_0412.AAE": b"x", "IMG_0400.HEIC": b"x",
                 "PXL_20261227_190502123.TS.mp4": b"d" * 50, "20261228_061502.mp4": b"e" * 50, "IMG_E0500.MOV": b"f" * 50}.items():
        (d / n).write_bytes(b)
    keep, out = R.films(str(tmp_path))
    assert [os.path.basename(f) for f in keep] == ["20261228_061502.mp4", "IMG_0412.MOV", "IMG_0413.MOV", "IMG_E0500.MOV", "PXL_20261227_190502123.TS.mp4"]
    t = "\n".join(out)
    assert len(out) == 3 and "IMG_0413 2.MOV: the same film as" in t and "IMG_E0412.MOV: changed on the phone" in t and "IMG_0414.mov: empty" in t
