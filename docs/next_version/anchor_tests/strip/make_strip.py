"""STRIP.pdf: round 1 of the garden test in 12 pictures on one A4 page, black and grey. The pieces are the real print files (../stl).   python make_strip.py
What the pictures say is checked against ../GARDEN_PULL_TEST.md and ../../test_days/GARDEN_DAY.md by test_strip.py. Nobody has done this yet."""
import os, sys, textwrap, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Circle, Polygon, Ellipse, FancyBboxPatch, FancyArrowPatch
import pictures as PIC, pieces as Q
plt.rcParams.update({"font.family": "Liberation Sans", "pdf.fonttype": 42})
K, D, M, L, W = "#111111", "#4a4a4a", "#8c8c8c", "#dcdcdc", "white"; W0, H0 = 100., 74.
TITLE = "The first round in 12 pictures"
TOP = ("**First one practice pull:** thick stick, twig P, slip P. It does not count. Film it with the piece in the picture, then play it: can you read the number, the ruler and the slip? "
       "**Then round 1, three pulls.** The die gives the order: 1 = thick, long, middle; 2 = thick, middle, long; 3 = long, thick, middle; 4 = long, middle, thick; 5 = middle, thick, long; 6 = middle, long, thick. "
       "For each piece do picture 5 **or** 6, then 7 to 11, at a new twig, with a new slip: 1, 2, 3.")
END = ("**Stone, broke, slipped, a jerk, scale off?** The whole round again, new twigs, new slips. Never split a round. **Stop the day:** rain, thunder, somebody hurt, dizzy or too tired, strangers or children near. **No adult, no pull.** More: the sheet Garden day step by step. Planned, nobody has done it yet.")
CAP = ["**Some days before.** An adult looks up pipes and cables (byda.com.au), then shows the spot.",
       "**Two evenings before.** Dry 8 cm down? Water it: 30 litres a square metre, 17 cans or a hose.",
       "**30 short twigs, flat, 40 cm apart.** Take one away: the piece goes in right there. Begin in the far row. Walk round the field.",
       "**Glasses on, everybody.** Closed shoes. Student: gloves, soil hands. Adult: clean hands, for phones, slips, pen.",
       "**Only the sticks:** push in, then tap on soft wood **down to the upper ring.** Nobody else near. **A clack?** Stop, look: crack or white line at the hole = broke.",
       "**Only the screw, never hammer it:** press a little, turn clockwise, never back, until a pencil just fits under the head.",
       "**Loop round the neck, under the head,** other end through the loop. No nylon, no elastic. Towel over the cord: it slows a cord that lets go.",
       "**Scale flat on the board,** switched on, hold off, set to zero. Ruler taped down. Slip out of the scale's way. Cord just slack: **0.0 kg.**",
       "**Nobody in the grey lane, only your hands.** Kneel beside the board, head not over the cord. Phone on a stand, looking down, the adult beside it.",
       "**Film on, pull with your arms** until it is out. No jerk, no cord round a hand. **STOP** at 15 kg, a crack, white plastic, a frayed cord: hands slowly back.",
       "**Still in at 15 kg?** Cord slack, then off. **Screw:** turn it back gently. **Stick:** push the head round in a circle, lift it by the screwdriver, never twist.",
       "**In the evening** somebody who was not there writes the kg for each slip number. Copy them to the form, then type them (link: calendar)."]
