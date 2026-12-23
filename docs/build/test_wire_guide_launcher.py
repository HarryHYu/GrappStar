"""The launcher's wire guide against its sources:  kedge/.venv/bin/python -m pytest -q docs/build/test_wire_guide_launcher.py   (reads only)
Every pin on the page is the one the program uses (firmware/base/grappstar_base), every wire of ELECTRONICS_BUILD.md 5.4 and every part of WIRING.md section 2
has its page, every number a meter must show follows from the wires that are in, the stop pages stand where they must, and exchanged wires are caught."""
import json, math, os, re, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import wire_guide_launcher as g
FW = os.path.join(ROOT, "firmware", "base", "grappstar_base"); rd = lambda p: open(p, encoding="utf-8").read()

@pytest.fixture(scope="module")
def built(): return g.page(g.load())
@pytest.fixture(scope="module")
def html(built): return built[0]
@pytest.fixture(scope="module")
def data(html): return json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1))
wires = lambda data: [p for p in data["pages"] if p["kind"] == "wire"]
def text_of(data): return re.sub(r"<[^>]+>", " ", json.dumps([data["pages"], data["help"]], ensure_ascii=False))
def joined(data, skip=()):
    """{small computer's pad: set of (part, pad)} as the reader makes it, page by page"""
    o = {}
    for p in wires(data):
        if p["part"] in skip or len(p["ends"]) < 2: continue
        a, b = (tuple(e["pid"].split(".", 1)) for e in p["ends"]); a, b = (b, a) if b[0] == "esp" else (a, b)
        if a[0] == "esp": o.setdefault(a[1], set()).add(b)
    return o

def test_the_file_is_up_to_date(html): assert rd(g.OUTF) == html, "run docs/build/wire_guide_launcher.py"
def test_pins_are_the_programs_pins(data):
    """pins.h, read here on its own, against what the pages tell the reader to plug in"""
    P = dict(re.findall(r"#define (PIN_\w+)\s+(\d+)", rd(f"{FW}/pins.h"))); J = joined(data, ("stand",)); want = {"PIN_RPWM": ("bts", "RPWM"), "PIN_LPWM": ("bts", "LPWM"), "PIN_REN": ("bts", "R_EN"), "PIN_LEN": ("bts", "L_EN"), "PIN_WIPER_IS": ("hb", "1@L1-8"), "PIN_VBAT": ("hb", "2@L6-2"), "PIN_SW_HOME": ("swh", "A"), "PIN_SW_SEATED": ("sws", "A"), "PIN_SW_INDEX": ("swi", "A")}
    assert {P[k]: {v} for k, v in want.items()} == {k: v for k, v in J.items() if k.isdigit()}
    used = set(re.findall(r"\bPIN_\w+", rd(f"{FW}/grappstar_base.ino"))) & set(P); assert set(want) == used, "the program uses a pin that has no page, or the other way round"
def test_the_program_uses_the_pins_that_way():
    i = re.sub(r"\s+", " ", rd(f"{FW}/grappstar_base.ino")); c = rd(f"{FW}/config.h")
    assert "SW_PINS[N_SW_PINS] = {PIN_SW_HOME, PIN_SW_SEATED, PIN_SW_INDEX}" in i and re.search(r'SW_TEL\[SW_COUNT\]\s*= \{"H", "S", "I"\}', c) and "INPUT_PULLUP" in i
    assert "pwmWrite(PIN_RPWM, 0, dir > 0 ? duty : 0)" in i and "pwmWrite(PIN_LPWM, 1, dir < 0 ? duty : 0)" in i
def test_letters_on_the_screen(data):
    """H, S and I belong to the right, the left and the gear lever, on the test pages too"""
    t = text_of(data); assert "Right lever:  H . Left lever:  S . Gear lever:  I ." in t; P = dict(re.findall(r"#define (PIN_SW_\w+)\s+(\d+)", rd(f"{FW}/pins.h")))
    for n, l in (("HOME", "H"), ("SEATED", "S")): assert f"Plug wire off pin  {P['PIN_SW_' + n]} :  {l}  goes away." in t
    assert f"wire on pin  {P['PIN_SW_INDEX']}  to the GND row of the hole board:  I  comes" in t
def test_every_wire_of_the_table_has_its_page(data):
    t = rd(f"{HERE}/ELECTRONICS_BUILD.md"); rows = re.findall(r"^\| (P\d|L\d-\d|S\d) \|", t[t.index("### 5.4"):t.index("### 5.5")], re.M); assert len(rows) == 18, rows; names = " ".join(p["h1"] for p in wires(data))
    for r in rows: assert r in ("P1", "S1") or re.search(rf"Wire {r}\b", names), r                    # P1: the Y piece is ready made and has its test page; S1: the USB cable
    ids = [p["id"] for p in data["pages"]]; assert len(ids) == len(set(ids)) and "ypiece" in ids and "usb" in ids
