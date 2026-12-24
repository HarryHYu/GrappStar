"""PRESS_AFTER.pdf, half an A4 sheet, from PRESS_AFTER.md.   python press_pdf.py   (needs pandoc and Chromium)"""
import os, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); CH = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium")
b = subprocess.run(["pandoc", "-f", "gfm", "-t", "html", H + "/PRESS_AFTER.md"], capture_output=True, text=True, check=True).stdout
css = "@page{size:A4;margin:9mm 13mm}body{font:10.6pt/1.2 'Liberation Sans',Arial;margin:0}h1{font-size:16pt;margin:0 0 2px}p{margin:4px 0}table{border-collapse:collapse;width:100%;margin:5px 0}td,th{border:1px solid #000;padding:2px 5px;text-align:left}th{background:#eee}td{height:21px}"
with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f: f.write(f"<meta charset=utf-8><style>{css}</style>{b}")
subprocess.run([CH, "--headless", "--no-sandbox", "--no-pdf-header-footer", "--print-to-pdf=" + H + "/PRESS_AFTER.pdf", f.name], check=True, stderr=subprocess.DEVNULL, timeout=60); os.unlink(f.name)
