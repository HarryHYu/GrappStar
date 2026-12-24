#!/usr/bin/env python3
"""Little paper flags for the wires: python3 docs/build/wire_flags/flags.py      (node with playwright, Liberation Sans)
  FLAGS_evenings.pdf  evening C (letters) and D (numbers)      FLAGS_launcher.pdf      FLAGS_dart.pdf (new body, round 11)
Nothing about a wire is typed here. Evening C is read from make_electronics_bench.py, evening D from firmware/set_before/WIRING.md, the launcher from the
wiring table in ELECTRONICS_BUILD 5.4, the dart from kedge/pack_v39/wire_cut_list.csv. The order is the one of the two wire guides. Typed are only the
plain names of the parts (NAMES). A wire nobody knows a plain name for stops the program. test_flags.py holds every flag against the lists and the guides."""
import csv
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
read = lambda p: (ROOT / p).read_text(encoding="utf-8")
SHORT = 80          # mm: a wire up to this length gets one flag, in its middle

# the words of the lists -> (plain name of the part, what stands at the pad)
NAMES = [(r"ESP32 GPIO(\d+)$", "small computer", r"pin \1"), (r"ESP32 (3V3|GND)$", "small computer", r"\1"), (r"BTS7960 (RPWM|LPWM|R_EN|L_EN|VCC|GND)$", "motor driver", r"\1"), (r"BTS7960 (R_IS) and L_IS.*", "motor driver, underside", r"\1 and L_IS"),
         (r"BTS7960 B\+ screw: 100 k.*", "motor driver screw B+", "leg of the 100 k"), (r"BTS7960 screw ([BM][+-])$", "motor driver", r"screw \1"), (r"hole board, IS input.*", "hole board", "row IS"), (r"hole board, GPIO(\d) node.*", "hole board", r"row \1"), (r"hole board GND", "hole board", "row GND"),
         (r"lead #2 (red|black)", "lead with 20 A fuse", r"\1 wire"), (r"motor (red|black)$", "big motor", r"\1 wire"), (r"SW_HOME.*", "RIGHT lever", "screw"), (r"SW_SEATED.*", "LEFT lever", "screw"), (r"SW_INDEX.*", "GEAR lever", "screw"),
         (r"Front spring.*", "front spring", "its tab"), (r"BM strip tab.*", "thin strip between cells", "its tab"), (r"Rear plate.*", "rear plate", "solder side"), (r"BMS (B-|BM|B\+|P\+|P-)$", "battery board", r"\1"), (r"Charge socket pin (\d).*", "WIDE socket (charge)", r"pin \1"),
         (r"Power loop socket pin (\d).*", "SMALL socket (ON plug)", r"pin \1"), (r"MP1584 (IN\+|IN-|OUT\+|OUT-).*", "5 volt converter", r"\1"), (r"INA219 (VIN\+|VIN-|VCC|GND|SDA|SCL)$", "current sensor", r"\1"), (r"BNO085 (VIN|GND|SDA|SCL)$", "motion sensor", r"\1"),
         (r"DRV#1 VM.*", "FRONT motor driver", "VIN"), (r"DRV#2 VM.*", "REAR motor driver", "VIN"), (r"DRV#1 (GND|SLP|[AB]IN[12]|[AB]OUT[12]).*", "FRONT motor driver", r"\1"), (r"DRV#2 (GND|SLP|[AB]IN[12]|[AB]OUT[12]).*", "REAR motor driver", r"\1"),
         (r"XIAO (5V|GND|3V3|D\d+).*", "small computer", r"\1"), (r"Schottky anode.*", "diode", "PLAIN end"), (r"Schottky cathode.*", "diode", "STRIPED end"), (r"VTX (5V|GND|video).*", "video sender", r"\1"), (r"Camera (\+|-|video).*", "camera", r"\1"),
         (r"Deploy N20 ([+-]).*", "pods motor", r"\1 tab"), (r"Leg N20 ([+-]).*", "leg motor", r"\1 tab"), (r"Drill motor (RIGHT|LEFT) ([+-]).*", r"\1 drill motor", r"\2 tab"), (r"Capacitor \+.*", "capacitor", "LONG leg"), (r"Capacitor -.*", "capacitor", "leg at the STRIPE"),
         (r"converter (OUT\+|OUT-|IN\+|IN-)$", "converter 8.0 V", r"\1"), (r"driver AISEN \(through a 10 k resistor\)", "10 k resistor, then motor driver", "AISEN"), (r"driver (VIN|GND|AIN1|AIN2|AOUT1|AOUT2|AISEN)$", "motor driver", r"\1"), (r"driver GND, the second pad", "motor driver", "second GND"),
         (r"motor tab (\d)", "drill motor", r"tab \1"), (r"spring wire (\d)", "contact on the cork", r"spring wire \1"), (r"clip lead (red|black)", "lead with 10 A fuse", r"clip on \1"), (r"hole board, (plus|minus) holes", "hole board", r"\1 pair"), (r"motor, by a clip", "small motor", "a tab, by a clip")]
