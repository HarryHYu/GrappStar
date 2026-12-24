#!/usr/bin/env python3
"""The stop kilos of the small tests, read from the test sheets and written into SMALL_TESTS_CARD.md. No number of the first two columns is typed here.
python docs/safety/small_tests.py          writes the table (make_safety.py calls this first)
python docs/safety/small_tests.py --check  only looks whether the table in the card is still the one of the sheets"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(HERE, "../next_version")
A, B = "<!-- stop kilos, written by small_tests.py -->", "<!-- end of stop kilos -->"


def find(file, pattern):
    """the one place in a sheet that names the number; a changed sheet stops the program instead of leaving an old number on the card"""
    t = re.sub(r"\s+", " ", open(os.path.join(N, file), encoding="utf-8").read().replace("**", ""))
    m = re.findall(pattern, t)
    if len(set(m)) != 1:
        sys.exit(f"small_tests.py: {file} no longer says this in one way: {pattern} -> {m}")
    return m[0]


def rows():
    g, s, k, d = "anchor_tests/GARDEN_PULL_TEST.md", "which_ground/SAND_DAY.md", "set_before/TEST_SHEET.md", "drill_bite/BITE_TEST.md"
    p = "anchor_tests/pieces.py"
    big = {n: find(p, rf"\b{n}=dict\([^)]*kg=([\d.]+)\)") for n in ("thick_stick", "long_screw", "wide_screw")}
    plough = find(p, r"PL = dict\([^#]*?kg=([\d.]+)\)")
    top = sorted({*big.values(), plough}, key=float)
    small = find(g, r"Stop thin stick and drill both at ([\d.]+) kg")
    nail = find(g, r"Without a nail stop at ([\d.]+) kg")
    fork, rods = find(g, r"Pull level, 1 cm every 2 seconds\. Stop at ([\d.]+) kg"), find(g, r"Then you may pull to ([\d.]+) kg")
    cart, two, scoop, flat = find(s, r"stop at ([\d.]+) kg for the cart \(([\d.]+) kg for the 2 kg cart[^)]*\), ([\d.]+) kg for the scoop \([^)]*\), ([\d.]+) kg for the flat plough")
    turned = find(s, r"Stop at ([\d.]+) kg, because the helper is near")
    wood = find(s, r"[Oo]ne pull with a plain stick, .*?Stop at (?:\*\*)?([\d.]+) kg")
    short, long = find(k, r"Pull with ([\d.]+) kg at most, with the long point ([\d.]+) kg")
    push = find(d, r"Never push harder than ([\d.]+) kg")
    out = find("drill_bite/PULL_IT_THERE.md", r"Stop at ([\d.]+) kg,")
    r = [("Drill by hand", f"push **{push} kg**, pull out **{out} kg**", "the sharp point in your other hand"),
         ("Garden, thick stick, both big screws, plate, ploughs", f"**{' or '.join(top)} kg**", "**not small:** piece or cord flies, you fall backwards"),
         ("Garden, thin stick and dart's drill", f"**{small} kg**, drill without a nail **{nail} kg**", "the piece snaps, a splinter"),
         ("Garden, the two fork screws", f"**{fork} kg**, with steel rods **{rods} kg**", "the same"),
         ("Small red screw (10 cm)", f"**{long} kg**, later, short point on the TEST_SHEET: **{short} kg**", "the same, and hair or a finger at the turning screw"),
         ("Sand, cart", f"**{cart} kg**, 2 kg cart **{two} kg**, a helper turns the wheels: **{turned} kg**", "**not small:** cord flies, you fall backwards"),
         ("Sand, scoop, stick, small plough", f"scoop **{scoop} kg**, plough **{flat} kg**, stick **{wood} kg**", "scoop or stick jumps toward you"),
         ("Kitchen table", "grams only", "salt in the eyes")]
    if os.path.exists(os.path.join(N, "test_cart/BUILD_SHEET.md")):
        c = "test_cart/BUILD_SHEET.md"
        sand = find(c, r"Stop at ([\d.]+) kg on the scale")
        old = "on hard ground" not in open(os.path.join(N, c), encoding="utf-8").read()      # first edition of the sheet: one stop for every load
        hard = None if old else find(c, r"on hard ground at ([\d.]+) kg \(2 kg cart\), ([\d.]+) \(3 kg\), ([\d.]+) \(5 kg\)")
        light = None if old else find(c, r"The 2 kg cart in sand: ([\d.]+) kg")
        r.insert(7, ("Printed cart of 2, 3, 5 kg", f"**{sand} kg**" if old else f"hard ground **{hard[0]}, {hard[1]}, {hard[2]} kg**. In sand: 2 kg cart **{light} kg**, 5 kg cart **{sand} kg**", "it tips forward and the bottles fall"))
    w = "winch_rescue/parts.py"                                 # the words of its sheet stand in this program
    if not os.path.exists(os.path.join(N, w)):
        stop = "**no sheet yet: do not do it**"
    elif "only up to" not in open(os.path.join(N, w), encoding="utf-8").read():      # first edition: 7 kg, and the pencil trusted at every pull (docs/review/attack_winch_rescue)
        stop = "**not yet: its sheet is being changed**"
    else:
        stop = f"**{find(w, r'(?i)stop at ([0-9.]+) kg on the scale')} kg**, pencil holds the crank only up to **{find(w, r'only up to ([0-9.]+) kg')} kg**"
    r.append(("Hand winch on a cart", stop, "crank hits your knuckles when you let go, cart tips"))
    return r


def table():
    return "\n".join([A, "<!-- widths 34 30 36 -->", "| Test | Stop at | What can hurt you most |", "|---|---|---|"] + ["| " + " | ".join(c) + " |" for c in rows()] + [B])


def write(check=False):
    f = os.path.join(HERE, "SMALL_TESTS_CARD.md")
    t = open(f, encoding="utf-8").read()
    n = t[:t.index(A)] + table() + t[t.index(B) + len(B):]
    if check:
        return n == t
    if n != t:
        open(f, "w", encoding="utf-8").write(n)
    return True


if __name__ == "__main__":
    if not write("--check" in sys.argv):
        sys.exit("SMALL_TESTS_CARD.md is older than the test sheets: run make_safety.py")