def line(a, x, y, w=1.2, c=K, z=3, **k): a.plot(x, y, color=c, lw=w, zorder=z, solid_capstyle="round", solid_joinstyle="round", **k)
def box(a, x, y, w, h, fc=W, ec=K, lw=.9, z=3, r=0): a.add_patch(FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r}", fc=fc, ec=ec, lw=lw, zorder=z) if r else Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z))
def arrow(a, p, q, w=1.6, c=K, z=6, s=11, st="-|>"): a.add_patch(FancyArrowPatch(p, q, arrowstyle=st, mutation_scale=s, lw=w, color=c, zorder=z, shrinkA=0, shrinkB=0))
def say(a, x, y, t, s=7.6, ha="center", b=False, c=K, z=8, **k): a.text(x, y, t, fontsize=s, ha=ha, va="center", color=c, fontweight="bold" if b else "normal", zorder=z, linespacing=1.12, **k)
def point(a, t, at, to, ha="center", s=7.4): a.annotate(t, to, at, fontsize=s, ha=ha, va="center", color=K, zorder=9, linespacing=1.1, arrowprops=dict(arrowstyle="-", lw=.7, color=K, shrinkB=0), bbox=dict(fc="white", ec="none", pad=.8))
def soil(a, y, x0=0, x1=W0): a.add_patch(Rectangle((x0, 0), x1 - x0, y, fc=L, ec="none", zorder=0)); line(a, [x0, x1], [y, y], 1.4, z=1)
def real(a, n, x, y, k, T=PIC.DOWN, az=-90, el=0):
    """the printed piece, seen from the side: its top (or its point) at x, y; k picture units for one mm"""
    m = PIC.ready(n).copy(); m.apply_scale(k); q = len(a.collections); PIC.draw(a, m, (.62, .62, .62), az, el, (x, y), T); [(c.set_zorder(4), c.set_rasterized(True)) for c in a.collections[q:]]
def man(a, x, y, k, fc, face=1, arm=None, arm2=None):
    """standing person, feet at x, y, height 34 k"""
    for s in (-1, 1): line(a, [x + 1.6 * s * k, x + 2.6 * s * k], [y + 14 * k, y], 5 * k + 1.4, K); line(a, [x + 1.6 * s * k, x + 2.6 * s * k], [y + 14 * k, y], 5 * k, fc, 4)
    a.add_patch(FancyBboxPatch((x - 2.6 * k, y + 14 * k), 5.2 * k, 11 * k, boxstyle=f"round,pad={1.2*k}", fc=fc, ec=K, lw=.9, zorder=5)); a.add_patch(Circle((x, y + 30.5 * k), 3.7 * k, fc=W, ec=K, lw=.9, zorder=5)); line(a, [x + 1.6 * face * k] * 2, [y + 31 * k, y + 31.4 * k], 2, z=6)
    for q in (arm, arm2):
        if q: line(a, [x + 2.4 * face * k, q[0]], [y + 23.5 * k, q[1]], 4 * k + 1.4, K, 6); line(a, [x + 2.4 * face * k, q[0]], [y + 23.5 * k, q[1]], 4 * k, fc, 7)
def scale(a, x, y, w=26, t="0.0", s=9): box(a, x, y, w, w * .46, D, K, .9, 5, 1); box(a, x + w * .16, y + w * .1, w * .6, w * .27, W, K, .6, 6); say(a, x + w * .46, y + w * .235, t, s, b=True)
def ruler(a, x, y, w, h=5, n=20): box(a, x, y, w, h, W, K, .8, 4); [line(a, [x + w * i / n] * 2, [y + h, y + h * (.35 if i % 5 == 0 else .68)], .5, z=5) for i in range(1, n)]
def slip(a, x, y, t="1", k=9): box(a, x, y, k, k, W, K, .9, 5); say(a, x + k / 2, y + k / 2, t, 1.25 * k, b=True)
def p1(a):
    a.add_patch(Polygon([(30, 8), (72, 8), (84, 30), (44, 30)], fc=L, ec=K, lw=1, ls=(0, (4, 2)), zorder=1)); say(a, 57, 19, "the spot", 8.5, b=True); man(a, 18, 5, 1.55, M, 1, (42, 28)); say(a, 18, 67, "adult", b=True)
    line(a, [90, 99], [8, 34], 2.6, D, ls=(0, (3, 1.4))); arrow(a, (74, 12), (90.6, 12), 1, s=7, st="<|-|>"); say(a, 82.5, 16, "1 m", b=True); say(a, 86, 41, "pipe or\ncable", 7.4)
