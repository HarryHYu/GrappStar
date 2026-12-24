"""One A4 page from HTML, with the look of the electronics evenings. Stops when the text is longer than the page or a line is too wide."""
import pathlib
import subprocess
import tempfile

from make_electronics_bench import CSS

JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const o=await p.evaluate(()=>{const s=document.querySelector('.page'),k=[...s.children].filter(e=>e.className!='foot');return [Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...k.map(e=>e.getBoundingClientRect().bottom)))*25.4/96),Math.max(0,...[...s.querySelectorAll('pre,table')].map(e=>e.scrollWidth-e.clientWidth))]});
console.log('free mm above the foot:',o[0],' too wide by px:',o[1]);if(o[0]<0||o[1]>1)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""


def build(out, title, page, maker, font="9.4pt", gap="1.4mm", css=""):
    html = (f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{title}</title><style>{CSS}{css}</style><body><section class="page" style="--f:{font};--g:{gap};--p:12mm">'
            f'{page}<div class="foot"><span>{title}</span><span>{maker}</span></div></section></body></html>')
    assert "\u2014" not in html and "\u2013" not in html
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(JS)
        subprocess.run(["node", str(j), str(h), str(out)], check=True)
