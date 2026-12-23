from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle, Circle
plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans"}); OUT = os.path.join(os.path.dirname(__file__), "..", "img"); os.makedirs(OUT, exist_ok=True)
RED, BLU, GRY, STL = "#c2352b", "#2f6fb0", "#c9ccd1", "#8a9099"
def fill(ax, cs, **k):
    from matplotlib.path import Path; from matplotlib.patches import PathPatch
    v, c = [], []
    for p in cs.to_polygons():
        p = np.vstack([p, p[:1]]); v += list(p); c += [Path.MOVETO] + [Path.LINETO] * (len(p) - 2) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v, c), **k))
# 1 rib and slot
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
g = model("launch_drive_gear").slice(9.0); fill(ax[0], g, fc=GRY, ec="#555")
t = np.radians(np.linspace(-14, 14, 80)); half = 1.5
o = [(23.5 * np.cos(a), 23.5 * np.sin(a)) for a in t if abs(23.5 * np.sin(a)) >= half]
up = [q for q in o if q[1] > 0][::-1]; dn = [q for q in o if q[1] < 0][::-1]
ax[0].add_patch(MP(up + [(np.sqrt(23.5**2 - half**2), half), (22.0, half), (22.0, -half), (np.sqrt(23.5**2 - half**2), -half)] + dn + [(17, -5), (17, 5)], fc=STL, ec="k", alpha=.75))
for s in (1, -1): ax[0].add_patch(Rectangle((22.2, 1.5 if s > 0 else -2.8), 1.2, 1.3, fc=RED, ec="none"))
ax[0].set_xlim(18, 28.5); ax[0].set_ylim(-4.8, 4.8); ax[0].set_title("Outside: gear on plate 1 (light), steel ring (dark)")
ax[0].text(18.2, 0, "slot in the ring\n3 wide, 1.5 deep", va="center"); ax[0].text(18.2, -4.3, "red: 5.6 mm wide rib\nhits the steel", color=RED, va="center")
s = model("launch_gear_stub").slice(-2.0); fill(ax[1], s, fc=GRY, ec="#555")
a = np.radians(np.linspace(-32, 32, 80)); inn = [(10 * np.cos(q), 10 * np.sin(q)) for q in a]; h = 3.0
pts = [q for q in inn if q[1] <= -h] + [(np.sqrt(91), -h), (11.6, -h), (11.6, h), (np.sqrt(91), h)] + [q for q in inn if q[1] >= h]
ax[1].add_patch(MP(pts + [(15, 5.3), (15, -5.3)], fc=STL, ec="k", alpha=.75)); ax[1].add_patch(Rectangle((11.6, -2.8), 1.0, 5.6, fc=RED, ec="none"))
ax[1].set_xlim(6, 16.5); ax[1].set_ylim(-4.8, 4.8); ax[1].set_title("Inside: gear axle (light), steel ring (dark)")
ax[1].text(6.2, -4.0, "slot 6 wide,\n1.6 deep"); ax[1].text(12.75, 0, "red: rib\n1.0 too tall", color=RED, va="center")
for q in ax: q.set_aspect("equal"); q.set_xlabel("mm")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "1_bearing_ribs.png"), dpi=160); plt.close(fig)
# 2 fits
names = ["bearing in its gear (0.15, steel does not grow)", "lugs of the rails in the side plates (0.20)", "gear axle in the right side plate (0.20)", "round plate in the winch frame (0.20)", "winch shaft in its walls and plate (0.25)", "sled in the rail, up and down (0.25)", "five gear pairs", "drum on its shaft, collar on its screw"]
lim = [.15, .10, .10, .10, .125, .125, .14, .15]
fig, ax = plt.subplots(figsize=(10.5, 4.2))
for i, (n, l) in enumerate(zip(names, lim)): ax.barh(i, l, color=BLU); ax.text(l + .003, i, f"{l:g}", va="center")
ax.axvspan(0, .10, color="#2e8b57", alpha=.12); ax.axvspan(.10, .22, color=RED, alpha=.08)
ax.text(.05, -.85, "a normal good print", ha="center", color="#2e6b47"); ax.text(.185, -.85, "nearly everything binds", ha="center", color=RED)
ax.set_yticks(range(len(names)), names); ax.invert_yaxis(); ax.set_ylim(len(names) - .4, -1.25); ax.set_xlim(0, .22); ax.set_xlabel("mm that every printed face may be too fat before it binds")
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "2_how_fat_may_it_print.png"), dpi=160); plt.close(fig)
# 3 one push of the crank in the emergency
fig, ax = plt.subplots(figsize=(10.5, 3.1))
for x0, x1, c, tx in ((0, 36, "#d9a441", "free play:\nmain shaft stands"), (36, 65.3, RED, "collar walks\nout of the drum"), (65.3, 90, "#2e8b57", "drum is free")):
    ax.barh(1, x1 - x0, left=x0, color=c, height=.55); ax.text((x0 + x1) / 2, 1, tx, ha="center", va="center", color="white" if c != "#d9a441" else "black")
ax.annotate("shot from READY:\nafter 21 degrees", (20.9, .72), (20.9, -.05), ha="center", arrowprops=dict(arrowstyle="->", lw=1.5))
ax.text(56, .1, "Shot anywhere left of 65: the drum still hangs on five gears\nand the crank. The line spins them up, the crank with them.", ha="center", va="center", color=RED)
ax.set_xlim(0, 90); ax.set_ylim(-.35, 1.45); ax.set_yticks([]); ax.set_xticks([0, 21, 36, 65, 90]); ax.set_xlabel("one push of the crank, degrees (after the handle was brought up)")
for s_ in ("top", "right", "left"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "3_emergency_push.png"), dpi=160)