def p2(a):
    soil(a, 16); a.add_patch(Polygon([(18, 40), (46, 40), (43, 62), (21, 62)], fc=M, ec=K, lw=1.1, zorder=4)); line(a, [44, 62], [46, 60], 5.4); line(a, [44, 62], [46, 60], 3.4, M, 4); a.add_patch(Polygon([(59, 60.5), (64.5, 55), (68, 62), (63, 66)], fc=D, ec=K, zorder=5)); a.add_patch(Ellipse((18, 52), 15, 17, fc="none", ec=K, lw=2.6, zorder=3))
    for i, x in enumerate((67, 71, 75, 79, 84)): line(a, [x, x + 3 + i * .6], [55 - i, 22 + 2 * (i % 2)], 1, D, ls=(0, (3, 2.4)))
    say(a, 32, 51, "9 x 10 l", 9, b=True, c=W); arrow(a, (4, 7), (96, 7), 1, s=8, st="<|-|>"); say(a, 50, 11.5, "3 m", b=True)
def p3(a):
    X, Y = [14 + 11 * i for i in range(6)], [26 + 10 * j for j in range(5)]; box(a, 7, 20, 69, 53, L, "none", 0, 0)
    for x in X:
        pass
    for x in X:
        for y in Y: line(a, [x - 2.4, x + 2.4], [y - .7, y + .7], 2.4, D)
    for j in range(3): a.add_patch(Circle((X[j], Y[4]), 3.6, fc="none", ec=K, lw=1.6, zorder=5))
    arrow(a, (X[2], 31.5), (X[3], 31.5), 1, s=6, st="<|-|>"); say(a, X[2] + 5.5, 35.8 - 1, "40", 7, b=True, bbox=dict(fc=L, ec="none", pad=.2)); arrow(a, (79.5, 26), (79.5, 36), 1, s=6, st="<|-|>"); say(a, 82, 31, "40 cm", ha="left", b=True)
    say(a, 80, 66, "far row,\nround 1", ha="left"); box(a, X[2] - 3.5, 1.5, 7, 16, W, K, .9, 4); box(a, X[2] - 2, 11, 4, 5, D, K, .7, 5); line(a, [X[2], X[2]], [16, 63], 1, K, 4); say(a, X[2] - 5, 9, "board", ha="right"); say(a, X[2] - 5, 3.8, "near side", 7, ha="right"); a.add_patch(Ellipse((48, 9), 7, 13, fc=M, ec=K, lw=.9, zorder=5)); a.add_patch(Circle((48, 9), 2.8, fc=W, ec=K, lw=.9, zorder=6)); line(a, [X[2] + 2, 45], [8, 9], 2.4, D, 5); say(a, 54, 12, "you kneel\nbeside it", 7, ha="left"); a.add_patch(Circle((X[5], Y[0]), 3.6, fc=W, ec=K, lw=1.2, zorder=5)); say(a, X[5], Y[0], "P", 8, b=True)
    line(a, [74, 97, 97], [6, 6, 56], 1.2, K); arrow(a, (97, 50), (97, 59), 1.2, s=10); say(a, 88, 47, "walk\nround", 7)
def bust(a, x, fc, g):
    a.add_patch(Ellipse((x, 6), 40, 44, fc=fc, ec=K, lw=1.1, zorder=2)); a.add_patch(Rectangle((x - 25, -20), 50, 20, fc=W, ec="none", zorder=3)); a.add_patch(Circle((x, 44), 13, fc=W, ec=K, lw=1.1, zorder=4)); [box(a, x - 11.5 + 12 * i, 43, 11, 7.5, L, K, 1.8, 6, 2) for i in (0, 1)]; line(a, [x - 13, x - 11], [47, 47], 2.2, z=6); line(a, [x + 11, x + 13], [47, 47], 2.2, z=6); line(a, [x - 4, x + 4], [37, 37], 1.2, z=6)
