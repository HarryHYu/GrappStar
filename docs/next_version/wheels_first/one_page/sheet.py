"""WHEELS_IN_SAND.html and .pdf, one A4 page.   python sheet.py   (needs node with Playwright). The numbers in the table come from sums.py"""
import subprocess
from sums import *
SIZES = ((60, 25), (80, 30), (100, 25), (100, 50), (150, 50), (200, 80)); KG = (.25, .5, 1, 2.5)
TESTED = {0.: (.5, 2.2), .05: (.49, 7.5)}                              # L of the measured wheels, see sums.txt
def cell(D, b, rib, kg):
    g = round5(careful(D, b, rib, kg*9.81)); L = kg/(b/100*(D/100)**2); near = D >= 100 and kg >= 1.5 and TESTED[rib][0] <= L <= TESTED[rib][1]; return f"<td style='background:{'#f6c4bd' if g < 5 else '#ffe9b0' if g < 10 else '#cfe8cf'}{';outline:1.6pt solid #111;outline-offset:-1.6pt;font-weight:bold' if near else ''}'>{g}°</td>"
rows = "".join(f"<tr><td class=l>{D/10:g} x {b/10:g} cm</td>"+"".join(cell(D, b, r, k) for r in (0., .05) for k in KG)+"</tr>" for D, b in SIZES)
TEXT = open(os.path.join(H, "one_page/text.html"), encoding="utf-8").read().replace("[[ROWS]]", rows).replace("[[KG]]", "".join(f"<th>{k:g} kg</th>" for k in KG)*2)
if __name__ == "__main__":
    o = os.path.join(H, "one_page/WHEELS_IN_SAND"); open(o+".html", "w", encoding="utf-8").write(TEXT)
    js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{o}.html');await p.pdf({{path:'{o}.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
    subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