# pads where a wrong wire can kill a board or short a battery: thick frame
HOT = re.compile(r"^(battery board|WIDE|SMALL|front spring|thin strip|rear plate|lead with|100 k)|(^5 volt converter|^converter)|^(motor driver) screw B|motor driver VIN|current sensor VIN|small computer (5V|3V3)|^diode|^capacitor LONG|video sender 5V|motor driver VCC|hole board plus")


def plain(t):
    for rx, a, b in NAMES:
        m = re.fullmatch(rx, t)
        if m:
            return m.expand(a), m.expand(b)
    raise SystemExit("flags.py: no plain name for: " + t)


def table(text, head):
    L = text.split("\n"); i = next(i for i, l in enumerate(L) if l.startswith(head)); o = []
    for l in L[i + 2:]:
        if not l.startswith("|"):
            break
        o.append([c.strip() for c in l.strip().strip("|").split("|")])
    return o


def guide(path):
    """{number on the page: (place in the order, [pads])} of a wire guide"""
    d = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', read(path), re.S)[1]); o = {}
    for i, p in enumerate(d["pages"]):
        if p["kind"] == "wire":
            o.setdefault(str(p["n"]), (i, [e["pid"] for e in p["ends"]], p["col"]))
    return o


def wire(no, a, b, col, gauge, mm):
    """mm None: long enough for two flags"""
    A, B = plain(a), plain(b); hot = any(HOT.search(" ".join(q)) for q in (A, B))
    return dict(no=no, a=A, b=B, src=(a, b), col=col, gauge=gauge, mm=mm, hot=hot)


def evenings():
    t = read("docs/build/make_electronics_bench.py"); o = []
    m = re.search(r"red (\w), (\w), (\w) and black (\w), (\w), (\w)\.", t); col = {**{k: "red" for k in m.groups()[:3]}, **{k: "black" for k in m.groups()[3:]}}; awg = re.search(r"red and black wire \((\d+ AWG)\)", t)[1]
    con = dict(re.findall(r"(\w) on <b>((?:IN|OUT)[+-])</b>", t)); j = re.search(r"join (\w) with (\w) and (\w) with (\w) with", t).groups(); pair = {j[0]: "plus", j[1]: "plus", j[2]: "minus", j[3]: "minus"}
    clip = dict(re.findall(r"lead (red|black) to (\w)", t)); clip = {v: k for k, v in clip.items()}
    assert re.search(r"Clip (E) to one tab \(or old wire\), (F) to the other", t) and len(con) == 4 and len(clip) == 2
    for k in "ABCDEF":
        a = f"clip lead {clip[k]}" if k in clip else f"hole board, {pair[k]} holes"
        b = f"converter {con[k]}" if k in con else "motor, by a clip"
        o.append(wire("C-" + k, a, b, col[k], awg, 100))
    for r in table(read("firmware/set_before/WIRING.md"), "| # | From | To | Colour |"):
        cm = re.search(r"([\d.]+) (cm|m)\b", r[5]); o.append(wire("D-" + r[0], r[1], r[2], r[3], r[4], float(cm[1]) * (10 if cm[2] == "cm" else 1000)))
    return o


def launcher():
    g, o = guide("docs/build/wire_guide_launcher.html"), []
    mm = lambda t: next((int(x) for x in re.findall(r"(\d+) mm", t)), 60 if t == "short" else None)
    for r in table(read("docs/build/ELECTRONICS_BUILD.md"), "| ID | From | To | Colour | Gauge | Length | Note |"):
        i, a, b, col, awg, ln = r[:6]; n = mm(ln); col = re.sub(r" \(.*|^pink or ", "", col); awg = "plug wire" if awg == "jumper" else awg
        if i in ("P1", "S1"):          # the Y piece and the USB cable are not single wires
            continue
        if i == "P2":
            for c, s in (("red", "+"), ("black", "-")): o.append(wire(f"P2 {s}", f"lead #2 {c}", f"BTS7960 screw B{s}", c, awg, None))
        elif i == "P3":
            for c, s in (("red", "+"), ("black", "-")): o.append(wire(f"P3 {s}", f"BTS7960 screw M{s}", f"motor {c}", c, awg, None))
        elif i.startswith("L4"):
            pin = re.match(r"ESP32 (GPIO\d+) and GND", b)[1]
            for s, c, to in (("A", "white", pin), ("B", "black", "GND")):
                w = wire(f"{i} {s}", a, "ESP32 " + to, c, awg, n); w["a"] = (w["a"][0], "screw " + s); o.append(w)
        else:
            o.append(wire(i, a, b, col, awg, n))
    return sorted(o, key=lambda w: g[w["no"]][0])


