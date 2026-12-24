"""SECOND_EVENING.pdf, one A4 page: ten things to try on the assembled plastic dart.  python second_page.py  (numbers: second.py)"""
import sys, subprocess, textwrap; from pictures import *
def bx(x0, x1, y0, y1, z0, z1): b = trimesh.creation.box((x1-x0, y1-y0, z1-z0)); b.apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); return b
DOWN = [turn(M(n), 1, 49.75, [50, 0, 11]) for s in "LR" for n in arm(s)]; ALL = CL+["cap_L", "cap_R", "leg_coupler_L", "leg_coupler_R", "righting_leg"]; WOOD, RUL = "#d9b382", "#f7e08a"
def draw(n, ms, cam, L, h=620):
    C, to = view(ms, *cam, w=1050, h=h); f = plt.figure(figsize=(7, 7*(h+60)/1050), dpi=120); ax = f.add_axes([0, 0, 1, 1]); ax.imshow(C, extent=(0, 1050, h, 0)); ax.set_xlim(0, 1050); ax.set_ylim(h+30, -30); ax.axis("off")
    T_ = [ax.annotate(t, to(p), xytext=(at[0]*1050, at[1]*h), textcoords="data", fontsize=25, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=2, color="k", shrinkB=0), bbox=dict(fc="w", ec="none", pad=2)) for t, p, at in L]; f.canvas.draw()
    for q in T_: b = matplotlib.text.Text.get_window_extent(q); k = 1050/f.bbox.width; x0, x1 = b.x0*k, b.x1*k; q.set_x(q.xyann[0]+max(0, 12-x0)-max(0, x1-1038))
    f.savefig(f"{HERE}/img/{n}.png"); plt.close(f)
def pics():
    dart = G(*ALL)+[(m, YE) for m in DOWN]; table = (bx(121, 215, -48, 60, -29, -21.1), WOOD)
    up = [(bx(118.6, 120.8, 30, 44, -81, -21), RUL)]+[(bx(118.2, 118.7, 30, 44 if k % 5 == 0 else 37, -21-10*k-.45, -21-10*k+.45), "#111111") for k in range(1, 6)]
    draw("s1", dart+[table]+up, (138, 8), [("tail on the table", (175, 50, -21), (.17, .20)), ("ruler: 46 mm", (118, 40, -62), (.16, .96)), ("point of the drill", (116.5, 23, -67), (.72, .97))], 760)
    side = [(bx(118, 119.5, -60, 60, -74, -62), RUL)]+[(bx(117.6, 118.1, -50+10*k-.4, -50+10*k+.4, -68 if k % 5 else -74, -62), "#111111") for k in range(0, 11)]
    draw("s2", dart+[table]+side+[(arrow((112, 27, -58), (112, 43, -58), .9), RED), (arrow((112, 19, -58), (112, 5, -58), .9), RED)], (176, 6), [("push gently", (112, 34, -58), (.17, .62)), ("ruler behind the points", (118, -40, -68), (.72, .98))], 760)
    ins = trimesh.creation.annulus(1.25, 2.1, 5, sections=48); a = ins.copy(); a.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0])); a.apply_translation((7.5, 9, 2.1)); b = ins.copy(); b.apply_translation((22, 9, 2.5))
    draw("s3", [(bx(-1, 32, -1, 7, -1, 0), RUL)]+[(bx(k-.09, k+.09, 7-(3.6 if k % 10 == 0 else 2.6 if k % 5 == 0 else 1.6), 7, 0, .06), "#111111") for k in range(0, 32)]+[(a, YE), (b, YE)], (-90, 48), [("how long?", (7.5, 9, 4), (.22, .10)), ("how wide?", (22, 9, 5), (.74, .08))], 700)
    P = arm("L"); cord = trimesh.creation.torus(6.2, .8); cord.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0])); cord.apply_translation((93, 23, 11)); pull = [trimesh.creation.cylinder(.8, segment=[(93, 23+s*5.6, 11), (160, 23, 11)], sections=16) for s in (1, -1)]
    draw("s4", [(M(n), LG if i != 1 else YE) for i, n in enumerate(P)]+[(cord, RED)]+[(q, RED) for q in pull]+[(arrow((162, 23, 11), (190, 23, 11), 1.5), RED)], (62, 24), [("hold the arm", (52, 30, 14), (.86, .92)), ("cord in the thread", (93, 28, 14), (.55, .08)), ("scale, 2 kg", (180, 23, 11), (.14, .88))], 700)
