"""Sketch for part 5.7 of ROVER_FIT.md: ../low_eye.svg. To scale, launcher frame, mm. Numbers: low_eye.json"""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); P = re.search(r"data:image/png;base64,([^\"]+)", open(H + "/drawing_side.svg").read()).group(1)
RED, BL, INK = "#c0392b", "#2b6cb0", "#111"; z = lambda v: -v
t = lambda x, y, s, c=INK, a="start", w=400, f=13: f'<text x="{x}" y="{y}" font-size="{f}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-300 -262 760 456" width="760" height="456" font-family="Arial,\'Liberation Sans\',sans-serif"><rect x="-300" y="-262" width="760" height="456" fill="#fff"/>',
     f'<defs><marker id="r" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="context-stroke"/></marker></defs>',
     f'<image x="-262" y="-236" width="504" height="412" opacity=".38" href="data:image/png;base64,{P}"/>',
     f'<rect x="-275" y="{z(-173)}" width="400" height="7" fill="#8ea3b5"/>',
     f'<rect x="-182" y="{z(-107)}" width="130" height="58" fill="none" stroke="#d9730d" stroke-width="1.6" stroke-dasharray="6 4"/>' + t(-117, 143, "electronics box", "#d9730d", "middle", 600),
     f'<path d="M-243.8 {z(-60.6)} L0.6 {z(98.8)} L226 {z(230.5)} Q234 {z(234)} 238 {z(229.5)} L440 {z(203)}" fill="none" stroke="{RED}" stroke-width="2.4" marker-end="url(#r)"/>' + t(446, z(176), "today: 55 cm over the ground,", RED, "end", 700) + t(446, z(160), "a 5 kg rover tips at 27 N", RED, "end", 700),
     f'<path d="M-205 {z(-70)} L-182 {z(-104)} L-56 {z(-106)} L53 {z(-118)} L440 {z(-140)}" fill="none" stroke="{BL}" stroke-width="2.6" stroke-dasharray="9 5" marker-end="url(#r)"/><rect x="47" y="{z(-126)}" width="12" height="39" fill="none" stroke="{BL}" stroke-width="2"/><circle cx="53" cy="{z(-118)}" r="7" fill="#fff" stroke="{BL}" stroke-width="2.6"/>' + t(446, z(-94), "the idea: 21 cm over the ground,", BL, "end", 700) + t(446, z(-110), "it tips at about 76 N", BL, "end", 700),
     f'<circle cx="6" cy="{z(102)}" r="13" fill="none" stroke="{INK}" stroke-width="2.6"/><path d="M-4 {z(116)} L-60 {z(178)}" stroke="{INK}" stroke-width="1.2"/>' + t(-290, z(214), "Closed ring: the rope goes through here.", INK, "start", 700) + t(-290, z(198), "The drum is on one end and the dart on the") + t(-290, z(182), "other, so it can't be lifted out."),
     f'<path d="M-168 {z(-100)} L-215 {z(-10)}" stroke="{INK}" stroke-width="1.2"/>' + t(-290, z(12), "gap 12 mm", INK, "start", 700) + t(-290, z(-3), "over the box"),
     f'<path d="M-184 {z(-108)} L-222 {z(-140)}" stroke="{INK}" stroke-width="1.2"/>' + t(-296, z(-140), "rope bends", INK, "start", 700) + t(-296, z(-155), "about 50 degrees"),
     t(440, 190, "To scale. Calculated from the drawings, not built.", "#5b6b7a", "end", 400, 12), "</svg>"]
open(os.path.dirname(H) + "/low_eye.svg", "w").write("\n".join(o))
