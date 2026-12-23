"""Draws the nine black and white sketches of NEXT_VERSION.md into img/. Not to scale. Run: kedge/.venv/bin/python src/sketches.py"""
import math, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle, FancyArrowPatch
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = "black"; plt.rcParams.update({"font.size": 8.5, "font.family": "DejaVu Sans"})
def new(w=100, h=52, deep=16):
    f, a = plt.subplots(figsize=(5.0, 5.0 * h / w)); a.set_xlim(0, w); a.set_ylim(-deep, h - deep); a.set_aspect("equal"); a.axis("off"); f.subplots_adjust(0, 0, 1, 1)
    a.plot([0, w], [0, 0], color=K, lw=1.4)
    for x in np.arange(1, w, 4): a.plot([x, x - 1.5], [0, -1.5], color=K, lw=.5)
    return f, a
def ln(a, p, lw=1.2, ls="-"): p = np.array(p, float); a.plot(p[:, 0], p[:, 1], color=K, lw=lw, ls=ls, solid_capstyle="round")
def arr(a, p, q, lw=1.1, style="-|>"): a.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=9, lw=lw, color=K, shrinkA=0, shrinkB=0))
def lab(a, t, at, to=None, ha="center", va="center", **k):
    a.text(*at, t, ha=ha, va=va, bbox=dict(fc="white", ec="none", pad=.8), zorder=6, **k)
    if to is not None: a.plot([at[0], to[0]], [at[1], to[1]], color=K, lw=.6, zorder=5)
def rover(a, x, w=22, wheel=4.2, h=9, name="robot"):
    for q in (x + 4, x + w - 4): a.add_patch(Circle((q, wheel - .6), wheel, fc="white", ec=K, lw=1.3)); a.add_patch(Circle((q, wheel - .6), .7, fc=K))
    a.add_patch(Rectangle((x, 6.4), w, h - 3, fc="white", ec=K, lw=1.3, zorder=3)); a.text(x + w / 2, 6.4 + (h - 3) / 2, name, ha="center", va="center", zorder=6)
def screw(a, x, z0, L, r=1.6, th=90, core=.55, turns=8, rod=None):
    """screw from (x, z0) down L, leaning th"""
    d = np.array([math.cos(math.radians(th)), -math.sin(math.radians(th))]); n = np.array([-d[1], d[0]]); o = np.array([x, z0]); t = np.linspace(0, 1, 300)
    y = r * np.sin(t * turns * 2 * math.pi) * np.clip((1 - t) * 8, .1, 1); p = o + np.outer(t * L, d) + np.outer(y, n); a.plot(p[:, 0], p[:, 1], color=K, lw=1.3, zorder=4)
    for s in (core, -core): ln(a, [o + s * n, o + d * L * .93 + s * n * .5], .8)
    if rod: ln(a, [o - d * rod, o], 2.4)
    return o + d * L
def save(f, n): f.savefig(os.path.join(HERE, "img", n), dpi=200, facecolor="white"); plt.close(f)

def barrel(a, t):
    a.add_patch(Rectangle((11, 3.8), 21, 2.8, fc="white", ec=K, lw=1.2, zorder=5)); c, q = math.cos(math.radians(37)), math.sin(math.radians(37)); P = [(0, 0), (21, 0), (21, 2.8), (0, 2.8), (0, 0)]
    ln(a, [(22 + x * c - y * q, 6.6 + x * q + y * c) for x, y in P], 1, "--"); lab(a, t, (16, 30), (31, 16.5))
# 1 long drill dart
f, a = new(); rover(a, 2); barrel(a, "barrel tilts up\nonly for the shot")
ln(a, [(32, 5.2), (66, 3)], 1); lab(a, "line, 12 cm up", (47, 12.5), (46, 4.4)); a.add_patch(Polygon([(66, .4), (92, .4), (95, 2.6), (92, 4.8), (66, 4.8)], fc="white", ec=K, lw=1.3, zorder=5)); lab(a, "one motor\nfor both drills", (88, 18), (86, 4.8))
screw(a, 86, 2, 16.5, 1.2, 120); lab(a, "two drills\n130 mm deep,\nsteel core", (62, -9), (80, -6)); arr(a, (71, 9), (62, 9)); lab(a, "pull", (75, 9.2)); save(f, "c1.png")
# 2 thrown plough
def plough(a, x, s=1.0, z=0):
    a.add_patch(Polygon([(x, z - 2 * s), (x + 12 * s, z - 11 * s), (x + 14.5 * s, z - 9.5 * s), (x + 8 * s, z - 1 * s)], fc="0.8", ec=K, lw=1.3, zorder=4)); ln(a, [(x + 7 * s, z - 3 * s), (x - 12 * s, z + 1.2 * s)], 2.2)
