#!/usr/bin/env python3
"""The pictures of SLED.md, from the real shapes: launcher, clamp, dart. Board, bricks, bottles, box, scale and pegs are drawn simply.

    python testkit/sled/cad/pictures.py FOLDER [words]      FOLDER holds parts.json and parts.npz, made by docs/rover/sums/a_export.py (about 1 minute)

Needs the CAD Python (kedge/requirements.txt) and node with playwright. Launcher frame, mm."""
import json
import math
import os
import sys

import numpy as np

import clamp as C
import sums as S
from cad.lib import prim
from tools import stage_kit as sk
from PIL import Image, ImageDraw, ImageFont

SRC = os.path.abspath(sys.argv[1])
J = json.load(open(SRC + "/parts.json")); M = np.load(SRC + "/parts.npz")
IMG = os.path.join(C.SLED, "img")
KED = os.path.join(C.ROOT, "kedge", "out37")
COL = {"PLA": "#d8d0bf", "PPA-CF": "#585e66", "TPU": "#e2783c"}
SPEC = {"launch_dart": "#c44836", "base_jetson": "#467854", "motor_gearbox": "#aab0b6", "launch_spring": "#78828c", "frame_pcb": "#467854"}
ORANGE, CORD, ROPE, WOOD = "#f08a24", "#1f5fbf", "#d02020", "#d9b382"
YC = (S.DECK_Y0 + S.DECK_Y1) / 2
BT, GR = S.BT, S.GROUND
Y0, Y1 = YC - S.BOARD["wide"] / 2, YC + S.BOARD["wide"] / 2


def launcher(dz=0.0, springs="", dart=False):
    out = []
    for n, r in J["rows"].items():
        if n.startswith(("launch_line", "winch_line", "motor_shear", "motor_disc_s", "motor_wheel_p", "motor_white")): continue
        if n.startswith("launch_spring") and not n.startswith(tuple(f"launch_spring_{k}" for k in springs) or ("-",)): continue
        if n.startswith("launch_dart") and not dart: continue
        T = np.array(J["world"]["home"][n]); v = M[n + "|v"] @ T[:3, :3].T + T[:3, 3] + [0, 0, dz]
        out.append((n, (v, M[n + "|f"]), next((SPEC[k] for k in SPEC if n.startswith(k)), COL.get(r["material"], "#9aa4ae")), dict(edgeop=0.3)))
    return out


def tube(pts, r=2.0, name="cord", col=CORD):
    s = None
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d)
        if L < 1e-6: continue
        c = prim.cyl(r, L, seg=12) + prim.cyl(r * 1.02, 0.01).translate((0, 0, 0))
        t = math.degrees(math.acos(d[2] / L)); p = math.degrees(math.atan2(d[1], d[0]))
        c = c.rotate((0, t, 0)).rotate((0, 0, p)).translate(tuple(a))
        s = c if s is None else s + c
    return (name, s, col, dict(edges=False))


def clamp_parts(dz=0.0, cords=True, wedges=True):
    b = C.bar(); out = []
    for k, x in S.BAR.items():
        out.append(("bar_" + k, b.translate((x, 0, C.DECK_BOT + dz)), ORANGE, {}))
        if cords:
            for s in (-7.5, 7.5):
                zt = C.DECK_BOT - 4 + dz; e = 208.5
                out.append(tube([(x + s, YC, zt), (x + s, C.BAR_Y[1], zt), (x + s, C.BAR_Y[1] + 2, zt - 4), (x + s, Y1 + 9, BT), (x + s, Y1 + 9, BT - 14), (x + s, Y1 - 1, GR - 2), (x + s, Y0 + 1, GR - 2),
                                 (x + s, Y0 - 9, BT - 14), (x + s, Y0 - 9, BT), (x + s, C.BAR_Y[0] - 2, zt - 4), (x + s, C.BAR_Y[0], zt), (x + s, YC, zt)], 1.8, f"cord_{k}_{s}"))
        if wedges:
            w = C.wedge()
            for side in (1, -1):
                q = w.rotate((90, 0, 0)).translate((x - 25, 0, BT - 14)) if side < 0 else w.rotate((90, 0, 180)).translate((x + 25, 0, BT - 14))
                lo, hi = prim.bbox(q); q = q.translate((0, Y1 - lo[1] if side > 0 else Y0 - hi[1], 0))
                out.append((f"wedge_{k}_{side}", q, "#3aa05a", {}))
    if cords:
        for y in C.CORD_HOLE_Y:
            z = BT + 5
            out.append(tube([(S.BAR["front"] - 9, y, z), (S.BAR["front"] + 14, y, z), (S.BX1 - 2, y, BT + 2), (S.BX1 + 2, y, BT - 2), (S.BX1 + 2, y, GR), (S.BX1 - 4, y, GR - 2), (S.BX0 + 4, y, GR - 2),
                             (S.BX0 - 2, y, GR), (S.BX0 - 2, y, BT - 2), (S.BX0 + 2, y, BT + 2), (S.BAR["rear"] - 14, y, z), (S.BAR["rear"] + 9, y, z)], 1.8, f"cordlong_{y}"))
    return out


