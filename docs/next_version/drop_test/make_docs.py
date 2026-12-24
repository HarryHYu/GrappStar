"""DROP_TEST.md, DROP_TEST.pdf (2 pages), FORM.pdf (2 pages, rows of 7 mm), LANDING.pdf. Numbers from hammer.json and checks.json."""
import json, os, subprocess, markdown
H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(H + "/hammer.json"))["test"]; q = json.load(open(H + "/checks.json"))["slicer"]; hrs = q["time"].split("m")[0].replace("h", " h") + " min"
N = [("8 mm", "spike 8 mm"), ("10 mm", "spike 10 mm"), ("14 mm", "spike 14 mm"), ("10 mm, barbs", "spike 10 mm, small barbs"), ("blade", "blade 26 x 4.4 mm")]; G = ["dug bed, 0.4 MPa", "settled soil, 1.0 MPa", "under grass, 1.7 MPa", "damp sand"]
c = lambda g, n, k, u: (lambda v: "**%.0f** (%.0f to %.0f)" % (v[1] * u, v[0] * u, v[2] * u) if round(v[0] * u) != round(v[2] * u) else "**%.0f**" % (v[1] * u))(T[g][n][k])
def tab(k, u): return "| | Dug bed | Settled soil | Under grass | Damp sand |\n|---|---|---|---|---|\n" + "\n".join(f"| {a} | " + " | ".join(c(g, n, k, u) for g in G) + " |" for a, n in N)
import hardness as hd
HARD = " | ".join("%.1f (%.1f to %.1f)" % (hd.hardness(m), hd.hardness(m, .75, rate=.2, side=.05), hd.hardness(m, .95, rate=.05, side=.01)) for m in range(30, 81, 10))
MD = f"""# Drop test: does the landing drive a spike in, and does it hold?

**One adult and one student, one afternoon.** A thrown dart lands with 6.6 J. A fall from 2.65 m gives the same speed. So the landing can be tested without any launcher. Everything below is calculated, nothing was tried.

## Safety first

- **The point can go through a foot or a skull.** Nobody inside 3 m when the body hangs. The adult holds the cord, the student calls "clear", only then let go.
- **Never drop it by hand, never throw it, never without the two strings.** Never walk or reach under it. Before you work at the frame, let the body down to the ground.
- **No climbing.** Throw a rope over the branch from the ground and pull the top bar up. No good branch? Take 1.5 m and more coins (table below).
- Glasses and closed shoes for both. Cork or a tennis ball on the point when you carry it. No small children, no pets. The cable plans are there and an adult shows the spot.
- Break a spike: collect the pieces. Pull with the scale to 5 kg at most, stand to the side.

## 1. Print and put together

![Pieces](img/pieces.png)

**DROP_TEST_plate_PLA.3mf:** PLA, 0.4 nozzle, layers 0.30 mm, 4 walls, 30 % grid, brim 2 mm, no supports. **{hrs}, {q['grams']:.0f} g** (slicing program). Everything lies the right way, do not turn it: spikes must be printed lying down. File the points clean.

Push a spike's thick end into the bottom of the body with its two filling plates, one on each side (the 14 mm spike needs none). Two M3 x 8 screws from the sides hold it. Then coins into the body until the **whole thing with spike weighs 255 g**, paper on top, tape over it.

| Height of the point | Speed | Whole weight for the same 6.6 J | If you keep 255 g |
|---|---|---|---|
| **2.65 m** | 7.2 m/s | **255 g** | 6.6 J |
| 2.0 m | 6.3 m/s | 338 g | 5.0 J, a 10 mm spike goes 57 instead of 67 mm |
| **1.5 m** | 5.4 m/s | **451 g** | 3.8 J, 48 mm |

Slower but heavier gives the same depth within 2 mm by my sum. **Keep one height for the whole test.** Full of coins and still too light? Add nuts or damp sand.

## 2. The rig

<div class="two"><img src="img/rig.png" alt="rig"><img src="img/bank.png" alt="bank"></div>

1. Thread two strings through the outer holes of the top bar, through the ears of the body, and tie them to the two small holes of the frame. Third cord: from a loop round the body's upper ears, through the middle hole of the top bar, to you. Pull the top bar up under the branch, tie it.
2. Frame on the ground, a brick on each end, strings tight. The body must slide down by itself.
3. Pull the body up until the point is at the right height. Mark the cord, so that every drop is the same.
4. "Clear?" Let go of the cord completely. Filming in slow motion helps.

**A, upright:** level ground. **B, at an angle:** cut a bank of 45 degrees with the spade and lay the frame on it, held by two tent pegs or long nails through its open ends (bricks would slide). For the soil this is the same as a dart that lands at 45 degrees. On the bank the body touches first, so 64 mm is the most.

## 3. Measure

1. **Depth:** ruler from the ground to the body, beside the spike. Depth = 85 mm minus that.
2. Note if it stands, leans or fell over.
3. **Pull:** cord round the spike at the ground, luggage scale, slowly. Highest number counts. **A:** pull level. **B: pull UP along the slope**, because a landed dart leans back toward the rover.
4. New spot every time, 40 cm away. A stone: write it down, do one more.

**Order:** settled soil first. All five spikes upright, 5 rounds, every round in a drawn order (25 drops). Then blade and barbs on the bank, 5 each. Other soils on another day. Press the rod of the nail test (T7) on the same spot: without the hardness the depth means little.

## 4. Written down before the test

I count on 85 % of the energy arriving (strings and cord brake a little, a guess).

**A, depth in mm, upright**

{tab("depth 90", 1e3)}

**A, level pull in N, upright** (10 N = 1 kg on the scale)

{tab("hold 90", 1)}

**B, pull in N, on the bank**

{tab("hold 135", 1)}

## 5. When to stop the idea (fixed now, settled soil)

- **The hammer is dead** if the 10 mm spike goes in less than 30 mm (middle of 5 upright drops). I predict {T[G[1]]['spike 10 mm']['depth 90'][1] * 1e3:.0f} mm.
- **The spike as an anchor on its own is dead** if on the bank the better one of blade and barbs holds less than 15 N, 1.5 kg (middle of 5). I predict {T[G[1]]['spike 10 mm, small barbs']['hold 135'][1]:.0f} N, so I expect this one to die. Over 30 N I was badly wrong, and the idea is worth a dart.
- **PLA is out** if 2 of the 35 drops in stone-free soil break a spike.

## 6. A gift for all three anchors: how hard is the ground?

Hardness is the weakest number in every sum we have. The depth of the **10 mm spike, upright, in garden soil** gives it back (255 g from 2.65 m, or 451 g from 1.5 m; not for sand):

| Depth, mm | 30 | 40 | 50 | 60 | 70 | 80 |
|---|---|---|---|---|---|---|
| Hardness, MPa | {HARD} |

In brackets: what my guesses about speed, rubbing and lost energy leave open. The rod of the nail test (soil_hardness/NAIL_TEST.pdf) measures hardness directly. **Do both on the same spots:** if they disagree, believe the rod and correct this table (`hardness.py`).

5 pulls show big differences only. Blade against barbs will stay open if they are closer than about half.
"""
open(H + "/DROP_TEST.md", "w").write(MD.replace('<div class="two"><img src="img/rig.png" alt="rig"><img src="img/bank.png" alt="bank"></div>', "![The rig](img/rig.png)\n\n![Upright and on a bank](img/bank.png)"))
css = "<meta charset=utf8><style>@page{size:A4;margin:9mm 12mm}body{font:%s/1.24 'Liberation Sans',Arial,sans-serif;margin:0}h1{font-size:16px;margin:0 0 3px}h2{font-size:12.8px;margin:6px 0 2px;break-after:avoid}p{margin:3px 0}ul,ol{margin:2px 0;padding-left:17px}table{border-collapse:collapse;width:100%%;margin:3px 0;font-size:inherit}td,th{border:1px solid #999;padding:1px 4px;text-align:left}tr{break-inside:avoid}img{display:block;margin:2px auto;max-width:100%%}img[alt=Pieces]{height:104px}.two{display:flex;justify-content:center;gap:12px;align-items:center}.two img{margin:0}img[alt=rig]{height:235px}img[alt=bank]{width:440px}</style>"
md = lambda t: markdown.markdown(t, extensions=["tables", "sane_lists"])
def grid(h, n, a=0): return "<table><thead><tr>" + "".join(f"<th>{x}</th>" for x in h) + "</tr></thead>" + "".join(f"<tr><td style='height:26.5px'>{a + i + 1}</td>" + "<td></td>" * (len(h) - 1) + "</tr>" for i in range(n)) + "</table>"
form = css % "11.5px" + "<h1>Drop test: form</h1><p>Date ____________ Soil ______________________ Rain in the last 3 days: yes / no &nbsp; Height of the point ______ m &nbsp; Whole weight ______ g</p><p>Hardness, 8 mm rod pushed in with the kitchen scale (kg at 30 / 60 / 100 mm): ______ / ______ / ______ &nbsp; Glasses on, 3 m clear, no pipes: ☐</p><p><b>My own prediction before the first drop:</b> the 10 mm spike goes in ______ mm. On the bank the blade holds ______ kg. Signed ______________</p>" + grid(["Nr", "Spike", "A upright / B bank", "Gap ground to body, mm", "Depth = 85 - gap, mm", "Stands / leans / fell", "Pull, kg", "What I saw (stone, root, slid out, broke)"], 30) + "<div style='break-before:page'></div>" + grid(["Nr", "Spike", "A upright / B bank", "Gap ground to body, mm", "Depth = 85 - gap, mm", "Stands / leans / fell", "Pull, kg", "What I saw (stone, root, slid out, broke)"], 15, 30) + "<p><b>Stop the hammer</b> if the middle depth of the 10 mm spike, upright, is under 30 mm. <b>Stop the spike anchor</b> if the better of blade and barbs on the bank holds under 1.5 kg. Leave no drop out.</p>"
J = [(H + "/_a.html", H + "/DROP_TEST.pdf", css % "11.3px" + md(MD)), (H + "/_b.html", H + "/FORM.pdf", form), (H + "/_c.html", H + "/LANDING.pdf", css % "11.5px" + md(open(H + "/LANDING.md").read()))]
for a, _, x in J: open(a, "w").write(x)
subprocess.run(["node", "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();for(const [a,o] of %s){await p.goto('file://'+a);await p.pdf({path:o,preferCSSPageSize:true})}await b.close()})()" % json.dumps([j[:2] for j in J])], check=True); [os.remove(j[0]) for j in J]
for j in J: print(os.path.basename(j[1]), subprocess.run(["pdfinfo", j[1]], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0])
