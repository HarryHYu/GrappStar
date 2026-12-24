"""Which single wiring faults of the two trays does the paper find, step by step?   python3 coverage.py [all]
A pretended dart: wires.h and the parts of test/pretend.h, the meter as ohms between two pads (diodes left out), the check program itself for "t".
First time only: after step D10, before D11 (no cells, no motors, no capacitor). Prints how many faults each step finds and names the ones that nobody finds."""
import os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
WIRES = {int(n): (c, a, b) for n, c, a, b in re.findall(r'\{(\d+), "([^"]+)", "([^"]+)", "([^"]+)"\}', open(H + "/harness_check/wires.h").read())}
LATER = {1, 2, 3, 4, 5, 6, 7, 8, 12, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48}; HERE = [n for n in WIRES if n not in LATER and n not in (16, 20, 21, 22)]      # 16 is the diode's own leg, the camera may come later
norm = lambda s: {"Schottky anode": "diode A", "Schottky cathode": "diode K"}.get(s, s)
# rows of holes, in their order. The two sensors: the usual order of such boards, not looked at on ours
ROWS = [["XIAO " + p for p in "D0 D1 D2 D3 D4 D5 D6".split()], ["XIAO " + p for p in "5V GND 3V3 D10 D9 D8 D7".split()],
        ["INA219 " + p for p in "VCC GND SCL SDA VIN- VIN+".split()], ["BNO085 " + p for p in "VIN GND SCL SDA".split()], ["VTX GND", "VTX 5V in", "VTX video in"], ["MP1584 IN+", "MP1584 IN-"], ["MP1584 OUT+", "MP1584 OUT-"]]
for d in ("DRV#1 ", "DRV#2 "): ROWS += [[d + p for p in "GND VMM BIN1 BIN2 AIN2 AIN1 SLP FLT".split()], [d + p for p in "GND VM BOUT1 BOUT2 AOUT2 AOUT1 AISEN BISEN".split()]]
class Dart:
    def __init__(s, off=(), swap=None, tie=(), ohm=None, move=None):
        s.w = {n: [norm(a), norm(b)] for n, (_, a, b) in WIRES.items() if n not in LATER and n not in (20, 21, 22) and n not in off}; s.tie = list(tie); s.ohm = ohm or {}
        if swap: x, y = swap; s.w[x][1], s.w[y][1] = s.w[y][1], s.w[x][1]
        if move: s.w[move[0]][1] = move[1]
        s.args = [str(q) for n in off for q in ("off", n)] + ([str(q) for q in ("swap", *swap)] if swap else []) + [q for a, b in tie for q in ("tie", a, b)] + (["move", str(move[0]), move[1]] if move else [])
    def net(s):
        E = [(a, b, s.ohm.get(n, .05)) for n, (a, b) in s.w.items()] + [(a, b, .05) for a, b in s.tie]
        for d in ("DRV#1 ", "DRV#2 "):
            E += [(d + i, d + "GND", 150e3) for i in ("AIN1", "AIN2", "BIN1", "BIN2")] + [(d + "SLP", d + "GND", 500e3), (d + "SLP", d + "VMM", 47e3), (d + "VM", d + "VMM", 10), (d + "VMM", d + "GND", 2e6), (d + "AISEN", d + "GND", .05), (d + "BISEN", d + "GND", .05)]
        i, b, m = "INA219 ", "BNO085 ", "MP1584 "
        return E + [(i + "VIN+", i + "VIN-", .1), (i + "VIN-", i + "GND", 82e3), (i + "VCC", i + "GND", 5e3), (i + "SDA", i + "VCC", 1e4), (i + "SCL", i + "VCC", 1e4), (b + "VIN", b + "GND", 1500), (b + "SDA", b + "VIN", 1e4), (b + "SCL", b + "VIN", 1e4),
                    (m + "IN-", m + "OUT-", .02), (m + "IN+", m + "IN-", 1e5), (m + "OUT+", m + "OUT-", 5e4), ("XIAO 3V3", "XIAO GND", 2e4), ("XIAO 5V", "XIAO GND", 5e4), ("VTX 5V in", "VTX GND", 5e3)]
    def ohms(s, a, b):
        """between two pads: one ampere in at a, out at b"""
        if a == b: return 0.
        E = s.net(); adj = {}
        for x, y, r in E: adj.setdefault(x, []).append((y, 1 / r)); adj.setdefault(y, []).append((x, 1 / r))
        seen, todo = {a}, [a]
        while todo:
            for y, _ in adj.get(todo.pop(), []):
                if y not in seen: seen.add(y); todo.append(y)
        if b not in seen: return float("inf")
        N = [x for x in seen if x != b]; I = {x: k for k, x in enumerate(N)}; M = [[0.] * len(N) + [0.] for _ in N]; M[I[a]][-1] = 1.
        for x in N:
            for y, g in adj[x]:
                M[I[x]][I[x]] += g
                if y != b: M[I[x]][I[y]] -= g
        n = len(N)
        for c in range(n):
            p = max(range(c, n), key=lambda q: abs(M[q][c])); M[c], M[p] = M[p], M[c]
            for q in range(c + 1, n):
                f = M[q][c] / M[c][c]
                if f:
                    for z in range(c, n + 1): M[q][z] -= f * M[c][z]
        v = [0.] * n
        for c in range(n - 1, -1, -1): v[c] = (M[c][n] - sum(M[c][z] * v[z] for z in range(c + 1, n))) / M[c][c]
        return v[I[a]]
    def beep(s, a, b): return s.ohms(a, b) < 30
    def diode_ok(s): return "diode A" in s.w.get(15, []) and "diode K" in s.w.get(16, []) and s.beep("MP1584 OUT+", "diode A") and s.beep("diode K", "XIAO 5V") and not s.beep("MP1584 OUT+", "XIAO 5V")