def board(): return ("board", prim.box(S.BX0, S.BX1, Y0, Y1, GR, BT), WOOD, {})
def ground(x0, x1, y0=-420, y1=560, z=GR - 4, col="#bcd3a2"): return ("ground", prim.box(x0, x1, y0, y1, z - 10, z), col, dict(edges=False))
def brick(x, y, z, rot=0): return ("brick", prim.cbox(230, 110, 76).rotate((0, 0, rot)).translate((x, y, z)), "#b5583f", {})
def bottle(x, y, z): return ("bottle", prim.cylX(48, 0, 260).translate((x, y, z + 48)) + prim.cylX(15, 255, 300).translate((x, y, z + 48)), "#8fc4e6", {})
def peg(x, y, z=GR): return ("peg", prim.cyl(12, 150, z=-60).translate((x, y, z)), "#8a6a44", {})


def scale(p, d):
    """a luggage scale hanging in the rope at p, along d"""
    s = prim.box(-55, 55, -22, 22, -16, 16) + prim.cylX(6, 55, 85) + prim.cylX(6, -85, -55); f = prim.box(-18, 38, -23.5, -21, -10, 10)
    e = -math.degrees(math.atan2(d[2], d[0]))
    return [("scale", s.rotate((0, e, 0)).translate(tuple(p)), "#2c3440", {}), ("scale_face", f.rotate((0, e, 0)).translate(tuple(p)), "#bfe6c8", {})]


def dart(x, z=GR - 4):
    D = json.load(open(KED + "/parts.json")); PP = {p["name"]: p for p in D["parts"]}; out = []
    for n, p in PP.items():
        if "lead" in n or "wire" in n: continue
        root = p.get("parent") or n; T = np.eye(4)
        if PP[root]["axis"]:
            a = math.radians(PP[root]["sgn"] * PP[root]["deg"][1]); T[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]; T[:3, 3] = PP[root]["pos"]
        d = np.load(f"{KED}/{n}.npz"); v = d["v"] @ T[:3, :3].T + T[:3, 3]
        v = v * [-1, -1, 1] + [x + 160, 140, z + 21]
        out.append(("dart_" + n, (v, d["f"]), p["color"] if isinstance(p["color"], str) else "#c44836", dict(edgeop=0.25)))
    return out


def rope(x, z): return tube([(195, 140, 226), S.NOSE + [0, 1.5, 0], (x, 140, z)], 1.6, "rope", ROPE)
F = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def shoot(name, meshes, labels, at, dist, az, el, w=1500, h=900, fov=22, size=34, bg="#ffffff"):
    fn = os.path.join(IMG, name + ".png"); v = sk.view(fn, at, dist, az, el, w=w, h=h, fov=fov, shadow=900)
    seen, ms = {}, []
    for m in meshes:
        k = seen.get(m[0], 0); seen[m[0]] = k + 1; ms.append((f"{m[0]}#{k}", *m[1:]))
    sk.shots(ms, [v], bg=bg)
    im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, size); boxes = []
    for text, p, (tx, ty) in labels:
        x, y = np.asarray(sk.project(v, [p])).reshape(-1)[:2]
        b = d.multiline_textbbox((tx, ty), text, font=f, spacing=4); b = (b[0] - 8, b[1] - 6, b[2] + 8, b[3] + 6)
        assert b[0] >= 0 and b[1] >= 0 and b[2] <= w and b[3] <= h, (name, text, b)
        assert all(b[2] < q[0] or q[2] < b[0] or b[3] < q[1] or q[3] < b[1] for q in boxes), (name, text, "overlaps")
        boxes.append(b); cx, cy = min(max(x, b[0]), b[2]), min(max(y, b[1]), b[3])
        d.line([(cx, cy), (x, y)], fill="black", width=3); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill="black")
        d.rectangle(b, fill="white", outline="black", width=2); d.multiline_text((tx, ty), text, font=f, fill="black", spacing=4)
    from PIL import ImageChops
    b = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox(); im = im.crop((max(0, b[0] - 8), max(0, b[1] - 8), min(w, b[2] + 8), min(h, b[3] + 8)))
    im.save(fn, optimize=True); print(fn, im.size)