def hand(a, x, y, fc): box(a, x, y, 9, 10, fc, K, 1, 7, 2); [box(a, x + .3 + 2.15 * i, y + 8, 2, 7, fc, K, .9, 6, .8) for i in range(4)]; box(a, x + 8, y + 2, 5, 2.6, fc, K, .9, 6, 1)
def p4(a):
    bust(a, 25, M, 1); bust(a, 74, W, 0); hand(a, 18, 8, D); hand(a, 62, 8, W); say(a, 25, 66, "student", 8.5, b=True); say(a, 74, 66, "adult", 8.5, b=True); say(a, 25, 3, "gloves"); box(a, 80, 8, 9, 16, D, K, 1, 7, 1); box(a, 81.2, 10.5, 6.6, 11, W, K, .5, 8); say(a, 74, 3, "phone, slips, pen"); point(a, "glasses", (50, 58), (37, 49)); line(a, [54, 62], [55.5, 49], .7, z=9)
def p5(a):
    k = .43; g = 37; soil(a, g); real(a, "thick_stick", 24, g + 30 * k + 21.5 * k, k); box(a, 2, g + 51.5 * k + .3, 31, 6, W, K, 1, 5); box(a, 1, g + 51.5 * k - 1, 7, 8.6, D, K, 1, 6, 1.6); [line(a, [2.4 + 1.7 * i] * 2, [g + 51.5 * k + .6, g + 51.5 * k + 5.6], .5, M, 7) for i in range(1, 3)]; say(a, 7, 51, "hand", 7); say(a, 24, 7, "half way", 7.4)
    box(a, 20, g + 51.5 * k + 6.6, 8, 5.5, D, K, 1, 6); line(a, [28, 46], [g + 51.5 * k + 9.4] * 2, 3.2, K, 5); arrow(a, (52, 72), (52, 62), 2); say(a, 24, g + 51.5 * k + 3.4, "wood", 7)
    real(a, "thick_stick", 72, g + 21.5 * k, k); arrow(a, (53, g), (53, g - 80 * k), 1, s=7, st="<|-|>"); say(a, 51, 20, "8 cm", ha="right", b=True); point(a, "upper ring:\nstop here", (86, 56), (77.6, g)); point(a, "thick\nstick: not\nthis line", (88, 22), (77.5, g - 55 * k))
def p6(a):
    k = .45; g = 38; soil(a, g); real(a, "long_screw", 40, g + 21.5 * k, k, az=0); y = g + 14.2 * k; line(a, [17, 40 - 6.2], [y, y], 3); line(a, [40 + 6.2, 52], [y, y], 3); box(a, 3, y - 2.6, 16, 5.2, D, K, 1, 5, 1.2); a.add_patch(FancyArrowPatch((26, g + 18), (55, g + 18), connectionstyle="arc3,rad=-.45", arrowstyle="-|>", mutation_scale=15, lw=2.2, color=K, zorder=6)); say(a, 41, g + 30.5, "clockwise", b=True)
    b = 3.5; x = 81; z = g; a.add_patch(Circle((x, 55), 17.5, fc=W, ec=K, lw=1, zorder=5)); c = Circle((x, 55), 17.2, transform=a.transData, fc="none"); a.add_patch(c)
    for q in (Rectangle((x - 20, 35), 40, 13, fc=L, ec=K, lw=1.1, zorder=6), Rectangle((x - 7, 35), 9, 24, fc=M, ec=K, lw=.8, zorder=7), Rectangle((x - 11, 59), 17, 20, fc=M, ec=K, lw=1, zorder=7), Circle((x + 7.7, 53.4), 5.2, fc=W, ec=K, lw=1.4, zorder=8), Circle((x + 7.7, 53.4), 1.5, fc=K, ec=K, zorder=9)): a.add_patch(q); q.set_clip_path(c)
    a.add_patch(Circle((x, 55), 17.5, fc="none", ec=K, lw=1.3, zorder=10)); line(a, [47, 65], [44, 49], .7); say(a, 81, 32, "pencil fits: stop", b=True); say(a, 81, 26, "(7 mm)")
