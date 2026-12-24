"""LOGBOOK.md, LOGBOOK.pdf (to print), QUESTIONS.md, QUESTIONS.pdf. Run: python3 make_logbook.py (needs node with playwright)."""
import collections, os, re, subprocess
from history import PARTS, MINE, QUESTIONS
H = os.path.dirname(os.path.abspath(__file__))
WHO = {"S": "Student", "A": "AI tool", "B": "Both", "?": "Not known"}
n = collections.Counter(x[5] for _, e in PARTS for x in e); total = sum(n.values())
real = sum(x[1].startswith("Real") for _, e in PARTS for x in e)
Y = "https://youngscientist.au"
INTRO = [
 "<b>This history is a draft written by an AI tool from the project's files.</b> Before it goes to any judge the student reads it, corrects it and writes it again in their own words. The NSW Young Scientist rules say that text should be in the student's own words and that any use of generative AI must be described ([academic integrity](%s/academic-integrity/))." % Y,
 "<b>State: 24 December 2026.</b> No complete machine exists. Nothing has been thrown by the full size launcher. No drill has been in soil.",
 "<b>Dates</b> are those of the project files (UTC). In Sydney it can be one day later. Dates before November come from older notes and file dates, so they are less sure.",
 "<b>Who.</b> <b>Student</b>: decided, printed, tested, measured or found it. <b>AI tool</b>: drew, calculated or wrote it. <b>Both</b>: the line says who did what. Q1 to Q10: the files do not say, the student must answer (separate page of questions).",
 "<b>How we know.</b> <b>Real</b>: seen on a real part or read off it. <b>Calculated</b>: a sum or a simulation, not tried. <b>Drawing</b>: only drawn. <b>Choice</b>: a decision, no test behind it.",
]
ASK = [
 ("When research and when experiments began, and how earlier work influenced the project. Only work after 1 September of the year before is judged", "[rules](%s/rules/)" % Y, "Dates in the history. August and before is earlier work, entries 1 to 3"),
 ("Risk management in the logbook", "[rules](%s/rules/)" % Y, "Page \"Risks\""),
 ("All help and support written down. Any use of generative AI described", "[support](%s/providing-support/), [integrity](%s/academic-integrity/)" % (Y, Y), "Column \"Who\", page \"Help\""),
 ("Write the date each time, notes on the spot, raw data", "[secondary guide](%s/wp-content/uploads/2025/06/Secondary-guide.pdf)" % Y, "Blank pages"),
 ("The stages of the design, from first ideas through prototypes to the product (technology entries)", "[marking table, years 7 to 10](%s/wp-content/uploads/2025/05/Technological-Innovations-7-10.pdf)" % Y, "The history"),
 ("No names of student, school or teacher. PDF", "[how to enter](%s/how-to-enter/)" % Y, "None in here. Check photos too"),
]
HELP = [
 ("The student", "Goals, rules and choices. Buying, measuring, wiring, printing, putting together. Finding the faults of the first printed dart. The tests in soil and sand, when they are done."),
 ("An AI tool (Claude)", "Most drawings, all long programs, simulations and sums, most checks, and the first draft of this history. It made mistakes: entries 11, 28, 29, 34 and 36."),
 ("Other people", "To be filled in by the student (Q10): what they did, not their names."),
]
RISK = [
 ("Turning drill", "Winds in hair, sleeves, gloves", "By hand first, no motor. With a motor: no gloves, hair tied, battery out before touching"),
 ("Sharp points", "Cuts, a point through a foot", "Cork on the point when carried. Closed shoes. Other hand out of the way"),
 ("Cord or plastic lets go under pull", "Flies back into a face", "Glasses for everyone. Nobody in line with the cord. Never wrap it round a hand. Stop at the number of the piece"),
 ("Things in the ground, sand", "Cable, pipe, glass", "Ask the owner. Rake the lane first. Fill the holes"),
 ("Throwing with springs", "Can blind or worse. The law may count it as a weapon", "Not part of these pages. Not before an adult has settled it in writing and signed the risk form"),
]
def md_inline(t): return re.sub(r"</?b>", "**", t)
def ht(t): return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
def rows():
    i = 0
    for title, es in PARTS:
        yield title, None
        for e in es: i += 1; yield i, e

