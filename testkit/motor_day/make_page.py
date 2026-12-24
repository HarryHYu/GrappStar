#!/usr/bin/env python3
"""MOTOR_DAY.pdf from MOTOR_DAY.md, one A4 page.   python3 make_page.py   (needs markdown and playwright with chromium)"""
import os
import re

import markdown
from playwright.sync_api import sync_playwright

H = os.path.dirname(os.path.abspath(__file__))
CSS = """@page{size:A4;margin:7mm 10mm}body{font:8.4pt/1.18 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}h1{font-size:15pt;margin:0 0 1mm}h2{font-size:10.5pt;margin:1.8mm 0 .6mm}p{margin:0 0 .9mm}
ul,ol{margin:0 0 .9mm;padding-left:4.5mm}li{margin:0 0 .3mm}pre{margin:0 0 1mm;padding:.9mm 1.5mm;border:.6pt solid #000;background:#f2f2f2}code{font:7.4pt/1.18 "Liberation Mono",monospace}pre code{font-size:6.6pt}img{height:33mm;display:block;margin:0 auto}
table{border-collapse:collapse;width:100%;margin:0 0 1mm}td,th{border:.6pt solid #000;padding:.4mm 1.2mm;text-align:left;vertical-align:top}a{color:#000}"""

if __name__ == "__main__":
    t = open(H + "/MOTOR_DAY.md", encoding="utf-8").read()
    assert not re.search("[\u2013\u2014]", t)
    f = H + "/_t.html"
    open(f, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>The photos of the wiper motor are here</title><style>{CSS}</style>'
                                         + markdown.markdown(t, extensions=["tables", "fenced_code", "sane_lists"]))
    with sync_playwright() as p:
        x = "/opt/pw-browsers/chromium"
        b = p.chromium.launch(executable_path=x if os.path.exists(x) else None)
        q = b.new_page()
        q.goto("file://" + f)
        q.wait_for_load_state("networkidle")
        q.pdf(path=H + "/MOTOR_DAY.pdf", prefer_css_page_size=True, print_background=True)
        b.close()
    os.remove(f)
