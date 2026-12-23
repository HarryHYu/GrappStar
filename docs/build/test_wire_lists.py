"""One wire list for the dart, kedge/pack_v38/wire_cut_list.csv: every paper and page the student cuts wire from shows its lengths.
Run: python3 docs/build/test_wire_lists.py   (or pytest; needs pdftotext for the PDFs, without it they are left out). A paper is behind? Run
kedge/.venv/bin/python docs/build/make_electronics.py, then docs/build/make_guide.py, then kedge/wireguide37.py and kedge/runsheet37.py out38 pack_v38."""
import csv
import json
import os
import re
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PK = os.path.join(ROOT, "kedge", "pack_v38")


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def cuts(pack):
    return {int(r["#"]): r for r in csv.DictReader(open(os.path.join(ROOT, "kedge", pack, "wire_cut_list.csv"), encoding="utf-8"))}


LIST = cuts("pack_v38")
MM = {n: int(r["cut length mm"]) for n, r in LIST.items()}


def rows(md):
    """{wire: (colour, gauge, mm)} of a Markdown wire table"""
    out = {}
    for line in md.split("\n"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) >= 6 and c[0].isdigit() and re.fullmatch(r"\d\d AWG", c[4]) and c[5].isdigit():
            assert int(c[0]) not in out, "wire %s stands twice" % c[0]
            out[int(c[0])] = (c[3], c[4], int(c[5]))
    return out


def test_the_tables_of_the_guides():
    want = {n: (r["colour"], r["gauge"], MM[n]) for n, r in LIST.items()}
    assert len(want) == 48
    for f in ("ELECTRONICS_BUILD.md", "GrappStar_Build_Guide.md"):
        got = rows(read("docs", "build", f))
        assert got == want, (f, {n: (got.get(n), want.get(n)) for n in set(got) | set(want) if got.get(n) != want.get(n)})


def test_the_totals():
    t = read("docs", "build", "ELECTRONICS_BUILD.md")
    t = t[t.index("### 1.3"):t.index("\n## 2")]
    want = {}
    for n, r in LIST.items():
        want[(r["gauge"], r["colour"])] = want.get((r["gauge"], r["colour"]), 0) + MM[n]
    got = {(g, c): int(mm) for g, line in re.findall(r"^\| (\d\d AWG) \| (.*) \|$", t, re.M) for c, mm in re.findall(r"([a-z/]+) (\d+)", line)}
    assert got == want


def test_the_solder_page():
    d = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', read("kedge", "pack_v38", "wire_guide.html"), re.S).group(1))
    got = {}
    for p in d["pages"]:
        if p["kind"] == "wire":
            assert got.setdefault(p["n"], p["len"]) == p["len"]
    assert got == MM


def pdf(*p):
    return re.sub(r"[ \t]+", " ", subprocess.run(["pdftotext", "-layout", os.path.join(ROOT, *p), "-"], check=True, capture_output=True, text=True).stdout)


def test_the_printed_sheets():
    if not shutil.which("pdftotext"):
        return print("no pdftotext: PDFs not looked at")
    t = pdf("kedge", "pack_v38", "KEDGE_round10_wire_cutting_sheet.pdf")
    assert {int(n): int(mm) for n, mm in re.findall(r"^ ?(\d+) [a-z/]+ (\d+) mm", t, re.M)} == MM
    colours = "|".join(sorted({re.escape(r["colour"]) for r in LIST.values()}, key=len, reverse=True))
    for f, start, end in ((("kedge", "pack_v38", "KEDGE_round10_run_sheet.pdf"), "7. Wire cut list", None), (("docs", "build", "ELECTRONICS_BUILD.pdf"), "4.4 Wiring table", "4.5 Wiring diagram")):
        t = pdf(*f)
        t = t[t.index(start):t.index(end) if end else None]
        got = {int(n): int(mm) for n, mm in re.findall(r"^ ?(\d+) .*? (?:%s) \d\d (?:AWG )?(\d+)\b" % colours, t, re.M)}
        assert got == MM, (f[-1], {n: (got.get(n), MM.get(n)) for n in set(got) | set(MM) if got.get(n) != MM.get(n)})


def test_no_paper_names_the_old_list():
    for f in ("docs/build/ELECTRONICS_BUILD.md", "docs/build/SYSTEM_ELECTRICAL.md", "docs/build/START_HERE.md", "docs/build/GrappStar_Build_Guide.md", "docs/build/make_electronics.py",
              "docs/build/make_guide.py", "docs/build/electronics/dart_v37.dot", "firmware/dart/WIRING.md", "firmware/dart/BENCH_TEST.md"):
        assert "pack_v37/wire_cut_list" not in read(f) and "KEDGE_v37_run_sheet" not in read(f), f


def test_cut_these_again():
    """whoever cut from the older list is told which wires got longer"""
    old = {n: int(r["cut length mm"]) for n, r in cuts("pack_v37").items()}
    again = [n for n in MM if MM[n] > old[n]]
    words = ", ".join(map(str, again[:-1])) + " and %d" % again[-1]
    assert "Cut %s again" % words in read("docs", "build", "ELECTRONICS_BUILD.md"), words
    if shutil.which("pdftotext"):
        assert "Cut %s again" % words in re.sub(r"\s+", " ", pdf("kedge", "pack_v38", "KEDGE_round10_run_sheet.pdf"))


if __name__ == "__main__":
    for k, f in sorted(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
