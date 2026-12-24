"""BLACK_PLASTIC.pdf, two A4 pages, from BLACK_PLASTIC.md.   python docs/next_version/faster_print/make_black_pdf.py   (needs markdown and playwright with chromium)"""
import os
import re
import markdown
from playwright.sync_api import sync_playwright

H = os.path.dirname(os.path.abspath(__file__))
CSS = ("body{font:8.8pt/1.28 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:15pt;margin:0 0 3pt}p{margin:3.5pt 0}ol{margin:3pt 0;padding-left:28pt}pre{margin:3pt 0}code{font-size:8.4pt}"
       "img{width:56%}ul{margin:2pt 0;padding-left:16pt}h2{font-size:11.5pt;margin:6pt 0 2pt}td,th{font-size:8.4pt;border:1px solid #888;padding:1.5pt 4pt;text-align:left}table{border-collapse:collapse;width:100%;margin:4pt 0}")
src = re.sub(r"(?m)^   (?=\S)", "    ", open(H + "/BLACK_PLASTIC.md", encoding="utf-8").read())      # three blanks in front of a point: four, so that it stays inside its number
t = markdown.markdown(src, extensions=["tables", "fenced_code"])
f = H + "/_t.html"
open(f, "w", encoding="utf-8").write(f"<meta charset=utf-8><title>Before the first black print</title><style>{CSS}</style>{t}")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None)
    q = b.new_page()
    q.goto("file://" + f)
    q.pdf(path=H + "/BLACK_PLASTIC.pdf", format="A4", margin=dict(top="10mm", bottom="9mm", left="15mm", right="15mm"))
    b.close()
os.remove(f)