def test_every_resistor_has_its_page(data):
    t = rd(os.path.join(ROOT, "firmware", "base", "WIRING.md")); t = t[t.index("| Part | From | To |"):]; vals = re.findall(r"^\| ([\d.]+ (?:k|R|uF))\b", t[:t.index("| 20 A fuse")], re.M); assert len(vals) == 7, vals
    names = [p["n"].replace(" ", "") for p in wires(data)]
    for v in set(vals): assert names.count(v.replace(" R", "").replace(" ", "")) >= vals.count(v), v
def test_power_and_enable_parts(data):
    """what would break a board: 3V3 only to VCC, battery only to B+ and B-, both 10 k from an enable pin to GND, the battery never on the small computer"""
    J = joined(data); assert J["3V3"] == {("bts", "VCC")} and "5V" not in J; E = {p["id"]: [e["pid"] for e in p["ends"]] for p in wires(data)}
    assert E["w-P2-red"] == ["lead.red", "bts.B+"] and E["w-P2-black"] == ["lead.black", "bts.B-"] and set(E["w-P3-red"] + E["w-P3-black"]) == {"bts.M+", "bts.M-", "mot.red", "mot.black"}
    assert E["w-10k-R"] == ["btsu.R_EN", "btsu.GND"] and E["w-10k-L"] == ["btsu.L_EN", "btsu.GND"]
    assert [i for i, e in E.items() if any("B+" in x for x in e)] == ["w-100k", "w-P2-red"]
def test_numbers_of_the_meter(data):
    """the ohms on the pages, worked out here once more by hand"""
    def must(page, *words): return [x["must"] for p in data["pages"] if p["id"] == page for s in p["s"] if s["k"] == "ticks" for x in s["i"] if x.get("mode") == "OHM" and all(w in x["a"] + x["b"] for w in words)]
    assert must("w-10k-R")[0].startswith("about 10 000 ohms (9 500 to 10 500)") and must("w-1k", "GND") == ["about 1 680 ohms (1 600 to 1 760)"] and must("w-680") == ["about 680 ohms (646 to 714)"]
    assert must("w-L6-1") == ["about 100 000 ohms (95 000 to 105 000)"] and must("isr") == ["OL"] and must("meter", "2</b> on the small", "GND") == ["about 22 000 ohms (20 900 to 23 100)"]
    t = text_of(data); assert "about 2.0 to 2.3" in t and 1.99 < 11.1 * 22 / 122 and 12.6 * 22 / 122 < 2.31
    for s, a, b, m, r in g.page(g.load())[2]["tests"]: assert m not in ("beep", "silent") or (m == "beep") == (r < 2), (a, b, m, r)
def test_order_and_stop_pages(data):
    P = [p["id"] for p in data["pages"]]; at = P.index; S = [p for p in data["pages"] if p["kind"] == "stop"]; assert [p["id"] for p in S] == ["lead", "first", "turn", "box", "turn2"]
    assert at("prog") < at("p-under") < at("isr") < at("w-L1-7") and at("w-link") < at("isr") and at("usb") < at("lead") < at("w-P2-red") < at("first") < at("w-P3-red") < at("turn") < at("jog") < at("halt") < at("bench") < at("box") < at("string") < at("turn2") < at("jog2")
    live = [p["id"] for p in data["pages"] for s in p["st"] if s[0] == "Battery IN"]; assert live and min(map(at, live)) > at("turn")
    for p in S:
        t = json.dumps(p); assert "yellow plug is <b>out" in t and "big battery is unplugged" in t and "USB cable is out" in t, p["id"]
    t = json.dumps(data["pages"][at("turn2")]); assert all(w in t for w in ("All springs are off", "Nobody is in front", "red bar", "string of the yellow plug")); assert "3 m or more" in json.dumps(data["pages"][at("string")])
    assert "M+ and M- are empty" in json.dumps(data["pages"][at("first")])
def test_every_wire_is_measured(data):
    for p in wires(data): x = [x for s in p["s"] if s["k"] == "ticks" for x in s["i"]]; assert x and all("mode" in y for y in x), p["id"]
def test_mistakes_that_only_these_tests_find(data):
    """under the driver no name is printed: GND is found with the meter before the first resistor (on VCC it would switch the driver on). The motor's wires are cut in the box: M+ is held against B+ and B- again"""
    P = {p["id"]: p for p in data["pages"]}; t = lambda i: [(x["a"], x["b"], x["must"]) for s in P[i]["s"] if s["k"] == "ticks" for x in s["i"] if x.get("mode") == "BEEP"]
    assert "GND" in t("w-10k-R")[0][0] and "B-" in t("w-10k-R")[0][1] and t("w-10k-R")[0][2] == "beep" and "before you solder" in next(s for s in P["w-10k-R"]["s"] if s["k"] == "steps")["i"][0]
    assert [("M+" in a, b[b.index("<b>"):b.index("</b>")][3:], m) for a, b, m in t("turn2")] == [(True, "B+", "silent"), (True, "B-", "silent"), (False, "B-", "silent"), (False, "minus", "beep")]
