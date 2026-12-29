"""Wire guide for the launcher's electronics: one web page that leads through the wiring one wire at a time.
  kedge/.venv/bin/python docs/build/wire_guide_launcher.py      -> docs/build/wire_guide_launcher.html (one file, works offline);
     prints every place where the sources disagree. The page itself (look, drawing, ticks) is the one of kedge/wireguide37.py.
Nothing about a connection is typed here: the wires come from the wiring table in docs/build/ELECTRONICS_BUILD.md section 5.4, the resistors from
firmware/base/WIRING.md section 2, and compare() holds both against firmware/base/grappstar_base/pins.h, the sketch, WIRING.md section 1,
electronics/base_d51.dot and SYSTEM_ELECTRICAL.md. Every number a meter must show is worked out from the wires that are in by then (class Net). Places of
boards and windows in the box: base/cad/parts/_frame_ebay.py and _frame_ebay_d51.py; places of levers, motor and box on the deck: base/out/d51/asm.json.
What is typed: plain names, the order of work, the places on the small hole board (LAY, checked against WIRING.md), how the wires lie on the table, and
sentences; every rule carries the words of the paper it stands on (rule()), and the program stops if they are gone. test_wire_guide_launcher.py checks it."""
import ast, json, math, os, re, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, "kedge"))
import wireguide37 as W                                                                                 # the page, the small drawings and the drawing helpers
from wireguide37 import rect, poly, circ, text, f1, esc, flat, read, S_, sec
B = os.path.join(ROOT, "firmware", "base"); G = os.path.join(B, "grappstar_base"); OUTF = os.path.join(HERE, "wire_guide_launcher.html")
SRC = dict(EB=f"{HERE}/ELECTRONICS_BUILD.md", WI=f"{B}/WIRING.md", BT=f"{B}/BENCH_TEST.md", RD=f"{B}/README.md", CA=f"{B}/CALIBRATION.md", SY=f"{HERE}/SYSTEM_ELECTRICAL.md", S5=f"{ROOT}/base/stages/5_all_together/img/5_all_together.md",
           D51=f"{ROOT}/base/spec/D51.md", PINS=f"{G}/pins.h", CONF=f"{G}/config.h", INO=f"{G}/grappstar_base.ino", LOGIC=f"{G}/base_logic.h", DOT=f"{HERE}/electronics/base_d51.dot", ASM=f"{ROOT}/base/out/d51/asm.json", EBAY=f"{ROOT}/base/cad/parts/_frame_ebay.py", EBAY51=f"{ROOT}/base/cad/parts/_frame_ebay_d51.py")
_T = {}
def src(k):
    if k not in _T: _T[k] = read(SRC[k])
    return _T[k]
def rule(k, quote, plain=""):
    """a rule in plain words; the words it stands on must still be in the paper"""
    if flat(quote).strip() not in flat(src(k)): raise SystemExit(f"wire_guide_launcher: {os.path.relpath(SRC[k], ROOT)} no longer says: {quote}")
    return plain
def table(k, head, after=""):
    """the rows of the first table whose first line starts with `head`, behind the heading `after`"""
    L = src(k)[src(k).index(after):].split("\n"); i = next(i for i, l in enumerate(L) if l.startswith(head)); o = []
    for l in L[i + 2:]:
        if not l.startswith("|"): break
        o.append([c.strip() for c in l.strip().strip("|").split("|")])
    return o
def consts(k, env):
    """the plain numbers and tables at the top of a CAD file, without loading the CAD"""
    for n in ast.parse(src(k)).body:
        if isinstance(n, ast.Assign):
            try: exec(compile(ast.Module([n], []), k, "exec"), env)
            except Exception: pass
    return env

# ------------------------------------------------------------------ 1. the parts and their pads
DEV = {
    "esp": dict(the="the small computer", mark="ESP32-S3", look="Black board, as long as a finger, two USB sockets side by side."),
    "bts": dict(the="the motor driver", mark="BTS7960, IBT-2", look="Board with a big black metal block under it, 4 big screws and 8 pins."),
    "btsu": dict(the="the motor driver, underside", mark="BTS7960", look=""),
    "hb": dict(the="the small hole board", mark="perfboard", look="Only holes. Cut it to 55 x 31 mm. You solder three resistors on it."),
    "lead": dict(the="the lead with the fuse", mark="XT60 lead #2", look="Thick red and black wire, a 20 A fuse in the red one, a yellow plug at the end."),
    "mot": dict(the="the big motor", mark="wiper motor", look="Two wires are used: red and black. A third wire gets tape on its end."),
    "swh": dict(the="the right lever", mark="SW_HOME", look="Green lever on the right wall of the rail. The sled presses it at the front."),
    "sws": dict(the="the left lever", mark="SW_SEATED", look="The same lever on the left wall. The dart presses it."),
    "swi": dict(the="the gear lever", mark="SW_INDEX", look="The same lever on the gear stand, under the main gear."),
    "leg": dict(the="the free leg of the large resistor", mark="100 k", look=""),
}
cap1 = lambda t: t[0].upper() + t[1:]
# The two pin rows from the antenna end down: Espressif, ESP32-S3-DevKitC-1 v1.1 user guide, tables J1 and J3 (docs.espressif.com). Antenna up: J1 is the left row
J1 = "3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V G".split(); J3 = "G TX RX 1 2 42 41 40 39 38 37 36 35 0 45 48 47 21 20 19 G G".split()
# The driver (IBT-2), seen from above with the header left and the screws right: Handson Technology, BTS7960 user guide (drawing and photos). x from the header's edge, y from the capacitor's side
HDR = {"GND": (2.4, 31.1), "L_IS": (2.4, 33.6), "L_EN": (2.4, 36.2), "LPWM": (2.4, 38.7), "VCC": (4.9, 31.1), "R_IS": (4.9, 33.6), "R_EN": (4.9, 36.2), "RPWM": (4.9, 38.7)}
SCR = {"B-": (43.9, 23.9), "B+": (43.9, 28.9), "M+": (43.9, 33.9), "M-": (43.9, 38.9)}; BW, BH = 49.4, 49.66
# The hole board: which hole (row, hole; from the top left, counted from 1) takes which end. The papers name only the four joints; this way to lay them out is ours
NODE = {"IS": "IS", "GPIO1": "1", "GPIO2": "2", "GND": "GND"}
LAY = {"L1-8": {"1": (3, 3)}, "1uF": {"1": (3, 4), "GND": (9, 4)}, "680": {"1": (3, 6), "GND": (9, 6)}, "1k": {"1": (3, 7), "IS": (3, 11)}, "L1-7": {"IS": (3, 12)}, "L6-2": {"2": (3, 15)}, "100nF": {"2": (3, 16), "GND": (9, 16)}, "22k": {"2": (3, 18), "GND": (9, 18)}, "L6-1": {"2": (3, 19)}, "L1-9": {"GND": (9, 3)}}
HOLE = lambda r, h: (2.1 + 2.54 * (h - 1), 1.5 + 2.54 * (r - 1))
# which of the four GND pins: left row bottom, right row top, right row bottom (two)
GPIN = {"G1": ("L", 21), "G2": ("R", 0), "G3": ("R", 20), "G4": ("R", 21)}; GUSE = {"L1-6": "G1", "L1-9": "G4", "S21": "G3", "S41": "G2", "L4-1": "G3", "L4-2": "G2", "L4-3": "G2"}
def esp_pads():
    o = {}
    for side, J, u in (("L", J1, 1.27), ("R", J3, 24.13)):
        for i, p in enumerate(J):
            k = next((g for g, v in GPIN.items() if v == (side, i)), None) or (p if p not in o else p + "b"); o[k] = (u, 7.9 + 2.54 * i, side, "GND" if p == "G" else p)
    return o
ESP = esp_pads()
def pads():
    """{(part, pad): (u, v, side of its label, label)} in the part's own drawing"""
    P = {("esp", k): v for k, v in ESP.items()}
    for k, (u, v) in HDR.items(): P[("bts", k)] = (u, v, "L" if u < 3 else "R", k); P[("btsu", k)] = (BW - u, v, "R" if u < 3 else "L", k)
    for k, (u, v) in SCR.items(): P[("bts", k)] = (u, v, "R", k); P[("btsu", k)] = (BW - u, v, "L", k)
    for i, d in LAY.items():
        for n, (r, h) in d.items(): P[("hb", f"{n}@{i}")] = (*HOLE(r, h), "U" if r < 6 else "D", n)
    P[("lead", "red")] = (6, 7, "U", "red wire"); P[("lead", "black")] = (6, 15, "D", "black wire"); P[("mot", "red")] = (4, 9, "U", "red wire"); P[("mot", "black")] = (4, 16, "D", "black wire")
    for d in ("swh", "sws", "swi"): P[(d, "A")] = (27, 16.5, "D", "screw A"); P[(d, "B")] = (27, 8.6, "U", "screw B")
    P[("leg", "free")] = (10, 9, "U", "free leg"); return P

# ------------------------------------------------------------------ 2. the wires, from the papers
def ohms(t):
    m = re.match(r"([\d.]+) ?(k|R|ohm)?", t); return float(m[1]) * (1000 if m[2] == "k" else 1)
def end_of(t, side):
    """the words of the wiring table -> (part, pad)"""
    for rx, f in ((r"ESP32 GPIO(\d+)", lambda m: ("esp", m[1])), (r"ESP32 3V3", lambda m: ("esp", "3V3")), (r"ESP32 GND", lambda m: ("esp", "GND")), (r"BTS7960 (RPWM|LPWM|R_EN|L_EN|VCC|GND)$", lambda m: ("bts", m[1])),
                  (r"BTS7960 (R_IS) and L_IS", lambda m: ("btsu", m[1])), (r"hole board, IS input", lambda m: ("hb", "IS")), (r"hole board, GPIO(\d) node", lambda m: ("hb", m[1])), (r"hole board GND", lambda m: ("hb", "GND")), (r"BTS7960 B\+ screw: 100 k", lambda m: ("leg", "free")),
                  (r"Y harness, lead #2", lambda m: ("lead", side)), (r"BTS7960 B\+ / B- screws", lambda m: ("bts", {"red": "B+", "black": "B-"}[side])), (r"BTS7960 M\+ / M- screws", lambda m: ("bts", {"red": "M+", "black": "M-"}[side])), (r"motor red / black", lambda m: ("mot", side)),
                  (r"SW_HOME", lambda m: ("swh", None)), (r"SW_SEATED", lambda m: ("sws", None)), (r"SW_INDEX", lambda m: ("swi", None))):
        m = re.match(rx, t)
        if m: return f(m)
    raise SystemExit(f"wire_guide_launcher: no part known for: {t}")
def load():
    """everything the page needs. items = {id: {a, b, col, len, g, note, R}} in the words of the wiring table and of WIRING.md's table of resistors"""
    I = {}; rows = {r[0]: r for r in table("EB", "| ID | From | To | Colour | Gauge | Length | Note |")}
    for id_, (_, a, b, col, g, ln, note) in rows.items():
        if id_ in ("P1", "S1"): continue
        col = re.sub(r" \(.*|^pink or ", "", col)
        if id_ in ("P2", "P3"):
            for c in ("red", "black"): I[f"{id_} {c}"] = dict(a=end_of(a, c), b=end_of(b, c), col=c, g=g, len=ln, row=id_)
        elif id_.startswith("L4"):
            sw = end_of(a, None)[0]; gp = end_of(b, None)[1]; I[f"{id_} pin"] = dict(a=(sw, "A"), b=("esp", gp), col="white", g=g, len=ln, row=id_); I[f"{id_} GND"] = dict(a=(sw, "B"), b=("esp", GUSE[id_]), col="black", g=g, len=ln, row=id_)
        else: I[id_] = dict(a=end_of(a, None), b=end_of(b, None), col=col, g=g, len=ln, row=id_)
    # the resistors: WIRING.md section 2. The pull-downs and the link sit under the driver, the 100 k at the B+ joint, the rest on the hole board
    R = {}
    for r in table("WI", "| Part | From | To | Why |"):
        if "fuse" in r[0]: continue
        R[(ohms(r[0]) if "uF" not in r[0] else None, r[1])] = r
    for (val, fr), r in R.items():
        t = r[2]
        if fr.startswith("BTS7960 R_EN"): I["10k R"] = dict(a=("btsu", "R_EN"), b=("btsu", "GND"), R=val)
        elif fr.startswith("BTS7960 L_EN"): I["10k L"] = dict(a=("btsu", "L_EN"), b=("btsu", "GND"), R=val)
        elif fr.startswith("R_IS + L_IS"): assert t == "GPIO1"; I["1k"] = dict(a=("hb", "IS"), b=("hb", "1"), R=val); I["link"] = dict(a=("btsu", "R_IS"), b=("btsu", "L_IS"), R=0.0)
        elif fr.startswith("GPIO1") and val: assert t == "GND"; I["680"] = dict(a=("hb", "1"), b=("hb", "GND"), R=val)
        elif fr.startswith("GPIO1"): assert t == "GND"; I["1uF"] = dict(a=("hb", "1"), b=("hb", "GND"), R=None)
        elif fr.startswith("BTS7960 B+ screw"): assert "to GPIO2" in t; I["100k"] = dict(a=("btsu", "B+"), b=("leg", "free"), R=val)
        elif fr.startswith("GPIO2"): assert t == "GND"; I["22k"] = dict(a=("hb", "2"), b=("hb", "GND"), R=val)
        else: raise SystemExit(f"wire_guide_launcher: a new part in WIRING.md section 2: {r}")
    rule("WI", "Optional: 100 nF from GPIO2 to GND"); I["100nF"] = dict(a=("hb", "2"), b=("hb", "GND"), R=None)
    # the wires that stand in for the levers on the table: BENCH_TEST.md part 1
    m = re.search(r"pin \*\*(\d+) to GND\*\* and pin \*\*(\d+) to GND\*\* joined all the\s+time.*?a wire on pin \*\*(\d+)\*\* loose", src("BT")); assert m, "BENCH_TEST.md part 1: the stand-in wires"
    for p in m.groups()[:2]: I[f"S{p}"] = dict(a=("esp", p), b=("esp", GUSE[f"S{p}"]), col="grey", g="jumper", len="any", row="")
    I[f"S{m[3]}"] = dict(a=("esp", m[3]), b=None, col="grey", g="jumper", len="any", row="")
    for k, w in I.items():
        w["id"] = k
        for e in "ab":
            if w[e] and w[e][0] == "hb": n = w[e][1]; assert n in LAY.get(k, {}), (k, n); w[e] = ("hb", f"{n}@{k}")
            if w[e] == ("esp", "GND"): w[e] = ("esp", GUSE[k])
    for k, d in LAY.items(): assert {I[k][e][1] for e in "ab" if I[k][e][0] == "hb"} == {f"{n}@{k}" for n in d}, f"the hole board's places of {k} do not fit WIRING.md"
    E = consts("EBAY51", {"E": None, **{k: v for k, v in consts("EBAY", {}).items()}}); fw = re.search(r'GB_FW_VERSION "base-([\d.]+)"', src("LOGIC"))[1]
    return dict(I=I, rows=rows, P=pads(), box=E, fw=fw, asm=json.loads(src("ASM")), pins=dict(re.findall(r"#define (PIN_\w+)\s+(\d+)", src("PINS"))))

