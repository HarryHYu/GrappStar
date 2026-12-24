"""Every flag against the lists and the two wire guides, each read here a second time in its own way. python -m pytest docs/build/wire_flags"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "../../..")); sys.path.insert(0, H)
import flags as F  # noqa: E402

read = lambda p: open(os.path.join(ROOT, p), encoding="utf-8").read()
L, D, E = {w["no"]: w for w in F.launcher()}, {w["no"]: w for w in F.dart()}, {w["no"]: w for w in F.evenings()}

# what a wire guide calls a pad -> what the flag must say
PART = dict(esp="small computer", bts="motor driver", btsu="motor driver, underside", hb="hole board", lead="lead with 20 A fuse", mot="big motor", swh="RIGHT lever", sws="LEFT lever", swi="GEAR lever", leg="motor driver screw B+", spring="front spring", bms="battery board",
            strip="thin strip between cells", plate="rear plate", chg="WIDE socket (charge)", loop="SMALL socket (ON plug)", mp="5 volt converter", cap="capacitor", xiao="small computer", ina="current sensor", bno="motion sensor", vtx="video sender", cam="camera", diode="diode", dep="pods motor",
            drv1="FRONT motor driver", drv2="REAR motor driver", drR="RIGHT drill motor", drL="LEFT drill motor")
LOOK = {("cap", "+"): "LONG leg", ("cap", "-"): "leg at the STRIPE", ("diode", "plain end"): "PLAIN end", ("diode", "stripe"): "STRIPED end", ("spring", "B-"): "its tab", ("strip", "BM"): "its tab", ("plate", "B+"): "solder side", ("leg", "free"): "leg of the 100 k", ("btsu", "R_IS"): "R_IS and L_IS"}


def said(pid, dart):
    d, _, p = pid.partition("."); p = p.split("@")[0]; part = "leg motor" if dart and d == "leg" else PART[d]
    if not dart and d == "leg" or (d, p) in LOOK and not (dart and d == "leg"): return part, LOOK[(d, p)]
    if d == "esp": p = "GND" if re.fullmatch(r"G\d", p) else "3V3" if p == "3V3" else "pin " + p
    elif d in ("bts",) and p in ("B+", "B-", "M+", "M-"): p = "screw " + p
    elif d in ("swh", "sws", "swi"): p = "screw " + p
    elif d == "hb": p = "row " + p
    elif d in ("lead", "mot"): p += " wire"
    elif d in ("chg", "loop"): p = "pin " + p
    elif d in ("dep", "drR", "drL") or d == "leg": p += " tab"
    elif d.startswith("drv"): p = p.replace("GND2", "GND")
    return part, p


@pytest.mark.parametrize("path,W,dart", [("docs/build/wire_guide_launcher.html", L, False), ("kedge/pack_v39/wire_guide.html", D, True)])
def test_every_flag_says_what_the_wire_guide_draws(path, W, dart):
    d = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', read(path), re.S)[1]); seen = []
    for p in d["pages"]:
        if p["kind"] != "wire" or str(p["n"]) not in W:
            if p["kind"] == "wire": assert re.fullmatch(r"10 k|link|680|1 uF|1 k|22 k|100 nF|100 k|pin \d+", str(p["n"])), ("a wire without a flag", p["n"])
            continue
        w = W[str(p["n"])]; assert w["col"] == p["col"], p["n"]; seen.append(w["no"])
        assert {said(e["pid"], dart) for e in p["ends"]} == {w["a"], w["b"]}, p["n"]
    assert list(dict.fromkeys(seen)) == list(W), "order of the flags = order of the guide"


def test_dart_against_the_cut_list_and_the_checking_program():
    rows = {r["#"]: r for r in csv.DictReader(open(os.path.join(ROOT, "kedge/pack_v39/wire_cut_list.csv"), encoding="utf-8"))}
    assert set(rows) == set(D) and all((D[n]["col"], D[n]["gauge"], str(D[n]["mm"])) == (r["colour"], r["gauge"], r["cut length mm"]) for n, r in rows.items())
    short = lambda t: re.sub(r"[\s\"]", "", t)
    chk = {n: (c, a, b) for n, c, a, b in re.findall(r'\{(\d+), "([^"]+)", "([^"]+)", "([^"]+)"\}', read("firmware/dart/harness_check/harness_check/wires.h"))}
    assert set(chk) == set(rows) and all(chk[n][0] == r["colour"] and all(short(r[k]).startswith(short(chk[n][i])[:8]) for i, k in ((1, "from"), (2, "to"))) for n, r in rows.items())
    t = read("firmware/dart/WIRING.md")          # the pin map and the motor table of the dart's own paper
    for pins, to, ws in re.findall(r"^\| (D\d / D\d) \| (DRV#\d [AB]IN1 / [AB]IN2) \(?(?:wires )?(\d+, \d+)\)", t, re.M):
        for pin, inp, n in zip(pins.split(" / "), re.findall(r"[AB]IN\d", to), ws.split(", ")):
            assert {D[n]["a"], D[n]["b"]} == {("small computer", pin), ({"1": "FRONT", "2": "REAR"}[to[4]] + " motor driver", inp)}, n
    for n, a, b in re.findall(r"^\| (\d+) \| ([^|]+) \| ([^|]+) \|$", t, re.M): assert {F.plain(a.strip()), F.plain(b.strip())} == {D[n]["a"], D[n]["b"]}, n
    assert D["45"]["a"][1] == "AOUT1" and D["45"]["b"] == ("LEFT drill motor", "- tab") and D["46"]["b"] == ("LEFT drill motor", "+ tab")          # swapped on purpose


def test_launcher_against_the_program():
    pins = dict(re.findall(r"#define (PIN_\w+)\s+(\d+)", read("firmware/base/grappstar_base/pins.h")))
    for k, w, end in (("RPWM", "L1-1", "RPWM"), ("LPWM", "L1-2", "LPWM"), ("REN", "L1-3", "R_EN"), ("LEN", "L1-4", "L_EN")): assert {L[w]["a"], L[w]["b"]} == {("small computer", "pin " + pins["PIN_" + k]), ("motor driver", end)}
    for k, w in (("WIPER_IS", "L1-8"), ("VBAT", "L6-2"), ("SW_HOME", "L4-1 A"), ("SW_SEATED", "L4-2 A"), ("SW_INDEX", "L4-3 A")): assert ("small computer", "pin " + pins["PIN_" + k]) in (L[w]["a"], L[w]["b"])
    assert len(L) == 21


def test_evenings_against_drawing_and_program():
    ino = read("firmware/set_before/set_before/set_before.ino")
    for w, pin in (("D-3", "PIN_IN1"), ("D-4", "PIN_IN2"), ("D-9", "PIN_SENSE"), ("D-10", "PIN_COUNT")): assert E[w]["a"] == ("small computer", re.search(rf"{pin} = \d+;\s*// (D\d)", ino)[1])
    dot = {n: c for n, c in re.findall(r'label=" (\d+) (\w+) "', read("firmware/set_before/wiring.dot"))}
    assert {"D-" + n: c for n, c in dot.items()} == {k: w["col"] for k, w in E.items() if k[0] == "D"} and list(E)[:6] == ["C-" + k for k in "ABCDEF"]


def test_thick_frames_and_two_flags():
    assert all(D[n]["hot"] for n in "1 2 3 4 5 6 7 8 9 10 11 12 15 16 18 23 25 47".split()) and all(L[n]["hot"] for n in ("P2 +", "P2 -", "L6-1", "L1-5")) and not any(D[n]["hot"] for n in "29 33 40 43".split())
    for W in (L, D, E):
        f = F.flags(list(W.values()))
        for w in W.values():
            q = [x for x in f if x[0] is w]; assert (len(q) == 1 and w["mm"] <= F.SHORT and q[0][1] is None) or (len(q) == 2 and q[0][1:] == q[1][:0:-1])


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="no pdftotext")
def test_the_printed_sheets_are_as_new_as_the_lists():
    flat = lambda t: re.sub(r"\s+", "", t)
    for key, _, make, _ in F.SETS:
        t = subprocess.run(["pdftotext", "-raw", f"{H}/FLAGS_{key}.pdf", "-"], capture_output=True, text=True).stdout; got = flat(t); at = got.index("Order:asyouwork.")
        for w, a, b in F.flags(make()):
            l, r = ("UP▲:", "DOWN▼:") if a is None else ("THISend:", "farend:")
            for k, e in ((l, a or w["a"]), (r, b or w["b"])):
                s = flat(w["no"] + w["col"] + k + e[0] + e[1]); i = got.find(s, at); assert i >= 0, (key, s); at = i
    assert "\u2014" not in t


# ------------------------------------------------------------------ ENOUGH_WIRE.pdf
def test_metres_are_the_sums_of_the_lists():
    import enough as N
    m = N.metres(); dart = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "kedge/pack_v39/wire_cut_list.csv"), encoding="utf-8")): dart[(r["gauge"], r["colour"])] = dart.get((r["gauge"], r["colour"]), 0) + int(r["cut length mm"])
    assert {k: round(v * 1000 / 1.15) for k, v in m["Dart, new body"].items()} == dart
    assert round(m["Evening D"][("28 AWG", "green")], 3) == round(3.76 * 1.15, 3) and round(m["Evening C"][("22 AWG", "red")], 3) == .345 and ("22 AWG", "red") not in m["Evening D"]
    thin = sum(v for (g, _), v in m["Launcher"].items() if g == "26 AWG") / 1.15; said_ = float(re.search(r"\| Thin wire \(26 AWG\) \| about ([\d.]+) m \|", read("docs/build/ELECTRONICS_BUILD.md"))[1]); assert abs(thin - said_) < .4
    assert N.num(1.001) == "1.05" and N.num(.35) == "0.35"


def test_thickness_table_names_the_right_wires():
    import enough as N
    nums = lambda t: {str(n) for a, b in re.findall(r"(\d+)(?: to (\d+))?", t) for n in range(int(a), int(b or a) + 1)}
    said_ = {}
    for r in N.RULES[1:]:
        m = re.search(r"dart ([\d, to]+)", r[2])
        if m: said_[f"{r[1]} AWG"] = nums(m[1])
    want = {g: {n for n, w in D.items() if w["gauge"] == g} for g in ("22 AWG", "24 AWG", "26 AWG")}; assert said_ == want
    assert {w["gauge"] for n, w in D.items() if 39 <= int(n) <= 46} == {"28 AWG"} and E["D-6"]["gauge"] == E["D-7"]["gauge"] == "26 AWG" and L["P3 +"]["gauge"] == "14 AWG"


def test_heat_against_a_sum_by_hand():
    import enough as N
    assert abs(N.AREA(14) - 2.08) < .01 and abs(N.AREA(28) - .0810) < .0005
    # 1 m of 28 AWG: 0.0810 mm2, 0.212 ohm, 0.725 g of copper, 385 J for each kg and degree; 2 A for 10 s = 8.5 J
    assert abs(N.heat(28, 2) - 8.5 / (0.000725 * 385)) < 1


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="no pdftotext")
def test_the_enough_page_is_new():
    import enough as N
    t = re.sub(r"\s+", "", subprocess.run(["pdftotext", "-raw", f"{H}/ENOUGH_WIRE.pdf", "-"], capture_output=True, text=True).stdout)
    for r in N.table()[1:]: assert re.sub(r"\s|<[^>]+>", "", r[2]) in t, r
