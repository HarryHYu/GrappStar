"""STARTED_LATE: the page has the words and numbers of its program, the student's copy is the same file, and the days fit dates.json."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/started_late"); sys.dont_write_bytecode = True
import make_page as M, started_late as S
rd = lambda f: open(os.path.join(H, f), encoding="utf-8").read()
pdf = " ".join(subprocess.check_output(["pdftotext", "-layout", H + "/started_late/STARTED_LATE.pdf", "-"], text=True).split())
def test_words(): assert rd("started_late/STARTED_LATE.md") == M.md()
def test_pdf_is_new():
    for w in ("You begin later? What still fits", f"{M.r(39, 'short')} of", "Hours and chances are calculated from guesses", "ask in the chat"): assert w in pdf, w
    raw = " ".join(subprocess.check_output(["pdftotext", "-raw", H + "/started_late/STARTED_LATE.pdf", "-"], text=True).split())
    for x in M.ROWS:
        for c in x: assert " ".join(c.replace("**", "").split()) in raw, c
def test_same_file(): assert open(H + "/started_late/STARTED_LATE.pdf", "rb").read() == open(H + "/../student/0_YOU_BEGIN_LATER_one_page.pdf", "rb").read()
def test_days():
    d = {x["id"]: x["at"] for x in json.loads(rd("today_page/dates.json"))["dates"]}; assert d["conrad"].startswith("2027-01-08") and d["go"].startswith("2027-01-06") and d["diamond"].startswith("2027-01-15T09") and S.CEND == 38 and S.END == 44
def test_no_blame():
    t = M.md().lower(); assert not [w for w in ("too late", "should have", "unfortunately", "you missed", "sadly") if w in t]
def test_numbers():
    t = rd("started_late/started_late.txt")
    for d, n in S.STARTS: l = next(x for x in t.splitlines() if x.startswith(n)); assert str(M.h[d]) in l and str(M.r(d, "short")) in l
