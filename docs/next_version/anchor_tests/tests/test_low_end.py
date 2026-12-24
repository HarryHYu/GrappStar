"""The table of LOW_END.md must say what low_end.txt says."""
import os, re
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
T = open(os.path.join(H, "low_end.txt"), encoding="utf-8").read(); M = open(os.path.join(H, "LOW_END.md"), encoding="utf-8").read()
def row(sum_, who): return [int(x) for x in re.search(rf"^ +{sum_} +{who} +(\d+) / +(\d+) / +(\d+) ", T, re.M).groups()]
def test_machine_shares():
    a, b, bed = row("high sum, as printed", "3 kg"), row("low sum", "3 kg"), row("low sum", "3 kg, dug bed"); assert a == [10, 32, 58] and b == [0, 37, 63] and bed[0] == 0
    assert f"none in {a[2]} of 100 imagined places | {b[2]} |" in M and f"| {a[1]} | {b[1]} |" in M and f"{a[0]} of 100, in a dug bed 18 | **{b[0]} and {bed[0]}**" in M
def test_hole_and_dart():
    hole = [int(x) for x in re.findall(r"settled loam .*?kg, +(\d+) of 100", T)]; assert sorted(hole[::2]) == [77, 94] and sorted(hole[1::2]) == [2, 33] and "77 to 94 of 100 | **2 to 33**" in M
    v = re.findall(r"settled loam +(high|low) +sum: (\d+) \(.*?peg (\d+)", T); assert v == [("high", "10", "102"), ("low", "3", "17")] and "| 2 or 10 N | 2 or 3 |" in M and "| 102 N | 17 |" in M
def test_others():
    for x in ("high sum 1.0 to 2.0, low sum 2.8 to 9.1", "high sum 0.8 to 1.4, low sum 2.9 to 3.5", "high sum 0.2 to 0.4, low sum 0.9 to 2.0"): assert x in T and x.replace("high sum ", "| ").replace(", low sum ", " | ") in M
