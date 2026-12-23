#!/usr/bin/env python3
"""Render the electronics wiring diagrams and the PDF of docs/build/ELECTRONICS_BUILD.md.

Run from the repo folder:  kedge/.venv/bin/python docs/build/make_electronics.py  (or any python3 with reportlab and Pillow)
Needs: graphviz `dot`, reportlab, Pillow, Liberation Sans (Linux) or Arial (macOS).
Outputs: docs/build/electronics/{dart_v37,base_d51,rover}.png / .svg, their parts .._a.png to .._e.png, and docs/build/ELECTRONICS_BUILD.pdf.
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

# The whole diagram is too wide for A4, so the book prints it in parts, cut from the same .dot: {part: (title, wires)}. Every wire is in exactly one part.
SEEN = {"#d0312d": "red", "#222222": "black", "#aaaaaa": "white", "#e58a1f": "orange", "#d4b106": "yellow", "#e07070": "red/white", "#1f5fd0": "blue",
        "#1e9e48": "green", "#8a3fd1": "purple", "#888888": "grey", "#d0312d:#222222": "red + black"}
PARTS = {
    "dart_v37": {
        "a": ("Part A: cells, battery board and the two white sockets", [1, 2, 3, 4, 5, 6, 7]),
        "b": ("Part B: motor supply and grounds", [8, 9, 10, 11, 12, 13, 14]),
        "c": ("Part C: 5 volts and video", [15, 16, 17, 18, 19, 20, 21, 22, 47, 48, "click on"]),
        "d": ("Part D: 3.3 volts and the two sensors", list(range(23, 33))),
        "e": ("Part E: orders to the motor drivers, and the motors", list(range(33, 47)))},
    "base_d51": {
        "a": ("Part A: battery and motor, thick wires", ["P1", "P2 +", "P2 -", "P7, P8", "P2 14 AWG", "P3 14 AWG"]),
        "b": ("Part B: motor driver to computer board, six jumper wires", ["L1-1", "L1-2", "L1-3", "L1-4", "L1-5 3V3", "L1-6 GND"]),
        "c": ("Part C: the hole board", ["L1-7", "", "L1-8", "L6-1", "L6-2", "L1-9 GND"]),
        "d": ("Part D: the three levers and the USB cable", ["L4-1", "L4-2", "L4-3", "GND side", "S1 USB"])},
    "rover": {
        "a": ("Part A: power", ["P1 14 AWG", "P2", "lead #1", "P7 18 AWG", "P7", "P8 22 AWG", "P8"]),
        "b": ("Part B: cables", ["S3 yellow RCA", "S2 USB", "S1 USB data", "S4 USB"]),
        "c": ("Part C: radio and WiFi", ["5.8 GHz video", "WiFi", "option A", "option B", "option C"])}}

sys.path.insert(0, HERE)
import make_guide  # noqa: E402  (same folder: build_pdf and clean)


def render():
    for name in DIAGRAMS:
        src = os.path.join(EL, name + ".dot")
        subprocess.run(["dot", "-Tpng", "-Gdpi=110", src, "-o", os.path.join(EL, name + ".png")], check=True)
        subprocess.run(["dot", "-Tsvg", src, "-o", os.path.join(EL, name + ".svg")], check=True)
        parts(name)
        print("rendered", os.path.relpath(src, ROOT))


def parts(name):
    """Cuts one .dot into the pieces of PARTS: only the boxes that a piece's wires touch, and the wire's colour as a word beside its number."""
    text = open(os.path.join(EL, name + ".dot"), encoding="utf-8").read()
    boxes = {m.group(1): m.group(0) for m in re.finditer(r"^  (\w+) \[label=<<table.*?</table>>\];", text, re.S | re.M)}
    wires = []
    for m in re.finditer(r"^  (\w+)(:[\w:]+)? +-- (\w+)(:[\w:]+)? *\[(.*)\];", text, re.M):
        lab = re.search(r'label="([^"]*)"', m.group(5))
        lab = lab.group(1) if lab else ("GND side" if name == "base_d51" else "")
        wires.append((m, int(lab) if lab.isdigit() else lab))
    left = [w for _, w in wires]
    for key, (title, want) in PARTS[name].items():
        mine = [(m, w) for m, w in wires if w in want]
        assert {w for _, w in mine} == set(want), (name, key, set(want) - {w for _, w in mine})
        left = [w for w in left if w not in want]
        used = {n for m, _ in mine for n in (m.group(1), m.group(3))}
        out = ["graph part {", '  graph [rankdir=%s, splines=true, nodesep=%s, ranksep=%s, bgcolor="white", pad=0.1];' % (("TB", 0.6, 0.55) if (name, key) in DOWN else ("LR", 0.22, 0.6)),
               '  node  [shape=plaintext, fontname="Liberation Sans", fontsize=14, fontcolor="black"];',
               '  edge  [fontname="Liberation Sans Bold", fontsize=14, fontcolor="black", penwidth=3.2];']
        out += [boxes[n] for n in boxes if n in used]
        for r in re.findall(r"\{rank=same;([^}]*)\}", text):
            keep = [n for n in re.findall(r"\w+", r) if n in used]
            if len(keep) > 1 and (name, key) not in FREE:
                out.append("  {rank=same; %s;}" % "; ".join(keep))
        for m, w in mine:
            col = SEEN.get(re.search(r'color="([^"]*)"', m.group(5)).group(1), "")
            col = "pink" if str(w).startswith("L6") else col
            lab = ("%s %s" % (w, col)).strip() if w != "" else ""
            if "dashed" in m.group(5) or "dotted" in m.group(5) or "USB" in str(w) or "RCA" in str(w):
                lab = str(w)
            a = re.sub(r' *,? *label="[^"]*"', "", m.group(5))
            ends = ["%s%s" % (m.group(1), m.group(2) or ""), "%s%s" % (m.group(3), m.group(4) or "")]
            if (name, key) in TURN:
                ends.reverse()
            out.append('  %s -- %s [%s, label=" %s "];' % (*ends, a, lab))
        dst = os.path.join(EL, "%s_%s.png" % (name, key))
        subprocess.run(["dot", "-Tpng", "-Gdpi=150", "-o", dst], input="\n".join(out + ["}"]), text=True, check=True)
    assert not left, (name, "wires in no part", left)


FREE = {("base_d51", "a"), ("rover", "a"), ("rover", "b"), ("rover", "c")}          # parts whose boxes are not held in the columns of the whole diagram
TURN = {("base_d51", "b")}                                 # the box named second in the .dot stands on the left
DOWN = {("base_d51", "a"), ("rover", "a")}           # long chains: drawn from top to bottom, else the letters get too small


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
