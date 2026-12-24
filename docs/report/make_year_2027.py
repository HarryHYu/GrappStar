"""YEAR_2027.pdf, 2 pages. Text here, sources in YEAR_2027_README.md. python3 make_year_2027.py (needs node with playwright)."""
import os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
def table(head, rows, w):
    return "<table><colgroup>%s</colgroup><tr>%s</tr>%s</table>" % ("".join('<col style="width:%s%%">' % x for x in w), "".join("<th>%s</th>" % h for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
PLACES = [
 ("<b>State Young Scientist Awards, NSW</b><br>YES, main goal", "Year 11 and 12 is a group of its own. Alone or up to 3", "2026: closed 31 August. 2027: not out", "No fee named. An adult hands it in", "Investigation or invention against a published table. Logbook, risks, help and AI named. Text in your own words"),
 ("<b>National science and engineering fair</b><br>YES, second use of the same work", "Year 9 to 12, under 20. The prize is a trip to the world fair in May: <b>ask by e-mail if a student who has left school may still go</b>", "2026: closed 11 November. 2027: not out", "No fee named. An adult signs", "Engineering: a design portfolio, video helps. Investigation: report and logbook. Expects a state prize or that level. Short list: video interview in December"),
 ("<b>Young Australians Science Journal</b><br>YES, after the exams", "In an Australian high school when the work was done", "No closing date found", "Free", "A question and a test. Repeats and negative results are welcome, a mere invention is not. AI must be named, the thinking must be yours"),
 ("<b>Scholarship with work placements, UNSW</b><br>YES, if engineering there is your wish", "ATAR 96 or more (90 for some groups)", "2026: 1 May to 30 September, interviews 25 November", "Pays you $21,600 a year", "Not only marks: experiences, and what you learned from them. This project is a very good answer"),
 ("<b>Engineering scholarship, UTS</b><br>MAYBE", "ATAR 95 or more", "Opens August 2027. 2026: closed 7 December", "Up to $50,000 in all", "Order of ATAR. A form about your own initiative helps"),
 ("<b>Open days</b><br>GO TO ONE", "Everybody", "2026: Sydney and UTS 29 August, UNSW 5 September. 2027: not out", "Not looked up", "Nothing. Bring one plastic screw and one question for the soil or robotics people"),
 ("<b>Australian Rover Challenge</b><br>WATCH, do not travel", "University teams. Visitors welcome", "18 to 21 March 2027, north of Adelaide", "Entry free, the trip is not", "Nothing to win for you. Ask teams afterwards, through an adult, how often they got stuck"),
]
NO = "<b>Looked at and left out:</b> TechFest Australia (registration closes 19 February, final 30 September to 3 October, ten days before the exams). Young ICT Explorers (year 11 to 12 allowed, but report and judging fell in July to September, and it is about computing). Robot soccer and rescue contests (their own tasks). ANSTO Think Science (years 3 to 10). Portfolio entry at UNSW (the listed degrees have no engineering). The student poster at an American conference on 13 March (summary due 31 January, 75 US dollars): only if your numbers are ready by then."
HOURS = [
 ("Term 1, 3 February to 9 April", "4 a week", "36", "Soil. One morning each weekend"),
 ("April holidays", "10 in all", "10", "Last pulls, all tables finished"),
 ("Term 2, 29 April to 2 July", "2 a week", "18", "Only writing. Nothing new is measured"),
 ("July holidays, 3 to 19 July", "8 in all", "8", "Last reading, hand over to the adult. Scholarship answers in draft"),
 ("<b>Term 3, 20 July to 24 September</b>", "<b>0</b>", "0", "Trial exams (your school sets the dates). School marks go in on 14 September"),
 ("<b>25 September to 5 November</b><br><b>(exams from 13 October)</b>", "<b>0</b>", "0", "Exams. 10 minutes for an adult to press a button"),
 ("6 November to 17 December", "6 a week", "36", "National fair, journal, interviews"),
]
WAYS = [
 ("A. The drill bites", "Question for the year: how often does it get in, and what does it hold beside a plough of the same mass?", [
  ("7 March", "One drill on its motor has had 10 tries in each of two soils, all filmed, all in the table."),
  ("18 April", "The black dart (no battery cell goes into the plastic one), laid down by hand, has been drilled in and pulled 10 times beside the plough, stopping at 4 kg."),
  ("18 July", "Report and logbook are written in your own words and lie with the adult who hands them in."),
  ("About 10 November", "Report and logbook from July, checked once more, are in the national fair. (Day guessed: in 2026 it was 11 November.)")]),
 ("B. The drill fails, the 10 cm screw holds", "Question: how deep does a small screw get with the push of a small rover, and does it hold more there than a plain stick, equally deep?", [
  ("7 March", "Ten screws have been turned in with 0.9 kg of push, all a 3 kg rover can give, and depth and pull of each stand in the table."),
  ("18 April", "The same ten in a second soil, next to ten plain sticks of the same size, order drawn from a cup."),
  ("18 July", "Report and logbook are written in your own words and lie with the adult who hands them in."),
  ("10 December", "The paper about screw and stick is with the journal, good or bad.")]),
 ("C. Neither holds: the data are the result", "Question: where do our sums and the soil disagree, and which guess was wrong?", [
  ("7 March", "The soil is measured with a rod at every place where something failed, and every failure is in one table."),
  ("18 April", "A second person has repeated 20 of the tries without knowing the prediction, and the two tables are compared."),
  ("18 July", "The report shows sum beside measurement for each piece and says which guess was wrong."),
  ("10 December", "The paper is with the journal, which says that it values negative results.")]),
]
way = lambda w: '<div class="way"><h3>%s</h3><p>%s</p><table>%s</table></div>' % (w[0], w[1], "".join("<tr><td class='d'><b>%s</b></td><td>%s</td></tr>" % x for x in w[2]))
HTML = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Year 2027</title><style>@page{{size:A4;margin:10mm 12mm}}
*{{box-sizing:border-box}}body{{font:8.9pt/1.28 'Liberation Sans',Arial;color:#000;margin:0;padding-right:.4mm}}h1{{font-size:17pt;margin:0 0 1.5mm}}h2{{font-size:11.5pt;margin:3.2mm 0 1.2mm}}h3{{font-size:10pt;margin:0 0 .8mm}}
p{{margin:0 0 1.3mm}}table{{border-collapse:collapse;width:100%;margin:0 0 1.6mm;table-layout:fixed}}td,th{{border:.25mm solid #000;padding:.6mm 1.1mm;text-align:left;vertical-align:top}}.t1{{font-size:8.2pt}}
.box{{border:.5mm solid #000;padding:1.5mm 2mm;margin:0 0 2mm}}.pb{{break-before:page}}.way{{margin-bottom:2.2mm}}.way td{{border-width:0 0 .2mm}}.way .d{{width:24mm}}.way table{{margin:0}}ul{{margin:0 0 1.3mm;padding-left:4.5mm}}li{{margin-bottom:.6mm}}</style><body>
<h1>February to December 2027: one honest plan</h1>
<p>For a student near Sydney in the last school year. State of 24 December 2026. Dates marked "2026" are last year's, the new ones are not out: open the page again before you trust them.</p>
<div class="box"><b>First step, in the first school week (from 3 February):</b> ask one adult, best the science teacher, three things. Will you hand this in for me? Is this question my own work? Which use of AI is allowed? Without that adult no fair takes the project.</div>
<div class="box"><b>Three things that decide the year</b><ul>
<li><b>Everything is finished on 18 July.</b> The state awards closed on 31 August last year, in the term of the trial exams. So you finish six weeks earlier.</li>
<li><b>Send in the soil test, not the machine.</b> The state awards only take work begun after 1 September 2026. The machine began before, and an AI tool drew most of it. The pulls in the garden are new, and they are yours.</li>
<li><b>Do the main pulls after 1 January.</b> The national fair judged only work from 1 January of its own year. If that stays so, pulls from December are only a trial.</li></ul></div>
<h2>1. Where it fits</h2><div class="t1">{table(["Place", "Who", "When", "Cost", "What they really look at"], PLACES, [21, 21, 19, 14, 25])}</div>
<p class="t1">{NO}</p>
<p class="t1"><b>One text does not fit all.</b> The world fair behind the national fair allows no AI in plan, summary, poster and list of sources. The state awards discourage AI texts. So write on an empty page from the first day and keep a list of what you asked an AI.</p>
<div class="pb"></div>
<h2 style="margin-top:0">2. The hours</h2>
<p>A week has 168. Sleep 63, school and way 38, study at home 22, food and home 21, sport, friends and rest 16. That leaves 8. Use half, because weeks go wrong. <b>All these are guesses: put your own numbers in.</b> School marks are half of the final mark in most subjects, so an assessment week always wins.</p>
{table(["When", "Hours for the project", "Sum", "For what"], HOURS, [33, 17, 8, 42])}
<p><b>About 108 hours in the year, 72 of them before term 3.</b> That is 18 mornings of four hours, not a second machine.</p>
<p><b>What must be cut in term 3 and 4:</b> all printing, wiring and programs. The launcher. The website and new films. Every new contest and every "quick" question to an AI. Only two things stay: half a day at an open day, and the scholarship form, which you wrote in July. <b>If a school mark falls in term 1 or 2, the project stops for two weeks. Not the sleep.</b></p>
<h2>3. Three ways, chosen by the tests of December and January</h2>
<p>Choose on 5 February and do not change after 7 March. The three ways share the July date. In every way the July report goes to the state awards.</p>
{"".join(map(way, WAYS))}
<p><b>Between two ways?</b> Take the lower one. A is only A if the drill got in at least 5 times out of 10 with 150 g of push in ordinary ground. B is only B if the screw passed the sheet of its first hour.</p>
<p><b>No springs in any way.</b> The answer of the police registry is open. None of the dates above needs a shot.</p>
<h2>4. One thing to stop</h2>
<div class="box"><b>Stop drawing new versions.</b> No new part is drawn until the last one has been in the ground. The newest dart drawing carries the number 38, and by the project's files nothing has ever been pulled out of real soil. One wet morning with a luggage scale now adds more than another version.</div>
</body></html>"""
assert "\u2014" not in HTML and "\u2013" not in HTML
tmp = H + "/_y.html"; open(tmp, "w").write(HTML)
subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://%s');await p.pdf({path:'%s',preferCSSPageSize:true});await b.close()})()" % (tmp, H + "/YEAR_2027.pdf")], check=True); os.remove(tmp)