class Net:
    """what is joined by the wires that are in: ohms between any two pads. Known inside the boards: the four GND pins and the two 3V3 pins of the small computer are one,
    the driver joins its GND to B- (ELECTRONICS_BUILD 5.1), its 8 pins are the same above and below, the motor's winding is about 1 ohm (5.6 B10)"""
    def __init__(s, items):
        rule("EB", "the module joins it to B-"); rule("EB", "M+ to M- beeps (that is the motor's winding, about 1 ohm: normal)")
        s.par, s.res = {}, []
        for k in HDR | SCR: s.join(("bts", k), ("btsu", k))
        s.join(("bts", "GND"), ("bts", "B-")); [s.join(("esp", "G1"), ("esp", g)) for g in GPIN]; s.join(("esp", "3V3"), ("esp", "3V3b"))
        for w in items:
            if w["b"] is None or w["id"].startswith("P2"): continue
            if w.get("R", 0.0) is None: continue                                                        # a capacitor: open for the meter
            if w.get("R"): s.res.append((w["a"], w["b"], w["R"]))
            elif w["id"].startswith("P3"): s.join(w["a"], w["b"]); s.motor = 1
            else: s.join(w["a"], w["b"])
        if any(w["id"] == "P3 black" for w in items): s.res.append((("mot", "red"), ("mot", "black"), 1.0))
    def f(s, a):
        if a[0] == "hb": a = ("hb", a[1].split("@")[0])                                                   # every hole of a row is the same joint
        while s.par.get(a, a) != a: a = s.par[a]
        return a
    def join(s, a, b): s.par[s.f(a)] = s.f(b)
    def ohm(s, a, b):
        import numpy as np
        a, b = s.f(a), s.f(b)
        if a == b: return 0.0
        N = {}; [N.setdefault(s.f(x), len(N)) for r in s.res for x in r[:2]]
        if a not in N or b not in N: return math.inf
        L = np.zeros((len(N), len(N)))
        for p, q, r in s.res:
            i, j = N[s.f(p)], N[s.f(q)]
            if i != j: L[i, i] += 1 / r; L[j, j] += 1 / r; L[i, j] -= 1 / r; L[j, i] -= 1 / r
        see = {N[a]}; todo = [N[a]]                                                                      # joined at all?
        while todo:
            i = todo.pop()
            for j in range(len(N)):
                if L[i, j] and j not in see: see.add(j); todo.append(j)
        if N[b] not in see: return math.inf
        v = np.zeros(len(N)); v[N[a]], v[N[b]] = 1, -1; x = np.linalg.lstsq(L, v, rcond=None)[0]; return float(x[N[a]] - x[N[b]])

# ------------------------------------------------------------------ 3. do the papers and the program say the same?
def compare(D):
    I, pins = D["I"], D["pins"]; o = []; bad = lambda t, lv="MUST": o.append((lv, t)); gp = lambda k: next(w for w in I.values() if w["id"] == k)
    pin = {"RPWM": "PIN_RPWM", "LPWM": "PIN_LPWM", "R_EN": "PIN_REN", "L_EN": "PIN_LEN"}
    mine = {}
    for w in I.values():
        for x, y in ((w["a"], w["b"]), (w["b"], w["a"])):
            if x and y and x[0] == "esp" and x[1].isdigit() and not w["id"].startswith("S"): mine[x[1]] = (y, w["id"])
    want = {pins[v]: ("bts", k) for k, v in pin.items()} | {pins["PIN_WIPER_IS"]: ("hb", "1@L1-8"), pins["PIN_VBAT"]: ("hb", "2@L6-2"), pins["PIN_SW_HOME"]: ("swh", "A"), pins["PIN_SW_SEATED"]: ("sws", "A"), pins["PIN_SW_INDEX"]: ("swi", "A")}
    for p in sorted(set(want) | set(mine), key=int):
        if mine.get(p, (None,))[0] != want.get(p): bad(f"pin {p}: the program (pins.h) has {want.get(p)}, the wiring table in ELECTRONICS_BUILD 5.4 {mine.get(p)}")
    for k, t in (("WI", "| GPIO | Name in pins.h |"), ("EB", "| GPIO | Name in `pins.h` |")):
        for r in table(k, t):
            n = r[1].strip("`")
            if n and pins.get(n) != r[0]: bad(f"{os.path.basename(SRC[k])}, pin table: {n} is {r[0]}, pins.h says {pins.get(n)}")
            if n in pin.values() and {v: k_ for k_, v in pin.items()}[n] not in r[2]: bad(f"{os.path.basename(SRC[k])}, pin table: {n} goes to {r[2]}")
    # what the program does with the pins
    i = flat(src("INO")); c = src("CONF")
    if "SW_PINS[N_SW_PINS] = {PIN_SW_HOME, PIN_SW_SEATED, PIN_SW_INDEX}" not in i or "enum SwId { SW_HOME, SW_SEATED, SW_INDEX, SW_COUNT }" not in c or 'SW_TEL[SW_COUNT] = {"H", "S", "I"}' not in c: bad("the program's order of the three levers, or their letters H, S, I, have changed")
    if "pwmWrite(PIN_RPWM, 0, dir > 0 ? duty : 0)" not in i or "pwmWrite(PIN_LPWM, 1, dir < 0 ? duty : 0)" not in i: bad("the program's RPWM / LPWM no longer are dir 1 / dir -1")
    if "(100.0f + 22.0f) / 22.0f" not in c or (I["100k"]["R"], I["22k"]["R"]) != (100e3, 22e3): bad("the battery divider: the program and WIRING.md have other resistors")
    # the diagram
    node = {"bts": "bts", "esp": "esp", "pb": "hb", "swh": "swh", "sws": "sws", "swi": "swi", "lead2": "lead", "wiper": "mot"}; port = {"rpwm": "RPWM", "lpwm": "LPWM", "ren": "R_EN", "len": "L_EN", "vcc": "VCC", "bp": "B+", "bm": "B-", "mp": "M+", "mm": "M-", "ris": "R_IS", "v33": "3V3", "isin": "IS", "isout": "1", "vbin": "2", "vbout": "2", "p": "red", "m": "black", "r": "red", "b": "black"}
    def dp(x):
        n, _, q = x.partition(":"); q = port.get(q, "GND" if q.startswith("gnd") else q[1:] if re.match(r"g\d", q) else q); return node.get(n, n), q
    def mp(e, k): d, q = e; return ("bts" if d in ("btsu", "leg") else d), ("GND" if d == "esp" and q in GPIN else "B+" if d == "leg" else q.split("@")[0] if d == "hb" else "" if d.startswith("sw") else q)
    dot = {}
    for a, b, lb in re.findall(r"^\s*([\w:]+) -- ([\w:]+)\s+\[.*?label=\"([^\"]*)\"", src("DOT"), re.M):
        m = re.match(r"(L\d-\d|P[23])", lb)
        if m: dot.setdefault(m[1], set()).add(frozenset([dp(a), dp(b)]))
    for r in sorted({w["row"] for w in I.values() if w.get("row")}):
        m_ = {frozenset([mp(w["a"], w), mp(w["b"], w)]) for w in I.values() if w.get("row") == r}; have = dot.get(r)
        if r in ("L4-1", "L4-2", "L4-3"): m_ = {x for x in m_ if ("esp", "GND") not in x}
        if have is None: bad(f"base_d51.dot has no wire {r}", "SHOULD"); continue
        have = {x for x in have if not any(d == "y" for d, _ in x)}
        if not m_ <= have: bad(f"wire {r}: base_d51.dot says {[sorted(x) for x in have]}, the wiring table {[sorted(x) for x in m_]}")
    # the pages for the whole rover
    s = flat(src("SY"))
    for q in (f"(GPIO {pins['PIN_RPWM']}, {pins['PIN_LPWM']}, {pins['PIN_REN']}, {pins['PIN_LEN']}, IS on {pins['PIN_WIPER_IS']})", f"SW_HOME (GPIO{pins['PIN_SW_HOME']}), SW_SEATED (GPIO{pins['PIN_SW_SEATED']}), SW_INDEX (GPIO{pins['PIN_SW_INDEX']})"):
        if q not in s: bad(f"SYSTEM_ELECTRICAL.md section 3 no longer says {q}")
    if "the 22 k goes from the pin to GND at the ESP32" in s: bad("SYSTEM_ELECTRICAL.md section 3, L6: the 22 k resistor sits at the small computer; ELECTRONICS_BUILD 5.4 and the diagram have it on the hole board (this page: hole board; the same joint)", "NICE")
    if re.search(r"one motor driver, five resistors", flat(src("WI"))): bad("WIRING.md, page 1: \"five resistors for measuring and safety\"; its own table and list have six (10 k, 10 k, 1 k, 680 R, 100 k, 22 k)", "NICE")
    if "take it (amps_per_volt 18.1)" in flat(src("WI")): bad("WIRING.md section 2 prefers 470 ohm to 680 ohm at pin 1 if you have one (a fault puts 4.8 V on the pin with 680, 3.3 V with 470); all tables say 680 (this page: 680, and it tells about 470)", "SHOULD")
    m = re.search(r"thin wire \(about (\d+) cm long\)", flat(src("S5"))); need = {k: length3(p) for k, p in lever_ways(D).items()}
    for k, L in need.items():
        have = float(re.match(r"(\d+)", D["rows"][k][5])[1]) + 100
        if have < L + 20: bad(f"{k}: the wire is {have:.0f} mm with its plug half, its way {L:.0f} mm")
    if m and float(m[1]) * 10 + 100 < max(need.values()): bad(f"building sheet 5 (base/tools/stages.py) says to cut the lever wires {m[1]} cm; with the plug half that is {float(m[1]) * 10 + 100:.0f} mm, the way of the longest is {max(need.values()):.0f} mm (straight line {max(math.dist(p[0], p[-1]) for p in lever_ways(D).values()):.0f} mm); ELECTRONICS_BUILD now says 500 mm for the two on the rail", "SHOULD")
    if "screw head touching an M3 nut" in src("PINS"): bad("pins.h, comment: a contact is a screw head touching a nut, SW_SEATED is pressed by the dart's tail; built are two screw heads, and the dart's motor pod presses the left lever (WIRING.md section 5). Comment only", "NICE")
    term = re.search(r"cap = prim.cyl\(5.0, 17.0, bx \+ sx - 6.0, by \+ ([\d.]+)", src("EBAY"))
    if term and float(term[1]) < 20: bad("the box's CAD model of the motor driver has the capacitor on the wrong side of the screws (mirror image). Nothing collides, but on the real board M+ and M- end up nearer the rear wall and B+ and B- nearer the front wall, so the battery wires and the motor wires cross beside the board (12 mm of room)", "NICE")
    return o

