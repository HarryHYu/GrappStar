"""The wire guide and the cutting sheet against their sources:  .venv/bin/python -m pytest -q test_wireguide37.py   (reads only; nothing is written into pack_v38)
Every wire of the cut list once, both ends on the drawings, every connection as in firmware/dart/WIRING.md, the order of ELECTRONICS_BUILD 4.6, true lengths on paper."""
import base64, csv, json, math, os, re, sys, tempfile, zlib
from collections import Counter
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wireguide37 as g

@pytest.fixture(scope="module")
def D(): return g.load()
@pytest.fixture(scope="module")
def page(D): return g.page(D)[0]
@pytest.fixture(scope="module")
def data(page): return json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S).group(1))
@pytest.fixture(scope="module")
def csvrows(): return {int(r["#"]): r for r in csv.DictReader(open(f"{HERE}/pack_v38/wire_cut_list.csv", encoding="utf-8"))}
wires = lambda data: [p for p in data["pages"] if p["kind"] == "wire"]
pad = lambda pid: (pid.split(".")[0], re.sub(r"(?<=GND)2$", "", pid.split(".", 1)[1]))

def test_every_wire_once(data, csvrows):
    """each wire of the cut list is brought in on exactly one page, and each of its two ends is soldered (or held ready for the pad's last wire) exactly once"""
    assert Counter(p["n"] for p in wires(data) if not p.get("second")) == Counter(list(csvrows)); ends = Counter()
    for p in wires(data):
        for i, e in enumerate(p["ends"]):
            if e["role"] in ("now", "wait"): ends[(p["n"], i)] += 1
    assert ends == Counter({(n, i): 1 for n in csvrows for i in (0, 1)})
def test_a_held_end_gets_soldered_with_its_group(data):
    P = wires(data)
    for k, p in enumerate(P):
        for e in p["ends"]:
            if e["role"] == "wait": last = e["group"][-1]; q = next(x for x in P[k + 1:] if x["n"] == last and any(y["pid"] == e["pid"] and y["role"] == "now" for y in x["ends"])); assert P.index(q) - k < len(e["group"]) + 1, (p["id"], q["id"])
def test_colour_length_gauge(data, csvrows):
    for p in wires(data): r = csvrows[p["n"]]; assert (p["col"], p["len"], p["gauge"]) == (r["colour"], int(r["cut length mm"]), int(r["gauge"].split()[0]))
    for p in wires(data):
        if not p.get("second"): t = next(s for s in p["s"] if s["k"] == "steps")["i"][0]; assert f"<b>{p['len']} mm</b> of <b>{p['col']}</b>" in t
def test_both_ends_are_on_the_drawings(page, data):
    """on the map, in the enlarged view of the part, and at the place the page's script marks"""
    art = page[page.index('<g id="art">'):page.index('<g id="ovl">')]; on_map = set(re.findall(r'data-pad="([^"]+)"', art)); sym = {}
    defs = page[page.index("<defs>"):page.index("</defs>")]
    for m in re.finditer(r'<g id="v-(\w+)">', defs): e = defs.find('<g id="v-', m.end()); sym[m.group(1)] = defs[m.start():e if e > 0 else None]
    for p in wires(data):
        for e in p["ends"]:
            i = e["pid"]; assert i in on_map, i; q = data["pads"][i]; assert f'data-pad="{i}"' in sym[q[0]], i; x, y, w, h = data["views"][q[0]]; assert x < q[1] < x + w and y < q[2] < y + h, i
        for s in p["show"]: assert f'id="{s}"' in art, s
        x, y, w, h = p["box"]; assert all(x <= e["x"] <= x + w and y <= e["y"] <= y + h for e in p["ends"] if e["role"] != "later"), p["id"]
def test_boards_sit_where_boards37_has_them(D):
    O = g.places(D)
    for (d, p), (x, y, z) in D["pads"].items():
        if d in ("xiao", "drv1", "drv2", "ina", "bno", "mp", "vtx"): assert O[(d, p)][1:3] == (-y, -x), (d, p)
    n = {k for k in D["B"]["PAD"] if k in D["B"]["LAB"]}; assert len(n) == len({D["pads"].get(D["B"]["PAD"][k] and next(e for e, q in D["pads"].items() if q == D["B"]["PAD"][k])) and k for k in n})
