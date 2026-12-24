"""Three small electronics evenings that need no dart and no launcher: ELECTRONICS_BENCH.pdf (4 pages, black on white).

    python3 docs/build/make_electronics_bench.py        # needs Chromium: node with playwright, and Liberation Sans

What was built or run before this sheet was written stands in CHECKED below and on page 1. Change it only after a new check.
"""
import pathlib
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "ELECTRONICS_BENCH.pdf"


# ------------------------------------------------------------------------------------------------------------ drawings
def svg(w, h, body, css="pic"):
    return (f'<svg class="{css}" viewBox="0 0 {w} {h}" fill="none" stroke="#000" stroke-width="1.6" '
            f'stroke-linejoin="round" stroke-linecap="round">{body}</svg>')


def t(x, y, s, size=8, anchor="middle", bold=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="#000" stroke="none"'
            + (' font-weight="bold"' if bold else "") + f">{s}</text>")


JETSON = svg(100, 62, '<rect x="8" y="18" width="84" height="36" fill="#fff"/><rect x="16" y="8" width="42" height="24" fill="#ddd"/>'
             + "".join(f'<path d="M{20 + i * 5} 11v18"/>' for i in range(8))
             + '<rect x="64" y="42" width="9" height="12" fill="#bbb"/><rect x="76" y="42" width="9" height="12" fill="#bbb"/>'
             '<rect x="14" y="44" width="16" height="10" fill="#bbb"/><circle cx="78" cy="28" r="4"/>')
WEBCAM = svg(100, 62, '<rect x="24" y="8" width="52" height="28" rx="12" fill="#ddd"/><circle cx="50" cy="22" r="10" fill="#fff"/>'
             '<circle cx="50" cy="22" r="4" fill="#000"/><path d="M44 36v8h12v-8M34 50h32l-6-6H40z" fill="#fff"/><path d="M66 48q18 2 24 10"/>')
CLOTH = svg(100, 62, '<path d="M14 14h72v36H14z" fill="#fff"/>' + "".join(
    f'<path d="M{14 + i * 12} 14v36" stroke-width="{3 if i % 2 else 1}"/>' for i in range(1, 6)) + "".join(
    f'<path d="M14 {14 + i * 9}h72" stroke-width="{1 if i % 2 else 3}"/>' for i in range(1, 4)))
XIAO = svg(100, 62, '<rect x="26" y="10" width="42" height="44" rx="4" fill="#fff"/><rect x="38" y="4" width="18" height="13" rx="2" fill="#bbb"/>'
           '<rect x="34" y="24" width="26" height="24" fill="#ddd"/>'
           + "".join(f'<circle cx="{x}" cy="{16 + i * 6}" r="1.7" fill="#fff"/>' for x in (29.5, 64.5) for i in range(7))
           + '<path d="M62 50q14 12 16-6"/><rect x="74" y="14" width="10" height="30" fill="#fff"/>'
           + t(79, 11, "antenna", 7))
USBC = svg(100, 62, '<rect x="8" y="22" width="20" height="14" rx="2" fill="#bbb"/><rect x="28" y="19" width="12" height="20" fill="#fff"/>'
           '<path d="M40 29c14 0 8 22 22 22s4-22 10-22"/><rect x="72" y="22" width="8" height="14" fill="#fff"/><rect x="80" y="25" width="11" height="8" rx="4" fill="#bbb"/>')