f, a = new(); rover(a, 2); barrel(a, "springs drawn by\nthe winch itself"); t = np.linspace(0, 1, 60); ln(a, np.c_[41 + 46 * t, 21 + 26 * t - 44 * t ** 2], 1, "--"); lab(a, "throw 4 m", (72, 28.5))
def pl(a, x, z, s, fc="0.8"):                                       # plough pulled to the left: its point looks to the robot and down
    a.add_patch(Polygon([(x, z), (x + 13 * s, z + 6.5 * s), (x + 11 * s, z + 9 * s), (x + 3 * s, z + 4.5 * s)], fc=fc, ec=K, lw=1.3, zorder=4)); ln(a, [(x + 11 * s, z + 7.5 * s), (x + 1 * s, z + 13 * s), (x - 12 * s, z + 13.5 * s)], 2.0)
pl(a, 66, -13, 1.0); ln(a, [(54, .5), (32, 5.2)], 1); pl(a, 84, -.3, .8, "white"); arr(a, (90, -1), (81, -5.5)); lab(a, "digs in while it is\ndragged 0.6 to 1 m", (84, -12.5)); lab(a, "sharp point,\nno motor", (50, -10), (66, -12)); save(f, "c2.png")
# 3 two ploughs, from above
f, a = plt.subplots(figsize=(5.0, 2.6)); a.set_xlim(0, 100); a.set_ylim(0, 52); a.set_aspect("equal"); a.axis("off"); f.subplots_adjust(0, 0, 1, 1)
a.add_patch(Rectangle((4, 16), 24, 20, fc="white", ec=K, lw=1.3)); a.text(14, 26, "robot,\nfrom above", ha="center", va="center")
for y in (13, 36): a.add_patch(Rectangle((6, y), 7, 3, fc="0.8", ec=K)); a.add_patch(Rectangle((19, y), 7, 3, fc="0.8", ec=K))
for y in (29.5, 20.5): a.add_patch(Rectangle((24, y), 11, 2.6, fc="white", ec=K, lw=1.1, zorder=4))
lab(a, "two barrels", (36, 41), (33, 32)); a.add_patch(Circle((52, 26), 1.8, fc="white", ec=K, lw=1.4, zorder=5)); ln(a, [(28, 26), (50, 26)], 1.4)
for y in (39, 13):
    ln(a, [(52, 26), (76, y)], 1); a.add_patch(Polygon([(76, y), (88, y + 5), (86, y), (88, y - 5)], fc="0.8", ec=K, lw=1.3))
lab(a, "ring: the line slides through,\nso both pull the same", (52, 6), (52, 24)); lab(a, "two ploughs\n250 g each", (88, 26)); lab(a, "one winch line", (41, 22)); save(f, "c3.png")
# 4 hybrid
f, a = new(); ln(a, [(0, 14), (38, 3)], 1); arr(a, (24, 14), (13, 17)); lab(a, "pull to the robot", (22, 20))
a.add_patch(Polygon([(50, -8), (74, 3), (70, 8), (55, .5)], fc="0.8", ec=K, lw=1.3, zorder=4)); ln(a, [(72, 5), (52, 9), (38, 3)], 2); a.add_patch(Rectangle((66, 8.2), 16, 5, fc="white", ec=K, lw=1.2, zorder=5)); lab(a, "battery, radio", (74, 20), (74, 13))
screw(a, 50, -8, 13, 1.5, 180 + 28 - 0, turns=5) if False else None
d = np.array([-math.cos(math.radians(28)), -math.sin(math.radians(28))]); n = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 200); p = np.array([51, -7.6]) + np.outer(t * 14, d) + np.outer(1.5 * np.sin(t * 10 * math.pi) * np.clip((1 - t) * 6, .1, 1), n); ln(a, p, 1.3); ln(a, [(51, -7.6), tuple(np.array([51, -7.6]) + 13 * d)], 1)
lab(a, "small screw at the point:\nit pulls the plough in", (24, -7.5), (40, -12)); lab(a, "plough does\nthe holding", (88, -8), (66, 1)); lab(a, "motor inside", (54, 17), (58, 1.5)); save(f, "c4.png")
# 5 line driven
f, a = new(); rover(a, 2); ln(a, [(24, 9.5), (70, 9)], 1); ln(a, [(24, 6.5), (70, 4)], 1); arr(a, (50, 11.8), (38, 11.8)); arr(a, (38, 2.7), (50, 2.7)); lab(a, "one side runs in,\nthe other runs out", (45, 19), (44, 9.6))
a.add_patch(Rectangle((66, 3.6), 14, 5.8, fc="0.8", ec=K, lw=1.3, zorder=4)); screw(a, 73, 3.6, 17, 1.8); lab(a, "rope wheel\non the screw", (76, 20), (74, 9)); ln(a, [(66, 1.5), (60, 0)], 2); ln(a, [(80, 1.5), (86, 0)], 2); ln(a, [(66, 1.5), (80, 1.5)], 1.6)
lab(a, "legs should stop the turning,\nbut they only stand there", (82, -11), (84, 0)); lab(a, "the same pull drags\nthe anchor away", (45, -9), (66, 2)); save(f, "c5.png")
# 6 anchor first
f, a = new(); rover(a, 60, name="drives on")
def mast(a, x, down=False):
    ln(a, [(x - 1.7, 4), (x - 1.7, 31)], 1.6); ln(a, [(x + 1.7, 4), (x + 1.7, 31)], 1.6); z = 5 if down else 21; a.add_patch(Rectangle((x - 3, z), 6, 7, fc="0.8", ec=K, lw=1.2, zorder=5)); return z
