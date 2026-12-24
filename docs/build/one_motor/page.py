"""ONE_MOTOR.pdf, one A4 page: the leg alone turns the plastic dart over, fed by a cable, switched by hand.  python page.py [page]   (sums: flip.py, strength.py, cable.py)"""
import sys, os, subprocess; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../dart_one_evening"); from pictures import *; import flip; import mujoco
HERE = os.path.dirname(os.path.abspath(__file__)); DK = "#333333"
def cyl_(a, b, r): return trimesh.creation.cylinder(r, segment=[np.array(a, float), np.array(b, float)], sections=24)
def tube(P, r=.8): return trimesh.util.concatenate([cyl_(a, b, r) for a, b in zip(P[:-1], P[1:])]+[(lambda s, p: (s.apply_translation(p), s)[1])(trimesh.creation.icosphere(2, r), p) for p in P])
def save(n, ms, cam, L, h=560, fs=25, w=1050):
    C, to = view(ms, *cam, w=w, h=h); f = plt.figure(figsize=(7*w/1050, 7*(h+60)/1050), dpi=120); ax = f.add_axes([0, 0, 1, 1]); ax.imshow(C, extent=(0, w, h, 0)); ax.set_xlim(0, w); ax.set_ylim(h+30, -30); ax.axis("off")
    T_ = [ax.annotate(t, to(p), xytext=(at[0]*w, at[1]*h), textcoords="data", fontsize=fs, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=2, color="k", shrinkB=0), bbox=dict(fc="w", ec="none", pad=2)) for t, p, at in L]; f.canvas.draw()
    for q in T_: b = matplotlib.text.Text.get_window_extent(q); k = w/f.bbox.width; x0, x1 = b.x0*k, b.x1*k; q.set_x(q.xyann[0]+max(0, 12-x0)-max(0, x1-w+12))
    f.savefig(f"{HERE}/img/{n}.png"); plt.close(f)
