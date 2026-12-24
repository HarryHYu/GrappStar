"""IS_IT_NORMAL.pdf, one A4 page for the student.   python make_page.py [my_pulls.csv]   (needs Chromium)
The kg in the table come from predictions.csv and from pulls_of_others.csv, through picture.py. Nothing is typed in by hand."""
import base64, os, sys, picture as X
H = os.path.dirname(os.path.abspath(__file__)); n = lambda v: f"{v:.1f}" if v < 10 else f"{v:.0f}"
def rows():
    B, G = X.bands(), {(w, p, s): (b, lo, hi) for w, p, s, b, lo, hi in X.guesses()}; o = []
    for s in ("dry sand", "damp sand", "dug bed", "settled soil", "firm lawn"):
        c = []
        for p in ("thick stick", "middle stick"):
            b, lo, hi = G["level", p, s]; q = B["level", "dry sand" if s == "dry sand" else "sticks"]; k = 1 / X.scaled(1, p, s)
            c += [f"<b>{n(b)}</b> ({n(lo)} to {n(hi)})", f"{n(q[2]*k)} to {n(q[6]*k)}" if s in ("dry sand", "settled soil") else "no fair comparison"]
        o.append((s, *c))
    return o
def screw_low(): return next(g[4] for g in X.guesses() if g[:3] == ("level", "long screw", "settled soil"))
def html(png, own, fake):
    B = X.bands(); d, k = B["level", "dry sand"], B["level", "sticks"]; pic = base64.b64encode(open(png, "rb").read()).decode()
    t = "".join(f"<tr{' class=hot' if r[0] == 'settled soil' else ''}><td>{r[0]}</td>" + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows())
    return f"""<!DOCTYPE html><meta charset=utf-8><title>Is my number normal?</title><style>@page{{size:A4;margin:9mm 11mm}}body{{font:9.4pt/1.24 "Liberation Sans",Arial,sans-serif;color:#191919;margin:0}}h1{{font-size:18pt;margin:0 0 1mm}}h2{{font-size:11.5pt;margin:2.6mm 0 .8mm;color:#0e3d7e}}p{{margin:1mm 0}}img{{width:100%;display:block;margin:1.5mm 0}}table{{border-collapse:collapse;width:100%}}th{{background:#0e3d7e;color:#fff;text-align:left;font-size:9pt;padding:.8mm 1.4mm}}td{{border-bottom:.5pt solid #bbb;padding:.7mm 1.4mm;font-size:9pt;vertical-align:top}}.hot td{{background:#e6effb}}ol,ul{{margin:.6mm 0;padding-left:5mm}}li{{margin:.4mm 0}}.box{{border:1pt solid #0e3d7e;padding:1.4mm 2.5mm;margin-top:2mm}}</style>
<h1>Is my number normal?{' &nbsp;INVENTED NUMBERS' if fake else ''}</h1>
<p>For the evening after a garden morning. <b>Our guesses are calculated. {'The filled blue dots are your middle pulls.' if own else 'Nothing of ours is measured yet.'}</b> The grey marks are pulls that other people measured and published.</p>
<img src="data:image/png;base64,{pic}">
<p><b>How to read it.</b> Things of different size cannot be compared in kg. So each force is divided by the weight of the soil and by the size and depth of the piece. Higher up = holds more for its size. Each step on the left side is <b>10 times</b> more, so a small gap in the picture is a big gap in kg.</p>
<h2>The same in kg on your scale, pulled level</h2>
<table><tr><th>Soil</th><th>thick stick, long screw:<br>our guess</th><th>from others' pulls</th><th>middle stick:<br>our guess</th><th>from others' pulls</th></tr>{t}</table>
<p>"From others' pulls": what their lowest and highest number would be for a piece of your size. For dry sand these are {d[0]} pulls from {d[1]} sources. <b>For soil that sticks only {k[0]} from {k[1]} sources, so that is a rough hint, not a limit.</b> The long screw's low end in settled soil is {n(screw_low())}, a little lower than the thick stick's. Triangles: a leaning spike with a second one as a helper, so they stand higher.</p>
<h2>Compare the middle pull of each piece, not a single one</h2>
<ul><li><b>Inside our range, or inside the others' range:</b> normal. Go on.</li><li><b>A little outside:</b> also fine. Our guess was wrong, and that is a result.</li><li><b>Far outside</b> (our own rule: under half of the low end, or over double the high end): go through this list before the next round.</li></ul>
<table><tr><th style="width:27%">What you see</th><th>What it usually is. Look here first</th></tr>
<tr><td><b>All pulls</b> much too high</td><td>The scale shows lb (2.2 times too much) or N (10 times). It did not show 0.0 before the pull. Or the soil is full of roots: then it is a firm lawn, not settled soil. Only a fingernail marks it? Do not test there.</td></tr>
<tr><td><b>All pulls</b> much too low</td><td>The cord ran up to your hand and not level along the board. The piece was not in down to the ring. Soil soaked by rain, or dug not long ago: then it is a dug bed.</td></tr>
<tr><td><b>One pull</b> much too high</td><td>A stone or a root. Or the hold function still shows the pull before.</td></tr>
<tr><td><b>One pull</b> much too low</td><td>The cord slipped, the piece wobbled on its way in, or an old hole was too near (40 cm).</td></tr>
<tr><td>Two pieces look swapped</td><td>The names on the form. Watch the film again.</td></tr>
<tr><td>Many pulls end at the same number</td><td>That is the stop number on the piece. It held <b>at least</b> that much. Write "limit".</td></tr></table>
<div class=box><p style="margin:0"><b>Never cross out a number because it looks odd.</b> Write down what you found. Stone or slipped cord: the whole round again with a new number, and keep both. Scale check: 2 litres of water in a bag show about 2.0 kg.</p></div>"""
if __name__ == "__main__":
    fn = sys.argv[1] if len(sys.argv) > 1 else X.PRED + "my_pulls.csv"; own, fake = X.mine(fn) if os.path.exists(fn) else ({}, False); D = os.path.dirname(os.path.abspath(fn)) + "/INVENTED_" if fake else H + "/"; tmp = D + "_level.png"; X.draw(own, fake, tmp, rows=1); out = D + "IS_IT_NORMAL.pdf"
    from playwright.sync_api import sync_playwright                      # only here: the tests run without a browser
    with sync_playwright() as q: b = q.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); p = b.new_page(); p.set_content(html(tmp, own, fake)); p.pdf(path=out, prefer_css_page_size=True, print_background=True); b.close()
    os.remove(tmp); import pypdf; print(out, "pages", len(pypdf.PdfReader(out).pages))
