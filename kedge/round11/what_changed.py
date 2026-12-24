"""One page for the student: which parts of the plastic test dart stay in use, which are printed again, what is new.   kedge/.venv/bin/python kedge/round11/what_changed.py
The three groups are not typed by hand: every part of round 9 (pack_v37, the dart he has) is compared with round 11 (pack_v39); the page stops when a part changes its group."""
import os, sys, numpy as np, trimesh
from multiprocessing import Pool
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); sys.path.insert(0, K); os.chdir(K)
from round11 import draw as D, small_plate as SP
from reportlab.pdfgen import canvas; from reportlab.lib.units import mm; from reportlab.lib.utils import simpleSplit, ImageReader; from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont
F = "/usr/share/fonts/truetype/liberation/LiberationSans-"; [pdfmetrics.registerFont(TTFont(a, F + b + ".ttf")) for a, b in (("A", "Regular"), ("B", "Bold"))]
GREEN, GREY, ORANGE, BLUE, CL = "#5fae5f", "#aab0ba", "#f0932b", "#4a90d9", "#7fb77e"
SOFT = {"nose", "cell_pad_1", "cell_pad_2"}
SAME = {"cap_L", "cap_R", "coupler_L", "coupler_R", "deck2", "hatch", "leg_carrier", "leg_coupler_L", "leg_coupler_R"}
CHANGED = {"frame", "cover_belly", "cover_top", "deck", "drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger", "righting_leg", "tail_plate"}
NEW = {"contact_bridge", "spring_collar", "cell_ring_1", "cell_ring_2", "on_key", "camera_dummy"}
def groups():
    N = {f[:-4] for f in os.listdir("pack_v39") if f.endswith(".stl")}; same, ch, new = set(), set(), set()
    for n in N:
        if not os.path.exists(f"pack_v37/{n}.stl"): new.add(n); continue
        a, b = trimesh.load(f"pack_v37/{n}.stl"), trimesh.load(f"pack_v39/{n}.stl")
        (same if len(a.faces) == len(b.faces) and abs(a.volume - b.volume) < .01 and np.allclose(a.bounds, b.bounds, atol=.005) and abs(a.area - b.area) < .05 else ch).add(n)
    assert same == SOFT | SAME and ch == CHANGED and new == NEW, ("a part changed its group: change the page", same ^ (SOFT | SAME), ch ^ CHANGED, new ^ NEW)
def P(o, n, b=None):
    z = np.load(f"{o}/{n}.npz"); t = trimesh.Trimesh(z["v"], z["f"], process=True); return SP.back(SP.mf(t) ^ SP.box(*b)) if b else t
def go(k):
    if k == "plate":
        s = trimesh.load("pack_v37/3_dart_test_build_PLA.3mf"); it = []
        for n in s.graph.nodes_geometry:
            T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); q = n.replace("_spare_1", "_L").replace("_spare_2", "_L"); it.append((m, GREY if q in SAME else ORANGE if q in CHANGED else GREEN))
        return D.shade(it, (-90, 58), (1500, 1050))
    o = "out37" if k[-1] == "1" else "out39"
    if k[0] == "d": return D.shade([(P(o, "drill_leg_L_auger"), "#b8bec8" if o == "out37" else ORANGE)], (-90, 20), (1000, 330))
    if k[0] == "b":
        B = (52, 146, -14, 14, -21, 1.5); c1 = "#b8bec8" if o == "out37" else ORANGE; ex = [("contact_bridge", BLUE), ("spring_collar", BLUE), ("cell_ring_1", BLUE), ("cell_ring_2", BLUE)] if o == "out39" else []
        return D.shade([(P(o, "frame", B), c1)] + [(P(o, n), q) for n, q in [("cell_1", CL), ("cell_2", "#9fcf8f"), ("contacts_front_spring", "#555555"), ("contacts_rear_plate", "#222222")] + ex], (-90, 0), (1500, 420), cut=("y", .02), box=((52, -13, -21), (146, 13, 1.5)))
    if k[0] == "t": return D.shade([(P(o, "tail_plate"), "#b8bec8" if o == "out37" else ORANGE)], (12, 8), (700, 700))
    if k == "new2":
        x = 0; it = []
        for n in ("contact_bridge", "spring_collar", "cell_ring_1", "on_key", "camera_dummy"):
            m = trimesh.load(f"pack_v39/{n}.stl"); m.apply_translation(-m.bounds[0]); m.apply_translation((x, 0, 0)); x += m.extents[0] + 9; it.append((m, BLUE))
        return D.shade(it, (-70, 38), (1300, 480))
