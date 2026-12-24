"""No paper may name a drying temperature under 100 C for the black plastic (PPA-CF).   python3 -m pytest -q docs/build/test_black_plastic.py
The maker says 100 to 140 C in a drying oven or 110 to 120 C on the printer's heatbed; our papers once said 70 and 80 (docs/next_version/faster_print/BLACK_PLASTIC.md)."""
import functools
import hashlib
import html
import os
import re
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# older versions, records of what was, and the page that tells the story of the wrong number
OLD = re.compile(r"^(docs/build/test_25_facts\.py|kedge/(dist_|out|gs/|site/|round|pack_gs|pack_proto|pack_v(2\d|3[0-6])/)|base/out/|base/site/|base/spec/|originals/|docs/(LOG|test_runs/|review/|media/|README_)|knowledge/|review/|render/)")
STORY = "docs/next_version/faster_print/BLACK_PLASTIC"
TEMP = re.compile(r"(?<![\d.])(\d{2,3})\s*(?:°\s*|deg(?:rees)?\s*)?C\b")


@functools.lru_cache(None)
def papers():
    ls = subprocess.run(["git", "-C", ROOT, "ls-files", "*.md", "*.py", "*.html", "*.pdf"], capture_output=True, text=True).stdout.splitlines()
    return [f for f in ls if not OLD.match(f) and not f.startswith(STORY) and f != "docs/build/test_black_plastic.py" and os.path.exists(os.path.join(ROOT, f))]


def text(f):
    p = os.path.join(ROOT, f)
    if f.endswith(".pdf"):
        import pypdf
        t = " ".join(q.extract_text() for q in pypdf.PdfReader(p).pages)
    else:
        t = open(p, encoding="utf-8", errors="replace").read()
        if f.endswith(".html"):
            t = html.unescape(re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", " ", t))
    return re.sub(r"\s+", " ", re.sub(r"\"\s*\n\s*f?\"|<[^>]{1,200}>|\*\*|&deg;", " ", t))


def too_cold(t):
    """[words] that dry the black plastic under 100 C. PLA, TPU and PETG are dried colder, so the last plastic named before the number counts."""
    bad = []
    for m in re.finditer(r"\b(?:dry|dries|dried|drying)\b", t, re.I):
        end = re.search(r"\b(?:PLA|TPU|PETG)\b", t[m.end():m.end() + 110])
        after = t[m.end():m.end() + (end.start() if end else 110)]
        n = TEMP.search(after)
        if not n or not 40 <= int(n[1]) < 100:
            continue
        named = re.findall(r"PPA|black (?:strong )?plastic|strong black|\bPLA\b|TPU|PETG|\b2e\b", t[max(0, m.start() - 400):m.start()] + after[:n.start()])
        if named and named[-1] not in ("PLA", "TPU", "PETG"):
            bad.append(t[max(0, m.start() - 40):m.end() + n.end() + 25])
    return bad


def test_the_search_finds_the_old_words():
    for t in ("PPA-CF (black). Dry the spool first, about 80 C for 8 hours", "the black PPA-CF: dry the filament first: 70 C for 8 hours, or what the bag says", "PPA-CF: hardened nozzle, filament dried (80 C, 8 h)",
              "Black strong plastic (PPA-CF) drinks water. Dry means: about 80 °C for 8 hours"):
        assert too_cold(t), t
    for t in ("PPA-CF: dry it on the heatbed at 110 to 120 C for 12 hours", "PPA-CF is black. TPU: dry the filament (55 C for 6 h)", "PLA: dry it at 50 C"):
        assert not too_cold(t), t


PARTS = 6                       # all PDFs in one go take over a minute on GitHub, and there one test may take 60 s


@functools.lru_cache(None)
def pdfs():
    """every PDF, and copies with the same bytes only once"""
    one = {}
    for f in papers():
        if f.endswith(".pdf"):
            one.setdefault(hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest(), f)
    return sorted(one.values(), key=lambda f: -os.path.getsize(os.path.join(ROOT, f)))


@pytest.mark.parametrize("kind", ["md", "py", "html"] + [f"pdf{i}" for i in range(PARTS)])
def test_no_paper_dries_the_black_plastic_too_cold(kind):
    files = pdfs()[int(kind[3:])::PARTS] if kind.startswith("pdf") else [f for f in papers() if f.endswith("." + kind)]
    assert files, "no file of this kind was read"
    bad = {f: b for f in files for b in [too_cold(text(f))] if b}
    assert not bad, bad



@pytest.mark.parametrize("f", ["docs/build/src/04_printing.md", "docs/build/fix_it/tree_a.py", "base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf", STORY + ".md"])
def test_the_right_words_are_there(f):
    t = text(f)
    assert re.search(r"110 to 120 ?°? ?C", t) and "glue stick" in t and "itchen oven" in t, f


def test_the_drying_page_says_what_our_other_papers_say():
    """hours of the print files, the loads of three papers, the day no black part may be printed before"""
    import datetime, sys
    F = "docs/next_version/faster_print/"; sys.path.insert(0, os.path.join(ROOT, F, "black_roll")); import plan
    t = text(F + "black/BLACK_DRYING.md"); assert t.replace("*", "") and "44 minutes" in t and round(plan.hours("piece") * 60) in (43, 44)
    H = plan.hours; assert all(H(n) <= 15 for n, *_ in plan.ORDER) and H("go1") + H("go2") + 2 * H("drills") < 6 and "about 5 such pairs" in t          # 1: first piece, small dart goes. 2: body. 3: fit test, sled. 4: yoke. 5: shaft
    assert "about 17 MPa" in text("kedge/round11/LEG_ROUND_12.md") and "13 to 20 MPa with both" in text("kedge/round11/checks/SLEEVE_OWN.md") and "badly dried" in text("kedge/round11/LEG_ROUND_12.md")
    r = text("base/out/d51/physics/RANGE_NOTE.md"); assert "six sided end 2.15 MPa (7.0)" in r and "six sided end 7.18 MPa (2.1)" in r and "30 across" in r
    for load, dry, wet in ((17, "1.8", None), (2.15 * 2, "7", "2.8"), (7.18 * 2, "2.1", None)):
        assert f"{30 / load:.1f}".removesuffix(".0") == dry and f"{dry} times" in t and (12 / load < 1 if wet is None else f"{12 / load:.1f}" == wet and f"{wet} times" in t)
    assert datetime.date(2027, 1, 16).weekday() == 5 and "16 January" in t and "BLACK_DRYING" in text(F + "BLACK_PLASTIC.md") and "BLACK_DRYING" in text(F + "black/BLACK_CARD.pdf")
