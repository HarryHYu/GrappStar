"""DEMO.md -> DEMO.pdf (A4).  python pdf.py   (needs pandoc and chromium; set CHROME if it is not on the path)"""
import os, pathlib, shutil, subprocess

HERE = pathlib.Path(__file__).resolve().parent
CSS = """@page{size:A4;margin:11mm 12mm} body{font:9.1pt/1.27 'Liberation Sans',Arial,sans-serif;margin:0;color:#111}
h1{font-size:17pt;margin:0 0 4pt} h3{font-size:11pt;margin:6pt 0 2pt;break-after:avoid} h2{font-size:12pt;margin:7pt 0 3pt;border-bottom:1px solid #999;break-after:avoid} p{margin:3pt 0} ol{margin:3pt 0;padding-left:16pt}
table{border-collapse:collapse;width:100%;margin:3pt 0;break-inside:avoid} td,th{border:1px solid #888;padding:1.5pt 4pt;text-align:left;vertical-align:top} th{background:#eee}
img{vertical-align:top;border:1px solid #ddd;box-sizing:border-box;break-inside:avoid} p:has(img){text-align:center;break-inside:avoid} blockquote{margin:4pt 0;padding:4pt 8pt;border-left:3px solid #c50;background:#fff5ee}
img[src$='setup.jpg'],img[src$='anchors.jpg'],img[src*="plough_d"],img[src*="plough_p"]{width:30%!important} p:has(img[src*='plate_'])>img{width:33%!important} table:has(th:nth-child(21)){font-size:8pt;table-layout:fixed} table:has(th:nth-child(21)) th:first-child{width:12%} table:has(th:nth-child(21)) td,table:has(th:nth-child(21)) th{padding:2.5pt 1pt;text-align:center} strong+br{display:none}"""
body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html", str(HERE / "DEMO.md")], capture_output=True, text=True, check=True).stdout
page = HERE / "_demo.html"; page.write_text(f"<!doctype html><meta charset=utf-8><title>Weekend demo</title><style>{CSS}</style>{body}", encoding="utf-8")
chrome = os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium"
subprocess.run([chrome, "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'DEMO.pdf'}", page.as_uri()], check=True, capture_output=True)
page.unlink()
