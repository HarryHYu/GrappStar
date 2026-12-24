"""RIB_RING.md to the one page RIB_RING.pdf.  python make_page.py  (needs markdown and Chromium)"""
import markdown, os, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); css = "@page{size:A4;margin:8mm 12mm}body{font:9.2pt/1.22 'Liberation Sans',Arial;margin:0}h1{font-size:15.5pt;margin:0 0 2pt}h2{font-size:12pt;margin:5pt 0 1pt}p{margin:2.6pt 0}ul,ol{margin:1.5pt 0;padding-left:15pt}li{margin:.8pt 0}table{border-collapse:collapse;width:100%;margin:3pt 0}td,th{border:.6pt solid #777;padding:2pt 5pt;text-align:left}img{max-width:100%;max-height:50mm;display:block;margin:2pt auto}code{font-family:'Liberation Mono',monospace;font-size:8.8pt}"
with tempfile.TemporaryDirectory() as d:
    b = markdown.markdown(open(H + "/RIB_RING.md", encoding="utf-8").read(), extensions=["tables", "sane_lists"]).replace('src="img/', f'src="file://{H}/img/')
    open(d + "/a.html", "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><title>Ribs for the wheels</title><style>{css}</style>{b}")
    subprocess.run([os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"), "--headless", "--no-sandbox", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={H}/RIB_RING.pdf", d + "/a.html"], check=True, capture_output=True)
assert "Pages:           1\n" in subprocess.run(["pdfinfo", H + "/RIB_RING.pdf"], capture_output=True, text=True).stdout, "runs over one page"