# ------------------------------------------------------------------ 4. where things are on the deck (from the CAD), and the levers' ways
SC = 0.42                                                                                                # the whole launcher is drawn smaller
def world(D, name, joint=True):
    """the box round a part, on the deck: x to the front, y to the left, z up"""
    p = next(p for p in D["asm"]["parts"] if p["name"] == name); (a, b) = p["bbox"]; M = p["place"]; C = [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    return [tilt(D, q) if p["joint"] in ("launch_rail", "launch_carriage") else q for q in ([sum(M[i][j] * c[j] for j in range(3)) + M[i][3] for i in range(3)] for c in C)]
def tilt(D, q):
    j = next(j for j in D["asm"]["joints"] if j["name"] == "launch_rail"); t = math.radians(D["asm"]["params"]["D51"]["rail_deg"]); assert j["axis"] == [0.0, -1.0, 0.0]
    return [j["origin"][0] + q[0] * math.cos(t) - q[2] * math.sin(t), j["origin"][1] + q[1], j["origin"][2] + q[0] * math.sin(t) + q[2] * math.cos(t)]
def lever(D, sw):
    """the middle of a lever's two screws, on the deck"""
    n = {"swh": "launch_sw_home", "sws": "launch_sw_seated", "swi": "winch_sw_index"}[sw]; p = next(p for p in D["asm"]["parts"] if p["name"] == n); j = next(j for j in D["asm"]["joints"] if j["name"] == p["joint"]); M = p["place"]
    c = (25.0, (p["bbox"][0][1] + p["bbox"][1][1]) / 2, 3.0); q = [sum(M[i][k] * c[k] for k in range(3)) + M[i][3] + j["origin"][i] for i in range(3)]; return tilt(D, q) if j["parent"] == "launch_rail" else q
def box2deck(D, p):
    M = next(p for p in D["asm"]["parts"] if p["name"] == "frame_ebay")["place"]; return [sum(M[i][k] * p[k] for k in range(3)) + M[i][3] for i in range(3)]
def in_box(pad): u, v = ESP[pad][:2]; return 13.0 + u, 3.0 + 69.2 - v                                    # a pin of the small computer in the box's own x, y
def lever_ways(D):
    """the way of each lever's wire, in mm on the deck: lever, down the side plate, over the deck, through the window in the box's front wall, to its pin. Our own way, worked out from the drawings"""
    E = D["box"]; ex = ((E["EXIT"][0] + E["EXIT"][1]) / 2, E["W"], E["FLOOR"] + 7.0); o = {}
    for k, sw in (("L4-1", "swh"), ("L4-2", "sws"), ("L4-3", "swi")):
        a = lever(D, sw); x, y = in_box(D["I"][f"{k} pin"]["b"][1]); mid = [[100, a[1], 60], [30, a[1], -140]] if sw != "swi" else [[-30, 50, -150]]
        o[k] = [a, *mid, box2deck(D, ex), box2deck(D, (ex[0], ex[1] - 8, ex[2])), box2deck(D, (x + 8, y, ex[2])), box2deck(D, (x, y, E["ESP_Z"] - 8.5))]
    return o
def length3(P): return sum(math.dist(a, b) for a, b in zip(P, P[1:]))

# ------------------------------------------------------------------ 5. the drawings. Seen from above, millimetres; the boards at true size
COL = {**W.COL, "bare metal": "#c9c9c9"}
OFF = {"table": (0.0, 0.0), "under": (330.0, 0.0), "box": (420.0, 0.0), "whole": (640.0, 90.0)}          # where each drawing lies on the one big sheet
AT = {"table": {"esp": (0, 0), "bts": (78, -2), "hb": (32, 82), "lead": (140, 4), "mot": (140, 40)}, "under": {"btsu": (0, 0)}}
VIEWS = {"espT": (-10, -1.5, 45.4, 37), "espB": (-10, 34, 45.4, 38), "btsH": (-19, 19, 46, 34), "btsT": (29, 14, 36, 32), "btsuH": (22.5, 19, 46, 34), "btsuT": (-13, 14, 36, 32), "hbL": (-5, -8.5, 36, 47), "hbR": (25, -8.5, 36, 47), "lead": (-9, -3.5, 42, 28), "mot": (-9, -1, 40, 27), "swh": (-3, -8, 44, 33), "sws": (-3, -8, 44, 33), "swi": (-3, -8, 44, 33), "leg": (-8, -4, 42, 26)}
def view(e):
    d, p = e; u, v = PAD(e)[:2]
    return {"esp": "espT" if v < 36 else "espB", "bts": "btsT" if p in SCR else "btsH", "btsu": "btsuT" if p in SCR else "btsuH", "hb": "hbL" if u < 30 else "hbR"}.get(d, d)
_P = {}
def PAD(e): _P.update(_P or pads()); return _P[e]
def pid(e): return f"{e[0]}.{e[1]}"
def art(d):
    if d == "esp": return rect(3.75, 0, 18, 31.2, .6, "metal") + rect(0, 6.33, 25.4, 62.87, 1, "pcb") + rect(3.75, 6.3, 18, 25, .6, "metal") + rect(3.75, 0, 18, 6.3, .3, "chip") + text(12.7, 4.0, "antenna", "onchip") + text(12.7, 20, "ESP32-S3", "prt") + "".join(rect(u - 4.5, 62.6, 9, 7.6, 1, "metal") + text(u, 61.3, t, "prt") for u, t in ((6.0, "UART"), (19.4, "USB")))
    chips = rect(14, 11, 9.6, 10, .3, "chip") + rect(14, 22.6, 9.6, 10, .3, "chip")
    if d == "bts": return rect(0, 0, BW, BH, 2.4, "pcb") + "".join(circ(x, y, 1.6, "hole") for x in (4.7, 44.7) for y in (4.83, 44.83)) + chips + rect(1.0, 29.7, 5.3, 10.4, .3, "metal2") + circ(43.6, 14.9, 5, "chipc") + rect(37.6, 21.2, 11.8, 20.4, .6, "metal") + "".join(rect(45.8, v - 1.9, 3.6, 3.8, .3, "metal2") for v in (23.9, 28.9, 33.9, 38.9))
    if d == "btsu": return rect(0, 0, BW, BH, 2.4, "pcb") + "".join(circ(x, y, 1.6, "hole") for x in (4.7, 44.7) for y in (4.83, 44.83)) + rect(BW - 38.9, -0.4, 32.4, BH + .8, .4, "sink") + "".join(poly([(BW - 38.9 + 2.2 + 4 * i, -0.4), (BW - 38.9 + 2.2 + 4 * i, BH + .4)], "fin", False) for i in range(8)) + text(BW - 22.7, 11, "metal block", "onchip2")
    if d == "hb":
        o = rect(0, 0, 55, 31, .6, "pcb") + "".join(circ(*HOLE(r, h), .45, "dot") for r in range(1, 13) for h in range(1, 22))
        for n in NODE.values(): H = [x[n] for x in LAY.values() if n in x]; (u0, v), (u1, _) = HOLE(*min(H)), HOLE(*max(H)); o += poly([(u0, v), (u1, v)], "rail", False)
        return o + "".join(text(HOLE(1, h)[0], HOLE(r, 1)[1] + .8, t, "pen", a) for r, h, t, a in ((3, 9, "1", "middle"), (3, 13, "IS", "start"), (3, 20, "2", "start"), (9, 10, "GND", "middle")))
    if d == "lead": return poly([(9, 7), (14, 7)], "thr", False) + poly([(22, 7), (26, 8)], "thr", False) + poly([(9, 15), (22, 15), (26, 13)], "thb", False) + rect(13, 3.4, 10, 7.2, 1, "metal") + text(18, 7.9, "20 A", "prt") + rect(25.5, 5, 6.5, 11, 1.2, "yel") + poly([(5.5, 7), (9, 7)], "cu", False) + poly([(5.5, 15), (9, 15)], "cu", False)
    if d == "mot": return rect(6.5, 3, 25, 19.5, 6, "pcb") + rect(6.5, 6, 3, 13.5, .6, "metal") + circ(24, 12.7, 3.4, "metal") + "".join(rect(2.6, v - 1.0, 4.2, 2.0, .2, "metal") for v in (9, 16))
    if d in ("swh", "sws", "swi"): return rect(-2, 19, 42, 5.5, .4, "metal2") + rect(1, 5, 12, 14, 1, "grn") + circ(7, 12, 2.6, "hole") + text(7, 12.7, "C", "prt") + rect(12.6, 9, 18.5, 3.2, .4, "grn") + poly([(29, 12.2), (33.4, 12.2), (36.4, -4), (32.4, -4.8)], "grn") + rect(24.2, 6.2, 5.6, 2.3, .6, "metal") + rect(25.6, 12.2, 2.8, 2.1, .1, "metal") + rect(24.2, 15.4, 5.6, 2.2, .6, "metal") + rect(25.6, 17.6, 2.8, 3.8, .1, "metal")
    if d == "leg": return rect(24, 0, 12, 18, .6, "pcb") + circ(27, 9, 1.2, "pad") + text(30.2, 9.8, "B+", "prt", "start") + poly([(27, 9), (10, 9)], "rail", False) + rect(15.4, 7.6, 7, 2.8, .9, "res") + text(18.9, 9.8, "100 k", "prt")
    raise KeyError(d)
def padmark(e, id_=True):
    d, p = e; u, v = PAD(e)[:2]; k = f' data-pad="{esc(pid(e))}"' if id_ else ""
    if d == "esp": s = circ(u, v, .85, "pad") + circ(u, v, .4, "chipc")
    elif d in ("bts", "btsu"): s = circ(u, v, 1.35, "pad") + (poly([(u - 1, v - .5), (u + 1, v + .5)], "ln", False) if d == "bts" else "") if p in SCR else rect(u - .75, v - .75, 1.5, 1.5, .2, "pad")
    else: s = circ(u, v, .8, "pad")
    return f'<g class="pd"{k}>{s}</g>'
def parts_pads(d): return [e for e in pads() if e[0] == d]
def big(D):
    """every part enlarged: {view: (viewBox, svg)} and {pad: [view, u, v, way of its wire, label, its x, y, anchor]}"""
    V, Q = {}, {}; used = {w[e] for w in D["I"].values() for e in "ab" if w[e]} | {("bts", k) for k in HDR}
    for d in DEV:
        for e in parts_pads(d):
            u, v, side, lb = PAD(e); vw = view(e); V.setdefault(vw, ""); an = "middle"; ld = ""
            if d == "esp": tx, ty, an, way = (-0.9 if side == "L" else 26.3), v + .75, "end" if side == "L" else "start", (1, 0) if side == "L" else (-1, 0)
            elif d in ("bts", "btsu") and e[1] in HDR: k = -1 if side == "L" else 1; tx, ty, an, way = u + 12.2 * k, v + .75, "end" if k < 0 else "start", (k, 0); ld = poly([(u + k, v), (u + 11.5 * k, v)], "ld", False)
            elif d == "bts": tx, ty, an, way = 41.2, v + .75, "end", (1, 0)
            elif d == "btsu": tx, ty, an, way = -1.2, v + .75, "end", (1, 0); ld = poly([(-.6, v), (u - 1.4, v)], "ld", False)
            elif d == "hb": up = side == "U"; tx, ty, way = u, v + (-10.2 if up else 12.4), (0, -1 if up else 1)
            elif d in ("swh", "sws", "swi"): tx, ty, way = (17.5, 3.4, (.5, -.86)) if e[1] == "B" else (27, 23.2, (-1, .12))
            else: tx, ty, way = u, v + (-4.3 if side == "U" else 5.9), (-1, 0)
            Q[pid(e)] = [vw, round(u, 2), round(v, 2), way, lb, round(tx, 2), round(ty, 2), an]
            V[vw] += ld + padmark(e, False) + ("" if d == "hb" else text(tx, ty, lb, "lb" + ("" if e in used else " free"), an))
    return {k: (VIEWS[k], art({"espT": "esp", "espB": "esp", "btsH": "bts", "btsT": "bts", "btsuH": "btsu", "btsuT": "btsu", "hbL": "hb", "hbR": "hb"}.get(k, k)) + s) for k, s in V.items()}, Q
def on(panel, e):
    """a pad on the big sheet's drawing `panel`"""
    d, p = e; u, v = PAD(e)[:2]
    if panel == "box": x, y = in_box(p); return x, 124 - y
    if d == "btsu" and panel == "table": return AT["table"]["bts"][0] + BW - u, AT["table"]["bts"][1] + v
    if d == "leg": return (193 - 78, 41) if panel == "table" else (20, 54)
    a, b = AT[panel][d]; return a + u, b + v
def way(D, k):
    """[(drawing, [(u, v)], (where its body sits, upright?))]: how a wire or a resistor is drawn. The wires on the table lie loose: only their ends count"""
    w = D["I"][k]; n = {"L1-1": 0, "L1-2": 1, "L1-3": 2, "L1-4": 3, "L1-5": -1, "L1-6": 4}
    if k in n: (u, v), (x, y) = on("table", w["a"]), on("table", w["b"]); i = n[k]; return [("table", [(u, v), (30, v), (72 - 2.4 * (i if i > 0 else -i * .4), y), (x, y)], None)]
    if k.startswith("L4"):
        P = lever_ways(D)[k[:4]]; q = 1.3 if k.endswith("GND") else -1.3; x, y = on("box", w["b"]); a, b = OFF["whole"]; sc = lambda p: (-p[1] * SC + q * .6, -p[0] * SC + q * .3); E = D["box"]; ex = (E["EXIT"][0] + E["EXIT"][1]) / 2 + q
        return [("whole", [sc(p) for p in P], None), ("box", [(ex, 0), (ex, 9), (max(x + 9, 48) + q, y + q), (x, y)], None)]
    M = {"10k R": ("under", [(50, 37.2), (60, 37.2), (60, 28.6), (50, 28.6)], (60, 32.9, 1)), "10k L": ("under", [(50, 38.8), (66, 38.8), (66, 26.6), (47, 26.6)], (66, 32.7, 1)), "link": ("under", [], None), "100k": ("under", [(5.5, 41), (20, 54)], (14, 48.6, 0)),
         "1k": ("table", [], "m"), "680": ("table", [], "m"), "22k": ("table", [], "m"), "1uF": ("table", [], "m"), "100nF": ("table", [], "m"),
         "L1-7": ("table", [(76, 33.6), (72, 60), (60, 74)], None), "L1-8": ("table", [(34, 82), (31, 70), (31, 15.5)], None), "L1-9": ("table", [(28, 103.8), (28, 61.2)], None), "L6-1": ("table", [(115, 56), (92, 74), (79.8, 78)], None), "L6-2": ("table", [(69.8, 76), (36, 60), (36, 18.1)], None),
         "P2 red": ("table", [(141, 11), (134, 26.9)], None), "P2 black": ("table", [(138, 19), (132, 21.9)], None), "P3 red": ("table", [(133, 31.9), (138, 49)], None), "P3 black": ("table", [(130, 36.9), (134, 56)], None),
         "S21": ("table", [(29.5, 51.1), (29.5, 58.7)], None), "S41": ("table", [(28.5, 23.1), (28.5, 7.9)], None), "S40": ("table", [(40, 25.7), (52, 31), (58, 40)], None)}[k]
    a = on(M[0], w["a"]); b = [on(M[0], w["b"])] if w["b"] else []; P = [a, *M[1], *b]; m = M[2]
    if m == "m": m = ((a[0] + b[0][0]) / 2, (a[1] + b[0][1]) / 2, int(abs(a[1] - b[0][1]) > abs(a[0] - b[0][0])))
    o = [(M[0], P, m)]
    if k == "100k": o.append(("table", [on("table", ("btsu", "B+")), (115, 26.9), on("table", w["b"])], (115, 33.5, 1)))
    return o
VAL = {"10k R": "10 k", "10k L": "10 k", "link": "", "1k": "1 k", "680": "680", "1uF": "1 uF", "100nF": "100 n", "100k": "100 k", "22k": "22 k"}
def body(k, m):
    """the resistor or capacitor itself, on its wire"""
    x, y, up = m; t = VAL[k]
    if k == "1uF": return circ(x, y, 2.9, "res") + rect(x - 2.2, y + 1.5, 4.4, .8, .2, "chipc") + text(x, y + .4, t, "prt")
    w_, h = (2.9, 6.8) if up else (6.8, 2.9); return rect(x - w_ / 2, y - h / 2, w_, h, .9, "res") + (f'<text transform="translate({f1(x + .6)} {f1(y)}) rotate(-90)" class="prt" text-anchor="middle">{t}</text>' if up else text(x, y + .7, t, "prt"))
def swire(id_, uv, col, pan, inner=""):
    a, b = OFF[pan]; d = "M" + "L".join(f"{f1(u + a)} {f1(v + b)}" for u, v in uv); u = lambda c, more="": f'<use href="#{id_}" class="{c}"{more}/>'
    return f'<g class="w" id="g{id_}" data-p="{pan}"><path id="{id_}" d="{d}"/>' + u("h") + u("c") + u("k", f' stroke="{COL[col]}"') + (u("s") if col == "red/white" else "") + (f'<g transform="translate({f1(a)} {f1(b)})">{inner}</g>' if inner else "") + "</g>"
WNAME = lambda k: "g" + re.sub(r"\W", "", k)
def hull(P):
    P = sorted(set((round(a, 1), round(b, 1)) for a, b in P)); o = []
    for S in (P, P[::-1]):
        h = []
        for p in S:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        o += h[:-1]
    return o
LEVERAT = lambda D, sw: (lambda q: (-q[1] * SC, -q[0] * SC))(lever(D, sw))
def the_map(D):
    E = D["box"]; s = ""; nm = lambda x, y, t, a="middle": "".join(text(x, y, l, "bn", a, f' dy="{f1((i - (len(t.split("|")) - 1) / 2) * 1.05)}em"') for i, l in enumerate(t.split("|")))
    def lbl(e, x, y, t, a, u, v): return f'<g class="lbl" data-of="{esc(pid(e))}"><path class="ld" d="M{f1(u)} {f1(v)}L{f1(x)} {f1(y - .7)}"/>' + text(x, y, t, "", a) + "</g>"
    for pan, (ox, oy) in OFF.items():
        t = f'<g class="panel" id="pl-{pan}" transform="translate({f1(ox)} {f1(oy)})">'
        if pan in AT:
            for d, (a, b) in AT[pan].items(): t += f'<g class="dv" id="d-{d}"><g transform="translate({f1(a)} {f1(b)})">{art(d)}{"".join(padmark(e) for e in parts_pads(d))}</g></g>'
        if pan == "table":
            t += nm(12.7, 41, "small|computer") + nm(100, 6, "motor driver") + nm(59.5, 119, "small hole board") + nm(157, 1, "lead with the fuse") + nm(159, 68, "big motor") + poly([(181, 12.5), (189, 12.5), (189, 84)], "thr", False) + poly([(181, 16.5), (183.5, 16.5), (183.5, 84)], "thb", False) + rect(176, 9, 6.5, 11, 1.2, "yel") + rect(151, 82, 42, 32, 3, "pcb") + nm(172, 98, "big battery")
        if pan == "under": t += nm(BW / 2, 25, "motor driver,|turned over")
        if pan == "box":
            L, H = E["L"], E["W"]; Y = lambda y: H - y; ex, ey, _ = E["PLACE"]["esp32"]; bx, by, _ = E["PLACE"]["bts7960"]; fx, fy, _ = E["PLACE"]["fuse"]; fl, fw_, _ = E["BOARD"]["fuse"]["body"]; pa, pb, pt_ = E["PERF"]; px = (E["PERF_HOLES"][0][0] + E["PERF_HOLES"][1][0]) / 2; py = E["WALL"] + E["PERF_STAND"]
            fy += 8.0; assert "FUSE_DY = 8.0" in src("EBAY51")
            t += rect(0, 0, L, H, 1, "tray") + rect(E["WALL"], E["WALL"], L - 2 * E["WALL"], H - 2 * E["WALL"], .6, "win") + rect(E["EXIT"][0], -.6, E["EXIT"][1] - E["EXIT"][0], 3.6, 0, "gap") + rect(E["XT60_X"] - 8.25, H - 3, 16.5, 3.6, 0, "gap") + rect(ex + 19.4 - E["USB_OPEN"][0] / 2, H - 3, E["USB_OPEN"][0], 3.6, 0, "gap")
            t += f'<g transform="translate({f1(ex)} {f1(Y(ey + 69.2))})">{art("esp")}{"".join(padmark(e, False) for e in parts_pads("esp"))}</g><g transform="translate({f1(bx)} {f1(Y(by + BW))})">{art("bts")}{"".join(padmark(e, False) for e in parts_pads("bts"))}</g>' + rect(fx, Y(fy + fw_), fl, fw_, 2, "metal") + rect(px - pa / 2, Y(py + pt_), pa, pt_, 0, "res") + rect(px - pa / 2 - 2.6, Y(py + 4), 5, 6.4, 0, "metal2") + rect(px + pa / 2 - 2.4, Y(py + 4), 5, 6.4, 0, "metal2")
            t += nm(ex + 12.7, Y(ey + 28), "small|computer") + nm(bx + 24, 20, "motor driver") + nm(fx + fl / 2, Y(fy + fw_ / 2), "fuse 20 A") + nm(px, Y(py) - 5, "hole board, upright") + text(62, -6.5, "front wall", "cp") + text(24, H + 8, "USB cable", "cp") + text(E["XT60_X"], H + 8, "yellow plug", "cp")
        if pan == "whole":
            q = lambda P: [(-p[1] * SC, -p[0] * SC) for p in P]
            for n, c in (("frame_deck_1", "tray"), ("frame_deck_2", "tray"), ("winch_frame", "metal2"), ("frame_ebay", "bx"), ("base_jetson", "pcb"), ("motor_gearbox", "metal"), ("launch_side_l", "rl"), ("launch_side_r", "rl"), ("launch_rail_rear", "rl"), ("launch_rail_front", "rl"), ("launch_carriage_yoke", "sled")):                  # the sled as the CAD file has it: at the front
                t += poly(hull(q(world(D, n))), c)
            for sw in ("swh", "sws", "swi"): u, v = LEVERAT(D, sw); t += circ(u, v, 2.0, "grn")
            c = lambda n: (lambda P: (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)))(q(world(D, n)))
            bx_ = c("frame_ebay"); t += nm(bx_[0] - 6, bx_[1] + 6, "box") + nm(c("base_jetson")[0] + 5, c("base_jetson")[1] + 12, "Jetson") + nm(*c("launch_carriage_yoke"), "sled") + nm(c("motor_gearbox")[0] + 12, c("motor_gearbox")[1] + 6, "big motor", "start") + nm(c("launch_rail_front")[0], -94, "front") + nm(-40, 118, "rear: you stand here")
            for sw, a, dx in (("swh", "start", 7), ("sws", "end", -7), ("swi", "start", 5)): u, v = LEVERAT(D, sw); t += nm(u + dx, v + .8, {"swh": "right|lever", "sws": "left|lever", "swi": "gear|lever"}[sw], a)
        # labels of the pads that a wire uses here
        done = set()
        for k, w in D["I"].items():
            for x in "ab":
                e = w[x]
                if not e or (pan, e) in done: continue
                pans = {p for p, _, _ in way(D, k)}
                if pan not in pans or (pan == "whole") != (e[0].startswith("sw")) and pan in ("whole", "box") or pan == "box" and e[0] != "esp" or pan == "table" and e == ("btsu", "B+"): continue
                done.add((pan, e)); lb = PAD(e)[3]; sd = PAD(e)[2]
                u, v = LEVERAT(D, e[0]) if pan == "whole" else on(pan, e)
                if e[0] == "btsu" and pan == "table": sd = {"L": "R", "R": "L"}[sd]
                if e[0] == "bts" and e[1] in SCR: sd = "Lx"
                x_, y_, a = {"L": (u - 3.2, v + .7, "end"), "R": (u + 3.2, v + .7, "start"), "U": (u, v - 3.4, "middle"), "D": (u, v + 4.6, "middle"), "Lx": (u - 3.4, v + .7, "end")}[sd]
                if e[0] == "esp": x_ += -2.2 if sd == "L" else 2.2
                if pan == "whole": x_, y_, a = (u, v + 8.5, "middle") if e[1] == "A" else (u, v - 6.5, "middle")
                t += lbl(e, x_, y_, lb, a, u, v)
        s += t + "</g>"
    for k, w in D["I"].items():
        for i, (pan, P, m) in enumerate(way(D, k)): s += swire(f"{WNAME(k)}{'ab'[i]}", P, w.get("col") or "bare metal", pan, body(k, m) if m else "")
    X = {"xbr": ("red", [(110, 124), (110, 116), (101, 97)]), "xbb": ("black", [(107.5, 124), (107.5, 106), (117, 90), (117, 36.5), (103.9, 36.5)]), "xbf": ("red", [(46, 97), (43, 97), (43, 76), (113.5, 70), (113.5, 41.5), (103.9, 41.5)]), "xmr": ("red", [(107, 0), (107, 9), (119.5, 14), (119.5, 46.5), (103.9, 46.5)]), "xmb": ("black", [(104, 0), (104, 7), (116, 11), (120.5, 51.5), (103.9, 51.5)])}
    return s + "".join(swire(k, P, c, "box") for k, (c, P) in X.items())

