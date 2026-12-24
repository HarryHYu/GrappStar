"""The dart program's number stands once in the code (KEDGE_FW_NUMBER in kedge_logic.h). Every paper and page that tells somebody
what to expect from the dart must name that number. History ("new in v4.8", change lists, dated reports) is not looked at.

    python3 -m pytest -q docs/build/test_dart_version.py      (PDFs need pdftotext; without it they are skipped)
"""
import glob
import os
import re
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N = r"(\d+\.\d+)"

# the ways a paper says which program the dart has NOW
CLAIMS = [rf"KEDGE v{N} \(v37\) ready", rf"KEDGE dart v{N} \(v37\)", rf"KEDGE dart firmware v{N}", rf"\(firmware v{N}, dart v37\)",
          rf"Dart v37, firmware v{N}", rf"\bfirmware v{N} pin map", rf"Pin map \(firmware v{N},", rf"Pins = firmware v{N}",
          rf"dart firmware v{N} \(`?firmware/dart", rf"firmware `?kedge-dart-v{N}`?, dart v37", rf"Dart keys \(firmware v{N}\)",
          rf"Keys \(fw v{N}\)", rf"dart firmware `kedge-dart-v{N}`", rf'"fw":"kedge-dart-v{N}"', rf"Load dart program {N}",
          rf"[Ii]ts heading says v{N}"]
TEXT = ["firmware/dart/*.md", "docs/build/*.md", "docs/build/src/*.md", "docs/build/make_*.py", "docs/build/electronics/*.dot",
        "docs/build/fix_it/*.py", "docs/build/fix_it/*.html", "docs/build/fix_it/SOURCES.md", "jetson/README.md", "jetson/REPORT.md",
        "jetson/docs/*.md", "jetson/grappstar/*.py", "jetson/grappstar/comms/*.py"]
HISTORY = {"firmware/dart/REPORT.md"}                       # a dated report about one version
PDFS = ["docs/build/ELECTRONICS_BENCH.pdf", "docs/build/ELECTRONICS_BUILD.pdf", "docs/build/GrappStar_Build_Guide.pdf",
        "docs/build/Wiring_Cheat_Sheet_Dart.pdf"]
MUST_SAY = ["firmware/dart/README.md", "firmware/dart/BENCH_TEST.md", "firmware/dart/WIRING.md", "firmware/dart/FAILURE_MODES.md",
            "firmware/dart/API.md", "docs/build/ELECTRONICS_BUILD.md", "docs/build/make_electronics_bench.py"] + PDFS


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def number():
    return re.search(rf'#define KEDGE_FW_NUMBER "{N}"', read("firmware/dart/kedge_dart/kedge_logic.h")).group(1)


def claims(text):
    return [m.group(1) for p in CLAIMS for m in re.finditer(p, text)]


def files():
    found = {os.path.relpath(f, ROOT).replace(os.sep, "/") for g in TEXT for f in glob.glob(os.path.join(ROOT, g))}
    return sorted(found - HISTORY)


def test_the_code_has_the_number_once():
    ino, logic = read("firmware/dart/kedge_dart/kedge_dart.ino"), read("firmware/dart/kedge_dart/kedge_logic.h")
    assert 'FW_VERSION = "kedge-dart-v" KEDGE_FW_NUMBER;' in logic
    assert not re.search(rf"KEDGE (dart |firmware )?v{N}", ino), "the program's own words must use KEDGE_FW_NUMBER"
    assert ino.count("KEDGE_FW_NUMBER") >= 2                     # the start line and the page's heading
    assert re.search(rf'DART_FW = \([^)]*"kedge-dart-v{number()}"\)', read("jetson/grappstar/comms/base.py"))
    assert f'"fw": "kedge-dart-v{number()}-mock"' in read("jetson/grappstar/comms/mock_dart.py")


def test_every_paper_names_the_programs_number():
    want = number()
    wrong = [f"{f}: says {v}" for f in files() for v in claims(read(f)) if v != want]
    assert not wrong, f"the dart program is {want}. " + "; ".join(wrong)
    silent = [f for f in MUST_SAY if not f.endswith(".pdf") and not claims(read(f))]
    assert not silent, f"these no longer say which program (or say it in words this test does not know): {silent}"


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="pdftotext not installed")
def test_the_finished_pdfs_too():
    want = number()
    for f in PDFS:
        text = subprocess.run(["pdftotext", os.path.join(ROOT, f), "-"], capture_output=True, text=True, check=True).stdout
        got = claims(" ".join(text.split()))
        assert got and set(got) == {want}, f"{f}: says {sorted(set(got))}, the program is {want}. Make the PDF again"


def test_the_first_pull_card_uses_the_words_on_the_darts_page():
    words = "ARMS DOWN, NOT PULLED YET"
    assert words in read("firmware/dart/kedge_dart/kedge_dart.ino") and words in read("kedge/round11/first_pull/make_card.py")


def test_it_would_go_red():
    assert claims("Good: `KEDGE v4.6 (v37) ready.`") == ["4.6"] and claims("new in v4.6") == []