def p7(a):
    k = .5; g = 34; soil(a, g); real(a, "long_screw", 14, g + 21.5 * k, k); y = g + (21.5 - Q.CORD) * k; line(a, [10.4, 17.6], [y, y], 3.4, K, 6); line(a, [17, 84], [y, y], 1.6); a.add_patch(Polygon([(43, g + .4), (44.5, y + 1.6), (56.5, y + 1.6), (58, g + .4), (52.5, g + 1.4), (48.5, g + .3)], fc=W, ec=K, lw=1.1, zorder=6)); [line(a, [43.6 + i, 57.4 - i], [g + 2.2 + i, g + 2.2 + i], .6, M, 7) for i in (0,)]
    box(a, 76, g, 22, 2.4, W, K, .9, 4); box(a, 83, g + 2.4, 12, 5, D, K, 1, 5, .6); say(a, 50.5, 47, "towel", b=True); arrow(a, (17, 24), (83, 24), 1, s=8, st="<|-|>"); say(a, 50, 28, "2 m of cord (drawn shorter)"); say(a, 91, 47, "")
    point(a, "under the head,\nnot through the hole", (30, 65), (17.4, y + .8)); say(a, 60, 14, "level: not up, not down", 7.4); say(a, 60, 6, "first a photo of the piece, with ruler", 7.2)
    a.add_patch(Circle((81, 57.5), 15, fc=W, ec=K, lw=1.3, zorder=9)); a.add_patch(Circle((77, 57.5), 4.6, fc=M, ec=K, lw=1, zorder=11)); a.add_patch(Circle((77.3, 57.5), 6.2, fc="none", ec=K, lw=2.2, zorder=10)); a.add_patch(Ellipse((84, 57.5), 2.6, 6, fc="none", ec=K, lw=2, zorder=12)); line(a, [83.4, 95], [57.5, 57.5], 2, K, 13); say(a, 81, 67.6, "from above", 6, c=D, z=14)
def p8(a):
    box(a, 4, 10, 130, 44, W, K, 1.2, 1); say(a, 9, 15, "board, 60 cm or longer", 7, "left"); ruler(a, 6, 28, 66, 6.5, 30); [say(a, 6 + 22 * i, 25, str(10 * i), 6.4) for i in range(1, 3)]; scale(a, 22, 36, 34, "0.0 kg", 11); [a.add_patch(Rectangle((x, 26.6), 4, 9.4, fc=M, ec=K, lw=.6, zorder=7, alpha=.9)) for x in (4.6, 69)]; say(a, 58, 21, "tape", 7); line(a, [62, 70], [21.5, 26.5], .7); th = np.linspace(0, 1, 40); line(a, -6 + 28 * th, 44 + 1.6 * np.sin(th * 9), 1.5); line(a, [56, 61], [43.8, 43.8], 2.4); a.add_patch(Ellipse((65, 43.8), 9, 11, fc="none", ec=K, lw=2.6, zorder=4)); slip(a, 80, 13, "1", 13); arrow(a, (74, 43.8), (95, 43.8), 2, M, 4, 12)
    point(a, "cord just slack", (17, 66), (10, 45)); say(a, 86.5, 30.5, "slip", 7.4); say(a, 84, 66, "the scale's way", 7.4); line(a, [84, 84], [63, 46], .7); point(a, "0.0 first, then pull", (49, 66), (40, 49)); say(a, 70, 5, "seen from above", 7.2, c=D)
