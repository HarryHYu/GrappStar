#!/usr/bin/env python3
"""THE THIN FOLDER: 12 pages until 15 January, made from pages.py and the numbers of the long sheets -> THIN_FOLDER.pdf.   python docs/build/thin/make.py
It stops when a long sheet no longer says a number or a rule. test_thin.py also says so when the PDF is older than its sheets."""
import html
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path.insert(0, H)
OUT = H + "/THIN_FOLDER.pdf"; ONE = H + "/ONLY_DIAMOND.pdf"; SIZES = (14, 13.6, 13.2, 12.8, 12.5, 12.1, 12, 11.9, 11.7, 11.5, 11.3, 10.9, 10.6, 10.3, 10.0, 9.8)          # the largest letters that fit
CSS = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:12px/1.27 Arial,"Liberation Sans",sans-serif;color:#000}.page{width:210mm;height:297mm;padding:9mm 11mm 8mm;overflow:hidden;break-after:page;position:relative}
h1{font-size:1.55em;line-height:1.12;margin:0 0 1.6mm;padding:0 0 1.2mm;border-bottom:1.6pt solid #000}h2{font-size:1.16em;margin:1.8mm 0 .8mm}p{margin:0 0 1.2mm}ol{margin:0 0 1.2mm;padding-left:5.5mm}li{margin:0 0 .5mm}img{max-width:100%;display:block}.r{float:right;margin:0 0 1mm 4mm;max-width:46%}
table{border-collapse:collapse;width:100%;margin:0 0 1.5mm;clear:both}td,th{border:.8pt solid #000;padding:.7mm 1.3mm;text-align:left;vertical-align:top}th{font-weight:bold}.two td{width:50%}.two{table-layout:fixed}.stop td:last-child{width:30%}.door th:first-child{width:17mm}.door td{width:30%}
.form td,.form th{padding:.6mm 1mm;font-size:.9em}.form th:first-child{width:27%}.big td{padding-top:1.4mm}.g{background:#eee}i{display:inline-block;min-width:9mm;border-bottom:.8pt solid #000;height:1.1em;vertical-align:baseline}i.l{min-width:34mm}i.n{min-width:14mm}.w8 th:first-child{width:11%}s{display:inline-block;width:.95em;height:.95em;border:1pt solid #000;vertical-align:-.12em;text-decoration:none}
.gf th:first-child{width:9%}.gf i,.rd i{min-width:8.5mm}.gf td,.rd td{white-space:nowrap}.rd td:first-child,.rd th:first-child{width:25%}.push td,.push th{text-align:center}.push .g{background:#ccc}.w{border:1.6pt solid #000;padding:1.2mm 2mm}.days td:first-child{white-space:nowrap;width:1%}.days td:nth-child(2){width:50%}.days td:nth-child(3),.days th:nth-child(3){white-space:nowrap;width:1%}.days td:nth-child(4){width:25%}.chk p{margin:0 0 .4mm;padding-left:5mm;text-indent:-5mm}.b{font-weight:bold}.f{border:.8pt solid #000;padding:1mm 2mm}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1mm 3mm;margin-bottom:1.2mm;font-size:.88em;line-height:1.15}.grid img{height:19mm;margin:0 auto}.foot{position:absolute;left:11mm;right:11mm;bottom:3.5mm;font-size:8.5px;display:flex;justify-content:space-between}"""
OUTDOORS = ("Safe", "Drill", "Garden", "Sand morning", "Second sand")          # read at arm's length in the sun: never under 12 points
_text = {}


def plain(t): return " ".join(t.replace("**", "").replace("`", "`").replace("\u201c", '"').replace("\u201d", '"').split())


def text(f):
    """a long sheet as one line of words"""
    if f not in _text:
        p = os.path.join(R, f)
        _text[f] = plain(subprocess.check_output(["pdftotext", p, "-"], text=True) if f.endswith(".pdf") else open(p, encoding="utf-8").read())
    return _text[f]


def values():
    """key -> number, read from the long sheets"""
    from pages import VALUES
    out, bad = {}, []
    for k, (f, rx) in VALUES.items():
        m = re.search(rx.replace(r"\*\*", ""), text(f))
        if m: out[k] = next(g for g in m.groups() if g is not None).rstrip(".")
        else: bad.append(f"{k}: {f} does not say it any more (looked for: {rx})")
    return out, bad


def fill(t, v): return re.sub(r"~([^~]+)~", r"\1", re.sub(r"\[\[(\w+)\]\]", lambda m: v[m[1]], t))


def words(t): return plain(html.unescape(re.sub(r"\s+([.,:;?!)])", r"\1", re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:b|u|s)>", "", t)))))


def typed(t):
    """digits that somebody typed into a page: neither read from a sheet nor marked as free"""
    t = re.sub(r"<[^>]+>", " ", re.sub(r"~[^~]+~", " ", re.sub(r"\[\[\w+\]\]", " ", t))); return re.findall(r"\S*\d\S*", t)


def wrong(v=None):
    """everything that does not fit the long sheets, in plain words"""
    from pages import ONLY, PAGES, RULES
    ALL = PAGES + ONLY
    v, bad = (v, []) if v else values()
    if bad: return bad
    for i, p in enumerate(ALL, 1):
        t = p["title"].replace("page 4", "") + p["body"]; bad += [f"page {i}: the number {x} is typed by hand: read it with [[key]] or mark it ~{x}~" for x in typed(t)] + [f"page {i}: a long dash"] * ("\u2014" in t)
        bad += [f"page {i}: [[{k}]] is not in VALUES" for k in re.findall(r"\[\[(\w+)\]\]", t) if k not in v]
    here = [words(fill(p["title"] + " " + p["body"], v)) for p in ALL] if not bad else []
    for n, a, f, b in RULES if here else []:
        if plain(a).lower() not in here[n - 1].lower(): bad.append(f"page {n} does not say: {a}")
        if plain(b).lower() not in text(f).lower(): bad.append(f"{f} does not say any more: {b}   (page {n}: {a})")
    used = set(re.findall(r"\[\[(\w+)\]\]", " ".join(p["body"] for p in ALL))); bad += [f"VALUES: {k} is used on no page" for k in v if k not in used]
    return bad


def page_html(i, p, v):
    from pages import PAGES
    b = re.sub(r"src='(?!file)", f"src='file://{R}/", fill(p["body"], v)); return f"<section class=page id=p{i}><h1>{fill(p['title'], v)}</h1>{b}<div class=foot><span>Want to know more: {html.escape(p['more'])}. Calculated or guessed, nothing tested yet.</span><b>{f'{i} of {len(PAGES)}' if i <= len(PAGES) else 'only Diamond'}</b></div></section>"


def main():
    from pages import ONLY, PAGES
    v, bad = values(); bad = bad or wrong(v)
    if bad: sys.exit("STOP\n" + "\n".join(bad))
    build(PAGES, OUT, 1, v); build(ONLY, ONE, len(PAGES) + 1, v); assert len(PAGES) <= 12 and len(ONLY) <= 2


def build(PAGES, out, first, v):
    from playwright.sync_api import sync_playwright
    h = f"<!DOCTYPE html><html lang=en><meta charset=utf-8><title>The thin folder</title><style>{CSS}</style>" + "".join(page_html(i, p, v) for i, p in enumerate(PAGES, first)); tmp = H + "/.thin.html"; open(tmp, "w", encoding="utf-8").write(h)
    with sync_playwright() as pw:
        exe = "/opt/pw-browsers/chromium"; b = pw.chromium.launch(**({"executable_path": exe} if os.path.exists(exe) else {})); q = b.new_page(viewport=dict(width=794, height=1123)); q.goto("file://" + tmp); q.wait_for_load_state("networkidle")
        got = q.evaluate("""sizes => [...document.querySelectorAll('.page')].map(p => { for (const z of sizes) { p.style.fontSize = z * 4 / 3 + 'px'; const f = p.querySelector('.foot').getBoundingClientRect().top, low = Math.max(...[...p.children].filter(e => !e.matches('.foot')).map(e => e.getBoundingClientRect().bottom)); if (low <= f - 2 && p.scrollWidth <= p.clientWidth) return z } return 0 })""", list(SIZES))
        broken = q.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src)"); q.pdf(path=out, prefer_css_page_size=True, print_background=True); b.close()
    os.remove(tmp); assert not broken, broken; print("letters", got); small = [(p["title"], z) for p, z in zip(PAGES, got) if z < 12 and p["title"].startswith(OUTDOORS)]; assert not small, ("under 12 points on a page for outdoors", small); assert all(got), ("too long, pages", [i for i, z in enumerate(got, 1) if not z])
    sys.path.insert(0, H + "/.."); from make_student_set import no_time; no_time(out)
    from pypdf import PdfReader
    n = len(PdfReader(out).pages); assert n == len(PAGES), n; print(os.path.basename(out), n, "pages,", sum(len(words(fill(p["body"], v)).split()) for p in PAGES), "words")


if __name__ == "__main__": main()
