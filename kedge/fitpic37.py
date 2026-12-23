"""The fit test's plate with plain words on it: what each piece checks on the dart (PACK/pictures/1_dart_fit_test_PLA_names.jpg).
.venv/bin/python fitpic37.py PACK"""
import sys, os
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "base"))
from tools import stage_kit as K
from PIL import Image, ImageDraw, ImageFont
PK = sys.argv[1]; fn = f"{PK}/pictures/1_dart_fit_test_PLA_names.jpg"
HOLE, PUSH, TOOL = "#8fb7dd", "#e58a2e", "#e4e4e4"
W = {"coupon_motor_gauge": ("motor pocket", HOLE), "coupon_bar_A_B_C": ("hinges and brass inserts", HOLE), "coupon_bar_B_C_vertical": ("drill hinge and inserts", HOLE),
     "coupon_bar_D_well": ("leg motor holder", HOLE), "coupon_bar_D_can_tube": ("tube for the drill motor", HOLE), "coupon_bar_E_tray": ("rail for the trays", HOLE), "coupon_bar_E_hook": ("rail for the covers", HOLE),
     "coupon_bar_H_press": ("motor shaft, capacitor", HOLE), "coupon_bar_M_socket": ("plug socket", HOLE), "coupon_bar_J_snug": ("leg shaft", HOLE), "coupon_wall_K_lead_grip": ("wire slots", HOLE),
     "coupon_F_spigot_1": ("nose click 1", HOLE), "coupon_F_spigot_2": ("nose click 2", HOLE), "coupon_F_spigot_3": ("nose click 3", HOLE), "coupon_G_stub_1": ("drill lock", HOLE), "coupon_G_stub_2": ("drill lock", HOLE),
     "coupon_G_ring_1": ("ring for drill lock", PUSH), "coupon_G_ring_2": ("ring for drill lock", PUSH), "coupon_pin_D9": ("hinge pin", PUSH), "coupon_pin_D6": ("leg pin", PUSH), "coupon_plug_12x10": ("block", PUSH),
     "coupon_strip_1p2": ("strip (a tray)", PUSH), "coupon_hook": ("hook (a cover)", PUSH), "coupon_nut_gauge_L": ("tool", TOOL), "coupon_nut_gauge_R": ("tool", TOOL), "coupon_insert_wrench": ("tool", TOOL),
     "coupon_line_threader_1": ("tool", TOOL), "coupon_line_threader_2": ("tool", TOOL), "coupon_paperclip_former": ("tool", TOOL), "coupon_tray_rack_1": ("tool", TOOL), "coupon_tray_rack_2": ("tool", TOOL)}
s = trimesh.load(f"{PK}/1_dart_fit_test_PLA.3mf"); ms = []
for n in s.graph.nodes_geometry:
    T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); assert g in W, g; ms.append((g, m))
w, h = 1800, 1560
v = K.view(fn, (114, 82, 0), 620, -90, 66, w=w, h=h, shadow=180)
bed = trimesh.creation.box((250, 200, 1)); bed.apply_translation([114, 86, -0.55])
K.shots([("bed", (np.asarray(bed.vertices, float), np.asarray(bed.faces)), "#f7f7f4", dict(edges=False))] + [(n, (np.asarray(m.vertices, float), np.asarray(m.faces)), W[n][1]) for n, m in ms], [v])
im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", z); f = F(25); done = []
for n, m in sorted(ms, key=lambda q: (q[1].bounds[0][1], q[1].bounds[0][0])):
    lo, hi = m.bounds; x, y = K.project(v, [((lo[0] + hi[0]) / 2, lo[1], 0.0)])[0]; q = d.textbbox((0, 0), W[n][0], font=f, anchor="mm"); hw = (q[2] - q[0]) / 2 + 6; x = min(max(x, hw + 4), w - hw - 4); y += 19
    if n == "coupon_motor_gauge": y -= 62                                # on the tower itself
    while any(abs(x - x2) < hw + h2 + 3 and abs(y - y2) < 31 for x2, y2, h2 in done): y += 3
    done.append((x, y, hw)); d.rectangle((x - hw, y - 15, x + hw, y + 15), fill="white", outline="black"); d.text((x, y), W[n][0], font=f, fill="black", anchor="mm")
im.save(fn, quality=92); K.trim(fn); im = Image.open(fn).convert("RGB"); w, h = im.size
o = Image.new("RGB", (w, h + 70), "white"); o.paste(im, (0, 70)); d = ImageDraw.Draw(o); x = 20
for c, t in ((HOLE, "blue = copy of a spot on the dart, most in 3 sizes"), (PUSH, "orange = goes in or on a blue one"), (TOOL, "grey = tools for later")):
    d.rectangle((x, 22, x + 34, 52), fill=c, outline="black"); d.text((x + 44, 37), t, font=F(24), fill="black", anchor="lm"); x += 44 + d.textlength(t, font=F(24)) + 34
o.save(fn, quality=92); print(fn, o.size, x)