def test_the_minus_screw_and_the_other_repairs_of_the_attack(data):
    """docs/review/attack_wiring, findings 3, 8, 9, 11, 12: a loose B- is looked for with the USB cable out and once more with volts while the motor runs; a hand on the yellow plug"""
    P = {p["id"]: json.dumps(p["s"], ensure_ascii=False) for p in data["pages"]}
    for i in ("first", "turn2"): assert "minus</b> contact in the open yellow plug" in P[i] and "USB cable <b>out</b>. With USB in it can beep" in P[i], i
    assert "under 0.1" in P["halt"] and "one hand on the yellow plug" in P["jog"] and "10 A" in P["lead"] and P["lead"].index("10 A") < P["lead"].index("three cells")
    assert "Tie each pair of lever wires" in P["box"] and P["box"].index("Test all joints once more") < P["box"].index("tape lies over all plugs") and "after every session" in P["end"]
def test_commands_are_those_of_the_bench_test(data):
    B = rd(os.path.join(ROOT, "firmware", "base", "BENCH_TEST.md")); n = 0
    for c in re.findall(r"<code>(\{.*?\})</code>", json.dumps(data["pages"], ensure_ascii=False).replace('\\"', '"').replace("&quot;", '"')):
        if '"cmd"' in c: n += 1; assert c in B or '"amps_per_volt"' in c, c
    assert n >= 9
def test_program_version(data): assert f'base-{re.search(r"GB_FW_VERSION .base-([0-9.]+)", rd(f"{FW}/base_logic.h"))[1]}' in text_of(data)
def test_pads_and_pieces_are_drawn(html, data):
    ids = set(re.findall(r'data-pad="([^"]+)"', html)); g_ = set(re.findall(r'<g class="w" id="g(\w+)"', html))
    for p in data["pages"]:
        for e in p.get("ends", []): assert e["pid"] in ids | {"leg.free"} | {x for x in data["pads"] if x[:2] == "sw"} and e["pid"] in data["pads"], e["pid"]
        for k in p.get("show", []): assert k in g_, k
        for k in p.get("pans", []): assert f'id="pl-{k}"' in html
        for s in p["s"]:
            if s["k"] == "ticks": assert all(q in data["pads"] for x in s["i"] for q in x.get("pads", []))
def test_way_lengths():
    """the lever wires are long enough for their way over the launcher"""
    D = g.load()
    for k, P in g.lever_ways(D).items(): assert float(re.match(r"\d+", D["rows"][k][5])[0]) + 100 >= g.length3(P) + 20, k
def test_words(html, data):
    assert "\u2014" not in html and "\u2013" not in html and "\\u2014" not in html and "\\u2013" not in html and not re.search(r'(?:src|href)="(?!#)', html)
    t = text_of(data); assert not re.search(r"\b(carriage|yoke|cock the)\b", t), re.search(r"\b(carriage|yoke|cock the)\b", t)
def test_the_papers_agree(): assert [t for lv, t in g.compare(g.load()) if lv == "MUST"] == []

SWAPS = [("PINS", "PIN_RPWM 4", "PIN_RPWM 5"), ("EB", "| ESP32 GPIO6 | BTS7960 R_EN |", "| ESP32 GPIO6 | BTS7960 L_EN |"), ("EB", "| ESP32 GPIO41 and GND |", "| ESP32 GPIO40 and GND |"), ("EB", "| ESP32 3V3 | BTS7960 VCC |", "| ESP32 3V3 | BTS7960 GND |"), ("WI", "| 22 k | GPIO2 |", "| 12 k | GPIO2 |"), ("CONF", '{"H", "S", "I"}', '{"S", "H", "I"}')]
@pytest.mark.parametrize("k,a,b", SWAPS)
def test_an_exchanged_wire_is_caught(k, a, b, monkeypatch):
    t = g.src(k); m = re.compile(re.escape(a).replace(r"\ ", r"\s+")).search(t) or pytest.fail(f"{k}: {a} not found"); monkeypatch.setitem(g._T, k, t[:m.start()] + b + t[m.end():])
    try: D = g.load(); g.pages_(D); L = [x for lv, x in g.compare(D) if lv == "MUST"]
    except (AssertionError, SystemExit): return
    assert L, f"not caught: {a} -> {b}"
