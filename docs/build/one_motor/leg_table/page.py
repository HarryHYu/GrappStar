"""LEG_TABLE.pdf, one A4 page. Numbers: leg_table.txt. Pictures: the real shapes of kedge/out37 with the leg turned.   python page.py"""
import base64, io, math, os, subprocess, sys, tempfile
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "..", ".."); sys.path[:0] = [os.path.join(B, "dart_one_evening"), os.path.join(B, "..", "next_version", "faster_print", "supports")]
import draw as D, show_it as S
BODY = "frame tail_plate cover_top cover_belly hatch cap_L cap_R drill_leg_L drill_leg_L_auger drill_leg_R drill_leg_R_auger coupler_L coupler_R leg_carrier leg_coupler_L leg_coupler_R".split(); PIV = np.array([33., 0, 14.5])
def join(ns):
    V, T, k = [], [], 0
    for n in ns: v, t = S.world(n); V.append(v); T.append(t + k); k += len(v)
    return np.vstack(V), np.vstack(T)
def ry(v, a, c=np.zeros(3)): w = math.radians(a); p = v - c; return np.c_[p[:, 0] * math.cos(w) - p[:, 2] * math.sin(w), p[:, 1], p[:, 0] * math.sin(w) + p[:, 2] * math.cos(w)] + c       # + lifts the tail end (x) up
(bv, bt), (lv, lt) = join(BODY), join(["righting_leg"])
def pose(leg, belly=False):
    """leg opened by this angle, the dart so that nose end and leg's end both touch the table (z = 0)"""
    l = ry(lv, leg, PIV)
    if belly: b2, l2 = bv.copy(), l
    else:
        best = min(np.arange(-5, 100, .25), key=lambda a: abs(ry(b_ := bv * [1, 1, -1], a)[:, 2].min() - ry(l * [1, 1, -1], a)[:, 2].min())); b2, l2 = ry(bv * [1, 1, -1], best), ry(l * [1, 1, -1], best)
    z = min(b2[:, 2].min(), l2[:, 2].min()); return b2 - [0, 0, z], l2 - [0, 0, z]
def pic(leg, belly=False, extra=None, mm=60, az=0, el=6):
    b, l = pose(leg, belly); V, T = np.vstack([b, l]), np.vstack([bt, lt + len(b)]); f = T if belly else T[:, ::-1]; im, to = D.draw(V, f, None, D.camera(az, el), px=6, pad=8); w, h = im.size; q = io.BytesIO(); im.save(q, "PNG", optimize=True)
    x = extra(to, b, l, w, h) if extra else ""; y = to((60, 0, 0))[1]
    return f'<svg style="width:{mm}mm" viewBox="0 -60 {w} {h + 110}"><line x1="0" x2="{w}" y1="{y:.0f}" y2="{y:.0f}" stroke="#777" stroke-width="5"/><image href="data:image/png;base64,{base64.b64encode(q.getvalue()).decode()}" width="{w}" height="{h}"/>{x}</svg>'
def lab(t, a, b, x, y, f=48): return f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="#000" stroke-width="3"/><text x="{x:.0f}" y="{y:.0f}" font-size="{f}" text-anchor="middle" stroke="#fff" stroke-width="9" paint-order="stroke">{t}</text>'
def scale(to, b, l, w, h):
    e = l[l[:, 0] > l[:, 0].max() - 12]; x, y = to((e[:, 0].mean(), 0, 0)); n = to((20, 0, 0)); return f'<rect x="{x - 90:.0f}" y="{y:.0f}" width="130" height="34" fill="#e07000" stroke="#000"/><rect x="{n[0] - 60:.0f}" y="{n[1]:.0f}" width="110" height="34" fill="#ccc" stroke="#000"/>' + lab("scale", x - 25, y + 17, x - 40, y + 80) + lab("book", n[0], n[1] + 17, n[0] + 30, n[1] + 80) + lab("nose end", n[0] - 10, n[1] - 60, n[0] + 90, -20)
def thread(to, b, l, w, h):
    r = np.hypot(l[:, 0] - 0, 0); far = l[np.argmin(l[:, 2] + l[:, 0] * 1e-3)]; end = l[l[:, 0].argmin()] if l[:, 0].min() < b[:, 0].min() else far
    P, k = b, np.argmin(((bv - [17.5, 0, -14.]) ** 2).sum(1)); m = np.argmin(((bv - [60., 0, -20.5]) ** 2).sum(1)); q = [to(end), to(P[k]), to(P[m])]
    return f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in q)}" fill="none" stroke="#e07000" stroke-width="7"/>' + lab("thread", (q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2, w * .62, h + 40) + lab("E", *q[1], w * .06, h * .97) + lab("belly side", *to(b[np.argmin(((bv - [120., 0, -20.5]) ** 2).sum(1))]), w * .3, -20) + lab("leg", *to(l.mean(0)), w * .8, h * .45)
