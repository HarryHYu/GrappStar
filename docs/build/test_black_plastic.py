"""No paper may name a drying temperature under 100 C for the black plastic (PPA-CF).   python3 -m pytest -q docs/build/test_black_plastic.py
The maker says 100 to 140 C in a drying oven or 110 to 120 C on the printer's heatbed; our papers once said 70 and 80 (docs/next_version/faster_print/BLACK_PLASTIC.md)."""
import functools
import html
import os
import re
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# older versions, records of what was, and the page that tells the story of the wrong number
OLD = re.compile(r"^(kedge/(dist_|out|gs/|site/|round|pack_gs|pack_proto|pack_v(2\d|3[0-6])/)|base/out/|base/site/|base/spec/|originals/|docs/(LOG|test_runs/|review/|media/|README_)|knowledge/|review/|render/|base/pack/coupons/COUPON_TEST.pdf)")      # the last one: test pieces of the older base, "do not print anything from base/pack"
STORY = "docs/next_version/faster_print/BLACK_PLASTIC"
# made by the launcher team from base/tools/stages.py; the guide copies their sheets. Empty this list when their new sheets are merged.
WAIT = ("base/tools/stages.py", "base/stages/1_fit_test/", "base/stages/2_motor/", "base/print_sets/HOW_TO_BUILD_2_motor_side.pdf", "docs/build/GrappStar_Build_Guide.", "docs/student/2_LATER_motor_side/2_Build_the_motor_side.pdf")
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


@pytest.mark.parametrize("kind", ["md", "py", "html", "pdf"])
def test_no_paper_dries_the_black_plastic_too_cold(kind):
    bad = {f: b for f in papers() if f.endswith("." + kind) and not f.startswith(WAIT) for b in [too_cold(text(f))] if b}
    assert not bad, bad


@pytest.mark.xfail(reason="the launcher team's stage sheets still say 70 C; empty WAIT when their new ones are merged", strict=False)
def test_the_stage_sheets_too():
    bad = {f: b for f in papers() if f.startswith(WAIT) for b in [too_cold(text(f))] if b}
    assert not bad, bad


@pytest.mark.parametrize("f", ["docs/build/src/04_printing.md", "docs/build/fix_it/tree_a.py", "base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf", STORY + ".md"])
def test_the_right_words_are_there(f):
    t = text(f)
    assert re.search(r"110 to 120 ?°? ?C", t) and "glue stick" in t and "itchen oven" in t, f