FL = lambda P: [(x, -y, -z) for x, y, z in P]
W1 = [(39, -3, -16), (41, -6, -8), (52, -10, -8), (67, -10, -8), (96, -9.2, -8), (140, -9.2, -8), (151, -5, -9), (185, -5, -10), (215, -9, -13)]; W2 = [(39, 1, -16), (41, -4, -10.5), (49, -8.3, -9.6), (64, -8.6, -9.4), (96, -7.7, -9.4), (142, -7.7, -9.4), (150, -4.2, -10.6), (185, -4, -12), (215, -4, -15)]
def pics():
    n = M("n20_leg"); s = 14.985; z = M("leg_shaft").bounds.mean(0)[2]
    save("m1", [(n, LG), (cyl_((33, -9.5, z), (33, 9.5, z), 1.5), DK)]+[(cyl_((33, k*9.5, z), (33, k*s, z), 1.5), RED) for k in (1, -1)], (28, 18), [("cut off", (33, 13, z), (.86, .10)), ("4.5 mm stay", (33, 7.5, z+1), (.83, .46)), ("flat side up", (33, -7, z+1.4), (.17, .08))])
    flp = lambda m: flip_(m); hs = near(23, 0, -14)
    save("m2", [(flip_("frame"), GR)]+[(mv(flip_(k), (0, 0, 34)), c) for k, c in (("leg_carrier", OR), ("n20_leg", LG))]+[(tube(FL([(40, -3, -52), (52, -8, -44), (75, -10, -24), (96, -9.2, -9), (140, -9.2, -8), (151, -5, -9), (190, -5, -10)])), RED), (tube(FL([(40, 1, -52), (52, -5, -46), (75, -8, -26), (96, -7.7, -10.5), (142, -7.7, -9.4), (150, -4.2, -10.6), (190, -3.5, -12)])), DK), (arrow((22, 0, 66), (22, 0, 44)), RED)], (62, 34), [("holder, motor", (33, 8, 44), (.82, .02)), ("wires: right wall", (96, 9, 10), (.25, .12)), ("out: empty square hole", (158, 5, 10), (.20, .93)), ("belly up", (120, -12, 12), (.68, .93))])
    film = []; flip.run(mu=.6, film=film); B = [(M(k), "#777f88" if k == "frame" else LG) for k in flip.BODY]+[(M(k), YE) for k in flip.ARMS]; leg = M("righting_leg"); ms = []; lab = []
    pick = [min(film, key=lambda q: abs(q[0]-t)) for t in (.55, 1.75, 2.75, 3.75, 4.6)]; ox = 0.
    for i, (t, qp, th, ld) in enumerate(pick):
        T = np.eye(4); T[:3, :3] = trimesh.transformations.quaternion_matrix(qp[3:7])[:3, :3]; T[:3, 3] = np.array(qp[:3])*1000; T[0, 3] += ox; T[0, 3] -= pick[0][1][0]*1000
        for m, c in B+[(turn(leg, 1, -th, [33, 0, 14.5]), OR)]: m = m.copy(); m.apply_transform(T); ms.append((m, c))
        lab.append((f"{max(0, t-.6):.0f} s" if i else "start", T, i)); ox += 215 if i < 1 else 185
    ms.append((bx_(-140, 960, -45, 45, -4, -.2), "#d8c9a8")); C, to = view(ms, -84, 7, w=2400, h=430, pad=10); f = plt.figure(figsize=(16, 3.1), dpi=110); ax = f.add_axes([0, 0, 1, 1]); ax.imshow(C, extent=(0, 2400, 430, 0)); ax.set_xlim(0, 2400); ax.set_ylim(440, -30); ax.axis("off")
    for t, T, i in lab: p = (T@np.array([80, 0, 0, 1]))[:3]; x, _ = to((p[0], 0, 0)); ax.text(x, 8, t, fontsize=24, ha="center", va="center", weight="bold")
    f.savefig(f"{HERE}/img/strip.png"); plt.close(f)
    save("m3", G(*[k for k in CL], "righting_leg")+[(mv(k, (0, 0, 0)), YE) for k in arm("L")]+[(mv("leg_coupler_L", (0, 22, 0)), OR), (mv("cap_L", (0, 46, 0)), LG), (tube(W1), RED), (tube(W2), DK), (bx_(100, 112, -2, 34, -23, -21), "#7fa7c9"), (bx_(100, 112, 32.6, 34, -23, 21), "#7fa7c9")], (40, 24), [("tape holds the drill", (106, 34, 5), (.30, .97)), ("wires taped to the tail", (170, -5, -9), (.17, .10)), ("six-sided piece", (33, 30, 17), (.80, .07))])