# ------------------------------------------------------------------ 6. the pages
def ref(e):
    """a pad in words"""
    if isinstance(e, str): return e
    d, p = e; lb = PAD(e)[3]
    if d == "esp": return f"<b>{lb}</b> on the small computer"
    if d == "bts": return f"screw <b>{lb}</b> on the motor driver" if p in SCR else f"<b>{lb}</b> on the motor driver"
    if d == "btsu": return f"joint <b>{lb}</b> under the motor driver"
    if d == "hb": return f"row <b>{lb}</b> on the hole board"
    if d == "leg": return "the <b>free leg</b> of the 100 k resistor"
    if d == "mot": return f"the motor's <b>{p}</b> wire"
    if d == "lead": return f"the lead's <b>{p}</b> wire"
    return f"<b>{lb}</b> of {DEV[d]['the']}"
num = lambda x: f"{x:,.0f}".replace(",", " ")
class Build:
    """the state of the work while the pages are written: every test is held against the wires that are in at that moment"""
    def __init__(s, D): s.D, s.inn, s.tests = D, [], []
    def m(s, mode, a, b, must=None, note="", red=0):
        n = Net([s.D["I"][k] for k in s.inn]); real = not isinstance(a, str) and not isinstance(b, str)
        if real:
            r = n.ohm(a, b); s.tests.append((mode, a, b, must, r))
            if mode == "BEEP": assert (r < 2) if must == "beep" else (r > 400), f"{a} {b}: must {must}, but by the wires it is {r} ohm"
            if mode == "OHM":
                if must == "OL": assert r == math.inf, (a, b, r)
                else: assert 0 < r < math.inf, (a, b, r); q = lambda t: round(t, -int(math.floor(math.log10(t))) + 2); must = f"about {num(r)} ohms ({num(q(r * .95))} to {num(q(r * 1.05))})"
        out = dict(mode=mode, a=ref(a), b=ref(b), must=must, note=note, red=red); P_ = [pid(e) for e in (a, b) if not isinstance(e, str)]; return dict(out, pads=P_) if P_ else out
    def neighbours(s, e):
        """the pins right beside a pin that belong to something else"""
        n = Net([s.D["I"][k] for k in s.inn]); u, v = PAD(e)[:2]; return [x for x in parts_pads(e[0]) if x != e and math.dist(PAD(x)[:2], (u, v)) < 2.7 and (x[1] in HDR or e[0] == "esp") and n.ohm(e, x) > 400]
    def quiet(s, e):
        N = s.neighbours(e)
        if not N: return []
        d = e[0]; t = " and ".join(f"<b>{PAD(x)[3]}</b>" for x in N); q = s.m("BEEP", e, N[0], "silent"); [s.m("BEEP", e, x, "silent") for x in N[1:]]
        g3 = Net([s.D["I"][k] for k in s.inn]); v3 = lambda x: g3.ohm(x, ("esp", "3V3")) == 0 or x[1] == "VCC"; gd = lambda x: x[1] == "GND" or x[1] in GPIN or g3.ohm(x, ("bts", "B-")) == 0
        if any(v3(e) and gd(x) or gd(e) and v3(x) for x in N): q["note"] = "A short chirp is fine."
        return [dict(q, b=f"the pins beside it: {t}" if len(N) > 1 else f"the pin beside it: {t}", pads=[pid(e)] + [pid(x) for x in N])]

FLOW = ["home", "need", "boards", "parts", "prog", ("under", ["10k R", "10k L", "link"]), "isr", ("hole", ["680", "1uF", "1k", "22k", "100nF", "L1-7", "L1-8", "L1-9", "L6-2"]), ("volt", ["100k", "L6-1"]), ("plugs", ["L1-1", "L1-2", "L1-3", "L1-4", "L1-5", "L1-6"]), "meter", ("stand", ["S21", "S41", "S40"]), "usb",
        "ypiece", "lead", ("power", ["P2 red", "P2 black"]), "motor", "first", ("mwire", ["P3 red", "P3 black"]), "turn", "jog", "halt", "bench", "box", ("levers", ["L4-1 pin", "L4-1 GND", "L4-2 pin", "L4-2 GND", "L4-3 pin", "L4-3 GND"]), "press", "string", "turn2", "jog2", "end"]
GROUPS = [("Start", "home need boards"), ("Prepare", "parts prog"), ("Under the motor driver", "under isr"), ("The hole board", "hole"), ("Battery voltage", "volt"), ("The six plug wires", "plugs meter"), ("Test with USB only", "stand usb"), ("Battery and motor", "ypiece lead power motor first mwire turn jog halt bench"), ("Into the launcher", "box levers press string turn2 jog2 end")]
SHORT = dict(home="Start", need="What you need", boards="Know the boards", parts="Test the parts", prog="Program", isr="One more test", meter="Test all", usb="USB test", ypiece="The Y piece", lead="STOP: battery, alone", motor="Test the motor", first="STOP: battery on the driver", turn="STOP: motor may turn", jog="First turn", halt="Does it stop?", bench="Before any spring", box="STOP: into the box", press="Press the levers", string="The string", turn2="STOP: motor in the launcher", jog2="Which way?", end="Wiring done")
INTRO = {
    "under": ("Two resistors under the motor driver", "They keep the motor off while the small computer starts or gets a new program. Then a short piece of wire joins two pins.", ["Battery and USB are out. The motor driver lies alone on the table.", "Turn it over like a page of a book. The black metal block looks up."]),
    "hole": ("Three resistors and a capacitor on the small hole board", "They turn the motor's current into a small voltage that the small computer can read. This board has no printed words. You write them.", ["The hole board is 55 x 31 mm.", "I wrote four names on it with a pen, as in the picture: <b>1</b>, <b>IS</b> and <b>2</b> in row 3, <b>GND</b> in row 9.", "At both short ends 3 mm stay empty. They slide in the grooves of the box.", "On the back a piece of bare wire lies along row 9, from hole 3 to hole 18. That is the GND row."]),
    "volt": ("The wire that tells the battery's voltage", "A large resistor sits right at the battery screw. So the long wire carries only a small, harmless voltage.", ["Battery and USB are out.", "The motor driver lies with the metal block up."]),
    "plugs": ("Six ready plug wires from the small computer to the motor driver", "No solder here. All six are on the left row of the small computer: antenna up, USB sockets down.", ["Battery and USB are out.", "Each wire has its number on tape, at <b>both</b> ends."]),
    "stand": ("Three wires that play the levers", "The green levers are not here yet. Short plug wires do their job on the table. Later they come off again.", ["Battery and USB are out."]),
    "power": ("The thick wires from the battery side", "Only the driver gets them. The motor is <b>not</b> on the driver yet.", ["The yellow plug is <b>out</b>. The big battery lies away.", "The test of the page before was right: red wire plus, black wire minus."]),
    "mwire": ("Now the motor's two wires", "The driver was tested alone and was fine.", ["The yellow plug is <b>out</b>, the big battery is out, USB is out.", "The motor is screwed to its board or clamped to the table."]),
    "levers": ("The six wires of the three green levers", "One end already sits under a screw of the lever. That was done when the launcher was built. Now the other end goes to the small computer.", ["Battery, yellow plug and USB are out.", "The three stand-in wires are off.", "Each pair comes through the window in the front wall of the box. Every wire has its number on tape.", "On every wire sits half a plug wire: soldered, heat shrink over the joint. Not on the two <b>B</b> wires of the left lever and the gear lever: they get one plug together, later."]),
}
PARTPAGE = {k: g for k, g in (("under", "Two resistors and a link"), ("hole", "Small hole board"), ("volt", "Battery voltage"), ("plugs", "Six plug wires"), ("stand", "Stand-in wires"), ("power", "Battery wires"), ("mwire", "Motor wires"), ("levers", "Lever wires"))}
ORDER_OFF = ["The yellow plug is <b>out</b>.", "The big battery is unplugged. It lies away.", "The USB cable is out."]
def code(k, part, step, i=0):
    """a command, copied from a step of BENCH_TEST.md"""
    a, b = src("BT").split("## Part 2"); t = {1: a, 2: b}[part]; r = next(l for l in t.split("\n") if re.match(rf"\| {step} \|", l)); c = [x for x in re.findall(r"`([^`]+)`", r) if x.startswith("{") or x.startswith('"dir"')]; return f"<code>{esc(c[i])}</code>"
