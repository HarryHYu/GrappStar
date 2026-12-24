"""CART_PAPER_PROTOCOL.pdf from its .md, two A4 pages.   python protocol_page.py   (stops if it runs over)"""
import os, pathlib, markdown, pypdf
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); T = H + "/_protocol.html"
body = markdown.markdown(open(H + "/CART_PAPER_PROTOCOL.md", encoding="utf-8").read(), extensions=["tables", "sane_lists"])
css = """@page{size:A4;margin:11mm 14mm}body{font:%spt/1.24 'Liberation Sans',Arial;color:#000;margin:0}h1{font-size:15pt;margin:0 0 4pt}h2{font-size:11.5pt;margin:7pt 0 2pt}
p,ul,ol{margin:3pt 0}ul,ol{padding-left:15pt}img{width:62%%;display:block;margin:auto}blockquote{margin:3pt 0;padding-left:6pt;border-left:2pt solid #000}table{border-collapse:collapse;width:100%%;margin:3pt 0}td,th{border:.6pt solid #000;padding:1.5pt 5pt;text-align:left;vertical-align:top}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page()
    try:
        for size in (9.4, 9.1, 8.8, 8.5):
            open(T, "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><title>Cart paper, the plan</title><style>{css % size}</style>{body}"); g.goto(pathlib.Path(T).as_uri())
            g.pdf(path=H + "/CART_PAPER_PROTOCOL.pdf", prefer_css_page_size=True); n = len(pypdf.PdfReader(H + "/CART_PAPER_PROTOCOL.pdf").pages)
            if n == 2: break
    finally: b.close(); os.remove(T)
print("CART_PAPER_PROTOCOL.pdf", n, "pages, letters", size, "pt"); assert n == 2
