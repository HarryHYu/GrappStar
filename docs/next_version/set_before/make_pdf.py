"""TEST_SHEET.md to TEST_SHEET.pdf, page 1 part 1, page 2 part 2 with the form.  python make_pdf.py  (needs markdown and playwright with chromium)"""
import markdown, os, subprocess, shutil
H = os.path.dirname(os.path.abspath(__file__)); f = H+"/_t.html"
css = "body{font:10.2pt/1.3 'Liberation Sans',Arial;margin:0}h1{font-size:14.5pt;margin:0 0 2pt}p{margin:2.2pt 0}ul,ol{margin:1.5pt 0;padding-left:14pt}li{margin:.6pt 0}table{border-collapse:collapse;width:99.6%;margin:2.5pt 0;font-size:9.6pt}td,th{border:.6pt solid #000;padding:2pt 4pt;text-align:left}th{background:#eee}img{display:block;height:112mm;margin:0 auto}.pb{break-before:page}td{height:6.2mm}table:first-of-type td:first-child{width:9%}"
open(f, "w").write(f"<meta charset=utf-8><style>{css}</style>"+markdown.markdown(open(H+"/TEST_SHEET.md").read(), extensions=["tables"]))
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');await p.pdf({{path:'{H}/TEST_SHEET.pdf',format:'A4',margin:{{top:'9mm',bottom:'8mm',left:'12mm',right:'12mm'}}}});await b.close()}})()"
subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f)
