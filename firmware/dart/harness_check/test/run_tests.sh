#!/bin/sh
# The wire check on a pretended dart. "run_tests.sh break" also breaks its rules on purpose, one by one: each must be noticed.
set -e
cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -r "$T"' EXIT
python3 ../make_wires.py --check
g++ -std=c++17 -O2 -Wall -Wextra -o "$T/t" test_check.cpp; "$T/t"
[ "$1" = break ] || exit 0
python3 - "$T" <<'PY'
import concurrent.futures as cf, os, shutil, subprocess, sys
T = sys.argv[1]; src = open("../harness_check/check_logic.h").read()
B = {"orders without the sensor's answer": ("if (valid && !stopped && ina) orders();", "if (valid) orders();"), "battery not noticed": ("if (rail >= 3000) supply();", "if (false) supply();"),
     "no question without the trickle": ("rail < 1000 && !meterSaid", "false"), "pins left pulled": ("bus(); if (ina && !stopped", "io.pull(P_D0, 1); bus(); if (ina && !stopped"),
     "touching orders": ("io.mv(q) > 800) touch", "io.mv(q) > 9000) touch"), "touching bus": ("onBus[p][k] = up[p] > 1500 && io.mv(p) < 900", "onBus[p][k] = false"),
     "floating ground": ("else if (open && dn[p] > 100)", "else if (false)"), "swapped bus": ("if (!ina) inaX = io.answers(true, 0x40);", ""), "tilt sensor without 3V3": ("if (half[0] && half[1])", "if (false)"),
     "order on 3V3": ("if (dn[p] > 2900)", "if (false)"), "order on VIN": ("else if (dn[p] > 300) put", "else if (false) put"), "D10 not alone": ("bool d10 = io.mv(P_D10) < ref - 300;", "bool d10 = false;"),
     "bus wires together": ("both = io.mv(P_SCL) < 900;", "both = false;"), "last idle forgotten": ("    idle();\n    if (!valid) return;", "    io.pull(P_D9, -1);\n    if (!valid) return;")}
def one(k):
    a, b = B[k]; assert src.count(a) == 1, (k, src.count(a)); d = f"{T}/{abs(hash(k))}"; os.makedirs(d + "/test"); os.makedirs(d + "/harness_check")
    for f in ("test/test_check.cpp", "test/pretend.h", "harness_check/wires.h"): shutil.copy("../" + f, f"{d}/{f}")
    open(d + "/harness_check/check_logic.h", "w").write(src.replace(a, b))
    subprocess.run(["g++", "-std=c++17", "-O2", "-w", "-o", d + "/t", d + "/test/test_check.cpp"], check=True)
    return k, subprocess.run([d + "/t", "quick"], capture_output=True, timeout=100).returncode != 0
with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(one, B))
for k, ok in res: print(("noticed      " if ok else "NOT NOTICED  ") + k)
sys.exit(not all(ok for _, ok in res))
PY
