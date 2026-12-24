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
 ("Write the date each time, notes on the spot, raw data", "[secondary guide](%s/wp-content/uploads/2025/06/Secondary-guide.pdf)" % Y, "The filled forms, each behind its evening page"),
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
ASKED = {k: re.findall(r'"([^"]+)"', v) for k, v in re.findall(r"^    (\w+)=\((.+?)\),?\)?$", open(H + "/../../../scripts/after_a_test.py", encoding="utf-8").read().split("\nASK = dict(")[1].split("\nasks =")[0], re.M)}      # the same questions as the program asks
def evening(name, form, keys, calc):
    """one page for the evening: the numbers stand on the form, here only what no form asks"""
    q = [ASKED[k][0] for k in keys]
    return page(name + ": the evening", '<p>Date: ____________ &nbsp; The numbers and your guess stand on ' + form + '. Put that page behind this one. Here only what no form asks. One minute for each box, tonight: in January nobody remembers it.</p>' + calc
      + "".join(box(x, 5 if len(q) == 1 else 3) for x in q) + box("What did you think before, what do you think now?", 5 if len(q) == 1 else 3) + box("What do you change now, and why?", 4 if len(q) == 1 else 3) + box("What does this test not tell?", 2) + box("Who helped, and with what (no names)", 1)
      + '<div class="box grow"><b>Photo.</b> Ruler and a slip with date and try number in the picture. No faces, no names, no house number.</div>')
E = "&nbsp;"
def drill():
    g = lambda a: "10: %s 20: %s 40:" % (E * 6, E * 6)
    exp = [("Dug bed", "150 g", "0 to 3"), ("", "300 g", "2 to 3"), ("", "1 kg", "2 to 3"), ("", "150 g, lying flat, 20 degrees", "0 to 3"), ("Ordinary ground, not dug", "150 g", "0 to 3"), ("", "150 g, turned the WRONG way", "0"), ("", "1 kg", "2 to 3"), ("", "150 g, lying flat, 20 degrees", "0 to 3")]
    return evening("Test 1, drill by hand", "pages 4 and 6 of the thin folder", ["drill"], '<p class="sm"><b>Calculated before any test, by an AI tool: how many of 3 tries go in.</b> Two sums that disagree, the range covers both. In the dart each drill gets about 25 g of push at the start, about 50 g at best.</p>' + table(["", "150 g", "300 g", "1 kg", "150 g, flat, 20 degrees"], [["Dug bed"] + [x[2] for x in exp[:4]], ["Ordinary ground", exp[4][2], "not tried. Wrong way, 150 g: " + exp[5][2], exp[6][2], exp[7][2]]], "sm"))
def garden():
    pr = [("thick stick", "0.4 (0.2 to 1.0)", "2.1 (0.6 to 4.1)", "2.0 (0.7 to 3.8)", "6.1 (1.5 to 11)", "15 (3.5 to 29)"), ("long screw", "0.4 (0.2 to 1.0)", "2.1 (0.4 to 4.1)", "2.0 (0.5 to 3.8)", "6.1 (1.1 to 11)", "15 (2.5 to 29)")]
    return evening("Test 2, garden pulls", "page 8 of the thin folder. No kilos here before all 12 rounds are done", ["garden"], '<p class="sm"><b>Calculated before any test, by an AI tool.</b> Kg on the scale, best guess (likely range). Screw divided by stick: 1.0 (0.6 to 1.1) in every soil, so the thread should not help.</p>' + table(["", "dry sand", "damp sand", "dug bed", "settled soil", "firm lawn"], pr, "sm"))
def sand():
    pr = [("Cart, wheels locked: printed cart, wheels 1.4 cm wide", "4.3 (2.5 to 11.5)", "3.8 (2.5 to 6)"), ("The same, cart from the house, wheels 3 cm wide", "5.0 (2.5 to 11.5)", "3.8 (2.5 to 6)"), ("Cart, wheels free", "2.8 (1.3 to 5.5)", "2 (0.5 to 4)"), ("Cart, wheels turned, push added", "1.7 (0.7 to 4.2)", "first 4 cm only"), ("Scoop, between 60 and 120 cm", "5.5 (3 to 7)", "not measured")]
    return evening("Test 3, dry sand", "page 12 of the thin folder", ["sand1", "sand2"], '<p class="sm"><b>Calculated or judged before any test, by an AI tool.</b> Kg for a 5 kg cart with wheels about 10 cm high, best guess (likely range). The numbers for free wheels are only a judgement.</p>' + table(["", "Highest pull", "At the end of the way"], pr, "sm"))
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
