"""HOW_WE_WORKED.md to HOW_WE_WORKED.pdf, two pages.  python make_pdf.py  (needs markdown, node and playwright with chromium)"""
import markdown, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); f = H + "/_t.html"
css = ("@page{size:A4;margin:10mm 13mm 9mm}body{font:9.1pt/1.27 'Liberation Sans',Arial;margin:0;color:#111}h1{font-size:17pt;margin:0 0 3pt}h2{font-size:11.5pt;margin:7pt 0 2pt;break-after:avoid}p{margin:3pt 0}ul{margin:2pt 0;padding-left:13pt}li{margin:1pt 0}"
       "table{border-collapse:collapse;width:100%;margin:2pt 0 3pt}td,th{border:.5pt solid #888;padding:1.7pt 4pt;text-align:left;vertical-align:top;font-size:8.6pt;line-height:1.2}th{background:#eee}tr{break-inside:avoid}"
       "blockquote{margin:3pt 0;padding:2pt 7pt;border:1.4pt solid #111}.w{border:1pt dashed #111;padding:3pt 6pt 17mm;margin:4pt 0;break-inside:avoid}code{font-size:7.4pt}em{font-size:8pt}")
h = markdown.markdown(open(H + "/HOW_WE_WORKED.md", encoding="utf-8").read(), extensions=["tables"])
h = re.sub(r"<p>\[student writes: (.*?)\]</p>", r"<div class=w><b>THE STUDENTS WRITE THIS PART.</b> \1</div>", h, flags=re.S)
open(f, "w", encoding="utf-8").write(f"<!doctype html><html lang=en><meta charset=utf-8><title>How we worked with an AI</title><style>{css}</style>{h}")
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');await p.pdf({{path:'{H}/HOW_WE_WORKED.pdf',preferCSSPageSize:true}});await b.close()}})()"
subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f)
