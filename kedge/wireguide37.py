"""KEDGE v37 wire guide: one web page that leads through the soldering one wire at a time, and the cutting sheet at true length.
  .venv/bin/python wireguide37.py [OUT PACK]   (default out38 pack_v38, print round 10)
     -> PACK/wire_guide.html (one file, works offline) and PACK/KEDGE_round10_wire_cutting_sheet.pdf; prints every place where the sources disagree
Nothing about a connection is typed here. The wires (from, to, colour, gauge, length) come from PACK/wires.json and wire_cut_list.csv, the
places of the pads from wires37.py (PAD, ENDS) and boards37.py (LAB, SIZE, the deck windows), the ways from OUT/wirepath.json, the frame's
walls from OUT/frame.npz, the order of the pads on the driver boards from docs/build/ELECTRONICS_BUILD.md. What is typed: plain names, the
order of work (wire numbers only, checked against the headings of ELECTRONICS_BUILD section 4.6) and sentences; every warning carries the words
of firmware/dart/WIRING.md it stands on (rule()), and the program stops if they are gone. test_wireguide37.py checks the rest."""
import ast, csv, html, json, math, os, re, sys, zlib
from round37 import PLUG_HANDLE, recut
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WIRING = os.path.join(ROOT, "firmware", "dart", "WIRING.md"); LOGIC = os.path.join(ROOT, "firmware", "dart", "kedge_dart", "kedge_logic.h")
SKETCH = os.path.join(ROOT, "firmware", "dart", "kedge_dart", "kedge_dart.ino")
EBUILD = os.path.join(ROOT, "docs", "build", "ELECTRONICS_BUILD.md"); BENCH = os.path.join(ROOT, "firmware", "dart", "BENCH_TEST.md"); DOT = os.path.join(ROOT, "docs", "build", "electronics", "dart_v37.dot")
read = lambda p: open(p, encoding="utf-8").read()
flat = lambda t: re.sub(r"\s+", " ", re.sub(r"\*\*|`", "", t))
esc = lambda t: html.escape(str(t), quote=True)

# ------------------------------------------------------------------ 1. the sources
def boards37(OUT, PK):
    """boards37.py's own tables (LAB, SIZE, VTX, WIN, WIN2, PAD, ENDS, LAY): its lines before it starts to draw, run as they are"""
    src = read(f"{HERE}/boards37.py"); ns = dict(json=json, re=re, ast=ast, os=os, sys=sys, HERE=HERE, OUT=OUT, PK=PK)
    exec(src[src.index("P = json.load"):src.index("fig, ax =")], ns); return ns

# plain names. the = in a sentence, short = on the drawing, look = how to find it, mark = what is printed on it or what the papers call it
DEV = {
    "xiao": dict(the="the small computer", short="small|computer", look="As small as a thumbnail, with the USB socket at one end.", mark="XIAO"),
    "drv1": dict(the="the front motor driver", short="front|motor|driver", look="Small board with two rows of 8 holes. The one nearer the nose.", mark="DRV8833, DRV#1"),
    "drv2": dict(the="the rear motor driver", short="rear|motor|driver", look="The same small board. The one nearer the tail.", mark="DRV8833, DRV#2"),
    "ina": dict(the="the current sensor", short="current|sensor", look="The board with one large resistor. R100 must be printed on it.", mark="INA219"),
    "bno": dict(the="the motion sensor", short="motion|sensor", look="The largest square board, one small black chip in the middle.", mark="BNO085"),
    "mp": dict(the="the voltage converter", short="voltage|converter", look="Board with a tiny brass screw. It makes 5 volts.", mark="MP1584"),
    "vtx": dict(the="the video sender", short="video|sender", look="Long board with a socket for the small antenna.", mark="VTX"),
    "bms": dict(the="the battery board", short="battery|board", look="Long thin stick, 41 mm x 8 mm. It guards the two cells.", mark="BMS"),
    "chg": dict(the="the charging socket", short="charging|socket", look="White socket with 3 pins. Right side of the tail.", mark="JST-XH 3"),
    "loop": dict(the="the loop socket", short="loop|socket", look="White socket with 2 pins. Left side of the tail. The loop plug goes in here: it is the ON switch.", mark="JST-XH 2"),
    "spring": dict(the="the front spring", short="front|spring", look="Metal plate with a spring. It touches the flat end of cell 1.", mark=""),
    "strip": dict(the="the thin metal strip", short="metal|strip", look="Stands between the two cells.", mark=""),
    "plate": dict(the="the rear plate", short="rear|plate", look="Flat metal plate. It touches the button of cell 2.", mark=""),
    "dep": dict(the="the motor that lowers the drills", short="lowering|motor", look="Small motor with its shaft across, one of two. Its shaft is NOT cut.", mark="deploy N20"),
    "leg": dict(the="the leg motor", short="leg|motor", look="The other small motor with its shaft across. It lifts the leg.", mark="leg N20"),
    "drR": dict(the="the right drill motor", short="right drill|motor", look="Long straight motor with a threaded shaft. It goes into the right arm.", mark=""),
    "drL": dict(the="the left drill motor", short="left drill|motor", look="The same motor. It goes into the left arm.", mark=""),
    "cap": dict(the="the capacitor", short="capacitor", look="Small round can with two legs and a stripe on one side.", mark="470 to 1000 uF"),
    "diode": dict(the="the diode", short="diode", look="Tiny black part with a stripe at one end.", mark="1N5817 or SS14"),
    "cam": dict(the="the camera", short="camera", look="Small cube with a lens.", mark=""),
}
# the words of the cut list -> (part, pad as it is printed)
ENDTEXT = [(r"^Front spring", "spring", "B-"), (r"^BM strip tab", "strip", "BM"), (r"^Rear plate", "plate", "B+"), (r"^BMS (B-|BM|B\+|P\+|P-)$", "bms", None),
           (r"^Charge socket pin (\d)", "chg", None), (r"^Power loop socket pin (\d)", "loop", None), (r"^MP1584 (IN\+|IN-|OUT\+|OUT-)", "mp", None),
           (r"^INA219 (VIN\+|VIN-|VCC|GND|SDA|SCL)", "ina", None), (r"^BNO085 (VIN|GND|SDA|SCL)", "bno", None), (r"^XIAO (5V|3V3|GND|D\d+)", "xiao", None),
           (r"^DRV#1 (\w+)", "drv1", None), (r"^DRV#2 (\w+)", "drv2", None), (r"^VTX (5V|GND|video)", "vtx", None), (r"^Camera (\+|-|video)", "cam", None),
           (r"^Schottky anode", "diode", "plain end"), (r"^Schottky cathode", "diode", "stripe"), (r"^Deploy N20 ([+-])", "dep", None), (r"^Leg N20 ([+-])", "leg", None),
           (r"^Drill motor RIGHT ([+-])", "drR", None), (r"^Drill motor LEFT ([+-])", "drL", None), (r"^Capacitor ([+-])", "cap", None)]
def end_of(text):
    for rx, dev, pad in ENDTEXT:
        m = re.match(rx, text)
        if m:
            q = pad or m.group(1); return dev, ("VIN" if dev in ("drv1", "drv2") and q == "VM" else q)
    raise SystemExit(f"wireguide37: do not know this end: {text!r}")
# wires37's pad keys of the parts that boards37 does not label -> (part, pad)
KEYS = {"spr": ("spring", "B-"), "plate": ("plate", "B+"), "mid": ("strip", "BM"), "bms_bm": ("bms", "BM"), "bms_b_": ("bms", "B-"), "bms_bp": ("bms", "B+"), "bms_pp": ("bms", "P+"), "bms_p_": ("bms", "P-"),
        "chg1": ("chg", "1"), "chg2": ("chg", "2"), "chg3": ("chg", "3"), "loop1": ("loop", "1"), "loop2": ("loop", "2"), "cam_p": ("cam", "+"), "cam_m": ("cam", "-"), "cam_v": ("cam", "video"),
        "dep_p": ("dep", "+"), "dep_m": ("dep", "-"), "leg_p": ("leg", "+"), "leg_m": ("leg", "-"), "cap_p": ("cap", "+"), "cap_m": ("cap", "-")}
PRE = {"mp": "mp", "ina": "ina", "bno": "bno", "vtx": "vtx", "x": "xiao", "drv1": "drv1", "drv2": "drv2"}
DOTPAD = {"cells": {"spr": ("spring", "B-"), "bm": ("strip", "BM"), "rp": ("plate", "B+")}, "bms": dict(bmi="B-", bmid="BM", bpl="B+", pp="P+", pm="P-"), "chg": dict(p1="1", p2="2", p3="3"), "loop": dict(p1="1", p2="2"),
          "ina": dict(vinp="VIN+", vinm="VIN-", vcc="VCC", gnd="GND", sda="SDA", scl="SCL"), "mp": {"inp": "IN+", "inm": "IN-", "outp": "OUT+", "outm": "OUT-"}, "diode": dict(a="plain end", k="stripe"), "cap": dict(p="+", m="-"),
          "xiao": dict(v5="5V", gnd="GND", v33="3V3", **{f"d{i}": f"D{i}" for i in range(10)}), "bno": dict(vin="VIN", gnd="GND", sda="SDA", scl="SCL"),
          **{f"drv{k}": dict(vm="VIN", gnd="GND", slp="SLP", ai1="AIN1", ai2="AIN2", bi1="BIN1", bi2="BIN2", ao1="AOUT1", ao2="AOUT2", bo1="BOUT1", bo2="BOUT2") for k in (1, 2)},
          "dep": dict(p="+", m="-"), "leg": dict(p="+", m="-"), "drr": {"p": ("drR", "+"), "m": ("drR", "-")}, "drl": {"p": ("drL", "+"), "m": ("drL", "-")}, "vtx": dict(v5="5V", gnd="GND", vid="video"), "cam": dict(p="+", m="-", v="video")}

def NEW_BODY(OUT):
    """print round 11 on: the body with the soft bridge behind the rear battery plate (ELECTRONICS_BUILD 4.0 and 4.12)"""
    return any(p["name"] == "contact_bridge" for p in json.load(open(f"{OUT}/parts.json"))["parts"])
def nums(t):
    """'wires 9, 10, 18 to 22' -> [9, 10, 18, 19, 20, 21, 22]"""
    out = []
    for a, b in re.findall(r"(\d+)(?:\s+to\s+(\d+))?", t): out += list(range(int(a), int(b or a) + 1))
    return out

def load(OUT=None, PK=None):
    OUT = OUT or f"{HERE}/out38"; PK = PK or f"{HERE}/pack_v38"; B = boards37(OUT, PK)
    D = dict(OUT=OUT, PK=PK, B=B, P=B["P"], X=json.load(open(f"{PK}/wires.json"))["points"], notes=[]); D["new"] = NEW_BODY(OUT)
    rows = list(csv.DictReader(open(f"{PK}/wire_cut_list.csv", encoding="utf-8"))); path = {r["n"]: r for r in json.load(open(f"{OUT}/wirepath.json"))["wires"]}
    D["od"] = json.load(open(f"{OUT}/wirepath.json"))["od"]; D["rows"] = rows; D["json"] = {w["n"]: w for w in B["W"]}
    # pads: (part, printed) -> [x, y, z] ; a driver's second GND is "GND "
    pads = {}
    for k, v in B["PAD"].items():
        if k in KEYS: pads[KEYS[k]] = v
        elif k in B["LAB"]: pads[(PRE[k.split("_")[0]], B["LAB"][k].replace(" *", "") + (" " if k.endswith("gnd2") else ""))] = v
    D["pads"] = pads; D["keyof"] = {v: k for k, v in pads.items()}
    key = lambda k: KEYS[k] if k in KEYS else (PRE[k.split("_")[0]], B["LAB"][k].replace(" *", "") + (" " if k.endswith("gnd2") else "")) if k in B["LAB"] else None
    D["wires"] = {}
    for r in rows:
        n = int(r["#"]); a, b = end_of(r["from"]), end_of(r["to"]); e = B["ENDS"].get(n); e = [key(t) for t in (e.split()[0], e.split()[-1])] if e else [None, None]
        # the cut list says GND, wires37's ENDS says which of a driver's two GND pads
        a, b = [e[i] if e[i] and e[i][0] == p[0] and e[i][1].strip() == p[1] else p for i, p in enumerate((a, b))]
        D["wires"][n] = dict(n=n, a=a, b=b, ends=e, col=r["colour"], g=int(r["gauge"].split()[0]), len=int(r["cut length mm"]), way=D["json"][n].get("way"), route=r["route"].split(" > "),
                             path=path.get(n, {}).get("path"), note=r["note"], fr=r["from"], to=r["to"])
    eb = read(EBUILD); D["eb"] = eb
    # the driver boards' rows, in order, from the electronics guide 4.2; pitch from wires37's pads
    rowsof = {}
    for nm in ("Logic row", "Motor row"):
        c = [re.sub(r"\s*\(.*?\)|\*\*", "", t).split(",")[0].strip() for t in re.search(rf"^\| {nm} \|(.*)\|$", eb, re.M).group(1).split("|")]; assert len(c) == 8, c
        for d in ("drv1", "drv2"):
            c2 = ["GND " if (nm == "Motor row" and t == "GND") else t for t in c]; rowsof.setdefault(d, []).append(c2)
            x0, y0, z0 = pads[(d, c2[0])]
            for i, t in enumerate(c2):
                q = (x0 - 2.54 * i, y0, z0)
                if (d, t) in pads: assert math.dist(pads[(d, t)], q) < 0.3, ("pad order of the driver board: wires37.py and ELECTRONICS_BUILD 4.2 differ", d, t, pads[(d, t)], q)
                else: pads[(d, t)] = q
    # the small computer's two rows from the neighbours line of step D10
    ln = re.search(r"Neighbours on the XIAO: left row (.*?); right row (.*?)\|", eb); 
    for s, t in enumerate(ln.groups()):
        c = [q.strip().split("-") for q in t.split(",")]; r_ = [c[0][0]] + [q[1].strip() for q in c]; rowsof.setdefault("xiao", []).append(r_); x0, y0, z0 = pads[("xiao", r_[0])]
        for i, t2 in enumerate(r_):
            q = (x0 - 2.54 * i, y0, z0)
            if ("xiao", t2) in pads: assert math.dist(pads[("xiao", t2)], q) < 0.35, ("XIAO", t2, pads[("xiao", t2)], q)
            else: pads[("xiao", t2)] = q
    for d in ("ina", "bno", "vtx"): rowsof[d] = [[p for (k, p) in sorted((k for k in pads if k[0] == d), key=lambda k: -pads[k][0])]]
    D["rows_of"] = rowsof
    D["used"] = {e for w in D["wires"].values() for e in (w["a"], w["b"])}
    lo = re.search(r"^LEAD_OUT = (\{.*?\})$", read(f"{HERE}/wires37.py"), re.M); lo = ast.literal_eval(lo.group(1))
    D["mark"] = {n: (D["P"]["LEADS"][s]["out_of_slot"][i], i) for n, (s, i) in lo.items()}        # pen mark on the drill wires, 1 = the upper one in the slot
    D["way_eb"] = ways(eb); D["draw"] = {n: draw_path(D, w) for n, w in D["wires"].items()}
    return D

# ------------------------------------------------------------------ 2. what the other papers say, and where they disagree
def wiring_facts(text=None):
    """every connection that WIRING.md states: {wire: {end, end}}, and the nets it states for a group of wires [(wires, {pads})]"""
    t = flat(text or read(WIRING)); F = {}; N = []; A = {"deploy motor": "dep", "leg motor": "leg"}
    def need(rx, s=t):
        m = re.search(rx, s)
        if not m: raise SystemExit(f"wireguide37: WIRING.md no longer says: {rx}")
        return m
    sig = re.findall(r"\| D(\d) / D(\d) \| DRV#(\d) (\w+) / (\w+) \((?:wires )?(\d+), (\d+)\)", t); assert len(sig) == 3, sig
    for d0, d1, k, i1, i2, a, b in sig: F[int(a)] = {("xiao", "D" + d0), (f"drv{k}", i1)}; F[int(b)] = {("xiao", "D" + d1), (f"drv{k}", i2)}
    m = need(r"\| D(\d) / D(\d) \| INA219 \+ BNO085 (\w+) / (\w+) \((\d+) to (\d+)\)"); r = list(range(int(m[5]), int(m[6]) + 1))
    N += [(r, {("xiao", "D" + m[1]), ("ina", m[3]), ("bno", m[3])}), (r, {("xiao", "D" + m[2]), ("ina", m[4]), ("bno", m[4])})]
    m = need(r"\| 3V3 \| DRV#1 (\w+), DRV#2 (\w+), INA219 (\w+), BNO085 (\w+) \((\d+) to (\d+)\)"); N.append((list(range(int(m[5]), int(m[6]) + 1)), {("xiao", "3V3"), ("drv1", m[1]), ("drv2", m[2]), ("ina", m[3]), ("bno", m[4])}))
    mot = re.findall(r"\| DRV#(\d) (\w+) / (\w+) \| (\d+) / (\d+) \| (deploy motor|leg motor) red / black \|", t); assert len(mot) == 2, mot
    for k, o1, o2, a, b, who in mot: F[int(a)] = {(f"drv{k}", o1), (A[who], "+")}; F[int(b)] = {(f"drv{k}", o2), (A[who], "-")}
    dr = re.findall(r"\| DRV#2 (AOUT\d) \| (\d+) and (\d+) \| RIGHT drill (red|black) and LEFT drill (red|black) \|", t); assert len(dr) == 2, dr
    s = {"red": "+", "black": "-"}
    for o, a, b, c1, c2 in dr: F[int(a)] = {("drv2", o), ("drR", s[c1])}; F[int(b)] = {("drv2", o), ("drL", s[c2])}
    m = need(r"then the MP1584 (IN\+) pad and the INA219 (VIN\+) pad \(wires (\d+), (\d+)\), INA219 (VIN-) to DRV#1 VM \((\d+)\) and on to DRV#2 VM \((\d+)\)")
    F[int(m[3])] = {("loop", "2"), ("mp", m[1])}; F[int(m[4])] = {("mp", m[1]), ("ina", m[2])}; F[int(m[6])] = {("ina", m[5]), ("drv1", "VIN")}; F[int(m[7])] = {("drv1", "VIN"), ("drv2", "VIN")}
    m = need(r"BMS (P-) to MP1584 (IN-) \((\d+)\); from MP1584 (OUT-) on to DRV#1 GND and DRV#2 GND \((\d+), (\d+)\), to the XIAO \((\d+)\) and the VTX \((\d+)\)")
    F[int(m[3])] = {("bms", m[1]), ("mp", m[2])}; F[int(m[5])] = {("mp", m[4]), ("drv1", "GND")}; F[int(m[6])] = {("drv1", "GND"), ("drv2", "GND")}; F[int(m[7])] = {("mp", m[4]), ("xiao", "GND")}; F[int(m[8])] = {("mp", m[4]), ("vtx", "GND")}
    m = need(r"Its (OUT\+) goes through the Schottky diode \(stripe toward the XIAO\) to the XIAO (5V) pad \((\d+), (\d+)\)"); F[int(m[3])] = {("mp", m[1]), ("diode", "plain end")}; F[int(m[4])] = {("diode", "stripe"), ("xiao", m[2])}
    m = need(r"The capacitor .{5,90} sits on the XIAO's side of the diode, XIAO (5V) to GND \((\d+), (\d+); the striped leg is minus\)"); F[int(m[2])] = {("cap", "+"), ("xiao", m[1])}; F[int(m[3])] = {("cap", "-"), ("xiao", "GND")}
    other = re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \|$", text or read(WIRING), re.M)                 # its table "The other wires, from pad to pad"
    for n, a, b in other: F[int(n)] = {end_of(a), end_of(b)}
    assert len(other) == 13, other
    return F, N
def run_steps():
    """the step numbers of the run sheet (and of the building pictures, which use the same ones): {name: '4.7'}"""
    m = re.search(r"^ST = \{k: i \+ 1 for i, k in enumerate\((\[.*?\])\)\}", read(os.path.join(HERE, "runsheet37.py")), re.M | re.S); return {k: f"4.{i + 1}" for i, k in enumerate(ast.literal_eval(m[1]))}
def dot_facts():
    F = {}
    for a, pa, b, pb, n in re.findall(r"^\s*(\w+):(\w+)(?::\w)?\s*--\s*(\w+):(\w+)(?::\w)?\s*\[.*?label=\"(\d+)\"", read(DOT), re.M):
        q = lambda d, p: DOTPAD[d][p] if isinstance(DOTPAD[d][p], tuple) else (d, DOTPAD[d][p]); F[int(n)] = {q(a, pa), q(b, pb)}
    return F
strip2 = lambda s: {(d, p.strip()) for d, p in s}
def ways(eb):
    """ELECTRONICS_BUILD 4.4 'Which way the wires lie': {wire: {tags}} with tags edgeR edgeL winL winR2 winL2 tail"""
    out = {}
    for rx, tag in ((r"back along the MP1584's RIGHT edge", "edgeR"), (r"back along the MP1584's LEFT edge", "edgeL"), (r"through deck 2's long LEFT window", "winL"), (r"behind both decks at the tail, right", "tail")):
        c = re.search(rf"^\| {rx}[^|]*\|(.*)\|$", eb, re.M).group(1); c = re.sub(r"DRV#\d|MP1584|deck \d", "", c)
        for n in nums(c): out.setdefault(n, set()).add(tag)
    c = re.search(r"^\| through the two shorter windows[^|]*\| right: ([\d, ]+); left: ([\d, ]+)\|$", eb, re.M)
    for n in nums(c[1]): out.setdefault(n, set()).add("winR2")
    for n in nums(c[2]): out.setdefault(n, set()).add("winL2")
    return out
def dseg(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]; L = sum(t * t for t in ab) or 1e-9; t = max(0, min(1, sum((p[i] - a[i]) * ab[i] for i in range(3)) / L)); return math.dist(p, [a[i] + t * ab[i] for i in range(3)])
def written_way_ok(D, w):
    """does the threaded way (wirepath37) go where the written way (the cut list's note and route, ELECTRONICS_BUILD 4.4) says? -> '' or what differs"""
    P = w["path"]; X = D["X"]; bad = []; tags = D["way_eb"].get(w["n"], set())
    if not P: return ""
    mid = [p[1] for p in P if 64 < p[0] < 80 and p[2] > 8]                                           # beside the voltage converter: +y is LEFT
    if "edgeR" in tags and w["n"] != 8 and any(y > 0 for y in mid): bad.append("the MP1584's RIGHT edge")
    if "edgeL" in tags and any(y < 0 for y in mid): bad.append("the MP1584's LEFT edge")
    hit = lambda k, r: min(dseg(X[k], P[i], P[i + 1]) for i in range(len(P) - 1)) <= r
    for tag, k, what in (("winL", "win_dL", "the long LEFT window of deck 2"), ("winR2", "d2r_R", "the short RIGHT window"), ("winL2", "d2r_L", "the short LEFT window")):
        if tag in tags and not hit(k, 5.0): bad.append(what)
    if w["n"] == 8 and not hit("corR_f", 6.0): bad.append("the RIGHT side beside the cells")
    return ", ".join(bad)
def length(P): return sum(math.dist(a, b) for a, b in zip(P, P[1:]))
def draw_path(D, w):
    """the way that is drawn: wirepath37's, pad to pad; where it is not the written way, the points of the cut list's route column"""
    X = D["X"]; n = w["n"]; ns = D["pads"]; a = ns.get(w["a"]); b = ns.get(w["b"]); w["differs"] = written_way_ok(D, w)
    q5 = D["pads"][("xiao", "5V")]; D["diode"] = [q5[0] - 7.7, q5[1] - 1.6]                             # the diode sits beside the pad 5V: its middle (only the drawing's choice)
    if n == 16: return [[D["diode"][0] + 4.0, D["diode"][1], q5[2]], [q5[0] - 1.2, D["diode"][1] + 0.3, q5[2]], list(q5)]
    if w["differs"]:
        mid = [X[k] for k in w["route"] if k not in ("xiao", "drv1", "drv2", "ina", "bno", "mp", "vtx", "xiao_5v")]
        if w["b"] == ("drv1", "VIN") and w["a"][0] == "ina": mid = [[100.6, 8.1, 5.0], [100.9, 8.1, 9.6], [104.0, 6.2, 11.5], [104.0, -5.9, 11.5]]    # crosses behind the front driver
        return [list(a)] + [list(p) for p in mid if math.dist(p, a) > 4 or n != 8] + [list(b)]
    P = [list(p) for p in w["path"]]
    if a and b and math.dist(P[0], a) > math.dist(P[-1], a): P = P[::-1]                               # (wire 22: the cut list starts at the camera, wires37's ENDS at the video sender)
    if a: P = [list(a)] + P
    elif w["a"][0] == "diode": pass
    if b and w["b"][0] != "diode": P = P + [list(b)]
    if n == 15: P = [p for p in P if p[0] < D["diode"][0] - 6.0] + [[D["diode"][0] - 4.0, D["diode"][1], q5[2]]]
    if w["b"][0] in ("drR", "drL"): s = w["b"][0][-1]; P += [X["slot_" + s], X["armx_" + s], X["term_" + s]]
    return P
def over_cells(D):
    """the frame's wires that lie over the place of the cells for more than 5 mm: they must be pushed aside when the cells go in from above"""
    lay = lambda P: sum(math.dist(a, b) for a, b in zip(P, P[1:]) if 62.2 < a[0] < 136.2 and 62.2 < b[0] < 136.2 and abs(a[1]) < 9.0 and -9 < a[2] < 1.5)
    return [n for n, w in D["wires"].items() if w["way"] in ("low", "front") and n != 2 and lay(w["path"]) > 5]          # (2 hangs on the thin strip between the cells)
