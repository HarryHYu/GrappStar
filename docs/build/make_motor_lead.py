"""The motor lead: one picture, one drawing, one page. MOTOR_LEAD.pdf and electronics/motor_lead.png (picture with labels, for other sheets).

    python3 docs/build/make_motor_lead.py        # needs node with playwright, Liberation Sans, three.js from base/tools/web/vendor
"""
import base64
import pathlib
import subprocess
import tempfile

from make_electronics_bench import CSS, rows, svg, t

HERE = pathlib.Path(__file__).resolve().parent
THREE = HERE.parents[1] / "base" / "tools" / "web" / "vendor" / "three.min.js"
PNG = HERE / "electronics" / "motor_lead.png"
# number, words, the point it names (scene, mm), where the words stand (picture, of 1800 x 490)
LABELS = [("1", "battery", (-215, 24, -14), (120, 150)), ("2", "yellow plug = the switch", (-126, 12, -4), (430, 60)), ("3", "fuse, 10 A", (-79, 18, -18), (640, 150)),
          ("4", "red clip on red", (-30, 8, -13), (800, 60)), ("5", "converter, 8.0 volts", (20, 10, -8), (970, 150)), ("6", "red clip on OUT+", (62, 8, -12.6), (1200, 60)),
          ("7", "one clip on each tab", (143, 9, -8), (1340, 150)), ("8", "motor, taped down", (178, 20, -4), (1640, 60)), ("", "black clip on black", (-30, 8, 13), (800, 465)),
          ("", "black clip on OUT-", (62, 8, 12.6), (1200, 465)), ("", "nothing on the shaft", (225, 9, 2), (1640, 465))]


def node(js, *args):
    with tempfile.TemporaryDirectory() as d:
        j = pathlib.Path(d, "s.js")
        j.write_text("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});" + js + "await b.close()})()")
        subprocess.run(["node", str(j), *map(str, args)], check=True)


def picture():
    lab = [[f"{n}  {w}".strip(), list(p), list(q)] for n, w, p, q in LABELS]
    with tempfile.TemporaryDirectory() as d:
        h = pathlib.Path(d, "p.html")
        h.write_text(f"""<!DOCTYPE html><meta charset="utf-8"><style>body{{margin:0;background:#fff}}#o{{position:absolute;left:0;top:0;font:bold 25px 'Liberation Sans'}}canvas{{display:block}}</style><body><script src="file://{THREE}"></script><script>{(HERE / 'motor_lead_scene.js').read_text()}</script>
<svg id="o" width="1800" height="490"></svg><script>const L={lab!r},q=window.shoot(L.map(l=>l[1]));let h='';
L.forEach((l,i)=>{{const [x,y]=l[2],[a,b]=q[i],dn=b>y;h+=`<path d="M${{x}} ${{dn?y+10:y-28}}L${{a}} ${{b}}" stroke="#000" stroke-width="2.5"/><circle cx="${{a}}" cy="${{b}}" r="5"/>`}});
L.forEach(l=>{{const [x,y]=l[2],w=l[0].length*13.4+18;h+=`<rect x="${{x-w/2}}" y="${{y-28}}" width="${{w}}" height="38" fill="#fff" stroke="#000" stroke-width="2"/><text x="${{x}}" y="${{y}}" text-anchor="middle">${{l[0]}}</text>`}});
document.getElementById('o').innerHTML=h;</script></body>""")
        node("const p=await b.newPage({viewport:{width:1800,height:490}});p.on('pageerror',e=>{console.error(e);process.exit(4)});await p.goto('file://'+process.argv[2]);await p.waitForTimeout(800);await p.screenshot({path:process.argv[3]});", h, PNG)


def drawing():
    b = '<rect x="4" y="26" width="52" height="44" rx="3" fill="#ddd"/>' + t(30, 45, "battery", 9, bold=True) + t(30, 58, "3S, 11.1 V", 8)
    b += '<path d="M56 38h14M56 58h14M82 38h16M126 38h34M82 58h78" stroke-width="2.4"/>'
    for y in (38, 58):
        b += f'<circle cx="71" cy="{y}" r="2" fill="#000"/><circle cx="82" cy="{y}" r="2" fill="#000"/><path d="M71 {y}l10-8" stroke-width="2.4"/>'
    b += t(76, 80, "yellow plug", 8) + t(76, 89, "= the switch", 8) + '<rect x="98" y="30" width="28" height="16" fill="#fff"/><path d="M102 38h20"/>' + t(112, 26, "fuse 10 A", 8, bold=True)
    b += t(143, 33, "red", 8) + t(143, 68, "black", 8) + '<rect x="160" y="20" width="66" height="56" fill="#fff"/>' + t(193, 40, "converter", 9, bold=True) + t(193, 60, "8.0 V", 11, bold=True)
    b += t(164, 16, "IN+", 8) + t(164, 86, "IN-", 8) + t(214, 16, "OUT+", 8) + t(214, 86, "OUT-", 8)
    b += '<path d="M226 38h20M274 38h56M226 58h104" stroke-width="2.4"/><rect x="246" y="30" width="28" height="16" fill="#fff" stroke-dasharray="3 2"/>' + t(260, 41, "1 A", 8) + t(272, 12, "better, if you have", 8) + t(272, 21, "the small holder", 8)
    b += t(302, 33, "red clip", 8) + t(302, 68, "black clip", 8) + '<circle cx="346" cy="48" r="19" fill="#ddd"/>' + t(346, 52, "M", 13, bold=True) + t(346, 80, "either tab: swap the clips,", 8) + t(346, 89, "it turns the other way", 8)
    return svg(400, 94, b, "draw")


