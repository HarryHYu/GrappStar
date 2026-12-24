"""TEACHER.pdf from TEACHER.md, one A4, black on white.   python teacher_page.py   (stops if it runs over one page)"""
import os, markdown, pypdf
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
body = markdown.markdown(open(H + "/TEACHER.md", encoding="utf-8").read(), extensions=["tables", "sane_lists"])
css = """@page{size:A4;margin:14mm 16mm}body{font:%spt/1.33 'Liberation Sans',Arial;color:#000;margin:0}h1{font-size:15pt;margin:0 0 4pt}h2{font-size:11.5pt;margin:8pt 0 2pt}
p,ul,ol{margin:3pt 0}ul,ol{padding-left:15pt}table{border-collapse:collapse;width:100%%;margin:4pt 0}td,th{border:.6pt solid #000;padding:2.5pt 5pt;text-align:left;vertical-align:top}a{color:#000}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page()
    for size in (10, 9.7, 9.4, 9.1):
        g.set_content(f"<!doctype html><meta charset=utf-8><title>For a teacher</title><style>{css % size}</style>{body}")
        g.pdf(path=H + "/TEACHER.pdf", prefer_css_page_size=True, print_background=True)
        n = len(pypdf.PdfReader(H + "/TEACHER.pdf").pages)
        if n == 1: break
    b.close()
print("TEACHER.pdf", n, "page(s), letters", size, "pt")
assert n == 1
