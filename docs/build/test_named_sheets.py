"""Every sheet that a paper of the student names must lie in one of his zips or in docs/student.   python3 -m pytest -q docs/build/test_named_sheets.py

It reads every PDF the student holds and looks up each name of a paper of this project, with or without .pdf, also "sheet Test cart" and T0 to T9. A sheet that he holds under another name
counts as held. Fails? Three ways out: put the sheet into SHEETS of faster_print/print_these_next.py (needed on a test day), take the name out of the paper, or write it into NOT_IN_HAND with the reason."""
import functools
import io
import os
import re
import subprocess
import sys
import zipfile

import pypdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import make_student_set as MS  # noqa: E402

# THE LIST: papers that are named and that he does not hold. None of them is needed on a test day.
PROJECT = "a later evening at the table with the computer beside it, the paper names its folder in the project"
BLACK = "only with the black dart: its papers come with its print files"
NOT_IN_HAND = {
    "BENCH_TEST": PROJECT, "CALIBRATION": PROJECT, "ELECTRONICS_BUILD": PROJECT, "WIRING": PROJECT, "README": PROJECT, "PRESS_TEST": PROJECT, "2_motor": PROJECT,
    "HOW_TO_OPEN_AND_PRINT": "lies beside the launcher's print files, base/print_sets/ready",
    "BLACK_CARD": "for the evening when the black roll is dried, the paper names its folder",
    "KEDGE_v37_build_in_pictures": "only more about a step of the dart evening, the paper names its folder",
    "KEDGE_round11_build_in_pictures": BLACK, "KEDGE_round11_what_is_in_each_file": BLACK, "HARNESS_CHECK": BLACK, "FIRST_TEN_SECONDS": BLACK, "T3_righting": BLACK,
    "ENTER_PULLS": "the phone page Garden pull test, its link is in the calendar page",
    "TEST_SHEET": "a later test, the short point of the small red screw; its first hour is the sheet Small_screw, which he holds",
    "WHICH_WAY": "why the scoop is tested, nothing to do in it", "START_HERE": "named only as a paper that was corrected",
}
# "page N of ..." where that page is left out of the student's copy: where he finds it
PAGE_ELSEWHERE = {("SAND_DAY", 1): "thin folder, page 12", ("SAND_DAY", 3): "thin folder, page 11"}
NAME = re.compile(r"(?:[\w.-]+/)*([A-Za-z0-9]\w*)\.(?:pdf|html|md)\b|\b([A-Z][A-Z0-9]*(?:_\w+)+)\b|\b[Ss]heet ([A-Z]\w+(?: [a-z]+){0,4})|\b(T\d)\b")
stem = lambda f: os.path.splitext(os.path.basename(f))[0]
flat = lambda t: re.sub(r"\W+", "", t)


def read(q):
    """the pages' words; a name broken at the end of a line is put together again"""
    return [re.sub(r"\s+", " ", re.sub(r"(?<=\w)([/_])[ \t]*\n[ \t]*(?=\w)", r"\1", p.extract_text().replace("\u00a0", " "))) for p in pypdf.PdfReader(q).pages]


@functools.lru_cache(None)
def hand():
    """{place: pages} of every PDF that the student holds"""
    o = {}
    for z in ("First_week", "Print_these_next", "Later"):
        with zipfile.ZipFile(os.path.join(ROOT, "docs/next_version/faster_print", z + ".zip")) as q:
            o.update({z + "/" + n.split("/", 1)[1]: read(io.BytesIO(q.read(n))) for n in q.namelist() if n.endswith(".pdf")})
    for d, _, fs in os.walk(os.path.join(ROOT, "docs/student")):
        o.update({os.path.relpath(os.path.join(d, f), ROOT): read(os.path.join(d, f)) for f in fs if f.endswith(".pdf")})
    return o


@functools.lru_cache(None)
def papers():
    """{name: files} of every paper of the project"""
    o = {}
    for f in subprocess.run(["git", "-C", ROOT, "ls-files", "--cached", "--others", "--exclude-standard", "*.pdf", "*.md", "*.html"], capture_output=True, text=True, check=True).stdout.splitlines():
        o.setdefault(stem(f), []).append(f)
    return o


def held():
    """names under which he holds a sheet: the one on the file, and the one it has in the project"""
    own = {re.sub(r"^\d+[a-c]?_", "", stem(h)) for h in hand()} | {stem(h) for h in hand()}
    return own | {stem(f[1]) for s in MS.SETS for _, f in MS.names(s)} | {stem(q) for q in MS.in_zip()}


def named(t):
    """[(name of a paper, page or None)] in a text. A short name (BOOK_1, T0) finds the paper that begins with it"""
    o = []
    for m in NAME.finditer(t):
        n = next(q for q in m.groups() if q)
        if m[3]:          # "sheet Ten drops calls it ...": the longest beginning that is a sheet
            w = n.split(" "); n = next((k for i in range(len(w), 0, -1) if (k := "_".join(w[:i])) in papers() or k in held()), None)
        elif n not in papers():
            q = [k for k in papers() if k.startswith(n + "_") and (not m[4] or any(f.startswith("testkit/") for f in papers()[k]))]
            n = next((k for k in q if k in held()), q[0] if q else n if m[1] else None)
        if n:
            p = re.match(r"(?: \([^)]*\))?,? page (\d+)", t[m.end():]) or re.search(r"page (\d+) of (?:the )?$", t[:m.start()])
            o.append((n, int(p[1]) if p else None))
    return o


def missing(texts):
    """{name: places} of the papers that are named and not held, {(name, page): places} of pages that were left out"""
    have, a, b = held(), {}, {}
    every = flat(" ".join(t for pp in hand().values() for t in pp))
    src = {stem(f[1]): f[1] for s in MS.SETS for _, f in MS.names(s) if len(f) > 2 and f[2]}          # sheets with pages left out
    for h, pp in texts.items():
        for t in pp:
            for n, p in named(t):
                if n not in have:
                    a.setdefault(n, set()).add(h)
                elif p and n in src:
                    q = read(os.path.join(ROOT, src[n]))
                    if p > len(q) or flat(q[p - 1])[:150] not in every:
                        b.setdefault((n, p), set()).add(h)
    return a, b


def test_every_named_sheet_is_in_the_students_hand():
    a, b = missing(hand())
    assert not {n: sorted(h) for n, h in a.items() if n not in NOT_IN_HAND}, "in no zip and not in docs/student"
    assert not {n: sorted(h) for n, h in b.items() if n not in PAGE_ELSEWHERE}, "this page is left out of the student's copy"
    assert set(NOT_IN_HAND) == set(a) and set(PAGE_ELSEWHERE) == set(b), ("named or missing no more, take it out", set(NOT_IN_HAND) - set(a), set(PAGE_ELSEWHERE) - set(b))


def test_it_finds_a_sheet_that_is_missing():
    t = "Evening: SAND_EVENING.pdf. More: PREDICTIONS.pdf, sheet WHICH_WAY, T5, sheet Test cart. PULL_FORM, page 2, and page 3 of SAND_DAY.pdf"
    a, b = missing({"x": [t]})
    assert "PREDICTIONS" in a and "WHICH_WAY" in a and any(n.startswith("T5_") for n in a) and not {"SAND_EVENING", "Test_cart"} & set(a) and ("SAND_DAY", 3) in b


def test_no_sheet_lies_twice_in_the_two_big_zips():
    p = [flat(" ".join(t)) for h, t in hand().items() if h.startswith(("Print_these_next/", "Later/"))]
    assert len(p) == len(set(p))
