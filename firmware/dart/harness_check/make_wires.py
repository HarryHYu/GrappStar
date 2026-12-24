#!/usr/bin/env python3
"""wires.h from the newest wire list. python3 make_wires.py [--check]"""
import csv, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = "kedge/pack_v39/wire_cut_list.csv"
short = lambda t: re.sub(r"\s+", " ", re.sub(r"\(.*?\)|/.*| SWAPPED|,.*", "", t)).strip()
rows = list(csv.DictReader(open(os.path.join(H, "../../..", SRC), encoding="utf-8")))
out = f"// Made by make_wires.py from {SRC}. Do not edit.\n#pragma once\nstruct Wire48 {{ int n; const char *colour, *from, *to; }};\nstatic const Wire48 WIRES[48] = {{\n"
out += "".join('  {%s, "%s", "%s", "%s"},\n' % (r["#"], r["colour"], short(r["from"]), short(r["to"])) for r in rows) + "};\n"
f = os.path.join(H, "harness_check", "wires.h")
assert [int(r["#"]) for r in rows] == list(range(1, 49))
if "--check" in sys.argv:
    sys.exit(0 if open(f).read() == out else "wires.h is older than the wire list: python3 make_wires.py")
open(f, "w").write(out)
