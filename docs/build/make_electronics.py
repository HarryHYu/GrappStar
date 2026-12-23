#!/usr/bin/env python3
"""Render the electronics wiring diagrams and the PDF of docs/build/ELECTRONICS_BUILD.md.

Run from the repo folder:  kedge/.venv/bin/python docs/build/make_electronics.py  (or any python3 with reportlab and Pillow)
Needs: graphviz `dot`, reportlab, Pillow, Liberation Sans (Linux) or Arial (macOS).
Outputs: docs/build/electronics/{dart_v37,base_d51,rover}.png / .svg and docs/build/ELECTRONICS_BUILD.pdf.
The PDF uses the build guide's renderer (make_guide.build_pdf): plain black Arial-metric text, no names, no em dashes.
"""
import csv
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
EL = os.path.join(HERE, "electronics")
MD = os.path.join(HERE, "ELECTRONICS_BUILD.md")
PDF = os.path.join(HERE, "ELECTRONICS_BUILD.pdf")
CUTS = os.path.join(ROOT, "kedge", "pack_v38", "wire_cut_list.csv")      # the only wire list: every guide takes its lengths from here (test_wire_lists.py)
DIAGRAMS = ("dart_v37", "base_d51", "rover")

sys.path.insert(0, HERE)
import make_guide  # noqa: E402  (same folder: build_pdf and clean)


def render():
    for name in DIAGRAMS:
        src = os.path.join(EL, name + ".dot")
        subprocess.run(["dot", "-Tpng", "-Gdpi=110", src, "-o", os.path.join(EL, name + ".png")], check=True)
        subprocess.run(["dot", "-Tsvg", src, "-o", os.path.join(EL, name + ".svg")], check=True)
        print("rendered", os.path.relpath(src, ROOT))


def fill_dart_tables():
    """4.4 wiring table and 1.3 totals, straight from the dart's cut list, between their markers in the Markdown."""
    rows = list(csv.DictReader(open(CUTS, encoding="utf-8")))
    clean = lambda t: re.sub(r"\s+", " ", t.replace("|", "/")).strip()
    tab = ["| # | From | To | Colour | Gauge | Cut mm | Note |", "|---|---|---|---|---|---|---|"]
    tot = {}
    for r in rows:
        tab.append("| %s | %s | %s | %s | %s | %s | %s |" % (r["#"], clean(r["from"]), clean(r["to"]), r["colour"], r["gauge"], r["cut length mm"], clean(r["note"])))
        g = tot.setdefault(r["gauge"], {})
        g[r["colour"]] = g.get(r["colour"], 0) + int(r["cut length mm"])
    totals = ["| Gauge | Colour and total mm |", "|---|---|"]
    totals += ["| %s | %s |" % (g, ", ".join("%s %d" % c for c in sorted(tot[g].items()))) for g in sorted(tot)]
    md = open(MD, encoding="utf-8").read()
    for name, body in (("DART_WIRES", tab), ("DART_TOTALS", totals)):
        a, b = "<!-- %s_BEGIN -->" % name, "<!-- %s_END -->" % name
        assert md.count(a) == 1 and md.count(b) == 1, name
        md = md[:md.index(a) + len(a)] + "\n" + "\n".join(body) + "\n" + md[md.index(b):]
    open(MD, "w", encoding="utf-8").write(md)
    print("tables: %d wires from %s" % (len(rows), os.path.relpath(CUTS, ROOT)))


def fill_plug_handle():
    """The one place for the printed handle of the ON plug: its sentence is PLUG_HANDLE in kedge/round37.py (empty: nothing is printed)."""
    sys.path.insert(0, os.path.join(ROOT, "kedge"))
    import round37
    md = open(MD, encoding="utf-8").read()
    a, b = "<!-- ON_PLUG_HANDLE_BEGIN -->\n", "<!-- ON_PLUG_HANDLE_END -->"
    assert md.count(a) == 1 and md.count(b) == 1
    say = "- %s\n" % round37.PLUG_HANDLE if round37.PLUG_HANDLE else ""
    open(MD, "w", encoding="utf-8").write(md[:md.index(a) + len(a)] + say + md[md.index(b):])


def lint(md):
    ok = True
    for n, line in enumerate(md.splitlines(), 1):
        if "—" in line or "–" in line:
            print(f"ERROR: dash character on line {n}")
            ok = False
        if re.search(r"\bHarry\b", line):
            print(f"ERROR: a name on line {n}")
            ok = False
    return ok


def main():
    render()
    fill_dart_tables()
    fill_plug_handle()
    md = open(MD, encoding="utf-8").read()
    ok = lint(md)
    md = make_guide.clean(re.sub(r"<!-- (?:DART|ON_PLUG)_\w+ -->\n", "", md))
    # images: Markdown paths are relative to docs/build (so they show on GitHub); build_pdf wants repo paths
    md = re.sub(r"!\[([^\]]*)\]\((?!http)([^)]+)\)",
                lambda m: f"![{m.group(1)}]({os.path.relpath(os.path.join(HERE, m.group(2)), ROOT)})", md)
    lines = md.splitlines()
    for i, line in enumerate(lines):          # contents list right after the intro (before section 1)
        if line.startswith("## 1."):
            lines[i:i] = ["## Contents", "", "@@toc", "", "@@pagebreak", ""]
            break
    out = make_guide.build_pdf("\n".join(lines) + "\n", out=PDF, doc_title="GrappStar electronics build")
    for f in os.listdir(HERE):                # rotated copies of the wide diagrams made by build_pdf
        if f.startswith(".rot_"):
            os.remove(os.path.join(HERE, f))
    print("wrote", os.path.relpath(out, ROOT))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
