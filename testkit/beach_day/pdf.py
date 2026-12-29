"""BEACH_DAY.md -> BEACH_DAY.pdf, pages shaped for a phone.  python pdf.py   (needs pandoc and chromium; set CHROME if it is not on the path)"""
import os, pathlib, shutil, subprocess

HERE = pathlib.Path(__file__).resolve().parent
CSS = """@page{size:125mm 250mm;margin:6mm} body{font:9.6pt/1.25 'Liberation Sans',Arial,sans-serif;margin:0;color:#000}
h1{font-size:15pt;margin:0 0 4pt;line-height:1.15} h2{font-size:12pt;margin:5pt 0 2pt;border-bottom:2px solid #000;break-after:avoid} h3{font-size:11pt;margin:5pt 0 2pt;break-after:avoid}
p{margin:3pt 0} ol,ul{margin:3pt 0;padding-left:15pt} img{display:block;break-inside:avoid;margin:2pt 0} p:has(img){margin:0}
table{border-collapse:collapse;width:100%;table-layout:fixed;margin:3pt 0;break-inside:avoid} td,th{border:1px solid #000;padding:4pt 2pt} th:first-child{width:40%}"""
body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html", str(HERE / "BEACH_DAY.md")], capture_output=True, text=True, check=True).stdout
page = HERE / "_beach.html"; page.write_text(f"<!doctype html><meta charset=utf-8><title>Beach day</title><style>{CSS}</style>{body}", encoding="utf-8")
chrome = os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium"
subprocess.run([chrome, "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'BEACH_DAY.pdf'}", page.as_uri()], check=True, capture_output=True)
page.unlink()