def page():
    img = base64.b64encode(PNG.read_bytes()).decode()
    return f"""<h1>The motor lead</h1>
<p class="big">Every small motor on the table gets its power this way, and no other way. <b>Never straight from a cell of the dart or from the rover's battery. Never without the fuse.</b> The only exception: one normal AA battery (1.5 V) for a moment, to turn a shaft a little. <b>Not before both competitions are handed in: no motor runs from a battery until then. The plastic dart never gets a battery cell inside.</b></p>
<img src="data:image/png;base64,{img}" style="width:100%;display:block">
{drawing()}
<h2>In this order</h2>
<p><b>Motor not clipped on.</b> Once a day: meter on OUT, plug in: 8.0 volts, no minus (evening C shows how). Turn the screw only then. Plug out. Clips on: battery side, converter side, motor last. No bare metal touches other bare metal: tape. Motor taped down, hands and hair away, glasses on, an adult in the room.
<b>A helper holds the yellow plug of the 10 A lead (read the fuse) and does nothing else.</b> "In!" and "Out!" are the only words.</p>
{rows(["", "Small motors: drill motor, the one with the sideways shaft", "The big wiper motor"],
      ["Battery wire", "the one with the <b>10 A</b> fuse", "the one with the <b>20 A</b> fuse"], ["Converter", "yes, 8.0 volts", "no, straight from the fused wire"],
      ["Joints", "clip leads", "<b>no clip leads, they get hot.</b> Twist 2 cm of bare wire together, tape round each joint by itself"],
      ["Standing still it takes", "about 0.35 A (half of what a pair took)", "over 10 A (a guess)"], ["It stands still", "<b>plug out within 2 seconds</b>", "<b>plug out within 2 seconds</b>, one minute of rest"])}
<h2>Which fuse, honestly</h2>
<p><b>The fuse does not protect the motor.</b> A small motor that stands still takes 0.35 A: neither the 10 A nor a 2 A fuse ever notices. The fuse is there for bare wires that touch. A 2 A fuse is not on our list. On the list is <b>one small holder with a 1 A fuse</b>, meant for the video receiver. If it lies in the drawer: into the red wire behind the converter, lent, later back. If not: the 10 A fuse alone is allowed for these short tests, with the helper at the plug.</p>
<p><b>Better than any fuse: the board of evening D.</b> The motor runs only while somebody holds a button, and stops by itself at 0.19 A. It does <b>not</b> protect against: wires touching before the board, a converter that is set too high (over 10.8 volts can kill the board), or a wrong battery. So the 10 A fuse stays in, always.</p>
<h2>What a short circuit looks like</h2>
{rows(["Where the two wires touch", "You see", "Do"],
      ["battery side, before the converter", "a loud, bright spark, a small burnt spot. Then everything is dead: the fuse has done its work", "Plug out. Find the place <b>first</b>. Then a new fuse of the same size, never a bigger one"],
      ["motor side, behind the converter", "often no spark at all. The motor stops, the meter falls to almost 0, the converter gets hot in seconds", "<b>Plug out at once.</b> Do not touch the converter for a minute. Meter 8.0 volts again before you go on"],
      ["between battery and fuse", "sparks that do not stop: <b>no fuse helps here.</b> So never open or cut this short piece", "plug out if you can do it safely"],
      ["the battery itself", "hot, swells, hisses, smells or smokes", "do not touch, everybody out, door closed, <b>000</b>"])}
<p><b>Battery cold? Plug out first, think then.</b> Nobody has tried this page yet. What a short looks like is what we expect, do not test it.</p>"""


def build():
    picture()
    css = CSS + ".draw{display:block;width:100%;height:33mm;font-family:'Liberation Sans'}"
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>The motor lead</title><style>{css}</style><body><section class="page" style="--f:9.2pt;--g:1.3mm;--p:12mm">{page()}<div class="foot"><span>The motor lead</span><span>docs/build/MOTOR_LEAD.pdf</span></div></section></body></html>'
    assert "\u2014" not in html and "\u2013" not in html
    with tempfile.TemporaryDirectory() as d:
        h = pathlib.Path(d, "s.html")
        h.write_text(html, encoding="utf-8")
        node("const p=await b.newPage();await p.goto('file://'+process.argv[2]);const r=await p.evaluate(()=>{const s=document.querySelector('.page');return Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)});console.log('free mm above the foot:',r);if(r<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});", h, HERE / "MOTOR_LEAD.pdf")


if __name__ == "__main__":
    build()
