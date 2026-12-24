"""The pages FEWER_ROUNDS.md and SIX_ROUNDS.md say what their sums say."""
import os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
rd = lambda p: open(os.path.join(D, p), encoding="utf-8").read()
FT, FP, ST, SP = rd("which_ground/fewer_rounds.txt"), rd("which_ground/FEWER_ROUNDS.md"), rd("test_cart/six_rounds.txt"), rd("test_cart/SIX_ROUNDS.md")
cells = lambda line: [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
def row(page, start): return cells(next(l for l in page.splitlines() if l.startswith("|") and cells(l)[0].startswith(start)))
def test_door():
    for n in (1, 3, 4, 5, 6):
        m = re.search(rf"^   {n} turned pulls: scatter 24 %:\s+(\d+) /\s+(\d+) /\s+(\d+)", FT, re.M); assert row(FP, str(n))[1:4] == list(m.groups())
def test_pairs():
    l = next(x for x in FT.splitlines() if "locked / free " in x); got = re.findall(r"(\d) rounds:\s+(\d+) / ([\d.]+)", l); part = FP.split("## 2.")[1]
    for n, miss, wrong in got: c = row(part, n); assert c[1].split()[0].strip("*") == miss and c[2] == wrong
def test_parts():
    names = {"Wheel rim on a stone": "rim, one stone", "Wheel rim, only sand": "rim, sand all", "Spoke beside": "spoke beside", "Locking pin": "locking pin", "Eye for": "eye for", "Axle": "axle ", "Thin spoke": "thin spoke, when"}
    for page, txt in names.items():
        l = next(x for x in ST.splitlines() if x.strip().startswith(txt)); assert row(SP, page)[1:4] == list(re.search(r"(\d+) /\s+(\d+) /\s+(\d+)", l).groups())
def test_toy():
    for page, mv in (("0.8 kg less", "-0.8"), ("0.4 kg less", "-0.4"), ("the same", "+0.0"), ("0.4 kg more", "+0.4"), ("0.8 kg more", "+0.8")):
        assert row(SP.split("## 4.")[1], page)[1:4] == list(re.search(rf"{re.escape(mv)} kg\s+(\d+) / (\d+) / (\d+)", ST).groups())
def test_sticks_and_pins():
    assert "11 o'clock, pin in its HOLE, pushed in and turned: 0 / 0" in ST and "stick 14 mm beside the middle of the wheel: 0 / 0" in ST and "1.1 / 1.4 cm" in ST and "1.1 to 1.4 cm" in SP