def compare(D):
    """every place where the papers and programs disagree. (level, text)"""
    out = []; W = D["wires"]; add = lambda lv, t: out.append((lv, t)); F, N = wiring_facts(); G = dot_facts(); eb = D["eb"]
    for n, w in W.items():
        j = D["json"][n]; me = strip2({w["a"], w["b"]})
        if (j["fr"], j["to"], j["col"], j["g"], j["len"]) != (w["fr"], w["to"], w["col"], "%d AWG" % w["g"], w["len"]): add("MUST", f"wire {n}: wires.json and wire_cut_list.csv differ")
        if n in F and strip2(F[n]) != me: add("MUST", f"wire {n}: WIRING.md says {sorted(F[n])}, the cut list {sorted(me)}")
        if G.get(n) and strip2(G[n]) != me: add("MUST", f"wire {n}: dart_v37.dot says {sorted(G[n])}, the cut list {sorted(me)}")
        if n not in G: add("SHOULD", f"wire {n} is not in dart_v37.dot")
        e = {t for t in w["ends"] if t}; q = {w["a"], w["b"]}                                            # (the diode sits right on the small computer's 5V pad; the drill wires' ENDS stop at the rail's slot)
        if n == 15: e = {("diode", "plain end") if t == ("xiao", "5V") else t for t in e}
        if not strip2(e) <= strip2(q) or (len(e) < 2 and n not in D["mark"] and n != 16): add("MUST", f"wire {n}: wires37.py ENDS goes to {sorted(e)}, the cut list to {sorted(q)}")
    for ws, net in N:                                                                                  # the wires that touch the net: no other pad may hang on it
        got = set()
        for n in ws:
            s = strip2({W[n]["a"], W[n]["b"]})
            if s & net: got |= s
        if got != net: add("MUST", f"wires {ws}: WIRING.md joins {sorted(net)}, the cut list {sorted(got)}")
    cov = set(F) | {n for ws, _ in N for n in ws}; miss = [n for n in W if n not in cov]
    if miss: add("SHOULD", "WIRING.md says nothing about wires " + ", ".join(map(str, miss)) + " (only the cut list, ELECTRONICS_BUILD and dart_v37.dot do)")
    tab = {int(r[0]): r[1:] for r in re.findall(r"^\| (\d+) \| (.*?) \| (.*?) \| (\S+) \| (\d+ AWG) \| (\d+) \|", re.search(r"DART_WIRES_BEGIN(.*?)DART_WIRES_END", eb, re.S).group(1), re.M)}
    if D["new"]:                                                                                       # the new body's few other lengths stand in 4.12
        for n, mm in re.findall(r"^\| (\d+) \| (\d+) \| ", re.search(r"^### 4\.12 .*?(?=^\*\*N6)", eb, re.M | re.S).group(0), re.M): tab[int(n)] = tab[int(n)][:4] + (mm,)
    for n, w in W.items():
        if n not in tab or (end_of(tab[n][0]), end_of(tab[n][1])) != (end_of(w["fr"]), end_of(w["to"])) or tab[n][2:] != (w["col"], "%d AWG" % w["g"], str(w["len"])): add("MUST", f"wire {n}: the table in ELECTRONICS_BUILD 4.4 is older than the cut list")
    t = flat(read(WIRING)); m = re.search(r"so ([\d, ]+) and the drivers' grounds ([\d, ]+) are thin 26 AWG; 22 AWG \(thick\) is only on ([\d, and]+)\.", t)
    if {n for n in W if W[n]["g"] == 22} != set(nums(m[3])): add("MUST", "22 AWG: WIRING.md and the cut list differ")
    if any(W[n]["g"] != 26 for n in nums(m[1]) + nums(m[2])): add("MUST", "26 AWG: WIRING.md and the cut list differ")
    fw = re.search(r'FW_VERSION = "kedge-dart-v([\d.]+)"', read(LOGIC)).group(1)
    for f in (WIRING, EBUILD, DOT, os.path.join(ROOT, "firmware/dart/BENCH_TEST.md")):
        v = sorted(set(re.findall(r"firmware v(4\.\d)|KEDGE v(4\.\d) \(v37\)", read(f))));  v = max({a or b for a, b in v}, default=None)
        if v and v != fw: add("SHOULD", f"{os.path.relpath(f, ROOT)} speaks of dart program v{v}; the program itself is v{fw} (the student will read v{fw} on the screen)")
    lg = read(LOGIC); pin = re.findall(r'\{\d+, \d+, "(D\d)", "(D\d)", (\d), \'([AB])\'', lg); assert len(pin) == 4, pin
    for d0, d1, k, ch in pin[:3]:
        for d, i in ((d0, 1), (d1, 2)):
            if not any(strip2({w["a"], w["b"]}) == {("xiao", d), (f"drv{k}", f"{ch}IN{i}")} for w in W.values()): add("MUST", f"the program drives {ch}IN{i} of driver {k} from {d}, no such wire")
    for n, w in W.items():
        if w["differs"]:
            L = length(D["draw"][n]); add("SHOULD", f"wire {n}: the cut length comes from a way that does not use {w['differs']}, which the papers tell the builder to use. Threaded way {length(w['path']):.0f} mm, written way about {L:.0f} mm, cut {w['len']} mm")
        L = length(D["draw"][n])
        if w["len"] < L + 8: add("MUST", f"wire {n}: cut {w['len']} mm, but its way is {L:.0f} mm and the two ends need 8")
        if w["way"] == "front" and "edge_fR" in w["route"] and "edgeL" in D["way_eb"].get(n, ()): add("NICE", f"wire {n}: the route column says deck 2's RIGHT edge (edge_fR), its note, WIRING.md and the threaded way say the LEFT edge")
        if n == 4 and w["route"][0] == "bms_r" and D["pads"][w["a"]][0] < 80: add("NICE", "wire 4: the route column starts at the battery board's rear end, the pad B- is at its front end (x %.1f)" % D["pads"][w["a"]][0])
    for f in (WIRING, EBUILD):                                                                         # number 16 is the diode's own lead: 48 wires in the list, 47 threaded through the dart
        if not re.search(rf"{len(W)} wires[.,:] {len(W) - 1} of them", flat(read(f))): add("SHOULD", f"{os.path.relpath(f, ROOT)} does not say that the list has {len(W)} wires and {len(W) - 1} of them run through the dart (16 is the diode's own lead)")
    ST = run_steps(); tab = dict(re.findall(r"^\| (D\d+(?:(?:,| to) D\d+)?) \| steps? (4\..*?) \(", eb, re.M)); order = list(ST)
    for d, ks in (("D6", ("contacts", "legn20", "deployn20", "jst")), ("D12", ("cells", "clamps")), ("D13", ("slidein", "joints")), ("D14, D15", ("power",)), ("D7 to D11", ("module",))):
        say = {f"4.{q}" for a, b in re.findall(r"4\.(\d+)(?: to 4\.(\d+))?", tab.get(d, "")) for q in range(int(a), int(b or a) + 1)}
        if say != {ST[k] for k in ks}: add("SHOULD", f"ELECTRONICS_BUILD 4.6 sends {d} to the run sheet's {tab.get(d)}; the run sheet has {', '.join(k + ' ' + ST[k] for k in ks)}")
    if order.index("cells") < order.index("module"): add("SHOULD", "the run sheet still puts the cells in before the two trays are wired and tested; ELECTRONICS_BUILD and this guide put them in after")
    return out

# ------------------------------------------------------------------ 3. the order of work
LOWER, UPPER = ("ina", "bno", "vtx"), ("xiao", "mp", "drv1", "drv2", "diode"); FRAME = ("spring", "strip", "plate", "bms", "chg", "loop", "cap")
# (id, title, the step of ELECTRONICS_BUILD 4.6 it follows, the parts whose joints are made now, the wires in order). Wire numbers only
PARTS = [
    ("motors", "Two small motors", "D5", ("dep", "leg"), [39, 40, 41, 42]),
    ("frame", "The frame", "D6", FRAME, [1, 4, 2, 5, 3, 6, 7, 8, 12, 47, 48]),
    ("lower", "Lower tray", "D7", LOWER, [25, 26, 27, 28, 29, 30, 31, 32, 9, 10, 18, 19]),
    ("upper", "Upper tray, thin wires", "D8", ("xiao", "drv1", "drv2"), [25, 23, 24, 27, 17, 29, 31, 33, 34, 35, 36, 37, 38]),
    ("power", "Upper tray, power wires", "D9", UPPER, [9, 10, 11, 19, 17, 13, 14, 18, 15, 16]),
    ("last", "Trays into the frame", "D13", UPPER, [8, 12, 39, 40, 41, 42, 47, 48]),
    ("drills", "The two drills", "D16", ("drR", "drL"), [43, 44, 45, 46]),
    ("drills2", "The two drills", "D16", ("drv2",), [43, 45, 44, 46]),
    ("camera", "Later: the camera", "D7", ("cam", "vtx"), [20, 21, 22]),
]
CELLS_IN = ("last", "drills", "drills2", "camera")                                                     # the cells go in as late as the parts allow: after the first power on the table (ELECTRONICS_BUILD D12)
def heading(eb, d):
    """the wire numbers in the heading of step Dn of the electronics guide (D5 has them in its text)"""
    t = re.search(rf"^\*\*{d}\. (.*?)\*\*(.*?)(?=^\*\*D\d+\.|^### )", eb, re.M | re.S); m = re.search(r"\((?:wires )?(\d[\d, to]*)\)", t[1])
    return nums(m[1]) if m else sorted({int(a) for a in re.findall(r"(\d+) (?:red|black)", t[2])})
THICK = {22: ("thickest", 4), 24: ("medium", 4), 26: ("thin", 3), 28: ("thinnest", 3)}                 # word, mm to strip (ELECTRONICS_BUILD 3.1: 3 for 28 AWG to 4 for 22 AWG)
SHRINK = ("chg", "loop", "cap", "diode", "drR", "drL", "cam")                                                 # joints that get heat shrink (ELECTRONICS_BUILD 3.1)
FLATPAD = ("xiao", "mp", "bms", "vtx")
ON = lambda e: e[1].strip()
def pn(e, short=False):
    """'the pad 3V3 of the small computer'"""
    d, p = e[0], ON(e); the = DEV[d]["the"]
    if d in ("chg", "loop"): return f"pin <b>{p}</b> of {the}"
    if d in ("spring", "strip"): return f"the tab of {the}"
    if d == "plate": return f"the top edge of {the}"
    if d in ("dep", "leg", "drR", "drL"): return f"the <b>{'red' if p == '+' else 'black'}</b> tab of {the}"
    if d == "cap": return f"the <b>{'long leg' if p == '+' else 'leg on the striped side'}</b> of {the}"
    if d == "diode": return f"the <b>{'end WITHOUT the stripe' if p == 'plain end' else 'STRIPED end'}</b> of {the}"
    if d == "cam": return f"the camera's <b>{dict([('+', 'red'), ('-', 'black'), ('video', 'yellow')])[p]}</b> wire"
    return f"<b>{p}</b> on {the}"
def lab(e):
    d, p = e[0], ON(e)
    if d in ("dep", "leg", "drR", "drL", "cam"): return {"+": "red", "-": "black", "video": "yellow"}[p]
    if d in ("spring", "strip"): return "tab"
    if d == "plate": return "top edge"
    if d == "cap": return {"+": "long leg", "-": "stripe"}[p]
    if d == "diode": return {"plain end": "no stripe", "stripe": "stripe"}[p]
    if d in ("chg", "loop"): return "pin " + p
    return p
ORD = ["", "first", "second", "third", "4th", "5th", "6th", "7th", "8th"]
def where(D, e):
    d, p = e; R = D["rows_of"].get(d)
    if d == "xiao": i, r = next((r.index(p), k) for k, r in enumerate(R) if p in r); return f"{'Left' if r == 0 else 'Right'} row, {ORD[i + 1]} from the USB socket."
    if d in ("drv1", "drv2"): i, r = next((r.index(p), k) for k, r in enumerate(R) if p in r); return f"{'Left' if r == 0 else 'Right'} row, {ORD[i + 1]} from the end with the 2 square pads."
    if d == "ina": return f"Left row, {ORD[len(R[0]) - R[0].index(p)]} from the nose end."
    if d == "bno": return "Left row. Read the word on the board."
    if d == "mp": return "Read the word on the board. + and - may sit the other way round than drawn."
    if d == "vtx": return "Left edge. Read the word on the board, not the drawing."
    if d == "bms": return ("Front end" if D["pads"][e][0] < 80 else "Rear end") + ". Read the word on the board, not the drawing."
    if d == "chg": return "Pin 1 has a small triangle or a 1 on the white plastic."
    if d == "loop": return "Pin 1 gets wire 7, pin 2 gets wire 8."
    if d in ("dep", "leg", "drR", "drL"): return "Nothing is printed here. Red goes where the old red wire was."
    if d == "spring": return "Solder it before the plate goes into the frame."
    if d == "strip": return "The tab points up and to the LEFT."
    if d == "plate": return "Wire flat, leaving to the LEFT."
    if d == "cap": return "Long leg = plus." if p == "+" else "The stripe on the can marks minus."
    if d == "diode": return "The stripe points to the small computer."
    return "One of the three wires of the camera."
def alt_names():
    """the other names on a purple board, from WIRING.md"""
    t = re.search(r"A purple generic board prints other names: (.*?)\.", flat(read(WIRING)))[1]; o = {}
    for a, b in re.findall(r"([\w ,]+?) = ([\w ,]+?)(?=, (?:\w+ = |\w+ to \w+ = )|$)", t):
        A = [x.strip() for x in a.split(",") if x.strip()]; Bn = [x.strip() for x in b.split(",") if x.strip()]
        m = re.match(r"(\D+)(\d) to (\D+)(\d)$", A[0])
        if m: A = [f"{m[1]}{i}" for i in range(int(m[2]), int(m[4]) + 1)]
        for x, y in zip(A, Bn): o["VIN" if y == "VM" else y] = x
    assert o.get("SLP") == "EEP" and o.get("VIN") == "VCC" and o.get("BOUT2") == "OUT4", o; return o
def rule(quote, plain, paper=None):
    """a warning in plain words; the words of WIRING.md (or of another paper) it stands on must still be there"""
    if flat(quote).strip() not in flat(read(paper or WIRING)): raise SystemExit(f"wireguide37: {os.path.basename(paper or WIRING)} no longer says: {quote}")
    return plain
def rules():
    q = {}
    q["tug"] = rule("After each solder joint, tug the wire gently. It must not move.", "Pull the wire gently. It must not move.")
    q["shrink"] = rule("Heat shrink on before you solder, not after: on the pins of the two white sockets, the capacitor's legs, the diode and the drill motors' tabs.", "Slide a piece of heat shrink on the wire <b>first</b>.")
    q["pla"] = rule("Keep the iron off the PLA.", "Keep the iron away from printed parts. They melt.")
    q["off"] = rule("Pull the power loop plug (the ON switch in the tail) before you touch any wire, and leave it out until the step says so.", "Loop plug out before you touch any wire. It stays out until a page says so.")
    q["died"] = rule("The first XIAO died from wiring with the battery live.", "The first small computer died because it was wired with the battery on.")
    q["usb"] = rule("USB unplugged while you solder. Never have USB and the power loop plug in at the same time.", "No USB while you solder. Never USB and loop plug at the same time.")
    q["slp"] = rule("It must read 10 kilohm or more, or `OL`. Less means it is tied to the motor supply on this board: do not connect 3V3 to it.", "Only on <b>SLP</b>. Never on VIN: that is the motor supply. First do the SLP test (page &quot;Test the loose boards&quot;). Under 10 000 ohms: do not solder this wire.")
    q["vin"] = rule("VIN is the motor supply", "<b>VIN</b> here is the motor supply. Only red wires go to it. Never a wire from the small computer.")
    q["ina"] = rule("the INA219 VIN+ pad (wires 8, 9), INA219 VIN- to DRV#1 VM (10)", "9 on VIN<b>+</b>, 10 on VIN<b>-</b>. Never swapped.")
    q["r100"] = rule("The large resistor must read R100", "The large resistor on this board must say <b>R100</b>. If not: do not use the board.")
    q["bno"] = rule("On the BNO085 only VIN, GND, SDA and SCL are used.", "Only VIN, GND, SDA and SCL are used on this board. All other pads stay empty.")
    q["swap"] = rule("The LEFT drill is swapped on purpose, so the two screws turn opposite ways.", "The <b>left</b> drill is the other way round on purpose: black on AOUT1, red on AOUT2. So the two drills turn opposite ways.")
    q["five"] = rule("MP1584 set to 5.04 V before anything is connected to it.", "The voltage converter must be set to <b>5.04 volts</b> before this wire is soldered.")
    q["in13"] = rule("Check it with the meter first: IN- beeps to OUT-. If it does not on your board, wire 13 comes from IN- instead.", "Did IN- beep to OUT- in the test of the loose board? If not, this wire goes to <b>IN-</b> instead, 100 mm long.")
    q["diode"] = rule("goes through the Schottky diode (stripe toward the XIAO)", "The <b>stripe</b> of the diode points to the small computer.")
    q["capside"] = rule("sits on the XIAO's side of the diode, XIAO 5V to GND (47, 48; the striped leg is minus), not across the MP1584 output", "The striped leg is minus. The wrong way round it can burst. It goes to the small computer, not to the voltage converter.")
    q["capcup"] = rule("are soldered to its legs before it goes into its cup", "Solder it while the capacitor is still in your hand. In its cup you cannot reach the legs.")
    q["cells"] = rule("3-pin charge socket at the tail face, right: bench only, its pins are the bare cells.", "The three pins of the charging socket are joined straight to the cells. When the cells are in, never touch these pins with metal.")
    q["wrong"] = rule("A cap sits on it, except for charging and measuring. **The power loop plug never goes in there: it would short a cell.** Try that once before the cells go in (ELECTRONICS_BUILD, D6).", "Now, with <b>no cell</b> in: push the loop plug gently at the 3-pin socket, both ways round, at both ends. It must <b>not</b> go in: later it would short a bare cell there. It goes in even a little? No cells before that socket has a cap that cannot fall off.")
    q["rim"] = rule("On a cell only the button is plus, the rim round it is minus: a ring of Kapton lies over the rim", "Only the button is plus. The <b>rim round it is minus</b>, and the thin strip and the rear plate reach across the rim. Metal that touches both burns.")
    q["live2"] = rule("**Before each one:** heat shrink on both probe tips, only 2 mm of metal free; red lead in the **V** socket; volts chosen; one try on a loose battery.", "Meter ready: heat shrink on both probe tips, only 2 mm of metal free. Red lead in the socket marked <b>V</b>, never in the one marked 10 A. Volts chosen. One try on a loose battery.", EBUILD)
    q["edgeR"] = rule("the deploy motor's wires 39, 40 lie on the RIGHT of the MP1584 (with wire 9)", "Wires 39 and 40 lie on the <b>right</b> of the voltage converter.")
    q["edgeL"] = rule("the leg motor's 41, 42 cross over in front of the deck and lie on its LEFT.", "Wires 41 and 42 cross in front of the upper tray and lie on the <b>left</b> of the voltage converter. Six wires do not fit on one side.")
    q["probes"] = rule("By then the cells are in and the BMS is live: keep the meter's probes off the BMS and off the 3-pin charge socket.", "The cells are in. The <b>battery board</b> and the <b>3-pin socket</b> are <b>live</b>, also with the loop plug out. Keep the probes and the iron away from them.")
    q["live"] = rule("the BMS and the 3-pin charge socket are live, also with the power loop plug out: tape over both, and touch only the pads you are told to.", "The cells are in: the <b>battery board</b> and the <b>3-pin socket</b> are <b>live</b>, also with the loop plug out. The cap and the tape stay on.")
    q["late"] = rule("The cells go in late: after both decks are wired, metered and powered once on the bench supply.", "The battery cells go in late: only when both trays are wired, tested and were switched on once.")
    q["ant"] = rule("Antenna on the VTX (it can burn out without one).", "Click the small antenna onto the video sender <b>now</b>. Without it, it can burn out.")
    q["d10"] = rule("nothing else; leave it empty on the first build", "D10, D6 and D7 stay empty."); rule("| D6 / D7 | nothing |", "")
    q["empty"] = rule("FLT (or ULT) and VMM stay empty.", "FLT and VMM stay empty.")
    q["bridge"] = rule("DRV#2 B stays empty", "Only this pad. The B pads of the rear motor driver stay empty.")
    return q

def make_steps(D):
    """one entry per page that solders: wire n, which of its ends now, which end is only put in and waits for the next wire"""
    W = D["wires"]; done = set(); S = []
    for pid, title, dn, parts, order in PARTS:
        now = {}                                                                                       # which ends this part of the work solders, wire by wire
        for n in order: now[n] = [i for i, e in enumerate((W[n]["a"], W[n]["b"])) if e[0] in parts and (n, i) not in done]
        pad = {}
        for n in order:
            for i in now[n]: pad.setdefault((W[n]["a"], W[n]["b"])[i], []).append(n)
        for n in order:
            w = W[n]; first = not any((n, i) in done for i in (0, 1)); ends = []
            old = {i for i in (0, 1) if (n, i) in done}
            for i, e in enumerate((w["a"], w["b"])):
                if i in now[n]:
                    grp = pad[e]; k = grp.index(n); before = [m for m in W if m not in grp and any(((W[m]["a"], W[m]["b"])[j] == e and (m, j) in done) for j in (0, 1))]
                    ends.append(dict(e=e, i=i, role="wait" if k < len(grp) - 1 else "now", group=grp, has=before))
                else: ends.append(dict(e=e, i=i, role="done" if i in old else "later", group=[], has=[]))
            assert now[n], (pid, n); done |= {(n, i) for i in now[n]}; S.append(dict(part=pid, n=n, first=first, ends=ends))
    return S

def pathwords(D, w, first):
    """the way in words, read off the drawn way"""
    P = D["draw"][w["n"]]; out = []; n = w["n"]; tags = D["way_eb"].get(n, ()); edge = "left" if "edgeL" in tags else "right"
    win = lambda q: f"the {'long' if q[0] < 110 else 'short'} window on the <b>{'left' if q[1] > 0 else 'right'}</b>"
    if w["way"] == "bench":
        z = [p[2] >= 8 for p in P]; cr = [P[k] if z[k] else P[k - 1] for k in range(1, len(P)) if z[k] != z[k - 1]]
        if len(cr) == 1: out.append(f"The way: from the lower tray up through {win(cr[0])}.")
        elif len(cr) == 2: out.append(f"The way: down through {win(cr[0])}, forward under the upper tray, up through {win(cr[1])}.")
        else:
            L = lambda s_: sum(math.dist(a, b) for a, b in zip(P, P[1:]) if a[1] * s_ > 6.4 and b[1] * s_ > 6.4); t = length(P); tray = "upper" if z[0] else "lower"
            out.append(f"The way: on the {tray} tray" + (", along the <b>left</b> edge." if L(1) > 0.45 * t and tray == "upper" else ", along the <b>right</b> edge." if L(-1) > 0.45 * t and tray == "upper" else ", straight to the next board."))
        if n == 9: out.append("Then across between the voltage converter and the front motor driver, and forward along the <b>right</b> edge of the converter.")
        if n == 10: out.append("Then straight across the top of the front motor driver to its right row.")
        if n == 18: out.append("Then across between the converter and the front motor driver.")
    elif w["way"] == "low":
        if w["b"][0] in ("chg", "loop"): out.append(f"The way: through the window in the rear wall, then out through the <b>{'right' if w['b'][0] == 'chg' else 'left'}</b> square hole at the tail. Solder the socket on out there. Let it hang.")
        elif n == 3: out.append("The way: out through the left window in the rear wall, forward to the battery board on the left. Later it lies on top of the cells.")
        elif n == 1: out.append("The way: out through the left window in the front wall, to the battery board on the left.")
        else: out.append("The way: to the battery board on the left.")
    elif n == 8: out.append("The way: behind the rear wall to the <b>right</b>, forward beside the cells, up over the front wall. The free end waits there." if first else "It waits at the front wall. Lay it to the front end of the voltage converter.")
    elif n == 12: out.append("The way: forward, through the left window in the front wall, up over the wall. The free end waits there." if first else "It waits at the front wall. Lay it to the front end of the voltage converter.")
    elif w["way"] == "front":
        last = "back along the <b>right</b> edge of the voltage converter." if edge == "right" else "across to the <b>left</b> in front of the upper tray, back along the <b>left</b> edge of the voltage converter, then across between the two boards."
        out.append("Its way later: up behind the leg motor's holder, into the channel on the right, up over the front wall. It waits there." if first else "It waits at the front wall. Lay it " + last)
    elif w["way"] == "tail": out.append("Its way later: out to the <b>right</b>, past the block with the two round holes. It hangs out of the tail." if first else "It hangs out of the tail on the right. Lay it up behind both trays.")
    elif w["way"] == "drill":
        s = "right" if w["b"][0] == "drR" else "left"; mm, up = D["mark"][n]
        out.append(f"Measure <b>{mm:.0f} mm</b> from the joint along the wire. Mark the place with a pen. Leave the rest long." if first else f"It comes in through the narrow slot in the <b>{s}</b> side rail, the {'upper' if up else 'lower'} one of the two. Lay a loop of about 35 mm beside the boards, along the {s} edge.")
    elif w["way"] == "cam": out.append("The way: over the front wall, on the right past the two motors, to the camera in the nose.")
    return " ".join(out)