def flip_(m): m = (M(m) if isinstance(m, str) else m).copy(); m.apply_transform(np.diag([1., -1, -1, 1])); return m
def bx_(x0, x1, y0, y1, z0, z1): b = trimesh.creation.box((x1-x0, y1-y0, z1-z0)); b.apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); return b
def page():
    css = "@page{size:A4;margin:7mm 10mm}body{font:9pt/1.21 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:18pt;margin:0}h2{font-size:12pt;margin:4pt 0 1pt}p{margin:2pt 0}.s{border:1.6pt solid #000;padding:3pt 6pt;margin:3pt 0}ol{margin:1pt 0;padding-left:14pt}li{margin:1.2pt 0}.p{display:grid;grid-template-columns:repeat(3,1fr);gap:6pt;margin:2pt 0}img{width:100%;display:block}table{border-collapse:collapse;width:99.6%;margin:2pt 0}td,th{border:.6pt solid #000;padding:1.5pt 4pt;font-size:8.7pt;text-align:left}.f td{height:6.6mm}"
    im = lambda n: f"<img src='file://{HERE}/img/{n}.png'>"
    h = f"""<meta charset=utf-8><style>{css}</style><h1>One motor, one cable: the plastic dart gets up</h1>
<p><b>By our sums it works.</b> The leg alone turns the plastic dart from its back to its belly in about 4 seconds. It needs about 0.06 N m. The motor should have three times that, but <b>its strength was never measured.</b> You find out. No battery cell and no board in the dart. About 3 to 4 hours (a guess). First finish "The dart in one evening".</p>
{im('strip')}
<div class=s><b>Safety. An adult is there.</b> The big battery feeds only the helper converter, <b>through its 10 A fuse</b>, set to <b>8.0 V</b>. Battery in only when the dart lies ready, out before a hand goes to the dart. Glasses on. Faces 30 cm away, tail and leg swing right over the nose. The two bare ends never touch: the fuse is too big to protect thin wires, they get hot at once. Something gets warm or smells: battery out.</div>
<div class=p>{im('m1')}{im('m2')}{im('m3')}</div>
<ol><li><b>Motor on the table.</b> One of the two right-angle motors. Hang it in the motor gauge first: it does not fit? Stop, photo. Pen dot on the tab of the red wire. Cut both tabs to 2 mm, bend them flat, solder on two thin wires, <b>1.5 m long</b>, not thicker than 1.2 mm with their skin. They leave toward the round bump.</li>
<li><b>Cut both shaft ends: 4.5 mm stay on each side.</b> Hold the shaft in the pliers, never the motor. <b>This cannot be undone.</b> The real dart needs the same cut, so nothing is lost. Later the long wires are cut shorter for it.</li>
<li><b>Take off,</b> in this order: tape both drills to the body, not over the leg. Caps, six-sided pieces, leg. Tail cover, belly cover. Holder, card roll out of it. The rest stays, also the second card roll.</li>
<li><b>Motor in the holder,</b> shaft up. Touch the clips to the wires for a moment, again and again, until its flat sides look up. Holder in, one screw. Lay the wires side by side along the right wall, never crossed, and out of the empty square hole. Belly cover, tail cover. <b>Tape the wires to the tail,</b> so that a pull never reaches the motor.</li>
<li><b>Leg on again,</b> as in step 10 and 11 of the first evening. Rock the leg until each six-sided piece slips onto the shaft.</li>
<li><b>One short touch</b> with the dart in the hand, belly down: the leg must lift off the tail. It presses into the body? Let go at once, swap the two clips.</li>
<li><b>Now.</b> Dart on its back on a carpet on the floor, 40 cm free all round. <b>The tail goes up and over the nose and lands on the other side.</b> So lay half a metre of loose cable in a wide bow <b>beside</b> the dart, never under the leg, <b>no pull</b>. Red clip on one wire. <b>Hold the black clip against the other wire: it runs. Take it away: it stops.</b> Let go when the dart lies on its belly. Leg back: swap the clips.</li></ol>
<div class=s><b>Let go at once when the leg stands still for one second.</b> A blocked motor can round off the small six-sided piece. That one breaks first, and the plate has two spares. Stands still twice? Finished for today, that is a result. Also stop: meter over <b>120 mA</b> for a second, a white line in the plastic, a hot motor. After every 5 tries: does the leg wobble more than before?</div>
<p><b>Meter, if you like:</b> between red clip and wire, socket for mA. Free 20 to 27 mA (measured), blocked about 180 (measured), lifting about 70 (calculated). Afterwards the lead goes back to V.</p>
<table class=f><tr><th style="width:6%">Try</th><th style="width:20%">Ground: carpet, floor, grass</th><th style="width:16%">On belly? yes / no</th><th style="width:12%">Seconds</th><th style="width:13%">Highest mA</th><th>What you saw</th></tr>{''.join(f'<tr><td>{i}</td><td></td><td></td><td></td><td></td><td></td></tr>' for i in range(1, 7))}</table>
<p><b>We expect:</b> all 6, on every ground, 3 to 8 seconds. <b>Wrong are our sums if</b> it stays on its back with a leg that runs freely, or the motor stands still at once. From its side it will often not get up: that is known, do not count it.</p>
<h2>The film</h2><p>Phone low, from the side, 1 m away, sideways. Date card, the whole dart, <b>the cable and your hand with the clip in the picture</b>. One go, no cut, also a failed one. Caption, word for word: <b>"Plastic test model. One motor, power by cable, switched by hand."</b> Never write "it rights itself", and do not hide the cable.</p>"""
    f = HERE+"/_t.html"; open(f, "w").write(h); js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');await p.pdf({{path:'{HERE}/ONE_MOTOR.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
    subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f)
if __name__ == "__main__": pics() if "page" not in sys.argv else None; page()
