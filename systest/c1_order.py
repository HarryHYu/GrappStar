#!/usr/bin/env python3
"""Print the C1 command order the Jetson sent in each recorded run and whether it matches the one sequence.
  python3 systest/c1_order.py [systest/runs]"""
import glob
import json
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness  # noqa: E402

root = sys.argv[1] if len(sys.argv) > 1 else harness.RUNS
for d in sorted(glob.glob(os.path.join(root, "*", "jetson", "*", ""))):
    name = d.split(os.sep)[-4]
    sc = harness.SCENARIOS.get(name, harness.SCENARIOS["nominal"])   # c_c1_sequence reads the scenario's options
    summ = {}
    try:
        with open(os.path.join(d, "..", "..", "summary.json")) as f:
            summ = json.load(f)
    except (OSError, ValueError):
        pass
    r = types.SimpleNamespace(app=types.SimpleNamespace(run_dir=d), sc=sc, solution=summ.get("solution") or {})
    ok, seq = harness.c_c1_sequence(r, {})
    print(f"{'OK  ' if ok else 'DIFF'} {name:24s} {seq}")
