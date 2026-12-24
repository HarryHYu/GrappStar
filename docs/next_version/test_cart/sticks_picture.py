"""img/sticks_and_pins.png: where the sticks are tied on the printed cart, wheel and pin cut from the drawing.  python sticks_picture.py"""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import six_rounds as X
from cart import *
plt.rcParams["font.family"] = ["Liberation Sans", "DejaVu Sans"]
def cutout(m, y0):
    s = m.section([0, 1, 0], [0, y0, 0]); return [np.asarray(e)[:, [0, 2]] for e in s.discrete]
f, ax = plt.subplots(1, 2, figsize=(12, 4.3)); f.subplots_adjust(.01, .01, .99, .86, .03)
for a, rot, deg, title in ((ax[0], 0, (-31, -28), "LOCKED: sticks at 11 o'clock,\npins in their holes"), (ax[1], None, (-61, -61), "TURNED, start: sticks at 10 o'clock.\nPins in only while you dig")):
    a.set_aspect("equal"); a.axis("off"); a.set_xlim(-365, 215); a.set_ylim(-12, 335); a.set_title(title, fontsize=16)
    a.fill_between([-365, 215], -12, R, color="#ead9b5", lw=0); a.add_patch(plt.Rectangle((-LONG/2, TOP-T), LONG, 9, color="#5b8db8", lw=0, zorder=1))
    for s, d in zip((1, -1), deg):
        w = X.turned_wheel(s, 0 if rot == 0 else (-30 if s > 0 else -33)); y0 = HALF+.8+HUBH-3
        for p in sorted(cutout(w, y0), key=lambda q: -abs(np.ptp(q[:, 0])*np.ptp(q[:, 1]))): a.plot(*p.T, color="#333", lw=2, zorder=3)
        for p in cutout(put_pin(s, 1), y0): a.fill(*p.T, color="#d2542a", zorder=4)
        off = 14*s if rot is None else 10.5*s; c = box(*sorted((off, off+10*s)), y0-1, y0+1, -40, 280); c.apply_transform(trimesh.transformations.rotation_matrix(math.radians(d), [0, 1, 0])); c.apply_translation((s*XA, 0, R))
        for p in cutout(c, y0): a.fill(*p.T, color="#d9822b", alpha=.6, zorder=5)
    a.annotate("", (212, R+3), (152, R+3), arrowprops=dict(arrowstyle="-|>", lw=2)); a.text(182, R+12, "pull", ha="center", fontsize=13)
ax[0].text(-360, 190, "orange: stick, tied\nto the two thin\nspokes that stand\nin one line", color="#8a4f12", fontsize=13, va="center"); ax[0].text(-360, 90, "red: pin, in the\nhole of the thick\nspoke", color="#b03d17", fontsize=13, va="center"); ax[1].text(20, 215, "red: pin, now just\nbeside the thick spoke", color="#b03d17", fontsize=13, va="top")
f.savefig(HERE+"/img/sticks_and_pins.png", dpi=110)