# ---------- Markdown ----------
m = ["# Project logbook", "", "*An anchor that a stuck rover throws, that plants itself, and that the rover pulls itself out on.*", ""] + ["- " + md_inline(t) for t in INTRO]
m += ["", "The blank pages for the coming tests are in [LOGBOOK.pdf](LOGBOOK.pdf). Questions for the student: [QUESTIONS.md](QUESTIONS.md).", "", "## What the NSW Young Scientist Awards ask for", "", "Read in December 2026. The rules for 2027 may differ.", "", "| They ask | Page | Where it is here |", "|---|---|---|"] + ["| %s | %s | %s |" % r for r in ASK]
m += ["", "## The history"]
for k, e in rows():
    if e is None: m += ["", "### " + k, "", "| No. | Date | We tried | What went wrong or was found | What changed | Who | How we know, proof |", "|---|---|---|---|---|---|---|"]
    else: m.append("| %s | %s | %s | %s | %s | **%s.** %s | %s. %s |" % tuple(md_inline(str(v)) for v in (k, e[0], e[2], e[3], e[4], WHO[e[5]], e[6], e[1], e[7])))
COUNT = "%d entries: %d student alone, %d AI tool alone, %d both, %d not known. In %d a real part was in the hand, or probably was." % (total, n["S"], n["A"], n["B"], n["?"], real)
m += ["", COUNT, "", "## What the student brought in", "", "Found or decided by the student, not by a program.", "", "| Finding or decision | Date | What it changed |", "|---|---|---|"] + ["| %s | %s | %s |" % r for r in MINE]
m += ["", "## Help", "", "| Who | What |", "|---|---|"] + ["| %s | %s |" % r for r in HELP]
m += ["", "## Risks", "", "Full forms: `docs/safety/RISK_ASSESSMENT.pdf`, `docs/safety/THROWN_POINTS.pdf`. An adult checks and signs them.", "", "| What | What could happen | What we do |", "|---|---|---|"] + ["| %s | %s | %s |" % r for r in RISK]
open(H + "/LOGBOOK.md", "w").write("\n".join(m) + "\n")
q = ["# Ten questions only the student can answer", "", "About 20 minutes, a guess. Speak the answers into the phone or write them by hand. Do not remember? Write \"do not know\". That is a good answer, a guess is not.", ""] + ["%d. %s" % (i + 1, md_inline(t)) for i, t in enumerate(QUESTIONS)]
open(H + "/QUESTIONS.md", "w").write("\n".join(q) + "\n")

# ---------- PDF ----------
CSS = """@page{size:A4;margin:11mm 12mm 13mm}*{box-sizing:border-box}body{font:9.6pt/1.32 'Liberation Sans',Arial;color:#000;margin:0;padding-right:.4mm}
h1{font-size:19pt;margin:0 0 2mm}h2{font-size:13pt;margin:5mm 0 1.5mm;break-after:avoid}h3{font-size:10.5pt;margin:3.5mm 0 1mm;break-after:avoid}
p{margin:0 0 1.6mm}ul{margin:0 0 2mm;padding-left:5mm}li{margin-bottom:1.1mm}a{color:#000}
table{border-collapse:collapse;width:100%;margin:0 0 2.5mm}td,th{border:.25mm solid #000;padding:.55mm 1.2mm;text-align:left;vertical-align:top}
th{font-weight:bold}thead{display:table-header-group}tr{break-inside:avoid}
.hist{table-layout:fixed;font-size:8.2pt;line-height:1.25}.proof{font-size:7pt;overflow-wrap:anywhere}
.pg{break-before:page;height:271mm;display:flex;flex-direction:column}.pg h2{margin-top:0}
.fill td{height:7.2mm}.c td,.c th{text-align:center}.c td:first-child{text-align:left}
.box{border:.25mm solid #000;padding:1.2mm 1.6mm;margin:0 0 2.5mm}.grow{flex:1}.box b{font-size:9pt}
.ln{border-bottom:.2mm solid #000;height:7.4mm}.two{display:flex;gap:3mm}.two>*{flex:1}.sm{font-size:8.4pt}"""
def table(head, body, cls="", widths=None):
    col = "<colgroup>" + "".join('<col style="width:%s%%">' % w for w in widths) + "</colgroup>" if widths else ""
    return '<table class="%s">%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, col, "".join("<th>%s</th>" % x for x in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % ht(str(c)) for c in r) for r in body))
