"""WIRING.md, wiring.dot and the pins of the program must say the same."""
import os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rd = lambda f: open(os.path.join(D, f), encoding="utf-8").read()
dot = {}
for a, b, n, col in re.findall(r"^  (\w+:\w+) -- (\w+:\w+) \[.*label=\" (\d+) (\w+) \"", rd("wiring.dot"), re.M):
    dot.setdefault(int(n), [col, set()])[1].update((a, b))
P = {"converter OUT+": "conv:p", "converter OUT-": "conv:m", "driver VIN": "drv:vin", "driver GND": "drv:gnd", "driver GND, the second pad": "drv:gnd2", "driver AIN1": "drv:ai1", "driver AIN2": "drv:ai2", "driver AOUT1": "drv:ao1",
     "driver AOUT2": "drv:ao2", "driver AISEN": "drv:sen", "motor tab 1": "mot:a", "motor tab 2": "mot:b", "XIAO D8": "xiao:d8", "XIAO D9": "xiao:d9", "XIAO GND": "xiao:gnd", "XIAO D0": "xiao:d0", "XIAO D1": "xiao:d1",
     "spring wire 1": "con:a", "spring wire 2": "con:b"}
SAME = {"coil:a": "drv:sen"}                                   # the start of the long wire sits on the pad AISEN
dot = {n: [c, {SAME.get(x, x) for x in s}] for n, (c, s) in dot.items()}
tab = {}
for n, a, b, col in re.findall(r"^\| (\d+) \| ([^|]+) \| ([^|]+) \| (\w+) \|", rd("WIRING.md"), re.M):
    tab[int(n)] = [col, {P[a.strip()], P[b.split(" (")[0].strip()]}]
assert set(tab) == set(dot) == set(range(1, 12)), (set(tab) ^ set(dot))
for n in tab:
    assert tab[n][0] == dot[n][0] and tab[n][1] <= dot[n][1], (n, tab[n], dot[n])
ino = rd("set_before/set_before.ino")
pin = dict(re.findall(r"PIN_(\w+) = \d+; +// (D\d)", ino))
want = {"SENSE": 9, "COUNT": 10, "IN1": 3, "IN2": 4}
for k, n in want.items():
    assert "xiao:" + pin[k].lower() in tab[n][1], (k, pin[k], n)
print("wires: table, drawing and program agree on 11 wires: PASS")