rover(a, 9, name="start"); z = mast(a, 6); screw(a, 6, 21, 18, 1.5); lab(a, "screw motor on\na 45 cm mast", (22, 29), (9, 25)); lab(a, "the line pulls\nthe screw down", (42, 22), (8, 6)); ln(a, [(7.2, 20), (9.3, 5), (18, 7)], .9)
screw(a, 45, 1, 15, 1.5, 75); ln(a, [(42.5, 1.4), (47, .6)], 2); ln(a, [(45, 1), (62, 6)], 1); arr(a, (85, 9), (97, 9)); lab(a, "screw stays behind,\n300 mm deep, tested first", (76, -10), (48.5, -7)); lab(a, "15 m line", (51, 11), (55, 4)); lab(a, "1  set it", (24, -7)); lab(a, "2  pay out line", (71, 18)); save(f, "c6.png")
# 7 step anchor
f, a = new(); rover(a, 4, name="stuck robot"); a.add_patch(Rectangle((8, 13), 62, 2.2, fc="white", ec=K, lw=1.2, zorder=4)); lab(a, "rail, slides over the screw", (30, 22), (36, 15.2)); a.add_patch(Rectangle((57, 11.5), 10, 5.4, fc="0.8", ec=K, lw=1.2, zorder=5)); z = mast(a, 62, True); screw(a, 62, 5, 19, 1.6)
ln(a, [(26, 7), (61, 1)], 1); arr(a, (27, 3), (38, 3)); lab(a, "robot is pulled\n45 cm forward", (37, -7), (33, 3)); lab(a, "sledge with\nscrew motor", (84, 24), (67, 15)); lab(a, "screw goes in just\nahead of the wheels", (84, -9), (64, -9)); save(f, "c7.png")
# 8 carrier
f, a = new(); rover(a, 2); ln(a, [(24, 7), (64, 4)], 1); lab(a, "it drags the line out", (43, 12), (44, 5.6))
for x in (67, 84): a.add_patch(Circle((x, 2.6), 2.9, fc="white", ec=K, lw=1.3, zorder=5))
a.add_patch(Rectangle((63, 4.6), 26, 5, fc="0.8", ec=K, lw=1.3, zorder=4)); lab(a, "carrier, 1 kg, own battery", (74, 17), (76, 9.6)); screw(a, 80, 4, 17, 1.2, 120); lab(a, "two drills\n120 mm deep", (52, -9), (74, -6)); arr(a, (90, 6), (98, 6)); save(f, "c8.png")
# 0 height
f, a = new(100, 46, 10); rover(a, 8, 26); ln(a, [(18, 12.5), (31, 26)], 2.4); arr(a, (31, 26), (60, 23.5)); lab(a, "today: line leaves 55 cm up\n5 kg robot tips at 27 N", (74, 27)); arr(a, (34, 7.4), (60, 6)); lab(a, "next: 12 cm or lower\ntips at 86 N", (77, 6.8)); a.add_patch(FancyArrowPatch((12, 14), (16, 22), connectionstyle="arc3,rad=-.4", arrowstyle="-|>", mutation_scale=9, color=K)); lab(a, "rear lifts", (10, 27)); lab(a, "it turns about\nthe front wheels", (33, -6), (30, .3)); save(f, "height.png")
