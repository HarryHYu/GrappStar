"""The contents pages (README.md) of docs/, docs/build, docs/report, docs/review and the main folders must not rot: every file they name exists, and every new paper in
the folder is named on its page or stands in LEFT_OUT. In a copy with only some folders the files are looked up in git's list, not on the disk."""
import os, re, subprocess
import pytest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FILES = set(subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=off", "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines())
DIRS = {f.rsplit("/", i)[0] for f in FILES for i in range(1, f.count("/") + 1)}
PAGES = ["docs", "docs/build", "docs/report", "docs/review", "docs/classpack", "kedge", "base", "firmware", "jetson", "jetson_smart", "testkit", "site", "systest", "scripts", "render"]
FULL = {"docs": ".md .pdf", "docs/build": ".md .pdf .html", "docs/report": ".md .pdf", "docs/review": ".md"}       # here every paper must be named
LEFT_OUT = {                                                     # paper -> why its page does not name it
    "docs/build/Commands_Cheat_Sheet.pdf": "part of the big guide", "docs/build/Wiring_Cheat_Sheet_Base.pdf": "part of the big guide", "docs/build/Wiring_Cheat_Sheet_Dart.pdf": "part of the big guide",
}


def page(d): return open(os.path.join(ROOT, d, "README.md"), encoding="utf-8").read()


def names(d, text):
    """all files and folders the page names: in links, in `code marks`, or by the bare name in capitals"""
    out = {os.path.normpath(os.path.join(d, l)) for l in re.findall(r"\]\(([^)#\s]+)[^)]*\)", text) if not l.startswith("http")}
    return out, set(re.findall(r"`([\w.]+)`", text)) | set(re.findall(r"\b[A-Z][A-Z_0-9]{4,}\b", text))


def not_named(d, papers, text, left_out):
    linked, words = names(d, text)
    base = lambda f: os.path.splitext(f)[0]
    known = {base(l) for l in linked}                            # the PDF of a named .md counts as named
    return sorted(f for f in papers if f not in left_out and base(f) not in known and os.path.basename(f) not in words and base(os.path.basename(f)) not in words)


def test_the_check_finds_a_forgotten_paper():
    assert not_named("a", ["a/NEW.md", "a/OLD.pdf", "a/B.md"], "see [old](OLD.md) and `B.md`", {}) == ["a/NEW.md"]


@pytest.mark.parametrize("d", PAGES)
def test_every_named_file_exists(d):
    gone = sorted(l for l in names(d, page(d))[0] if l != "." and l not in FILES and l not in DIRS)
    assert not gone, f"{d}/README.md names what is not there: {gone}"


@pytest.mark.parametrize("d", FULL)
def test_every_paper_is_named(d):
    papers = [f for f in FILES if os.path.dirname(f) == d and f.endswith(tuple(FULL[d].split())) and not f.endswith("/README.md")]
    if d == "docs/review": papers += [f for f in FILES if f.startswith(d + "/") and f.count("/") == 3 and f.endswith(".md")]
    miss = not_named(d, papers, page(d), LEFT_OUT)
    assert not miss, f"name them in {d}/README.md, or in LEFT_OUT with a reason: {miss}"


def test_the_list_of_exceptions_is_clean(): assert set(LEFT_OUT) <= FILES
