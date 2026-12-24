#!/bin/sh
# The rules of the screw motor on a pretended motor. "./run_tests.sh break" also breaks single rules on purpose: every one must be noticed.
set -e
cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -r "$T"' EXIT
g++ -std=c++17 -O2 -Wall -Wextra -o "$T/t" test_logic.cpp
"$T/t"
g++ -std=c++17 -O2 -Wall -Wextra -o "$T/pretend" pretend.cpp
python3 test_panel.py "$T/pretend"
python3 check_wires.py
[ "$1" = break ] || exit 0
mkdir -p "$T/x/test" "$T/x/set_before"; cp test_logic.cpp motor.h "$T/x/test/"
python3 - "$T" <<'PY'
import subprocess, sys, concurrent.futures as cf, os, shutil
T = sys.argv[1]; src = open("../set_before/set_logic.h").read()
B = {"silence": ("if (now - lastHold > fix.silentMs) {", "if (false) {"), "limit": ("if (o && now - overSince >= fix.limitMs)", "if (false)"),
     "no current": ("if (u && now - underSince >= fix.limitMs)", "if (false)"), "no count": ("if (step != WHEEL && !(step == TABLE && !counter) && now - lastCount >= fix.noCountMs)", "if (false)"),
     "longest time": ("if (run >= (move == M_WIND ? fix.windMaxMs : fix.maxMs))", "if (false)"), "same press goes on": ("if (s != S_BUTTON) needRelease = true;", ""),
     "bad reading": ("if (bad) { halt(S_BAD); return; }", ""),
     "lift without letgo": ('step == LIFT ? nullptr : "say letgo first"', "nullptr"), "depth": ('if (half * 0.5f < set.minTurns && strcmp(w, "letgo anyway"))', "if (false)"),
     "wheel: its own limit": ("step == WHEEL ? set.wheelA : set.limitA", "set.limitA"), "wheel: slow start": ("step == WHEEL ? fix.wheelRampMs : fix.rampMs", "fix.rampMs"),
     "wheel: no contact needed": ("step != WHEEL && !(", "!("), "no counter, high limit": ("set.limitA * set.shuntOhm > 0.155f", "false"), "no counter, limit raised later": ("if (step == TABLE && !counter) step = OFF;", ""), "another button": ("if (move != M_NONE && m != move)", "if (false)"), "shaking contact": ("now - lastCount >= fix.countGapMs", "true"),
     "mean, not top": ("return a[7];", "{ float q = 0; for (float x : v) q += x; return q / 64; }"), "stuck is up": ("why == S_TURNS || half <= 2", "true"),
     "turns": ("half * 0.5f >= set.turns", "false"), "limit setting": ("if (v < e.lo || v > e.hi)", "if (false)")}
def one(k):
    a, b = B[k]; assert src.count(a) == 1, k
    d = f"{T}/{abs(hash(k))}"; os.makedirs(d + "/test"); os.makedirs(d + "/set_before")
    for f in ("test_logic.cpp", "motor.h"): shutil.copy(f, d + "/test")
    open(d + "/set_before/set_logic.h", "w").write(src.replace(a, b))
    subprocess.run(["g++", "-std=c++17", "-O1", "-w", "-o", d + "/t", d + "/test/test_logic.cpp"], check=True)
    try: return k, subprocess.run([d + "/t", "800"], capture_output=True, timeout=60).returncode != 0
    except subprocess.TimeoutExpired: return k, True
with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(one, B))
for k, ok in res: print(("noticed      " if ok else "NOT NOTICED  ") + k)
sys.exit(not all(ok for _, ok in res))
PY