def test_ways_run_from_pad_to_pad(D):
    O = g.places(D); R, X = g.pieces(D, O)
    for n, L in R.items():
        w = D["wires"][n]
        for e, uv, pan in ((w["a"], L[0][1][0], L[0][0]), (w["b"], L[-1][1][-1], L[-1][0])): assert O[e][0] == pan and math.dist(uv, O[e][1:3]) < 0.02, (n, e)
        assert w["len"] >= g.length(D["draw"][n]) + 8, (n, w["len"], g.length(D["draw"][n]))
def test_against_wiring_md(data):
    """every connection that WIRING.md states; the rest against the wiring diagram, so that no wire is unchecked"""
    F, N = g.wiring_facts(); G = g.dot_facts(); me = {p["n"]: {pad(e["pid"]) for e in p["ends"]} for p in wires(data)}; net_w = {n for ws, _ in N for n in ws}
    for n, ends in F.items(): assert me[n] == g.strip2(ends), (n, me[n], ends)
    for ws, net in N: assert set().union(*(me[n] for n in ws if me[n] & net)) == net, (ws, net)
    for n, e in me.items(): assert n in G and me[n] == g.strip2(G[n]), (n, e, G.get(n))
    assert len(set(F) | net_w) >= 35
def test_no_connection_is_dangerous(data):
    """3.3 V only to SLP, VCC and the motion sensor; the motor supply only on red wires; nothing on the pads that stay empty"""
    for p in wires(data):
        e = {pad(x["pid"]) for x in p["ends"]}
        if ("xiao", "3V3") in e: assert not {x for x in e if x[0] in ("drv1", "drv2", "mp") and x[1] != "SLP"}
        if e & {("drv1", "VIN"), ("drv2", "VIN")}: assert p["col"] == "red" and not any(x[0] == "xiao" for x in e)
        assert not e & {(d, q) for d in ("drv1", "drv2") for q in ("FLT", "VMM", "AISEN", "BISEN")} | e & {("xiao", q) for q in ("D6", "D7", "D10")} | e & {("drv2", q) for q in ("BIN1", "BIN2", "BOUT1", "BOUT2")}
def test_nothing_the_papers_say_must_not_differ(D): assert [t for lv, t in g.compare(D) if lv == "MUST"] == []
def test_order_follows_the_electronics_guide(D):
    for pid, title, d, parts, order in g.PARTS:
        have = set(g.heading(D["eb"], d)); assert set(order) <= have, (pid, d, set(order) - have)
    by = {}
    for pid, _, d, _, order in g.PARTS: by.setdefault(d, set()).update(order)
    for d, s in by.items(): assert s == set(g.heading(D["eb"], d)), d
def test_stop_pages(data):
    P = data["pages"]; at = {p["id"]: i for i, p in enumerate(P)}; stops = [p for p in P if p["kind"] == "stop"]; assert [p["id"] for p in stops] == ["table", "cells", "meter", "drilltest", "cam1"]
    for p in stops: t = [x.get("t", "") for x in p["s"][0]["i"]]; assert "big battery" in t[0] and "loop plug" in t[1] and "USB" in t[2], p["id"]
    assert at["w12"] < at["places"] < at["w25"] and at["w16"] < at["table"] < at["cells"] < at["slide"] < at["w8b"] and at["w48b"] < at["meter"] < at["plug"] and at["w46b"] < at["drilltest"] and at["loose"] < at["five"] < at["w18"]
def test_the_cells_go_in_late(data):
    """no page before the stop page says that the cells are in, every page after it does; the last eight joints say what is live and which pads may be touched"""
    P = data["pages"]; k = [p["id"] for p in P].index("cells")
    for i, p in enumerate(P):
        if p.get("st"): assert p["st"][3][0] == ("No cells" if i < k else "Cells go in here" if i == k else "Cells in: battery board LIVE" if p.get("part") == "last" or p["id"] in ("slide", "meter") else "Cells in"), p["id"]
    last = [p for p in P if p.get("part") == "last" and p["kind"] == "wire"]; assert [p["n"] for p in last] == [8, 12, 39, 40, 41, 42, 47, 48]
    for p in last:
        w = p["s"][0]; assert w["k"] == "warn" and "battery board</b> and the <b>3-pin socket</b> are <b>live" in w["i"][0] and "Touch only" in w["i"][0]
        for e in p["ends"]:
            if e["role"] in ("now", "wait"): assert f"<b>{pad(e['pid'])[1].strip()}</b>" in w["i"][0], (p["id"], w["i"][0])
def test_wires_over_the_cells(D):
    """the wires that lie over the place of the cells are the ones the papers tell to push aside"""
    ns = g.over_cells(D); t = g.flat(D["eb"]); assert ns == [3, 4, 6, 8] and t.count("3, 4, 6 and 8") == 3, ns
