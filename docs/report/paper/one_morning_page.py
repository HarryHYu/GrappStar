"""ONE_MORNING.pdf from ONE_MORNING.md, the part above "behind the sheet", one A4, black on white.   python one_morning_page.py   (stops if it runs over one page)"""
import os, markdown, pypdf
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
body = markdown.markdown(open(H + "/ONE_MORNING.md", encoding="utf-8").read().split("<!-- behind the sheet -->")[0], extensions=["tables", "sane_lists"])
css = """@page{size:A4;margin:11mm 14mm}body{font:%spt/1.27 'Liberation Sans',Arial;color:#000;margin:0}h1{font-size:15pt;margin:0 0 3pt}h2{font-size:11pt;margin:6pt 0 2pt}
p,ul,ol{margin:2.5pt 0}ul,ol{padding-left:15pt}table{border-collapse:collapse;width:100%%;margin:3pt 0}td,th{border:.6pt solid #000;padding:1.5pt 4pt;text-align:left;vertical-align:top}td{height:15pt}a{color:#000}code{font:inherit;font-style:italic}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page()
    for size in (10.6, 10.3, 10, 9.6, 9.3, 9, 8.7, 8.4):
        g.set_content(f"<!doctype html><meta charset=utf-8><title>One morning</title><style>{css % size}</style>{body}")
        g.pdf(path=H + "/ONE_MORNING.pdf", prefer_css_page_size=True, print_background=True)
        if len(pypdf.PdfReader(H + "/ONE_MORNING.pdf").pages) == 1: print("one page, letters", size); break
    else: raise SystemExit("ONE_MORNING runs over one page")