def pages_(D):
    I = D["I"]; Bd = Build(D); M = Bd.m; out = {}; ALL = {}
    fw = D["fw"]; E_ = lambda k: ("esp", k)
    def wire(k):
        """the page of one wire or one resistor"""
        w = I[k]; Bd.inn.append(k); a, b = w["a"], w["b"]; do, warn, before, ms = [], [], [], []; kind = "solder"; roles = ["now", "now"]; tug = "Pull it gently. It must not move."
        T = {"wh": {}}
        if k in ("10k R", "10k L"):
            h1 = f"Resistor 10 k at {a[1]}"; facts = ["<b>10 k</b>", "10 000 ohms", "under the driver"]
            do = ["Measure the resistor first: 10 000 ohms. The meter counts, not the coloured rings.", "Slide a piece of heat shrink over each leg. Only the ends stay bare.", f"One leg on the joint <b>{a[1]}</b>, the other on the joint <b>GND</b>. The resistor hangs out over the edge of the board, as in the picture.", "Cut the ends off. " + tug]
            if k == "10k R": do.insert(0, "Find the joint <b>GND</b> with the meter: the first test below. Do it <b>now</b>, before you solder.")
            if k == "10k L": before = ["The first 10 k resistor is on. There is only one GND pin: both resistors go to it."]; rule("EB", "there is only one GND pin on the header: both go to it")
            warn = [rule("EB", "They keep the motor off while the ESP32 restarts or is flashed. On the top side the jumper plugs would no longer fit.", "On the <b>underside</b>, not on top. On top the plugs would not fit any more."), "No bare leg may touch the black metal block or another joint."]
            ms = ([M("BEEP", b, ("bts", "B-"), "beep", note="No name is printed on this side. Of the 8 joints only <b>GND</b> beeps to screw B-. No beep: you look at the wrong joint.")] if k == "10k R" else []) + [M("OHM", a, b)] + Bd.quiet(a)
        elif k == "link":
            h1 = "A short piece of wire: R_IS to L_IS"; facts = ["<b>bare wire</b>", "3 mm", "under the driver"]; do = ["Take a leg that you cut off a resistor.", "Lay it over the two joints <b>R_IS</b> and <b>L_IS</b>. They are neighbours. Solder both.", "Cut the rest off."]
            ms = [M("BEEP", a, b, "beep")] + Bd.quiet(a) + Bd.quiet(b)
        elif k in ("680", "1k", "22k", "1uF", "100nF"):
            (r1, h1_), (r2, h2_) = (LAY[k][e[1].split("@")[0]] for e in (a, b)); n1, n2 = (PAD(e)[3] for e in (a, b)); what = {"680": "Resistor 680 ohm", "1k": "Resistor 1 k", "22k": "Resistor 22 k", "1uF": "Capacitor 1 uF", "100nF": "Capacitor 100 nF"}[k]; h1 = what; facts = [f"<b>{VAL[k] if k != '100nF' else '100 nF'}</b>", {"680": "680 ohms", "1k": "1000 ohms", "22k": "22 000 ohms", "1uF": "a small can or a small drop", "100nF": "only if you have one"}[k], "on the hole board"]
            do = [(f"Measure it first: {num(w['R'])} ohms. " if w["R"] else "") + f"Push one leg through row <b>{n1}</b> (row {r1} from the top, hole {h1_} from the left), the other through row <b>{n2}</b> (row {r2}, hole {h2_}).", f"On the back bend each leg flat along its row, to its neighbour with the same name. Solder them together. In row GND: solder the leg to the bare wire.", "Cut the ends off. The four rows never touch each other."]
            if k == "680": warn = [rule("WI", "If you have a 470 R, take it", "You have a <b>470 ohm</b> resistor? It is even better here. Write 470 on the board. Later the program must know it (page &quot;Before any spring&quot;).")]; rule("WI", "Never more than 680 R")
            if k == "1uF": warn = [rule("EB", "a capacitor like a small can: striped leg to GND", "A small can: the <b>striped</b> leg goes to <b>GND</b>. A small drop without a stripe: any way round.")]; ms = [M("OHM", a, b, note=rule("EB", "it may creep while the capacitor charges", "The number may creep at first: the capacitor is filling."))]
            if k == "100nF": warn = [rule("WI", "Optional: 100 nF from GPIO2 to GND (steadies vbat).", "Optional. No such capacitor? Tick and go on.")]
            ms = ms or [M("OHM", a, b)]
            if k == "1k": ms.append(M("OHM", a, ("hb", "GND@680"), note="1000 and 680 one after the other."))
        elif k == "100k":
            roles = ["now", "later"]; h1 = "Resistor 100 k at the battery screw"; facts = ["<b>100 k</b>", "100 000 ohms", "under the driver"]; do = ["Measure it first: 100 000 ohms.", "Turn the driver over. Find the joint of screw <b>B+</b>.", "Solder one leg to it. Keep this leg short.", "Leave the other leg free for the next wire."]
            warn = [rule("EB", "if you cannot reach it, clamp the leg under the B+ screw together with the red wire of lead #2", "You cannot reach the joint? Then this leg goes under the screw B+ later, together with the thick red wire.")]; ms = [M("OHM", a, b), M("BEEP", ("btsu", "B+"), ("btsu", "B-"), "silent", note="A short chirp is the driver's own capacitor. Fine.")]
        elif k in ("L1-7", "L6-1"):
            do = [f"Solder one end to {ref(a)}." if k == "L1-7" else "Slide a <b>long</b> piece of heat shrink on the wire. Solder the wire to the free leg.", f"Solder the other end to row <b>{PAD(b)[3]}</b> (row {LAY[k][PAD(b)[3]][0]}, hole {LAY[k][PAD(b)[3]][1]})."] + (["Push the heat shrink over the whole resistor and make it tight."] if k == "L6-1" else []) + [tug]
            if k == "L6-1": warn = [rule("EB", "the long wire carries only the divided voltage", "Bare battery voltage sits only on the short leg at B+. All of it must be under heat shrink.")]; ms = [M("OHM", ("btsu", "B+"), b)]
            else: ms = [M("BEEP", a, b, "beep"), M("OHM", a, ("hb", "1@L1-8"), note="Through the 1 k resistor.")]
        elif k in ("L1-8", "L1-9", "L6-2"):
            p = PAD(b)[3]; do = ["Cut a plug wire in half. You need the half with the <b>socket</b> on it.", f"Solder the thin wire to its bare end. Heat shrink over the joint. Now it is one wire with a plug.", f"Solder the other end to row <b>{PAD(a)[3]}</b> (row {LAY[k][PAD(a)[3]][0]}, hole {LAY[k][PAD(a)[3]][1]}).", f"Push the plug on pin <b>{p}</b>, from below."]
            if k == "L1-8": warn = [rule("EB", "| ESP32 GPIO1 | yellow | 26 AWG | under 80 mm |", "Keep this wire <b>short</b>: under 80 mm with its plug. Then the current is read without noise.")]
            if k == "L1-9": warn = ["Four pins say GND (some boards print G). They are all the same. This page uses each one for something. Use the one in the picture."]
            ms = [M("BEEP", a, b, "beep", note="Touch the solder dot on top of the small computer, right beside the printed name.")] + Bd.quiet(b) + ([M("OHM", b, ("hb", "GND@L1-9"))] if k != "L1-9" else [])
        elif k.startswith("L1-"):
            kind = "plug"; p, q = PAD(a)[3], PAD(b)[3]; do = [f"Push one end on pin <b>{p}</b> of the small computer, from below.", f"Push the other end on pin <b>{q}</b> of the motor driver, from above.", "Both plugs sit right down on the pins."]
            ms = [M("BEEP", a, ("btsu", b[1]), "beep", note="Small computer: the solder dot on top. Driver: the joint underneath.")] + Bd.quiet(a) + [dict(x, a=x["a"]) for x in Bd.quiet(("btsu", b[1]))]
            if k == "L1-5": warn = [rule("EB", "Never connect the battery to its 5V or 3V3 pins.", "<b>3V3</b>, never <b>5V</b>. And never a wire from the battery to these pins.")]; ms.append(M("BEEP", a, ("bts", "B+"), "silent", note="It must never beep to the battery side."))
            if k == "L1-6": ms.append(M("BEEP", a, ("bts", "B-"), "beep", note=rule("EB", "ESP32 GND to BTS7960 GND, hole board GND and B- all beep (common ground)", "All grounds are joined.")))
        elif k.startswith("S"):
            kind = "plug"; p = PAD(a)[3]; nm_ = {"swh": "right lever: the sled is at the front", "sws": "left lever: the dart is in the launcher", "swi": "gear lever"}.get(next((x["a"][0] for x in I.values() if x["b"] == a and x["a"][0].startswith("sw")), None)); assert nm_, f"the stand-in wire of BENCH_TEST.md is on pin {p}, but no lever goes there"
            if b: do = [f"A plug wire with a socket at both ends. One on pin <b>{p}</b>, the other on <b>GND</b>."]; ms = [M("BEEP", a, b, "beep")] + Bd.quiet(a)
            else: do = [f"A plug wire on pin <b>{p}</b>. The other end stays free. Put a bare bit of wire into it.", "When a page says so, touch the bare bit to the <b>GND row</b> of the hole board. Nowhere else."]; ms = [M("BEEP", a, ("esp", "G1"), "silent")]; warn = ["Never touch the screws of the motor driver with this wire. B+ would kill the small computer."]
            T["say"] = f"It plays the {nm_}."
        elif k.startswith("P2"):
            kind = "screw"; roles = ["done", "now"]; c = k[3:]; s_ = PAD(b)[3]; do = [f"Twist the bare strands tight. Open screw <b>{s_}</b> wide.", f"Push the <b>{c}</b> wire in, right to the plastic. Turn the screw down firmly.", "Pull hard at the wire. It must not move. No strand sticks out."]
            warn = [rule("EB", "The module has no protection: the wrong way round it burns before the fuse does.", "Red to <b>B+</b>, black to <b>B-</b>. The wrong way round the driver burns before the fuse helps.")]
            ms = [dict(M("BEEP", f"the <b>{'+' if c == 'red' else '-'}</b> contact in the open yellow plug", b, "beep"), note="Through the fuse." if c == "red" else "")]
            if c == "black": ms.append(M("BEEP", ("bts", "B+"), ("bts", "B-"), "silent", note="One short chirp is the capacitor. Fine.")); warn.append(rule("SY", "Never run the wiper with B- disconnected.", "<b>B-</b> must be very tight. If it comes loose, the motor's current looks for a way through the small computer."))
        elif k.startswith("P3"):
            kind = "screw"; roles = ["now", "done"]; c = k[3:]; s_ = PAD(a)[3]; do = [f"Open screw <b>{s_}</b>. Push the motor's <b>{c}</b> wire in. Turn it down firmly.", "Pull hard at the wire. It must not move."]
            if c == "red": warn = [rule("WI", "Never connect the motor's green wire (a park switch): tape its end off.", "Only two wires of the motor are used. A third wire gets tape on its end and goes nowhere.")]
            nob = [] if c == "red" else [dict([M("BEEP", ("bts", x), ("bts", y), "silent") for x in ("M+", "M-") for y in ("B+", "B-")][0], b="screw <b>B+</b>, then screw <b>B-</b>", pads=["bts.M+", "bts.B+", "bts.B-"], note=rule("EB", "M+ to B+ and M+ to B-: no steady beep both ways round", "Then once more with the two probes swapped."))]
            ms = [M("BEEP", a, b, "beep")] + ([M("BEEP", ("bts", "M+"), ("bts", "M-"), "beep", note="That is the motor itself, about 1 ohm. Here a beep is right.")] + nob if c == "black" else [])
        elif k.startswith("L4"):
            kind = "plug"; roles = ["done", "now"]; sw = a[0]; g = k.endswith("GND"); p = PAD(b)[3]; share = k == "L4-3 GND"; lv = DEV[sw]["the"]
            do = [f"Find the wire from screw <b>{'B' if g else 'A'}</b> of {lv}. It has a plug half on its end.", f"Push the plug on pin <b>{p}</b> of the small computer."]
            if k == "L4-2 GND": do = [f"Take the wires from screw <b>B</b> of the left lever <b>and</b> of the gear lever. Solder both into <b>one</b> plug half. Heat shrink over the joint.", "Push the plug on the <b>GND</b> pin at the antenna end. (There are only four GND pins.)"]
            if share: do = ["This wire is already in the plug with the one of the page before."]
            ms = [M("BEEP", a, b, "beep")] + ([] if g else Bd.quiet(b))
            if k in ("L4-2 GND", "L4-3 GND"): ms.append(dict(M("BEEP", (sw, "A"), (sw, "B"), "silent"), note="Nobody presses the lever. Then press it: now it beeps."))
            if k == "L4-1 pin": warn = ["Which of the two wires goes to the pin and which to GND does not matter for a lever. Only keep the pairs together: right lever, left lever, gear lever."]
        # the facts under the title
        if "row" in w and w["row"]:
            g_ = {"14 AWG": "very thick (14 AWG)", "jumper": "ready plug wire", "26 AWG": "thin (26 AWG)"}[w["g"]]; col = {"white": "any colour, not red", "red/white": "red/white or pink"}.get(w["col"], w["col"]); h1 = f"Wire {k}" if not k.startswith("L4") else f"Wire {k[:4]}: " + ("screw A" if k.endswith("pin") else "screw B")
            facts = [f"<b>{col}</b>", {"as made": "as it is", "measure": "leave it long now, cut it later in the box"}.get(w["len"], w["len"].split(",")[0] + (" and the plug" if "plus" in w["len"] else "")), g_]; smp = ""
        elif k.startswith("S"): h1 = f"Stand-in wire for pin {PAD(a)[3]}"; facts = ["<b>any colour</b>", "ready plug wire"]; smp = ""
        else: smp = S_(340, 46, '<path d="M8 23H332" stroke="#777" stroke-width="4"/>' + ("" if k == "link" else f'<rect x="110" y="6" width="120" height="34" rx="9" fill="#fff" stroke="#111" stroke-width="3"/><text x="170" y="30" text-anchor="middle" font-size="20" font-weight="bold">{VAL[k] if k != "680" else "680 ohm"}</text>'), "smp")
        ends = []
        for e, r in zip((a, b), roles):
            if e: ends.append(dict(e=e, role=r))
        return dict(k=k, say=T.get("say", ""), h1=h1, facts=facts, smp=smp, do=do, warn=warn, before=before, meas=ms, ends=ends, kind=kind)
    off = sec("First: all power away, in this order", "ticks", ORDER_OFF); T = {}
    Q3 = rule("EB", "**B- must beep to the minus contact in lead #2's open yellow plug, with the USB cable OUT.** With USB in it can beep through the computers, also when the black wire is loose.", "USB cable <b>out</b>. With USB in it can beep through the computers, also when the black wire is loose.")
    minus = dict(mode="BEEP", a="screw <b>B-</b> of the motor driver", must="beep", red=0, b="the <b>minus</b> contact in the open yellow plug of its lead", pads=["bts.B-"], note=Q3)
    for f in FLOW:
        if isinstance(f, tuple): out[f[0]] = [wire(k) for k in f[1]]; continue
        if f == "parts":
            v = {(w["R"]): k for k, w in I.items() if w.get("R")}; T[f] = dict(title="Test the parts, before you solder", kind="check", s=[
                sec("", "p", ["A wrong resistor is hard to find later. Now it takes one minute."]),
                sec("Measure every resistor", "ticks", [dict(mode="OHM", a=f"one leg of the resistor <b>{n}</b>", b="its other leg", must=f"{num(r * .95)} to {num(r * 1.05)} ohms", note="Stick tape on it and write the number." if n.startswith("10 k") else "", red=0) for r, n in ((10e3, "10 k (two of them)"), (1e3, "1 k"), (680.0, "680"), (100e3, "100 k"), (22e3, "22 k"))]),
                sec("Measure the motor driver alone", "ticks", [M("BEEP", ("bts", "B+"), ("bts", "B-"), "silent", note="A short chirp is fine."), M("BEEP", ("bts", "M+"), ("bts", "M-"), "silent")])]); rule("EB", "Check: values within 5 percent"); rule("EB", "BTS7960 on beep: B+ to B- and M+ to M- no steady beep")
            assert {r for r, _ in ((10e3, 0), (1e3, 0), (680.0, 0), (100e3, 0), (22e3, 0))} == set(v), v
        elif f == "prog":
            st = {re.sub(r"\*|`", "", r[0]): re.sub(r"\*|`", "", r[1]) for r in table("EB", "| Setting | Value |", "### 5.7 Flashing the base firmware") if "BOOT" not in r[0]}; T[f] = dict(title="Put the program on the small computer", kind="check", bat="OUT", usb="IN", s=[
                sec("", "p", ["Do this now, with the bare board. Nothing is wired to it yet."]), sec("Settings in the Arduino program", "list", [f"<b>Tools, Board:</b> {st['Tools > Board'].replace('Tools > ', '')}", "<b>Tools, USB CDC On Boot:</b> Enabled", "Change nothing else.", "Open: <code>firmware/base/grappstar_base/grappstar_base.ino</code>"]),
                sec("Do", "steps", [rule("RD", "USB cable (one that carries data) into the socket marked USB, not the one marked UART.", "USB cable into the socket marked <b>USB</b>, not the one marked UART."), "Tap the arrow (Upload).", rule("RD", "No port, or an error: hold the BOOT button, tap RST, let go of BOOT, upload again, then tap RST once.", "It cannot connect? Hold BOOT, tap RST, let go of BOOT. Upload again. Then tap RST once."), "Open the Serial Monitor. Set the line ending to &quot;Newline&quot;. Tap RST."]),
                sec("You must see", "ticks", [f"A line with <code>\"evt\":\"BOOT\"</code> and <code>\"fw\":\"base-{fw}\"</code>.", "Then lines that start with <code>{\"tel\":</code>, about ten in a second.", "USB cable out again."]),
                sec("", "warn", [rule("RD", "Send no motor command to a board without those resistors.", "The screen may show strange numbers for <code>vbat</code> and <code>amps</code> now: these two pins hang in the air. <b>Send no motor command to the bare board.</b>")])])
            assert st["USB CDC On Boot"].startswith("Enabled") and "ESP32S3 Dev Module" in st["Tools > Board"], st
        elif f == "isr":
            T[f] = dict(title="Is there already a resistor on the driver?", kind="check", s=[sec("", "p", ["Some drivers have their own small resistor here. Then the current is shown too small. One test tells."]), sec("Measure", "ticks", [M("OHM", ("btsu", "R_IS"), ("btsu", "GND"), "OL", note="<b>OL</b> means: none. Good, nothing to do.")]),
                sec("A number, not OL?", "list", ["Write it down. It is called Rb.", rule("EB", "`Rx = 1680 in parallel with Rb`, then `amps_per_volt = 8500 x 1680 / (Rx x 680)`", "Work out: Rx = 1680 x Rb / (1680 + Rb). Then: 8500 x 1680 / (Rx x 680). Write this number down too. The program gets it later (page &quot;Before any spring&quot;)."), rule("EB", "two onboard 1 k give about 54.5", "Example: Rb is 500. Then the number is about 54.5.")])])
        elif f == "meter":
            T[f] = dict(title="Test all joints once more", kind="check", s=[off, sec("Must beep", "ticks", [M("BEEP", ("esp", "G2"), ("bts", "B-"), "beep"), M("BEEP", ("hb", "GND@L1-9"), ("bts", "B-"), "beep", note="All grounds are one.")]),
                sec("Must stay silent", "ticks", [M("BEEP", ("esp", "3V3"), ("esp", "G2"), "silent", note="A short chirp is fine."), M("BEEP", ("esp", "3V3"), ("bts", "B+"), "silent"), M("BEEP", ("bts", "B+"), ("bts", "B-"), "silent", note="A short chirp is fine.")]),
                sec("Ohms", "ticks", [M("OHM", ("btsu", "R_EN"), ("bts", "B-")), M("OHM", ("btsu", "L_EN"), ("bts", "B-")), M("OHM", ("esp", "2"), ("esp", "G2"), note="A little less is fine."), M("OHM", ("esp", "1"), ("esp", "G2")), M("OHM", ("bts", "B+"), ("esp", "2"))]),
                sec("Two more, with both USB and battery out", "ticks", [dict(mode="OHM", a="joint <b>RPWM</b>, then <b>LPWM</b>, under the motor driver", b="<b>GND</b> under the motor driver", must="any number under 100 000", note=rule("WI", "Anything under about 100 k is fine. Open: solder a 10 k there too.", "OL? Then solder one more 10 k resistor there, like at R_EN.") + " Pull the plug wires L1-1 and L1-2 off the small computer for this test. Then push them on again.", red=0, pads=["btsu.RPWM", "btsu.LPWM", "btsu.GND"])])])
            rule("EB", "3V3 does NOT beep to GND (a chirp is fine); 3V3 does NOT beep to B+")
        elif f == "usb":
            T[f] = dict(title="First test with USB only", kind="check", usb="IN", s=[sec("", "p", ["The big battery stays away. The motor is not wired. Only the USB cable gives power."]), sec("Do", "steps", ["USB cable into the socket marked <b>USB</b>. Serial Monitor open, line ending &quot;Newline&quot;."]),
                sec("You must see", "ticks", [rule("BT", 'telemetry with "state":"IDLE", "phase":"REST", "sw":{"H":1,"S":1}, vbat about 0, amps about 0', '<code>"state":"IDLE"</code>, <code>"phase":"REST"</code> and <code>"sw":{"H":1,"S":1}</code>.'), "<code>vbat</code> and <code>amps</code> are about 0.", "Plug wire off pin <b>21</b>: <b>H</b> goes away. On again: H comes back.", "Plug wire off pin <b>41</b>: <b>S</b> goes away. On again: S comes back.", "Bare end of the wire on pin <b>40</b> to the GND row of the hole board: <b>I</b> comes while it touches."]),
                sec("One command that must be refused", "ticks", [f"Type {code('BT', 1, 2)} and Enter. The answer says " + rule("BT", 'refused: "err":"NO_POWER"', '<code>"err":"NO_POWER"</code>') + ". The base knows that there is no battery.", "USB cable out again."]),
                sec("If not", "list", [rule("BT", "amps of several A: the two resistors at pin 1 are missing or loose", "<code>amps</code> shows several amps: look at the 680 ohm resistor and at wire L1-8."), rule("EB", "GPIO21 is open: the base takes that for a drawn launcher, on purpose", "<code>\"phase\":\"COCKED\"</code>: the wire on pin 21 is off. The base then thinks that the launcher is drawn. That is on purpose."), "The command is not refused: the two resistors at pin 2 are wrong (100 k and 22 k)."])])
        elif f == "ypiece":
            T[f] = dict(title="The Y piece of the battery", kind="check", s=[off, sec("", "p", ["The battery goes into a short Y piece with yellow plugs. One leg goes to the motor driver, the other to the rover's computer."]), rule("EB", "male + to both female +; male - to both female -; + to - on every connector: no beep.") or sec("Measure", "ticks", [
                M("BEEP", "<b>+</b> of the plug for the battery", "<b>+</b> of both other plugs", "beep"), M("BEEP", "<b>-</b> of the plug for the battery", "<b>-</b> of both other plugs", "beep"), M("BEEP", "<b>+</b> on every plug", "<b>-</b> on the same plug", "silent")]), sec("Look", "ticks", [rule("SY", "keep the Y's legs under 10 cm so both fuses sit right at the split", "Each leg is under 10 cm. This is the only piece without a fuse."), "No bare metal can be seen anywhere. A free leg gets a cap or tape: no fuse protects it."])])
        elif f == "lead":
            T[f] = dict(title="Before the battery goes in for the first time", kind="stop", bat="IN", s=[off, sec("Look", "ticks", ["The lead with the fuse is <b>not</b> on the motor driver yet. Nothing else is on it.", rule("EB", "10 A blew when the motor started; keep 20 A", "The fuse says <b>20</b>. It is in the holder."), rule("EB", "Its two bare ends held well apart, not on the module yet.", "Its two bare ends are taped down on the table, 10 cm apart. They cannot touch."), rule("EB", "**Before each one:** heat shrink on both probe tips, only 2 mm of metal free; red lead in the **V** socket; volts chosen; one try on a loose battery.", "Meter ready: heat shrink on both probe tips, only 2 mm of metal free. Red lead in the socket marked <b>V</b>, never in the one marked 10 A. Volts chosen. One try on a small battery."), rule("SY", "Meter on DC volts on the LiPo balance lead: each cell 3.7 to 4.2 V.", "I measured the three cells at the battery's small white plug: each one <b>3.7 to 4.2 volts</b>.")]),
                sec("Now, in this order", "steps", ["Lead into the Y piece.", "Battery into the Y piece, <b>last</b>.", "Measure. Then battery <b>out</b> at once."]),
                sec("Measure", "ticks", [dict(mode="VOLT", a="the lead's bare <b>red</b> end", b="the lead's bare <b>black</b> end", must="11.1 to 12.6, no minus sign", note="A minus sign: red and black are swapped somewhere. Do not go on. Find out where.", red=1), "Battery <b>out</b>. Lead out of the Y piece."])]); rule("EB", "red probe on the RED wire: the battery voltage, POSITIVE")
        elif f == "motor":
            T[f] = dict(title="Test the motor alone", kind="check", s=[sec("", "p", ["The motor is not on the driver yet. Nothing else is on its wires."]), sec("Measure", "ticks", [dict(mode="OHM", a="the motor's <b>red</b> wire", b="the motor's <b>black</b> wire", must="a few ohms or less", note="Turn the shaft a little while you measure.", red=0), dict(mode="OHM", a="the motor's <b>red</b> wire, then the <b>black</b> one", b="the motor's <b>bare metal</b>", must="OL", note=rule("EB", "If one of them is not `OL`: stop, do not connect the motor, ask first", "<b>Not OL: stop.</b> Do not connect the motor. Ask first."), red=0)])]); rule("EB", "Between its two wires: a few ohms or less while you turn the shaft a little.")
        elif f == "first":
            T[f] = dict(title="Before the driver gets the battery", kind="stop", bat="IN", usb="IN", s=[off, sec("Look", "ticks", [rule("EB", "For the very first time take the motor's two wires off M+ and M-.", "The motor is <b>not</b> on the driver. Screws M+ and M- are empty."), "Red is in B+, black is in B-. I pulled hard at both.", "The driver lies on wood or paper. No loose wire end or tool lies near."]), sec("Measure", "ticks", [M("BEEP", ("bts", "B+"), ("bts", "B-"), "silent", note="A short chirp is fine. A steady beep is a short: do not go on."), minus, M("BEEP", ("esp", "3V3"), ("bts", "B+"), "silent")]),
                sec("Now, in this order", "steps", [rule("EB", "USB cables in first, battery last.", "USB cable in <b>first</b>. The screen shows <code>\"state\":\"IDLE\"</code>."), "Yellow plug into the Y piece. Then the battery, <b>last</b>."]), sec("Measure with the battery in. One probe after the other. Do not slip", "ticks", [M("VOLT", ("bts", "B+"), ("bts", "B-"), "11.1 to 12.6, no minus sign", red=1), M("VOLT", ("esp", "2"), ("esp", "G2"), "about 2.0 to 2.3", note=rule("EB", "GPIO2 to GND = battery x 22 / 122 (12.0 V gives 2.16 V)", "The battery's voltage, divided by 5.5."), red=1), rule("EB", "`vbat` in telemetry within 0.3 V of the meter at the XT60", "<code>vbat</code> on the screen is the battery's voltage, at most 0.3 volts off."), "Nothing is hot, nothing smells.", "Yellow plug <b>out</b>. Battery <b>out</b>. USB out."]),
                sec("", "warn", [rule("EB", "Anything hot, a smell, or a motor that moves by itself: pull the plug of lead #2 at once.", "Something is hot or smells: pull the <b>yellow plug</b> at once.")])]); assert 11.1 * 22 / 122 > 1.99 and 12.6 * 22 / 122 < 2.31
        elif f == "turn":
            T[f] = dict(title="Before the motor may turn", kind="stop", s=[off, sec("Look", "ticks", ["The motor is on the table, <b>not</b> in the launcher. No spring is anywhere near.", rule("BT", "the motor on its board as in stage 2 of the base build", "The motor is screwed to its board or clamped to the table. It cannot jump."), rule("EB", "Nothing on the motor's shaft but the tape flag.", "Nothing is on its shaft, only a small flag of tape."), "Red is in M+, black is in M-. I pulled hard at both.", rule("BT", "Nothing near a turning shaft, no hand on it, sleeves and hair tied back.", "Hair and sleeves are tied back. No hand, no cable, no other person near the shaft. The motor does not stop for a finger."), "I can reach the <b>yellow plug</b> with one hand. It is the emergency switch: pull it, and the motor is dead."]),
                sec("Measure", "ticks", [M("BEEP", ("bts", "B+"), ("bts", "B-"), "silent", note="A short chirp is fine."), dict(M("BEEP", ("bts", "M+"), ("bts", "B+"), "silent"), b="screw <b>B+</b>, then screw <b>B-</b>", pads=["bts.M+", "bts.B+", "bts.B-"])])])
        elif f == "jog":
            T[f] = dict(title="The first turn", kind="check", bat="IN", usb="IN", s=[sec("", "warn", [rule("EB", "**One hand on the yellow plug:** the program does not notice when the Mac goes silent, and closing the Serial Monitor does not stop the motor. Stop it with the yellow plug of lead #2, never by pulling another cable.", "From now on <b>one hand on the yellow plug</b>. Closing the window on the computer does not stop the motor. Stop it with the yellow plug, never by pulling another cable.")]), sec("Do", "steps", ["USB in first. Then the battery, last. Nothing may move.", f"Type {code('BT', 1, 4)}. The screen shows <code>amps</code> 0.", f"Type {code('BT', 1, 2)}. The shaft turns for half a second."]), sec("You must see", "ticks", ["With the battery in, nothing moved by itself.", rule("BT", "**counter-clockwise when you look at its end** (this is BACKWARD, it winds line in)", "Look at the end of the shaft: it turned <b>against</b> the clock."), f"The same command with <code>\"dir\":1</code>: it turned <b>with</b> the clock.", rule("BT", "amps about 1.5 to 3 while it turns", "<code>amps</code> showed about 1.5 to 3 while it turned.")]),
                sec("If not", "list", [rule("BT", "clockwise: battery out, swap the two motor wires at M+ and M-, again.", "It turned the other way: yellow plug out, battery out. Swap the two motor wires at M+ and M-. Test again. Write down which colour is now in M+."), rule("BT", "No movement: meter between M+ and M- during a jog.", "No movement: look at wires L1-3, L1-4 and L1-5, and at the screws M+ and M-."), rule("BT", "**That is right:** it has turned 100 degrees and no bump has pressed the contact on pin 40", "After a few turns it stops with <code>ANGLE_SENSOR</code>. <b>That is right.</b> The gear lever is missing. Touch the wire of pin 40 to the GND row once.") + f" Then type {code('BT', 1, 8)}."])])
        elif f == "halt":
            T[f] = dict(title="Does it stop?", kind="check", bat="IN", usb="IN", s=[sec("", "p", ["A motor that starts is good. A motor that <b>stops</b> is more important."]), sec("Before each long command", "list", [rule("BT", "it runs again (every touch is good for another 100 degrees)", "Touch the bare end of the pin 40 wire to the GND row once. It is good for 100 degrees more. Without it the motor stops by itself, and the test says nothing.")]), sec("Do and look", "ticks", [f"Type {code('BT', 1, 9)} and at once {code('BT', 1, 9, 1)}. The motor stops at once.", rule("BT", "the motor stops at once, stays off, and the board starts again with a `BOOT` line", "The long command again. While it runs, press <b>RST</b> on the small computer. The motor stops at once and stays off."), dict(mode="VOLT", a="screw <b>B-</b> of the motor driver", b="the <b>black</b> contact in the battery's small white plug", must="under 0.1 volts", pads=["bts.B-"], red=0, note=rule("EB", "meter on volts, screw B- to the black contact in the battery's small white plug: **under 0.1 V**. More: a bad screw or plug", "While the motor runs: the long command once more. More: a bad screw or plug. Yellow plug out, find it.")), "The long command again. While it runs, pull the <b>yellow plug</b>. The motor stops at once.", "Battery out. USB out."]), sec("If not", "list", ["It does not stop at RST: the two 10 k resistors under the driver are missing or loose. Yellow plug out. Go back.", "It does not stop at the command: yellow plug out. Do not use this program. Ask."])]); rule("BT", "the two 10 k resistors at R_EN and L_EN are missing: battery out")
        elif f == "bench":
            T[f] = dict(title="Before any spring goes on", kind="check", bat="IN", usb="IN", s=[sec("", "p", ["The wiring works. Now the base must learn your motor. " + rule("BT", "Not optional: before any spring.", "<b>This is not a choice. It comes before any spring.</b>")]), sec("Do these pages now, with the bare motor", "ticks", ["<code>firmware/base/BENCH_TEST.md</code>, part 1, steps 7 to 12: done.", "<code>firmware/base/CALIBRATION.md</code>, sections 1 and 2: done. The current on the screen is the current on the meter."]),
                sec("Only if it is so on your board", "list", [rule("WI", "any value from 470 R to 680 R, then set `amps_per_volt` to 8500 / your value", "You used 470 ohms, not 680: send") + " <code>{\"id\":1,\"cmd\":\"set\",\"key\":\"amps_per_volt\",\"val\":18.1}</code> before section 2.", "You found a resistor on the driver (page &quot;One more test&quot;): send the number that you worked out in the same way."]), sec("", "ticks", ["Battery out. USB out."])]); assert round(8500 / 470, 1) == 18.1
        elif f == "box":
            Bd.inn = [k for k in Bd.inn if not k.startswith("S")]; T[f] = dict(title="Into the box and onto the launcher", kind="stop", show=["xbr", "xbb", "xbf", "xmr", "xmb"], s=[off, sec("Before", "ticks", ["The launcher and the winch are built. <b>No spring is on.</b> The sled is at the front.", rule("S5", "Battery unplugged whenever a hand, a wire or a tool is in the machine.", "No battery is near while a hand is in the machine."), "The three stand-in wires are off."]),
                sec("Fill the box on the table", "steps", [rule("S5", "Computer board into its place, plugs to the outside, the small bar (8) over its end", "Small computer into its place, its USB socket in the hole of the rear wall.") + " " + rule("S5", "The computer board does not go straight down: hold it about 6 mm away from the wall with the opening, lower it, slide its plugs into the opening, then press it down.", "<b>Not straight down:</b> hold it 6 mm away from the rear wall, lower it, slide its sockets into the hole, then press it down. The small bar over its other end, 1 screw."), rule("S5", "Motor driver on its two pins, 2 screws in the other two corners.", "Motor driver on its two pins, screws to the right-hand wall. 2 screws in the other two corners."), rule("S5", "Small hole board down into its two grooves.", "Hole board upright into its two grooves. Row 3 is up."), rule("EB", "Tie each pair where it enters the box.", "Tie each pair of lever wires with a cable tie where it enters the box."), "Fuse on the floor, 1 cable tie. The yellow plug goes <b>out</b> through the hole in the rear wall.", rule("S5", "Box onto the deck from the LEFT, about 1 cm behind its place", "Box onto the deck, from the left. Push it forward, 1 screw.")]),
                sec("The two motor wires", "steps", ["Take them off M+ and M-. Push them through the window in the front wall.", "Hold them along their way to the driver. Add 50 mm. Cut. Take the skin off the ends.", "On again, <b>the same colours in the same screws</b> as after the test of the direction."]),
                sec("Check", "ticks", ["Every plug still sits down on its pin.", rule("EB", "No wire may cross a gear, the drum or the way of the carriage.", "No wire can touch a gear, the drum or the sled."), "I did the tests of the page &quot;Test all joints once more&quot; again.", rule("EB", "Repeat the checks of B7 and B10, USB out; then tape over all plug wires.", "Now a strip of tape lies over all plugs.")])])
        elif f == "press":
            T[f] = dict(title="Press the three levers", kind="check", usb="LATER", s=[off, sec("Beep, with everything out", "ticks", [dict(M("BEEP", ("esp", I[f"{k} pin"]["b"][1]), ("esp", GUSE[k]), "silent"), must="beeps while you press the lever, silent when you let go", note=n_) for k, n_ in (("L4-1", "The <b>right</b> lever. With the sled at the front it is pressed already: push the sled back 1 cm by hand."), ("L4-2", "The <b>left</b> lever. The dart presses it."), ("L4-3", "The <b>gear</b> lever, under the main gear."))]),
                sec("The same on the screen: only USB in, no battery", "ticks", [rule("BT", "right lever on the rail: `H`; left lever: `S`; lever on the gear stand: `I`", "Right lever: <b>H</b>. Left lever: <b>S</b>. Gear lever: <b>I</b>. Each one comes when I press and goes when I let go."), "Sled at the front: H is on by itself.", "USB out."]), sec("If not", "list", [rule("EB", "the screw heads must stand a little less than 1 mm apart; bend the lever", "It always beeps: the two screw heads touch. They must stand a little less than 1 mm apart. Bend the lever a little."), "It never beeps: the wire is not under the screw head, or a plug is off."])])
        elif f == "string":
            T[f] = dict(title="The string on the yellow plug", kind="check", s=[off, sec("", "p", ["If the motor driver breaks inside, it can start the motor by itself. No program can stop that. <b>Only the yellow plug can.</b> So you must be able to pull it from far away."]), sec("Do", "steps", [rule("S5", "Tie the half of the yellow plug that comes from the battery to the deck, and a string of 3 m or more to the other half; leave that wire a little loose.", "Tie the half that comes from the <b>battery</b> to the deck."), "Tie a string of <b>3 m or more</b> to the <b>other</b> half.", "Leave the wire of this half a little loose, so that the plug can come out.", "Lay the string straight to the <b>rear</b>. There you will stand."]),
                sec("Test, without battery", "ticks", ["Plug together. One pull at the string from 3 m: the plug comes out. Nothing else moves.", "I did it three times."])])
        elif f == "turn2":
            T[f] = dict(title="Before the motor may turn in the launcher", kind="stop", s=[off, sec("Springs and bar", "ticks", ["<b>All springs are off.</b> The spring pins are empty. I looked.", "The sled is at the <b>front</b>. H is on.", rule("BT", "use the window just in front of the yoke, never one behind it.", "The <b>red bar</b> lies ready beside me. It stays <b>out</b> now: with the sled at the front there is no place in front of it, and behind it the bar would block the way.")]),
                sec("", "warn", ["<b>Does the sled ever stand further back?</b> Yellow plug out. Red bar in, right in front of the sled. Only then a hand."]),
                sec("People", "ticks", ["<b>Nobody is in front</b> of the launcher. Nobody walks there.", "I stand behind it. The string of the yellow plug is in my hand.", "No hand, no hair, no sleeve, no tool is in the machine. " + rule("S5", "Crank and extension off: they stay off when the motor runs.", "The hand crank is <b>off</b>.")]), sec("Before that", "ticks", [rule("S5", "**Not done: no spring goes on.**", "The motor was tested on the table: page &quot;Before any spring goes on&quot; is done."), rule("S5", "## Test 1: by hand, no battery, no springs", "Test 1 of the last building sheet is done: everything turned by hand.")]), sec("Measure, the motor's wires were cut and are new in their screws", "ticks", [M("BEEP", ("bts", "M+"), ("bts", "B+"), "silent", note="Then once more with the two probes swapped."), M("BEEP", ("bts", "M+"), ("bts", "B-"), "silent", note="Then once more with the two probes swapped."), M("BEEP", ("bts", "B+"), ("bts", "B-"), "silent", note="A short chirp is fine."), minus])])
        elif f == "jog2":
            T[f] = dict(title="Which way does it turn?", kind="check", bat="IN", usb="IN", s=[sec("Do, one line after the other", "steps", ["USB in first. Then the battery, last.", f"{code('BT', 2, 4)}: the base may run without a dart.", f"{code('BT', 2, 4, 1)}: a very short turn backward.", f"{code('BT', 2, 4, 2)}: <b>once</b>, a short turn forward. Look at the big gear with the six bumps."]), sec("You must see", "ticks", [rule("BT", "the second about two teeth **to the front of the launcher**", "At the second turn the top of the big gear moved about two teeth to the <b>front</b> of the launcher."), "The springs are still off. The sled is still at the front.", "One pull at the string while the motor runs: it stops at once.", "Battery out. USB out."]),
                sec("If not", "list", [rule("BT", "the other way round: battery out, swap the two motor wires at M+ and M-", "It went to the rear: yellow plug out, battery out. Swap the two motor wires at M+ and M-.")])])
        elif f == "end":
            T[f] = dict(title="The wiring is done", kind="text", s=[sec("", "p", ["Lid on the box, 1 screw. Every wire is in and tested."]), sec("What comes next", "list", ["The USB cable goes to the rover's computer, into the socket marked <b>USB</b>. " + rule("SY", "meter on beep: screw B- to the plug's minus contact.", "Before that, test screw B- once more, with the USB cable out."), "Go on in <code>firmware/base/BENCH_TEST.md</code>, part 2, step 5, and <code>CALIBRATION.md</code>, section 3b.", rule("BT", "Do them in this order.", "Then rubber bands. Then one spring. Then two. Then three. Never another order.")]),
                sec("", "warn", [rule("BT", "**From the moment you send `cock` the launcher counts as loaded, and only a shot empties it.**", "From the first spring on: safety glasses, nobody in front, and an adult is there. Once the sled is drawn, only a shot empties it."), "Pull the string <b>before</b> anybody walks up to the launcher. Every time.", rule("EB", "Unplug the LiPo, at the end of every session: nothing else stops the Jetson from emptying it. Under 9.0 V at rest: do not recharge it.", "Battery <b>out</b> after every session. Nothing else stops the rover's computer from emptying it. Under 9.0 volts: never charge it again.")]), sec("", "p", ["Nothing on this page has been tested on a real launcher yet. All numbers are calculated or come from the papers of the parts. If something looks different: yellow plug out, stop, ask."])]); rule("S5", "after every shot and before anybody walks up, pull the string first")
        elif f == "home":
            T[f] = dict(title="Wire the launcher, one wire at a time", kind="text", s=[sec("", "p", [f"One small computer, one motor driver, one small hole board, one big motor, three levers. This page takes you from one wire to the next: which wire, from where to where, and how to test it."]), sec("Three rules", "warn", [rule("WI", "battery unplugged whenever a wire or plug moves. Plug the battery in last, after the checks.", "<b>1. Battery out before you touch a wire.</b> It goes in last, after the tests."), rule("WI", "the fused plug in the motor's battery wire (lead #2) is the motor's emergency switch and may be pulled at any time", "<b>2. The yellow plug is the emergency switch.</b> Something moves, smells or gets hot: pull it. You may pull it at any time."), "<b>3. Test every wire at once.</b> Go on only when the test is right."]),
                sec("", "html", ['<div class="go"><button class="p" id="gob">Begin</button><button id="goc">Go on where I stopped</button></div>']), sec("Good to know", "list", ["First you do everything on the table, with the bare motor. The launcher comes later.", "The springs stay <b>off</b> for this whole page.", "Your ticks are kept on this phone or computer, in this browser. The page works without internet.", "Nothing here has been tested on a real launcher yet. Every number is calculated or comes from the papers of the parts."])])
        elif f == "need":
            tl = [t for t in W.tools() if not t[0].startswith(("Helper", "Clip", "Wire stripper"))]; tl.insert(2, next(("Wire stripper", "for thin wire (26) and thick wire (14).", c) for a, _, c in W.tools() if a == "Wire stripper"))
            tl.append(("Screwdriver", "flat, for the four big screws of the driver.", S_(104, 88, '<path class="mt" d="M10 70L16 76L52 40L46 34Z"/><path class="dk" d="M46 34L52 40L88 14L76 4Z"/>'))); tl.append(("String", "strong, 3 m or more. For the yellow plug.", S_(104, 88, '<ellipse class="mt" cx="52" cy="44" rx="30" ry="22"/><path class="tl" d="M24 38Q52 60 80 38M24 46Q52 68 80 46M26 30Q52 50 78 30"/><path class="p2" d="M80 50Q96 60 92 82"/>')))
            pc = lambda v, a, b, c="": f'<div><svg viewBox="{v}">{b}</svg><b>{a}</b>{c}</div>'; V = {"esp": "-4 -4 34 78", "bts": "-4 -4 58 58", "hb": "-4 -10 63 51", "lead": "-2 -2 40 24", "mot": "-2 -2 38 30", "swh": "-4 -8 44 34"}
            pt = "".join(pc(V[d], cap1({"swh": "three green levers"}.get(d, DEV[d]["the"][4:])), f"<g>{art(d)}</g>", ({"swh": "Printed. Two screws touch when you press."}.get(d, DEV[d]["look"])) + f'<br><span class="nt">Also called: {DEV[d]["mark"] if d != "swh" else "contacts, SW"}</span>') for d in V)
            j = sum(1 for w in I.values() if w.get("g") == "jumper" and w["id"].startswith("L")); hv = len({w["b"] for k, w in I.items() if k.startswith("L") and w.get("g") != "jumper" and w["b"][0] == "esp"})
            T[f] = dict(title="What you need", kind="text", wide=1, s=[sec("Tools", "html", ['<div class="tl_">' + "".join(f"<div>{s_}<b>{a}</b>{b}</div>" for a, b, s_ in tl) + "</div>"]), sec("Parts, and what they look like", "html", ['<div class="tl_">' + pt + "</div>"]),
                sec("Small things", "list", ["Resistors: two 10 k, one 1 k, one 680 ohm, one 22 k, one 100 k. One capacitor 1 uF. A capacitor 100 nF if you have one.", f"Plug wires with a socket at both ends, 20 cm: <b>{j}</b> whole ones, <b>{math.ceil(hv / 2)}</b> to cut in half, 3 for the table tests.", "Thin wire (26): about 3.5 m. Very thick wire (14), red and black, for the motor.", "The big battery (3 cells, 11.1 volts) and its Y piece with yellow plugs."]),
                sec("", "warn", ["<b>The lever wires must be long enough.</b> " + rule("EB", "two wires for each contact (50 cm for the two levers on the rail, 40 cm for the one on the gear stand)", "Cut 50 cm for the two levers on the rail, 40 cm for the gear lever. A building sheet of the launcher says 40 cm for all three. That is too short for the two on the rail. Are they on already? Solder a piece on.")])])
        elif f == "boards":
            T[f] = dict(title="Know the boards", kind="text", all=1, s=[sec("", "p", ["So the parts lie on your table. Antenna of the small computer up, USB sockets down. The big screws of the motor driver look to the right."]), sec("Read the word on the board", "warn", ["The printed word is right, not the place in the drawing. Count nothing. Read.", "The motor driver has a small printed table <b>beside</b> its 8 pins. It names both rows, in the same order as the pins."]),
                sec("", "list", ["<b>Small computer:</b> two rows of 22 pins. Its pins look <b>down</b>, the plugs go on from below. You measure on top: every pin has a solder dot beside its name.", "<b>Motor driver:</b> 8 pins on the left, 4 big screws on the right: battery on <b>B+</b> and <b>B-</b>, motor on <b>M+</b> and <b>M-</b>.", "<b>Hole board:</b> no printed words. You write four names on it."])])
    ALL.update(out=out, T=T, tests=Bd.tests, inn=Bd.inn); return ALL