R = [("Corner", "Swing each arm out, turn the drill a quarter, again. Four times each side.", "never catches", "left caught ___ of 4<br>right caught ___ of 4", "more slope at the tail corners"),
     ("Six-sided piece", "How did it go into the leg last time?", "firm thumb push", "&#9744; thumb &nbsp;&#9744; filed ___ strokes<br>&#9744; falls out by itself", "size of the hole in the leg"),
     ("Covers", "How did they go in?", "by thumb, no filing", "&#9744; thumb &nbsp;&#9744; had to file<br>&#9744; rattles sideways", "width of both covers"),
     ("Lower tray", "How did it go in last time? Do not take the dart apart for this.", "same all the way, by thumb", "&#9744; easy &nbsp;&#9744; stiff in the middle<br>&#9744; stiff all the way &nbsp;&#9744; rattles", "width of the tray, or walls that bend in"),
     ("Arm on its shaft", "<b>Picture B.</b> Push the point gently to one side, then to the other. How far apart?", "about 4 mm, swings freely", "left ____ mm &nbsp; right ____ mm<br>&#9744; does not swing freely", "over 8: tighter hole. Stiff: wider hole"),
     ("Drill and paperclip", "<b>Picture D.</b> Glasses on. Pull 2 kg for 5 seconds, along the drill.", "stays on, no crack, no white line", "&#9744; stays &nbsp;&#9744; white line<br>&#9744; came off at ___ kg", "ring round the clip, or black plastic only"),
     ("Brass insert", "<b>Picture C.</b> One new insert on a ruler. Then a photo from above.", "4 mm wide, 5 mm long", "wide ____ mm<br>long ____ mm", "all insert holes, dart and launcher"),
     ("Arms down", "<b>Picture A.</b> Hold the tail down, else the dart falls off. Both arms to their stop. How far is each point under the table top?", "46 mm (43 to 49), both the same", "left ____ mm<br>right ____ mm", "the stops that hold the arms in the pull"),
     ("Weight", "The whole dart on the kitchen scale, no motors. Printed 100 % full?", "about 125 g (115 to 135)", "____ g &nbsp; full: yes / no", "under 110 g: gaps inside. First repair the print, then black"),
     ("Rope", "Only if the rope is in. Pull it straight back, slowly to <b>4 kg, not more.</b>", "no crack, no sound", "&#9744; good &nbsp;&#9744; crack at ___ kg<br>&#9744; no rope yet", "thicker post for the rope")]
def page():
    css = "@page{size:A4;margin:8mm 10mm}body{font:9.3pt/1.23 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:18pt;margin:0}p{margin:2pt 0}table{border-collapse:collapse;width:99.6%;margin:3pt 0}td,th{border:.6pt solid #000;padding:2pt 4pt;text-align:left;vertical-align:middle;font-size:8.8pt}th{background:#eee}.r td{height:14.2mm}.r td:nth-child(4){font-size:8.6pt;line-height:1.75}.p{display:grid;grid-template-columns:repeat(4,1fr);gap:6pt;margin:3pt 0}.p div{font-weight:bold;text-align:center}.p img{width:100%;height:39mm;object-fit:contain;display:block}.c td{height:7mm;width:20%}"
    rows = "".join(f"<tr><td><b>{i+1}</b></td><td><b>{a}.</b> {b}</td><td>{g}</td><td>{y}</td><td>{c}</td></tr>" for i, (a, b, g, y, c) in enumerate(R))
    h = f"""<meta charset=utf-8><style>{css}</style><h1>The second evening: ask the plastic dart</h1><p><b>Ten small tries on the dart you built, before the strong black one is printed.</b> Each one takes about a minute, the most important ones first. <b>Tired after number 5? Stop there and send it.</b> A bad answer is a good one: it costs a line in the drawing now, and a whole black print later. "Good" is calculated from the drawing, nobody has built it yet.</p>
<p>You need: a ruler, the luggage scale, the kitchen scale, 1 m of cord, glasses. Nothing has to be taken apart. Left is on your left when the nose points at you.</p>
<div class=p>{''.join(f"<div><img src='file://{HERE}/img/s{k}.png'>{t}</div>" for k, t in ((1, 'A'), (2, 'B'), (3, 'C'), (4, 'D')))}</div>
<table class=r><tr><th></th><th style="width:33%">Do this</th><th style="width:17%">Good</th><th style="width:27%">Yours</th><th>If not, we change</th></tr>{rows}</table>
<p><b>A caliper in the house?</b> Then these five sizes help the most, better than any ruler. No caliper: leave them empty, numbers 2 to 5 ask the same by feel.</p>
<table class=c><tr><td>six-sided piece, flat to flat (5.50)</td><td>round shaft, across the round (9.00)</td><td>top cover, wide at the bed end (26.20)</td><td>lower tray, wide (22.00)</td><td>body, between the long walls (22.30)</td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr></table>
<p>Date ____________ &nbsp; <b>Send a photo of this page.</b> Something else that felt wrong: ________________________________</p>"""
    f = HERE+"/_t.html"; open(f, "w").write(h); js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');await p.pdf({{path:'{HERE}/SECOND_EVENING.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
    subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f)
if __name__ == "__main__": pics() if "page" not in sys.argv else None; page()
