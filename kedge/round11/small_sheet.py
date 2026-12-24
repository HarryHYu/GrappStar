"""Round 11: the one page sheet for the small plate.  kedge/.venv/bin/python kedge/round11/small_sheet.py"""
import os, sys, numpy as np, trimesh, manifold3d as m3
from multiprocessing import Pool
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); sys.path.insert(0, K); os.chdir(K)
from round11 import shapes as S, draw as D, small_plate as SP
from reportlab.pdfgen import canvas; from reportlab.lib.units import mm; from reportlab.lib.utils import simpleSplit, ImageReader; from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont
F = "/usr/share/fonts/truetype/liberation/LiberationSans-"; [pdfmetrics.registerFont(TTFont(a, F + b + ".ttf")) for a, b in (("A", "Regular"), ("B", "Bold"))]
OR, YE, GR, BL, RE, WH, CE = "#f0932b", "#f2c200", "#8a93a3", "#a9c7e8", "#c0392b", "#f7f7f2", "#7fb77e"
ld = lambda n: trimesh.load(f"{H}/small/{n}.stl")
def pieces():
    bxs, q = S.test_box(); xf = q["xr"] + .8; cy = lambda r, a, b, n=72: SP.back(m3.Manifold.cylinder(b - a, r, r, n).rotate((0, 90, 0)).translate((a, 0, S.ZC)))
    xb = xf - (S.BR["leg"] - S.SQ + S.BR["leaf"] + S.BR["ridge"]); spring = trimesh.util.concatenate([SP.back(m3.Manifold.revolve(m3.CrossSection.circle(.35, 12).translate((r, 0)), 40).rotate((0, 90, 0)).translate((x, 0, S.ZC))) for x, r in ((57.9, 4.1), (58.6, 3.9), (59.4, 3.4), (60.5, 2.3))])
    return dict(box=SP.tm(bxs, "sb"), cell=trimesh.util.concatenate([cy(9.33, 61, 97.15)]), btn=cy(3, 97.15, 97.87), wash=SP.tm(S.disc(97.15), "sd"), plate=cy(4.5, xb - .5, xb), bridge=SP.tm(S.bridge(xf, S.SQ), "sr"), spring=spring, collar=SP.tm(S.collar(61.0), "sco"))
def go(k):
    if k in "abcd":
        p = pieces(); mv = lambda n, x=0, z=0: p[n].copy().apply_translation([x, 0, z])
        if k == "a": return D.shade([(p["box"], BL), (mv("spring", -13, 27), GR), (mv("collar", -8, 27), OR), (mv("cell", 0, 27), CE), (mv("btn", 0, 27), WH), (mv("wash", 3.5, 27), OR), (mv("plate", 6.5, 27), GR), (mv("bridge", 12, 27), OR)], (-52, 24), (1000, 760))
        if k == "b": return D.shade([(p["box"], BL), (p["spring"], GR), (p["collar"], OR), (p["cell"], CE), (p["btn"], WH), (p["wash"], OR), (p["plate"], GR), (p["bridge"], OR)], (-90, 0), (1000, 480), cut=("y", 0.02), keep=1)
    if k == "c": p = pieces(); return D.shade([(p["cell"], CE), (p["btn"], WH), (p["wash"], OR)], (28, 22), (800, 700), box=((84, -10, -20), (98, 10, 1)))
    if k == "d": return D.shade([(ld("_key_dart"), YE), (ld("_loop_dart"), RE)], (38, 38), (900, 700))
    if k in "ef":
        b = ((150, -21, -21), (166, 21, 21)); it = [(ld("_cover_dart"), "#5f6876"), (SP.back(SP.part("frame") ^ SP.box(146, 170, -30, 30, -30, 30)), GR), (SP.back(SP.part("cover_belly") ^ SP.box(146, 170, -30, 30, -30, 30)), BL), (SP.back(SP.sockets(2)), WH), (SP.back(SP.sockets(3)), WH)]
        return D.shade(it + ([(ld("_key_dart"), YE), (ld("_loop_dart"), RE)] if k == "f" else []), (14, 6), (820, 760), box=((150, -15, -21), (166, 15, 5)))
    if k == "g":
        n = SP.back(SP.part("nose")); fr = SP.back(SP.part("frame") ^ SP.box(0, 32, -30, 30, -30, 30)); d = SP.tm(S.lens_dummy(), "sdu"); return D.shade([(n, "#d8d8d8"), (fr, GR), (d, OR)], (-62, 14), (900, 700), cut=("y", 0.02), keep=1)