# ------------------------------------------------------------------ 7. the page
HELP = [h for h in W.HELP if h[0] in ("BEEP", "SILENT")] + [
    ("OHM", "The ohms are wrong", ["<b>OL</b> where a number must be: one joint is open. Pull at both legs gently. Heat the loose one again.", "Ten times too much or too little: you took the wrong resistor. Measure it at its two legs.", "Half of the number: a second way for the current. Look for a bridge of solder.", "The number creeps up: a capacitor is filling. Wait until it stands still.", "Your fingers count too. Hold the probes at the plastic."]),
    ("VOLT", "The volts are wrong", ["<b>A minus sign:</b> red and black are swapped somewhere. Do not go on. Battery out, find out where.", "<b>0 volts:</b> look at the 20 A fuse. Then at the yellow plug: is it pushed in right to the end?", "Pin 2 shows more than <b>2.4 volts</b>: yellow plug out at once. The 22 k resistor is missing or loose."]),
    ("LOOK", "Something gets hot, smells, or moves by itself", ["Pull the <b>yellow plug</b>. Then the battery. Then USB. In this order.", "Do not touch the hot part. Wait 5 minutes.", "Go back to the last page with ticks and measure every line again."])]
CSS = """.wl div{white-space:normal}.lb{paint-order:stroke;stroke:#fff;stroke-width:.8px;stroke-linejoin:round}.prt{font-size:1.7px;fill:#222;text-anchor:middle}.pen{font-size:2.6px;font-weight:bold;fill:#111}.onchip2{font-size:2.4px;fill:#111}.lbl[data-of^="hb"],.lbl[data-of^="leg"]{display:none}.sink{fill:#bdbdbd;stroke:#222;stroke-width:.15}.fin{fill:none;stroke:#a6a6a6;stroke-width:.5}.dot{fill:#fff;stroke:#b0b0b0;stroke-width:.12}.rail{fill:none;stroke:#8a8a8a;stroke-width:.7;stroke-linecap:round}.res{fill:#efe6d2;stroke:#222;stroke-width:.2}.grn{fill:#d3ead3;stroke:#222;stroke-width:.2}.yel{fill:#ffe27a;stroke:#222;stroke-width:.2}
.thr{fill:none;stroke:#d3202a;stroke-width:3.4}.thb{fill:none;stroke:#111;stroke-width:3.4}g .cu{fill:none;stroke:#c08a50;stroke-width:2}.gap{fill:#fff}.bx{fill:#fff;stroke:#000;stroke-width:.5}.rl{fill:#e9e9e9;fill-opacity:.75;stroke:#666;stroke-width:.2}.sled{fill:#bdbdbd;stroke:#222;stroke-width:.2}.ic .cu{fill:#d9a066;stroke:#111;stroke-width:1.2}"""
SIZE = {"esp": (25.4, 70.2), "bts": (BW, BH), "btsu": (BW, BH), "hb": (55, 31), "lead": (32, 22), "mot": (32, 23), "leg": (10, 10)}
PAN = {"table": ([-14, -9, 214, 136], "The parts on the table, seen from above."), "under": ([318, -7, 84, 72], "The motor driver, turned over like a page of a book. You look at its underside."), "box": ([412, -12, 140, 150], "The box on the launcher, seen from above. Its front is up."), "whole": ([552, -12, 128, 226], "The launcher, seen from above. Its front is up."), "both": ([412, -12, 268, 226], "Left: the box, bigger. Right: the whole launcher. Both seen from above, the front is up.")}
NAME = lambda k: {"10k R": "10 k", "10k L": "10 k", "link": "link", "1k": "1 k", "1uF": "1 uF", "100nF": "100 nF", "100k": "100 k", "22k": "22 k"}.get(k) or (k[:2] + (" +" if k.endswith("red") else " -") if k[0] == "P" else k[:4] + (" A" if k.endswith("pin") else " B") if k.startswith("L4") else "pin " + k[1:] if k[0] == "S" else k)
ID = lambda k: "w-" + k.replace(" ", "-")
def where(e):
    """how to find a pad"""
    d, p = e; o = lambda n: ["", "first", "second", "third", "4th"][n] if n < 5 else f"{n}th"
    if d == "esp":
        side, i = PAD(e)[2], round((PAD(e)[1] - 7.9) / 2.54); return ("Left" if side == "L" else "Right") + " row, " + (f"{o(i + 1)} pin from the antenna end." if i < 11 else f"{o(22 - i)} pin from the USB end.")
    if d in ("bts", "btsu"):
        if p in SCR: return "Big screw, " + o(1 + round((SCR[p][1] - 23.9) / 5)) + " from the round capacitor." if d == "bts" else "Big joint at the edge, on the side of the four screws."
        u, v = HDR[p]; return ("Row at the edge" if u < 3 else "Inner row") + f", {o(1 + round((v - 31.1) / 2.53))} from the middle of the board." + (" The names stand in the small table beside the pins." if d == "bts" else "")
    if d == "hb": i = p.split("@")[1]; r, h = LAY[i][p.split("@")[0]]; return f"Row {r} from the top, hole {h} from the left."
    return {"lead": "Comes from the fuse and the yellow plug.", "mot": "Comes out of the motor.", "leg": "The leg that is still free.", "swh": "Right wall of the rail, at the front.", "sws": "Left wall of the rail, at the front.", "swi": "On the gear stand, under the main gear."}[d]