X, D1, D2, M = "XIAO ", "DRV#1 ", "DRV#2 ", "MP1584 "; ORD = dict(D0=D1 + "AIN1", D1=D1 + "AIN2", D2=D1 + "BIN1", D3=D1 + "BIN2", D8=D2 + "AIN1", D9=D2 + "AIN2"); PAD = list(ORD.values())
yes = lambda *p: [(a, b, True) for a, b in p]; no = lambda *p: [(a, b, False) for a, b in p]
near = lambda r: [(a, b, False) for a, b in zip(r, r[1:])]
D10 = no((M + "IN+", M + "IN-"), (M + "OUT+", M + "OUT-"), (D1 + "VM", M + "IN-"), (X + "5V", X + "GND"), (X + "3V3", X + "GND"), (D2 + "AIN1", D2 + "BIN1"), (D2 + "AIN2", D2 + "BIN2"), (D1 + "SLP", D1 + "VM")) + yes((M + "IN+", D1 + "VM"), (M + "IN+", D2 + "VM"), (X + "3V3", D1 + "SLP"), (X + "3V3", D2 + "SLP"), *[(M + "IN-", g) for g in (M + "OUT-", D1 + "GND", D2 + "GND", X + "GND")]) + near(ROWS[0]) + near(ROWS[1])
SIDE1 = no((X + "5V", X + "GND"), (X + "3V3", X + "GND"), *[(X + "5V", X + p) for p in "D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 D10 3V3".split()])
OLD = yes(*[(X + d, p) for d, p in ORD.items()]) + no(*[(p, d + o) for p in PAD for d in (D1, D2) for o in ("VM", "AOUT1", "AOUT2", "BOUT1", "BOUT2")]) + no((D1 + "SLP", D1 + "VM"), (D2 + "SLP", D2 + "VM"), (D2 + "AIN1", D2 + "BIN1"), (D2 + "AIN2", D2 + "BIN2")) + yes((D1 + "SLP", D2 + "SLP"), (M + "IN+", D1 + "VM"), (M + "IN+", D2 + "VM"), (M + "OUT+", "VTX 5V in"), *[(M + "IN-", g) for g in (D1 + "GND", D2 + "GND", "VTX GND", X + "GND")])      # the back of the sheet until 24 December
BACK = (yes(*[(X + d, p) for d, p in ORD.items()]) + near(ROWS[-3][:7]) + near(ROWS[-1][:7]) + no((D1 + "SLP", D1 + "VM"), (D2 + "SLP", D2 + "VM"), (D2 + "AIN1", D2 + "BIN1"), (D2 + "AIN2", D2 + "BIN2")) + yes((X + "3V3", D1 + "SLP"), (X + "3V3", D2 + "SLP"), (M + "IN+", D1 + "VM"), (M + "IN+", D2 + "VM"), (M + "OUT+", "VTX 5V in"))
        + no((M + "OUT+", M + "OUT-"), ("VTX 5V in", "VTX GND"), ("VTX 5V in", "VTX video in"), (M + "IN+", M + "IN-")) + yes(*[(M + "IN-", g) for g in (D1 + "GND", D2 + "GND", "VTX GND", X + "GND")]))      # AISEN and BISEN are ground by themselves