LAPTOP = svg(100, 62, '<rect x="24" y="8" width="52" height="34" rx="3" fill="#fff"/><path d="M14 50h72l-8-8H22z" fill="#ddd"/>' + t(50, 28, "Arduino", 9))
PHONE = svg(100, 62, '<rect x="35" y="4" width="30" height="54" rx="4" fill="#fff"/><path d="M41 24q9-9 18 0M45 29q5-5 10 0"/><circle cx="50" cy="33" r="1.4" fill="#000"/>' + t(50, 45, "KEDGE", 7.5, bold=True))
PHONE_A = svg(100, 62, '<rect x="35" y="4" width="30" height="54" rx="4" fill="#fff"/><rect x="38" y="10" width="24" height="18" fill="#ddd"/><path d="M40 36h20M40 42h20M40 48h12"/>')
METER = svg(100, 62, '<rect x="16" y="5" width="34" height="52" rx="4" fill="#ddd"/><rect x="20" y="9" width="26" height="13" fill="#fff"/>' + t(33, 19, "8.00", 9)
            + '<circle cx="33" cy="37" r="9" fill="#fff"/><path d="M33 37l5-6"/><path d="M26 57q30 6 38-14V26M40 57q32 4 42-14V26"/><path d="M64 26V12M82 26V12" stroke-width="3"/>')
IRON = svg(100, 62, '<path d="M8 50l18-10" stroke-width="2.4"/><path d="M26 42l22-14 5 8-24 11z" fill="#ddd"/><path d="M48 27l30-18 7 11-31 17z" fill="#fff"/><path d="M83 14q10-4 9 14"/><circle cx="74" cy="46" r="10" fill="#fff"/><circle cx="74" cy="46" r="3.5"/>' + t(50, 57, "solder", 7))
MP = svg(100, 62, '<rect x="24" y="8" width="52" height="42" fill="#fff"/><rect x="42" y="12" width="17" height="17" fill="#ccc"/><rect x="40" y="34" width="9" height="9" fill="#444"/>'
         '<circle cx="62" cy="38" r="5"/><path d="M58.500 38h7"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="2.200"/>' for x in (28, 72) for y in (12, 46))
         + t(20, 15, "IN+", 7, "end") + t(20, 49, "IN-", 7, "end") + t(80, 15, "OUT+", 7, "start") + t(80, 49, "OUT-", 7, "start") + t(62, 58, "screw", 7))
BATT = svg(100, 62, '<rect x="8" y="16" width="56" height="30" rx="3" fill="#ddd"/>' + t(36, 29, "11.1 V", 9, bold=True) + t(36, 40, "3S", 8)
           + '<path d="M64 26h14M64 36h14" stroke-width="2.4"/><rect x="78" y="21" width="14" height="20" rx="2" fill="#fff"/>')
LEAD = svg(100, 62, '<rect x="6" y="18" width="16" height="24" rx="2" fill="#fff"/><path d="M22 24h12M58 24h26M22 36h62" stroke-width="2.6"/><rect x="34" y="16" width="24" height="15" rx="2" fill="#ddd"/>'
           + t(46, 27, "10 A", 8, bold=True) + t(88, 22, "red", 7) + t(86, 47, "black", 7))
HOLES = svg(100, 62, '<rect x="16" y="10" width="68" height="42" fill="#fff"/>' + "".join(
    f'<circle cx="{22 + i * 8}" cy="{17 + j * 7}" r="1.8"/>' for i in range(8) for j in range(5)))
MOTOR = svg(100, 62, '<rect x="8" y="20" width="38" height="22" rx="4" fill="#ddd"/><rect x="46" y="16" width="26" height="30" fill="#fff"/><path d="M59 16V5" stroke-width="4"/><path d="M8 26H3M8 36H3" stroke-width="3"/>' + t(76, 10, "shaft", 7) + t(12, 53, "two tabs", 7))
CLIPS = svg(100, 62, '<path d="M8 20l16-5v6h-5v3h5v6z" fill="#bbb"/><path d="M92 20l-16-5v6h5v3h-5v6z" fill="#bbb"/><path d="M24 22q26 26 52 0"/><path d="M8 44l16-5v6h-5v3h5v6z" fill="#fff"/><path d="M92 44l-16-5v6h5v3h-5v6z" fill="#fff"/><path d="M24 46q26 20 52 0"/>')

