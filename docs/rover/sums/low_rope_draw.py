#!/usr/bin/env python3
"""../low_rope.png: before, the low hook, the sticks with shoes. To scale (mm of the launcher frame). Numbers from low_rope.json.   needs playwright with chromium"""
import json
import os
import re

H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(H + "/low_rope.json"))
IMG = re.search(r"data:image/png;base64,([^\"]+)", open(H + "/drawing_side.svg").read()).group(1)
RED, BLUE, GREEN, INK, WOOD, ORANGE = "#c0201c", "#1f5fa8", "#1b7a34", "#111", "#c39a5f", "#ff7a1a"
z = lambda v: -v
GROUND = -323


def t(x, y, s, c=INK, a="start", f=21, w=400):
    h = "".join(f'<tspan x="{x}" dy="{0 if i == 0 else f * 1.2:.0f}">{q}</tspan>' for i, q in enumerate(s.split("|")))
    return f'<text x="{x}" y="{y}" font-size="{f}" fill="{c}" text-anchor="{a}" font-weight="{w}">{h}</text>'


def arrow(x0, y0, x1, y1, c, w=7):
    return f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'


def scene(title, turn=0.0, about=(84, GROUND)):
    machine = (f'<g transform="rotate({turn} {about[0]} {z(about[1])})"><image x="-262" y="-236" width="504" height="412" opacity=".45" href="data:image/png;base64,{IMG}"/>'
               f'<rect x="-250" y="{z(-173)}" width="375" height="9" fill="#5b6b7a"/>'
               + "".join(f'<circle cx="{x}" cy="{z(GROUND + 55)}" r="55" fill="#d5dbe0" stroke="{INK}" stroke-width="4"/><path d="M{x} {z(GROUND + 55)}V{z(-178)}" stroke="#5b6b7a" stroke-width="8"/>' for x in (-216, 84)) + "@@</g>")
    return (f'<rect x="-290" y="-330" width="990" height="780" fill="#fff" stroke="#999" stroke-width="2"/>' + t(-270, -290, title, INK, f=30, w=700)
            + f'<path d="M-290 {z(GROUND)}H700" stroke="#8a6d3b" stroke-width="5"/>', machine)


def rope(points, c=RED):
    return f'<path d="M' + "L".join(f"{x} {z(y)}" for x, y in points) + f'" fill="none" stroke="{c}" stroke-width="4"/>'


T, F, A = R["tips_at_n"]["5"], R["friction"], R["allowed_two_thirds_n"]["5"]
n = lambda v: f"{v:.0f}"
drum, nose, far = (-244, -61), (237, 226), (690, 226 - 453 * 0.132)

a, m = scene("Now")
a += m.replace("@@", "") + rope([drum, nose, far]) + arrow(nose[0] + 90, z(214), nose[0] + 260, z(214 - 170 * .132), RED, 10) + t(330, -262, f"{n(T['now'])} N is enough|to tip a 5 kg rover", RED, w=700)
a += f'<path d="M250 {z(GROUND)}V{z(218)}" stroke="{BLUE}" stroke-width="3" stroke-dasharray="9 6"/>' + t(268, 40, "the pull is 55 cm|over the ground", BLUE)
a += f'<path d="M84 {z(GROUND)}l-13 24h26z" fill="{INK}"/>' + t(84, 380, "it tips over this wheel", INK, "middle")
a += t(-270, 425, f"Allowed (two thirds): {n(A['now'])} N", INK, w=700)

b, m = scene("A low hook in front: no")
f1, f2 = F["0.25"], F["0.15"]
b += m.replace("@@", "") + rope([drum, nose, (100, -148), (690, -230)]) + f'<circle cx="100" cy="{z(-148)}" r="10" fill="none" stroke="{INK}" stroke-width="6"/>'
b += arrow(300, z(-176), 470, z(-199), RED, 6) + t(300, 95, f"of 40 N from the winch|only {n(f1['at_the_dart_of_40_hook'])} to {n(f2['at_the_dart_of_40_hook'])} N arrive:|two sharp bends rub", RED, w=700)
b += arrow(215, z(260), 120, z(196), RED, 10) + t(290, -245, f"the rope pushes the sled BACK,|already at a pull of {n(f1['sled_pushed_back_at']['2']['hook'])} to {n(f2['sled_pushed_back_at']['2']['hook'] + 0.01)} N:|the winch would draw the springs", RED, w=700)
b += t(-270, 425, "And hands at the launcher after every shot.", INK, w=700)

c, m = scene("Two sticks with flat shoes: yes", 5.7)
stick = f'<path d="M-200 {z(-280)}H322" stroke="{WOOD}" stroke-width="20"/>'
c += m.replace("@@", stick)
c += f'<path d="M238 {z(GROUND)}h90l20 -20v-6h-14l-6 7l-90 -9z" fill="{ORANGE}" stroke="{INK}" stroke-width="2"/>'
c += rope([(-216, -30), (291, 208), (690, 208 - 399 * 0.132)]) + arrow(390, z(208 - 99 * .132), 560, z(208 - 269 * .132), RED, 10) + t(360, -240, "40 N, and it stands.|Tips only at " + n(T["sticks"]) + " N", GREEN, w=700)
c += arrow(284, z(GROUND) + 70, 284, z(GROUND) + 14, GREEN, 9) + t(312, 372, f"the shoes carry {n(R['on_sticks_n']['5']['40'])} N|(both together)", GREEN, w=700)
c += t(400, 215, "20 cm ahead of the|front wheels", BLUE) + f'<path d="M84 270H284M84 260v20M284 260v20" stroke="{BLUE}" stroke-width="3"/>'
c += t(-270, 400, "rear wheels 3 cm up,|then no further", INK, f=20) + t(-20, 425, f"Allowed: {n(A['sticks'])} N", INK, w=700)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2990 830" width="1495" height="415" font-family="Liberation Sans,Arial,sans-serif"><defs><marker id="a" viewBox="0 0 8 8" refX="5" refY="4" '
       f'markerWidth="3.2" markerHeight="3.2" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs><rect width="2990" height="830" fill="#fff"/>'
       + "".join(f'<svg x="{5 + 995 * i}" y="5" width="990" height="780" viewBox="-290 -330 990 780">{q}</svg>' for i, q in enumerate((a, b, c)))
       + t(1495, 815, "Calculated for a 5 kg rover, 30 cm between its axles, dart 4 m away. To scale. Nothing was built or pulled yet.", INK, "middle", 22) + "</svg>")

if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        x = "/opt/pw-browsers/chromium"
        br = p.chromium.launch(executable_path=x if os.path.exists(x) else None)
        q = br.new_page(viewport=dict(width=1495, height=415), device_scale_factor=1.5)
        q.set_content(f'<body style="margin:0">{svg}</body>')
        q.screenshot(path=H + "/../low_rope.png")
        br.close()
