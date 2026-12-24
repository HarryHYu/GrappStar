"""ONE_HOUR.md -> ONE_HOUR.pdf, one A4 page to print. The sums behind it: ONE_HOUR_WHY.md.   python make_one_hour.py"""
import re, subprocess
from make_guide import HERE, pdf
CSS = """@page{size:A4;margin:9mm 12mm}body{font:SIZEpt/1.24 Arial,Helvetica,sans-serif;margin:0}h1{font-size:16pt;margin:0 0 3pt;border-bottom:1.2pt solid #000;padding-bottom:2pt}p{margin:3.6pt 0}
table{border-collapse:collapse;width:100%;margin:3pt 0}td,th{border:.6pt solid #333;padding:1.6pt 4pt;text-align:left;vertical-align:top}.t0 td:first-child{width:12mm;font-weight:700}.t1 td{height:7mm;vertical-align:middle;font-size:9pt}.t1{table-layout:fixed}.t1 th:nth-child(3n+1){width:10mm}.t1 th:nth-child(3n+2){width:20mm}.t2 td{width:50%}"""
def page(size=10.3):
    t = open(HERE + "/ONE_HOUR.md", encoding="utf-8").read(); h = subprocess.run(["pandoc", "-f", "markdown-tex_math_dollars", "-t", "html"], input=t, capture_output=True, text=True, check=True).stdout; h = re.sub(r"<colgroup>.*?</colgroup>", "", h, flags=re.S)
    for i in range(3): h = re.sub(r"<table(?! class=t)[^>]*>", f"<table class=t{i}>", h, count=1)
    return f"<!DOCTYPE html><meta charset=utf-8><title>One hour in the garden</title><style>{CSS.replace('SIZE', str(size))}</style>{h}"
if __name__ == "__main__": pdf(page(), HERE + "/ONE_HOUR.pdf")
