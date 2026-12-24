"""The front branch on GitHub is an old one: every line that fetches the project must name dart-v1."""
import pathlib
import re
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
OLD = ("kedge/", "review/", "knowledge/", "originals/", "docs/review/", "docs/build/REPORT.md", "docs/build/test_fetch_names_branch.py")
CMD = re.compile(r"(?:git\s+(?:-\S+\s+)*(?:clone\b|pull\b)|(?:curl|wget)\s[^\n]*GrappStar/\\*\n?)[^\n]*")


def files(*pat):
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", *pat], capture_output=True, text=True, check=True).stdout.split("\n")
    return [f for f in out if f and not f.startswith(OLD) and (ROOT / f).is_file()]


def test_every_command_names_the_branch():
    bad = []; seen = 0
    for f in files("*.md", "*.html", "*.py", "*.txt"):
        for m in CMD.findall((ROOT / f).read_text(encoding="utf-8", errors="replace")):
            seen += 1
            if "dart-v1" not in m: bad.append((f, m[:90]))
    assert seen >= 6 and not bad, bad


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="no pdftotext")
def test_the_printed_guides_too():
    for f in ("docs/build/ELECTRONICS_BENCH.pdf", "docs/build/GrappStar_Build_Guide.pdf", "jetson/docs/GrappStar_Jetson_Guide.pdf"):
        t = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-raw", str(ROOT / f), "-"], capture_output=True, text=True).stdout)
        hits = [t[m.start():m.start() + 160] for m in re.finditer(r"git (clone|pull)\b|(curl|wget) -\S+ (-O- )?https://raw", t)]
        assert hits and all("dart-v1" in h for h in hits), (f, hits)