FRONT = bv[np.argmin(((bv - [17.5, 0, -14.]) ** 2).sum(1))]
END = lv[(lv[:, 0] > lv[:, 0].max() - .5) & (np.abs(lv[:, 1]) < 3)].mean(0)                 # middle of the edge of the leg's wide end
def length(leg): return float(np.linalg.norm(ry(END[None], leg, PIV)[0] - FRONT))
if __name__ == "__main__":
    print("thread from the leg's end to the front edge, mm:", {x: round(length(x)) for x in (80, 85, 90, 95, 100, 115, 125, 130, 135, 140, 145, 155, 165, 175)})
    A, Bp, C = pic(0, extra=scale), pic(135, extra=thread, mm=52), pic(135, True, mm=60)
    box = lambda n: "".join(f"<td>{i}</td>" for i in range(1, n + 1)); css = "@page{size:A4;margin:9mm 11mm}*{box-sizing:border-box;margin:0}body{font:9.7pt/1.25 Arial,'Liberation Sans'}h1{font-size:17pt}h2{font-size:12pt;border-top:1pt solid #000;margin-top:2mm;padding-top:1mm}.r{display:flex;gap:4mm;align-items:center}table{border-collapse:collapse;margin:1mm 0}td,th{border:.6pt solid #000;padding:1mm 2mm;text-align:left}.g td{width:11.5mm;height:8mm;font-size:7pt;vertical-align:top}ol{padding-left:5mm}li{margin:.5mm 0}.e{font-size:8pt;margin-top:1.5mm;border-top:.6pt solid #000;padding-top:1mm}svg text{font-family:Arial,'Liberation Sans'}"
    h = f"""<!DOCTYPE html><meta charset=utf-8><title>Does the leg tip the dart over?</title><style>{css}</style><h1>Does the leg tip the dart over? 45 minutes on the table</h1>
<p>The plastic dart, built, <b>no motor, no battery, soft nose off.</b> A thread holds the leg open, as the motor would later. Does the dart then fall onto its belly by itself? You need: kitchen scale, a book as high as the scale, strong thread, tape, a towel folded thick, scissors, ruler, pen, a helper with a phone who films from the side. Glasses: the drill points are sharp.</p>
<p><b>First:</b> tape each drill flat to the body, not over the leg. The leg breaks at about 0.6 kg: never press on it. <b>No pulling at the leg while the dart lies there</b>, for example with a cord: that is another force than a motor makes, it says nothing.</p>
<h2>1. How heavy is the job? 5 minutes</h2><div class=r><div>{A}</div><div><p>Dart on its back, leg folded. Only the leg's wide end on the scale (first set it to 0), only the front end of the body on the book. Hands off, read. Lift it off, lay it down again. Three times.</p><table><tr><th>We expect</th><th>Try 1</th><th>Try 2</th><th>Try 3</th><th>Middle one</th></tr><tr><td>57 g (50 to 64)</td><td></td><td></td><td></td><td></td></tr></table><p><b>Middle one x 2.5 = ______ g.</b> So heavy a bag the leg motor must lift on its 10 cm arm for the real dart (we expect 145, for the plastic dart alone 70). Over 214 g: too much even for the strength we guessed. Less says nothing yet: only the motor's own test does.</p></div></div>
<h2>2. Does it fall the right way? 35 minutes, two people</h2><div class=r><div>{Bp}</div><div><ol><li>Thread round the leg's wide end, taped. On the thread a pen dot <b>{length(90) / 10:.1f} cm</b> from that end, a second one at <b>{length(135) / 10:.1f} cm</b>, a third at <b>{length(165) / 10:.1f} cm</b>.</li><li>Helper holds the body. You lead the thread over the front end to the belly, until the dot you need sits on the edge of the front end (E). Pull it straight, not harder. Tape it to the belly, three strips.</li><li><b>Start:</b> stand the dart on the table on its front end and the leg's end, <b>both touch</b>, drills left and right. Towel where it will fall, on the belly side. It stands still in your hand? Open the hand, do not push. It moved before, or the thread is slack: does not count, do it again.</li></ol><p><b>First dot, 90°. It must stay standing.</b> Two tries: ____ ____ It falls? Stop, send the film: our drawing of the weight is wrong.</p></div></div>
<table class=g><tr><th>Second dot, 135°. Ten tries.<br>B = falls on its belly, N = all else</th>{box(10)}</tr></table>
<div class=r><div>{C}</div><div><p><b>8 or more B:</b> the leg's shape does its part. Stop, done. <b>7 or fewer:</b> ten tries with the third dot, 165°, leg nearly straight out in front.</p><table class=g><tr><th>165°</th>{box(10)}</tr></table><p><b>There 8 or more B:</b> it works, with little to spare: send the film. <b>Again 7 or fewer:</b> look at the leg's drawing again before anything black is printed. That is a good result, it saves a week.</p></div></div>
<h2>3. One look: on its side, 2 minutes</h2><p>Leg folded, thread off. Lay it on its left side, let go, then the right one. It ends on: left ____________ right ____________ We expect: it leans on a drill and stays. There the leg cannot help, the two arms must push. Not tested here.</p>
<h2>What you may say afterwards</h2><p>"With its leg held open at 135 degrees by a thread, our plastic dart fell from standing on its front end onto its belly, ____ of 10 times." <b>Your hand stood it up, not the leg.</b> Not tested: the leg lifting it from its back, the motor, sand, a landing, the arms. Never say "it always gets up".</p>
<p class=e>Calculated with the real shapes (leg_table.py): it stands up to about 110° and falls on its belly from about 115° on; the leg opens to 178°. A dot 3 mm wrong is about 6 degrees. On a slope of 15 degrees from about 125°. Heavier parts do not change the angle, only where the weight sits: 81 mm behind the front here, 82 in the real dart. So no coins: taped to the belly they made it fall too easily in our sums. A dart that falls right only half the time gets 8 of 10 by luck about 1 time in 18, with both rows 1 in 9. A good one (19 of 20) fails about 1 time in 87. Nobody has tried this page. Date: ____________</p>"""
    with tempfile.TemporaryDirectory() as d: open(d + "/a.html", "w", encoding="utf-8").write(h); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/LEG_TABLE.pdf", d + "/a.html"], check=True, capture_output=True)
