"""COINS_ATTACK.md says what coins_attack.txt says, and the changed copy of the 3D sum gives the old sum when nothing is changed.   python -m pytest docs/next_version/scoop_tips/test_coins.py     (about a minute, most of it compiling)"""
import os, re, sys
import numpy as np, pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
rd = lambda f: open(os.path.join(H, f), encoding="utf-8").read(); T = rd("COINS_ATTACK.md")
OUT = {}
for l in rd("coins_attack.txt").splitlines()[1:]: a, b, c = l.split(" | "); m = re.match(r"\s+(.*?)\s{2,}(.*)", a); OUT[m[1]] = ([int(x) for x in m[2].split("/")], [int(x) for x in b.split("/")], float(c))


def test_same_sum_when_nothing_is_changed():
    import coins, coins_attack as A
    for k in (0, 7, 31): assert A.job(({}, .32, k, "stirred")) == pytest.approx(coins.job((.8125, coins.tray(38, 60, 60), None, {}, k, "stirred")), rel=.02)
    a, b = A.job(({}, .32, 7, "stirred")), A.job((dict(lost=(.05, A.COIN)), .32, 7, "stirred")); assert b == pytest.approx(a, rel=.05)      # stop after 5 cm, lose nothing, go on


ROWS = {"Nothing": "as it should be", "One heap 1 cm further": "one heap 1 cm further", "One heap 1 cm forward": "one heap 1 cm forward", "Both heaps": "both heaps", "One stack (18 g)": "one stack (18 g)", "One stack missing": "one stack lost before", "One whole heap": "one whole heap", "Wet tape: all coins lost after 5": "tape gone, all coins lost after 5",
        "Wet tape: all coins lost after 20": "tape gone, all coins lost after 20", "Cord 5 degrees s": "cord 5 degrees s", "Cord 10 degrees s": "cord 10 degrees s", "Cord 5 degrees u": "cord 5 degrees u", "Cord 10 degrees u": "cord 10 degrees u", "Cord 15 degrees u": "cord 15 degrees u", "Ripples 2 cm high, every 15": "ripples 2 cm high, 15", "Ripples 2 cm high, every 30": "ripples 2 cm high, 30"}


def test_table():
    for a, b in ROWS.items():
        l = next(l for l in T.splitlines() if l.replace("**", "").startswith("| " + a)); c = l.split("|")[2:5]; o = next(v for k, v in OUT.items() if k.startswith(b))
        for s, v in zip(c, o[:2]): assert [int(x) for x in re.findall(r"\d+", s)] == v, a; assert ("**" in s) == (min(v) < 70), a
        assert float(c[2]) == o[2], a


def test_sentences():
    n = OUT["NO COINS, cord 15 degrees up"][0]; assert " / ".join(map(str, n)) + " at 15 degrees" in T
    assert OUT["cord 10 degrees sideways"][0][2] == 53 and OUT["NO COINS, cord 10 degrees sideways"][0][2] == 85 and OUT["cord 10 deg to the other side"][0][2] == 57
    assert OUT["ripples 2 cm high, 15 cm long, across"][0][2] == 99 and OUT["NO COINS, ripples 2 cm high, 15 cm long"][0][2] == 71
    assert [round(100 * (.01 + 2 * np.tan(np.radians(d)))) for d in (5, 10, 15)] in ([18, 36, 55], [19, 36, 55]) and "15 cm above the ground" in rd("COINS.md") and "15 cm above the ground" in T and "\u2014" not in T
