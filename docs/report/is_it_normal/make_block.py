"""BLOCK_PULL.pdf: the small test for stickiness, one page.   python make_block.py   (needs Chromium)
kg on the scale = (stickiness + 0.35 kPa of friction under a 3 cm high block) x 49 cm2 / 9.81. Rounded on the page to: kg x 2 = kPa"""
import os
H = os.path.dirname(os.path.abspath(__file__)); AREA = .07 * .07
def kg(kpa): return (kpa + .35) * 1e3 * AREA / 9.81
CLASS = {"damp sand": (.5, 2), "dug bed": (1, 3), "settled soil": (3, 8), "firm lawn": (8, 18)}; STOP = 5.
def guess(s): lo, hi = (kg(v) for v in CLASS[s]); return tuple(round(min(v, STOP), 1) for v in ((lo + hi) / 2, lo, hi))
PIC = """<svg viewBox="0 18 640 162" style="width:100%;margin:2mm 0" font-family="Liberation Sans,Arial" font-size="13">
<path d="M0 90H170V135H215V90H305V135H350V90H640V185H0Z" fill="#c9a77c"/><path d="M0 90H170M215 90H305" stroke="#4f8a3c" stroke-width="5"/>
<rect x="211" y="93" width="4" height="40" fill="#0e3d7e"/><rect x="305" y="93" width="4" height="40" fill="#0e3d7e"/><path d="M215 135H305" stroke="#c1121f" stroke-width="2.5" stroke-dasharray="6 4"/>
<path d="M205 129H309L352 88H470" fill="none" stroke="#111" stroke-width="0"/><path d="M211 128H350" stroke="#111" stroke-width="2.2"/><path d="M350 135V90H640V135Z" fill="#fff"/><path d="M350 135H640" stroke="#7a5a35" stroke-width="2"/><path d="M350 128H440" stroke="#111" stroke-width="2.2"/><rect x="440" y="119" width="95" height="16" rx="4" fill="#8a8f98"/><text x="487" y="131" text-anchor="middle" fill="#fff" font-size="11">scale</text><path d="M545 127H600M590 121L601 127L590 133" stroke="#111" stroke-width="2.2" fill="none"/>
<text x="260" y="70" text-anchor="middle">block, 7 x 7 cm</text><path d="M260 74V88" stroke="#111"/><text x="100" y="35" text-anchor="middle">ring of milk carton, 3 cm high</text><path d="M150 40L211 98" stroke="#111"/><text x="260" y="168" text-anchor="middle" fill="#8f0e17" font-weight="bold">here it must break</text><path d="M260 154V139" stroke="#8f0e17"/><text x="495" y="70" text-anchor="middle">a flat lane, as deep as the block</text><path d="M495 75V112" stroke="#111"/><text x="85" y="128" text-anchor="middle">soil</text></svg>"""
def html():
    r = "".join(f"<tr><td>{s}</td><td><b>{g[0]:g}</b> ({g[1]:g} to {g[2]:g}{', we stop at 5' if g[2] >= STOP else ''})</td><td>{t}</td></tr>" for s, t in (("damp sand", "Over 1.2 kg: the sand is stickier than we thought. Then the sticks should hold more than our 2.1 kg too."), ("dug bed", "Over 1.7 kg: it is no loose bed any more. Compare with settled soil."), ("settled soil", "Over 4.2 kg: as sticky as we thought only a lawn is. Then expect more than 6 kg for the thick stick."), ("firm lawn", "4.2 kg or more: our high lawn guess stands. Under 4.2 kg: our lawn is too strong.")) for g in [guess(s)])
    return f"""<!DOCTYPE html><meta charset=utf-8><title>The block pull</title><style>@page{{size:A4;margin:9mm 12mm}}body{{font:10pt/1.28 "Liberation Sans",Arial,sans-serif;color:#191919;margin:0}}h1{{font-size:20pt;margin:0 0 1mm}}h2{{font-size:13pt;margin:2.6mm 0 .8mm;color:#0e3d7e}}p{{margin:1.2mm 0}}ol{{margin:1mm 0;padding-left:6mm}}li{{margin:.6mm 0}}table{{border-collapse:collapse;width:100%}}th{{background:#0e3d7e;color:#fff;text-align:left;padding:1mm 1.6mm}}td{{border-bottom:.5pt solid #bbb;padding:.9mm 1.6mm;vertical-align:top}}.w td{{height:8mm;border:.5pt solid #888}}.box{{border:1.5pt solid #c1121f;padding:1.6mm 3mm;margin:2mm 0}}</style>
<h1>The block pull: how sticky is this soil?</h1>
<p>Only if there are 10 minutes left after the last pull of a garden morning (the time is a guess). <b>Our numbers are calculated. Nobody of us has tried this.</b> It asks one thing: how well does the soil stick to itself? That decides almost all of our guesses for sticks and screws.</p>{PIC}
<p><b>You have it all:</b> an empty square 1 litre milk carton (inside about 7 x 7 cm, measure it), scissors, old knife, ruler, the cord, the luggage scale, spade or spoon.</p>
<div class=box><b>An adult does the knife work</b> and cuts away from the other hand. Same place and same rules as the garden pulls: glasses on, nobody in line with the cord. <b>Stop at 5 kg.</b></div>
<h2>Steps</h2>
<ol><li>At home: cut a ring 3 cm high out of the carton.</li>
<li>Beside the pull patch, 40 cm from any hole. Lawn: cut the grass short, leave the roots. Sand: scrape the dry top away.</li>
<li>Lay the ring down. Cut straight down along it, <b>3 cm deep</b>. Dig a gutter three fingers wide round the block, and on one side a flat lane for the cord. All as deep as the block, not deeper.</li>
<li>Push the ring over the block. <b>Do not lift or turn the block. It must still hang on the ground below.</b></li>
<li>Cord once round the ring, as low as you can. Scale flat on the ground, it shows 0.0.</li>
<li>Pull level and slowly until the block slides. Write down the highest number. 5 kg and it still sits? Stop, write "at least 5".</li>
<li>Look below. Broken flat at the bottom: it counts. Tipped over, crumbled, or a stone: write that, and cut a new one. <b>Three good blocks, take the middle one.</b> Fill the holes.</li></ol>
<table class=w><tr><th>Soil</th><th>Block 1, kg</th><th>Block 2, kg</th><th>Block 3, kg</th><th>Middle</th><th>What the break looked like</th></tr><tr><td style="width:24%"></td><td></td><td></td><td></td><td></td><td style="width:26%"></td></tr></table>
<h2>What it means</h2>
<p><b>kg x 2 = stickiness in kPa</b>, about. Carton not 7 x 7 cm: kg x 98, divided by length x width in cm.</p>
<table><tr><th style="width:17%">Soil</th><th style="width:31%">Our guess in kg</th><th>What the middle one says</th></tr>{r}</table>
<p>The guesses for the sticks stay as they are, whatever comes out. This number helps to understand them.</p>"""
if __name__ == "__main__":
    from playwright.sync_api import sync_playwright                      # only here: the tests run without a browser
    with sync_playwright() as q: b = q.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); p = b.new_page(); p.set_content(html()); p.pdf(path=H + "/BLOCK_PULL.pdf", prefer_css_page_size=True, print_background=True); b.close()
    import pypdf; print("pages", len(pypdf.PdfReader(H + "/BLOCK_PULL.pdf").pages)); print({s: guess(s) for s in CLASS})
