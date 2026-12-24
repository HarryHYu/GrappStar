#!/usr/bin/env python3
"""ENOUGH_WIRE.pdf, one side, for the back of FLAGS_evenings: python3 docs/build/wire_flags/enough.py      (node with playwright, Liberation Sans)
Metres per job, thickness and colour come from the same lists as the flags (flags.py). Warmth is worked out in heat(). Typed are the reasons, what may
take another wire's place, and the usual thickness of old cables (sources in README.md). test_flags.py checks the sums."""
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import flags as F  # noqa: E402
from make_electronics_bench import CSS, rows  # noqa: E402

WASTE = 1.15
MOTOR = {str(n) for n in range(39, 47)}          # the eight wires that go to the dart's motors
AREA = lambda awg: math.pi / 4 * (0.127 * 92 ** ((36 - awg) / 39)) ** 2          # mm2 of copper
BUNDLE = lambda awg: 1.16 * math.sqrt(4 * AREA(awg) / math.pi)                    # mm across the bare, twisted strands (a round heap of strands has gaps)


def heat(awg, amp, s=10):
    """degrees warmer after s seconds, if no warmth gets away: the most it can be"""
    return (amp / AREA(awg)) ** 2 * 1.72e-8 * 1e12 / 3.45e6 * s


def metres():
    """{job: {(gauge, colour): metres with waste}}; evening D uses the free ends E and F of evening C as its wires 1 and 2"""
    jobs = {"Evening C": [w for w in F.evenings() if w["no"].startswith("C")], "Evening D": [w for w in F.evenings() if w["no"].startswith("D") and w["no"] not in ("D-1", "D-2")], "Launcher": F.launcher(), "Dart, new body": F.dart()}
    thick = float(re.search(r"\| 14 AWG silicone red and black \| about ([\d.]+) m each \|", F.read("docs/build/ELECTRONICS_BUILD.md"))[1]); o = {}
    for k, W in jobs.items():
        t = o.setdefault(k, {})
        for w in W:
            if w["mm"]: t[(w["gauge"], w["col"])] = t.get((w["gauge"], w["col"]), 0) + w["mm"] / 1000 * WASTE
            else: t[(w["gauge"], w["col"])] = thick                      # P2 and P3 have no length in the list: the parts list says so much for both together
    return o


def up(x): return math.ceil(x * 20 - 1e-9) / 20                          # to the next 5 cm
def num(x): return f"{up(x):.2f}".rstrip("0").rstrip(".")


def table():
    o = [["Job", "Thickness", "Metres of each colour, 15 % waste is in", "All"]]
    for job, t in metres().items():
        for i, g in enumerate(sorted({g for g, _ in t}, key=lambda g: (not g[0].isdigit(), g))):
            q = {c: m for (a, c), m in t.items() if a == g}
            if g == "plug wire": o.append([job if not i else "", "plug wire", "20 cm long, one each: " + ", ".join(q), f"<b>{len(q)}</b>"]); continue
            o.append([job.split(",")[0] if not i else "", g, ", ".join(f"{c} <b>{num(m)}</b>" for c, m in sorted(q.items(), key=lambda x: -x[1])), f"<b>{num(sum(up(m) for m in q.values()))} m</b>"])
            if job.startswith("Dart") and g == "28 AWG":
                mo = {c: sum(w["mm"] for w in F.dart() if w["no"] in MOTOR and w["col"] == c) / 1000 * WASTE for c in ("red", "black")}; o[-1][2] += ". Of this soft wire for 39 to 46: " + ", ".join(f"{c} <b>{num(m)}</b>" for c, m in mo.items())
    return o


T = lambda awg, amp: f"{heat(awg, amp):.0f}"
RULES = [["Thickness", "10 turns", "Where", "Why, in five words", "Instead"],
         ["<b>14 AWG</b>", 14, "launcher: driver to big motor", "12 A blocked, 20 A fuse", "2.5 mm² loudspeaker cable. <b>Never thinner</b>"],
         ["<b>22 AWG</b>", 22, "evening C; dart 1, 3, 7, 8, 12", "carries all current, 2 A", "20 to 24. Not thinner"],
         ["<b>24 AWG</b>", 24, "dart 15, 16, 17", "5 volts for the computer", "22 or 26"],
         ["<b>26 AWG</b>", 26, "dart 2, 4 to 6, 9 to 11, 13, 14, 18, 19; D-6, 7", "motors or cells, 2 A", "24. Not thinner"],
         ["<b>26 AWG</b>", 26, "launcher, thin wires", "only signals, long, strong enough", "22 to 28"],
         ["<b>28 AWG</b>", 28, "dart, all others; evening D", "signals, small motors", "26 or 30. <b>But only 28: D-8, and 39 to 46 with soft rubbery skin</b>"]]