if __name__ == "__main__":
    with Pool(4) as p: IM = dict(zip("abcdefg", p.map(go, "abcdefg", chunksize=1)))
    pdf = K + "/pack_v39/print_now/TRY_TODAY_small_plate.pdf"; c = canvas.Canvas(pdf, pagesize=(210 * mm, 297 * mm)); c.setTitle("Small plate to try today")
    def pic(k, x, y, w):
        im = IM[k]; m = (im < .995).any(2); r, q = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); im = im[max(r[0] - 6, 0):r[-1] + 7, max(q[0] - 6, 0):q[-1] + 7]; h = w * im.shape[0] / im.shape[1]
        c.drawImage(ImageReader(Image.fromarray((im * 255).astype(np.uint8))), x * mm, (y - h) * mm, w * mm, h * mm); return h
    def txt(x, y, w, T, size=9.2, lead=4.15):
        for l in T:
            fo = "B" if l[0] == "*" else "A"; l = l.lstrip("*"); ind = 4 if l[1:3] == ". " else 0; c.setFont(fo, size)
            for i, q in enumerate(simpleSplit(l, fo, size, (w - ind) * mm)): c.drawString((x + (ind if i else 0)) * mm, y * mm, q); y -= lead
            y -= .5
        return y
    def lab(x, y, t, px, py): c.setLineWidth(.5); c.setFont("A", 8); w = pdfmetrics.stringWidth(t, "A", 8) / mm; c.drawString(x * mm, y * mm, t); c.line((x + (w + .8 if px > x + w else -.8 if px < x else w / 2)) * mm, (y + (1 if px > x + w or px < x else (-.8 if py < y else 3))) * mm, px * mm, py * mm); c.circle(px * mm, py * mm, .45 * mm, fill=1)
    txt(14, 285, 180, ["*Small plate: try it on your plastic test dart. No battery cell anywhere"], 14)
    txt(14, 278, 184, ["Two files in the print folder, 06 and 07: hard pieces with the dummy cell (PLA, about 58 minutes, 23 g) and soft pieces (TPU, 26 minutes, 4 g). Open each as a project, change nothing: all settings are inside. No need to wait for your five measurements. All calculated, nothing printed yet: please write down what does not fit."])
    c.setLineWidth(.4); [c.line(14 * mm, y * mm, 196 * mm, y * mm) for y in (267.5, 177, 109.5)]
    # 1
    txt(14, 262.5, 180, ["*1. The open box, with the soft bridge. Use the printed DUMMY, never a real battery cell"], 11); pic("a", 14, 256, 60); pic("b", 14, 206.5, 58)
    lab(16, 257.5, "battery spring", 18.5, 249); lab(56, 257.5, "soft bridge", 71, 238); lab(14, 178.6, "nose end: hard wall", 19.4, 184); lab(52, 178.6, "bridge, squeezed", 68, 189)
    txt(88, 257.5, 108, ["*NO REAL CELL in this open box. A bare cell can short here: the spring or a slipped tool touches its button and its rim together. It turns red hot in seconds. No dummy printed? Leave part 1 out.",
      "Why the box: at a landing the cells flew off their rear contact. Now the cell sits against a hard wall at the nose end, and the soft bridge pushes the metal plate after it, so the contact stays closed.",
      "1. Battery spring into the round pocket (none? one from a dead torch), the soft collar over its thin end: the end stands through the 6 mm hole. It does not? Tell me, do not cut. Bridge into the pocket at the other end, its two legs to the wall.", "2. Flat metal plate on the bridge, between its raised edges. None? Card.", "3. A soft ring on the dummy's button.",
      "4. The dummy's button end first: push against the plate, then press the flat end down in front of the spring.",
      "5. Out again: push it up with a finger through the window in the floor.",
      "*Right when", "a. the flat end touches the wall. A gap? Tell me how wide it is.", "b. you push the dummy 0.5 mm to the button end and it comes back by itself, ten times out of ten. Loose? A slip of card under the bridge's two legs, then tell me."], 8.8, 3.85)
    # 2
    txt(14, 172, 80, ["*2. The soft ring"], 11); pic("c", 14, 168, 31)
    txt(48, 166, 50, ["Thin, with one corner. Later one goes on the button of each cell. It covers the rim, because the rim is minus. The corner points up, to the side where the battery board is. One of the three is a spare."], 8.8, 3.85)
    txt(14, 136, 84, ["*Right when", "the button stands through the hole and a little above the ring: lay a strip of card on the button (nothing metal), you see light over the ring.", "Try it on the dummy. On a real cell only later, in the strong black dart: brown tape ring first, soft ring on top."], 8.8, 3.85)
    # 3
    txt(108, 172, 88, ["*3. The soft dummy for the camera's place"], 11); pic("g", 108, 168, 31.5); lab(147, 163, "dummy (orange)", 118, 155)
    txt(147, 157, 49, ["A soft block with a round knob. It closes the hole in the nose for the first throws: no earth goes in, nothing hits the lens."], 8.8, 3.85)
    txt(108, 132, 88, ["No soft nose printed yet? Leave this out. Pull the soft nose off. Knob first into the nose, open end to the body, nose back on. The camera stays at home.", "*Right when", "the nose snaps on as before, and you can not push the knob in more than a millimetre."], 8.8, 3.85)
    # 4
    txt(14, 105, 180, ["*4. The key for the ON plug, and the new tail cover"], 11); pic("d", 16, 100, 40); lab(56, 96, "wire loop", 41, 85)
    pic("e", 14, 62, 36); pic("f", 54, 62, 36); lab(14, 64.5, "slot, beside the small socket", 40.5, 39); lab(58, 64.5, "key pushed in", 72, 41)
    txt(98, 100, 99, ["Why: the ON plug is small enough to go into the charge socket beside it. There it would short a bare cell. With this key it stops before it gets in.",
      "*NO CELLS in the dart for this, not now and not later: this is the plastic dart, also with the new cover on.", "1. Put the new tail cover on your test dart, keep the old one. Its opening has a slot beside the small socket.", "2. Cut the ON plug's wire loop once. One end goes under the crossbar in the middle of the key, one over it. Heat shrink on, solder the ends together behind it (an adult is there), shrink. Then the key can not come off.",
      "3. Push it in: the plug into the small socket, the thin finger into the slot, the big block over the charge socket.", "*Right when", "a. it goes in by hand until the plug clicks, and comes out when you pull the key. Tight? A few strokes with a file on the flat side of the finger, not on its end. The finger is thin (1.2 mm): bent or broken, throw the key away, take the second one.",
      "b. at the charge socket it stops, turned any way, before the plug goes in. Only with the NEW cover: on the old one it can get in. It goes in there? Do not use it, tell me.", "No sockets yet? Try only finger and block. Ready: old cover back on, the cover marked TEST and the keys into a bag."], 8.8, 3.85)
    c.setFont("A", 8); c.drawString(14 * mm, 6 * mm, "The box, the new cover and both dummies are for trying. The real dart gets the wall and the pocket built in."); c.save(); print(pdf)