def step_texts(D, S):
    W = D["wires"]; Q = rules(); alt = alt_names(); soldered = {}; pages = []; pidx = {p[0]: p for p in PARTS}
    neigh = lambda e: [(e[0], r[j]) for r in D["rows_of"].get(e[0], []) if e[1] in r for j in (r.index(e[1]) - 1, r.index(e[1]) + 1) if 0 <= j < len(r) and math.dist(D["pads"][(e[0], r[j])], D["pads"][e]) < 3.2]
    def net(e0):
        """all pads joined to e0 by the wires soldered so far and by the boards themselves"""
        inner = [(("mp", "IN-"), ("mp", "OUT-")), (("drv1", "GND"), ("drv1", "GND ")), (("drv2", "GND"), ("drv2", "GND "))]
        E = inner + [(W[n]["a"], W[n]["b"]) for n in W if len(soldered.get(n, ())) == 2]; got = {e0}; k = 0
        while k != len(got):
            k = len(got)
            for a, b in E:
                if a in got or b in got: got |= {a, b}
        return got
    for s in S:
        w = W[s["n"]]; n = w["n"]; part = s["part"]; g, strip = THICK[w["g"]]; do = []; before = []; warn = []; meas = []; live = part in CELLS_IN; infr = part in ("last", "drills2", "camera")
        if s["first"]: do.append(f"Cut <b>{w['len']} mm</b> of <b>{w['col']}</b> wire, the {g} one ({w['g']} AWG on the reel). Write <b>{n}</b> on tape on both ends.")
        else: do.append(f"Take the free end of wire <b>{n}</b> ({w['col']}).")
        L = length(D["draw"][n]); spare = w["len"] - L * 1.1 - 25
        way = pathwords(D, w, s["first"]); act = [x["i"] for x in s["ends"] if x["role"] in ("now", "wait")]; wayfirst = not s["first"] or act[0] == 1 and part not in ("motors", "drills")
        if n == 8 and s["first"]: do.append("Push this end out through the <b>left</b> square hole at the tail. Solder the socket on out there. Let it hang.")
        if wayfirst: do.append(way)
        if not s["first"] and spare > 20 and w["way"] == "bench": do.append("This wire is longer than it must be. Lay it, then cut off what is too long. Leave about 10 mm.")
        if s["first"] and spare < -4: do.append("This wire is just long enough. Try its way before you strip the second end.")
        for x in s["ends"]:
            e = x["e"]
            if x["role"] in ("later", "done"): continue
            mm = 2 if e[0] in ("dep", "leg") else strip; hs = Q["shrink"] + " " if e[0] in SHRINK else ""
            if x["role"] == "wait":
                m = [k for k in x["group"] if k != n and x["group"].index(k) > x["group"].index(n)]
                do.append(f"{hs}Strip {mm} mm for {pn(e)}. <b>Do not solder this end yet.</b> Wire {' and wire '.join(map(str, m))} {'goes' if len(m) == 1 else 'go'} to the same pad. Go on to the next page.")
            elif len(x["group"]) > 1:
                do.append(f"{hs}Strip {mm} mm. Twist the bare ends of wires <b>{', '.join(map(str, x['group'][:-1]))} and {n}</b> together, tin them as one, solder them to {pn(e)}.")
            elif x["has"]:
                do.append(f"{hs}Strip {mm} mm and tin the end. {pn(e)[0].upper() + pn(e)[1:]} already holds wire {' and wire '.join(map(str, x['has']))}. Put the new end on it and melt both together.")
            else:
                how = {"dep": "Bare end flat on the tab. The wire leaves <b>toward</b> the round bump. Be quick: under 2 seconds.", "leg": "Bare end flat on the tab. The wire leaves <b>toward</b> the round bump. Be quick: under 2 seconds.", "drR": "Be quick: under 2 seconds.", "drL": "Be quick: under 2 seconds.",
                       "chg": "Push the matching white plug on the pins while you solder: it keeps them straight. Then pull it off again.", "loop": "Push the loop plug on the pins while you solder: it keeps them straight. Then pull it <b>out</b> again.", "strip": "Put the joint at the very end of the tab."}.get(e[0], "Tin the pad first, then melt the tinned end on it." if e[0] in FLATPAD else "")
                do.append(f"{hs}Strip {mm} mm, twist, tin. Solder it to {pn(e)}. {how}".strip())
            if not wayfirst and way: do.append(way); way = ""
        if any(x["role"] == "now" for x in s["ends"]): do.append(Q["tug"])
        if D["new"] and n == 3 and s["first"]: do.append("Solder only the first <b>3 mm</b>. Solder that creeps up the wire makes it stiff, and this plate has to move. Leave the wire a small <b>loose bow</b>.")
        if D["new"] and n == 1 and s["first"]: do.append("Later the spring goes into the round pocket in the front wall, its wire up and out to the left.")
        if n == 2 and s["first"]: do.append("Kapton tape over the side of the tab that will look at cell 1, the front cell.")
        if part == "last" and n in (12, 42): do.append("Kapton tape over " + ("wires 8 and 12" if n == 12 else "the four motor wires at the front") + ", down onto the tray" + (", 10 mm from the pads" if n == 12 else "") + ". A hard landing pulls on them.")
        if any(x["role"] == "later" for x in s["ends"]) and s["first"] and part in ("frame", "motors"): do.append("Put a bit of tape over the other bare end.")
        # before
        if part == "motors": before.append("Old wires are off. Both tabs are cut to 2 mm and bent flat, pointing outward.")
        if n in (23, 24): before.append("The SLP test of both motor drivers was good.")
        if n in (18, 15) and part in ("lower", "power"): before.append("The voltage converter shows 5.04 volts and is marked with tape.")
        if n == 18 and part == "lower": before.append("The small antenna is clicked onto the video sender.")
        if n == 25 and part == "lower": before.append("The three boards lie on the lower tray between their corner marks.")
        if n in (47, 48) and part == "frame": before.append("The capacitor is still in your hand, not in its cup.")
        if part == "upper" and n == 25: before.append("Both trays sit in the two racks.")
        if part == "power" and n == 9: before.append("The USB test found both sensors.")
        if part == "last": before.append("Both trays are in the frame. Loop plug is out. The cap is on the 3-pin socket, tape over the battery board's pads.")
        if n == 13: before.append("IN- beeped to OUT- when the converter was still loose.")
        if part == "frame" and n in (1, 2, 3): before.append(f"{DEV[w['a'][0]]['the'].capitalize()} is still in your hand.")
        if part == "frame" and n in (4, 5, 6, 7, 8): before.append("The battery board is still loose. No cell is in the frame.")
        if part == "frame" and n == 12: before.append("No cell is in the frame.")
        if part == "drills": before.append("The two tabs are cut to 2 mm and folded flat. Both wires of this motor are pushed down through the round hole on top of the arm.")
        if part == "drills2": before.append(f"The arm sits on its round shaft. Pull the wire in until its pen mark is at the outer edge of the slot.")
        if part == "camera": before.append("Everything else works. Loop plug is out.")
        for x in s["ends"]:
            if x["role"] == "now" and len(x["group"]) > 1: before.append("Ready beside the pad: wire " + " and wire ".join(map(str, x["group"][:-1])) + ".")
        # warnings
        wn = lambda k: warn.append(Q[k])
        if part != "motors" and n in (9, 10) and part == "lower": wn("ina")
        if n in (25, 26) and part == "lower": wn("r100" if n == 25 else "bno")
        if n == 26: warn.append("On this board VIN is right for the 3.3 volt wire. On the motor drivers VIN is the motor supply: never there.")
        if n in (23, 24): wn("slp")
        if n in (10, 11) and part == "power": wn("vin")
        if n == 13: wn("in13")
        if n in (15, 18) and part in ("power", "lower"): wn("five")
        if n in (15, 16): wn("diode")
        if n in (47, 48): wn("capside")
        if n == 47 and part == "frame": wn("capcup")
        if n == 18 and part == "lower": wn("ant")
        if n in (4, 5, 6): wn("cells")
        if n in (37, 38): wn("bridge")
        if n in (45, 46): wn("swap")
        if n in (39, 40) and part == "last": wn("edgeR")
        if n in (41, 42) and part == "last": wn("edgeL")
        if n == 38: wn("d10")
        if part == "last": warn.insert(0, Q["live"] + " Touch only " + " and ".join(pn(x["e"]) for x in s["ends"] if x["role"] in ("now", "wait")) + ".")
        if part == "drills2": wn("probes")
        if any(e["e"][0] == "mp" and e["role"] != "later" for e in s["ends"]): warn.append("Read the word on the board. The drawing may show + and - on the wrong side.")
        if part == "frame" and any(e["e"][0] == "bms" for e in s["ends"]): warn.append("Read the words on the battery board. Its pads in the drawing are taken from the seller's picture, not measured.")
        # solder events: which pads are finished on this page, with which wires
        ev = [(x["e"], x["group"] or [n], x["i"]) for x in s["ends"] if x["role"] == "now"]
        for e, grp, i in ev:
            for m in grp: soldered.setdefault(m, set()).add([W[m]["a"], W[m]["b"]].index(e))
        beep = lambda a, b, must="beep", note="": meas.append(dict(mode="BEEP", a=a, b=b, must=must, note=note))
        free = lambda m: f"the free bare end of wire <b>{m}</b>"
        if part == "motors":
            if n in (40, 42): meas.append(dict(mode="OHM", a=free(n - 1), b=free(n), must="20 to 60 ohms. Never 0.0, never OL.", note="That is the winding of the motor."))
        elif part == "drills":
            if n in (44, 46): meas.append(dict(mode="OHM", a=free(n - 1), b=free(n), must="10 to 40 ohms. Never 0.0, never OL.", note="That is the winding of the motor."))
        elif part == "last" and n in (39, 41): pass
        elif part == "last" and n in (40, 42): meas.append(dict(mode="OHM", a=pn(W[n - 1]["a"]), b=pn(w["a"]), must="20 to 60 ohms. Never 0.0.", note="You measure through the motor."))
        elif part == "last" and n == 8: beep("pin <b>2</b> inside the loop socket", pn(w["b"]))
        elif part == "last" and n == 12:
            meas.append(dict(mode="VOLT", a="pin <b>1</b> inside the loop socket", b=pn(w["b"]), must="7.4 to 8.4 volts, no minus sign.", note="0 volts: the battery board sleeps. See &quot;What if it does not beep?&quot;", red=1))
        elif part == "last" and n == 47: meas.append(dict(mode="LOOK", a="", b="", must="Long leg, orange wire, pad 5V.", note="Look at it twice. Nothing to measure before wire 48 is on."))
        elif part == "last" and n == 48: beep(pn(("xiao", "5V")), pn(("xiao", "GND")), "a short chirp, then silence", "The chirp is the capacitor filling. A steady beep is a short: stop.")
        elif part == "drills2":
            if ev:
                e = ev[0][0]; o = [m for m in ev[0][1]]; meas.append(dict(mode="LOOK", a="", b="", must=f"{ON(e)} holds one red and one black wire: " + " and ".join(f"{W[m]['col']} from the {'right' if W[m]['b'][0] == 'drR' else 'left'} drill" for m in o) + ".", note=""))
            if n == 46: meas.append(dict(mode="OHM", a=pn(("drv2", "AOUT1")), b=pn(("drv2", "AOUT2")), must="5 to 20 ohms. Never 0.0.", note="You measure through both motors at once."))
        else:
            for e, grp, i in ev:
                for m in grp:
                    o = [W[m]["a"], W[m]["b"]]; j = 1 - o.index(e)
                    if any(q.get("k") == (m,) for q in meas): continue
                    beep(pn(e), pn(o[j]) if j in soldered[m] else free(m)); meas[-1]["k"] = (m,)
            if n == 16: meas.append(dict(mode="DIODE", a=pn(("mp", "OUT+")), b=pn(("xiao", "5V")), must="0.15 to 0.45 volts.", note="Then swap the probes: a much higher number or OL.", red=1))
            if n == 11 and part == "power": beep(pn(("mp", "IN+")), pn(("drv2", "VIN")), "beep", "The way goes through the large resistor of the current sensor.")
            if n == 14: beep(pn(("mp", "IN-")), pn(("drv2", "GND ")))
            if n in (23, 24):
                for k in (("drv1",) if n == 23 else ("drv1", "drv2")): beep(pn((k, "SLP")), pn((k, "VIN")), "silent", "If it beeps: 3.3 volts would touch the motor supply. Stop.")
            if n == 15: beep(pn(("mp", "OUT+")), pn(("mp", "OUT-")), "silent", "A short chirp is fine.")
            if part == "frame" and n in (5, 6):
                for k in ((("1", "2"),) if n == 5 else (("2", "3"), ("1", "3"))): beep(f"pin <b>{k[0]}</b> of the charging socket", f"pin <b>{k[1]}</b> of the charging socket", "silent")
            if n == 22: beep(pn(("vtx", "5V")), pn(("vtx", "video")), "silent", "A weak beep in one direction only is fine.")
            if n == 7: beep("pin <b>1</b> of the loop socket", "pin <b>2</b> of the loop socket", "silent", "With the loop plug out.")
            for e, grp, i in ev:                                                                       # the neighbours of a new joint
                sil, chirp = [], False
                for q in neigh(e):
                    if q in net(e): continue
                    if {e, q} == {("ina", "VIN+"), ("ina", "VIN-")}: beep(pn(e), "its neighbour <b>VIN-</b>" if q[1] == "VIN-" else "its neighbour <b>VIN+</b>", "beep", "Yes, these two must beep. That is the large resistor."); continue
                    if {e, q} == {("vtx", "GND"), ("vtx", "video")}: meas.append(dict(mode="OHM", a=pn(e), b=f"its neighbour <b>{ON(q)}</b>", must=VIDEO[0], note=VIDEO[1])); continue
                    sil.append(q); chirp = chirp or "GND" in ON(e) + ON(q)
                if sil: beep(pn(e), "its neighbour" + ("s " if len(sil) > 1 else " ") + " and ".join(f"<b>{ON(q)}</b>" for q in sil), "silent", ("A short chirp is fine. A steady beep is a short." if chirp else "") + (" A weak beep in one direction only is fine." if e[0] in ("drv1", "drv2") and ON(e) in ("VIN", "GND") and any("OUT" in q[1] for q in sil) else ""))
        for q in meas: q.pop("k", None)
        ends = []
        for x in s["ends"]:
            e = x["e"]; a = alt.get(ON(e)) if e[0] in ("drv1", "drv2") else None
            ends.append(dict(d=e[0], p=e[1], lab=lab(e), name=DEV[e[0]]["the"][4:], mark=DEV[e[0]]["mark"], where=where(D, e) + (f" A purple board prints {a}." if a else ""), role=x["role"], group=x["group"], has=x["has"]))
        order = pidx[part][4]; t2 = "" if s["first"] else "second end"
        pages.append(dict(id=f"w{n}" + ("" if s["first"] else "b"), kind="wire", part=part, n=n, col=w["col"], len=w["len"], g=w["g"], thick=g, second=not s["first"], ends=ends, do=[t for t in do if t], before=[t for t in dict.fromkeys(before) if t], warn=list(dict.fromkeys(warn)), meas=meas,
                          half=any(x["role"] == "later" for x in s["ends"])))
    return pages

# ------------------------------------------------------------------ 4. the drawings. Seen from above, tail up: u = -y (the dart's LEFT is on the left), v = -x; millimetres, true to scale
COL = {"red": "#d3202a", "black": "#111111", "white": "#ffffff", "orange": "#f07b00", "red/white": "#d3202a", "blue": "#1f5fd0", "green": "#1c8a3c", "purple": "#7b3fb5", "grey": "#8d8d8d", "yellow": "#f2d200"}
K = 190.0; CX = {"lower": 27.0, "upper": 78.0, "frame": 140.0}; WMAP = 176.0; HMAP = 204.0
TRAY = {"lower": (59.0, 155.7, 11.0), "upper": (58.4, 154.4, 10.85)}                                 # as boards37.py draws them
f1 = lambda x: ("%.2f" % x).rstrip("0").rstrip(".") if abs(x) > 1e-6 else "0"
def rect(x, y, w, h, r=0, c="", more=""): return f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}"' + (f' rx="{f1(r)}"' if r else "") + (f' class="{c}"' if c else "") + f"{more}/>"
def poly(P, c="", close=True): return f'<path d="M' + "L".join(f"{f1(a)} {f1(b)}" for a, b in P) + ("Z" if close else "") + '"' + (f' class="{c}"' if c else "") + "/>"
def circ(x, y, r, c=""): return f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}"' + (f' class="{c}"' if c else "") + "/>"
def text(x, y, t, c="", a="middle", more=""): return f'<text x="{f1(x)}" y="{f1(y)}"' + (f' class="{c}"' if c else "") + (f' text-anchor="{a}"' if a != "start" else "") + f"{more}>{esc(t)}</text>"

BMSU = lambda i, n: -(16.5 + 8.0 * (i + 0.5) / n)                                                      # the battery board stands on edge at the left rail: drawn folded out to the left
def places(D):
    """where every pad is drawn: {(part, pad): (panel, u, v, side of its label)}. The boards on the trays: exactly where wires37.py has them"""
    O = {}
    for (d, p), (x, y, z) in D["pads"].items():
        if d in LOWER: O[(d, p)] = ("lower", -y, -x, "L" if y > 0 else "R")
        elif d in ("xiao", "mp", "drv1", "drv2"): O[(d, p)] = ("upper", -y, -x, "L" if y > 0 else "R")
    dx, dy = D["diode"]; O[("diode", "plain end")] = ("upper", -dy, -(dx - 4.0), "R"); O[("diode", "stripe")] = ("upper", -dy, -(dx + 4.0), "R")
    fr, re_ = (sorted((p for (d, p) in D["pads"] if d == "bms" and (D["pads"][(d, p)][0] < 80) == q), key=lambda p: D["pads"][("bms", p)][2]) for q in (True, False))
    lx = D["B"]["LAY"]["bms_2s"][0]
    for i, p in enumerate(fr): O[("bms", p)] = ("frame", BMSU(i, len(fr)), -(lx + 1.6), "D")
    for i, p in enumerate(re_): O[("bms", p)] = ("frame", BMSU(i, len(re_)), -(lx + 40.8 - 1.6), "U")
    for i in range(3): O[("chg", str(i + 1))] = ("frame", 7.0 + 2.5 * i, -164.5, "U")                    # the sockets hang out of the tail while they are soldered
    for i in range(2): O[("loop", str(i + 1))] = ("frame", -10.0 + 2.5 * i, -164.5, "U")
    x, y, z = D["pads"][("spring", "B-")]; O[("spring", "B-")] = ("frame", -y, -x, "R"); x, y, z = D["pads"][("strip", "BM")]; O[("strip", "BM")] = ("frame", -y, -x, "R"); O[("plate", "B+")] = ("frame", 0.0, -137.4, "R")
    for d in ("dep", "leg", "cap"):
        for p in "+-": x, y, z = D["pads"][(d, p)]; O[(d, p)] = ("frame", -y, -x, "R")
    for p in ("+", "-", "video"): x, y, z = D["pads"][("cam", p)]; O[("cam", p)] = ("frame", -y * 1.7, -x, "U")
    for s, k in (("R", 1), ("L", -1)):
        for i, p in enumerate("+-"): O[("dr" + s, p)] = ("frame", k * (20.7 + 4.6 * i), -61.0, "D")
    return O
def art(D, d):
    """the part itself, without its pads. Outlines at true size; what lies on a board is only sketched, so that it can be told from the others"""
    B = D["B"]; L = B["LAY"]; key = {"drv1": "drv8833_1", "drv2": "drv8833_2", "ina": "ina219", "bno": "bno085", "mp": "mp1584", "xiao": "xiao"}
    if d in key:
        x, y, _ = L[key[d]]; b, h = B["SIZE"][key[d]]; u = -y; t = -(x + b); m = t + b / 2
        if d == "xiao": return rect(u - h / 2, t + 1.3, h, b - 1.3, 1.6, "pcb") + rect(u - 4.5, t, 9, 7.3, 1.2, "metal") + rect(u - 5.2, t + 9.5, 10.4, 11.0, .6, "metal2")
        o = rect(u - h / 2, t, h, b, .6, "pcb")
        if d.startswith("drv"): return o + rect(u - 2.6, m - 5.2, 5.2, 5.2, .3, "chip")
        if d == "ina": return o + rect(u - 3.2, t + b - 8.0, 6.4, 3.4, .2, "chip") + text(u, t + b - 5.6, "R100", "onchip") + rect(u - 1.6, m - 6.2, 3.2, 3, .2, "chip") + circ(u + 8, t + 2.4, 1.3, "hole") + circ(u + 8, t + b - 2.4, 1.3, "hole")
        if d == "bno": return o + rect(u - 2.6, m - 1.9, 5.2, 3.8, .3, "chip") + "".join(circ(u + 9 * i, m + 10.6 * j, 1.2, "hole") for i in (-1, 1) for j in (-1, 1) if (i, j) != (-1, -1) or 1)
        if d == "mp": return o + rect(u - 3.4, m - 7.4, 6.8, 6.8, .8, "metal") + rect(u - 5.0, m + 3.6, 4, 4, .2, "chip") + circ(u + 3.6, m + 5.6, 1.7, "metal") + poly([(u + 2.5, m + 5.6), (u + 4.7, m + 5.6)], "ln", False)
    if d == "vtx": x, y, _ = L["vtx"]; return poly([(-(y + q), -(x + p)) for p, q in B["VTX"]], "pcb") + rect(-3.6, -(x + 26), 7.6, 13, .5, "metal2") + circ(3.4, -(x + 36.5), 1.5, "metal") + circ(3.4, -(x + 36.5), .5, "chipc")
    if d == "bms": x = L["bms_2s"][0]; return rect(-24.5, -(x + 40.8), 8, 40.8, .4, "pcb") + "".join(rect(-22.2, -(x + q), 3.4, 4.2, .2, "chip") for q in (17, 25, 33))
    if d == "chg": return rect(3.6, -172.5, 11.8, 7.0, .8, "plug") + poly([(5.9, -166.4), (8.1, -166.4), (7.0, -168.2)], "chip")
    if d == "loop": return rect(-13.4, -172.5, 9.3, 7.0, .8, "plug") + poly([(-11.1, -166.4), (-8.9, -166.4), (-10.0, -168.2)], "chip")
    if d == "spring": return rect(-8.5, -62.0, 17, 1.2, .3, "metal") + poly([(-3.5, -62), (3.5, -63.2), (-3.0, -64.2), (3.0, -65.2), (-2, -66)], "ln", False)
    if d == "strip": return rect(-9.2, -99.9, 13.8, 1.0, .2, "metal")
    if d == "plate": return rect(-8.5, -138.0, 17, 1.2, .3, "metal")
    if d in ("dep", "leg"):
        m = -(D["pads"][(d, "+")][0] + D["pads"][(d, "-")][0]) / 2; q = -(50.0 if d == "dep" else 33.0); return rect(-15, q - 1.5, 30, 3, .4, "metal") + rect(-5, m - 6, 10, 12, 3.4, "pcb") + circ(0, m, 2, "metal")
    if d == "cap": return circ(0, -143.5, 4, "pcb") + f'<path class="stripe" d="M{f1(-3.6)} -141.75A4 4 0 0 0 3.6 -141.75Z"/>'
    if d in ("drR", "drL"): k = 1 if d == "drR" else -1; return rect(min(k * 18, k * 28), -85.5, 10, 24.3, 1.5, "pcb") + rect(min(k * 18, k * 28), -85.5, 10, 9.3, .6, "metal") + rect(k * 23 - 1.4, -99, 2.8, 13.5, .2, "metal") + "".join(poly([(k * 23 - 1.4, -98 + 1.6 * i), (k * 23 + 1.4, -97.3 + 1.6 * i)], "ln", False) for i in range(8))
    if d == "diode": dx, dy = D["diode"]; return poly([(-dy, -(dx - 4)), (-dy, -(dx + 4))], "lead", False) + rect(-dy - 1.2, -(dx + 2.3), 2.4, 4.6, .3, "chip") + rect(-dy - 1.2, -(dx + 1.7), 2.4, .8, 0, "band")
    if d == "cam": return rect(-7, -19.5, 14, 15.6, 1, "pcb") + rect(-4, -4.2, 8, 3, .6, "metal")
    raise KeyError(d)
def padmark(D, O, e, id_=True):
    d, p = e; _, u, v, s = O[e]; k = f' data-pad="{esc(d + "." + p.strip() + ("2" if p.endswith(" ") else ""))}"' if id_ else ""
    if d in ("drv1", "drv2") and p.strip() == "GND": return f'<g class="pd"{k}>' + rect(u - .95, v - .95, 1.9, 1.9, .1, "pad") + circ(u, v, .45, "hole") + "</g>"
    if d in ("bms",): return f'<g class="pd"{k}>' + rect(u - 1.0, v - 1.3, 2.0, 2.6, .3, "pad") + "</g>"
    if d in ("chg", "loop"): return f'<g class="pd"{k}>' + rect(u - .35, v - .9, .7, 3.0, .1, "pad") + "</g>"
    if d in ("dep", "leg", "drR", "drL"): return f'<g class="pd"{k}>' + rect(u - 1.0, v - .7, 2.0, 1.4, .2, "pad") + "</g>"
    if d in ("cap", "diode", "cam", "spring", "strip", "plate"): return f'<g class="pd"{k}>' + circ(u, v, .75, "pad") + "</g>"
    return f'<g class="pd"{k}>' + circ(u, v, .95, "pad") + circ(u, v, .45, "hole") + "</g>"
def pid(e): return e[0] + "." + e[1].strip() + ("2" if e[1].endswith(" ") else "")
VIEW = lambda e: ("bmsF" if O_front(e) else "bmsR") if e[0] == "bms" else e[0]
O_front = lambda e: e[1].strip() in ("B-", "P-")
def big(D, O):
    """every part enlarged: {view: (viewBox, svg)} and {pad: [view, u, v, way of the wire (du, dv), label, its x, y, anchor]}. The labels stand beside their pads"""
    V, Q = {}, {}
    for d in DEV:
        for vw in (("bmsF", "bmsR") if d == "bms" else (d,)):
            E = [e for e in O if e[0] == d and VIEW(e) == vw]; s = art(D, d); dx, dy = D["diode"]
            for e in E:
                _, u, v, side = O[e]; p = ON(e); an = "middle"; small = lab(e)
                edge = {"xiao": 9.6, "drv1": 7.2, "drv2": 7.2, "ina": 11.0, "bno": 12.2, "mp": 9.4, "vtx": 8.6}.get(d); u0 = -D["B"]["LAY"]["mp1584"][1] if d == "mp" else 0
                if edge: tx, ty, an = u0 + (-edge if side == "L" else edge), v + .75, "end" if side == "L" else "start"; way = (1, 0) if side == "L" else (-1, 0)
                elif d in ("dep", "leg"): o = e[0], "-" if p == "+" else "+"; up = v < O[o][2]; tx, ty, way = u, v + (-4.2 if up else 5.6), (0, 1 if up else -1)      # the wire leaves toward the bump
                elif d == "bms": tx, ty, way = u, v + (4.0 if vw == "bmsF" else -2.4 - (2.5 if p == "B+" else 0)), (0, -1 if vw == "bmsF" else 1)
                elif d in ("chg", "loop"): tx, ty, way, small = u, v - 4.6, (0, 1), p
                elif d in ("drR", "drL"): tx, ty, way = u, v - 2.4, (0, 1)
                elif d == "cap": tx, ty, way = u, v + (-4.6 if p == "+" else 5.6), (1, 0)
                elif d == "diode": tx, ty, way, an = u + 2.4, v + .8, (0, -1 if p == "stripe" else 1), "start"
                elif d == "cam": tx, ty, way, an = u + {"+": -.9, "-": 0, "video": .9}[p], v + (3.4 if p != "-" else 6.2), (0, -1), {"+": "start", "-": "middle", "video": "end"}[p]
                else: tx, ty, way = u, v + (3.6 if d == "spring" else -2.0), (-1, 0)
                Q[pid(e)] = [vw, round(u, 2), round(v, 2), way, lab(e), round(tx, 2), round(ty, 2), an]
                s += padmark(D, O, e) + text(tx, ty, small, "lb" + (" free" if e not in D["used"] else ""), an)
            V[vw] = ({"xiao": (-18, -157, 36, 27.4), "drv1": (-18, -105, 36, 24), "drv2": (-18, -126.6, 36, 24), "ina": (-21.5, -129.5, 33, 29), "bno": (-21.5, -156, 34, 29), "mp": (-20.0, -83.6, 39, 25.6), "vtx": (-19.5, -93, 28, 22),
                      "bmsF": (-32, -86, 23, 24.5), "bmsR": (-32, -114.5, 23, 24.5), "chg": (-1.5, -177, 22, 24), "loop": (-19.7, -177, 22, 24), "spring": (-14.5, -71, 28, 18), "strip": (-17, -107.5, 28, 18), "plate": (-14, -146, 28, 18),
                      "dep": (-16, -61.6, 32, 26), "leg": (-16, -47.6, 32, 26), "cap": (-11, -154.5, 22, 22), "drR": (12, -76, 22, 24), "drL": (-34, -76, 22, 24), "cam": (-13, -31, 26, 26), "diode": (-dy - 10, -(dx + 11), 22, 22)}[vw], s)
    return V, Q
def panel_of(w, p):
    x, y, z = p
    if w["way"] == "bench" or w["n"] == 16: return "upper" if z >= 8 else "lower"
    if w["way"] == "cam": return "lower" if x > 58.4 and z > 1.6 else "frame"
    return "upper" if z >= 8 and 58 < x < 156 and abs(y) < 11 else "frame"