def page():
    turns = [[r[0], r[1] if i == 0 else f"{10 * BUNDLE(r[1]):.0f} mm", *r[2:]] for i, r in enumerate(RULES)]
    return f"""<h1>Is there enough wire?</h1>
<p>Lay your wire beside a tape measure. Not all jobs come at once: wire of evenings C and D can be used again later. Dart: the new body.</p>
{rows(*table())}
<p><b>Evening D: measure the 28 AWG first. 4.8 m or more: cut D-8 (green) first, one piece of 3.76 m, exactly 28 AWG, no scrap.</b> Less: its sheet says how. Its resistance measures the current. Launcher: the lead from the battery is made already, you make only the two wires from driver to big motor. The colour of each number stands on its flag, look there first.</p>
<h2>How thick, and why. A smaller number is a thicker wire</h2>
{rows(*turns)}
<p><b>Kitchen test, no battery:</b> bare 15 cm of a leftover, twist it, wind it 10 times round a nail of 2 mm or thinner, turns side by side, and measure the 10 turns with a ruler. The table says how long they are, about. 20 AWG: {10 * BUNDLE(20):.0f} mm, 18: {10 * BUNDLE(18):.0f}, 16: {10 * BUNDLE(16):.0f}. Between two numbers: count it as the thinner wire. Or a wire stripper: the notch that takes the skin and no copper has the number.</p>
<h2>A colour is missing</h2>
<ul><li><b>Red is only plus, black is only minus. Never exchange these two,</b> never use one of them for anything else. No red or black left: another colour with red or black tape at <b>both</b> ends.</li>
<li>Another colour is fine, another place never. One may stand in for the other: white, yellow, green, blue, purple, grey, orange, red/white. <b>Write the new colour on both flags</b> first, then solder. Two wires beside each other get two colours.</li></ul>
<h2>Leftovers</h2>
{rows(["Old thing", "Usual inside", "Good for", "Never for"],
      ["servo lead", "26, thick ones 22", "all 26 in the dart, launcher's thin wires, D-6, D-7", "big motor"],
      ["USB cable", "green, white 28. Red, black 24 to 28", "signals, practice. Red and black also carry 2 A if the kitchen test says 24 or thicker", "big motor. Dart 39 to 46"],
      ["network cable", "24, eight wires", "practice; launcher's thin wires, if it has many fine strands", "one stiff strand: anything that moves or lies in the dart"],
      ["loudspeaker cable", "0.75 to 2.5 mm²", "<b>2.5 mm², if red under a scratch:</b> the big motor. Mark plus", "0.75 and 1.5 mm² at the big motor"],
      ["mains cable", "do not cut, leave it whole", "nothing", "<b>everything</b>"])}
<p>Loose cable only, in no socket. Lay one bare strand on wood and scratch it hard with a knife, away from your fingers. Red below the silver: copper, good. <b>Silver all the way through: aluminium.</b> It breaks and does not take solder: throw it out.</p>
<h2>Too thin for the motor? It gets warm</h2>
{rows(["After 10 seconds, at most", "14 AWG", "16 (1.5 mm²)", "18 (0.75 mm²)", "22", "26", "28"],
      ["launcher's motor blocked, 12 A", *(f"{T(a, 12)} °C more" if heat(a, 12) < 150 else "<b>melts its skin</b>" for a in (14, 16, 18, 22, 26, 28))],
      ["dart, everything together, 2 A", *(f"{T(a, 2)} °C more" for a in (14, 16, 18, 22, 26, 28))])}
<p>Calculated, not measured, for no warmth lost. The fuse lets 20 A through for a long time: so <b>1.5 mm² gets too hot at the big motor, only 14 AWG or 2.5 mm² may go there.</b> <b>Never join the two sides of a battery with a wire to try it:</b> that is a short. The honest test comes by itself: motor runs free for 10 seconds, battery out, feel along the wires. <b>Never hold or block the motor for a test.</b> A smell or smoke: battery out at once. A cool wire is no proof: the thickness decides. Warmer than lukewarm: stop, thicker wire.</p>"""


def build():
    css = CSS + ".page{padding:7mm 11mm 9mm!important}h1{font-size:16pt!important;margin:0 0 1mm!important}td,th{padding:.35mm 1.2mm!important}p{margin:.4mm 0!important}li{margin:.1mm 0!important}th:nth-child(2){white-space:nowrap}table:first-of-type td:nth-child(1),table:first-of-type td:nth-child(2),table:first-of-type td:nth-child(4){white-space:nowrap}"
    html = ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Is there enough wire?</title><style>' + css + '</style><body>'
            f'<section class="page" style="--f:8.6pt;--g:.9mm;--p:15mm">{page()}<div class="foot"><span>Is there enough wire?</span><span>docs/build/wire_flags/enough.py</span></div></section></body></html>')
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close();if(Math.min(...r)<0)process.exit(3)})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = Path(d, "s.html"), Path(d, "s.js"); h.write_text(html, encoding="utf-8"); j.write_text(js)
        if subprocess.run(["node", str(j), str(h), str(HERE / "ENOUGH_WIRE.pdf")]).returncode: sys.exit("ENOUGH_WIRE.pdf: too long")


if __name__ == "__main__":
    build()
