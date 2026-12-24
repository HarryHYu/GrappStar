"""One page: the Jetson on its monitor, from switched on to the webcam demo. JETSON_FIRST.pdf

    python3 docs/build/make_jetson_first.py        # needs Chromium: node with playwright, and Liberation Sans

Every message in the table is one that jetson_smart, scripts/get.sh or Ubuntu prints; test_jetson_first.py compares the ones of our own programs.
"""
import pathlib
import subprocess
import tempfile

from make_electronics_bench import CSS, SETUP, c, rows

OUT = pathlib.Path(__file__).resolve().parent / "JETSON_FIRST.pdf"
GET = "wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson"
GO = "python3 ~/GrappStar/jetson_smart/start.py"

PAGE = f"""<h1>The Jetson: the first ten minutes</h1>
<p>You need: Jetson with monitor, keyboard and mouse, the webcam. No battery, no launcher, no dart. Ten minutes is a guess: the first time can take longer.</p>
<h2>1. Open the Terminal, join the WiFi</h2>
<p>Hold {c("Ctrl")} and {c("Alt")}, tap {c("T")}. A window opens, its line ends with {c("$")}. Everything in a grey font goes in there: <b>one line, Enter, wait until the {c("$")} is back.</b>
WiFi: click the top right corner of the screen, choose your home WiFi.</p>
<h2>2. Get the programs (about 10 MB)</h2>
<pre style="font-size:7.9pt">{GET}</pre>
<p>All in one line. {c("-O-")} is the letter O between two dashes. {c("|")} is a straight line, on most keyboards above Enter, with Shift. {c("~")} (later) is a wave, top left, with Shift.
<b>Good: DONE.</b> It broke? The arrow key up brings the line back, Enter: it goes on where it stopped. It names a folder GrappStar_old? That is your old copy. Leave it, delete nothing.</p>
<h2>3. Webcam in, then ask the Jetson</h2>
<p>Webcam straight into the Jetson, no hub. Then:</p>
<pre>{GO} check</pre>
<p><b>Good:</b> the last line says <b>READY</b>. A line with <b>NO</b> says what to type. Do that, then this line again.</p>
<h2>4. The demo</h2>
{SETUP}
<p>Cloth with a pattern, books, webcam on top: lens <b>20 cm</b> up, looking forward and a little down. The cloth fills the lower half of the picture. Light on. (40 cm is for the real rover, not for the table.)</p>
<pre>{GO} demo</pre>
<p>The picture fills the monitor. Camera still: <b>STUCK</b>, red. That is right: the program pretends that wheels turn. Push the books slowly forward: <b>MOVING</b>, green. <b>To end it: click into the picture, press {c("q")}.</b> The Terminal is behind it.</p>
<h2>If it says something else</h2>
{rows(["You see", "Do this"],
      ["<b>unable to resolve host</b>", "No internet. WiFi, step 1. Then the same line again."],
      ["<b>cannot verify</b> ... <b>certificate</b>", "The clock is wrong. Wait a few minutes on the WiFi, then again."],
      ["<b>STOP</b> ... <b>Type: mv</b> ...", "An old copy, or own work in it. Type the line it names, then step 2 again. Nothing is lost."],
      ["<b>the power was off</b> in the middle", "Switch on, Terminal, the line of step 2 again: it repairs what is half written. Your files stay. Then step 3."],
      ["STOP: <b>the disk is full</b>", "Move old films to a USB stick, then the same line again."],
      ["<b>NO OpenCV</b>, install.sh", f"Type the line it names. Internet on. It takes minutes. Do not switch off. Then {c('sudo reboot')}: the Jetson restarts. Open the Terminal, step 3 again."],
      ["<b>[sudo] password</b>", "The password you log in with. <b>You see nothing while you type,</b> that is normal. Enter."],
      ["<b>Could not get lock</b>", "Ubuntu is updating itself. Wait 10 minutes, the same line again. Do not switch off."],
      ["<b>numpy is too new</b>", "Type the line it names. It takes away only the copy that is too new. Then step 3 again."],
      ["<b>does not let you use the camera</b>", f"{c('sudo adduser $USER video')}, exactly like this. Then {c('sudo reboot')}, step 3 again."],
      ["<b>I see no camera</b>, or <b>none gives a picture</b>", "Close other camera programs. Webcam out, count to 5, into another USB socket. Step 3 again. One webcam can have two numbers, 0 and 1."],
      ["<b>CAMERA BUSY</b>", "Close the program it names."],
      ["the picture of another camera", f"Put {c('--camera 1')} behind demo (or 0, 2). It looks for the right number by itself, also video1."],
      ["always <b>CANNOT TELL</b>", "The line below says why. Lamp on, lens clean, more cloth, not a plain one."],
      ["a thin blue line flickers", "We do not know why. Monitor cable in at both ends, or another cable. You can read everything? Go on."],
      ["a hot day, or <b>the chip is hot</b>", "Step 3 shows its degrees. Up to 85 is fine, at 104 it switches off (the maker's numbers). Fan free, out of the sun."],
      ["<b>something else</b>, or the same three times", "Photo of the screen for whoever helps you. Enough for today."])}
<p class="stop"><b>Finished:</b> STUCK and MOVING have both come. Next: evening A of the electronics evenings, step 3, the same demo with a table to fill in. Tried with a film on another computer, not on your Jetson.</p>"""


def build():
    page = (f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>The Jetson: the first ten minutes</title><style>{CSS}.wide{{height:24mm!important}}td{{padding:.4mm 1.4mm}}</style>'
            f'<body><section class="page" style="--f:8.9pt;--g:1.2mm;--p:12mm">{PAGE}<div class="foot"><span>The Jetson: the first ten minutes</span><span>docs/build/make_jetson_first.py</span></div></section></body></html>')
    assert "\u2014" not in page and "\u2013" not in page
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const o=await p.evaluate(()=>{const s=document.querySelector('.page'),k=[...s.children].filter(e=>e.className!='foot');return [Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...k.map(e=>e.getBoundingClientRect().bottom)))*25.4/96),Math.max(...[...s.querySelectorAll('pre')].map(e=>e.scrollWidth-e.clientWidth))]});
console.log('free mm above the foot:',o[0],' line too wide by px:',o[1]);if(o[0]<0||o[1]>0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(page, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(OUT)], check=True)


if __name__ == "__main__":
    build()
