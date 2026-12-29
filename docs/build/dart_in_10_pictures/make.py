"""DART_IN_10_PICTURES.pdf: the plastic dart (printed v37 set, kedge/out37) in ten large pictures for a phone.
   python make.py [picture numbers]      needs numpy trimesh manifold3d numba matplotlib shapely pillow"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../dart_one_evening"); sys.dont_write_bytecode = True
import numpy as np, trimesh
from PIL import Image, ImageDraw, ImageFont
from paths import M, arm, near, roll, SCR
from pictures import view, mv, arrow, flip, turn, corner, G, INS

NEW, NEW2, OLD, OLD2, DARK, CARD, RED = "#f08a24", "#f5c542", "#8d96a0", "#c9d1d9", "#3a3f45", "#c9a06a", "#d0021b"
W, H, PW, PH = 1080, 1920, 1040, 1250
DENTS = {"L": [(71.0, 32.0, 11.2)], "R": [(75.9, -14.0, 11.1), (71.0, -14.0, 11.1)]}      # where the dents are on the drill (mm)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
def font(s, b=True): return ImageFont.truetype(FONT % ("Bold" if b else "Regular"), s)
SH = ["coupler_L", "coupler_R"]; BODY = ["frame", "leg_carrier", "deck", "deck2"] + SH; CL = BODY + ["hatch", "cover_belly", "cover_top", "tail_plate"]
def P(c, *names): return [(M(n) if isinstance(n, str) else n, c) for n in names]
def A(a, b): return (arrow(a, b, 2.0), RED)

CHECK = {7: "Lid: flat face up, pushed fully forward.", 8: "Screw holes face you. Keep dart flat."}
def scenes():
    hs, tails, capL, capR = near(23, 0, -14), [near(155, 15, 3), near(155, -15, 3)], near(38, 24, 9), near(38, -24, 9)
    # number, words (at most 8), mistake (at most 8 words) or None, parts, camera (azimuth, height), NOSE label here (mm) or None
    # grey = already there, orange and yellow = goes on now, red = take away, red arrow = this way
    yield 1, "Red is support. Cut away from hands.", None, [(flip("frame"), OLD2), (flip("leg_carrier"), RED), (flip("jst_loop"), RED), (flip("jst_charge"), RED), (flip(hs), RED), (mv("drill_leg_L_auger", (0, 58, -12)), OLD2)], (65, 42), (8, 0, -8)
    yield 2, "One dent: left. Two dents: right.", "Write L and R on the pieces now.", "dents", None, None
    holes = [(mv(i, (0, 18 * np.sign(i.centroid[1]), 0) if i.centroid[0] < 60 and abs(i.centroid[1]) > 5 else (18, 0, 0) if i.centroid[0] > 100 else (0, 0, -18)), NEW) for i in INS]
    into = []
    for i in INS:
        c = i.bounds.mean(0); d = np.array((0, np.sign(c[1]), 0) if c[0] < 60 and abs(c[1]) > 5 else (1, 0, 0) if c[0] > 100 else (0, 0, -1), float)
        into.append((arrow(c + d * 40, c + d * 24, 1.3), RED))
    yield 3, "Brass 4 mm? Melt in. Else tape.", "Measure first. Melted brass stays for ever.", G("frame") + holes + into, (52, 16), (8, 0, -8)
    h = mv(flip("leg_carrier"), (0, 0, 52)); c = h.bounds.mean(0); card = roll(c[0], c[2] - 16.5); card.apply_translation((0, -58, 0))
    yield 4, "Belly up. Roll in holder. 8mm screw.", "No key for the screws? Find it first.", [(flip("frame"), OLD), (card, CARD), (h, NEW), (mv(flip(hs), (0, 0, 80)), DARK), A(c + (0, -48, 0), c + (0, -20, 0)), A((c[0] + 14, 0, c[2]), (c[0] + 14, 0, c[2] - 24))], (62, 26), (6, 0, 6)
    yield 5, "Turn over. Card roll, then both shafts.", None, G("frame") + [(roll(50, 26), CARD), (mv("coupler_L", (0, 34, 0)), NEW), (mv("coupler_R", (0, -34, 0)), NEW), A((50, 0, 90), (50, 0, 66)), A((50, 80, 11), (50, 62, 11)), A((50, -80, 11), (50, -62, 11))], (38, 38), (6, 0, 0)
    yield 6, "Drill catches? Photo. File red corners.", "One corner filed, one forgotten. Try both.", G("frame") + [(turn(M(n), 1, 24, [50, 23, 11]), OLD2) for n in arm("L")] + [(corner(1), RED), (corner(-1), RED)], (28, 34), (6, 0, 6)
    yield 7, "Orange tray, yellow tray, then lid.", None, G("frame", *SH) + [(mv("deck", (66, 0, -10)), NEW), (mv("deck2", (80, 0, 22)), NEW2), (mv("hatch", (4, 0, 34)), NEW), A((262, 0, -12), (232, 0, -12)), A((276, 0, 28), (246, 0, 28)), A((64, 0, 70), (64, 0, 48))], (48, 34), (6, 0, 0)
    yield 8, "Both covers in from tail. End plate.", None, G(*BODY, "hatch") + [(mv("cover_top", (60, 0, 28)), NEW), (mv("cover_belly", (48, 0, -34)), NEW2), (mv("tail_plate", (90, 0, 0)), NEW)] + [(mv(t, (112, 0, 0)), DARK) for t in tails] + [A((262, 0, 40), (232, 0, 40)), A((262, 0, -46), (232, 0, -46)), A((240, 30, 6), (214, 30, 6))], (58, 20), (6, 0, 0)
    side = []
    for s_, y, cap in (("L", 1, capL), ("R", -1, capR)):
        side += [(mv(n, (0, 22 * y, 0)), NEW2) for n in arm(s_)] + [(mv(f"leg_coupler_{s_}", (0, 46 * y, 0)), NEW), (mv(f"cap_{s_}", (0, 68 * y, 0)), NEW2), (mv(cap, (0, 90 * y, 0)), DARK), A((33, 104 * y, 14.5), (33, 90 * y, 14.5))]
    yield 9, "Long leg on. Then both sides.", "Too tight? Take a spare. No force.", G(*CL) + [(mv("righting_leg", (0, 0, 48)), NEW), A((95, 0, 96), (95, 0, 72))] + side, (22, 40), (-28, 0, 14)
    L = turn(M("righting_leg"), 1, -178, [33, 0, 14.5]); FR = [M(a) for a in CL + ["cap_L", "cap_R", "leg_coupler_L", "leg_coupler_R"]]; Z = [turn(M(n), 1, 49.75, [50, 0, 11]) for s_ in "LR" for n in arm(s_)]
    curve = [(-20 + 0, 0, 0)]
    yield 10, "Swing the orange parts by hand. Film.", None, [(m, OLD if i == 0 else OLD2) for i, m in enumerate(FR)] + [(L, NEW)] + [(m, NEW) for m in Z] + [(arrow((-95, 0, 34), (-95, 0, 66), 2.0), RED), (arrow((-95, 0, -6), (-95, 0, -38), 2.0), RED)], (64, 18), (166, 0, 30)

def wrap(d, text, f, wmax):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= wmax or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def dents():
    """both drills seen from the side that shows their dents"""
    out = Image.new("RGB", (PW, PH), "white"); d = ImageDraw.Draw(out)
    for k, (s, name) in enumerate((("L", "LEFT"), ("R", "RIGHT"))):
        C, to = view([(M(f"drill_leg_{s}_auger"), OLD2)], 90, 0, w=PW * 2, h=800, pad=3)
        im = Image.fromarray(np.uint8(np.clip(C, 0, 1) * 255)).resize((PW, 400), Image.LANCZOS); y = 120 + k * 560; out.paste(im, (0, y))
        d.text((20, y - 80), name, font=font(80), fill=RED)
        # red rings round the dents
        for q in DENTS[s]:
            cx, cy = (v / 2 for v in to(np.array(q))); d.ellipse((cx - 28, y + cy - 28, cx + 28, y + cy + 28), outline=RED, width=8)
    return out

def page(n, words, warn, parts, cam, nose=None, mistake=0):
    assert len(words.split()) + bool(nose) <= 8 and (not warn or len(warn.split()) <= 8), (n, words, warn)
    if parts == "dents": pic = dents()
    else:
        C, _ = view(parts, *cam, w=PW * 2, h=PH * 2, pad=4)
        pic = Image.fromarray(np.uint8(np.clip(C, 0, 1) * 255)).resize((PW, PH), Image.LANCZOS)
        if nose:
            x, y = (v / 2 for v in _(np.array(nose, float))); g = ImageDraw.Draw(pic); tag = "TAIL" if nose[0] > 100 else "NOSE"
            x = min(max(x, 90), PW - 90); y = min(y + 90, PH - 60); g.text((x, y), tag, font=font(58), fill="#1f4fbf", anchor="mm", stroke_width=10, stroke_fill="white")
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    d.ellipse((40, 40, 200, 200), fill="#111111"); d.text((120, 122), str(n), font=font(96), fill="white", anchor="mm")
    y = 60
    for l in wrap(d, words, font(68), 820): d.text((230, y), l, font=font(68), fill="#111111"); y += 82
    im.paste(pic, ((W - PW) // 2, 300))
    if warn:
        d.rounded_rectangle((30, 1600, W - 30, 1885), 36, fill=RED)
        d.text((80, 1640), f"MISTAKE {mistake} OF 5", font=font(48), fill="white")
        y = 1715
        for l in wrap(d, warn, font(66), 940): d.text((80, y), l, font=font(66), fill="white"); y += 78
    if n in CHECK:
        assert len(CHECK[n].split()) <= 8
        d.rounded_rectangle((30, 1600, W - 30, 1885), 36, fill="#1d2b3a"); d.text((80, 1640), "CHECK", font=font(48), fill="white"); y = 1715
        for l in wrap(d, CHECK[n], font(66), 940): d.text((80, y), l, font=font(66), fill="white"); y += 78
    return im

if __name__ == "__main__":
    want = [int(x) for x in sys.argv[1:]]; os.makedirs(HERE + "/_pages", exist_ok=True); pages = []
    k = 0
    for n, words, warn, parts, cam, nose in scenes():
        p = f"{HERE}/_pages/{n:02d}.png"; k += bool(warn)
        if not want or n in want: page(n, words, warn, parts, cam, nose, k).save(p); print(n, flush=True)
    pages = [Image.open(f"{HERE}/_pages/{i:02d}.png").convert("RGB") for i in range(1, 11)]
    pages[0].save(HERE + "/DART_IN_10_PICTURES.pdf", save_all=True, append_images=pages[1:], resolution=200, quality=82)
    print(os.path.getsize(HERE + "/DART_IN_10_PICTURES.pdf") // 1000, "kB")
