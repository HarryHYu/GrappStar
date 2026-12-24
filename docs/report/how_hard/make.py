"""HOW_HARD_TO_PULL.md -> HOW_HARD_TO_PULL.pdf, one sheet, front and back.  python make.py  (needs markdown and node with Playwright)"""
import os, re, subprocess, markdown
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
h = markdown.markdown(open(R+"/HOW_HARD_TO_PULL.md", encoding="utf-8").read(), extensions=["tables", "sane_lists"]).replace("<hr />", '<div style="break-before:page"></div>')
h = re.sub(r'<a href="(?!http)[^"]*">(.*?)</a>', r"\1", h)
t = R+"/how_hard/_p.html"
open(t, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang=en><meta charset=utf-8><title>How hard to pull</title><base href="file://{R}/"><style>@page{{size:A4;margin:13mm}}body{{font:10.6pt/1.36 "Liberation Sans",Arial,sans-serif;color:#111;margin:0}}h1{{font-size:16pt;line-height:1.2;margin:0 0 6px}}p,ul,ol{{margin:6px 0}}li{{margin:2px 0}}img{{display:block;margin:6px auto;max-width:100%;max-height:133mm}}table{{border-collapse:collapse;margin:6px 0;width:100%}}td,th{{border:1px solid #999;padding:3px 7px;text-align:left}}</style>'+h)
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{t}');await p.pdf({{path:'{R}/HOW_HARD_TO_PULL.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(t)