if __name__ == "__main__":
    groups(); J = ["plate", "d1", "d2", "b1", "b2", "t1", "t2", "new2"]
    with Pool(2) as p: IM = dict(zip(J, p.map(go, J, chunksize=1)))
    pdf = "pack_v39/KEDGE_round11_what_changed.pdf"; c = canvas.Canvas(pdf, pagesize=(210 * mm, 297 * mm), invariant=1); c.setTitle("What changed since the parts in your hands")
    def pic(k, x, y, w):
        im = IM[k]; m = (im < .995).any(2); r, q = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); im = im[max(r[0] - 6, 0):r[-1] + 7, max(q[0] - 6, 0):q[-1] + 7]; h = w * im.shape[0] / im.shape[1]
        c.drawImage(ImageReader(Image.fromarray((im * 255).astype(np.uint8))), x * mm, (y - h) * mm, w * mm, h * mm); return y - h
    def txt(x, y, w, T, size=9, lead=4):
        for l in T:
            fo = "B" if l[0] == "*" else "A"; l = l.lstrip("*"); c.setFont(fo, size)
            for q in simpleSplit(l, fo, size, w * mm): c.drawString(x * mm, y * mm, q); y -= lead
            y -= .6
        return y
    def key(x, y, col): c.setFillColor(col); c.rect(x * mm, y * mm, 4 * mm, 3 * mm, stroke=1, fill=1); c.setFillColor("#000000")
    txt(14, 284, 182, ["*What changed since the parts in your hands"], 15)
    txt(14, 277, 182, ["You have the plastic test dart. The strong dart is printed new, in black plastic. Your plastic dart stays the one for trying out: keep it whole, and never put a battery cell in it. Everything new is calculated only, nobody has printed it yet."])
    y0 = pic("plate", 14, 266, 98); txt(14, y0 - 3.5, 98, ["The big plate you printed, seen from the front."], 8)
    x, w = 118, 79
    key(x, 262, GREEN); y = txt(x + 6, 262.3, w - 6, ["*Keep and use for the strong dart"])
    y = txt(x, y, w, ["Tools: motor gauge, two nut gauges, two tray racks, block with the slit, small round post, rope needles.", "Soft parts, if you have printed them: nose and two battery clamps. Same file, same plastic.", "All motors, boards, screws, inserts and nuts. For the drills take fresh paperclips."])
    key(x, y - 2.3, GREY); y = txt(x + 6, y - 2, w - 6, ["*Same shape, printed again in the strong plastic"])
    y = txt(x, y, w, ["Two hinge caps, two round shafts, the small six-sided pieces, holder of the leg motor, upper tray: black. Lid: clear. They go together just as you know it."])
    key(x, y - 2.3, ORANGE); y = txt(x + 6, y - 2, w - 6, ["*New shape, printed again"])
    y = txt(x, y, w, ["Body, drills, drill arms, leg, lower tray, tail cover: black. Both long covers: clear.", "The old ones stay on the plastic dart. **Do not mix:** new drills do not fit the old body.".replace("**", "")])
    y = min(y, y0 - 9); c.setLineWidth(.6); c.line(14 * mm, y * mm, 196 * mm, y * mm); y -= 5
    txt(14, y, 182, ["*What is different, old on the left, new on the right"], 11); y -= 4
    def row(a, b, y, w1, T, gap=4):
        e = min(pic(a, 14, y, w1), pic(b, 14 + w1 + gap, y, w1)); f = txt(14 + 2 * w1 + 2 * gap + 2, y - 3, 182 - 2 * w1 - 2 * gap - 2, T); return min(e, f) - 3.5
    y = row("d1", "d2", y, 50, ["*Drills", "The thread is thinner (13 mm across, it was 16), and they are 4 mm longer. Their thick end is thicker, and two long tongues of the arm now reach into it, beside the motor. Black plastic for real pulls."])
    c.setFont("B", 9); c.drawString(14 * mm, (y - 1) * mm, "Body, the battery bay, cut down the middle. The nose is on the left. Above old, below new"); y = pic("b1", 14, y - 3, 105) - 2; e = pic("b2", 14, y, 105)
    f = txt(124, y + 21, 72, ["The front cell (green) now stands against a hard wall, and the spring sits in a round pocket in that wall. Behind the rear plate a soft bridge (blue) pushes both cells forward. So a hard landing should not open the contact.", "A thin soft ring (blue) lies over the button end of each cell."]); y = min(e, f) - 4
    y = row("t1", "t2", y, 26, ["*Tail cover", "One more slot beside the small socket. The key of the ON plug needs it: so the plug fits only where it belongs.", "*Small changes you hardly see", "Slopes on the two rear corners of the body, so you need not file them. A little more room for the covers, the lower tray and the leg's six-sided holes. Higher ceilings over the motors: less support to pick out."])
    c.line(14 * mm, y * mm, 196 * mm, y * mm); y -= 5; key(14, y - .3, BLUE); txt(20, y, 176, ["*Completely new small parts"], 11); y -= 3
    e = pic("new2", 14, y, 84); f = txt(104, y - 2, 92, ["From left: soft bridge, soft collar for the battery spring, soft ring (one on each cell's button), key of the ON plug, soft dummy for the camera's place.", "*What now?", "1. Print the small plate and try it on your plastic dart (folder print_now, one page sheet). It has these parts and a new tail cover.", "2. Send the five sizes of your plastic parts. Then the black parts get their final sizes. Do not print them before."])
    print("lowest", round(min(e, f), 1)); assert min(e, f) > 8; c.save(); print("wrote", pdf)
