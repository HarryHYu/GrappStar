"""TABLE_TEST.md, TABLE_TEST.pdf (2 pages), FORM.pdf (1 page). The numbers come from table_test.py and checks.json. Needs markdown and Playwright for node."""
import json, os, subprocess, tempfile, markdown, table_test as t
H = os.path.dirname(os.path.abspath(__file__)); q = json.load(open(H + "/checks.json")); s = q["slicer"]; hrs = s["time"].split("m")[0].replace("h", " h") + " min"
def cells(k, rho): p = t.predict(t.LMOON / k, rho, k); return p["deep, 2 widths"], p["half, 1 width"], p["skates, half a width"]
rows = "\n".join(f"| plough {k} | " + " | ".join("%.0f / %.0f / %.0f" % cells(k, r) for r in (600, 1000, 1500)) + " |" for k in t.SIZES)
p = {r: t.predict(t.LMOON / 6, r, 6) for r in (600, 1000, 1500)}
rows += "\n| screw | " + " | ".join("%.0f to %.0f" % (p[r]["screw, low"], p[r]["screw, high"]) for r in p) + " |\n| mini dart | " + " | ".join("%.0f" % p[r]["dart"] for r in p) + " |"
MD = f"""# The table test: does a small plough dig itself in on the Moon?

**One afternoon, one printed plate, nothing to buy.** On the Moon the soil sticks a little and weighs little. A small model in a slightly sticky powder on Earth has the same balance. So a plough as wide as a finger can stand for a 500 g plough on the Moon. Everything here is calculated. I know of nobody who has done it, so your numbers count more than mine.

## 1. Print

![The pieces](img/pieces.png)

**{os.path.basename("TABLE_TEST_plate_PLA.3mf")}**: PLA, 0.4 nozzle, layers 0.12 mm, 3 walls, **100 % solid**, brim 3 mm, no supports. About {hrs} and {s['grams']:.0f} g (slicing program). Cut off the brims. The wheel turns on two M3 x 8 screws, one from each side: tighten until they stop, then a quarter turn back. The knob goes on the crank with one more. Stop pulling at 500 g: the thin parts are not made for more.

**From the kitchen:** scale that shows 1 g, dish at least 25 cm long (plough 8: 10 cm wide and 4 cm deep, a loaf tin will do. Plough 6: 14 and 5 cm. Plough 4: 20 and 8 cm. Screw: 7 cm deep), toilet roll, light plastic cup, sugar, sewing thread, baking paper, ruler, toothpicks, books, something low that weighs 1 kg, phone.

## 2. Find the right powder

| Powder | Stickiness (cohesion) | My advice |
|---|---|---|
| **Damp fine sand:** 1 teaspoon of water to 500 g of dry sand, mixed in a bag | 0.5 to 2 kPa (project's soil table) | **first choice.** No dust, as heavy as Moon soil |
| **Plain flour** | up to 1.6 kPa, measured [1] | **second choice.** Light, so small forces |
| Cornflour, wheat starch | up to 0.4 to 0.5, measured [1] | good if the flour is too sticky |
| Icing sugar | up to 2.2, measured [1] | too sticky, mix with caster sugar (0.2 [1]) |
| Cocoa, baking soda, garden dust | no value found | only if the column test fits. Garden dust: damp it |
| Plaster, cement | no value found | **leave them.** They burn eyes and skin, and they set |

The measured values are for powder pressed hard. Loose powder in a dish sticks less. **So measure it yourself:**

![The column test](img/column.png)

**The sum in one line: size = 918 / ( height in mm x ( load / column + 0.5 ) )**. Load and column in grams. Example: 90 mm high, column 100 g, carries 120 g: 918 / (90 x 1.7) = 6.0.

- Size 3 to 5.3: take **plough 4**. Size 4.5 to 8: **plough 6**. Size 6 to 10.6: **plough 8**. Where two fit, take the nearer one.
- Under 3: too sticky, tap less. Over 10.6: not sticky enough, tap more, or add a few drops of water to sand.
- The column falls at once: not usable. Weigh one cup of the tapped powder as well, that gives its density.

## 3. Pull

![The rig from the side](img/rig.png)

1. Fill the dish to the rim, tap it as often as the roll, scrape it flat. The top of the wheel is as high as the rim. If not, put a book under the stand. At least 2 kg of books on each stand.
2. Tie the thread to the 1 kg weight, over the wheel, to the hole in the plough's arm. Lay the plough on the powder at the crank's end, arm up, **point toward the wheel**. Do not press it in. The thread is just tight.
3. Film the scale. Write down what it shows **before**. Do not press the zero button.
4. Turn the crank **a quarter turn every 2 seconds** (5 mm a second). Pull the dish 15 cm, or stop 5 cm before the rim.
5. **Pull in grams = before minus the lowest number in the film.** (100 g = 1 N.)
6. Leave the plough in. Push a toothpick straight down until it touches the **front point of the blade**, the lowest spot. That is the **depth**. If the pull reaches 500 g, stop, measure the depth and write \"limit\".
7. Stir the powder, fill, tap, scrape again. A new column test after every 5 pulls: powder dries or packs.

**Order:** 10 pulls with the plough. Then 5 with the screw (turn it in upright to its head, thread in the groove) and 5 with the mini dart (push its pegs in by hand, hole toward the wheel). Screw and dart are made for size 6 only.

## 4. Written down before the test (grams on the scale)

Plough: **if it digs 2 widths deep / 1 width / only half a width**

| Powder weighs | 0.6 g/ml (flour) | 1.0 g/ml | 1.5 g/ml (damp sand) |
|---|---|---|---|
{rows}

My guess: it digs one width in 6 of 10 pulls. That is a feeling, not a sum. For your own powder: `python table_test.py powder 90 100 120 200 250` (height, column, load, ml and g of the cup).

**Stop rule, fixed now: at least one width deep in 7 of 10 pulls, or the thrown plough is dropped** and the rover sets a screw before it drives in. With exactly 7 of 10 the true rate is probably over {100 * t.low_bound(7, 10):.0f} %, with 10 of 10 over {100 * t.low_bound(10, 10):.0f} %. Then: `python table_test.py pulls my_pulls.csv`.

**The sums are wrong** if the depth fits a row but the pull is less than half or more than double.

## 5. Safety

- **Flour, starch, sugar and cocoa dust can explode.** No flame, no gas stove, no candle, no smoking, no heater with a glowing wire. Pour slowly, open the window after, not during. Do not blow or vacuum heaps of it: wipe damp.
- Do not breathe dust. Garden dust and dry sand can hold fine quartz: damp them, wear a mask. If someone uses plaster or cement anyway: mask, glasses, gloves and an adult.
- Weight low over the chair, feet away. Used flour goes in the bin, not in the sink.

## 6. For a judge

This test can show whether a light plough digs itself in when soil sticks and weighs little, and whether my sums for its hold are right within a factor of two. It cannot show the Moon itself: real Moon dust has sharp grains, gets firmer with depth and lies in a vacuum, and the landing after a throw is not tested. A clear "it skates" would stop the idea for the price of a bag of sand.

**What is not exact:** the friction angle is taken as 40 degrees; at 34 or 50 the size changes by up to 30 %. The plough is about right in weight for flour and too light for sand (0.7 instead of 2.3 g), so in sand its first bite is harder than on the Moon. The dart has smooth pegs instead of threads.

[1] [Nine food powders in a shear cell, 2022](https://www.mdpi.com/2227-9717/10/1/178/html), table 3. Rule for the model and Moon values: `../MOON_MARS.md`.
"""
open(H + "/TABLE_TEST.md", "w").write(MD)
CSS = "<meta charset=utf8><style>@page{size:A4;margin:9mm 12mm}body{font:%s/1.23 'Liberation Sans',Arial,sans-serif;margin:0}h1{font-size:16px;margin:0 0 3px}h2{font-size:12.5px;margin:6px 0 2px;break-after:avoid}p{margin:3px 0}ul,ol{margin:2px 0;padding-left:17px}table{border-collapse:collapse;width:100%%;margin:3px 0;font-size:inherit}td,th{border:1px solid #999;padding:1px 4px;text-align:left}tr{break-inside:avoid}img{display:block;margin:2px auto;max-width:100%%}img[alt*=pieces]{height:190px}img[alt*=column]{height:158px}img[alt*=rig]{height:290px}code{font-size:10.5px}</style>"
guide = CSS % "12px" + markdown.markdown(MD, extensions=["tables", "sane_lists"])
def tab(head, n, w=None): return "<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + f"<td style='height:27px'>{i + 1}</td>" + "<td></td>" * (len(head) - 1) + "</tr>" for i in range(n)) + "</table>"
form = CSS % "12.5px" + "<h1>Table test: form</h1><p>Date: ______________ &nbsp; Powder: ______________________ &nbsp; Taps: ______ &nbsp; Water added: ______ g to ______ g</p><h2>A. Column test, before the pulls</h2>" + tab(["Nr", "Height, mm", "Column, g", "Load, g", "Load / column", "Size = 918 / (height x (load / column + 0.5))"], 5) + \
    "<p>Middle size: ________ &nbsp; Plough taken: ____ &nbsp; Cup: ______ ml weighs ______ g (without the cup) &nbsp; After 5 pulls the size is ______, after 10 ______</p><h2>B. My own prediction, before the first pull</h2><p>It digs at least one width deep in ____ of 10 pulls. Pull then about ______ g. Signed: ______________</p><h2>C. Pulls</h2>" + \
    tab(["Nr", "Piece", "Before, g", "Lowest, g", "Pull, g", "Depth, mm", "One width deep? yes / no", "What I saw (skates, dives, turns over, wall near)"], 20) + "<p>One width: plough 4 = 25 mm, plough 6 = 17 mm, plough 8 = 13 mm. <b>7 or more of the 10 plough pulls deep enough: go on. Fewer: stop the thrown plough.</b> Leave no pull out. If something went wrong, write why and do one more.</p>"
with tempfile.TemporaryDirectory() as d:
    J = [(H + "/_g.html", H + "/TABLE_TEST.pdf", guide), (H + "/_f.html", H + "/FORM.pdf", form)]
    for a, _, x in J: open(a, "w").write(x)
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();for(const [a,o] of %s){await p.goto('file://'+a);await p.pdf({path:o,preferCSSPageSize:true})}await b.close()})()" % json.dumps([j[:2] for j in J])
    subprocess.run(["node", "-e", js], check=True); [os.remove(j[0]) for j in J]
for j in J: print(os.path.basename(j[1]), subprocess.run(["pdfinfo", j[1]], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "pages")
