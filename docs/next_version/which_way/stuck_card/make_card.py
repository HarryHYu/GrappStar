"""STUCK_CARD.pdf: the same A5 card twice on one A4.   python make_card.py   (needs node with Playwright)
No new number: the kilos are read from docs/safety/SMALL_TESTS_CARD.md, a changed sentence there stops the program. The rest: see README.md"""
import os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); SAFE = re.sub(r"\s+", " ", open(H+"/../../../safety/SMALL_TESTS_CARD.md", encoding="utf-8").read().replace("**", ""))
def says(p): m = re.search(p, SAFE); assert m, "SMALL_TESTS_CARD does not say it any more: "+p; return m[1]
MOST, ADULT, SMALL = says(r"Sand, cart \| (\d+) kg"), says(r"An adult is there for pulls over (\d+) kg"), says(r"Sand, cart \| \d+ kg, 2 kg cart (\d+) kg")
BIG = says(r"In sand: 2 kg cart 6 kg, (\d+) kg cart 15 kg")
says(r"(Glasses on\. Nobody in line with a tight cord)"); says(r"(never the cord round a hand, never jerk)")
CARD = open(H+"/card.html", encoding="utf-8").read().replace("[[MOST]]", MOST).replace("[[ADULT]]", ADULT).replace("[[SMALL]]", SMALL).replace("[[BIG]]", BIG); assert "[[" not in CARD
CSS = """@page{size:A4 landscape;margin:0}*{box-sizing:border-box}body{margin:0;font:11.7pt/1.21 "Liberation Sans",Arial,sans-serif;color:#000}.p{width:297mm;height:209.5mm;display:flex}.c{width:50%;height:100%;padding:8mm 9mm 5mm;overflow:hidden}.c+.c{border-left:.4pt dashed #000}
h1{font-size:22pt;line-height:1;margin:0 0 2mm}h2{font-size:14.5pt;margin:2.4mm 0 .6mm;border-top:1.2pt solid #000;padding-top:1.6mm}h2 b{display:inline-block;background:#000;color:#fff;width:7mm;text-align:center;border-radius:1mm;margin-right:2mm}p{margin:0 0 .8mm}ul{margin:0;padding-left:4.5mm}li{margin:0 0 .5mm}.s{font-size:9pt;line-height:1.2;margin-top:2mm;border-top:1.2pt solid #000;padding-top:1.4mm}"""
if __name__ == "__main__":
    f = H+"/_c.html"; open(f, "w", encoding="utf-8").write(f"<!DOCTYPE html><meta charset=utf-8><title>Rover stuck</title><style>{CSS}</style><div class=p><div class=c>{CARD}</div><div class=c>{CARD}</div></div>")
    js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');const o=await p.evaluate(()=>[...document.querySelectorAll('.c')].map(e=>e.scrollHeight-e.clientHeight));console.log('too high by',o);await p.pdf({{path:'{H}/../STUCK_CARD.pdf',preferCSSPageSize:true,printBackground:true}});await b.close();if(o.some(x=>x>0))process.exit(1)}})()"
    r = subprocess.run(["node", "-e", js], env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f); sys.exit(r.returncode)
