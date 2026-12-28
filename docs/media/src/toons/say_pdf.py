"""The speaking script as a plain A4 PDF with what is on the screen, and the text for YouTube.   python say_pdf.py OUT_FOLDER   (needs node with playwright)"""
import html, os, subprocess, sys
import say as S, timeline as TL
SCREEN = {"sp2b_made": "Clean room, launch, landing", "sp1b_wake": "Mars, seen through Spirit's eye", "sp3b_happy": "Driving around, sunset", "sp4b_stuck": "Wheels dig in", "sp5b_alone": "34 cm, its eye closes", "sp7b_still": "Spirit from above, today",
          "pi1b_stuck": "Pirate blows at his sail", "pi2_throw": "He throws the anchor", "pi3_pull": "He pulls himself along", "ca1_cart": "The cart", "mo1b_noair": "He grabs his helmet", "mo2_throw": "Moon: he throws the anchor", "mo3c_yank": "It slides, he yanks, both fly off",
          "mo4c_orbit": "The anchor goes round the Moon", "mo4_empty": "Empty Moon", "bu0c_rise": "The empty body comes out of the dark", "bu1c_dart": "The dart, part by part, on the beat", "bu2c_launcher": "The launcher, part by part, on the beat", "bu3c_drop": "The launcher lands", "bu4_title": "GRAPPSTAR in steel, then the words", "tr1_dive": "From the Moon down to the field", "ea1b_stuck": "Rover digs itself in", "ea2b_scan": "It scans the ground",
          "ea3b_shot": "Springs stretch, shot", "ea4b_flight": "Flight, dart camera, rope pulses", "ea5b_flip": "Tumbles on its back, wobbles, gets up", "ea6_drill": "Drilling, seen from the side", "ea7b_pull": "Rope pulls the rover out", "ea8_up": "Drills turn back", "ea9b_home": "Dart comes home",
          "ma1b_mars": "Mars, the Martian", "mo5b_far": "Moon, up to 32 m", "mo6b_whack": "WHACK, he swears at it", "en1_size": "Ruler, then Spirit and the pirate", "en5_uses": "Crater, hill, helping a friend", "en6_wall": "Last brick, then the anchor comes back", "en3b_card": "Credits"}
CHAPTERS = [("in1_wipe", "The rover that got stuck"), ("pi1b_stuck", "How sailors do it"), ("mo1b_noair", "Trying it on the Moon"), ("bu0c_rise", "Inside the dart and the launcher"), ("ea1b_stuck", "One mission, step by step"), ("ma1b_mars", "Mars"), ("mo5b_far", "The Moon"), ("en1_size", "How small it is, and what else it could do")]
CREDITS = ["NASA/JPL/Cornell", "NASA/KSC", "NASA/JPL-Caltech/Cornell University", "NASA/JPL-Caltech", "NASA/JPL/Texas A&M/Cornell"]


def mmss(t): return "%d:%02d" % (t // 60, t % 60)


def pdf(out):
    rows = "".join("<tr><td class=t>%s</td><td>%s</td><td class=s>%s</td></tr>" % (S.clock(TL.start(k) + a), html.escape(s), html.escape(SCREEN[k])) for k, a, d, s in S.SAY)
    page = """<meta charset=utf-8><style>body{font:11.5pt/1.3 'Liberation Sans',Arial;color:#000;margin:0}h1{font-size:17pt;margin:0 0 4pt}p,li{margin:2pt 0}ul{margin:2pt 0 8pt;padding-left:14pt}table{border-collapse:collapse;width:100%%}
td,th{border-bottom:.6pt solid #000;padding:3.6pt 5pt;text-align:left;vertical-align:top}th{font-weight:bold}.t{white-space:nowrap;width:44pt}.s{width:125pt;font-size:9.5pt}tr{break-inside:avoid}</style>
<h1>What you could say in the film</h1><p>A draft that fits the pictures. Change every line into your own words.</p>
<ul><li>Read each line once, wait two seconds, read the next. The times need not fit, they are set afterwards.</li><li>A phone close to your mouth in a room with a bed or curtains is good enough.</li><li>Where no line stands, the pictures and the sounds do the job.</li></ul>
<table><tr><th>Time<th>You say<th>On the screen</tr>%s</table>""" % rows
    t = os.path.join(out, "_say.html"); f = os.path.join(out, "Speaking script.pdf"); open(t, "w").write(page)
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://%s');await p.pdf({path:'%s',format:'A4',margin:{top:'13mm',bottom:'12mm',left:'14mm',right:'14mm'}});await b.close()})()" % (t, f)
    subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(t); print(f)


def youtube(out):
    L = ["TITLE (pick one)", "", "NASA's rover got stuck forever. So we designed an anchor that throws itself.", "What a pirate can teach a Mars rover", "GrappStar: an anchor that throws itself", "", "", "DESCRIPTION", "",
         "Spirit was built for three months on Mars. Five years later it was still going. Then it got stuck in soft sand, and nobody could go and pull it out. Sailors with no wind have known a trick for ages: throw your anchor, pull yourself along. GrappStar is meant to do that for a rover: shoot a small dart on a rope, let it drill itself into the ground, then pull on the rope while the wheels do most of the work.", "",
         "This is a computer animation of our real design, a small prototype. The numbers are calculated: about 5 m on Earth, up to 14 m on Mars and up to 32 m on the Moon, with a longer rope that doesn't slow it down.", ""]
    L += [mmss(TL.start(k)) + " " + t for k, t in CHAPTERS]
    L += ["", "Photos of Spirit and Mars: courtesy NASA (" + ", ".join(CREDITS) + "). Some photos were edited. NASA has nothing to do with this project.", "The dive to Earth: Moon and Earth by NASA (LRO, Blue Marble). Sentinel-2 cloudless, https://s2maps.eu, by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016 and 2017), CC BY 4.0. Aerial pictures: © State of New South Wales (Spatial Services, a business unit of the Department of Customer Service NSW), CC BY. All put together and changed in colour.", "", "", "SETTINGS", "", "Audience: not made for kids. Category: Science & Technology.", "Altered or synthetic content: read YouTube's question when you upload. The film is clearly animated and says so on the picture."]
    f = os.path.join(out, "YouTube text.txt"); open(f, "w").write("\n".join(L) + "\n"); print(f)


if __name__ == "__main__": out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); pdf(out); youtube(out)