def sled(**k): return launcher(**k) + clamp_parts() + [board()]


def p1():
    up = 150
    ms = launcher(dz=up) + clamp_parts() + [board()]
    for k, x in S.BAR.items():
        for y in S.USE[k]: ms.append(("way", prim.cyl(1.2, up + 6, z=C.DECK_BOT).translate((x, y, 0)), "#000000", dict(edges=False)))
    shoot("1_clamp", ms, [("7 small screws from above\ngo into the bars", (43.5, -73, C.DECK_BOT + 70), (1010, 420)), ("3 orange bars", (43.5, 175, C.DECK_BOT - 2), (1190, 545)),
                          ("cord round bar\nand board", (-27 - 7.5, Y0 - 9, BT - 8), (560, 790)), ("green wedge\nmakes it tight", (-175.5, Y0 - 5, BT - 9), (60, 760)),
                          ("cord round both ends:\nit cannot slide", (430, 6.5, BT + 2), (1090, 800))], (90, 30, -30), 2500, -62, 24, h=950)


def load(n=1): return [bottle(185, 0, BT), bottle(185, 105, BT)][:n]


def p2():
    x = S.BX1; z = BT - 9
    ms = sled() + [ground(-420, 1080)] + load(2) + [tube([(x, 57, z), (x + 130, 57, z)], 2, "pull", ROPE)] + scale((x + 215, 57, z), (1, 0, 0)) + [tube([(x + 300, 57, z), (x + 420, 57, z)], 2, "pull", ROPE)]
    shoot("2_needs", ms, [("water bottles\nas weight, tied on", (330, 0, BT + 90), (760, 130)), ("scale level,\nas low as the board", (x + 215, 40, z + 10), (1120, 300)), ("pull slowly by hand", (x + 400, 57, z), (1130, 640))],
          (330, 40, -60), 2900, -68, 14, h=760)


def p3():
    st = 25; dz = st; ms = []
    for m in sled():
        s = m[1]; ms.append((m[0], (s[0] + [0, 0, dz], s[1]) if isinstance(s, tuple) else s.translate((0, 0, dz)), *m[2:]))
    xf, xr = S.DECK_X[1] + 30.5, S.DECK_X[0] - 30.5
    for x in (xf, xr): ms.append(("stick", prim.cylY(st / 2, Y0 - 110, Y1 + 110).translate((x, 0, GR + st / 2)), "#8a6a44", {}))
    ms += [brick(xf + 72, Y0 - 62, GR, 90), brick(xf + 72, Y1 + 62, GR, 90)]
    ms.append(ground(-420, 1250, z=GR - 0.5, col="#d0d0cc"))
    a = np.array([232.4, 140, 230 + dz]); e = np.array([1150, 140, GR + 60]); d = (e - a) / np.linalg.norm(e - a); L = np.linalg.norm(e - a)
    ms.append(tube([(195, 140, 226 + dz), a, a + d * (L * 0.62 - 85)], 1.6, "rope", ROPE)); ms += scale(a + d * L * 0.62, d); ms.append(tube([a + d * (L * 0.62 + 85), e], 1.6, "rope2", ROPE))
    shoot("3_tips", ms, [("watch here: when does\nthe rear stick get loose?", (xr, Y0 - 100, GR + 20), (30, 560)), ("front stick: like\nthe front wheels", (xf, Y0 - 100, GR + 20), (470, 640)), ("brick", (xf + 100, Y0 - 90, GR + 60), (830, 650)),
                         ("the board's front end\ncatches it", (S.BX1 - 6, Y0 + 10, BT + dz), (1100, 640)), ("pull slowly at the scale", tuple(a + d * L * 0.62), (1020, 60))], (400, 40, 0), 2900, -75, 9, h=770)


def p4():
    xb = 1000; zb = GR - 4
    box = prim.box(xb, xb + 300, 0, 280, zb, zb + 150) - prim.box(xb + 10, xb + 290, 10, 270, zb + 10, zb + 200)
    a = S.NOSE + [0, 1.5, 0]; e = np.array([xb, 140, zb + 60]); d = (e - a) / np.linalg.norm(e - a); L = np.linalg.norm(e - a)
    ms = sled() + [ground(-420, 1400), ("box", box, "#c79a62", {}), peg(S.BX1 + 14, 0), peg(S.BX1 + 14, 113), tube([(195, 140, 226), a, a + d * (L * 0.7 - 85)], 1.6, "rope", ROPE), *scale(a + d * L * 0.7, d), tube([a + d * (L * 0.7 + 85), e], 1.6, "rope2", ROPE)]
    ms += [("bottle", prim.cyl(48, 230, z=0).translate((xb + 80 + 110 * i, 140, zb + 10)), "#8fc4e6", {}) for i in range(2)]
    for t in (0.25, 0.42): ms.append(("mark", prim.cbox(14, 8, 14).translate(tuple(a + d * L * t - [0, 0, 7])), "#f4d21f", {}))
    shoot("4_winch", ms, [("two pegs: the board\ncannot move", (S.BX1 + 14, 0, GR + 80), (520, 690)), ("tape marks, 1 m apart\n(rope drawn shorter)", tuple(a + d * L * 0.42), (640, 40)), ("scale", tuple(a + d * L * 0.7 + [0, 0, 20]), (1080, 190)), ("box with bottles", (xb + 200, 0, zb + 130), (1140, 700))],
          (470, 60, -10), 3250, -66, 14, h=800)


