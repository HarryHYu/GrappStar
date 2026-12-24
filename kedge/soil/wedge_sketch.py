"""Draws wedge.png: one drill of the dart from the side, to scale, with the wedge of soil of section 3.2 of SOIL_CHECK.md.  python wedge_sketch.py
Every size stands in the table of section 2; the angle of the wedge comes out of wedge_check.any_slip(), for a drill that is a third as rough as the soil itself."""
import os, sys, math
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from wedge_check import any_slip          # soil.wedge() stops looking at friction + slip angle = 89 degrees
LEAN, LONG, DEEP, WIDE, APART, ROPE, UP = 49.75, 61, 46, 16, 46, 18, 6          # degrees, mm, mm, mm, mm, mm, degrees
SOIL = dict(c=5000, phi=28, g=16000)
one, _, _, slip = any_slip(DEEP / 1000, WIDE / 1000, LEAN, SOIL["phi"], SOIL["phi"] / 3, SOIL["c"], SOIL["g"]); ahead = DEEP / 1000 / math.tan(math.radians(slip))


def draw():
    a, b = math.radians(LEAN), math.radians(slip); top = DEEP / math.tan(a); out = DEEP / math.tan(b)          # the rover is on the left; the tip looks towards it
    fig, (s, t) = plt.subplots(1, 2, figsize=(9.6, 3.9), gridspec_kw=dict(width_ratios=[2.9, 1])); A = dict(arrowstyle="<->", lw=.9, color="#333")
    s.fill_between([-out - 45, 95], -72, 0, color="#eadfce", lw=0); s.plot([-out - 45, 95], [0, 0], color="#6b4a2b", lw=1.4)
    s.fill([0, -out, top], [-DEEP, 0, 0], color="#c9a57b", lw=0); s.plot([0, -out], [-DEEP, 0], "--", color="#6b4a2b", lw=1.3)
    n = (math.sin(a) * WIDE / 2, -math.cos(a) * WIDE / 2)          # half the thickness, at a right angle to the drill
    e = (top * 1.32, DEEP * .32); k = .77
    s.fill([0, k * top * .25 - n[0], e[0] - n[0], e[0] + n[0], k * top * .25 + n[0]], [-DEEP, -DEEP * (1 - k * .25) - n[1], e[1] - n[1], e[1] + n[1], -DEEP * (1 - k * .25) + n[1]], color="#e8662a", lw=0)
    s.annotate("", (-out - 20, ROPE + (e[0] - 6 + out + 20) * math.tan(math.radians(UP))), (e[0] - 6, ROPE), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#111")); s.text(-out - 20, ROPE + 14, f"rope to the rover, tied to the body of the dart\n(not drawn), rises {UP}°\n(3 to 8)", fontsize=8.5, va="bottom")
    s.annotate("", (e[0] + 14, 0), (e[0] + 14, ROPE), arrowprops=A); s.text(e[0] + 17, ROPE / 2, f"{ROPE} mm", fontsize=8.5, va="center")
    s.annotate("", (e[0] + 14, 0), (e[0] + 14, -DEEP), arrowprops=A); s.text(e[0] + 17, -DEEP / 2, f"{DEEP} mm deep", fontsize=8.5, va="center"); s.plot([0, e[0] + 14], [-DEEP, -DEEP], color="#333", lw=.5, ls=":")
    s.annotate("", (-out, -62), (0, -62), arrowprops=A); s.text(-out / 2, -70, f"{out:.0f} mm, calculated", fontsize=8.5, ha="center", va="bottom", bbox=dict(fc="#eadfce", ec="none", pad=.5)); s.plot([-out, -out], [0, -62], color="#333", lw=.5, ls=":"); s.plot([0, 0], [-DEEP, -62], color="#333", lw=.5, ls=":")
    s.text(-out - 41, -12, "wedge of soil that\nis pushed up", fontsize=8.5, va="center"); s.plot([-out - 3, -out * .3], [-12, -10], color="#333", lw=.7); s.text(top * .16 + 13, -DEEP * .9, f"{LEAN:.0f}°, {LONG} mm in the soil", fontsize=8.5); s.text(-out - 41, -DEEP * .72, f"slip angle {slip:.0f}°", fontsize=8.5); s.plot([-out - 9, -out * .32], [-DEEP * .7, -DEEP * .7], color="#333", lw=.7)
    s.set_aspect("equal"); s.axis("off"); s.set_xlim(-out - 45, 95); s.set_ylim(-73, 50); s.set_title("From the side", fontsize=10, loc="left")
    t.fill_between([-55, 55], -72, 0, color="#eadfce", lw=0); t.plot([-55, 55], [0, 0], color="#6b4a2b", lw=1.4)
    for x in (-APART / 2, APART / 2): t.fill([x - 8, x + 8, x + 8, x, x - 8], [14, 14, -DEEP * .8, -DEEP, -DEEP * .8], color="#e8662a", lw=0)
    t.annotate("", (-APART / 2, 24), (APART / 2, 24), arrowprops=A); t.text(0, 27, f"{APART} mm", ha="center", fontsize=8.5); t.annotate("", (-APART / 2 - 8, -56), (-APART / 2 + 8, -56), arrowprops=A); t.text(-APART / 2, -66, f"{WIDE} mm", ha="center", fontsize=8.5)
    t.set_aspect("equal"); t.axis("off"); t.set_xlim(-55, 55); t.set_ylim(-73, 50); t.set_title("From the rover", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(H, "wedge.png"), dpi=170)


if __name__ == "__main__":
    draw(); print(f"slip angle {slip:.1f} degrees, wedge {ahead * 1000:.0f} mm ahead of the tip, {one:.0f} N for one drill alone")
