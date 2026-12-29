"""Draws EYE_TEST.pdf, one page for the ten minutes test of the webcam.   python3 make_eye_test_pdf.py   (needs matplotlib)"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(8.27, 11.69))
page = fig.add_axes([0, 0, 1, 1])
page.set_xlim(0, 210)
page.set_ylim(0, 297)
page.axis("off")
txt = lambda x, y, s, size=11, **k: page.text(x, y, s, fontsize=size, va="center", **k)
add = page.add_patch
arrow = lambda a, b, c="black", style="-|>": add(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=14, color=c, lw=1.4))


def head(y, n, s):
    add(Circle((17, y), 5, color="black"))
    txt(17, y, str(n), 13, ha="center", color="white", weight="bold")
    txt(26, y, s, 13, weight="bold")


def webcam(x, y, angle):
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    body = [(-6, -3), (4, -3), (4, 3), (-6, 3)]
    add(Polygon([(x + u * c + v * s, y - u * s + v * c) for u, v in body], color="#333333"))
    add(Circle((x + 5 * c, y - 5 * s), 1.8, color="#1f77b4"))


txt(12, 285, "EYE TEST: does the webcam see how fast the cart goes?", 16, weight="bold")
txt(12, 277, "10 minutes. No motor needed: you push the cart by hand. No internet.", 11)

# 1 the camera
head(264, 1, "Fix the webcam and a small lamp on the cart")
add(Rectangle((20, 196), 170, 6, color="#d9b77c"))                                  # sand
txt(32, 199, "dry sand", 9, ha="center")
add(Rectangle((45, 214), 75, 8, color="#999999"))                                   # cart
for x in (58, 107):
    add(Circle((x, 209), 7, color="#222222"))
page.plot([118, 128, 128], [220, 220, 243], color="#555555", lw=4)                   # post
webcam(130, 244, 52)
page.plot([134, 176], [240, 202], "--", color="#1f77b4", lw=1.2)                     # line of sight
page.plot([134, 160], [240, 240], ":", color="black", lw=1)
add(Arc((134, 240), 30, 30, theta1=-43, theta2=0, lw=1.2))
txt(153, 232, "45 to 60°\ndown", 11)
arrow((184, 202), (184, 244), style="<|-|>")
txt(187, 223, "20 cm", 12, rotation=90, ha="center", weight="bold")
page.plot([134, 188], [244, 244], ":", color="black", lw=1)
add(Circle((122, 238), 3.5, color="#f2c200"))                                        # lamp
page.plot([124, 150], [235, 202], color="#f2c200", lw=8, alpha=.3)
txt(98, 242, "lamp beside\nthe lens", 10, ha="center")
txt(160, 252, "webcam, looking\nahead of a wheel", 10, ha="center")
txt(20, 191, "The camera must see only sand: no wheel, no cable, not your feet.", 10)
txt(20, 186, "Not 20 cm? Add your height in metres to the command below, for example  --height 0.15", 10)

# 2 the ruler
head(176, 2, "Lay a 1 m ruler (or a taped line) beside the cart")
add(Rectangle((20, 140), 170, 24, color="#f3e3c3"))
add(Rectangle((45, 143), 130, 5, color="#ffd54a"))
for i in range(11):
    x = 45 + 13 * i
    page.plot([x, x], [143, 146 if i % 5 else 148], color="black", lw=1)
txt(45, 138, "0", 10, ha="center")
txt(175, 138, "1 m", 10, ha="center")
add(Rectangle((28, 152), 34, 9, color="#999999"))
for x in (33, 57):
    add(Rectangle((x - 4, 150), 8, 2.5, color="#222222"))
    add(Rectangle((x - 4, 160.5), 8, 2.5, color="#222222"))
add(Rectangle((158, 152), 34, 9, fill=False, ls="--", lw=1.2))
arrow((68, 156.5), (152, 156.5))
txt(110, 160, "push straight, about 5 seconds", 10, ha="center")

# 3 the three pushes
head(126, 3, "In a terminal, in the folder jetson_smart/stuck_alarm:")
add(Rectangle((26, 111), 164, 9, color="#eeeeee"))
txt(30, 115.5, "python3 try_alarm.py --ruler", 13, family="DejaVu Sans Mono", weight="bold")
for i, (big, small) in enumerate((("SPACE", "cart at 0, standing"), ("push 1 m", "slowly, straight"), ("SPACE", "after it stands again"))):
    x = 40 + 60 * i
    add(Rectangle((x - 17, 92), 34, 12, fill=False, lw=1.6))
    txt(x, 98, big, 13, ha="center", weight="bold")
    txt(x, 87, small, 10, ha="center")
    if i < 2:
        arrow((x + 20, 98), (x + 40, 98))
txt(105, 79, "Three times (carry the cart back between the pushes). Then press q.", 11, ha="center", weight="bold")

# 4 write down
head(66, 4, "Write down what the screen says")
cols = (20, 45, 95, 140, 190)
for j, name in enumerate(("push", "camera says (m)", "off by (%)", "blind (%)")):
    txt((cols[j] + cols[j + 1]) / 2, 55, name, 10, ha="center", weight="bold")
for i in range(3):
    txt((cols[0] + cols[1]) / 2, 45 - 9 * i, str(i + 1), 11, ha="center")
for y in (60, 50, 41, 32, 23):
    page.plot([cols[0], cols[-1]], [y, y], color="black", lw=.8)
for x in cols:
    page.plot([x, x], [23, 60], color="black", lw=.8)
txt(20, 16, "Good: all three within 10 %. All off the same way: the program names a better --height; try it and push again.", 9.5)
txt(20, 10, "Also write: height ___ cm, lamp on / off, dry / wet sand.   Keep sand off the Jetson.", 9.5)
fig.savefig(os.path.join(HERE, "EYE_TEST.pdf"), metadata={"CreationDate": None, "Author": "", "Title": "Eye test"})
if os.environ.get("PNG"):
    fig.savefig(os.environ["PNG"], dpi=110)
