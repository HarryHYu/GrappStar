"""img/cord.png: one cord with two loops, no knot has to be untied.  python cord.py"""
import os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Circle, FancyBboxPatch
plt.rcParams["font.family"] = ["Liberation Sans"]; H = os.path.dirname(os.path.abspath(__file__)); f, A = plt.subplots(1, 4, figsize=(15, 3.5), dpi=130)
def cord(a, x, y, c="#c9772b", z=3): a.plot(x, y, color="k", lw=8.5, zorder=z, solid_capstyle="butt"); a.plot(x, y, color=c, lw=6, zorder=z+.1, solid_capstyle="butt")
t = np.linspace(-np.pi/2, np.pi/2, 40); knot = lambda a, x: a.add_patch(FancyBboxPatch((x-.35, -.42), .7, .84, boxstyle="round,pad=0.05,rounding_size=.3", fc="#c9772b", ec="k", lw=1.3, zorder=6))
a = A[0]; cord(a, [0, 5], [.3, .3]); cord(a, 5+.3*np.cos(t), .3*np.sin(t)); cord(a, [2, 5], [-.3, -.3]); a.annotate("", (2, -1), (5.3, -1), arrowprops=dict(arrowstyle="<->", lw=1.6)); a.text(3.65, -1.55, "15 cm", ha="center", fontsize=15); a.set_title("1  Fold the end back", fontsize=17)
u = np.linspace(-np.pi*.93, np.pi*.93, 90); loop = lambda a, x, s=1: cord(a, x+s*(1.3+1.3*np.cos(u)), .75*np.sin(u))
a = A[1]; cord(a, [0, 2.7], [.12, .12]); cord(a, [1.7, 2.7], [-.3, -.3]); loop(a, 3); knot(a, 2.9); a.set_title("2  Tie one plain knot with\nthe doubled cord: a loop", fontsize=17); a.text(2.9, -1.55, "pull it tight", ha="center", fontsize=15)
a = A[2]; cord(a, [.9, 4.6], [0, 0]); knot(a, .9); loop(a, .75, -1); knot(a, 4.6); loop(a, 4.75); a.set_title("3  The same at the other end", fontsize=17); a.text(2.75, -1.55, "2 m from loop to loop", ha="center", fontsize=15); a.set_xlim(-2.3, 7.8)
a = A[3]; a.add_patch(Circle((1.4, 0), .8, fc="#8d99a6", ec="k", lw=1.3, zorder=4)); a.text(1.4, 0, "piece\nor eye", ha="center", va="center", fontsize=13, zorder=9)
v = np.linspace(np.pi*.2, np.pi*1.8, 90); cord(a, 1.4+1.0*np.cos(v), 1.0*np.sin(v)); cord(a, [2.2, 2.85], [.6, .22]); cord(a, [2.2, 2.85], [-.6, -.22]); w = np.linspace(-np.pi/2, np.pi/2, 40); cord(a, 2.85+.18*np.cos(w), .42*np.sin(w), z=3); cord(a, [2.55, 5.8], [0, 0], z=5); a.add_patch(FancyBboxPatch((5.8, -.45), 1.3, .9, boxstyle="round,pad=.05", fc="#eee", ec="k", lw=1.3)); a.text(6.45, 0, "scale", ha="center", va="center", fontsize=13)
a.set_title("4  Loop round the piece or through the\neye, the other end through the loop", fontsize=17); a.text(3.6, -1.55, "it pulls itself tight, then hook in the scale", ha="center", fontsize=15); a.set_xlim(0, 7.4)
for a in A: a.set_ylim(-1.9, 1.5); a.axis("off")
f.tight_layout(w_pad=2); f.savefig(H+"/img/cord.png"); plt.close(f)