def top(a, x, y, fc, k=1, turn=1): a.add_patch(Ellipse((x, y), 9 * k, 15 * k, fc=fc, ec=K, lw=1, zorder=6)); a.add_patch(Circle((x, y), 3.7 * k, fc=W, ec=K, lw=1, zorder=7))
def p9(a):
    a.add_patch(Rectangle((0, 27), 100, 18, fc=L, ec="none", zorder=0)); [line(a, [x, x + 6], [27, 45], .5, M, 0) for x in range(-2, 100, 7)]; line(a, [0, 100], [45, 45], .8, D, ls=(0, (4, 2))); line(a, [0, 100], [27, 27], .8, D, ls=(0, (4, 2)))
    a.add_patch(Circle((12, 36), 2.6, fc=D, ec=K, zorder=5)); line(a, [12, 58], [36, 36], 1.5); box(a, 31, 32, 6, 8, W, K, .9, 5); box(a, 55, 31.5, 28, 9, W, K, 1, 3); box(a, 57, 33.5, 9, 5, D, K, .8, 5); a.add_patch(Circle((70, 36), 2.2, fc="none", ec=K, lw=1.8, zorder=5)); line(a, [66, 68], [36, 36], 1.8, z=5)
    a.add_patch(Ellipse((73, 17), 17, 9, fc=M, ec=K, lw=1, zorder=6)); a.add_patch(Circle((73, 17), 4, fc=W, ec=K, lw=1, zorder=7)); [line(a, [73 + s * 5, 71.4 + s * 1.2], [20, 34.6], 4, K, 6) or line(a, [73 + s * 5, 71.4 + s * 1.2], [20, 34.6], 2.6, M, 7) for s in (-1, 1)]
    a.add_patch(Ellipse((79, 56), 17, 9, fc=W, ec=K, lw=1, zorder=6)); a.add_patch(Circle((79, 56), 4, fc=W, ec=K, lw=1, zorder=7)); box(a, 60, 47, 6, 3.4, D, K, .8, 8); line(a, [59, 63, 67], [51, 47.4, 51], 1.4, K, 7)
    say(a, 71, 8, "student, one knee down", b=True); say(a, 63, 66, "phone on a stand, adult beside it", 7, b=True); say(a, 12, 42, "piece", 7.2); say(a, 34, 49, "towel", 7.2); say(a, 92, 36, "keep\nout", 8, b=True); say(a, 17, 20, "everybody else:\n3 m away", 7.4); say(a, 17, 6, "seen from above", 7.2, c=D)
def p10(a):
    box(a, 8, 10, 74, 46, D, K, 1.2, 2, 3); box(a, 13, 13.5, 62, 39, W, K, .6, 3); a.add_patch(Circle((78.6, 33), 1.7, fc=W, ec=K, zorder=4)); ruler(a, 13, 27, 62, 6, 24); scale(a, 24, 35, 30, "2.4", 12); line(a, [13, 24], [42, 42], 1.4, z=5); slip(a, 60, 14.8, "1", 11); a.add_patch(Circle((17.5, 19), 1.8, fc=K, ec=K, zorder=6)); say(a, 21, 19, "film: example", 7, "left")
    arrow(a, (55, 42), (72, 42), 2.4, K, 8, 13); say(a, 45, 68, "pull: 1 cm every 2 seconds", b=True); say(a, 45, 61, "(phone 2 ticks once a second)", 7.2); say(a, 91.5, 36, "adult\ncalls\nSTOP\nat 15 kg", 7, b=True); say(a, 50, 5, "in the film: scale, ruler, slip. Not the piece", 7.2)
def p11(a):
    box(a, 4, 10, 40, 50, W, K, 1.1, 2); say(a, 24, 66, "then the adult writes", 7.6, b=True); say(a, 24, 56.6, "form, thick stick", 7.6, b=True); say(a, 8, 50.5, "no.", 7.4, "left"); say(a, 22, 50.6, "1", 11, "left", True); line(a, [17, 40], [47, 47], .6, M); say(a, 8, 43, "kg, first 5 cm", 7.4, "left"); say(a, 24, 37, "leave empty", 7.2, c=D); line(a, [8, 40], [33, 33], .6, M); say(a, 11.5, 26, "out", 7.6); say(a, 22, 26, "limit", 7.6); say(a, 34, 26, "broke", 7.6); say(a, 14, 19, "stone", 7.6); say(a, 29, 19, "slipped", 7.6); a.add_patch(Ellipse((11.5, 26), 10, 6.4, fc="none", ec=K, lw=1.7, zorder=8)); say(a, 25, 5.5, "limit = still in at 15 kg", 7)
    soil(a, 22, 50, 100); real(a, "thick_stick", 64, 72, .4); a.add_patch(Polygon([(58.2, 35), (69.8, 33), (70.5, 41), (58, 43)], fc=W, ec=K, lw=1.1, zorder=6)); say(a, 64.2, 38, "cloth", 7.2); point(a, "white crack\nhere? Do not\nuse it again", (87, 60), (69, 49.5), s=7); line(a, [59.2, 68.8], [49, 50], 1.6, W, 6)
    a.add_patch(Polygon([(66, 22), (68, 4), (72, 4), (80, 22)], fc=W, ec=K, lw=1, zorder=2)); ruler(a, 82, 22.6, 17, 4, 8); box(a, 81, 34, 16, 9, D, K, 1, 5, 1.2); a.add_patch(Circle((89, 38.5), 2.6, fc=W, ec=K, zorder=6)); [line(a, [89 + s * 3, 89 + s * 8 - 4], [33, 27.5], .7, D, ls=(0, (2, 2))) for s in (-1, 1)]; say(a, 88.5, 10.5, "fill all\nholes after\nthe last\nround", 6.6, b=True)
