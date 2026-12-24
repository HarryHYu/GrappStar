"""DRILL_ENDS_TEST.md (with {{places}}) -> DRILL_ENDS_TEST.pdf"""
import json, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/.."); from sheet import CSS
c = json.load(open(H + "/checks.json")); cell = "<td><small>o:<br>10:<br>20:<br>40:</small></td>"
form = "<table class=f><tr><th>Ground</th><th>End</th>" + "".join(f"<th>Round {i}</th>" for i in range(1, 6)) + "</tr>" + "".join("<tr>" + (f"<td rowspan=4><b>{g}</b></td>" if i == 0 else "") + f"<td><b>{e}</b></td>{cell * 5}</tr>" for g in ("Ordinary<br>ground,<br>not dug", "Bed,<br>just dug") for i, e in enumerate(("TODAY", "THIN", "LIPS", "WIRE"))) + "</table>"
t = open(H + "/DRILL_ENDS_TEST.tpl.md").read()
for k, v in dict(H1=f"{c['slicer_knob']['hours']:.1f}", G1=f"{c['slicer_knob']['grams']:.0f}", H2=f"{c['slicer_hub']['hours']:.1f}", G2=f"{c['slicer_hub']['grams']:.0f}").items(): t = t.replace("{{" + k + "}}", v)
E = json.load(open(H + "/../turning/ends.json")); t = t.replace("{{EXPECT}}", "\n".join(f"| {e} | " + " | ".join("%d / %d" % (E[f"{e}|{g}|first"][i], E[f"{e}|{g}|second"][i]) for g in ("settled loam", "dug bed") for i in range(3)) + " |" for e in ("TODAY", "THIN", "LIPS", "WIRE")))
open(H + "/DRILL_ENDS_TEST.md", "w").write(t.replace("{{FORM}}", form)); h = subprocess.run(["pandoc", "-f", "markdown-implicit_figures", "-t", "html"], input=t, capture_output=True, text=True, check=True).stdout.replace("<p>{{FORM}}</p>", form).replace('src="', f'src="file://{H}/'); assert "{{" not in h
css = CSS + "body{font-size:9.6pt}table{font-size:9pt}td{white-space:normal;height:auto;padding:2pt 5pt}img{width:54%}.pb{break-before:page}.f td{padding:3pt 5pt}.f small{font-size:8.5pt;line-height:1.62}.f td:nth-last-child(-n+5){width:15.5%}"
with tempfile.TemporaryDirectory() as d:
    open(d + "/a.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><title>Drill ends</title><style>{css}</style>{re.sub(r'<colgroup>.*?</colgroup>', '', h, flags=re.S)}")
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/DRILL_ENDS_TEST.pdf", d + "/a.html"], capture_output=True, check=True)
print(subprocess.run(["pdfinfo", H + "/DRILL_ENDS_TEST.pdf"], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "pages")
