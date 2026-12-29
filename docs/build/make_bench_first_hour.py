"""BENCH_FIRST_HOUR.pdf (one side of A4) from BENCH_FIRST_HOUR.md, so the words are the same. python3 make_bench_first_hour.py"""
import html, pathlib, re, subprocess, tempfile
H = pathlib.Path(__file__).parent


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return re.sub(r"^\*(.+)\*$", r"<i>\1</i>", t)


def body():
    out, table = [], []
    for line in (H / "BENCH_FIRST_HOUR.md").read_text().split("\n") + [""]:
        if line.startswith("|"):
            if not line.startswith("|---"): table.append([inline(c.strip()) for c in line.strip("|").split("|")])
            continue
        if table:
            out.append("<table>" + "".join("<tr>" + "".join(f"<{t}>{c}</{t}>" for c in r) + "</tr>"
                                          for t, r in [("th", table[0])] + [("td", r) for r in table[1:]]) + "</table>"); table = []
        if line.startswith("# "): out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("## "): out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line: out.append(f"<p>{inline(line)}</p>")
    return out


def build():
    b = body()
    cut = [i for i, x in enumerate(b) if x.startswith("<h2>")][0]
    page = ("<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:0}body{margin:0;font:9.3pt/1.25 Helvetica,Arial,sans-serif}"
            ".page{width:210mm;height:297mm;padding:8mm 9mm;box-sizing:border-box}h1{font-size:14pt;margin:0 0 4px}"
            "h2{font-size:10.4pt;margin:5px 0 2px;border-top:1.5px solid #000;padding-top:2px;break-after:avoid}p{margin:2px 0}"
            ".cols{column-count:2;column-gap:6mm}table{border-collapse:collapse;width:100%;margin:2px 0;break-inside:avoid}"
            "td,th{border:0.5px solid #666;padding:1px 3px;text-align:left;vertical-align:top}th{background:#eee}"
            "code{font:8.2pt Menlo,'DejaVu Sans Mono',monospace;background:#f0f0f0}</style>"
            f"<div class=page>{''.join(b[:cut])}<div class=cols>{''.join(b[cut:])}</div></div>")
    with tempfile.TemporaryDirectory() as d:
        h = pathlib.Path(d) / "p.html"; h.write_text(page)
        j = pathlib.Path(d) / "p.js"
        j.write_text("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
                     "await p.setViewportSize({width:794,height:1123});await p.goto('file://'+process.argv[2]);"
                     "const r=await p.evaluate(()=>{const c=document.querySelector('.cols');return {free:Math.round((document.querySelector('.page').getBoundingClientRect().bottom-c.getBoundingClientRect().bottom)*25.4/96),wide:c.scrollWidth-c.clientWidth}});"
                     "console.log('free mm below:',r.free);if(r.free<5||r.wide>2)process.exit(3);"
                     "await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()")
        subprocess.run(["node", str(j), str(h), str(H / "BENCH_FIRST_HOUR.pdf")], check=True)


if __name__ == "__main__":
    build()