def assemble(D):
    A = pages_(D); V, Q = big(D); G_ = {k: g for g, ks in GROUPS for k in ks.split()}; out = []; inn = []; I = D["I"]
    def st(f, t={}):
        lab = lambda n, x: [f"{n} {x}", x != "OUT"] if t.get("kind") != "stop" and x != "LATER" else [f"{n}: goes in on this page", True] if x != "OUT" else [f"{n} OUT", False]
        return [lab("Battery", t.get("bat", "OUT")), lab("USB", t.get("usb", "OUT")), ["No springs", False]] + ([["Motor not on the driver", False]] if f in ("p-power", "power", "first") else [])
    def frame(p, k): p["box"], p["cap"] = PAN[k]; p["pans"] = ["box", "whole"] if k == "both" else [k]
    for f in FLOW:
        if isinstance(f, tuple):
            pt, ks = f; t, why, pre = INTRO[pt]; T_ = {k: x for k, x in zip(ks, A["out"][pt])}
            li = "".join(f'<div><svg viewBox="0 0 44 14"><path d="M1 7H43" stroke="#111" stroke-width="{10 if I[k].get("g") == "14 AWG" else 8}"/><path d="M2 7H42" stroke="{COL[I[k]["col"]]}" stroke-width="{8 if I[k].get("g") == "14 AWG" else 6}"/>' + ('<path d="M2 7H42" stroke="#fff" stroke-width="6" stroke-dasharray="6 6"/>' if I[k]["col"] == "red/white" else "") + f'</svg><span><b>{NAME(k)}</b> {re.sub("<.*?>", "", T_[k]["facts"][0])}' + (f', {T_[k]["facts"][1]}' if I[k].get("row", "").startswith("L") else "") + "</span></div>" for k in ks if I[k].get("col"))
            li2 = "".join(f'<div><svg viewBox="0 0 44 14"><path d="M1 7H43" stroke="#777" stroke-width="1.6"/>' + ("" if k == "link" else '<rect x="12" y="2" width="20" height="10" rx="3" fill="#fff" stroke="#111" stroke-width="1.4"/>') + f'</svg><span><b>{NAME(k)}</b>{" capacitor" if I[k]["R"] is None else "" if k == "link" else " resistor"}</span></div>' for k in ks if not I[k].get("col"))
            p = dict(id="p-" + pt, kind="intro", part=pt, title=t, m="Overview", g=G_[pt], st=st("p-" + pt), s=[sec("", "p", [why]), sec("Before", "ticks", pre), sec("In this part", "html", [f'<div class="wl">{li2}{li}</div>'])]); frame(p, {"under": "under", "volt": "under", "levers": "both"}.get(pt, "table")); out.append(p)
            for k in ks:
                x, w = T_[k], I[k]; ways = way(D, k); S = [f"{WNAME(k)}{'ab'[i]}" for i in range(len(ways))]; p = dict(id=ID(k), kind="wire", part=pt, n=NAME(k), m=x["h1"], h1=x["h1"], facts=x["facts"], g=G_[pt], col=w.get("col") or "bare metal", st=st(pt), show=S, rings=[], s=[])
                if x["smp"]: p["smp"] = x["smp"]
                if ways[0][0] == "table":                                                               # as big as the two parts at its ends
                    R = [(AT["table"][d][0], AT["table"][d][1], *SIZE[d]) for d in {{"btsu": "bts"}.get(e["e"][0], e["e"][0]) for e in x["ends"]} if d in AT["table"]] + [(u, v, 0, 0) for u, v in ways[0][1]]
                    x0, y0, x1, y1 = min(a[0] for a in R) - 14, min(a[1] for a in R) - 7, max(a[0] + a[2] for a in R) + 9, max(a[1] + a[3] for a in R) + 7; p["box"], p["pans"], p["cap"] = [x0, y0, x1 - x0, y1 - y0], ["table"], PAN["table"][1]
                else: frame(p, "whole" if k.startswith("L4") else "under")
                E = []
                for i, e in enumerate(x["ends"]):
                    e, role = e["e"], e["role"]; d = e[0]; same = lambda q: q and (q == e or {q[0], e[0]} == {"bts", "btsu"} and q[1] == e[1]); pan = ways[0][0]; u, v = ways[0][1][-1 if d == "esp" else 0] if pan == "whole" else on(pan, e); plug = d == "esp" or x["kind"] == "plug"
                    nm = cap1(DEV[d]["the"][4:]) + (f", {PAD(e)[3]}" if d not in ("mot", "lead", "leg") else ""); rt = {"now": "Push it on here now" if plug and role == "now" else "Screw it in here now" if d == "bts" else "Solder here now", "later": "Free end, for the next wire", "done": "Done already" if d.startswith("sw") else "Comes from here"}[role]
                    E.append(dict(pid=pid(e), role=role, rt=rt, name=nm, mark=DEV[d]["mark"], where=where(e), group=[], has=[NAME(j) for j in inn if same(I[j]["a"]) or same(I[j]["b"])], vis=0, x=round(OFF[pan][0] + u, 2), y=round(OFF[pan][1] + v, 2)))
                p["ends"] = E; pan, uv, body_ = max(ways, key=lambda t: t[0] in p["pans"] and length2(t[1])); half = length2(uv) / 2; acc = 0
                if not body_:
                    for a, b in zip(uv, uv[1:]):
                        d = math.dist(a, b)
                        if acc + d >= half: q = (half - acc) / d; p["tag"] = [round(OFF[pan][0] + a[0] + q * (b[0] - a[0]), 1), round(OFF[pan][1] + a[1] + q * (b[1] - a[1]), 1)]; break
                        acc += d
                    if half < 9: p.pop("tag", None)
                if x["warn"]: p["s"].append(sec("", "warn", x["warn"]))
                if x["before"]: p["s"].append(sec("Must be done before", "list", x["before"]))
                if x["say"]: p["s"].insert(0, sec("", "p", [x["say"]]))
                p["s"] += [sec("Do", "steps", x["do"]), sec("Measure, with all power away", "ticks", x["meas"])]; out.append(p); inn.append(k)
            continue
        t = A["T"][f]; p = dict(id=f, m=SHORT[f], g=G_[f], title=t["title"], kind=t["kind"], s=t["s"], st=[] if t["kind"] == "text" else st(f, t), **{k: t[k] for k in ("wide", "all", "show") if k in t}); v = {"boards": "table", "parts": None, "meter": "table", "usb": "table", "isr": "under", "first": "table", "turn": "table", "box": "box", "press": "both", "string": "whole", "turn2": "whole"}.get(f)
        if v: frame(p, v)
        if f == "box": inn = [k for k in inn if not k.startswith("S")]
        out.append(p)
    for p in out:                                                                                      # the ticks' names hang on their words: when a test changes, its old tick is gone
        p["s"] = [dict(s) for s in p["s"]]
        for s in p["s"]:
            if s["k"] == "ticks":
                L = []
                for x in s["i"]:
                    y = dict(x) if isinstance(x, dict) else dict(t=x); y["id"] = "%s-%08x" % (p["id"], zlib.crc32(json.dumps(x, sort_keys=True).encode())); y["pads"] = [q for q in y.get("pads", []) if q in Q]; L.append({k: v for k, v in y.items() if v not in ("", 0, [])})
                s["i"] = L
    ids_ = [x["id"] for p in out for s in p["s"] if s["k"] == "ticks" for x in s["i"]]; assert len(ids_) == len(set(ids_)), f"two ticks with the same words on one page: {[i for i in ids_ if ids_.count(i) > 1]}"
    return out, V, Q, A