lines = lambda k: '<div class="ln"></div>' * k
box = lambda t, k=0, grow=False: '<div class="box%s"><b>%s</b>%s</div>' % (" grow" if grow else "", t, lines(k))
def page(title, inner): return '<div class="pg"><h2>%s</h2>%s</div>' % (title, inner)
def after(name, calc):
    return page(name + ": after the test", '<p>Date: ____________ &nbsp; Test pages belong together: write the same date on both.</p>' + calc
      + '<div class="box grow"><b>Photo.</b> Ruler and a slip with date and try number in the picture. No faces, no names, no house number.</div>'
      + box("What surprised me", 5) + box("My prediction was right / wrong. Why?", 4) + box("What I change now, and why", 5) + box("Who helped, and with what (no names)", 1))
def before(q, mine):
    return '<p><b>Question:</b> %s</p>' % q + '<div class="box"><b>My own prediction, written BEFORE the first try and before I turn the page.</b><br>Date and time: ______________ &nbsp; %s%s</div>' % (mine, lines(2))
COND = '<p class="sm">Date: __________ &nbsp; Time: ______ to ______ &nbsp; Place (no address): __________________ &nbsp; Ground: __________________<br>Dry / moist / wet. Last rain: __________ &nbsp; Air: ____ °C &nbsp; %s</p>'
E = "&nbsp;"
def drill():
    g = lambda a: "10: %s 20: %s 40:" % (E * 6, E * 6)
    exp = [("Dug bed", "150 g", "0 to 3"), ("", "300 g", "2 to 3"), ("", "1 kg", "2 to 3"), ("", "150 g, lying flat, 20 degrees", "0 to 3"), ("Ordinary ground, not dug", "150 g", "0 to 3"), ("", "150 g, turned the WRONG way", "0"), ("", "1 kg", "2 to 3"), ("", "150 g, lying flat, 20 degrees", "0 to 3")]
    return page("Test 1: one drill, turned by hand", before("Does the drill pull itself into the ground, and how much push does it need?", "At 150 g it goes in: dug bed ___ of 3, ordinary ground ___ of 3. Because:")
      + COND % "Drill with 1 or 2 dents: ____ &nbsp; Point whole? ____"
      + '<p class="sm"><b>How:</b> learn the push on a kitchen scale. Drill leaning 45 degrees, or 20 where it says flat. Always the same push, up to 40 turns. New spot each time, 10 cm away. Write the depth in mm along the drill after 10, 20 and 40 turns. <b>Yes</b> = past 20 mm and still going: circle it. <b>No</b> = under 10 mm after 40 turns. A yes counts only if the right way gets 1 cm deeper than the wrong way. Stone hit: note it, do that try again. Never push harder than 1 kg.</p>'
      + table(["Ground", "Push", "Try 1, mm after turns", "Try 2", "Try 3"], [[a, b, g(0), g(0), g(0)] for a, b, c in exp], "fill sm", [15, 19, 22, 22, 22])
      + '<div class="box"><b>Counted:</b> yes at 150 g: ___ of 12. &nbsp; Wrong way: ___ of 3. &nbsp; Yes at 300 g: ___ of 3. &nbsp; Yes at 1 kg: ___ of 6.</div>' + box("Notes on the spot: every stone, slip, broken point, tries left out and why", 0, True) + '<p class="sm">Full guide: docs/next_version/drill_bite/BITE_TEST.pdf.</p>') + after("Test 1, drill by hand", '<p class="sm"><b>Calculated before any test, by an AI tool: how many of 3 tries go in.</b> Two sums that disagree, the range covers both. In the dart each drill gets about 150 g of push while the rope pulls gently.</p>' + table(["", "150 g", "300 g", "1 kg", "150 g, flat, 20 degrees"], [["Dug bed"] + [x[2] for x in exp[:4]], ["Ordinary ground", exp[4][2], "not tried. Wrong way, 150 g: " + exp[5][2], exp[6][2], exp[7][2]]], "sm"))