def dart():
    g, o = guide("kedge/pack_v39/wire_guide.html"), []
    for r in csv.DictReader((ROOT / "kedge/pack_v39/wire_cut_list.csv").open(encoding="utf-8")):
        o.append(wire(r["#"], r["from"], r["to"], r["colour"], r["gauge"], int(r["cut length mm"])))
    return sorted(o, key=lambda w: g[w["no"]][0])


SETS = [("evenings", "Electronics evenings C and D", evenings, 3), ("launcher", "The launcher's wires", launcher, 3), ("dart", "The dart's wires, new body", dart, 3)]


def flags(ws):
    """[(wire, this end, other end)]; a short wire: one flag, both ends on it"""
    o = []
    for w in ws:
        if w["mm"] is not None and w["mm"] <= SHORT: o.append((w, None, None))
        else: o += [(w, w["a"], w["b"]), (w, w["b"], w["a"])]
    return o


CSS = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Liberation Sans';color:#000}.page{width:210mm;height:297mm;padding:8mm 9mm;position:relative;page-break-after:always;overflow:hidden}.page:last-child{page-break-after:auto}
h1{font-size:13pt;margin:0 0 1mm}p{font-size:9pt;line-height:1.25;margin:0 0 1mm}.g{display:grid;grid-template-columns:repeat(3,62mm);gap:1.6mm 3mm;margin-top:1.5mm}
.f{height:17mm;border:.2mm dashed #000;display:flex;font-size:7.6pt;line-height:1.1}.f>div{width:31mm;padding:.9mm 1mm .5mm 1.2mm;overflow:hidden}.f>div+div{border-left:.2mm dotted #000}.hot>div{border:1.1mm solid #000!important;padding:.2mm .5mm}
.n{font-size:11.5pt;font-weight:bold;white-space:nowrap}.n small{font-size:7.2pt;font-weight:normal}.foot{position:absolute;bottom:4mm;left:9mm;font-size:7.5pt}b.p{font-size:9pt}"""


def draw(f):
    w, this, other = f; x = html.escape; n = f'<div class="n">{x(w["no"])} <small>{x(w["col"])}</small></div>'
    if this is None: L, R, l, r = w["a"], w["b"], "UP ▲:", "DOWN ▼:"
    else: L, R, l, r = this, other, "THIS end:", "far end:"
    side = lambda k, e: f'<div>{n}{k} {x(e[0])}<br><b class="p">{x(e[1])}</b></div>'
    return f'<div class="f{" hot" if w["hot"] else ""}">{side(l, L)}{side(r, R)}</div>'


def pages(title, ws):
    F = flags(ws); top, more = 42, 45; o = []; i = 0
    head = (f"<h1>{html.escape(title)}: flags</h1><p>Print at 100 %. Cut along the dashed lines. Lay the wire on the dotted line in the middle, fold the paper round it, clear tape over it. <b>2 cm away from the end,</b> so that the iron does not reach it. "
            "Put both flags of a wire on <b>before</b> you fix its first end. <b>Thick frame:</b> a wrong place can kill a board or short a battery, look twice. A short wire has one flag in its middle: UP is the end above the letters, DOWN the end below them. Order: as you work.</p>")
    if "dart" in title: head += "<p><b>No battery cell in the dart, ON plug out, USB out</b> while you work on wires. <b>Take every flag off before a tray slides into the dart:</b> paper takes room there, and it can catch.</p>"
    else: head += "<p><b>Battery out, USB out</b> whenever a wire moves.</p>"
    while i < len(F):
        k = top - (3 if "dart" in title and not i else 0) if not i else more; o.append((head if not i else "") + '<div class="g">' + "".join(map(draw, F[i:i + k])) + "</div>"); i += k
    return o


def build():
    for key, title, make, _ in SETS:
        P = pages(title, make()); body = "".join(f'<section class="page">{p}<div class="foot">{html.escape(title)}, page {i} of {len(P)}. Made from the wire lists by docs/build/wire_flags/flags.py</div></section>' for i, p in enumerate(P, 1))
        page = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style><body>{body}</body></html>'
        assert "\u2014" not in page and "\u2013" not in page
        js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const bad=await p.evaluate(()=>[...document.querySelectorAll('.f>div')].filter(d=>d.scrollHeight>d.clientHeight+1||d.scrollWidth>d.clientWidth+1).map(d=>d.innerText.replace(/\\n/g,' / ')));
const low=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-s.querySelector('.g').getBoundingClientRect().bottom)*25.4/96)));
console.log(process.argv[3].split('/').pop(),'free mm:',low.join(', '),bad.length?'TOO FULL: '+bad.join(' | '):'all words fit');if(bad.length||Math.min(...low)<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})().catch(e=>{console.error(e);process.exit(1)})"""
        with tempfile.TemporaryDirectory() as d:
            h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js"); h.write_text(page, encoding="utf-8"); j.write_text(js)
            if subprocess.run(["node", str(j), str(h), str(HERE / f"FLAGS_{key}.pdf")]).returncode: sys.exit(f"FLAGS_{key}: does not fit")


if __name__ == "__main__":
    build()