def length2(P): return sum(math.dist(a, b) for a, b in zip(P, P[1:]))
def page(D):
    pages, V, Q, A = assemble(D); w = {NAME(k): x.get("col") or "bare metal" for k, x in D["I"].items()}
    data = dict(key="wire-guide-launcher", panels=list(OFF), first="yellow plug out, big battery out, USB out.", ci=0, di=0, pages=pages, pads=Q, views={k: v[0] for k, v in V.items()}, col=COL, w=w, mode=W.MODE, help=HELP)
    old = '<noscript><p style="padding:20px">This page needs JavaScript. Open it in Safari or Chrome.</p></noscript>'; assert old in W.PAGE
    t = W.PAGE.replace(old, open(os.path.join(ROOT, "scripts", "copy_note.html"), encoding="utf-8").read().strip()).replace("</style></head>", CSS + "\n</style></head>").replace("@@TITLE@@", "Wire the launcher, one wire at a time").replace("@@SEARCH@@", "Step by step wiring guide for the launcher: small computer, motor driver, hole board, big motor and three levers. One wire per page with both ends marked, the meter test after every wire, and five stop pages before the battery or the motor may be used. Works on a phone, keeps your ticks.").replace("@@MAP@@", the_map(D)).replace("@@SYM@@", "".join(f'<g id="v-{k}">{v[1]}</g>' for k, v in V.items())).replace("@@DATA@@", json.dumps(data, separators=(",", ":"), ensure_ascii=True).replace("</", "<\\/")); return t, pages, A
def main():
    D = load(); h, pages, A = page(D); open(OUTF, "w", encoding="utf-8").write(h); print(f"wrote {OUTF}: {sum(p['kind'] == 'wire' for p in pages)} wires and parts, {len(pages)} pages, {len(A['tests'])} tests held against the wires, {len(h) // 1024} kB")
    L = compare(D); print(f"the sources disagree in {len(L)} places:"); [print(f"  {lv:6s} {t}") for lv, t in sorted(L, key=lambda x: ("MUST", "SHOULD", "NICE").index(x[0]))]
    return 1 if any(lv == "MUST" for lv, _ in L) else 0
if __name__ == "__main__": sys.exit(main())
