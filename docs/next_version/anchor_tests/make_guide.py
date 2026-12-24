"""GUIDE.tpl.md + prediction.json + checks.json -> GARDEN_PULL_TEST.md, .pdf and PULL_FORM.pdf.  python make_guide.py"""
import json, os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); G = 9.81
from garden_analyse import EXTRAS, PIECES, SOILS
from garden_order import ORDER
CSS = """@page{size:A4;margin:10mm 13mm}body{font:9.2pt/1.27 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}h1{font-size:18pt;margin:0 0 3pt}h2{font-size:12.5pt;margin:8pt 0 2pt;break-after:avoid}
p{margin:3pt 0}ul,ol{margin:3pt 0;padding-left:15pt}li{margin:1.6pt 0}table{border-collapse:collapse;margin:4pt 0;font-size:8.6pt;line-height:1.25;width:100%}td,th{border:.5pt solid #888;padding:2pt 4pt;text-align:left;vertical-align:top}th{background:#eee}
img{display:block;margin:3pt auto;max-width:100%}tr{break-inside:avoid}.pb{break-before:page}"""
def kg(n): x = n / G; return f"{x:.1f}" if x < 10 else f"{x:.0f}"
def table():
    P = json.load(open(HERE + "/prediction.json"))["pieces"]; o = ["| Pull in kg | " + " | ".join(SOILS) + " |", "|---" * 6 + "|"]
    for n, k in {**PIECES, **EXTRAS}.items(): o.append(f"| **{n}** | " + " | ".join(f"**{kg(q['best'])}** ({kg(q['low'])} to {kg(q['high'])})" for q in (P[k][s] for s in SOILS.values())) + " |")
    return "\n".join(o)
def ratio_table():
    P = json.load(open(HERE + "/prediction.json"))["ratios"]; o = ["| In the same soil | " + " | ".join(SOILS) + " |", "|---" * 6 + "|"]
    for r in P: a, b = r.split("/"); N = {v: k for k, v in PIECES.items()}; o.append(f"| **{N[a]}** / {N[b]} | " + " | ".join(f"**{P[r][s]['best']:.1f}** ({P[r][s]['low']:.1f} to {P[r][s]['high']:.1f})" for s in SOILS.values()) + " |")
    return "\n".join(o)