def p12(a):
    box(a, 4, 26, 38, 25, D, K, 1.1, 2, 2); box(a, 7.5, 28.5, 31, 20, W, K, .5, 3); scale(a, 11, 34, 16, "2.4", 7); slip(a, 31.4, 40.6, "1", 6.5); ruler(a, 7.5, 29.5, 31, 3, 14); say(a, 23, 62, "1. a third person\nreads the film", 7.8, b=True); say(a, 25, 16, "highest kg in the first\n5 cm on the ruler, from\nwhere 0.0 ends", 7.2); say(a, 49.5, 46, "form", 7, b=True); arrow(a, (43.5, 38), (55.5, 38), 2.4, s=14)
    box(a, 57, 4, 40, 60, D, K, 1.2, 2, 3); box(a, 59.5, 8, 35, 52, W, K, .5, 3); say(a, 77, 56, "Garden pull test", 6.8, b=True); say(a, 77, 50.4, "round 1, thick stick", 6.4); say(a, 77, 43.6, "Highest kg in the\nfirst 5 cm", 6.4); box(a, 65, 29, 24, 9.5, W, K, 1.4, 4); say(a, 77, 33.6, "2.4", 11, b=True); box(a, 62, 14, 30, 8, K, K, 1, 4); say(a, 77, 18, "Save this pull", 6.6, b=True, c=W); say(a, 77, 69, "2. you type it", 7.8, b=True)
def rich(fig, x, y, t, width, s, lh):
    """text with **bold** words, broken at the width (all in mm), returns the y under it"""
    r = fig.canvas.get_renderer(); X = x; b = False; sp = s * .278 * .3528
    for part in t.split("**"):
        for w in part.split():
            q = fig.text(0, 0, w, fontsize=s, fontweight="bold" if b else "normal"); n = q.get_window_extent(r).width / fig.dpi * 25.4
            if X > x and X + n > x + width: X = x; y -= lh
            if w in ".,": X -= sp
            q.set_position((X / 210, y / 297)); q.set_va("baseline"); X += n + sp
        b = not b
    return y - lh
def main():
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4), dpi=300); fig.text(10 / 210, 286.5 / 297, TITLE, fontsize=19, fontweight="bold"); rich(fig, 10, 280.4, TOP, 190, 9.2, 4)
    w, h, gap = 61.6, 44.4, 2.6; y0 = 264.5
    for i, f in enumerate((p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12)):
        x, y = 10 + (i % 3) * (w + gap), y0 - (i // 3) * 61.2 - h; a = fig.add_axes([x / 210, y / 297, w / 210, h / 297]); a.set_xlim(0, W0); a.set_ylim(0, H0); f(a); a.set_xlim(0, W0); a.set_ylim(0, H0); a.set_xticks([]); a.set_yticks([]); [s.set_linewidth(1) for s in a.spines.values()]
        fig.text((x + 3.6) / 210, (y - 5) / 297, str(i + 1), ha="center", va="center", fontsize=11.5, color=W, fontweight="bold", bbox=dict(boxstyle="circle,pad=.22", fc=K, ec=K)); rich(fig, x + 8.6, y - 4, CAP[i], w - 9, 8.4, 3.45)
    fig.text(0, 0, ""); rich(fig, 10, 16.2, END, 190, 9.2, 4); fig.savefig(H + "/STRIP.pdf", metadata={"CreationDate": None, "Title": TITLE}); plt.close(fig)
if __name__ == "__main__": main(); print("STRIP.pdf")
