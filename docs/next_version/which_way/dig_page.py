"""DOES_IT_DIG_IN.pdf from the .md, one A4: answer and test.   python dig_page.py"""
import os, re, markdown; from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); T = open(H+"/DOES_IT_DIG_IN.md", encoding="utf-8").read(); cut = lambda a, b: T[T.index(a):T.index(b)]; links = lambda s: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
M = links(f"""# Does the small scoop bite? 15 minutes, before the big print

**Nothing of ours was tested.** 24 December 2026. All reasons and sources: DOES_IT_DIG_IN.md

- **Probably it digs in, in dry sand, if the front edge is about 0.3 mm thin.** With a thick edge, or in damp sand: maybe not.
- Others threw a plough of 250 g: it went under in 20 of 20 pulls. Our scoops are half as heavy for their blade. Nobody has measured so light a blade.

![](dig_in.png)

"""+cut("**The small scoop,** in the tray", "**What a small one tells")+"""**Why the small one helps:** from 30 cm it lands like the big one from 1 m. A yes counts more than a no, because its edge is blunter for its size. **Never drop the big one.** It cannot show damp sand, stones or a dry crust outside.""")
h = "<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:11mm 14mm}body{font:9.4pt/1.32 'Liberation Sans',Arial;color:#111}h1{font-size:15.5pt;margin:0 0 3pt}p,ul,ol{margin:4pt 0}ul,ol{padding-left:14pt}img{width:118mm;display:block;margin:2pt auto}table{border-collapse:collapse;width:100%;margin:4pt 0}td,th{border:.6pt solid #888;padding:2.6pt 4pt;text-align:left;vertical-align:top}th{background:#eee}</style>"+markdown.markdown(M, extensions=["tables", "sane_lists"])
open(H+"/_i.html", "w", encoding="utf-8").write(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page(); g.goto("file://"+H+"/_i.html"); g.pdf(path=H+"/DOES_IT_DIG_IN.pdf", prefer_css_page_size=True, print_background=True); b.close()
os.remove(H+"/_i.html"); import pymupdf; d = pymupdf.open(H+"/DOES_IT_DIG_IN.pdf"); print(len(d), "page(s)"); s = "/tmp/claude-0/s/769611336018/scratchpad"; os.path.isdir(s) and d[0].get_pixmap(dpi=100).save(s+"/di.png")