def pieces(D, O):
    """each wire cut into the pieces that lie on the lower tray, the upper tray and in the frame: {n: [(panel, [(u, v)])]}, and the places where it changes over"""
    from shapely.geometry import LineString
    R, X = {}, {}
    for n, w in D["wires"].items():
        P = [list(p) for p in D["draw"][n]]
        if w["b"][0] in ("chg", "loop"): P = [p for p in P if p[0] < 146] + [[157, -6.5 if w["b"][0] == "chg" else 6.5, -12]]
        if w["a"][0] == "loop": P = [[157, 6.5, -12]] + [p for i, p in enumerate(P) if not (p[0] > 146 and i < 25)]
        L = [[panel_of(w, P[0]), [P[0]]]]
        for p in P[1:]:
            q = panel_of(w, p)
            if q != L[-1][0]:
                a = L[-1][1][-1]; c = a if p is P[-1] else min((a, p), key=lambda t: abs(t[2] - 8.0))                       # it changes over at the point nearer to the upper tray's underside
                if c is p: L[-1][1].append(p)
                L.append([q, [c] + ([p] if c is a else [])])
            else: L[-1][1].append(p)
        i = 1                                                                                          # a hop of a few mm over the limit is no change of tray
        while i < len(L):
            if len(L) > 2 and 0 < i < len(L) - 1 and length(L[i][1]) < 4 and L[i - 1][0] == L[i + 1][0]: L[i - 1][1] += L[i][1] + L[i + 1][1]; del L[i:i + 2]
            else: i += 1
        out = []
        for i, (q, S) in enumerate(L):
            uv = [(-p[1], -p[0]) for p in S]
            for e, k in ((w["a"], 0), (w["b"], -1)):                                                    # the end on the drawn pad
                if (i == 0 and k == 0) or (i == len(L) - 1 and k == -1):
                    pan, u, v, _ = O[e]; assert pan == q, (n, e, pan, q)
                    if math.dist(uv[k], (u, v)) > 1.5: uv = [(u, v)] + uv[(1 if k == 0 and e[0] in ("bms", "plate") else 0):] if k == 0 else uv[:(-1 if e[0] in ("bms", "plate") else None)] + [(u, v)]
                    else: uv[k] = (u, v)
            if len(uv) > 1: uv = list(LineString(uv).simplify(0.12).coords)
            out.append((q, uv))
        R[n] = out; X[n] = [(out[i][1][-1], out[i][0], out[i + 1][0]) for i in range(len(out) - 1)]
    return R, X
def frame_outline(D):
    """the frame, cut level through the middle of the cells"""
    import numpy as np, trimesh
    z = np.load(f"{D['OUT']}/frame.npz"); m = trimesh.Trimesh(z["v"], z["f"], process=True); s = m.section(plane_origin=[0, 0, -3], plane_normal=[0, 0, 1]); p, T = s.to_2D(); d = ""
    for g in p.polygons_full:
        g = g.simplify(0.12)
        for ring in [g.exterior, *g.interiors]:
            c = np.array(ring.coords); c = (T @ np.c_[c, np.zeros(len(c)), np.ones(len(c))].T).T; d += "M" + "L".join(f"{f1(-b)} {f1(-a)}" for a, b in c[:, :2]) + "Z"
    return f'<path class="fr" fill-rule="evenodd" d="{d}"/>'
def swire(id_, uv, col, pan, more=""):
    """one piece of a wire: glow, casing, colour (red/white: white dashes on red)"""
    d = "M" + "L".join(f"{f1(a + CX[pan])} {f1(b + K)}" for a, b in uv); u = lambda c, more="": f'<use href="#{id_}" class="{c}"{more}/>'
    return f'<g class="w" id="g{id_}" data-p="{pan}"{more}><path id="{id_}" d="{d}"/>' + u("h") + u("c") + u("k", f' stroke="{COL[col]}"') + (u("s") if col == "red/white" else "") + "</g>"
def the_map(D, O, R, X):
    s = ""; G = {"lower": LOWER, "upper": UPPER, "frame": ("cam", "leg", "dep", "spring", "strip", "plate", "bms", "cap", "loop", "chg", "drL", "drR")}
    for pan, devs in G.items():
        t = f'<g class="panel" id="pl-{pan}" transform="translate({f1(CX[pan])} {f1(K)})">'
        if pan in TRAY:
            x0, x1, hy = TRAY[pan]; t += rect(-hy, -x1, 2 * hy, x1 - x0, .8, "tray"); W2 = [D["B"]["WIN"]] + ([D["B"]["WIN2"]] if pan == "upper" else [])
            for a, b, y0, y1 in W2: t += "".join(rect(-y1 if k > 0 else y0, -b, y1 - y0, b - a, .6, "win") for k in (1, -1))
            t += text(0, -x1 - 6, {"lower": "Lower tray", "upper": "Upper tray"}[pan], "pt")
        else:
            t += D["frame_svg"] + "".join(f'<g class="cell">{rect(-9.3, -b, 18.6, b - a, 1.5)}{rect(-3, -b - .9, 6, .9, .2)}{text(0, -(a + b) / 2 + 1, nm, "bn")}{text(0, -b + 4.5, "+", "bn")}{text(0, -a - 2, "-", "bn")}</g>' for a, b, nm in ((62.6, 98.4, "cell 1"), (100.0, 135.6, "cell 2")))
            t += text(0, -185, "Frame, trays off", "pt")
        x0 = TRAY[pan][0] if pan in TRAY else 0
        t += text(0, -x0 + (6.5 if pan in TRAY else 5), "nose", "cp") + ("" if pan == "frame" else text(-11, -x0 + 6.5, "LEFT", "cp") + text(11, -x0 + 6.5, "RIGHT", "cp"))
        for d in devs:
            E = [e for e in O if e[0] == d and O[e][0] == pan]; t += f'<g class="dv" id="d-{d}">{art(D, d)}'
            u, v = {"xiao": (0, -139), "drv1": (0, -88.6), "drv2": (0, -110.1), "ina": (1.5, -120.2), "bno": (1.5, -133), "mp": (0, -70.5), "vtx": (0.6, -66), "bms": (-28.4, -88), "chg": (9.5, -174.2), "loop": (-8.7, -174.2), "spring": (0, 0), "strip": (0, 0), "plate": (0, 0), "dep": (-14.5, -52.5), "leg": (-14.5, -35.5), "cap": (-10.5, -145), "drR": (31, -76), "drL": (-31, -76), "cam": (0, -11), "diode": (0, 0)}[d]
            nm = DEV[d]["short"].split("|")
            if (u, v) != (0, 0): t += "".join(text(u, v, x, "bn", {"bms": "end", "dep": "end", "leg": "end", "cap": "end", "drR": "start", "drL": "end"}.get(d, "middle"), f' dy="{f1((i - (len(nm) - 1) / 2) * 1.05)}em"') for i, x in enumerate(nm))
            for e in E: t += padmark(D, O, e)
            t += "</g>"
        # the labels, outside, with a thin line to the pad; at least 2.4 apart
        for side, k in (("L", -1), ("R", 1)):
            E = sorted((O[e][2], e) for e in O if O[e][0] == pan and O[e][3] == side and e[0] != "diode"); ys = [v for v, _ in E]
            for i in range(1, len(ys)): ys[i] = max(ys[i], ys[i - 1] + 2.4)
            for (v, e), y in zip(E, ys):
                base = 13.2 if pan in TRAY else 15.4; free = e not in D["used"]; nm = {"spring": "front spring", "strip": "metal strip", "plate": "rear plate"}.get(e[0], lab(e)); u = O[e][1]
                t += f'<g class="lbl{" free" if free else ""}" data-of="{esc(pid(e))}"><path class="ld" d="M{f1(u + k * 1.0)} {f1(v)}L{f1(k * (base - .5))} {f1(y)}"/>' + text(k * base, y + .7, nm, "", "end" if k < 0 else "start") + "</g>"
        if pan == "upper": t += "".join(f'<g class="lbl dio" data-of="{esc(pid(e))}"><path class="ld" d="M{f1(O[e][1] + 1)} {f1(O[e][2])}L20.5 {f1(O[e][2])}"/>' + text(21, O[e][2] + .7, lab(e), "", "start") + "</g>" for e in O if e[0] == "diode")
        for e in O:
            if O[e][0] == pan and O[e][3] in "UD": _, u, v, sd = O[e]; t += f'<g class="lbl" data-of="{esc(pid(e))}">' + text(u + {"+": -.5, "video": .5}.get(e[1], 0) * (e[0] == "cam"), v + ({"U": -2.0, "D": 3.6}[sd] if e[0] not in ("chg", "loop") else -3.2) - (2.0 if e[1] in ("B+", "-") and e[0] in ("bms", "cam") else 0), lab(e) if e[0] not in ("chg", "loop") else e[1], "", {"+": "start", "video": "end"}.get(e[1], "middle") if e[0] == "cam" else "middle") + "</g>"
        s += t + "</g>"
    for n, L in R.items():
        for i, (pan, uv) in enumerate(L): s += swire(f"p{n}{'abc'[i]}", uv, D["wires"][n]["col"], pan, ' data-b="1"' if "bms" in (D["wires"][n]["a"][0], D["wires"][n]["b"][0]) else "")
    return s
def boxes(D, O, R, X, S):
    """for every wire page: the pieces that show, the rings where it changes trays, the part of the drawing that is shown first"""
    for s in S:
        n = s["n"]; L = R[n]; here = {O[x["e"]][0] for x in s["ends"] if x["role"] != "later"}; full = not any(x["role"] == "later" for x in s["ends"])
        s["show"] = [f"p{n}{'abc'[i]}" for i, (pan, _) in enumerate(L) if full or pan in here]
        s["rings"] = [[round(CX[p] + u, 2), round(K + v, 2), 1 if full else 0] for (u, v), a, b in X[n] for p in (a, b) if full or p in here]
        P = [(CX[pan] + u, K + v) for pan, uv in L if full or pan in here for u, v in uv]; E = [(x["e"], O[x["e"]]) for x in s["ends"] if x["role"] != "later"]; pans = {q for q, _ in L if full or q in here}; w_ = 60.0
        for _ in range(3):                                                                             # the labels have a fixed size on the screen (about 350 dots wide on a phone): room for them
            Z = list(P); mm = w_ / 350.0
            for e, (pan, u, v, sd) in E: t = len({"spring": "front spring", "strip": "metal strip", "plate": "rear plate"}.get(e[0], lab(e))) * 10.0 * mm + (21 if e[0] == "diode" else 13.2 if pan in TRAY else 15.4); Z += [(CX[pan] + (-t if sd == "L" else t), K + v)] if sd in "LR" else [(CX[pan] + u - 5 * mm * len(lab(e)), K + v + (-9 if sd == "U" else 7)), (CX[pan] + u + 5 * mm * len(lab(e)), K + v)]
            a, b, c, d = min(p[0] for p in Z) - 2.5, min(p[1] for p in Z) - 3.5, max(p[0] for p in Z) + 2.5, max(p[1] for p in Z) + 3.5
            for pan in pans:                                                                           # always the whole width of the tray, and enough of the frame to know where you are
                h = 14 if pan in TRAY else 24; a = min(a, CX[pan] - h - (4 if any(e[0] == "diode" for e, _ in E) else 0)); c = max(c, CX[pan] + h)
            w_ = c - a
        if d - b < 36: m = (b + d) / 2; b, d = m - 18, m + 18
        s["box"] = [round(t, 1) for t in (a, b, c - a, d - b)]; s["pans"] = [p for p in ("lower", "upper", "frame") if any(q == p for q, _ in L if full or q in here)]

# ------------------------------------------------------------------ 5. the pages that are not a wire: start, tests, stop pages
def m_(mode, a, b, must, note="", red=0): return dict(mode=mode, a=a, b=b, must=must, note=note, red=red)
def sec(h, kind, items): return dict(h=h, k=kind, i=items)
def off_order(live):
    """how to take the power away, in this order, first on every stop page"""
    rule("Battery unplugged (power loop plug out), USB unplugged.", "")
    return sec("First: all power away, in this order", "ticks", ["The big battery is unplugged. It lies away from the dart.", "The loop plug is <b>out</b> of the dart's tail.", "The USB cable is out."])
def wire_list(ws): return '<div class="wl">' + "".join(f'<div><svg viewBox="0 0 44 14"><path d="M1 7H43" stroke="#111" stroke-width="9"/><path d="M2 7H42" stroke="{COL[w["col"]]}" stroke-width="7"/>' + ('<path d="M2 7H42" stroke="#fff" stroke-width="7" stroke-dasharray="6 6"/>' if w["col"] == "red/white" else "") + f'</svg><span><b>{w["n"]}</b> {w["col"]}, {w["len"]} mm</span></div>' for w in ws) + "</div>"
VIDEO = ("more than 20 ohms, or OL.", "On most video senders it is about 75 ohms: a part inside the board. Near 0 is a bridge of solder.")
PLASTIC = "<b>Plastic test body: never a battery cell.</b> A hard landing opens its battery contact."
NEWKEY = ("The ON plug sits in its printed <b>key</b>: cut the plug's wire loop once, one wire under the crossbar in the middle, one over it, soldered together behind the bar, heat shrink over the joint. No glue. Now try the key at the 3-pin socket too, also turned over: "
          "it must stop before it goes in. (The older small key with the thin tongue does not belong to this body.)")
def cover_svg(slot, w=150):
    """the round tail cover from behind, belly down: with or without the slot beside the narrow socket"""
    x = 11.5 if slot else 7.05; sl = f"H7.05V12.65H{x}V17.4" if slot else "V19.8"
    return (f'<svg viewBox="-24 -24 48 48" style="width:{w}px;max-width:44vw;height:auto" role="img"><circle cx="0" cy="0" r="21" fill="{"#5b636b" if slot else "#b9c0c8"}" stroke="#111" stroke-width=".5"/>'
            f'<path d="M-7.05 24V6.9H.8V9.4{sl}V24Z" fill="#fff" stroke="#111" stroke-width=".5"/><path d="M-24 24V20.2H24V24Z" fill="#fff"/><rect x="-6.8" y="7.3" width="5.75" height="9.9" fill="#e8e8e0" stroke="#111" stroke-width=".4"/><rect x="1.05" y="9.8" width="5.75" height="7.4" fill="#e8e8e0" stroke="#111" stroke-width=".4"/>'
            f'<rect x="-5.5" y="1.4" width="11" height="3.2" rx="1.6" fill="#fff" stroke="#111" stroke-width=".4"/><rect x="-4.8" y="-13.7" width="9.6" height="3.9" rx=".6" fill="#fff" stroke="#111" stroke-width=".4"/><circle cx="-14.85" cy="-3.4" r="1.7" fill="#fff" stroke="#111" stroke-width=".4"/><circle cx="14.85" cy="-3.4" r="1.7" fill="#fff" stroke="#111" stroke-width=".4"/>'
            + (f'<circle cx="9.3" cy="15" r="4.6" fill="none" stroke="#c00000" stroke-width=".9"/>') + '</svg>')
def which_body(new):
    """the first question, ELECTRONICS_BUILD 4.0"""
    a = "Do not go on. This page is for the body <b>with</b> the slot. For yours only the two small motors: ELECTRONICS_BUILD, section 4.0 A." if new else "Go on, up to the page &quot;Motor test&quot;. There this body ends: only the two small motors go in. " + PLASTIC
    b = "Right. This page is for your body." if new else "Do not go on. This page is for the body <b>without</b> the slot. Open the guide of round 11 (folder kedge/pack_v39)."
    if new: b = "Right, <b>if the big body is the strong black one</b> (file round11_black_3_LAST_the_body_PPA-CF). Any other plastic is the test body, also with this cover: the small plate has one with a slot. " + PLASTIC
    return sec("First question: which body do you have?", "html", ["<p>Look at the round cover at the tail, from behind, belly down. The red ring shows the place.</p>",
        f'<div style="display:flex;gap:14px;flex-wrap:wrap"><div style="flex:1 1 150px">{cover_svg(False)}<p><b>No slot: the plastic test body.</b> {a}</p></div><div style="flex:1 1 150px">{cover_svg(True)}<p><b>{"A slot, and strong black plastic: the new body" if new else "A slot: the new body (round 11)."}{" (round 11)." if new else ""}</b> {b}</p></div></div>', "<p>No tail cover yet, or not sure? Stop and ask.</p>"])