SETUP = svg(330, 104, '<path d="M6 90h210" stroke-width="3"/>'
            + "".join(f'<path d="M{8 + i * 10} 90v5"/>' for i in range(21)) + t(110, 103, "cloth with a pattern, flat on the table", 8)
            + '<rect x="22" y="42" width="44" height="46" fill="#fff"/>' + t(44, 68, "books", 8)
            + '<g transform="rotate(20 66 32)"><rect x="42" y="23" width="28" height="17" rx="6" fill="#ddd"/><path d="M70 27h5v9h-5"/></g>'
            '<path d="M76 34L128 88M76 34L214 74" stroke-dasharray="4 3"/>'
            '<path d="M226 36v54M222 36h8M222 90h8"/>' + t(234, 66, "20 cm", 9, "start")
            + '<path d="M92 14h40m-7-4l7 4-7 4" stroke-width="2"/>' + t(138, 17, "you push the books this way, slowly", 8, "start"), "wide")


def circuit():
    b = '<rect x="4" y="34" width="54" height="42" rx="3" fill="#ddd"/>' + t(31, 53, "battery", 9, bold=True) + t(31, 66, "3S, 11.1 V", 8)
    b += '<rect x="62" y="38" width="13" height="34" rx="2" fill="#fff"/>' + t(68, 88, "plug = switch", 8)
    b += '<path d="M58 44h4M58 66h4M75 44h13M114 44h26M75 66h65" stroke-width="2.4"/><rect x="88" y="36" width="26" height="16" fill="#fff"/>' + t(101, 47, "10 A", 8, bold=True) + t(101, 31, "fuse", 8)
    for y in (44, 66):
        b += f'<path d="M140 {y - 4}h14v8h-14z" fill="#bbb"/><path d="M154 {y}h26" stroke-width="2.4"/>'
    b += t(147, 34, "clips", 8) + t(167, 39, "A", 9, bold=True) + t(167, 79, "B", 9, bold=True)
    b += '<rect x="180" y="26" width="62" height="58" fill="#fff"/>' + t(211, 45, "converter", 9, bold=True) + t(211, 74, "8.0 V", 11, bold=True) + '<circle cx="211" cy="56" r="4.500"/><path d="M208 56h6"/>'
    b += t(184, 22, "IN+", 8) + t(184, 95, "IN-", 8) + t(238, 22, "OUT+", 8) + t(238, 95, "OUT-", 8)
    b += '<path d="M242 44h36M242 66h36" stroke-width="2.4"/>' + t(260, 39, "C", 9, bold=True) + t(260, 79, "D", 9, bold=True)
    b += '<rect x="278" y="26" width="54" height="58" fill="#fff"/>' + t(305, 22, "hole board", 8)
    for y in (44, 66):
        b += f'<circle cx="299" cy="{y}" r="4" fill="#fff"/><circle cx="311" cy="{y}" r="4" fill="#fff"/><path d="M278 {y}h33" stroke-width="2.4"/><path d="M299 {y}h12" stroke-width="6"/><path d="M311 {y}h45" stroke-width="2.4"/><path d="M356 {y - 4}h14v8h-14z" fill="#bbb"/><path d="M370 {y}h14"/>'
    b += t(344, 39, "E", 9, bold=True) + t(344, 79, "F", 9, bold=True) + t(363, 34, "clips", 8)
    b += '<rect x="384" y="36" width="40" height="38" rx="4" fill="#ddd"/>' + t(404, 58, "motor", 9, bold=True) + '<path d="M424 55h12" stroke-width="5"/>'
    return svg(440, 98, b, "wide")


# --------------------------------------------------------------------------------------------------------------- pieces
def fetch(*items):
    return '<div class="fetch">' + "".join(f'<div>{p}<b>{n}</b><span>{d}</span></div>' for p, n, d in items) + "</div>"