def p5():
    xd = 900
    ms = sled() + [ground(-420, 1300)] + [brick(210, 5, BT, 90), brick(340, 5, BT, 90), peg(S.BX1 + 14, 0), peg(S.BX1 + 14, 113)] + dart(xd) + [rope(xd + 4, GR + 14), ("ruler", prim.box(xd - 60, xd + 240, 215, 245, GR - 4, GR + 2), "#f4d21f", {})]
    shoot("5_anchor", ms, [("heavy, against two pegs:\nit cannot move", (340, -10, BT + 76), (480, 700)), ("dart drilled in:\nit has to give way first", (xd + 90, 130, GR + 20), (1040, 690)), ("ruler beside it,\nthe phone films both", (xd + 200, 230, GR + 2), (1080, 330))] , (400, 60, -10), 2950, -66, 16, h=830)


def p6():
    xd = 1000; ms = []; up = 95
    for m in sled() + load(1):
        s = m[1]; ms.append((m[0], (s[0] + [0, 0, up], s[1]) if isinstance(s, tuple) else s.translate((0, 0, up)), *m[2:]))
    sk8 = prim.box(-270, 420, YC - 100, YC + 100, GR + up - 14, GR + up - 3); ms.append(("skate", sk8, "#7a4b8a", {}))
    for x in (-120, 270):
        ms.append(("axle", prim.cylY(8, YC - 85, YC + 85).translate((x, 0, GR + 27)) + prim.box(x - 25, x + 25, YC - 25, YC + 25, GR + 27, GR + up - 13), "#8a9096", {}))
        for y in (YC - 98, YC + 62): ms.append(("wheel", prim.cylY(27, y, y + 36).translate((x, 0, GR + 27)), "#e8e2c8", {}))
    for x in (-230, 390): ms.append(tube([(x, Y0 - 3, BT + up + 3), (x, Y1 + 3, BT + up + 3), (x, Y1 + 3, GR + up - 6), (x, YC + 100, GR + up - 17), (x, YC - 100, GR + up - 17), (x, Y0 - 3, GR + up - 6), (x, Y0 - 3, BT + up + 3)], 2.4, "tie"))
    ms += [ground(-420, 1350, z=GR)] + dart(xd, z=GR) + [tube([(195, 140, 226 + up), S.NOSE + [0, 1.5, up], (xd + 4, 140, GR + 18)], 1.6, "rope", ROPE)]
    shoot("6_whole", ms, [("the same board, tied\non a skateboard or wagon", (-230, Y0 - 3, BT + up - 8), (40, 720)), ("weight", (300, 0, BT + up + 90), (690, 210)), ("dart in the soil", (xd + 90, 130, GR + 25), (1150, 690)), ("tape on the ground:\ndoes it move?", (270, Y0 - 120, GR), (620, 720))], (400, 60, 20), 3050, -66, 14, h=830)


def p7():
    ms = sled(springs="r", dart=True) + [ground(-420, 1050)] + [bottle(185, -10, BT)]
    q = J["world"]["home"]
    shoot("7_spring", ms, [("only ONE spring", tuple(np.mean([(M[n + "|v"] @ np.array(q[n])[:3, :3].T + np.array(q[n])[:3, 3]).mean(0) for n in J["rows"] if n.startswith("launch_spring_r")], axis=0)), (420, 60)), ("dart, tied to the rope", (150, 140, 200), (960, 60)), ("nobody in front:\n15 m long, 10 m wide", (900, 60, GR - 3), (1080, 620)), ("everybody behind", (-400, 0, GR - 3), (40, 760))], (230, 40, -10), 2450, -62, 18, h=850)


if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    for k, f in list(globals().items()):
        if len(k) == 2 and k[0] == "p" and k[1].isdigit() and (len(sys.argv) < 3 or k in sys.argv[2:]): f()