def stop_pages(D):
    Q = rules(); fw = re.search(r'FW_VERSION = "kedge-dart-v([\d.]+)"', read(LOGIC)).group(1); n_ = len(D["wires"]); T = {}
    pin = lambda k, s: f"pin <b>{k}</b> {s}".strip()
    asleep = "0 volts: the battery board sleeps. Tap &quot;What if&quot; below."
    vid = lambda a, b: m_("OHM", a, b, VIDEO[0], VIDEO[1])
    OC = ", ".join(map(str, over_cells(D)[:-1])) + f" and {over_cells(D)[-1]}"; ST = run_steps(); c = "of the charging socket"; l = "of the loop socket"
    T["loose"] = dict(title="Test the loose boards", kind="check", s=[
        sec("", "p", ["Do this before you solder anything. A bad board is easy to change now."]),
        sec("Look and measure", "ticks", [
            m_("LOOK", "", "", "The large resistor on the current sensor says <b>R100</b>.", rule("The large resistor must read R100", "Another number: do not use this board.")),
            m_("BEEP", "<b>VIN+</b> on the current sensor", "<b>VIN-</b> on the current sensor", "beep", "That is the large resistor. These two must beep."),
            m_("OHM", "<b>SLP</b> on motor driver one", "<b>VIN</b> on motor driver one", "10 000 ohms or more, or OL.", rule("It must read 10 kilohm or more, or `OL`. Less means it is tied to the motor supply on this board: do not connect 3V3 to it.", "Less: STOP. Then 3.3 volts must never go to this pad. Use another board.")),
            m_("OHM", "<b>SLP</b> on motor driver two", "<b>VIN</b> on motor driver two", "10 000 ohms or more, or OL.", "Do not use beep here. Beep only finds a very low number."),
            m_("BEEP", "<b>VIN</b> on each motor driver", "<b>GND</b> on the same board", "silent", "A short chirp is fine."),
            m_("BEEP", "<b>IN+</b> on the voltage converter", "<b>IN-</b>", "silent", "A short chirp is fine."), m_("BEEP", "<b>OUT+</b> on the voltage converter", "<b>OUT-</b>", "silent", "A short chirp is fine."),
            m_("BEEP", "<b>P+</b> on the battery board", "<b>P-</b>", "silent"), m_("BEEP", "<b>B-</b> on the battery board", "<b>P-</b>", "silent", "A weak beep in one direction only is fine: a part inside the board."),
            m_("DIODE", "the <b>end WITHOUT the stripe</b> of the diode", "the <b>STRIPED end</b> of the diode", "0.15 to 0.45 volts.", "Then swap the probes: OL.", 1),
            m_("VOLT", "the button of a battery cell", "its flat end", "3.0 to 4.2 volts, both cells.", "Charge both cells now, in their own charger, until they are the same within 0.05 volts.", 1)])])
    T["five"] = dict(title="Set the voltage converter to 5.04 volts", kind="check", bat="IN and OUT", s=[
        sec("", "p", ["You have two of these boards. One goes into the dart: it makes <b>5.04 volts</b>. The other stays on the table as a helper: it makes <b>8.0 volts</b>. Set the helper first. The steps are the same."]),
        sec("", "warn", [rule("MP1584 set to 5.04 V before anything is connected to it.", "Set the 5.04 volts <b>before</b> anything else is joined to this board. Too much voltage kills the small computer and the video sender.")]),
        sec("Do", "steps", ["Big battery <b>out</b>. Take the battery lead that has a fuse in it.", "First the lead alone. Hold its two bare ends apart. Battery in. Meter on volts, red probe on the red wire, black probe on the black wire: 9 to 12.6 volts, <b>no minus sign</b>. Battery <b>out</b>. The wrong way round, the lead kills the board at once.", "Clip or solder its red wire to <b>IN+</b> and its black wire to <b>IN-</b>. Nothing on OUT+ and OUT-.", "Meter on beep: IN+ to IN- must be silent.", "Meter on volts. Clip red on <b>OUT+</b>, black on <b>OUT-</b>. Hands away.", "Plug the big battery in.",
            "Turn the tiny brass screw slowly until the meter shows the right number. It can take many turns.", "Battery <b>out</b>. Put tape on the board and write the number on it: <b>8.0</b> on the helper, <b>5.04</b> on the dart's board.", "Take the battery lead off the 5.04 board. A drop of nail varnish on its brass screw. Dry? Measure once more."]),
        sec("Measure", "ticks", [m_("VOLT", "<b>OUT+</b> on the helper", "<b>OUT-</b>", "8.0 volts", "", 1), m_("VOLT", "<b>OUT+</b> on the dart's converter", "<b>OUT-</b>", "5.00 to 5.08 volts, no minus sign.", "", 1),
            m_("BEEP", "<b>IN-</b> on the dart's converter, battery out", "<b>OUT-</b>", "beep", rule("Check it with the meter first: IN- beeps to OUT-. If it does not on your board, wire 13 comes from IN- instead.", "Silent? Then write on the tape: wire 13 goes to IN-, 100 mm long.")), "The big battery is unplugged again."])])
    T["prog"] = dict(title="Program the small computer", kind="check", usb="IN", s=[
        sec("", "p", ["Do this while the small computer is still alone, with nothing soldered to it. Then you know that it works."]),
        sec("Do", "steps", ["Click the small flat antenna onto the small computer.", "Plug the USB cable in. Load the dart program.", "Open the Serial Monitor. Set it to 115200.", "Press the small button marked R once."]),
        sec("Look", "ticks", [f"It writes <b>KEDGE v{fw} (v37) ready.</b> (A higher number is fine.)", "You type <b>z</b>. It writes <b>0 device(s)</b>.", "Your phone sees the WiFi <b>KEDGE</b>.", "The USB cable is out again."])])
    T["spin"] = dict(title="Do the four motors turn?", kind="check", bat="IN for one second", s=[
        sec("Do", "steps", ["Use the helper converter (8.0 volts). Big battery out.", "Clip its OUT+ and OUT- to the two wires of one motor. The drill motors: clip on their two metal tabs.", "Battery in for <b>one second</b>. The motor turns. Battery out.", "The same with the next motor."]),
        sec("Look and measure", "ticks", ["The two small motors with the shaft across turn smoothly.", "The two long drill motors turn smoothly.", m_("OHM", "one tab of a drill motor", "its other tab", "10 to 40 ohms. Never 0.0, never OL.", "Both drill motors."), "Nothing stands more than <b>1.5 mm</b> above the back of the two small motors.", "The big battery is unplugged."])] + ([] if D["new"] else [
        sec("Plastic test body: this is the last page for it", "warn", [PLASTIC, "Put the two small motors into the body, as the building pictures show. Nothing on their shafts, only a pen dot on the end, so that you see it turn. Lay a finger on top of the motor that lowers the drills.",
            "Which way do they turn? Red clip on the red wire, black clip on the black wire, battery in for <b>one second</b>. Look from the dart's left side, its nose to your right. Wires 39 and 40: the shaft turns <b>anticlockwise</b>. Wires 41 and 42: <b>clockwise</b>. The other way round? Swap the two number labels of that motor.",
            "Then tape on the four bare wire ends. Stop here. The motors move to the new body later, with their wires. Do not wire the two trays for this body: eight wires run through the upper tray, the boards could not move."])]))
    T["places"] = dict(title="Sockets, motors and capacitor into their places", kind="check", s=[
        sec("", "p", [f"No battery cell yet. {Q['late']}"]),
        sec("Do", "steps", [f"The building pictures show this, steps {ST['legn20']}, {ST['deployn20']} and {ST['jst']}.", "Battery board into its place on the left, standing on its long edge.", "The two small motors into the frame. Their wires go up behind the leg motor's holder and come out on the right. They wait at the front with wires 8 and 12.",
            *(["The spring from above into the round pocket in the front wall: flat side first, its wire up and out to the <b>left</b>. Its thin end stands through the hole of the <b>soft collar</b>, the collar's higher side up. Never leave the collar out.", "The <b>soft bridge</b> into the pocket in the rear wall: its two legs to the wall, the open side of its raised edge up. The flat plate lies on it, between the raised edges.", "Wire 3 has a loose bow. Push the plate 1 mm to the tail with a fingernail: it comes back by itself."] if D["new"] else []),
            "Both white sockets into their square holes, from the tail: pins first, the side with the two slots toward the middle. Push until 1 mm still stands out.", "Capacitor into its round cup. Its two wires go out to the <b>right</b>, past the block with the two round holes, and hang out of the tail.", f"Keep the long place for the cells free. Wires {OC} will lie on top of the cells: for now push them out to the walls.", "Paint the loop plug and the 2-pin socket the same bright colour (nail varnish, pen)."]),
        sec("Measure the frame, no cell is in", "ticks", [m_("BEEP", "the front spring", "<b>B-</b> on the battery board, then " + pin(1, c), "beep"), m_("BEEP", "the thin metal strip", "<b>BM</b> on the battery board, then " + pin(2, c), "beep"), m_("BEEP", "the rear plate", "<b>B+</b> on the battery board, then " + pin(3, c), "beep"),
            m_("BEEP", pin(1, c), pin(2, "") + ", then " + pin(3, ""), "silent"), m_("BEEP", pin(2, c), pin(3, c), "silent"), m_("BEEP", "<b>P+</b> on the battery board", pin(1, l), "beep"), m_("BEEP", pin(2, l), "the free end of wire <b>8</b>", "beep"), m_("BEEP", "<b>P-</b> on the battery board", "the free end of wire <b>12</b>", "beep"),
            m_("BEEP", pin(1, c), "the free end of wire <b>12</b>", "silent", "It beeps both ways? Look for solder between <b>B-</b> and <b>P-</b> on the battery board. They lie side by side. Joined, the board cannot protect the cells."),
            m_("BEEP", pin(1, l), pin(2, l), "silent", "Loop plug out. Now push the plug in: it beeps. Take the plug <b>out</b> again."), "Tape is on every free wire end: 8, 12, 39 to 42, 47, 48."]),
        sec("The wrong socket", "warn", [Q["wrong"]]), sec("", "ticks", ["I tried it, and I wrote down what happened."] + ([NEWKEY] if D["new"] else [PLUG_HANDLE] if PLUG_HANDLE else []) + ["A cap of tape or heat shrink sits on the 3-pin socket. It comes off only for charging and measuring."])])
    T["cells"] = dict(title="Before the battery cells go in", kind="stop", s=[
        off_order(0), *([] if D["new"] else [sec("Not into the plastic test body", "warn", [PLASTIC])]),
        sec("", "ticks", ["Both trays are wired and tested. They were switched on once, on the table, and all was good.", "The two cells are charged. Both show the same volts, within 0.05.", "Tape is on the free ends of wire 8 and wire 12.", "The loop plug is <b>out</b> and stays out."]),
        sec("Once more, no cell is in", "ticks", [m_("BEEP", "the front spring", pin(1, c), "beep"), m_("BEEP", "the thin metal strip", pin(2, c), "beep"), m_("BEEP", "the rear plate", pin(3, c), "beep"), m_("BEEP", pin(1, c), pin(2, "") + ", then " + pin(3, ""), "silent"), m_("BEEP", pin(2, c), pin(3, c), "silent")]),
        sec("The rim is minus", "warn", [Q["rim"]]),
        sec("Now the cells", "steps", ["On <b>each</b> cell: a ring of Kapton tape round the button, over the whole rim. Only the button stays free. Bare metal beside the button: do not use this cell.", *(["On top of the tape the <b>soft ring</b>, over the button: its corner up and to the left. The button must stand a little above the ring: feel it with a fingernail."] if D["new"] else []), f"The building pictures show the rest, steps {ST['cells']} and {ST['clamps']}.", f"The cap is on the 3-pin socket. Push wires {OC} out to the walls.", "Cell 1, the one with the better skin, from above: " + ("<b>flat end to the nose</b>. Push it forward until it touches the hard wall round the spring." if D["new"] else "<b>flat end against the spring</b> at the front."), "Then the thin metal strip behind its button. Its tab points up and to the left.", *(["Cell 2: push the rear plate back with its button, then press the front end down behind the strip. Hard to get in? A strip of clear plastic packaging in front of the plate works like a shoehorn: cell down, strip out. No metal tool."] if D["new"] else ["Cell 2 from above: its button against the rear plate."]), f"The two soft clamps, one on each side." + (" Push both cells 0.5 mm to the tail with a plastic stick, ten times: they come back by themselves. They stay away? Cells out, a slip of card (0.3 to 0.5 mm) under the two legs of the bridge." if D["new"] else "") + f" Then lay wires {OC} back on top of the cells, flat, along the walls.", "Tape over the pads of the battery board."]),
        sec("", "warn", [Q["cells"], rule("From then on the BMS and the 3-pin charge socket are live, also with the power loop plug out", "From now on the battery board is <b>always live</b>, also with the loop plug out. No beep test there any more. Only volts, as below.")]),
        sec("Measure volts, one probe after the other, carefully", "ticks", [Q["live2"], m_("VOLT", pin(3, c), pin(1, c), "7.4 to 8.4 volts, no minus sign.", rule("Before use the pack must read 7.4 to 8.4 V (3.7 to 4.2 V a cell). Under 7.4 V: charge first.", "Take the cap off for this. Under 7.4 volts: charge the cells first."), 1), m_("VOLT", pin(2, c), pin(1, c), "3.7 to 4.2 volts", "", 1), m_("VOLT", pin(3, c), pin(2, c), "3.7 to 4.2 volts", "", 1),
            m_("VOLT", pin(1, l), "the free end of wire <b>12</b>", "the same as the first number", asleep, 1), m_("VOLT", pin(2, l), "the free end of wire <b>12</b>", "0 volts", "", 1), "Tape is back on the free end of wire 12. It is live now.", "The cap is back on the 3-pin socket.", "Tape is over the pads of the battery board.", "I waited 5 minutes. Both cells are still cold. (One gets warm? Take it out at once.)"])])
    T["usb"] = dict(title="USB test: does it find both sensors?", kind="check", usb="IN", s=[
        sec("", "p", ["Only the USB cable gives power here. Nothing else is connected."]),
        sec("Before", "ticks", ["The big battery is unplugged. The trays are not joined to the frame.", m_("BEEP", "<b>3V3</b> on the small computer", "<b>GND</b> on the small computer", "silent", "A short chirp is fine. A steady beep: do not plug USB in."), m_("BEEP", "<b>5V</b> on the small computer", "<b>GND</b> on the small computer", "silent", "A short chirp is fine.")]),
        sec("Do", "steps", ["Plug the USB cable in.", "Open the Serial Monitor (115200). Type <b>z</b>."]),
        sec("Look", "ticks", [rule("Type `z`: expect `0x40` and `0x4a` (or `0x4b`).", "It writes <b>0x40</b> (the current sensor) and <b>0x4a</b> or <b>0x4b</b> (the motion sensor)."), "The USB cable is out again."])])
    CW = D["wires"]; vs = "on the video sender"; end_ = lambda n: f"the cut end of wire <b>{n}</b>"
    T["camearly"] = dict(title="The camera, later? Then three wires now", kind="check", opt=1, solder=[(20, ("vtx", "5V")), (21, ("vtx", "GND")), (22, ("vtx", "video"))],
        lead="<p><b>You may skip this page.</b> The dart works without a camera.</p><p>Do you want the camera later? Now the video sender lies open in front of you. Three wires, about 10 minutes. Later only the soft nose has to come off. Without these wires the trays must come out again.</p><div class='go'><button data-goid='p-upper'>Not sure? Skip this page</button></div>", s=[
        sec("Cut these three wires", "html", [wire_list([CW[n] for n in (20, 21, 22)]), '<p class="nt">The thinnest wire (28 AWG on the reel). They are on the cutting sheet too, with these numbers.</p>']),
        sec("Do", "steps", ["Write the number on tape on <b>both</b> ends of each wire.", "Strip 3 mm at <b>one</b> end only and tin it. The other end stays closed.",
            f"<b>{CW[20]['col'].capitalize()}</b> on <b>5V</b>, <b>{CW[21]['col']}</b> on <b>GND</b>. These two pads already hold wires 18 and 19. Put the new end on it and melt both together.", f"<b>{CW[22]['col'].capitalize()}</b> on <b>video</b>. This pad is empty: tin it first.", "Pull each wire gently. It must not move.", "Do the tests below. <b>Then</b> tape: each cut end gets its own piece. After that tape the three together.",
            "Lay them forward along the <b>left</b> edge of the tray, then across in front of the video sender to the <b>right</b>. There the three ends wait. They stick out at the front, away from everything. They never go up through the windows of the upper tray, like the other free ends."]),
        sec("", "warn", [Q["ant"] + " It stays on, also without a camera: the video sender works each time the dart is on.", "From the first power on, the orange wire carries <b>5 volts</b>. Its end must never be bare."]),
        sec("Measure", "ticks", [m_("BEEP", f"<b>5V</b> {vs}", end_(20), "beep", "Touch the copper in the middle of the cut end."), m_("BEEP", f"<b>GND</b> {vs}", end_(21), "beep"), m_("BEEP", f"<b>video</b> {vs}", end_(22), "beep"),
            m_("BEEP", f"<b>5V</b> {vs}", f"<b>GND</b> {vs}", "silent", "A short chirp is fine. A steady beep is a short."), m_("BEEP", f"<b>5V</b> {vs}", f"<b>video</b> {vs}", "silent", "A weak beep in one direction only is fine."), vid(f"<b>video</b> {vs}", f"<b>GND</b> {vs}"),
            "Each of the three cut ends has its own tape."])])
    base = "<b>IN-</b> on the voltage converter"
    T["table"] = dict(title="Before the first power, on the table", kind="stop", s=[
        off_order(1),
        sec("Measure both trays", "ticks", [m_("BEEP", "<b>IN+</b> on the voltage converter", "<b>IN-</b>", "silent", "A short chirp is fine."), m_("BEEP", "<b>OUT+</b> on the voltage converter", "<b>OUT-</b>", "silent", "A short chirp is fine."), m_("BEEP", "<b>VIN</b> on each motor driver", "<b>GND</b> on the same board", "silent", "A short chirp is fine."),
            m_("BEEP", "<b>IN+</b> on the voltage converter", "<b>VIN</b> on each motor driver", "beep"), m_("BEEP", "<b>5V</b>, then <b>3V3</b> on the small computer", "<b>GND</b> on the small computer", "silent", "A short chirp is fine."),
            m_("BEEP", base, "<b>OUT-</b> on the voltage converter, then both square <b>GND</b> pads on both motor drivers, then <b>GND</b> on the small computer", "beep", "All of them."), m_("BEEP", "<b>3V3</b> on the small computer", "<b>SLP</b> on both motor drivers", "beep"), m_("BEEP", "<b>SLP</b> on each motor driver", "<b>VIN</b> on the same board", "silent", "If it beeps: stop. 3.3 volts must never touch VIN."),
            m_("BEEP", "each pad of the small computer", "the next pad in the same row", "silent", "3V3 and GND may chirp."), m_("BEEP", "<b>BOUT1</b>, <b>BOUT2</b> on the rear motor driver", "any other pad", "silent", "They stay empty. A weak beep in one direction only is fine: a part inside the board."),
            m_("DIODE", "<b>OUT+</b> on the voltage converter", "<b>5V</b> on the small computer", "0.15 to 0.45 volts", "", 1), m_("LOOK", "", "", "On the current sensor wire <b>9</b> sits on <b>VIN+</b> and wire <b>10</b> on <b>VIN-</b>. I read the printed words and the numbers on the tape.", "No meter test can find these two swapped. Later you could only reach them with the trays out again."), "I looked at every joint with the magnifier."]),
        sec("Now power", "steps", [Q["ant"], "The trays lie on something that is not metal.", rule("Meter BUCK 8V's output once more: LiPo in, 8.0 V, LiPo out.", "The <b>helper</b> converter alone, the one with 8.0 on its tape: big battery in, OUT+ to OUT- shows <b>8.0 volts</b>, no minus sign. Battery out. More than 10 volts would kill the motor drivers.", EBUILD), "Camera wires made? Look at their three taped ends. No copper may show.", "Clip the <b>helper</b> converter (8.0 volts): its OUT+ to <b>IN+</b> on the dart's converter, its OUT- to <b>IN-</b>. Check twice.", "Meter on volts, black clip on <b>IN-</b>. Hands away.", "Big battery in. Look for 30 seconds. A light on the small computer. No smell. Nothing hot.", "Smell or heat: battery out at once."]),
        sec("Measure volts, black probe always on IN-", "ticks", [m_("VOLT", "<b>IN+</b> on the voltage converter", base, "8.0 volts", "", 1), m_("VOLT", "<b>VIN</b> on both motor drivers", base, "8.0 volts", "", 1), m_("VOLT", "<b>OUT+</b> on the voltage converter", base, "5.00 to 5.08 volts", "", 1), m_("VOLT", "<b>5V</b> on the small computer", base, "4.55 to 4.85 volts", "", 1),
            m_("VOLT", "<b>3V3</b> on the small computer, <b>SLP</b> on both motor drivers", base, "3.25 to 3.35 volts", "", 1), m_("VOLT", "<b>AIN1</b>, <b>AIN2</b> on both motor drivers", base, "0 volts", "", 1),
            "Phone: join the WiFi <b>KEDGE</b>, password <b>grappstar</b>. Open <b>http://192.168.4.1</b>. It shows <b>IDLE</b>, <b>INA219 ok</b>, <b>BNO085 ok</b>, <b>battery ok</b>.",
            "The video sender is set to its lowest power (25 mW) and to my channel, with the button on it. I wrote both down. Later I cannot reach this button.", "After 5 minutes the video sender is warm, but not too hot to touch."]),
        sec("Then", "ticks", ["The big battery is unplugged.", "All clips are off the trays."])])
    T["slide"] = dict(title="Trays into the frame", kind="check", s=[
        off_order(1),
        sec("Do", "steps", ["Pull the two racks off at the nose end. Camera wires made? Their taped ends go through the racks.", "Lay the frame's own wires forward, out of the way: 8, 12 and the four motor wires. The two capacitor wires hang out of the tail on the right.", "One layer of Kapton tape over wires 3, 4 and 6 on the cells. Then run a finger along the underside of the lower tray: no sharp point.", f"Push both trays in from the tail, together, never by force. The building pictures show it, step {ST['slidein']}.", "No wire is pinched under a tray.", "<b>Only if you made the three camera wires:</b> lay them now, before the next joints. Over the front wall on the <b>right</b>, down into the channel on the right, forward past the two motors, then through the round hole into the camera's empty place in the nose. The three taped ends wait there, behind the soft nose. Leave the camera itself out."]),
        sec("", "warn", [Q["probes"], "The cap stays on the 3-pin socket, the tape over the battery board's pads."]), sec("", "ticks", ["Both trays are in. No wire is pinched.", m_("VOLT", pin(3, c), pin(1, c), "the same volts as before", "Cap off, measure, cap on. The cells are still cold.", 1)])])
    T["meter"] = dict(title="Before the loop plug goes in for the first time", kind="stop", s=[
        off_order(1),
        sec("", "warn", [Q["probes"]]),
        sec("Measure in the dart", "ticks", [m_("BEEP", "pin <b>2</b> inside the loop socket", "<b>IN+</b> on the voltage converter", "beep"), m_("BEEP", "<b>IN+</b> on the voltage converter", "<b>IN-</b>", "silent", rule("a short chirp is a capacitor charging and is fine. A steady beep is a short: find it before power.", "A short chirp is fine. A steady beep is a short: find it first.")),
            m_("BEEP", "<b>VIN</b> on each motor driver", "<b>GND</b> on the same board", "silent", "A short chirp is fine."), m_("BEEP", "<b>5V</b> on the small computer", "<b>GND</b> on the small computer", "a short chirp, then silence", "The chirp is the capacitor."), m_("BEEP", "<b>3V3</b> on the small computer", "<b>GND</b> on the small computer", "silent", "A short chirp is fine."),
            m_("BEEP", "<b>GND</b> on the front motor driver", "<b>GND</b> on the rear motor driver, then <b>IN-</b> and <b>OUT-</b> on the voltage converter", "beep", rule("DRV#1 GND beeps to DRV#2 GND and to both minus pads of the MP1584 (IN- and OUT-).", "")),
            m_("BEEP", "<b>AOUT1</b> and <b>AOUT2</b> on the front motor driver", "<b>BOUT1</b> and <b>BOUT2</b> on the front motor driver", "silent", rule("No beep between any AOUT pad and any BOUT pad.", "No A pad may beep to a B pad.")),
            m_("BEEP", "<b>AOUT1</b>, <b>AOUT2</b>, <b>BOUT1</b>, <b>BOUT2</b> on the front motor driver", "<b>VIN</b>, then <b>GND</b> on the front motor driver", "silent", rule("No motor pad beeps steadily to VIN or GND (a weak beep one way only is the driver's internal diode, section 3.2).", "A weak beep in one direction only is fine: a part inside the board. A beep both ways is a bridge of solder.", EBUILD)),
            m_("OHM", "<b>AOUT1</b> on the front motor driver", "<b>AOUT2</b>", "20 to 60 ohms. Never 0.0."), m_("OHM", "<b>BOUT1</b> on the front motor driver", "<b>BOUT2</b>", "20 to 60 ohms. Never 0.0."),
            m_("VOLT", "pin <b>1</b> inside the loop socket", base, "7.4 to 8.4 volts, no minus sign.", asleep, 1), m_("VOLT", "pin <b>2</b> inside the loop socket", base, "0 volts", "", 1)]),
        sec("Look", "ticks", ["The capacitor's long leg (orange wire) goes to <b>5V</b>, its striped leg (black wire) to <b>GND</b>.", rule("Nothing touches the motor shafts.", "Nothing touches the shafts of the two small motors."), "The clips of the helper are gone. No bare wire end anywhere.", rule("Antenna on the VTX (it can burn out without one).", "The antenna is on the video sender.")])])
    T["plug"] = dict(title="The first time with its own battery", kind="check", plug="IN, then OUT", usb="first, then OUT", s=[
        sec("", "p", ["Go on only when every tick on the page before is set."]),
        sec("USB test first, loop plug out", "ticks", [rule("USB only, power loop plug out: the cable goes straight into the XIAO.", "USB cable in. Type <b>z</b>: it writes <b>0x40</b> and <b>0x4a</b> (or 0x4b)."), "USB cable <b>out</b>."]),
        sec("Do", "steps", [rule("Insert the power loop plug, a finger on the white socket (the tail cover holds it later, not yet; the same when you pull the plug).", "Look twice: the loop plug goes into the <b>2-pin</b> socket, the painted one. Hold this socket with two fingers. Push the plug in."), rule("Nothing moves, nothing gets warm.", "Wait 30 seconds. Nothing moves. Nothing gets warm. If something does: loop plug out."), "Phone: join the WiFi <b>KEDGE</b>, open <b>http://192.168.4.1</b>."]),
        sec("Look", "ticks", [rule("The status must show `IDLE`, `INA219 ok`, `BNO085 ok`, rail 7.4 to 8.4 V, and `battery ok` (under 7.4 V", "The page shows <b>IDLE</b>, <b>INA219 ok</b>, <b>BNO085 ok</b>, <b>battery ok</b>, and a rail of 7.4 to 8.4 volts. Under 7.4 volts: charge first.")]),
        sec("Which way do the two small motors turn?", "steps", ["Keep a finger on top of the lowering motor while it runs. It must stay down in its pocket.", "Put a pen dot on each shaft end. Look at them from the dart's <b>left</b> side."]),
        sec("", "ticks", [rule("key `1` turns the deploy stub **anticlockwise** (the drills swing down)", "Hold key <b>1</b> for one second: the shaft of the lowering motor turns <b>anticlockwise</b>."), rule("key `2` turns the leg stub **clockwise** (the leg lifts off the tail and goes over the nose).", "Hold key <b>2</b> for one second: the shaft of the leg motor turns <b>clockwise</b>."), rule("A negative current means INA219 VIN+ and VIN- are swapped", "While a motor runs, the page shows its current in <b>mA</b>, behind the volts of the rail. It is a small number <b>without a minus sign</b>.", BENCH), "Loop plug <b>out</b>, with two fingers on the white socket."]),
        sec("", "warn", [rule("Wrong way round: battery unplugged, swap that motor's two wires at its driver (39 / 40, or 41 / 42).", "Wrong way round? Loop plug out. Swap that motor's two wires at the front motor driver: 39 with 40, or 41 with 42. Then test again."), "A minus sign at the mA, or <b>INA219 MISSING</b> after a motor ran? Wires 9 and 10 are swapped. No meter test can find this. Loop plug out. The current sensor lies under the upper tray, so the trays must come out: do it as on the page &quot;Later: the camera&quot;. Then 9 on VIN<b>+</b>, 10 on VIN<b>-</b>."])])
    T["shafts"] = dict(title="Get ready for the drills", kind="check", plug="IN, then OUT", s=[
        sec("Do", "steps", [f"The building pictures show this, steps {ST['flats']} to {ST['pods']}.", "Loop plug in. Tap key <b>1</b> until the flat sides of the lowering motor's shaft ends look straight up. Tap key <b>2</b> until the leg motor's flat sides look about up.", "Loop plug <b>out</b>. Then the two round shafts.", "On both drill motors: put a pen dot on the tab of the <b>old red wire</b>. Melt the old wires off. Cut both tabs to 2 mm and fold them flat.", "Push the two new wires of each motor down through the round hole on top of the arm <b>before</b> you solder them."]),
        sec("", "ticks", ["The loop plug is <b>out</b>.", "I know which arm is left and which is right (the left one has <b>one</b> small dimple, the right one <b>two</b>)."])])
    T["drilltest"] = dict(title="Before the drills run for the first time", kind="stop", s=[
        off_order(1),
        sec("Measure", "ticks", [m_("LOOK", "", "", "AOUT1 holds red from the right drill and black from the left drill. AOUT2 holds black from the right and red from the left.", Q["swap"]), m_("OHM", "<b>AOUT1</b> on the rear motor driver", "<b>AOUT2</b>", "5 to 20 ohms. Never 0.0.", "Never 0.0: that would be a short."), m_("BEEP", "<b>AOUT1</b>, <b>AOUT2</b> on the rear motor driver", "<b>VIN</b>, then <b>GND</b> on the rear motor driver", "silent", "A weak beep in one direction only is fine: a part inside the board. A beep both ways is a bridge of solder."), m_("BEEP", "<b>BOUT1</b>, <b>BOUT2</b> on the rear motor driver", "any other pad", "silent", rule("DRV#2 BOUT1, BOUT2 and XIAO D6, D7 beep to nothing.", "They stay empty. A weak beep in one direction only is fine: a part inside the board."))]),
        sec("Now run them", "steps", ["Hands and hair away from both drills.", "Loop plug in. Phone: http://192.168.4.1. Hold key <b>3</b> for two seconds.", "Look along each drill, <b>from its motor to its tip</b>."]),
        sec("Look", "ticks", [rule("the **LEFT screw turns anticlockwise, the RIGHT screw clockwise**.", "The <b>left</b> drill turns <b>anticlockwise</b>, the <b>right</b> drill <b>clockwise</b>."), "Loop plug <b>out</b>."]),
        sec("", "warn", [rule("Both wrong and the dimples right: battery unplugged, swap the two thin wires at DRV#2 AIN1 and AIN2 (37, 38).", "Both wrong: <b>first count the dimples</b>, one = left drill, two = right. A drill fits on the wrong arm too: then change the drills, no wire. Dimples right: loop plug out, swap wires 37 and 38 at the rear motor driver."), rule("Only one wrong: battery unplugged, swap that drill's own two wires at AOUT1 / AOUT2.", "Only one wrong: loop plug out, swap the two wires of that drill at AOUT1 and AOUT2.")])])
    T["end"] = dict(title="The wiring is done", kind="check", s=[
        sec("", "p", [f"All wires but the three of the camera are in ({n_ - 3} of {n_}).", f"Go on with the building pictures, step {ST['lid']}: lid, covers, line, tail cover, leg, nose."]),
        sec("Before the covers go on", "ticks", ["The loop plug is out. USB is out.", "No wire lies where a cover slides.", "The two capacitor wires do not lie under the edge of the tail cover.", "The cap is on the 3-pin socket."]),
        sec("", "warn", ["<b>The soft nose goes on without a camera?</b> Its round window is open then. Stick a strip of tape over it from the inside, so that no dirt comes in. Camera wires made? Their three taped ends lie behind this strip, and none of them comes out."])])
    T["cam0"] = dict(title="Later: the camera", kind="check", s=[
        sec("", "p", ["Do this when everything else works. There are two ways."]),
        off_order(1), sec("Know the camera's wires", "ticks", ["Red is plus, black is minus, yellow is the picture. If your camera has other colours: read its paper first."]),
        sec("Did you make the three camera wires on the lower tray?", "html", ['<p>Pull the soft nose straight off by hand and look: three taped ends in the camera\'s place.</p><div class="go"><button data-goid="cama">Yes, they are there: the short way</button><button data-goid="camb">No wires there: the long way</button></div>'])])
    T["cama"] = dict(title="The short way: the wires are there", kind="check", un="camb", nx="cam1", solder=[(20, ("cam", "+")), (21, ("cam", "-")), (22, ("cam", "video"))], s=[
        sec("", "warn", ["Loop plug <b>out</b>. The orange wire carries 5 volts when the dart is on."]),
        sec("Do", "steps", ["The soft nose is off. The trays stay in, nothing else comes off.", "Pull the three taped ends gently out to the front.", "Cut the camera's own three wires to about 20 mm. Strip 3 mm, twist, tin.", "One wire at a time, the next tape stays on: tape off, a piece of heat shrink on the wire, strip 3 mm, twist, tin, solder. <b>20 orange to red</b>, then <b>21 black to black</b>, then <b>22 yellow to yellow</b>.",
            "Pull each wire gently. Do the tests below. Then push the heat shrink over the three joints and warm it.", "Wires and joints back through the round hole, then the camera into its place, lens to the front. The soft nose goes on after the picture test."]),
        sec("Measure at the three joints", "ticks", [m_("BEEP", pn(("cam", "+")), pn(("cam", "-")), "silent", "A short chirp is fine. A steady beep is a short."), m_("BEEP", pn(("cam", "+")), pn(("cam", "video")), "silent", "A weak beep in one direction only is fine."), vid(pn(("cam", "video")), pn(("cam", "-"))), "Heat shrink is over all three joints."])])
    T["camb"] = dict(title="The long way: the trays come out", kind="check", un="cama", s=[
        sec("", "warn", [Q["live"]]), sec("Get the trays out", "steps", ["Covers, tail cover and lid off.", "Twelve wires hold the upper tray in the frame: <b>8, 12, 39 to 48</b>. Melt their ends off the upper tray, one after the other. Put tape on each free end <b>before</b> you do the next one.", "Pull both trays out at the tail, together. Solder the three camera wires on the next three pages.", "Trays in again. Then do every page from &quot;Slide trays in&quot; to &quot;STOP: drill test&quot; once more."]),
        sec("", "ticks", ["Tape is on all twelve free ends.", "Both trays are out."])])
    T["cam1"] = dict(title="Test the picture", kind="stop", s=[
        off_order(1), sec("Look", "ticks", ["Every test at the camera's three wires was good.", "Heat shrink is over all three joints at the camera. No copper shows.", "The antenna is on the video sender. Without it, it can burn out."]),
        sec("Then", "ticks", ["Were the trays out? Then they are in again, the twelve wires are on, and I did every page from &quot;Slide trays in&quot; to &quot;STOP: drill test&quot; once more.", "Loop plug in: the receiver shows a picture.", "Loop plug <b>out</b>. Then the soft nose on, until it clicks."])])
    return T
INTRO = {   # what a part of the work is about, before its first wire
    "motors": ("The two small motors with the shaft across get their wires while they lie on the table.", ["Put a pen dot on the tab of the <b>old red wire</b>. Then melt the old wires off.", "Cut both tabs to about 2 mm. Bend them flat on the motor's back, pointing <b>outward</b>, away from the little round bump.", "Stick tape on each motor: one is the <b>lowering motor</b>, the other the <b>leg motor</b>."]),
    "frame": ("Battery board, sockets, metal contacts and capacitor. The battery cells stay out: nothing here is live. Some parts are soldered in your hand, before they go into the frame.", ["No cell is in the frame.", "The battery board lies loose on the left side.", "The three metal contacts are still in your hand.", "The black frame does not conduct: meter on the highest ohms, probes 10 mm apart on a scratched spot, <b>OL</b>. A number? Kapton tape under the front spring and under the rear plate."]),
    "lower": ("The three boards of the lower tray. Work on the table, not in the frame.", ["The current sensor's green screw block is off.", "Each board lies between its four corner marks on the lower tray, with a small loop of thin tape under it. Nothing sticks out over the long edges.", "The antenna is clicked onto the video sender."]),
    "upper": ("Now the thin wires between the two trays. The trays stand in the two racks, one over the other.", ["Both trays sit in the racks. The voltage converter is in front, the small computer at the tail with its USB socket pointing out.", "The free wire ends come up through the windows of the upper tray.", "I pulled every wire of the lower tray once. A wire that breaks down there later costs 12 joints.", "The small flat antenna lies loose beside the tray. It goes to its place only when D0 to D5 are soldered: the iron would melt it."]),
    "power": ("The thicker wires of the upper tray: motor supply, ground and 5 volts.", ["The USB cable is out.", "The voltage converter is marked 5.04."]),
    "last": ("The last eight joints, with both trays in the frame. <b>The battery cells are in. The battery board and the 3-pin socket are live</b>, also with the loop plug out. With the iron and with the probes touch only the pads that the page names.", ["The loop plug is out.", "The cap is on the 3-pin socket.", "Tape is over the pads of the battery board."]),
    "drills": ("The two long drill motors. First the motor end of each wire, on the table. Then the other end in the dart.", ["The loop plug is out."]),
}
FLOW = ["home", "need", "joint", "boards", "loose", "five", "prog", ("motors",), "spin", ("frame",), "places", ("lower",), "camearly", ("upper",), "usb", ("power",), "table", "cells", "slide", ("last",), "meter", "plug", "shafts", ("drills",), ("drills2",), "drilltest", "end", "cam0", "cama", "camb", ("camera",), "cam1"]
GROUPS = [("Start", "home need joint boards"), ("Prepare", "loose five prog"), ("Small motors", "motors spin"), ("The frame", "frame places"), ("Lower tray", "lower camearly"), ("Upper tray, thin wires", "upper usb"), ("Upper tray, power", "power table"), ("Cells, and into the frame", "cells slide last meter plug"), ("The drills", "shafts drills drills2 drilltest end"), ("Later: camera", "cam0 cama camb camera cam1")]