def garden():
    pr = [("thick stick", "0.4 (0.2 to 1.0)", "2.1 (0.6 to 4.1)", "2.0 (0.7 to 3.8)", "6.1 (1.5 to 11)", "15 (3.5 to 29)"), ("long screw", "0.4 (0.2 to 1.0)", "2.1 (0.4 to 4.1)", "2.0 (0.5 to 3.8)", "6.1 (1.1 to 11)", "15 (2.5 to 29)")]
    b = [[i, E, E, E, E, E] for i in range(1, 13)]
    return page("Test 2: garden pulls", before("Does the thread of a screw help against a level pull, or does a smooth stick of the same size hold as much?", "Soil: ____________ &nbsp; Thick stick ____ kg. Long screw ____ kg. Because:")
      + COND % "Scale with 2 litres of water shows: ____ kg"
      + '<p class="sm"><b>How:</b> both pieces in down to the mark. Keep the order of the garden form, and write down which came first. Fresh ground, 40 cm away. Pull level along the board, 1 cm every 2 seconds. Highest number in the first 5 cm, read from the film. <b>Stop at the number on the piece</b> and write "limit". A stone or a break: do the whole round again.</p>'
      + table(["Round", "Which first?", "Thick stick, kg", "Long screw, kg", "Screw divided by stick", "Stone, limit, broke, note"], b, "fill", [8, 14, 16, 16, 18, 28])
      + '<div class="box"><b>Middle value:</b> stick ____ kg, screw ____ kg, divided ____ &nbsp; Rounds in which the screw won: ____ of ____</div><p class="sm">Other pieces and the full guide: docs/next_version/anchor_tests/GARDEN_PULL_TEST.pdf.</p>' + box("Notes on the spot", 0, True)) + after("Test 2, garden pulls", '<p class="sm"><b>Calculated before any test, by an AI tool.</b> Kg on the scale, best guess (likely range). Screw divided by stick: 1.0 (0.6 to 1.1) in every soil, so the thread should not help.</p>' + table(["", "dry sand", "damp sand", "dug bed", "settled soil", "firm lawn"], pr, "sm"))
def sand():
    b = [[i, o, E, E, E, E] for i, o in enumerate(("L, F, T", "T, F, L", "F, L, T", "T, L, F", "L, F, T", "T, F, L"), 1)]          # as on SAND_DAY page 1 and thin page 12
    pr = [("Cart, wheels locked: printed cart, wheels 1.4 cm wide", "5.0 (4 to 11.5)", "4.5 (3.5 to 6)"), ("The same, cart from the house, wheels 3 cm wide", "5.7 (4 to 11.5)", "4.5 (3.5 to 6)"), ("Cart, wheels free", "2.8 (1.3 to 5.5)", "2 (0.5 to 4)"), ("Cart, wheels turned, push added", "1.7 (0.7 to 4.2)", "first 4 cm only"), ("Scoop, between 60 and 120 cm", "5.5 (3 to 7)", "not measured")]
    return page("Test 3: dry sand", before("How much easier does a stuck 5 kg cart come out when its wheels can turn, and does our scoop hold more than the cart needs?", "Locked ____ kg. Free ____ kg. Scoop ____ kg. Because:")
      + COND % "Cart and load: ____ kg &nbsp; Wheels: ____ cm high, ____ cm wide &nbsp; Sand loosened: ____ cm deep"
      + '<p class="sm"><b>How:</b> morning 1 in the printed order (L locked, F free, T turned), morning 2 by a coin. Cart dug in to the axles, the same way each time. Pull level and slowly, 1 cm a second. Cart at least 40 cm, scoop 120 cm. Fresh or freshly loosened sand each time. <b>Stop: cart 15 kg, scoop 7 kg.</b> Scoop only slides on top: write 0. Lay the scoop down by hand, never drop it. An adult is there.</p>'
      + '<p class="sm"><b>Morning 1,</b> only the cart, 6 rounds of 3 pulls. Turned = by a helper with sticks, stop at 6 kg. Helper\'s push: ____ kg</p>' + table(["Round", "Order", "Locked, highest / end", "Free, highest / end", "Turned, on the scale", "Locked divided by free"], b, "fill", [8, 18, 20, 20, 16, 18])
      + '<p class="sm"><b>Morning 2,</b> the scoop beside the locked cart, 5 rounds of 2 pulls.</p>' + table(["Round", "Scoop, highest kg", "Locked, highest kg", "Scoop divided by locked", "Note: limit, stone, broke, skated"], [[i, E, E, E, E] for i in range(7, 12)], "fill", [8, 18, 18, 18, 38])
      + '<div class="box sm"><b>Fixed before the test.</b> Free wheels help: locked divided by free is over 1 in at least 5 of 6 rounds and 1.5 or more in the middle one. The scoop stays in the race for a 3 kg rover: 4.3 kg or more in the middle one. Another question, does it clearly beat the locked cart: divided by it over 1 in all 5 and 1.5 or more in the middle one. We expect yes to the first and a tie in the second.</div><p class="sm">Full guide: docs/next_version/which_ground/SAND_DAY.pdf, pages 1 and 5.</p>' + box("Notes on the spot", 0, True)) + after("Test 3, dry sand", '<p class="sm"><b>Calculated or judged before any test, by an AI tool.</b> Kg for a 5 kg cart with wheels about 10 cm high, best guess (likely range). The numbers for free wheels are only a judgement.</p>' + table(["", "Highest pull", "At the end of the way"], pr, "sm"))
