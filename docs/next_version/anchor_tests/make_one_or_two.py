"""ONE_OR_TWO.md -> ONE_OR_TWO.pdf, the upper half of one A4 sheet, for behind the garden form.   python make_one_or_two.py"""
import os, re, subprocess
from make_guide import HERE, pdf
CSS = """@page{size:A4;margin:9mm 12mm}body{font:8.1pt/1.22 Arial,Helvetica,sans-serif;margin:0}h2{font-size:12.5pt;margin:0 0 3pt}p,ul{margin:2.5pt 0}ul{padding-left:12pt}li{margin:1pt 0}
table{border-collapse:collapse;width:100%;table-layout:fixed;margin:3pt 0}td,th{border:.5pt solid #555;padding:0 3pt;height:6mm;font-size:7.4pt;text-align:left}th:nth-child(1),td:nth-child(1){width:9mm}th:nth-child(2),td:nth-child(2){width:18mm}th:nth-child(4),td:nth-child(4),th:nth-child(6),td:nth-child(6){width:41mm}"""
if __name__ == "__main__":
    t = open(HERE + "/ONE_OR_TWO.md", encoding="utf-8").read(); h = subprocess.run(["pandoc", "-f", "markdown-tex_math_dollars", "-t", "html"], input=t, capture_output=True, text=True, check=True).stdout
    pdf(f"<!DOCTYPE html><meta charset=utf-8><title>One stick against two</title><style>{CSS}</style>" + re.sub(r"<colgroup>.*?</colgroup>", "", h, flags=re.S), HERE + "/ONE_OR_TWO.pdf")