def bad(d, T): return [(a, b) for a, b, w in T if d.beep(a, b) != w]
def program(d, exe): return "ALL THAT I CAN SEE IS GOOD" not in subprocess.run([exe, *d.args], capture_output=True, text=True).stdout
def faults():
    for n in HERE: yield f"wire {n} off", dict(off=(n,))
    for i, a in enumerate(HERE):
        for b in HERE[i + 1:]:
            A, B = norm(WIRES[a][2]), norm(WIRES[b][2])
            if A.split()[0] == B.split()[0] and A != B: yield f"wires {a} and {b} swapped at the {A.split()[0]}", dict(swap=(a, b))
    for n in HERE:                                                       # one end on any other hole of the same board
        b = norm(WIRES[n][2]); 
        for r in ROWS:
            if r[0].split()[0] == b.split()[0]:
                for p in r:
                    if p != b and not (p.endswith("GND") and b.endswith("GND")): yield f"wire {n} on {p.split(' ', 1)[1]} in place of {b}", dict(move=(n, p))
    for r in ROWS:
        for a, b in zip(r, r[1:]): yield f"{a} touches {b.split(' ', 1)[1]}", dict(tie=((a, b),))
def main():
    T = tempfile.mkdtemp(); exe = T + "/t"; subprocess.run(["g++", "-std=c++17", "-O2", "-I", H + "/test", "-o", exe, H + "/test/print_one.cpp"], check=True)
    good = Dart(); assert not bad(good, D10 + SIDE1 + BACK + OLD) and good.diode_ok() and not program(good, exe), (bad(good, D10 + SIDE1 + BACK + OLD), good.diode_ok())
    n = 0; count = dict(D10=0, side1=0, program=0, old_back=0, back=0); left = {"old": [], "new": []}
    for name, f in faults():
        d = Dart(**f); n += 1; dio = not d.diode_ok()
        got = dict(D10=bool(bad(d, D10)) or dio, side1=bool(bad(d, SIDE1)) or dio, program=program(d, exe), old_back=bool(bad(d, OLD)), back=bool(bad(d, BACK)))
        for k, v in got.items(): count[k] += v
        for k, b in (("old", "old_back"), ("new", "back")):
            if not (got["side1"] or got["program"] or got[b]): left[k].append(name + ("" if got["D10"] else " (D10 neither)"))
    print(n, "single faults. Found by:", count, "| beeps on the back: old", len(OLD), "new", len(BACK))
    for k in left: print(k, "sheet misses", len(left[k])); print("".join("   " + x + "\n" for x in left[k]), end="")
    return left["new"]
if __name__ == "__main__": main()