def pads_of(D, m):
    """the pads a test touches, read from its own words: each bold word belongs to the part that is named after it, else to the last one named"""
    names = {DEV[d]["the"]: [d] for d in DEV}; names |= {"each motor driver": ["drv1", "drv2"], "both motor drivers": ["drv1", "drv2"], "motor driver one": ["drv1"], "motor driver two": ["drv2"], "the dart's converter": ["mp"], "the helper": ["mp"], "the diode": ["diode"]}
    rx = "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r"|<b>[^<]+</b>"; out = []; last = None
    for t in (m["a"], m["b"]):
        T_ = [(names.get(x), x) for x in re.findall(rx, t)]
        for i, (dv, x) in enumerate(T_):
            if dv and any(d in ("spring", "strip", "plate") for d in dv): out += [e for e in D["pads"] if e[0] == dv[0]]; last = dv; continue
            if dv: last = dv; continue
            w = re.sub("<.*?>", "", x); own = next((d for d, _ in T_[i + 1:] if d), None) or last
            for d in own or []: out += [e for e in list(D["pads"]) + [("diode", "plain end"), ("diode", "stripe")] if e[0] == d and w in (e[1].strip(), {"plain end": "end WITHOUT the stripe", "stripe": "STRIPED end", "+": "red" * (d == "cam"), "-": "black" * (d == "cam"), "video": "yellow" * (d == "cam")}.get(e[1]))]
    return [pid(e) for e in dict.fromkeys(out)]

# ------------------------------------------------------------------ 6. the small drawings of the start pages
def S_(w, h, body, c=""): return f'<svg class="ic {c}" viewBox="0 0 {w} {h}" role="img" aria-hidden="true">{body}</svg>'
def iron(x, y, a): return f'<g transform="translate({x} {y}) rotate({a})"><path class="mt" d="M0 0L13 -2.6L22 -4.6V4.6L13 2.6Z"/><rect class="dk" x="22" y="-6.5" width="52" height="13" rx="5"/><path class="wl" d="M30 -3V3M35 -3V3M40 -3V3"/></g>'
def tin(x, y, x2, y2): return f'<path class="sd" d="M{x} {y}Q{(x + x2) / 2} {(y + y2) / 2 - 8} {x2} {y2}"/>'
def wr(x0, x1, y, col="#d3202a", w=7): return f'<path d="M{x0} {y}H{x1}" stroke="#111" stroke-width="{w + 2.4}" fill="none"/><path d="M{x0} {y}H{x1}" stroke="{col}" stroke-width="{w}" fill="none"/>'
def bare(x0, x1, y, c="cu"): return f'<path class="{c}" d="M{x0} {y - 2.6}H{x1}V{y + 2.6}H{x0}Z"/>' + ("".join(f'<path class="tl" d="M{x0 + 2 + 4 * i} {y + 2.6}L{x0 + 5 + 4 * i} {y - 2.6}"/>' for i in range(int((x1 - x0 - 3) / 4))) if c == "cu" else "")
def meter(x, y, t, s=1.0): return f'<g transform="translate({x} {y}) scale({s})"><rect class="dk" x="0" y="0" width="44" height="66" rx="6"/><rect class="sc" x="5" y="6" width="34" height="16" rx="2"/><text x="22" y="18" text-anchor="middle" class="t9">{t}</text><circle class="mt" cx="22" cy="40" r="11"/><path class="ln2" d="M22 40L28 32"/></g>'
OKM, NOM = '<path class="okm" d="M0 6L5 11L14 0"/>', '<path class="nom" d="M0 0L11 11M11 0L0 11"/>'
def six():
    P = []
    P.append(("1. Cut", "Cut the wire to the length on the page. Write its number on tape, on <b>both</b> ends.", S_(160, 104, '<rect class="ru" x="14" y="66" width="132" height="20"/>' + "".join(f'<path class="tl" d="M{14 + 6.6 * i:.1f} 66v{10 if i % 5 == 0 else 5}"/>' for i in range(21)) + wr(14, 124, 50) + '<path class="pp" d="M26 55V28H46V45H26M94 55V28H114V45H94"/><text x="36" y="41" text-anchor="middle" class="t11">25</text><text x="104" y="41" text-anchor="middle" class="t11">25</text><g transform="translate(125 50)"><path class="mt" d="M0 0L-7 -13L3 -16L6 -3Z"/><path class="mt" d="M0 0L-7 13L3 16L6 3Z"/><path class="hd" d="M4 -4Q22 -14 32 -10M4 4Q22 14 32 10"/></g><path class="dm" d="M14 94H124M14 90V98M124 90V98"/><text x="69" y="102" text-anchor="middle" class="t9 bgw">length</text>')))
    P.append(("2. Strip", "Take 3 mm of the plastic off (thick wire: 4 mm). Twist the bare strands. If the page says so, slide heat shrink on <b>now</b>.", S_(160, 104, wr(6, 100, 50, w=16) + '<rect class="dk" x="22" y="39" width="38" height="22" rx="2"/><text x="41" y="32" text-anchor="middle" class="t9">heat shrink</text><g transform="translate(100 0)"><path class="cu" d="M0 45H42V55H0Z"/>' + "".join(f'<path class="tl" d="M{3 + 7 * i} 55L{9 + 7 * i} 45"/>' for i in range(5)) + '</g><path class="dm" d="M101 72H142M101 67V77M142 67V77"/><text x="121" y="90" text-anchor="middle" class="t11">3 mm</text>')))
    P.append(("3. Tin", "Hold the iron on the bare end. Touch the <b>wire</b> with the solder. It flows in and shines.", S_(160, 104, wr(4, 78, 52, w=13) + '<path class="tn" d="M78 46.5H116Q121 52 116 57.5H78Z"/>' + iron(104, 60, 42) + tin(100, 45, 60, 8) + '<text x="42" y="18" text-anchor="middle" class="t11">solder</text><text x="118" y="100" text-anchor="end" class="t11">iron</text>')))
    P.append(("4. Solder", "Iron on pad <b>and</b> wire. Count 1. Add solder. Count 2. Solder away, then iron away. Do not move it for 3 seconds.", S_(160, 104, '<rect class="bd" x="14" y="62" width="132" height="12"/><path class="cu" d="M56 58H104V62H56ZM56 74H104V78H56ZM74 58H86V78H74Z"/><path class="tn" d="M60 58Q76 54 77 40H83Q84 54 100 58Z"/><g transform="translate(80 0)"><path d="M0 40V4" stroke="#111" stroke-width="13" fill="none"/><path d="M0 36V4" stroke="#d3202a" stroke-width="10.6" fill="none"/><path class="cu" d="M-3 36H3V86H-3Z"/></g>' + iron(70, 55, 217) + tin(94, 53, 140, 20) + '<text x="140" y="14" text-anchor="middle" class="t11">solder</text><text x="16" y="50" text-anchor="middle" class="t11">iron</text>')))
    cone = '<rect class="bd" x="0" y="50" width="44" height="8"/><rect class="cu" x="8" y="47" width="28" height="3"/>'
    P.append(("5. Look and pull", "Good: a small shiny cone. Bad: a ball, or solder that touches the next pad. Pull the wire gently. It must not move.", S_(160, 104, '<g transform="translate(4 12)">' + cone + '<path class="tn" d="M8 47Q19 43 20 26H24Q25 43 36 47Z"/><path class="cu" d="M20 8H24V26H20Z"/><g transform="translate(15 70)">' + OKM + '</g></g><g transform="translate(58 12)">' + cone + '<circle class="tn" cx="22" cy="36" r="11"/><path class="cu" d="M20 8H24V26H20Z"/><g transform="translate(17 70)">' + NOM + '</g></g><g transform="translate(112 12)"><rect class="bd" x="0" y="50" width="44" height="8"/><rect class="cu" x="3" y="47" width="15" height="3"/><rect class="cu" x="26" y="47" width="15" height="3"/><path class="tn" d="M3 47Q10 34 22 36Q34 34 41 47Z"/><path class="cu" d="M9 8H13V38H9ZM31 8H35V38H31Z"/><g transform="translate(17 70)">' + NOM + "</g></g>")))
    P.append(("6. Test", "Meter on beep. One probe on each end of the wire. It beeps: good. Then the next pads: no beep.", S_(160, 104, meter(58, 6, "beep") + wr(24, 136, 92, w=6) + bare(12, 24, 92) + bare(136, 148, 92) + '<path class="p1" d="M70 72V78Q70 84 50 84H34Q18 80 18 74V64"/><path class="p2" d="M90 72V78Q90 84 110 84H126Q142 80 142 74V64"/><path class="mt" d="M17 88L15.5 72H20.5L19 88Z"/><path class="mt" d="M141 88L139.5 72H144.5L143 88Z"/><rect x="14" y="48" width="8" height="26" rx="3" fill="#d3202a" stroke="#111"/><rect x="138" y="48" width="8" height="26" rx="3" fill="#111"/>')))
    return P
def tools():
    O = [("Soldering iron", "with a fine tip. About 340 degrees. Clean the tip often.", iron(14, 60, -28)), ("Solder", "thin, 0.5 to 0.8 mm, with flux inside.", '<ellipse class="mt" cx="50" cy="62" rx="24" ry="8"/><path class="mt" d="M26 26V62H74V26Z"/><ellipse class="mt" cx="50" cy="26" rx="24" ry="8"/><path class="tl" d="M26 34Q50 46 74 34M26 42Q50 54 74 42M26 50Q50 62 74 50"/>' + tin(74, 40, 94, 14)),
         ("Wire stripper", "with holes for very thin wire (28 to 22).", '<path class="mt" d="M50 40L38 6L48 4L54 22L60 4L70 6L58 40Z"/><circle class="mt" cx="54" cy="42" r="5"/><path class="hd" d="M50 46Q34 60 36 80M58 46Q74 60 72 80"/><circle class="wh" cx="54" cy="27" r="2.4"/>'),
         ("Small cutter", "flat side, for wire ends.", '<path class="mt" d="M52 34L40 8Q46 2 52 14Q58 2 64 8Z"/><circle class="mt" cx="52" cy="38" r="5"/><path class="hd" d="M48 42Q34 58 38 80M56 42Q70 58 66 80"/>'),
         ("Meter", "with beep, ohms and volts, and two probes.", meter(12, 8, "0.00") + '<path class="p1" d="M24 74Q24 84 60 78Q74 74 74 60"/><path class="p2" d="M44 74Q46 82 66 82Q90 80 90 60"/><rect x="71" y="34" width="7" height="26" rx="3" fill="#d3202a" stroke="#111"/><path class="mt" d="M73 34L74.5 16L76 34Z"/><rect x="87" y="34" width="7" height="26" rx="3" fill="#111"/><path class="mt" d="M89 34L90.5 16L92 34Z"/>'),
         ("Heat shrink", "thin black tubes. Hot air makes them tight.", "".join(f'<g transform="translate({x} 20)"><rect class="dk" x="0" y="5" width="{w}" height="46"/><ellipse class="mt" cx="{w / 2}" cy="5" rx="{w / 2}" ry="{w / 5}"/></g>' for x, w in ((14, 10), (36, 16), (64, 24)))),
         ("Tweezers and magnifier", "to hold and to look at every joint.", '<path class="mt" d="M10 78L36 12L40 14L22 78ZM26 78L42 14L46 16L36 78Z"/><circle class="wh2" cx="74" cy="34" r="17"/><path class="hd" d="M83 48L94 72"/>'),
         ("Tape, Kapton tape, pen", "tape for the numbers, Kapton where bare metal must not touch.", '<circle class="mt" cx="36" cy="46" r="26"/><circle class="wh" cx="36" cy="46" r="15"/><path class="pp" d="M60 58H84V72H36"/><path class="dk" d="M78 10L88 14L74 48L66 52L67 44Z"/>'),
         ("Clip leads", "short wires with a clip on each end.", '<path class="p1" d="M26 26Q50 70 80 34"/><path class="mt" d="M26 28L8 16L12 10L30 22ZM26 28L6 26L8 20L28 24Z"/><path class="mt" d="M78 32L96 18L92 12L74 26ZM78 32L98 28L96 22L76 28Z"/><path class="p2" d="M26 60Q50 94 80 66"/>'),
         ("Helper converter and battery", "the second converter board (8.0 volts), the big battery and its lead with a fuse.", '<rect class="bd" x="6" y="20" width="34" height="26"/><rect class="mt" x="13" y="26" width="12" height="12"/><circle class="mt" cx="33" cy="38" r="3.4"/><rect class="dk" x="54" y="30" width="42" height="34" rx="4"/><path class="p1" d="M54 38H40"/><path class="p2" d="M54 54Q30 58 26 46"/>')]
    return [(a, b, S_(104, 88, c)) for a, b, c in O]
MODE = {"BEEP": '<path d="M3 9h4l5-4v14l-5-4H3z" fill="currentColor"/><path d="M15 8q3 4 0 8M18 5q6 7 0 14" fill="none" stroke="currentColor" stroke-width="2"/>', "OHM": '<path d="M4 19h5v-2q-4-2-4-7q0-6 7-6t7 6q0 5-4 7v2h5" fill="none" stroke="currentColor" stroke-width="2.2"/>',
        "VOLT": '<path d="M2 5l5 14l5-14" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M14 9h9M14 14h2.2M17.5 14h2.2M21 14h2" stroke="currentColor" stroke-width="2"/>', "DIODE": '<path d="M1 12h6M17 12h6M17 5v14" stroke="currentColor" stroke-width="2.2"/><path d="M7 5v14l10-7z" fill="currentColor"/>', "LOOK": '<path d="M1 12q11-13 22 0q-11 13-22 0z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3.6" fill="currentColor"/>'}
HELP = [
    ("BEEP", "It must beep, but it does not", ["Touch the two probes together. No beep: the meter is not on beep, or its battery is empty.", "Press the probes on <b>bare metal</b>, not on plastic, tape or old flux.", "Look at the pads again. Read the printed words. Count from the end that the page names.", "Joint dull, or like a ball? Heat pad and wire again for 2 seconds and add a little solder.", "Measure at the bare wire right behind the joint. It beeps there: the joint is bad. Make it new.", "Still nothing: the wire is broken inside. Make a new one of the same length."]),
    ("SILENT", "It must be silent, but it beeps", ["One short chirp, then silence: that is a capacitor filling. Fine.", "Swap the two probes. A weak beep in one direction only is a part inside the board. Fine. A real short beeps both ways.", "Look between the two pads with the magnifier. Look for a solder bridge or one thin strand.", "Clean the iron tip. Pull it once between the two pads. Cut away loose strands.", "Still a beep: take the last wire off again and measure the board alone.", "<b>Never</b> put power on while it beeps where it must be silent."]),
    ("OHM", "The ohms are wrong", ["<b>0.0</b> on a motor: the two tabs or wires touch each other. Look and make them free.", "<b>OL</b> on a motor: one joint is open. Pull both wires gently, then solder again.", "The number jumps: turn the motor shaft a little and measure again."]),
    ("VOLT", "The volts are wrong", ["<b>A minus sign:</b> the probes are swapped, or two wires are swapped. Find out which, before you go on.", "<b>0 volts</b> at the loop socket, but the charging socket is right: the battery board sleeps. Loop plug <b>out</b>, USB <b>out</b>. Touch a 1000 ohm resistor for one second between pin 1 of the charging socket and IN- on the voltage converter (or the free end of wire 12). Measure again.", "<b>0 volts</b> at the charging socket: a cell is the wrong way round, or a contact does not touch. Take the cells out and look.", "<b>5 volts missing:</b> power out. Look at wires 9, 13, 15, 16 and at the stripe of the diode."]),
    ("DIODE", "The diode test is wrong", ["OL both ways: a joint is open.", "A low number both ways: a short. Look for a bridge.", "Right number, but with the probes swapped: the diode is the wrong way round. Take it off and turn it."]),
    ("LOOK", "Something gets hot, smells or smokes", ["Loop plug out. Big battery out. USB out. In this order.", "Do not touch the hot part. Wait 5 minutes.", "Go back to the last page with ticks and measure every line again."]),
]