def form():
    """page 1: the two mornings; page 2: all other pieces. Every line to write on is 7 mm high"""
    C = lambda *w: "<td>" + "".join(f"<p class=w>{x}</p>" for x in w) + "</td>"; end = "<span>out&nbsp;&nbsp; limit&nbsp;&nbsp; broke<br>stone&nbsp;&nbsp; slipped</span>"; H = lambda P: "".join(f"<th>{n}<br><small>stop {k} kg</small></th>" for n, k in P); row = lambda c: f"<tr><td class=r></td>{c}</tr>"
    main = (("thick stick", 15), ("long screw", 15), ("middle stick", 15), ("extra: stick in screw hole", 15)); more = (("long screw", 15), ("wide screw", 15), ("thin stick", 5), ("dart's drill", "5*"), ("plate", 15), ("flat plough", 15), ("folded plough", 15), ("tent peg", 6))
    top = lambda t: f"""<h1 style="font-size:14pt">{t}</h1><p class=l>Date ______________ Place ______________________ Day one / day two / later<br>Scale check: 2 litres of water shows ________ kg &nbsp;&nbsp; Soil (circle): dry sand / damp sand / dug bed / settled soil / firm lawn<br><b>At 8 cm: dry / moist / wet &nbsp; Water: none / rain ____ days ago / I watered ____ litres a square metre, ____ hours ago</b><br>Thumb test: __________________________ &nbsp; Jar: sand ______ mm of ______ mm &nbsp; Speed: 1 cm every ______ s<br><b>Soil from beside the patch:</b> closed jar, label ____________ &nbsp; Thin rod ____ mm, kg at 60 mm: ____ / ____ / ____ / ____ / ____ &nbsp; Litre: loose ______ g, cut out ______ g</p>"""
    a = C("<span>no.</span>", "<span>kg, first 5 cm</span>", end); b = C("<span>no.</span>", "<span>first 5 cm</span>", "<span>60 to 120 cm</span>", end.replace("&nbsp;&nbsp; broke<br>stone&nbsp;&nbsp; slipped", "<br>broke&nbsp; stone<br>slipped")); r = "<th class=r style='font-size:7pt'>round</th>"
    words = "<b>round</b> = write its number. <b>no.</b> = the number on the slip in the film, never the same twice. <b>first 5 cm</b> = highest kg while the scale moves its first 5 cm on the ruler, from where 0.0 ends. "; ends = "Circle one: <b>out</b> = it gave way. <b>limit</b> = still held at the stop number. <b>broke</b> = plastic or cord broke. <b>stone</b> = perhaps a stone or root. <b>slipped</b> = the cord slid off. Rain, a jerk, scale went off: write the word. After any of these, broke, stone or slipped do the whole round again, called 16, then 17, on day two 18, 19, with new slips, and keep both. Broke while going in: circle broke, no kilos, its slip is used up. <b>The kilos are filled in at home, after somebody has read the films.</b> "
    return f"""<!DOCTYPE html><meta charset=utf-8><title>Pull form</title><style>{CSS} table{{table-layout:fixed}}td{{font-size:7pt;line-height:1.1;padding:0 3pt}}.w{{height:7mm;margin:0;border-bottom:.3pt solid #ccc;box-sizing:border-box;padding-top:1pt}}.w:last-child{{border:0;height:9mm}}td span{{color:#000}}th{{font-size:8.4pt}}.r{{width:11mm}}.l{{line-height:1.5;font-size:9pt}}.k{{font-size:8.6pt}}</style>
{top("Pull form 1: the two mornings, one sheet each day")}<table><tr>{r}{H(main)}</tr>{"".join(row(a * 4).replace("<td class=r></td>", f"<td class=r style='text-align:center;font-size:8pt;line-height:1.5'><b>{k} / {k + 6}</b><br>{ORDER[k][0]}, {ORDER[k][1]}, {ORDER[k][2]}</td>" if k < 7 else "<td class=r></td>") for k in range(1, 9))}</table>
<p class=k><b>T, L, M</b> = pull in this order: thick, long, middle. The slips run on in the order of pulling. A round done again: an empty row, the same order. {words}{ends}Not pulled: cross the box out. <b>The answer comes after 12 rounds, not earlier. At least 8 of them whole.</b> Then the program works out the 97 % range of both ratios. If the answer is yes, no or between: finished. Under half way after round 12 = stop, answer: no clear difference in this ground. From half way on: 8 more rounds on another day, rounds 41 to 48, the same range once more from all 20. That is the last answer, also if it is still "not decided". The last column is only for the last two rounds of day two (11 and 12): thick stick in a screw hole (15 kg).</p><div class=pb></div>
{top("Pull form 2: all other pieces, one sheet for each day")}<table><tr>{r}{H(more)}</tr>{"".join(row(b * 8) for _ in range(6))}</table>
<p class=k>{words}<b>60 to 120 cm</b> = highest kg after 60 cm of dragging, 0 if it had come out by then. {ends}Not pulled: cross the box out. Steel tent peg (stop at 6 kg). * 5 kg only with the nail inside, 1.5 kg without.</p>"""
def pdf(html, out):
    with tempfile.TemporaryDirectory() as d:
        f = d + "/a.html"; open(f, "w").write(html); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + out, f], capture_output=True, check=True)
    print(os.path.basename(out), subprocess.run(["pdfinfo", out], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "pages")
if __name__ == "__main__":
    c = json.load(open(HERE + "/checks.json")); t = open(HERE + "/GUIDE.tpl.md").read()
    for a, b in dict(TABLE=table(), RATIOS=ratio_table(), HOURS=f"{c['slicer']['hours']:.1f}", GRAMS=f"{c['slicer']['grams']:.0f}", HSOLID=f"{c['bambu_studio']['hours']:.1f}", GSOLID=f"{c['bambu_studio']['grams']:.0f}", H2SOLID=f"{c['slicer_long_screws_solid']['hours']:.1f}", G2SOLID=f"{c['slicer_long_screws_solid']['grams']:.0f}", HOURS2=f"{c['slicer_long_screws']['hours']:.1f}", GRAMS2=f"{c['slicer_long_screws']['grams']:.0f}").items(): t = t.replace("{{" + a + "}}", b)
    open(HERE + "/GARDEN_PULL_TEST.md", "w").write(t)
    h = subprocess.run(["pandoc", "-f", "markdown-tex_math_dollars-citations-implicit_figures", "-t", "html"], input=t, capture_output=True, text=True, check=True).stdout.replace('src="img/', f'src="file://{HERE}/img/')
    import re; h = re.sub(r"<colgroup>.*?</colgroup>", "", h, flags=re.S)
    pdf(f"<!DOCTYPE html><meta charset=utf-8><title>Garden pull test</title><style>{CSS}</style>{h}", HERE + "/GARDEN_PULL_TEST.pdf"); pdf(form(), HERE + "/PULL_FORM.pdf")