def test_the_papers_use_the_same_numbers():
    """one program version, one SLP test, one window for the pack, and no wire but the camera's that may stay out"""
    B = os.path.join(g.ROOT, "firmware/dart/BENCH_TEST.md"); T_ = {f: g.flat(g.read(f)) for f in (g.WIRING, B, g.EBUILD)}
    for f, t in T_.items():
        assert not re.search(r"50 ohms|tens of kilohm|may also be left out|\(SLP\) may be left out|7 to 8\.4 V|6(?:\.0)? to 8\.4 V|firmware v4\.[0-6], dart|KEDGE v4\.[0-6]\b", t), f
        assert "7.4 to 8.4 V" in t and "must read 6.8" not in t and "7.4 V: charge first" in t and re.search(r"10 kilohm or more", t), f
def test_no_beep_test_on_the_battery_board_once_the_cells_are_in(data):
    P = data["pages"]; k = [p["id"] for p in P].index("cells")
    for p in P[k + 1:]:
        for s in p["s"]:
            for x in s["i"] if s["k"] == "ticks" else []:
                if x.get("mode") in ("BEEP", "OHM", "DIODE"): assert not any(q.startswith(("bms.", "chg.", "spring.", "strip.", "plate.")) or q == "loop.1" for q in x.get("pads", [])), (p["id"], x)
def test_mistakes_that_only_these_tests_find(data):
    """each of these once had no test: plus and minus of the battery lead, the helper's volts before it is clipped on, wires 9 and 10 exchanged, solder from a motor pad to VIN or GND, solder from B- to P-, the bare end of wire 12, the wires that hold the trays"""
    t = {p["id"]: json.dumps(p["s"], ensure_ascii=False) for p in data["pages"]}; both = lambda i, *w: any(all(q in x.get("a", "") + x.get("b", "") for q in w) and x["must"] == "silent" for p in data["pages"] if p["id"] == i for s in p["s"] if s["k"] == "ticks" for x in s["i"])
    assert t["five"].index("no minus sign") < t["five"].index("Clip or solder") and t["table"].index("helper</b> converter alone") < t["table"].index("Clip the <b>helper")
    assert "wire <b>9</b> sits on <b>VIN+</b> and wire <b>10</b> on <b>VIN-</b>" in t["table"] and "without a minus sign" in t["plug"]
    assert both("meter", "AOUT1", "BOUT2", "VIN", "GND") and both("drilltest", "AOUT1", "AOUT2", "VIN", "GND") and both("loose", "B-", "P-") and both("places", "pin <b>1</b>", "wire <b>12</b>")
    assert "Tape is back on the free end of wire 12" in t["cells"] and "8, 12, 39 to 48" in t["camb"]
def test_camera_wires_early_or_late(data, csvrows):
    """the optional page has the same three wires on the same pads, with the colours and lengths of the cut list; it comes while the lower tray lies open; nobody has to do it, and both later ways lead to the picture test"""
    P = {p["id"]: p for p in data["pages"]}; at = [p["id"] for p in data["pages"]].index; e = P["camearly"]; t = json.dumps(e["s"], ensure_ascii=False)
    assert at("w19") < at("camearly") < at("p-upper") and e["opt"] and e["st"][3][0] == "No cells"
    late = {(p["n"], x["pid"]) for p in wires(data) if p["n"] in (20, 21, 22) for x in p["ends"]}
    assert {(x["n"], x["pid"]) for i in ("camearly", "cama") for x in P[i]["ends"]} == late and {x["n"]: x["has"] for x in e["ends"]} == {20: [18], 21: [19], 22: []}
    for n in (20, 21, 22): r = csvrows[n]; assert f"<b>{n}</b> {r['colour']}, {r['cut length mm']} mm" in t and r["gauge"] == "28 AWG", n
    assert "Without it, it can burn out" in t and "never be bare" in t and {(x["a"], x["b"]) for s in e["s"] if s["k"] == "ticks" for x in s["i"] if x.get("must") == "silent"} == {("<b>5V</b> on the video sender", f"<b>{q}</b> on the video sender") for q in ("GND", "video")}
    assert P["cama"]["nx"] == "cam1" and (P["cama"]["un"], P["camb"]["un"]) == ("camb", "cama") and at("cam0") + 1 == at("cama") and at("camb") + 1 == at("w20") and at("w22") + 1 == at("cam1")
    for i in ("cama", "camb"): assert f'data-goid=\\"{i}\\"' in json.dumps(P["cam0"]["s"])
    assert all("three" in json.dumps(P[i]["s"]) and "amera wires made" in json.dumps(P[i]["s"]) for i in ("table", "slide", "end"))