# ------------------------------------------------------------------ 7. the page
# the page itself. docs/build/wire_guide_launcher.py fills the same page with the launcher's wires: what differs comes in the data (key, panels, first, h1, smp, facts, rt)
PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="color-scheme" content="light"><title>@@TITLE@@</title><meta name="claude:search" content="@@SEARCH@@">
<style>
:root{--a:#ffbf00;--al:#fff4cf;--g:#6a6a6a;--l:#d6d6d6}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:#000;font:17px/1.42 Arial,"Liberation Sans",Helvetica,sans-serif}
button{font:inherit;color:#000;background:#fff;border:2px solid #000;border-radius:8px;cursor:pointer;touch-action:manipulation}button:disabled{color:#999;border-color:#bbb;cursor:default}
button:focus-visible,label:focus-within,[tabindex]:focus-visible{outline:3px solid var(--a);outline-offset:2px}h1,h2,h3,p,ul,ol{margin:0;padding:0}
header{position:sticky;top:0;z-index:20;background:#fff;border-bottom:1px solid #000;padding-top:env(safe-area-inset-top)}.hd{display:flex;align-items:center;gap:10px;padding:7px 12px;max-width:1400px;margin:auto}.hd button{padding:6px 12px;min-height:42px;font-weight:bold}.hd .t{flex:1;min-width:0;font-size:15px;line-height:1.25}.hd .t b{display:block;font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar{height:7px;background:#e6e6e6}.bar i{display:block;height:100%;background:#000;width:0}
footer{position:fixed;left:0;right:0;bottom:0;z-index:20;background:#fff;border-top:1px solid #000;padding:8px 10px calc(8px + env(safe-area-inset-bottom))}footer div{display:flex;gap:8px;max-width:1400px;margin:auto}footer button{min-height:54px;font-weight:bold;font-size:18px}#back{flex:0 0 25%}#what{flex:1;font-size:15px;line-height:1.15;border-width:1px;font-weight:normal}#next{flex:0 0 32%;background:#000;color:#fff}#next:disabled{background:#eee;color:#888;border-color:#bbb}
main{max-width:1400px;margin:auto;padding:10px 12px 104px;display:flex;flex-direction:column;gap:14px}
.st{display:flex;flex-wrap:wrap;gap:5px;font-size:13.5px}.st span{border:1px solid #000;border-radius:99px;padding:2px 8px;white-space:nowrap}.st span.on{background:var(--a);font-weight:bold}
h1{font-size:27px;line-height:1.15}h1 small{font-size:18px;font-weight:normal}h2{font-size:19px;margin:0 0 6px}
.wh{display:flex;flex-direction:column;gap:8px}.facts{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:17px}.facts b{font-size:19px}.facts span{white-space:nowrap}.smp{width:100%;height:46px;display:block}
.stop{background:var(--a);border:3px solid #000;border-radius:10px;padding:12px 14px}.stop .s{font-size:38px;font-weight:bold;line-height:1;letter-spacing:.06em}
#ends{display:grid;grid-template-columns:1fr 1fr;gap:8px}.end{border:2px solid #000;border-radius:10px;overflow:hidden;background:#fff;text-align:left;padding:0;display:flex;flex-direction:column;cursor:zoom-in;font-weight:normal}.end .r{background:#000;color:#fff;font-weight:bold;font-size:14.5px;padding:4px 8px;line-height:1.2}.end.now .r{background:var(--a);color:#000}.end svg{display:block;width:100%;height:auto}.end .x{padding:4px 8px 8px;font-size:14.5px;line-height:1.3}.end .x b{font-size:17px;display:block}.end .x i{font-style:normal;color:var(--g);display:block}.end.later,.end.done{border-color:#999}.end.later .r,.end.done .r{background:#ddd;color:#000}.end.later svg,.end.done svg{opacity:.55}.end.big{grid-column:1/-1;cursor:zoom-out}
#mapc{border:1px solid #000;border-radius:10px;position:relative;overflow:hidden;background:#fff}#mapc .cap{padding:6px 10px;font-size:14.5px;border-bottom:1px solid var(--l)}#map{display:block;width:100%;height:min(56vh,430px);touch-action:pan-y;cursor:grab}#mapc.z #map{touch-action:none}#mapc .bt{display:flex;gap:6px;padding:6px 8px;border-top:1px solid var(--l)}#mapc .bt #zb{margin-left:auto}#mapc .bt button{min-width:44px;height:44px;font-weight:bold;font-size:19px;padding:0 10px}#mapc .bt button.wt{font-size:15px}
#mapc.full{position:fixed;inset:0;z-index:40;border:0;border-radius:0;display:flex;flex-direction:column}#mapc.full #map{flex:1;height:auto;touch-action:none}#mapc.full .bt{padding-bottom:calc(8px + env(safe-area-inset-bottom))}
#body{display:flex;flex-direction:column;gap:18px}#body section{min-width:0}ol.do{list-style:none;counter-reset:n}ol.do li{counter-increment:n;position:relative;padding:5px 0 5px 40px;min-height:36px}ol.do li:before{content:counter(n);position:absolute;left:0;top:4px;width:28px;height:28px;border:2px solid #000;border-radius:50%;text-align:center;line-height:24px;font-weight:bold;font-size:15px}
ul.pl{list-style:none}ul.pl li{padding:3px 0 3px 18px;position:relative}ul.pl li:before{content:"";position:absolute;left:3px;top:13px;width:7px;height:7px;background:#000}
.warn{border:2px solid #000;border-left:14px solid var(--a);border-radius:8px;padding:8px 12px;display:flex;flex-direction:column;gap:8px}
.tk{display:flex;gap:12px;align-items:flex-start;border:1px solid #000;border-radius:8px;padding:10px;margin-top:8px;cursor:pointer;position:relative}.tk input{appearance:none;-webkit-appearance:none;margin:0;flex:0 0 32px;height:32px;border:2px solid #000;border-radius:6px;background:#fff;cursor:pointer}.tk input:checked{background:#000 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M5 13l5 5L19 7' fill='none' stroke='%23ffbf00' stroke-width='4'/%3E%3C/svg%3E") center/26px no-repeat}.tk>div{flex:1;min-width:0;padding-top:3px}.tk.ok{background:#f3f3f3}
.md{display:flex;align-items:center;gap:7px;font-size:14.5px;font-weight:bold}.md svg{width:21px;height:21px;flex:none}.pr{display:grid;grid-template-columns:22px 1fr;gap:3px 7px;margin:5px 0}.pr u{width:15px;height:15px;border-radius:50%;border:2px solid #000;margin-top:4px;text-decoration:none}.pr u.r{background:#d3202a}.pr u.b{background:#111}
.must{display:inline-block;border:2px solid #000;border-radius:6px;padding:2px 9px;font-weight:bold}.must.beep{background:#000;color:#fff}.sm{border-width:1px;font-size:14.5px;padding:5px 10px;min-height:36px;margin-top:8px;display:block}.sv{display:grid;grid-template-columns:1fr 1fr;gap:6px}.sv:not(:empty){margin-top:8px}.sv svg{width:100%;height:auto;border:1px solid var(--l);border-radius:6px}.nt{font-size:15px;color:#333;margin-top:4px}
.six{display:grid;grid-template-columns:1fr;gap:12px}.six>div,.tl_>div{border:1px solid #000;border-radius:10px;padding:10px}.six h3{font-size:18px}.six svg{width:100%;max-height:230px;display:block}.tl_{display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:15px;line-height:1.3}.tl_ svg{width:100%;height:96px;display:block;margin-bottom:4px}.tl_ b{display:block;font-size:16px}
.go{display:flex;flex-direction:column;gap:10px}.go button{padding:14px;font-size:20px;font-weight:bold;min-height:60px}.go button.p{background:#000;color:#fff}
.wl{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:4px 14px}.wl div{display:flex;align-items:center;gap:8px;white-space:nowrap}.wl svg{width:44px;height:14px;flex:none}
#menu,#help{position:fixed;inset:0;z-index:50;background:#fff;overflow:auto;padding:12px 14px 40px;display:none}#menu.o,#help.o{display:block}.ov{max-width:900px;margin:auto}.ov .c{position:sticky;top:0;background:#fff;display:flex;justify-content:space-between;align-items:center;padding:6px 0 10px;z-index:2}.ov .c button{padding:10px 18px;font-weight:bold}#menu h2{margin:16px 0 6px}.ml{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px}.ml button{border-width:1px;padding:8px 10px;text-align:left;min-height:46px;font-size:15px;line-height:1.2;display:flex;gap:8px;align-items:center}.ml button.cur{border-width:3px}.ml button.stp{background:var(--a);font-weight:bold}.ml i{flex:none;width:18px;height:18px;border:2px solid #000;border-radius:4px;background:#fff}.ml .ok i{background:#000}.ml .half i{background:linear-gradient(135deg,#000 50%,#fff 50%)}
details{border:1px solid #000;border-radius:8px;margin-top:8px}summary{padding:12px;font-weight:bold;cursor:pointer}details ol{padding:0 12px 12px}
code{font:15px/1.35 Menlo,Consolas,"Liberation Mono",monospace;overflow-wrap:anywhere;background:#f1f1f1;padding:1px 4px;border-radius:4px}.lnk{border:0;text-decoration:underline;padding:4px 6px;min-height:44px}
/* drawings */
svg text{font-family:Arial,"Liberation Sans",Helvetica,sans-serif}.pcb{fill:#f4f4f4;stroke:#222;stroke-width:.2}.metal,.plug{fill:#dcdcdc;stroke:#222;stroke-width:.15}.metal2{fill:#e9e9e9;stroke:#777;stroke-width:.1}.chip,.chipc{fill:#4a4a4a}.onchip{fill:#fff;font-size:1.8px}.hole,.win{fill:#fff;stroke:#222;stroke-width:.12}.pad{fill:#cfcfcf;stroke:#222;stroke-width:.14}.tray{fill:#fbfbfb;stroke:#000;stroke-width:.25}.fr{fill:#ececec;stroke:#aaa;stroke-width:.12}.cell rect{fill:#fff;stroke:#777;stroke-width:.2}#map.nc .cell rect{fill:none;stroke-dasharray:.9 .9;stroke:#aaa}#map.nc .cell .bn{fill:#999;font-weight:normal}.ld{stroke:#b5b5b5;stroke-width:.1;fill:none}.ln{fill:none;stroke:#222;stroke-width:.2}.band,.stripe{fill:#cfcfcf}.lead{stroke:#666;stroke-width:.5;fill:none}
.lb{font-size:2.050px}.free{fill:#9a9a9a}.lbl text{font-size:1.8px}#map.far .lbl text,#map.far .ld{display:none}.bn{font-size:max(1.5px,calc(var(--u)*12.5px));font-weight:bold;paint-order:stroke;stroke:#fff;stroke-width:calc(var(--u)*3px);stroke-linejoin:round}.pt{font-size:calc(var(--u)*17px);font-weight:bold}.cp{font-size:calc(var(--u)*12.5px);fill:#444}
.w{display:none}.w>path{fill:none;stroke:none}.w use{fill:none;stroke-linejoin:round;stroke-linecap:round;display:none}.w.f,.w.n{display:block}.w.f .k{display:inline;stroke-width:max(.5px,calc(var(--u)*1.8px));opacity:.34}.w.n .h{display:inline;stroke:var(--a);stroke-width:max(2.6px,calc(var(--u)*17px));opacity:.9}.w.n .c{display:inline;stroke:#000;stroke-width:max(1.150px,calc(var(--u)*7.5px))}.w.n .k{display:inline;stroke-width:max(.8px,calc(var(--u)*5px))}.w.n .s{display:inline;stroke:#fff;stroke-width:max(.8px,calc(var(--u)*5px));stroke-dasharray:calc(var(--u)*7px) calc(var(--u)*7px);stroke-linecap:butt}
.lbl.on{display:block!important}#map .lbl.on text{display:block;fill:#000;font-weight:bold;font-size:max(2px,calc(var(--u)*17px));paint-order:stroke;stroke:var(--a);stroke-width:calc(var(--u)*7px);stroke-linejoin:round}.lbl.dim{opacity:.35}.ring{fill:none;stroke:#000;stroke-width:calc(var(--u)*2px)}.tgt{fill:var(--a);stroke:#000;stroke-width:calc(var(--u)*2px)}.lnkl{stroke:#000;stroke-width:calc(var(--u)*1.5px);stroke-dasharray:calc(var(--u)*2px) calc(var(--u)*5px);fill:none}.tagc{fill:#fff;stroke:#000;stroke-width:calc(var(--u)*2px)}.tagt{font-size:calc(var(--u)*13px);font-weight:bold}
#d-drL,#d-drR,#d-cam,#map.nd #d-diode{display:none}#map.dr #d-drL,#map.dr #d-drR,#map.ca #d-cam{display:block}#map.dr #d-bms,#map.dr .lbl[data-of^="bms"]{display:none}.lbl.dio,.lbl[data-of^="dr"],.lbl[data-of^="cam"]{display:none}
.ov1{fill:var(--a);stroke:#000;stroke-width:.25}.ovt{font-weight:bold}
.ic .mt{fill:#ddd;stroke:#111;stroke-width:1.4;stroke-linejoin:round}.ic .dk{fill:#3b3b3b;stroke:#111;stroke-width:1.4}.ic .sc{fill:#fff;stroke:#111}.ic .cu{fill:#d9a066;stroke:#111;stroke-width:1.2}.ic .tn{fill:#c8ccd2;stroke:#111;stroke-width:1.4}.ic .bd{fill:#e9e9e9;stroke:#111;stroke-width:1.4}.ic .ru{fill:#f4f4f4;stroke:#111;stroke-width:1.2}.ic .pp{fill:#fff;stroke:#111;stroke-width:1.4}.ic .hd{fill:none;stroke:#111;stroke-width:5;stroke-linecap:round}.ic .sd{fill:none;stroke:#8d939b;stroke-width:4;stroke-linecap:round}.ic .tl{fill:none;stroke:#111;stroke-width:1}.ic .wl{stroke:#888;stroke-width:1.5}.ic .ln2{stroke:#111;stroke-width:2.5}.ic .dm{fill:none;stroke:#111;stroke-width:1.3}.ic .wh{fill:#fff;stroke:#111;stroke-width:1.3}.ic .wh2{fill:#f7fbff;stroke:#111;stroke-width:4}.ic .t9{font-size:9.5px}.ic .t11{font-size:12px;font-weight:bold}.ic .bgw{paint-order:stroke;stroke:#fff;stroke-width:5}.ic .p1,.ic .p2{fill:none;stroke-width:2.6;stroke:#d3202a}.ic .p2{stroke:#111}.ic .okm{fill:none;stroke:#111;stroke-width:4}.ic .nom{stroke:#d3202a;stroke-width:4;fill:none}
@media (max-width:999px){main.late #mapc{order:9}}@media (min-width:600px){.six{grid-template-columns:1fr 1fr}.tl_{grid-template-columns:repeat(3,1fr)}}
@media (min-width:1000px){main{display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,1fr);gap:16px 26px;align-items:start}main>*{grid-column:2}main #mapc{grid-column:1;grid-row:1/span 6;position:sticky;top:76px}#map{height:calc(100vh - 262px);min-height:400px}main.nomap{display:block;max-width:900px}main.nomap>*{margin-bottom:16px}.six{grid-template-columns:repeat(3,1fr)}.tl_{grid-template-columns:repeat(4,1fr)}main.wide{max-width:1200px}}
</style></head><body>
<noscript><p style="padding:20px">This page needs JavaScript. Open it in Safari or Chrome.</p></noscript>
<header><div class="hd"><button id="bm">All steps</button><div class="t"><b id="t1"></b><span id="t2"></span></div></div><div class="bar" role="progressbar" aria-label="progress"><i id="bar"></i></div></header>
<main id="main"><div class="st" id="st"></div><div class="wh" id="head"></div><div id="ends"></div>
<div id="mapc"><div class="cap" id="cap"></div><svg id="map" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Drawing, seen from above"><g id="art">@@MAP@@</g><g id="ovl"></g></svg><div class="bt"><button id="zo" aria-label="smaller">-</button><button id="zi" aria-label="bigger">+</button><button id="zf" class="wt">Fit</button><button id="zb" class="wt">Full screen</button></div></div>
<div id="body"></div></main>
<footer><div><button id="back">Back</button><button id="what">What if it does not beep?</button><button id="next">Next</button></div></footer>
<div id="menu" role="dialog" aria-label="All steps"></div><div id="help" role="dialog" aria-label="What if it does not beep"></div>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>@@SYM@@</defs></svg>
<script type="application/json" id="data">@@DATA@@</script>
<script>
"use strict";(function(){
var D=JSON.parse(document.getElementById("data").textContent),P=D.pages,$=function(i){return document.getElementById(i)},KEY=D.key,mem={t:{},p:null},cur=0,NS="http://www.w3.org/2000/svg";
/* KEEP TWICE begin. One text, the same in every page (testkit/tests/keep_twice_test.js compares). Source: testkit/tools/keep_twice.js
   Why: when a page is opened as a file, localStorage sometimes answers "empty" for a whole visit although the numbers are there (seen in 1 of 4 to 1 of 10 fast
   reloads, Chromium). A page that then saves writes over everything. So: keep the text in localStorage AND in IndexedDB, count the saves, take the newer one,
   and write nothing before both were asked. read(): what localStorage says now. write(text): keep it. better(text): called when the other store knows more.
   both(mine, theirs): optional, joins two texts when a second open page has saved. state(ok): can this browser keep anything? */
function keepTwice(KEY, better, state, both) {
  "use strict";
  var N = KEY + "#n", n = 0, ready = false, waiting = null, line = Promise.resolve();
  function ls(f) { try { return f(window.localStorage); } catch (e) { return null; } }
  function db(f) {
    var work = new Promise(function (yes, no) {
      var q = window.indexedDB.open("keep_twice:" + KEY, 1);
      q.onupgradeneeded = function () { q.result.createObjectStore("s"); }; q.onerror = q.onblocked = function () { no(q.error); };
      q.onsuccess = function () { var d = q.result, out, t; try { t = d.transaction("s", "readwrite"); } catch (e) { d.close(); no(e); return; }
        t.oncomplete = function () { d.close(); yes(out); }; t.onerror = t.onabort = function () { d.close(); no(t.error); };
        var s = t.objectStore("s"), g = s.get("a"); g.onsuccess = function () { out = f(g.result || null, s); }; };
    });
    return Promise.race([work, new Promise(function (_, no) { setTimeout(function () { no(new Error("slow")); }, 4000); })]);
  }
  function lsWrite(t) { return !!ls(function (l) { l.setItem(KEY, t); l.setItem(N, String(n)); return l.getItem(KEY) === t; }); }
  function write(t) {
    if (!ready) { waiting = t; return; }
    var was = n; n = was + 1; var a = lsWrite(t), mine = n;
    line = line.then(function () { return db(function (o, s) { var x = t, k = mine; if (o && o.n > was && both) { x = both(t, o.t); k = o.n + 1; } else if (o && o.n >= k) k = o.n + 1; s.put({ n: k, t: x }, "a"); return { n: k, t: x }; }); })
      .then(function (r) { if (r.n > n) n = r.n; if (r.t !== t && mine + 1 >= n) { lsWrite(r.t); better(r.t); } state(true); }, function () { state(a); });
  }
  var first = db(function (o) { return o; }).then(function (o) { return { o: o, ok: true }; }, function () { return { o: null, ok: false }; }).then(function (r) {
    var m = +ls(function (l) { return l.getItem(N); }) || 0, here = ls(function (l) { return l.getItem(KEY); }), can = r.ok || !!ls(function (l) { l.setItem(KEY + "#try", "1"); var y = l.getItem(KEY + "#try") === "1"; l.removeItem(KEY + "#try"); return y; });
    n = Math.max(m, r.o ? r.o.n : 0); ready = true; state(can);
    if (r.o && (here === null || r.o.n > m)) { waiting = null; better(r.o.t); }                    /* localStorage was blind or old */
    else if (waiting !== null) { var w = waiting; waiting = null; write(w); } else if (here !== null && !r.o && r.ok) write(here);      /* numbers of the older page: make the second copy */
  });
  return { read: function () { return ls(function (l) { return l.getItem(KEY); }); }, write: write, done: function () { return first.then(function () { return line; }); } };
}
/* KEEP TWICE end */
var HASH=location.hash,KEPT=keepTwice(KEY,function(t){if(take(t))show(HASH?cur:Math.max(0,idx(mem.p)))},function(){});
function take(t){try{var q=JSON.parse(t);if(q&&q.t){mem=q;return true}}catch(e){}return false}
take(KEPT.read());
function save(){KEPT.write(JSON.stringify(mem))}
function ids(p){var o=[];p.s.forEach(function(s){if(s.k=="ticks")s.i.forEach(function(x){o.push(x.id)})});return o}
function state(p){var a=ids(p),n=a.filter(function(i){return mem.t[i]}).length;return !a.length?(mem.v&&mem.v[p.id]?2:0):n==a.length?2:n?1:0}
function skip(p){var q=p.un||p.part=="camera"&&"cama";return !!p.opt||!!q&&idx(q)>=0&&state(P[idx(q)])==2}                 /* an optional page, or the way that was not taken */
function esc(t){return String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function icon(m){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+D.mode[m]+"</svg>"}
var MN={BEEP:"Meter on beep",OHM:"Meter on ohms",VOLT:"Meter on volts (DC)",DIODE:"Meter on diode test",LOOK:"Look"};
function meas(x){var h='<div class="md">'+icon(x.mode)+MN[x.mode]+"</div>";if(x.a)h+='<div class="pr"><u class="r"></u><span>'+(x.red?"Red probe: ":"One probe: ")+x.a+'</span><u class="b"></u><span>'+(x.red?"Black probe: ":"Other probe: ")+x.b+"</span></div>";
 var m=x.must.replace(/(\d) (?=\d\d\d(?!\d))/g,"$1&nbsp;");h+=m=="beep"?'<span class="must beep">It must BEEP</span>':m=="silent"?'<span class="must">It must stay SILENT</span>':x.mode=="LOOK"?"<div>"+m+"</div>":(x.mode=="BEEP"?'<span class="must">'+m+"</span>":'It must show: <span class="must">'+m+"</span>");if(x.note)h+='<div class="nt">'+x.note+"</div>";if(x.pads)h+='<button class="sm" data-pads="'+x.pads.join(",")+'">Show me the pads</button><div class="sv"></div>';return h}
function views(l){var g={},h="";l.forEach(function(i){var q=D.pads[i];(g[q[0]]=g[q[0]]||[]).push(q)});for(var v in g){var vb=D.views[v],z=Math.max(.62,Math.min(1.05,vb[2]/35)),o="";g[v].forEach(function(q){o+='<circle cx="'+q[1]+'" cy="'+q[2]+'" r="'+1.7*z+'" fill="#ffbf00" stroke="#000" stroke-width="'+.35*z+'"/>'+big(q,vb,z)});h+='<svg viewBox="'+vb.join(" ")+'"><use href="#v-'+v+'"/>'+o+"</svg>"}return h}
function big(q,vb,z){var fs=2.75*z,tw=q[4].length*fs*.6+1.2*z,x0=q[7]=="end"?q[5]-tw+.6*z:q[7]=="start"?q[5]-.6*z:q[5]-tw/2;x0=Math.max(vb[0]+.3,Math.min(vb[0]+vb[2]-.3-tw,x0));
 return '<rect class="ov1" x="'+x0+'" y="'+(q[6]-.75-1.6*z)+'" width="'+tw+'" height="'+3.2*z+'" rx="'+.5*z+'"/><text class="ovt" x="'+(x0+tw/2)+'" y="'+(q[6]-.75+.97*z)+'" text-anchor="middle" font-size="'+fs+'">'+q[4]+"</text>"}
function sect(s){var h="<section>"+(s.h?"<h2>"+s.h+"</h2>":"");
 if(s.k=="p")h+=s.i.map(function(t){return "<p>"+t+"</p>"}).join("");else if(s.k=="list")h+='<ul class="pl">'+s.i.map(function(t){return "<li>"+t+"</li>"}).join("")+"</ul>";else if(s.k=="steps")h+='<ol class="do">'+s.i.map(function(t){return "<li>"+t+"</li>"}).join("")+"</ol>";
 else if(s.k=="warn")h='<section class="warn">'+s.i.map(function(t){return "<div>"+t+"</div>"}).join("");else if(s.k=="html")h+=s.i.join("");
 else if(s.k=="ticks")h+=s.i.map(function(x){var on=mem.t[x.id];return '<label class="tk'+(on?" ok":"")+'"><input type="checkbox" data-t="'+x.id+'"'+(on?" checked":"")+"><div>"+(x.mode?meas(x):x.t)+"</div></label>"}).join("");return h+"</section>"}
function sample(p){var c=D.col[p.col],y=22;return '<svg class="smp" viewBox="0 0 340 46" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><path d="M4 '+y+'H336" stroke="#c08a50" stroke-width="5"/><path d="M22 '+y+'H318" stroke="#111" stroke-width="15"/><path d="M23.5 '+y+'H316.5" stroke="'+c+'" stroke-width="12"/>'+(p.col=="red/white"?'<path d="M23.5 '+y+'H316.5" stroke="#fff" stroke-width="12" stroke-dasharray="14 14"/>':"")+[60,280].map(function(x){var h=String(p.n).length>4?25:17;return '<rect x="'+(x-h)+'" y="8" width="'+2*h+'" height="28" rx="2" fill="#fff" stroke="#111" stroke-width="2"/><text x="'+x+'" y="28" text-anchor="middle" font-size="'+(String(p.n).length>2?12:19)+'" font-weight="bold">'+p.n+"</text>"}).join("")+"</svg>"}
var ROLE={now:"Solder here now",wait:"Only hold ready here",later:"Free end, for later",done:"Done already"};
function stub(q,n,ang,op,big,z){var u=q[1],v=q[2],a=Math.atan2(q[3][1],q[3][0])+ang,L=5.6*z,x=u+L*Math.cos(a),y=v+L*Math.sin(a),c=D.col[D.w[n]],d='d="M'+u+" "+v+"L"+x+" "+y+'"',w=(big?1.5:1)*z;
 return '<g opacity="'+op+'">'+(big?"<path "+d+' stroke="#ffbf00" stroke-width="'+2.9*z+'" stroke-linecap="round"/>':"")+"<path "+d+' stroke="#000" stroke-width="'+(w+.5*z)+'" stroke-linecap="round"/><path '+d+' stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'+(D.w[n]=="red/white"?"<path "+d+' stroke="#fff" stroke-width="'+w+'" stroke-dasharray="'+z+" "+z+'"/>':"")+'<rect x="'+(x-Math.max(1.9,.72*String(n).length+.5)*z)+'" y="'+(y-1.9*z)+'" width="'+2*Math.max(1.9,.72*String(n).length+.5)*z+'" height="'+3.8*z+'" rx="'+1.9*z+'" fill="#fff" stroke="#000" stroke-width="'+.3*z+'"/><text x="'+x+'" y="'+(y+.8*z)+'" text-anchor="middle" font-size="'+2.3*z+'" font-weight="bold">'+n+"</text></g>"}
function endc(e,p){var N=e.n||p.n,q=D.pads[e.pid],vb=D.views[q[0]],o="",g=e.group.concat(e.has).filter(function(n){return n!=N}),k=0,z=Math.max(.62,Math.min(1.05,vb[2]/35)),c='<circle cx="'+q[1]+'" cy="'+q[2]+'" r="'+1.6*z+'" fill="none" stroke="';
 g.forEach(function(n){k++;o+=stub(q,n,(k%2?1:-1)*(.85+.1*k),.55,0,z)});o+=stub(q,N,0,1,1,z)+c+'#000" stroke-width="'+1.1*z+'"/>'+c+'#ffbf00" stroke-width="'+.7*z+'"/>';
 o+=big(q,vb,z);
 return '<div class="end '+e.role+'" role="button" tabindex="0"><div class="r">'+(e.rt||ROLE[e.role])+'</div><svg viewBox="'+vb.join(" ")+'" data-end="'+e.pid+'"><use href="#v-'+q[0]+'"/>'+o+'</svg><div class="x"><b>'+e.name+"</b>"+(e.mark?"<i>Also called: "+e.mark+"</i>":"")+e.where+"</div></div>"}
/* the drawing: pan and zoom */
var map=$("map"),vb=[0,0,100,100],fit=[0,0,100,100],rs=document.documentElement;
function setvb(b){vb=b;var r=map.getBoundingClientRect(),s=Math.min(r.width/b[2],r.height/b[3])||4;map.setAttribute("viewBox",b.map(function(t){return t.toFixed(2)}).join(" "));map.style.setProperty("--u",(1/s).toFixed(5));map.classList.toggle("far",s<4.6)}
function shape(b){var r=map.getBoundingClientRect();if(!r.width)return b;var a=r.width/r.height,w=b[2],h=b[3],x=b[0]+w/2,y=b[1]+h/2;if(w/h<a)w=h*a;else h=w/a;return [x-w/2,y-h/2,w,h]}
function refit(){$("mapc").classList.remove("z");setvb(shape(fit))}
function zoom(k,cx,cy){var w=vb[2]*k;if(w<14||w>420)return;if(cx==null){cx=vb[0]+vb[2]/2;cy=vb[1]+vb[3]/2}$("mapc").classList.add("z");setvb([cx-(cx-vb[0])*k,cy-(cy-vb[1])*k,vb[2]*k,vb[3]*k])}
function pt(e){var r=map.getBoundingClientRect(),s=Math.min(r.width/vb[2],r.height/vb[3]);return [vb[0]+vb[2]/2+(e.clientX-r.left-r.width/2)/s,vb[1]+vb[3]/2+(e.clientY-r.top-r.height/2)/s]}
var act={},last=null;function two(){var k=Object.keys(act);return k.length>1?[act[k[0]],act[k[1]]]:null}
map.addEventListener("pointerdown",function(e){act[e.pointerId]=e;last=null;try{map.setPointerCapture(e.pointerId)}catch(x){}});
map.addEventListener("pointermove",function(e){if(!act[e.pointerId])return;var o=act[e.pointerId],t=two(),a0,b0;if(t){a0=pt(t[0]);b0=pt(t[1]);var d0=Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);act[e.pointerId]=e;t=two();var d1=Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY),m=[(a0[0]+b0[0])/2,(a0[1]+b0[1])/2];if(d1>8)zoom(d0/d1,m[0],m[1]);var a1=pt(t[0]),b1=pt(t[1]);setvb([vb[0]+m[0]-(a1[0]+b1[0])/2,vb[1]+m[1]-(a1[1]+b1[1])/2,vb[2],vb[3]])}
 else{var full=$("mapc").classList.contains("z")||$("mapc").classList.contains("full")||e.pointerType=="mouse";act[e.pointerId]=e;if(full){var p=pt(o),r=pt(e);setvb([vb[0]+p[0]-r[0],vb[1]+p[1]-r[1],vb[2],vb[3]])}}});
["pointerup","pointercancel","pointerleave"].forEach(function(n){map.addEventListener(n,function(e){delete act[e.pointerId]})});
map.addEventListener("wheel",function(e){if(!e.ctrlKey&&!$("mapc").classList.contains("z")&&!$("mapc").classList.contains("full")&&!e.metaKey&&Math.abs(e.deltaY)<1)return;e.preventDefault();var p=pt(e);zoom(e.deltaY>0?1.12:1/1.12,p[0],p[1])},{passive:false});
$("zi").onclick=function(){zoom(.72)};$("zo").onclick=function(){zoom(1/.72)};$("zf").onclick=refit;$("zb").onclick=function(){var f=$("mapc").classList.toggle("full");this.textContent=f?"Close":"Full screen";refit()};
window.addEventListener("resize",refit);
function drawmap(p,i){var on={},was={},j,dr=/^drill|^shafts/.test(p.part||p.id);(p.show||[]).forEach(function(k){on[k]=1});for(j=0;j<i;j++)if(!P[j].opt)(P[j].show||[]).forEach(function(k){was[k]=1});if(p.all)for(j=0;j<P.length;j++)if(P[j].part!="camera")(P[j].show||[]).forEach(function(k){was[k]=0});
 map.querySelectorAll(".w").forEach(function(g){var k=g.id.slice(1);g.setAttribute("class","w"+(p.pans&&p.pans.indexOf(g.dataset.p)<0||dr&&g.dataset.b?"":on[k]?" n":was[k]?" f":""))});var art=$("art");(p.show||[]).forEach(function(k){art.appendChild($("g"+k))});
 var t={};(p.ends||[]).forEach(function(e){t[e.pid]=e.role});map.querySelectorAll(".lbl").forEach(function(l){var r=t[l.dataset.of];l.classList.toggle("on",!!r&&r!="later")});
 D.panels.forEach(function(k){$("pl-"+k).style.display=!p.pans||p.pans.indexOf(k)>=0?"":"none"});map.classList.toggle("dr",dr);map.classList.toggle("nc",i<D.ci);map.classList.toggle("nd",i<D.di&&!p.all);map.classList.toggle("ca",p.part=="camera"||/^cam/.test(p.id)||!!p.all);
 var o="",R=p.rings||[],a;for(a=0;a+1<R.length;a+=2)if(R[a][2])o+='<path class="lnkl" d="M'+R[a][0]+" "+R[a][1]+"L"+R[a+1][0]+" "+R[a+1][1]+'"/>';R.forEach(function(r){o+='<circle class="tagc" cx="'+r[0]+'" cy="'+r[1]+'" style="r:calc(var(--u)*5px)" r="1"/>'});
 (p.ends||[]).forEach(function(e){if(e.role!="later"||e.vis)o+='<circle class="'+(e.role=="done"||e.vis?"tagc":"tgt")+'" cx="'+e.x+'" cy="'+e.y+'" r="1.2" style="r:max(1.1px,calc(var(--u)*7px))"/>'});
 map.querySelectorAll("#art .lbl.on").forEach(function(l){o+='<g class="lbl on" transform="'+l.parentNode.getAttribute("transform")+'">'+l.querySelector("text").outerHTML+"</g>"});
 if(p.kind=="wire"&&p.tag)o+='<circle class="tagc" cx="'+p.tag[0]+'" cy="'+p.tag[1]+'" r="2" style="r:calc(var(--u)*'+(String(p.n).length>4?24:String(p.n).length>2?17:12)+'px)"/><text class="tagt" x="'+p.tag[0]+'" y="'+p.tag[1]+'" text-anchor="middle" dy=".36em">'+p.n+"</text>";
 $("ovl").innerHTML=o;fit=p.box;$("cap").innerHTML=p.cap;refit()}
function show(i,keep){cur=Math.max(0,Math.min(P.length-1,i));var p=P[cur];mem.p=p.id;mem.v=mem.v||{};mem.v[p.id]=1;save();if(location.hash!="#"+p.id)try{history.replaceState(null,"","#"+p.id)}catch(e){location.hash=p.id}
 $("mapc").classList.remove("full");$("zb").textContent="Full screen";$("t1").textContent=p.g;$("t2").textContent="Step "+(cur+1)+" of "+P.length;$("bar").style.width=(100*cur/(P.length-1)).toFixed(1)+"%";
 $("st").innerHTML=p.st.map(function(s){return '<span class="'+(s[1]?"on":"")+'">'+s[0]+"</span>"}).join("");$("st").style.display=p.st.length?"":"none";
 var h="";if(p.kind=="wire")h="<h1>"+(p.h1||"Wire "+p.n)+(p.second?" <small>its second end</small>":"")+"</h1>"+(p.smp||sample(p))+'<div class="facts">'+(p.facts||["<b>"+p.col+"</b>","<b>"+p.len+" mm</b>","<b>"+p.thick+"</b> ("+p.gauge+" AWG)"]).map(function(t){return "<span>"+t+"</span>"}).join("")+"</div>";else if(p.kind=="stop")h='<div class="stop"><div class="s">STOP</div><h1>'+p.title+"</h1></div>";else h="<h1>"+p.title+"</h1>"+(p.lead||"");
 $("head").innerHTML=h;$("ends").innerHTML=(p.ends||[]).map(function(e){return endc(e,p)}).join("");$("ends").style.display=p.ends?"":"none";$("mapc").style.display=p.box?"":"none";$("main").className=(p.box?"":"nomap")+(p.wide?" wide":"")+(p.kind=="stop"||p.kind=="check"?" late":"");
 var b=p.s.map(sect).join("");if(p.kind=="stop")b='<div id="miss"></div>'+b;$("body").innerHTML=b;if(p.box)drawmap(p,cur);foot();if(!keep)window.scrollTo(0,0)}
function foot(){var p=P[cur],st=state(p);$("back").disabled=cur==0;var blk=p.kind=="stop"&&st!=2;$("next").disabled=cur==P.length-1||blk;$("next").textContent=blk?"Tick all":"Next";$("what").textContent=p.kind=="stop"||p.kind=="check"?"What if a test fails?":"What if it does not beep?";
 if(p.kind=="stop"){var m=[];for(var j=0;j<cur;j++)if(ids(P[j]).length&&state(P[j])!=2&&!skip(P[j]))m.push(j);$("miss").innerHTML=m.length?'<section class="warn"><div><b>'+m.length+(m.length==1?" page":" pages")+" before this one still "+(m.length==1?"has":"have")+' an empty tick:</b></div><div class="ml">'+m.slice(0,8).map(function(j){return '<button data-go="'+j+'"><i></i>'+P[j].m+"</button>"}).join("")+"</div>"+(m.length>8?"<div>and "+(m.length-8)+" more.</div>":"")+'<div><button class="lnk" id="allt">I did them all. My ticks were lost.</button></div></section>':""}}
document.addEventListener("change",function(e){var t=e.target.dataset&&e.target.dataset.t;if(!t)return;if(e.target.checked)mem.t[t]=1;else delete mem.t[t];save();e.target.closest(".tk").classList.toggle("ok",e.target.checked);foot()});
document.addEventListener("click",function(e){var m=e.target.closest("[data-pads]");if(m){e.preventDefault();var v=m.nextElementSibling;if(v.innerHTML)v.innerHTML="";else v.innerHTML=views(m.dataset.pads.split(","));return}var b=e.target.closest("[data-go],[data-goid]");if(b){close();show(b.dataset.goid?idx(b.dataset.goid):+b.dataset.go);return}if(e.target.id=="allt"){for(var j=0;j<cur;j++)if(!skip(P[j]))ids(P[j]).forEach(function(i){mem.t[i]=1});save();foot();return}var c=e.target.closest(".end");if(c)c.classList.toggle("big")});
document.addEventListener("keydown",function(e){if(e.key=="Escape"){close();return}if(e.target.tagName=="INPUT"||$("menu").classList.contains("o")||$("help").classList.contains("o"))return;if(e.key=="ArrowRight"&&!$("next").disabled)fwd();if(e.key=="ArrowLeft")show(cur-1);if((e.key=="Enter"||e.key==" ")&&e.target.classList&&e.target.classList.contains("end")){e.preventDefault();e.target.classList.toggle("big")}});
function close(){$("menu").classList.remove("o");$("help").classList.remove("o")}
function fwd(){var n=P[cur].nx;show(n?idx(n):cur+1)}$("next").onclick=fwd;$("back").onclick=function(){show(cur-1)};
$("bm").onclick=function(){var h='<div class="ov"><div class="c"><h1>All steps</h1><button data-x="1">Close</button></div>',g="";P.forEach(function(p,j){if(p.g!=g){h+=(g?"</div>":"")+"<h2>"+p.g+'</h2><div class="ml">';g=p.g}var s=state(p);h+='<button data-go="'+j+'" class="'+(s==2?"ok":s==1?"half":"")+(j==cur?" cur":"")+(p.kind=="stop"?" stp":"")+'"><i></i>'+p.m+"</button>"});$("menu").innerHTML=h+'</div><p style="margin-top:22px"><button class="lnk" id="clr">Clear all ticks and start again</button></p></div>';$("menu").classList.add("o");$("menu").scrollTop=0;var c=$("menu").querySelector(".cur");if(c&&c.scrollIntoView)c.scrollIntoView({block:"center"})};
$("menu").addEventListener("click",function(e){if(e.target.dataset.x)close();if(e.target.id=="clr"){if(e.target.dataset.s){mem={t:{},p:null};save();close();show(0)}else{e.target.dataset.s=1;e.target.textContent="Really clear all ticks? Tap again."}}});
$("what").onclick=function(){var p=P[cur],w={};p.s.forEach(function(s){if(s.k=="ticks")s.i.forEach(function(x){if(x.mode)w[x.mode=="BEEP"&&x.must!="beep"?"SILENT":x.mode]=1})});var a=D.help.slice().sort(function(x,y){return (w[y[0]]?1:0)-(w[x[0]]?1:0)}),f=1;
 $("help").innerHTML='<div class="ov"><div class="c"><h1>What if?</h1><button data-x="1">Close</button></div><section class="warn"><div><b>First:</b> '+D.first+' Then look for the mistake. Do not go on before the test is right.</div></section>'+a.map(function(x){var o=f||w[x[0]]&&0;f=0;return "<details"+(o?" open":"")+"><summary>"+x[1]+'</summary><ol class="do">'+x[2].map(function(t){return "<li>"+t+"</li>"}).join("")+"</ol></details>"}).join("")+"</div>";$("help").classList.add("o");$("help").scrollTop=0};
$("help").addEventListener("click",function(e){if(e.target.dataset.x)close()});
function idx(h){for(var j=0;j<P.length;j++)if(P[j].id==h)return j;return -1}
window.addEventListener("hashchange",function(){var j=idx(location.hash.slice(1));if(j>=0&&j!=cur)show(j)});
window.goOn=function(){var j=-1;for(var k=1;k<P.length;k++)if(ids(P[k]).length&&state(P[k])!=2&&!skip(P[k])){j=k;break}show(j<0?1:j)};
document.addEventListener("click",function(e){if(e.target.id=="gob")show(1);if(e.target.id=="goc")window.goOn()});
var j=idx(location.hash.slice(1));show(j>=0?j:0)
})();
</script></body></html>
"""
def assemble(D):
    """all pages in order, ready for the page's script"""
    O = places(D); D["frame_svg"] = D.get("frame_svg") or frame_outline(D); R, X = pieces(D, O); S = make_steps(D); boxes(D, O, R, X, S); W = step_texts(D, S); V, Q = big(D, O); T = stop_pages(D); part_title = {p[0]: p[1] for p in PARTS}; n_ = len(D["wires"])
    PB = {"trays": [round(CX["lower"] - 25, 1), K - 168, CX["upper"] - CX["lower"] + 50, 126], "frame": [CX["frame"] - 37, 1, 73, 190], "upper": [CX["upper"] - 25, K - 166, 50, 116]}; CAP = {"trays": "Left: the lower tray. Right: the upper tray. Seen from above, the tail is up.", "frame": "The frame, seen from above. The tail is up. Battery board and sockets are drawn beside it.", "upper": "The upper tray, seen from above. The tail is up."}
    G = {}; [G.update({k: g for k in ids.split()}) for g, ids in GROUPS]; out = []; cells = False
    def st(p, bat="OUT", plug="OUT", usb="OUT", c=None):
        return [["Battery " + bat, bat != "OUT"], ["Loop plug " + plug, plug != "OUT"], ["USB " + usb, usb != "OUT"], ["Cells in: battery board LIVE", True] if p in ("slide", "last", "meter") else ["Cells in" if (cells if c is None else c) else "No cells", False]]
    for f in FLOW:
        if isinstance(f, tuple):
            pt = f[0]; mine = [(s, w) for s, w in zip(S, W) if s["part"] == pt]
            if pt in INTRO:
                new = [w for _, w in mine if not w["second"]]; again = [w for _, w in mine if w["second"]]; t, pre = INTRO[pt]; s_ = [sec("", "p", [t]), sec("Before", "ticks", pre)]
                li = wire_list
                if new: s_.append(sec(f"Cut these {len(new)} wires", "html", [li(new), '<p class="nt">Use the cutting sheet on paper: lay the wire on the strip and cut.' + (f" Already cut from the older sheet? Cut {' and '.join(map(str, old))} again." if (old := [w["n"] for w in new if w["n"] in recut()]) else "") + '</p>']))
                if again: s_.append(sec("These wires are already there. Now their second end", "html", [li(again)]))
                k = {"motors": "frame", "frame": "frame", "lower": "trays", "upper": "trays", "power": "trays", "last": "trays", "drills": "frame"}[pt]; b, c = PB[k], CAP[k]
                if pt == "lower": b = [CX["lower"] - 25, K - 168, 50, 126]; c = "The lower tray, seen from above. The tail is up."
                out.append(dict(id="p-" + pt, kind="intro", part=pt, title=part_title[pt], m="Overview", g=G[pt], s=s_, st=st(pt), box=b, cap=c, pans=["lower"] if pt == "lower" else {"trays": ["lower", "upper"]}.get(k, [k])))
            for s, w in mine:
                P = dict(id=w["id"], kind="wire", part=pt, n=w["n"], m=f"Wire {w['n']}" + (", second end" if w["second"] else ""), g=G[pt], col=w["col"], len=w["len"], gauge=w["g"], thick=w["thick"], second=w["second"], st=st(pt), show=s["show"], rings=s["rings"], box=s["box"]); E = []
                for x, e in zip(s["ends"], w["ends"]): pan, u, v, _ = O[x["e"]]; E.append(dict(pid=pid(x["e"]), role=e["role"], name=e["name"][0].upper() + e["name"][1:], mark=e["mark"], where=e["where"], group=e["group"], has=e["has"], vis=int(x["role"] == "later" and pan in s["pans"]), x=round(CX[pan] + u, 2), y=round(K + v, 2)))
                P["ends"] = E; P["pans"] = s["pans"]; full = [uv for pan, uv in R[w["n"]]]; vis = [(CX[pan], uv) for i, (pan, uv) in enumerate(R[w["n"]]) if f"p{w['n']}{'abc'[i]}" in s["show"]]; cx, uv = max(vis, key=lambda t: sum(math.dist(a, b) for a, b in zip(t[1], t[1][1:]))); half = sum(math.dist(a, b) for a, b in zip(uv, uv[1:])) / 2; acc = 0
                for a, b in zip(uv, uv[1:]):
                    d = math.dist(a, b)
                    if acc + d >= half: k = (half - acc) / d; P["tag"] = [round(cx + a[0] + k * (b[0] - a[0]), 1), round(K + a[1] + k * (b[1] - a[1]), 1)]; break
                    acc += d
                if half < 7: P.pop("tag", None)
                nm = {"lower": "lower tray", "upper": "upper tray", "frame": "frame"}; pn_ = s["pans"]; P["cap"] = ("The " + nm[pn_[0]] if len(pn_) == 1 else "Left: " + nm[pn_[0]] + ". Right: " + nm[pn_[1]]) + ", seen from above. The tail is up."
                sc = []
                if w["warn"]: sc.append(sec("", "warn", w["warn"]))
                if w["before"]: sc.append(sec("Must be done before", "list", w["before"]))
                sc.append(sec("Do", "steps", w["do"])); hold = any(e["role"] == "wait" for e in w["ends"]) and not w["meas"]
                sc.append(sec("Measure" if w["meas"] else "", "ticks", w["meas"] or [f"Done: wire <b>{w['n']}</b> is ready beside the pad." if hold else f"Done: wire <b>{w['n']}</b> is soldered. I pulled it gently."])); P["s"] = sc; out.append(P)
            continue
        if f == "home":
            Qr = rules(); p = dict(title="Solder the dart, one wire at a time" + (", new body (round 11)" if D["new"] else ""), kind="text", s=[
                which_body(D["new"]),
                sec("", "p", [f"The dart has <b>{n_} wires</b>. This page takes you from one to the next: which wire, from where to where, and how to test it."]),
                sec("Three rules", "warn", ["<b>1. Power away before you touch a wire.</b> " + Qr["off"] + " " + Qr["died"], "<b>2.</b> " + Qr["usb"], "<b>3. Test every wire at once.</b> Go on only when the test is right."]),
                sec("", "html", ['<div class="go"><button class="p" id="gob">Begin</button><button id="goc">Go on where I stopped</button></div>']),
                sec("Good to know", "list", ["Your ticks are kept on this phone or computer, in this browser.", "The page works without internet.", "Print the cutting sheet first. Print it at 100 %, not &quot;fit to page&quot;.", "<b>Left</b> and <b>right</b>: put the dart in front of you with its nose pointing at you. Left is on your left.", "Every number here is calculated from the drawings of the dart. Nobody has measured it on a finished dart yet. If a wire is too short or something looks different: stop and ask."])])
        elif f == "need":
            use = {}; [use.setdefault((w["g"], w["col"]), []).append(w["len"]) for w in D["wires"].values()]
            parts_ = ["xiao", "drv1", "ina", "bno", "mp", "vtx", "bms", "loop", "chg", "cap", "diode", "dep", "drR", "spring"]; nm = {"drv1": "Two motor drivers", "dep": "Two small motors", "drR": "Two drill motors", "spring": "Metal contacts"}; lk = {"drv1": "Two small boards, two rows of 8 holes. Both are the same.", "dep": "With the shaft across. One lowers the drills, one lifts the leg.", "drR": "Long, straight, with a threaded shaft.", "spring": "A plate with a spring, a thin strip, a flat plate."}
            vbx = {"bms": (-29, -110, 17, 46), "vtx": (-14, -103, 26, 45), "drR": (8, -102, 30, 44)}
            pv = "".join('<div><svg viewBox="%s">%s</svg><b>%s</b>%s%s</div>' % (" ".join(map(str, vbx.get(d) or V[{"bms": "bmsF"}.get(d, d)][0])), f'<use href="#v-{ {"bms": "bmsF"}.get(d, d)}"/>', nm.get(d, DEV[d]["the"][4:].capitalize()), lk.get(d, DEV[d]["look"]), "" if not DEV[d]["mark"] else '<br><span class="nt">Also called: %s</span>' % DEV[d]["mark"].replace(", DRV#1", "").replace("deploy N20", "N20 worm motor")) for d in parts_)
            tb = "".join(f'<div><svg viewBox="0 0 44 14"><path d="M1 7H43" stroke="#111" stroke-width="{8.6 if g < 26 else 6}"/><path d="M2 7H42" stroke="{COL[c]}" stroke-width="{6.6 if g < 26 else 4}"/>' + ('<path d="M2 7H42" stroke="#fff" stroke-width="4" stroke-dasharray="6 6"/>' if c == "red/white" else "") + f"</svg><span>{c}, {g} AWG: <b>{math.ceil(sum(L) * 1.2 / 50) * 5} cm</b></span></div>" for (g, c), L in sorted(use.items()))
            p = dict(title="What you need", kind="text", wide=1, s=[sec("Tools", "html", ['<div class="tl_">' + "".join(f"<div>{s}<b>{a}</b>{b}</div>" for a, b, s in tools()) + "</div>"]), sec("Parts, and what they look like", "html", ['<div class="tl_">' + pv + "</div>", '<p class="nt">Outlines are true to size. The small chips on them are only sketched.</p>']),
                sec("Wire", "html", ['<p>Soft wire with silicone skin. AWG is the thickness: a <b>small</b> number is a <b>thick</b> wire. The lengths below already have one fifth extra.</p>', f'<div class="wl">{tb}</div>'])])
        elif f == "joint": p = dict(title="One good joint, in six pictures", kind="text", wide=1, s=[sec("", "html", ['<div class="six">' + "".join(f"<div>{s}<h3>{a}</h3>{b}</div>" for a, b, s in six()) + "</div>"]), sec("Good to know", "list", ["Practise on old wire and an old board first. Ten joints.", "A flat pad without a hole: put a little solder on the pad first. Then hold the tinned wire on it and melt both together.", "Two wires in one pad: twist the bare ends together, tin them as one, solder them as one.", rules()["pla"], "The smoke is not good for you. Open a window."])])
        elif f == "boards": p = dict(title="Know the boards", kind="text", all=1, s=[sec("", "p", ["This is the dart from above, with its nose pointing at you. Two trays lie one over the other. Here they lie side by side."]), sec("", "list", ["<b>Lower tray:</b> video sender, current sensor, motion sensor.", "<b>Upper tray:</b> voltage converter, front motor driver, rear motor driver, small computer.", "The USB socket of the small computer points to the tail.", "Every pad has a word printed beside it. The page always names this word.", "Zoom with two fingers. Tap &quot;Full screen&quot; for more room."]), sec("Read the word on the board", "warn", ["The printed word is right, not the place in the drawing. This is most important on the voltage converter, the battery board and the video sender: their pads are not measured.", rules()["empty"], "The motor drivers may be purple. Then other words are printed: " + ", ".join(f"<b>{b}</b> is {a}" for a, b in sorted(alt_names().items(), key=lambda t: t[1])) + "."])], box=[1, K - 171, 104, 124], cap=CAP["trays"], pans=["lower", "upper"])
        else:
            t = T[f]; p = dict(title=t["title"], kind=t["kind"], s=t["s"]); cells = cells or f == "cells"
            bx = {"places": "frame", "cells": "frame", "table": "trays", "meter": "upper", "usb": "trays", "slide": None, "plug": "upper", "drilltest": "upper"}.get(f)
            if bx: p["box"], p["cap"], p["pans"] = PB[bx], CAP[bx], {"trays": ["lower", "upper"]}.get(bx, [bx])
            p["st"] = st(f) if t["kind"] == "stop" else st(f, t.get("bat", "OUT"), t.get("plug", "OUT"), t.get("usb", "OUT"))
            if f == "cells": p["st"][3] = ["Cells go in here", True]
            p |= {k: t[k] for k in ("opt", "un", "nx", "lead") if k in t}
            if "solder" in t:                                                                          # three joints on one page: a card for each, and the wires' pieces on this tray
                pan = O[t["solder"][0][1]][0]; p["pans"] = [pan]; p["show"] = [f"p{n}{'abc'[i]}" for n, _ in t["solder"] for i, (q, _) in enumerate(R[n]) if q == pan]; p["cap"] = f"The {'lower tray' if pan == 'lower' else 'frame'}, seen from above. The tail is up."
                p["box"] = [CX[pan] - 24, K - 101, 48, 56] if pan == "lower" else [CX[pan] - 25, K - 68, 50, 66]
                p["ends"] = [dict(pid=pid(e), n=n, role="now", name=DEV[e[0]]["the"][4:].capitalize() + f", {lab(e)}", mark="", where=f"Wire {n}, {D['wires'][n]['col']}." + (" Read the word on the board, not the drawing." if e[0] == "vtx" else ""), group=[n], has=[{20: 18, 21: 19}[n]] if e[0] == "vtx" and n != 22 else [], vis=0, x=round(CX[pan] + O[e][1], 2), y=round(K + O[e][2], 2)) for n, e in t["solder"]]
        p.setdefault("st", []); short = {"home": "Start", "need": "What you need", "joint": "One good joint", "boards": "Know the boards", "loose": "Test loose boards", "five": "Set 5.04 volts", "prog": "Program", "spin": "Motor test", "places": "Into their places", "cells": "STOP: cells", "usb": "USB test", "table": "STOP: first power", "slide": "Slide trays in", "meter": "STOP: loop plug", "plug": "First time on", "shafts": "Get ready", "drilltest": "STOP: drill test", "end": "Wiring done", "camearly": "Camera wires, optional", "cam0": "Which way?", "cama": "Short way", "camb": "Long way", "cam1": "STOP: picture test"}
        out.append(dict(id=f, m=short[f], g=G[f], **p))
    for p in out:                                                                                      # the ticks' names hang on their words: when a test changes, its old tick is gone
        for s in p["s"]:
            if s["k"] == "ticks":
                L = []
                for x in s["i"]:
                    y = dict(x) if isinstance(x, dict) else dict(t=x); y["id"] = "%s-%08x" % (p["id"], zlib.crc32(json.dumps(x, sort_keys=True).encode()))
                    if "mode" in y and y["a"]: y["pads"] = [q for q in pads_of(D, y) if q in Q]
                    L.append({k: v for k, v in y.items() if v not in ("", 0, [])})
                s["i"] = L
    ids_ = [x["id"] for p in out for s in p["s"] if s["k"] == "ticks" for x in s["i"]]; assert len(ids_) == len(set(ids_)), "two ticks with the same words on one page"
    return out, O, R, X, V, Q
def page(D):
    pages, O, R, X, V, Q = assemble(D); data = dict(key="wire-guide-round" + ("11" if D["new"] else "10"), panels=["lower", "upper", "frame"], first="big battery out, loop plug out, USB out.", ci=[p["id"] for p in pages].index("cells"), di=[p["id"] for p in pages].index("w15"), pages=pages, pads=Q, views={k: v[0] for k, v in V.items()}, col=COL, w={n: w["col"] for n, w in D["wires"].items()}, mode=MODE, help=HELP)
    t = PAGE.replace("@@TITLE@@", "Solder the dart, one wire at a time").replace("@@SEARCH@@", "Step by step soldering guide for the anchor dart: one wire per page, both pads marked in a drawing, cut length and colour, the meter test after every joint, and stop pages before power goes on. Works on a phone, keeps your ticks. Also called wiring guide or wire by wire.").replace("@@MAP@@", the_map(D, O, R, X)).replace("@@SYM@@", "".join(f'<g id="v-{k}">{v[1]}</g>' for k, v in V.items())).replace("@@DATA@@", json.dumps(data, separators=(",", ":"), ensure_ascii=True).replace("</", "<\\/")); return t, pages

# ------------------------------------------------------------------ 8. the cutting sheet, 1:1
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
def plain(e):
    """an end in plain words, without the page's bold marks"""
    return re.sub("<.*?>", "", pn(e))
def strips(w): return [2 if e[0] in ("dep", "leg") else THICK[w["g"]][1] for e in (w["a"], w["b"])]    # mm bare at each end
def groups(D):
    G = {}
    for w in sorted(D["wires"].values(), key=lambda w: (w["g"], w["n"])): G.setdefault((w["g"], w["col"]), []).append(w)
    return G
def cutting_sheet(D, path):
    """A4 across, every wire as a strip of its true length. Returns what was drawn: [(wire, page, length in mm)]"""
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.colors import HexColor, black, white
    for k in ("Regular", "Bold"): pdfmetrics.registerFont(TTFont("LS" + k[0], FONT % k))
    mm = 72 / 25.4; W_, H_ = 297.0, 210.0; X0 = 62.0; TOP, BOT = 176.5, 11.0; ROW, HEAD = 9.5, 8.2; done = []
    items = []                                                                                         # first the layout, so that every page can say how many there are
    for (g, col), L in groups(D).items():
        items.append(("h", g, col, L)); items += [("w", w) for w in L]
    pages_, cur, y = [], [], TOP
    for i, it in enumerate(items):
        need = ROW if it[0] == "w" else HEAD + ROW
        if y - need < BOT:
            pages_.append(cur); cur = []; y = TOP
            if it[0] == "w": h = next(x for x in reversed(items[:i]) if x[0] == "h"); cur.append(("c",) + h[1:]); y -= HEAD
        cur.append(it); y -= ROW if it[0] == "w" else HEAD
    pages_.append(cur); c = canvas.Canvas(path, pagesize=(W_ * mm, H_ * mm), invariant=1, pageCompression=1, initialFontName="LSR"); c.setTitle("Cutting sheet for the wires of the dart"); c.setAuthor(""); c.scale(mm, mm)
    def t(x, y, s, b=0, pt=9, a="l"): c.setFont("LSB" if b else "LSR", pt / mm); {"l": c.drawString, "r": c.drawRightString, "c": c.drawCentredString}[a](x, y, s)
    for k, P in enumerate(pages_):
        if k: c.scale(mm, mm)
        said = set()
        c.setFillColor(black); c.setStrokeColor(black); t(10, 197, "Cutting sheet: every wire at its true length", 1, 15); t(287, 197, f"Page {k + 1} of {len(pages_)}", 0, 10, "r")
        t(10, 190.5, "Print at 100 % (not \"fit to page\"). Then measure this line with a ruler. It must be exactly 100 mm long. If not, do not use the sheet.", 0, 9.5)
        c.setLineWidth(.3); c.line(X0, 184, X0 + 100, 184)
        for i in range(11): c.line(X0 + 10 * i, 184, X0 + 10 * i, 184 + (3 if i % 5 == 0 else 1.8))
        t(X0, 180.2, "0", 0, 8, "c"); t(X0 + 50, 180.2, "50", 0, 8, "c"); t(X0 + 100, 180.2, "100 mm", 0, 8, "c"); t(X0 + 112, 184, "Lay the wire on its strip and cut. Write the number on tape on both ends.", 0, 9.5); t(X0 + 112, 179.6, "Light ends of a strip: take the plastic off there.", 0, 9.5); y = TOP
        for it in P:
            if it[0] in "hc":
                _, g, col, L = it; y -= HEAD; c.setLineWidth(.25); c.line(10, y + 5.6, 287, y + 5.6); t(10, y + 1.2, f"{col[0].upper() + col[1:]}, {THICK[g][0]} ({g} AWG)" + (", continued" if it[0] == "c" else f": {len(L)} wire{'s' if len(L) > 1 else ''}, {sum(w['len'] for w in L)} mm together"), 1, 10.5)
            else:
                w = it[1]; y -= ROW; n, L = w["n"], w["len"]; h = 3.4; yb = y + 4.4; s0, s1 = strips(w); c.setLineWidth(.25); c.rect(10, yb, h, h); t(26, yb + .1, str(n), 1, 13, "r"); t(X0 - 4, yb + .4, f"{L} mm", 1, 10.5, "r"); t(28.5, yb + .5, w["col"], 0, 8.5)
                c.setFillColor(HexColor(COL[w["col"]])); c.rect(X0, yb, L, h, stroke=0, fill=1)
                if w["col"] == "red/white":
                    c.setFillColor(white)
                    for i in range(int(L // 8) + 1): c.rect(X0 + 8 * i, yb, min(4, max(0, L - 8 * i)), h, stroke=0, fill=1)
                c.setFillColor(HexColor("#e2e2e2")); c.rect(X0, yb, s0, h, stroke=0, fill=1); c.rect(X0 + L - s1, yb, s1, h, stroke=0, fill=1); c.setLineWidth(.2); c.line(X0 + s0, yb, X0 + s0, yb + h); c.line(X0 + L - s1, yb, X0 + L - s1, yb + h); c.rect(X0, yb, L, h); c.setLineWidth(.3)
                for x in (X0, X0 + L): c.line(x, yb - .9, x, yb + h + .9)
                s = f"{plain(w['a'])}  to  {plain(w['b'])}"
                for a_, b_ in (("front motor driver", "DRV#1"), ("rear motor driver", "DRV#2")):         # the run sheet's name for it, once on every page
                    if a_ in s and b_ not in said: said.add(b_); s = s.replace(a_, f"{a_} ({b_})", 1)
                c.setFillColor(black); t(X0 + 1.5, y + 0.9, s, 0, 9.5); done.append((n, k + 1, L))
        t(10, 6, "Lengths are calculated from the drawings of the dart, not measured on a finished one. They already have room for both joints.", 0, 8); c.showPage()
    c.save(); return done

def main():
    a = [os.path.abspath(x) if os.path.isabs(x) else os.path.join(HERE, x) for x in sys.argv[1:3]]; D = load(*(a or [None, None])); html_, pages = page(D); out = f"{D['PK']}/wire_guide.html"; open(out, "w", encoding="utf-8").write(html_)
    import round37; pdf = round37.pdf(D["PK"], "wire_cutting_sheet"); done = cutting_sheet(D, pdf); assert sorted(n for n, _, _ in done) == sorted(D["wires"]), "cutting sheet: a wire is missing"
    print(f"wrote {out}: {len(D['wires'])} wires, {sum(p['kind'] == 'wire' for p in pages)} wire pages of {len(pages)}, {len(html_) // 1024} kB"); print(f"wrote {pdf}: {len(done)} strips on {max(p for _, p, _ in done)} pages")
    L = compare(D); print(f"the sources disagree in {len(L)} places:"); [print(f"  {lv:6s} {t}") for lv, t in sorted(L, key=lambda x: ("MUST", "SHOULD", "NICE").index(x[0]))]
    return 1 if any(lv == "MUST" for lv, _ in L) else 0
if __name__ == "__main__": sys.exit(main())