daily = page("A day in the workshop", '<p>Copy this page as often as you need it. One page a day, also when nothing worked.</p><p>Date: ____________ &nbsp; From ______ to ______</p>' + box("What I wanted to do", 2) + box("What I did", 6) + box("What went wrong, or what I measured (raw numbers, not rounded)", 6) + box("What I think now, and what I change", 4) + box("Next time", 2) + box("Help: who (no names) or which tool, and with what", 2) + '<div class="box grow"><b>Photo or sketch</b></div>')
b = ["<h1>Project logbook</h1><p>An anchor that a stuck rover throws, that plants itself, and that the rover pulls itself out on.</p><h2>How to read this</h2><ul>" + "".join("<li>%s</li>" % ht(t) for t in INTRO) + "</ul>",
 "<h2>What the NSW Young Scientist Awards ask for</h2><p>Read in December 2026. The rules for 2027 may differ.</p>" + table(["They ask", "Page", "Where it is here"], ASK, "sm", [52, 22, 26]),
 "<h2>What is in this book</h2><p>1. The history. 2. What the student brought in. 3. Help. 4. Risks. 5. Blank pages: one drill by hand, garden pulls, dry sand, a day in the workshop.</p>",
 '<h2>1. The history</h2>']
cur = []
def flush():
    if cur: b.append(table(["", "Date", "We tried", "What went wrong or was found", "What changed", "Who", "How we know, proof"], cur, "hist", [3.6, 8.4, 17, 23, 20, 14, 14])); cur.clear()
for k, e in rows():
    if e is None: flush(); b.append("<h3>%s</h3>" % k)
    else: cur.append([k, e[0], e[2], e[3], e[4], "<b>%s.</b> %s" % (WHO[e[5]], e[6]), '<b>%s.</b> <span class="proof">%s</span>' % (e[1], e[7])])
flush()
b += ["<p>%s</p>" % COUNT, "<h2>2. What the student brought in</h2><p>Found or decided by the student, not by a program.</p>" + table(["Finding or decision", "Date", "What it changed"], MINE, "sm", [50, 12, 38]),
 "<h2>3. Help</h2>" + table(["Who", "What"], HELP, "sm", [20, 80]),
 "<h2>4. Risks</h2><p>Full forms: docs/safety/RISK_ASSESSMENT.pdf and THROWN_POINTS.pdf. An adult checks and signs them.</p>" + table(["What", "What could happen", "What we do"], RISK, "sm", [22, 30, 48]), drill(), garden(), sand(), daily]
doc = lambda body: '<!doctype html><html lang="en"><meta charset="utf-8"><title>Logbook</title><style>%s</style><body>%s</body></html>' % (CSS, body)
ques = "<h1>Ten questions only you can answer</h1><p>About 20 minutes, a guess. Speak the answers into the phone or write them here. Do not remember? Write \"do not know\". That is a good answer, a guess is not.</p>" + "".join('<div style="margin-top:2.6mm;break-inside:avoid">%d. %s%s</div>' % (i + 1, t, lines(2)) for i, t in enumerate(QUESTIONS))
for name, body in (("LOGBOOK", "".join(b)), ("QUESTIONS", ques)):
    tmp = H + "/_%s.html" % name; open(tmp, "w").write(doc(body))
    foot = '<div style="font:8px Arial;width:100%;text-align:center"><span class="pageNumber"></span></div>'
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://%s');await p.pdf({path:'%s',preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:'<i></i>',footerTemplate:`%s`});await b.close()})()" % (tmp, H + "/%s.pdf" % name, foot)
    subprocess.run(["node", "-e", js], check=True); os.remove(tmp)
# ---------- checks ----------
txt = open(H + "/LOGBOOK.md").read() + open(H + "/QUESTIONS.md").read() + "".join(b)
bad = [w for w in ("\u2014", "\u2013", "fuck", "shit", "Harry", "@", "claude.ai", "the first to") if w in txt]
assert not bad, bad
assert 1 <= len(QUESTIONS) <= 10
print(COUNT)