def test_the_repairs_of_the_attack_on_the_wiring(data):
    """each at the page where the hand is at that moment: docs/review/attack_wiring, findings 1, 2, 5 to 7, 9 to 11"""
    P = {p["id"]: json.dumps(p["s"], ensure_ascii=False) for p in data["pages"]}; at = [p["id"] for p in data["pages"]].index
    assert "no cell</b> in: push the loop plug gently at the 3-pin socket" in P["places"] and "cap" in P["places"] and at("places") < at("cells") and "2-pin</b> socket, the painted one" in P["plug"]
    assert "Kapton tape over the side of the tab that will look at cell 1" in P["w2"] and "ring of Kapton tape round the button" in P["cells"] and P["cells"].index("ring of Kapton") < P["cells"].index("Cell 1, the one") and "10 A" in P["cells"] and "5 minutes" in P["cells"]
    assert "within 0.05" in P["loose"] and "nail varnish" in P["five"] and "25 mW" in P["table"] and "Kapton tape over wires 3, 4 and 6" in P["slide"] and "same volts as before" in P["slide"] and "Kapton" in P["w12b"] and "Kapton" in P["w42b"]
def test_measured_pads_exist(data):
    for p in data["pages"]:
        for s in p["s"]:
            for x in s["i"] if s["k"] == "ticks" else []: assert all(q in data["pads"] for q in x.get("pads", [])); assert "mode" not in x or x["mode"] == "LOOK" or x.get("pads") or p["id"] in ("loose", "spin", "table", "w40", "w42", "w44", "w46", "w47", "w48"), (p["id"], x)
def test_text_rules(page):
    """one file, nothing from outside, no long dashes, no file codes"""
    assert not re.search("[\u2013\u2014]|\\\\u201[34]|&[mn]dash;", page); assert not re.search(r'(?:src|href)="(?!#)|url\((?!"data:)|@import|<link|<iframe', page); urls = {u.rstrip(".") for u in re.findall(r"https?://[^\s\"'<\\)]+", page)}; assert urls <= {"http://www.w3.org/2000/svg", "http://192.168.4.1"}, urls
    t = re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", " ", page, flags=re.S)); assert not re.search(r"deck \d|plate [A-E]\b|\.py\b|\.md\b|\.csv\b", t); assert "first of its kind" not in t
def test_the_files_are_up_to_date(page):
    assert open(f"{HERE}/pack_v38/wire_guide.html", encoding="utf-8").read() == page, "run wireguide37.py again"
def _strips(path):
    """the outlines of the strips in the PDF, read from its own drawing commands: [(page, x, length, height)] in mm"""
    raw = open(path, "rb").read(); out = []; k = 0
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
        b = m.group(1).strip()
        try: s = zlib.decompress(base64.a85decode(b[:-2] if b.endswith(b"~>") else b)).decode("latin1")
        except Exception: continue
        if " re" not in s or "BT" not in s: continue
        k += 1; c = [m for m in re.findall(r"([\d.]+) 0 0 ([\d.]+) 0 0 cm", s) if m != ("1", "1")]; assert len(c) == 1 and c[0][0] == c[0][1] and abs(float(c[0][0]) - 72 / 25.4) < 1e-4, c
        ticks = [float(q) for q in re.findall(r"n ([\d.]+) 184 m", s)]; assert any(abs(b_ - a_ - 100) < 1e-6 for a_ in ticks for b_ in ticks), "no 100 mm line"; assert re.search(r"n 62 184 m 162 184 l S", s)
        out += [(k, float(a), float(w), float(h)) for a, y, w, h in re.findall(r"n ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) re S", s) if float(a) == 62]
    return out, k
def test_cutting_sheet(D, csvrows):
    with tempfile.TemporaryDirectory() as t:
        p = f"{t}/c.pdf"; done = g.cutting_sheet(D, p); assert Counter(n for n, _, _ in done) == Counter(list(csvrows)); assert all(L == int(csvrows[n]["cut length mm"]) for n, _, L in done)
        S, k = _strips(p); assert k == max(q for _, q, _ in done); assert [(a, round(L, 3)) for a, _, L, _ in S] == [(q, float(L)) for _, q, L in done]
        assert open(p, "rb").read() == open(f"{HERE}/pack_v38/KEDGE_round10_wire_cutting_sheet.pdf", "rb").read(), "run wireguide37.py again"
    assert max(int(r["cut length mm"]) for r in csvrows.values()) <= 225
