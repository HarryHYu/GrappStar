"""DIG_IN.pdf, one A4 page, from DIG_IN.md.   python jetson_smart/tools/make_dig_pdf.py   (needs markdown and playwright with chromium)"""
import os
import markdown
from playwright.sync_api import sync_playwright

H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CSS = ("body{font:9.6pt/1.27 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:15pt;margin:0 0 3pt}p{margin:3.5pt 0}ol{margin:3pt 0;padding-left:28pt}pre{margin:3pt 0}code{font-size:9.2pt}"
       "img{width:56%}td,th{font-size:9.4pt;border:1px solid #888;padding:1.5pt 4pt;text-align:left}table{border-collapse:collapse;width:100%;margin:4pt 0}")
t = markdown.markdown(open(H + "/DIG_IN.md", encoding="utf-8").read(), extensions=["tables", "fenced_code", "sane_lists"])
f = H + "/_t.html"
open(f, "w", encoding="utf-8").write(f"<meta charset=utf-8><title>How fast does a wheel dig in?</title><style>{CSS}</style>{t}")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None)
    q = b.new_page()
    q.goto("file://" + f)
    q.pdf(path=H + "/DIG_IN.pdf", format="A4", margin=dict(top="10mm", bottom="9mm", left="15mm", right="15mm"))
    b.close()
os.remove(f)