def rows(head, *r):
    return ("<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in x) + "</tr>" for x in r) + "</table>")


def c(s):
    return f"<code>{s}</code>"


CHECKED = rows(["Evening", "What was tried on another computer, without your parts", "What only you can find out"],
               ["A", "Every line of page 2 was typed on a fresh copy, with a made-up film in place of the webcam. 165 tests of the small programs passed with Python 3.10, as on the Jetson. "
                "The camera window with your webcam already ran on your Jetson on 11 December.", "the game with a real webcam"],
               ["B", "The dart program was built for this very board: no error, no warning. The same program ran on a PC as a board with no sensors: "
                "the WiFi answers on page 3 are copied from there, the cable answers are read from the program.", "the newest program on the real board (an older one ran on it on 12 December)"],
               ["C", "Nothing. Only read and compared with the wiring guide.", "all of it"])

P1 = f"""<h1>Three electronics evenings</h1>
<p class="big">No dart, no launcher. Start with A. You can stop after any of them.</p>
{rows(["", "Evening", "You need", "Solder", "Battery", "Time, guessed", "At the end"],
      ["<b>A</b>", "<b>The camera</b>, page 2", "Jetson, webcam", "no", "no", "1 hour", "the Jetson tells if the camera moves"],
      ["<b>B</b>", "<b>The small board</b>, page 3", "A, one small board, USB cable, phone, Mac", "no", "no", "1 to 2 hours", "Jetson and phone talk to the board"],
      ["<b>C</b>", "<b>The soldering</b>, page 4", "iron, one converter, one spare motor, meter", "yes", "yes, with fuse", "2 to 3 hours", "a motor turns through your joints"])}
<p><b>Afterwards: evening D</b>, the motor that stops by itself. Its page: <code>firmware/set_before/EVENING_D.pdf</code>.</p>
<h2>First, once: the newest files (Jetson on the home WiFi)</h2>
<p>{c("Lines like this")} go into the Terminal, on the Jetson's own monitor. One line, Enter, wait until the {c("$")} comes back. Line 2 can take long.</p>
<pre>cd ~/GrappStar
git pull
ls jetson_smart/start.py</pre>
<p><b>Good:</b> after line 2 a list of file names, or <i>Already up to date</i>. After line 3 <i>jetson_smart/start.py</i>.</p>
{rows(["You see", "Do this"],
      ["<b>Could not resolve host</b>", "No internet. Join the home WiFi, then line 2 again. No WiFi today: steps 1 and 2 of evening A work without it."],
      ["<b>certificate verification failed</b>", "The Jetson's clock is wrong. On the WiFi it sets itself in a few minutes. Then line 2 again."],
      ["<b>would be overwritten by merge</b>", f"A file was changed here. Type {c('git stash')}, then line 2 again."],
      ["<b>no tracking information</b>", c("git pull origin dart-v1")],
      ["<b>something else</b>, or it says No such file", "Photo of the screen, send it. Go on with evening A, steps 1 and 2."])}
<h2>Rules for all three</h2>
<ul>
<li><b>Hands off wires while there is power.</b> USB cable or battery out, then change something.</li>
<li><b>Never USB and battery on the same board.</b> In evening B there is no battery on the table. In evening C there is no computer board on the table.</li>
<li>Small boards lie on wood or paper, never on metal, tin foil or other boards.</li>
<li><b>Something smells, smokes, or gets too hot to touch within one minute:</b> pull the plug, wait, take a photo, stop for today.</li>
<li>Evening C: an adult is in the room. Safety glasses on. Window open.</li>
</ul>
<h2>Good to know before you type</h2>
<ul>
<li>Red words like BASE NOT CONNECTED are <b>right</b> in these evenings: the launcher is not there. <b>Press none of the mission buttons.</b></li>
<li>{c("Ctrl")} and {c("C")} together end a program.</li>
</ul>
<h2>What has been checked, and what has not</h2>
{CHECKED}
<h2>Your result</h2>
<table class="fill"><tr><th style="width:9%">Evening</th><th style="width:15%">Date</th><th style="width:20%">Worked: yes / no</th><th>What was different from the sheet</th></tr>
<tr><td><b>A</b></td><td></td><td></td><td></td></tr><tr><td><b>B</b></td><td></td><td></td><td></td></tr><tr><td><b>C</b></td><td></td><td></td><td></td></tr></table>
<p>Something else on the screen than on the sheet? Photo of the screen. That helps more than a second try.</p>"""

P2 = f"""<h1>A. The camera: only the Jetson and the webcam</h1>
{fetch((JETSON, "Jetson Orin Nano", "with plug, monitor, mouse, keyboard"), (WEBCAM, "RAZER", "the webcam, on its USB cable"),
       (CLOTH, "no name", "a cloth with a pattern, a few books"), (PHONE_A, "your phone", "on the home WiFi"))}
<h2>1. Does the Jetson see the camera? (10 minutes)</h2>
<p>Webcam into a USB socket of the Jetson. Then:</p>
<pre>cd ~/GrappStar/jetson
python3 setup/check_env.py
python3 -m grappstar cameras</pre>
<p><b>Good:</b> <i>No problems found</i>, and then at least one line that begins with {c("/dev/video")} and shows the camera's name. One webcam can give two lines. That is normal.
A line with {c("WARNING")} says itself what to type (that needs internet).</p>
<h2>2. The live picture (15 minutes)</h2>
<pre>python3 -m grappstar desk</pre>
<p><b>Good:</b> a window opens. At the top left your webcam's picture moves, with a number and "fps" above it. The lower picture says NO VIDEO. BASE and DART say NOT CONNECTED in red.
At the bottom stands an address for the phone. Type it into the phone's browser: the same picture there. Then close the window with the x in its corner.</p>
<h2>3. The game: does it really move? (30 minutes)</h2>
{SETUP}
<p>The program <b>pretends</b> that the rover's wheels turn. The camera then decides if the rover moves. Lens 20 cm above the cloth, looking a little down. The cloth fills at least the lower half of the picture. Light on.</p>
<pre>cd ~/GrappStar/jetson_smart
python3 -m smart_rover demo</pre>
{rows(["You do", "It should say", "Right, out of 10 tries"], ["nothing, for 3 seconds", "<b>STUCK</b>, red", ""], ["push the books slowly forward, about a hand's width each second", "<b>MOVING</b>, green", ""], ["stop pushing", "first <b>DIGGING IN</b>, orange, then <b>STUCK</b> after 2 to 4 s", ""],
      ["hold your hand over the lens", "<b>CANNOT TELL</b>, grey", ""])}
<p>The picture fills the screen. At first it says LOOK, blue. To end it: click into the picture, press {c("q")}. Want a film? Say in it: "The wheels are only pretended. The camera is real."</p>
<h2>4. Another day: when do you press? (no rover)</h2>
<p>Somebody else films ten patches in the garden, you have not seen them (all steps: {c("jetson_smart/PRESS_TEST.md")}). Put the film into your home folder. Watch it once and press the space bar when you would set a screw:
{c("python3 ~/GrappStar/jetson_smart/start.py watch --camera ~/film.mp4")} Tried only with made-up films.</p>
<h2>The three most likely faults</h2>
{rows(["You see", "Do this"],
      ["<b>no cameras found</b>, or NO CAMERA", "Plug out, count to 5, into another USB socket. Straight into the Jetson, not through a hub. Then try again."],
      ["<b>a black or torn picture</b>, or CAMERA BUSY", f"Close every other camera program, also the window of step 2. Still black in step 2:<br>{c('python3 -m grappstar desk --rover-fourcc YUYV --rover-size 640x480')}"],
      ["<b>NO VIDEO at the top</b>, or not your webcam's picture", f"Take the /dev/video number from step 1: {c('python3 -m grappstar desk --rover-cam /dev/video0')}<br>In the game: {c('python3 -m smart_rover demo --camera 0')} (or 1, 2)"])}
<p class="stop"><b>Stop when</b> the four rows of the game are filled in. Or when the same fault comes back three times: photo of the screen, enough for today.</p>"""

P3 = f"""<h1>B. The small board: one USB cable, nothing soldered</h1>
{fetch((XIAO, "XIAO ESP32S3", "thumbnail size. Take the one without wires on it"), (USBC, "no name", "USB-C cable that carries <b>data</b>, not only for charging"),
       (LAPTOP, "Arduino IDE 2", "on the Mac"), (PHONE, "your phone", "WiFi on"), (JETSON, "Jetson Orin Nano", "as in evening A"))}
<p><b>Before the cable:</b> click the small flat antenna onto the board's round gold socket. Press straight down, it clicks. The board lies on wood or paper. No battery on the table.</p>
<h2>1. Put the program on the board, from the Mac (30 to 60 minutes, only once)</h2>
<p>Do parts A and B of "First flash and first look" in {c("firmware/dart/README.md")}. Short: open {c("kedge_dart.ino")}, board <b>XIAO_ESP32S3</b>, the port that appears, arrow button.
<b>Good:</b> <i>Hard resetting via RTS pin</i>. Program package "esp32" 4.0.0 was used for the check on page 1. The guide names 3.3, that is fine too.</p>
<h2>2. Talk to it through the cable, from the Jetson (10 minutes)</h2>
<p>Cable from the Mac into the Jetson. Then the two lines. Click into the window and press the keys, without Enter:</p>
<pre>ls /dev/ttyACM*
python3 -m serial.tools.miniterm /dev/ttyACM0 115200</pre>
{rows(["Key", "It should answer"], [c("h"), "<i>KEDGE v4.8 (v37) ready.</i> and a list of keys (a higher number is fine)"], [c("z"), "<i>0 device(s). Expect 0x40 ...</i> Right: no sensor is connected"],
      [c("4"), "<i>refused: no foot on this dart</i>"], ["none", "<i>I2C bus stuck: recovered</i> every 3 seconds. <b>Right</b> for a bare board: it looks for its sensors"])}
<p>{c("Ctrl")} and {c("]")} together end it. Leave the cable in: it feeds the board.</p>
<h2>3. The phone (10 minutes)</h2>
<p>WiFi <b>KEDGE</b>, password {c("grappstar")}. "No internet" is normal, stay on it. Open {c("http://192.168.4.1")}. <b>Good:</b> a dark page with buttons, <i>IDLE</i>, and <i>INA219 MISSING, BNO085 MISSING</i>
(the two sensors, right tonight). Its heading says v4.6, also right. Hold <b>pods down</b> for a second and let go: the last line says <i>keys released, motors stopped</i>. Nothing turns: there is no motor.</p>
<h2>4. The Jetson by WiFi (20 minutes)</h2>
<p>One line at a time, and look at the answer before you type the next one:</p>
<pre>cd ~/GrappStar/jetson
bash setup/field.sh field
python3 -m grappstar dart status
python3 -m grappstar dart key 1 --hold 1
python3 -m grappstar dart auto
python3 -m grappstar desk
bash setup/field.sh home</pre>
<p><b>Good:</b> <i>status</i> prints a list with <i>"phase": "IDLE"</i>. The key says <i>done (stopped)</i>. <i>auto</i> is <b>refused: no current sensor</b>. That is the safety working.
In the window DART is no longer red, with the webcam's picture beside it. Close it. The last line brings the Jetson back to the home WiFi.</p>
<h2>The three most likely faults</h2>
{rows(["You see", "Do this"],
      ["<b>no port, no /dev/ttyACM</b>", "Another cable: many only charge. Still nothing: hold the tiny button <b>B</b>, tap <b>R</b>, let go of B, load the program again, tap R."],
      ["<b>no WiFi called KEDGE</b>", "Antenna clicked on? Cable out, count to 10, in again, wait 10 seconds. Keep the phone within 2 m."],
      ["<b>the Jetson cannot reach the board, or has no internet afterwards</b>", f"{c('bash setup/field.sh status')} shows which WiFi it is on. {c('field')} goes to the board, {c('home')} goes back."])}
<p class="stop"><b>Stop when</b> step 4 has worked, and pull the cable. The silver lid gets 50 to 60 °C after a while, that is normal. <b>Too hot to touch within one minute is not:</b> cable out, use the other board.</p>"""

P4 = f"""<h1>C. The soldering: a motor turns through your own joints</h1>
{fetch((IRON, "soldering iron", "350 °C, thin solder, stand, wet sponge or brass wool"), (HOLES, "no name", "a piece of hole board, 2 x 3 cm or more"), (MP, "MP1584", "voltage converter, 22 x 17 mm. Its name is tiny, on the black chip"),
       (LEAD, "10 A on the fuse", "lead with the yellow plug, 10 A fuse"), (BATT, "ZEEE, 3S, 11.1 V", "the flat battery"), (MOTOR, "often no name", "the <b>spare</b> small motor with the sideways shaft"),
       (METER, "V, ohm, beep", "the meter"), (CLIPS, "no name", "4 leads with clips on both ends"))}
<p>Also: red and black wire (22 AWG), wire stripper, small screwdriver, tape, safety glasses. <b>No computer board on the table.</b> <b>First read the battery card, also for charging: by day, an adult awake.</b> Rings, watch and bracelet off. Tape on every bare end you are not using now. The fuse stays in the wire.</p>
{circuit()}
<h2>1. Four joints for practice (30 minutes, battery in another room)</h2>
<p>Cut six wires, 10 cm: red A, C, E and black B, D, F. Bare 4 mm at each end. Into the hole board: C and E in two holes side by side, D and F in two other holes, at least 5 holes away. Solder each wire to its hole, then join C with E and D with F with a little more solder.
Iron on wire and ring, count 1, solder in, count 2, solder away, iron away. <b>Good:</b> shiny, like a small cone. Dull or like a ball: heat it again.</p>
<h2>2. Four joints on the converter (20 minutes)</h2>
<p>A on <b>IN+</b>, B on <b>IN-</b>, C on <b>OUT+</b>, D on <b>OUT-</b>. Read the printed names: on your board they can sit elsewhere. Under 3 seconds each. Pull gently.</p>
<h2>3. The meter (10 minutes). Battery out, only the last row needs it for a moment</h2>
{rows(["Meter", "Red and black tip on", "Good", "Not good: do not go on"],
      ["beep", "A and B, then E and F", "silent, or one short chirp", "a steady beep: solder touches where it should not"], ["beep", "C at the converter and E's free end, then D and F", "beep", "silent: joint not through, heat it again"],
      ["ohms", "the motor's two tabs, or its two old wires", "about 20 to 60", "0.0, or OL: another motor"], ["volts", "meter's red wire in the socket <b>V</b>, never 10 A. The lead's bare ends taped down 10 cm apart. Red tip on red, black on black, battery in, read, out", "11.1 to 12.6, <b>no minus sign</b>", "minus sign: the lead is turned round. Do not use it"])}
<h2>4. Set 8.0 volts (15 minutes)</h2>
<p>Battery out. Clips: lead red to A, lead black to B. Meter on volts, red on E, black on F, nothing else there. No bare metal touches other bare metal. <b>Battery in.</b> Turn the small screw slowly until the meter says <b>8.0</b>. Many turns, mostly to the left. <b>Battery out.</b> Write 8.0 V on tape and stick it on.</p>
<h2>5. The motor (10 minutes)</h2>
<p>Battery out. Tape the motor to the table, <b>nothing on its shaft</b>. Clip E to one tab (or old wire), F to the other. Battery in for <b>one second</b>, out. <b>Good:</b> the shaft turns slowly. Swap the two clips, again one second: it turns the other way.</p>
<p><b>You have a real bench supply?</b> No battery, no converter, no steps 2 and 4: 8.0 V, at most 0.5 A, off, clip to the free ends of C and D, on for one second.</p>
<h2>The three most likely faults</h2>
{rows(["You see", "Battery out, then"],
      ["<b>0 volts</b> at E and F", "meter to A and B, battery in, read, out. Nothing? A clip slipped, or the fuse is gone (find the short first). 11 to 12? A joint at the converter."],
      ["<b>a minus sign</b> at E and F", "red and black are swapped somewhere. Follow each wire with the finger, A to E, B to F."],
      ["<b>8.0 volts, but the motor stands still</b>", "are the clips on bare metal of the tabs? Ohms again (step 3). Still nothing: another spare motor."])}
<p class="stop"><b>Stop, pull the yellow plug,</b> when converter or motor smells, smokes or is too hot to touch, or when the meter will not go below 10 V at E and F. <b>The battery itself gets hot, swells, hisses, smells or smokes: do not touch it, do not carry it. Everybody out, door closed, 000.</b> Only warm: plug out, stop for today.
<b>Finished when</b> it has turned both ways. Then battery out, lead off, battery into its bag, away from bed and door. Tape on every bare end, iron off, wash your hands.</p>"""

CSS = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Liberation Sans';color:#000;background:#fff}
.page{width:210mm;height:297mm;padding:9mm 12mm 11mm;position:relative;page-break-after:always;overflow:hidden;font-size:var(--f);line-height:1.27}.page:last-child{page-break-after:auto}
h1{font-size:19pt;margin:0 0 2mm;line-height:1.1}h2{font-size:1.18em;margin:var(--g) 0 .7mm;border-top:.35mm solid #000;padding-top:.8mm}p{margin:.7mm 0}.big{font-size:1.15em}ul{margin:.5mm 0;padding-left:5mm}li{margin:.5mm 0}
table{border-collapse:collapse;width:100%;margin:1mm 0}td,th{border:.25mm solid #000;padding:.55mm 1.4mm;text-align:left;vertical-align:top}th{font-weight:bold}.fill td{height:5.5mm}
code{white-space:nowrap}pre,code{font-family:'Liberation Mono';font-size:.94em}pre{margin:.8mm 0;padding:.8mm 2mm;border-left:1mm solid #000;line-height:1.3}
.fetch{display:flex;justify-content:space-between;gap:1.5mm;margin:1mm 0}.fetch div{flex:1;text-align:center;font-size:.86em;line-height:1.15}.fetch>div>b,.fetch>div>span{display:block}.pic{width:100%;max-height:var(--p);font-family:'Liberation Sans'}
.wide{width:100%;height:33mm;font-family:'Liberation Sans'}.stop{border:.7mm solid #000;padding:1.2mm 2mm;margin-top:1.5mm}.foot{position:absolute;bottom:5mm;left:12mm;right:12mm;font-size:8pt;display:flex;justify-content:space-between}"""

LOOK = [("9.2pt", "1mm", "17mm"), ("9.1pt", "1mm", "11.5mm"), ("9.8pt", "2.2mm", "15mm"), ("9.1pt", "1mm", "11.5mm")]


def build():
    pages = "".join(f'<section class="page" style="--f:{f};--g:{g};--p:{p}">{b}'
                    f'<div class="foot"><span>Three electronics evenings</span><span>page {i} of 4</span></div></section>'
                    for i, (b, (f, g, p)) in enumerate(zip((P1, P2, P3, P4), LOOK), 1))
    page = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Three electronics evenings</title><style>{CSS}</style><body>{pages}</body></html>'
    assert "\u2014" not in page and "\u2013" not in page
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const over=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>{const f=s.querySelector('.foot').getBoundingClientRect().top;return Math.round((f-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)}));
console.log('free mm above the page foot:',over.join(', '));if(Math.min(...over)<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(page, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(OUT)], check=True)


if __name__ == "__main__":
    build()
