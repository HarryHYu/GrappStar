"""python pictures.py   draws every part as it is printed, the kit put together at the start and at the end, a cut, and the pull."""
import sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from mpl_toolkits.mplot3d.art3d import Poly3DCollection; from matplotlib.patches import Patch
from kit import *
COL = dict(screw="#c9772b", eye="#3c9d6b", handle="#8a5fa8", coupler="#c9a227", rail="#56606b", base="#8d99a6", carriage="#2f6f9f", motor_floor="#7fb2d6", motor="#222222", bottle="#b9dcef")
def draw(ax, ms, lim, view, zoom=1., alpha={}):
    L = np.array([.35, -.55, .75]); L /= np.linalg.norm(L); F, K = [], []
    for k, m in ms:
        m = m.subdivide_to_size(8, max_iter=14); c = np.array(matplotlib.colors.to_rgb(COL[k])); sh = .45+.55*np.clip(m.face_normals@L, 0, 1); F.append(m.triangles); K.append(np.c_[c[None]*sh[:, None], np.full(len(sh), alpha.get(k, 1.))])
    K = np.vstack(K); ax.add_collection3d(Poly3DCollection(np.vstack(F), facecolors=K, edgecolors=K, linewidths=.15)); ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_zlim(*lim[2]); ax.set_box_aspect([b-a for a, b in lim], zoom=zoom); ax.view_init(*view); ax.set_axis_off(); ax.set_proj_type("ortho")
def moved(m, dz): m = m.copy(); m.apply_translation((0, 0, dz)); return m
def kit(dz, bottle=False):
    c, _ = coupler(); o = [("base", base())]+[("rail", rail_cut(r, s)) for r, s in zip(rails(), (-1, 1))]+[("carriage", carriage(dz)), ("motor_floor", floor(dz)), ("motor", motor(dz)), ("coupler", moved(c, dz)), ("screw", moved(screw(), dz))]
    return o+([("bottle", cyl(42, Z_TRAY+TRAY+dz+.2, Z_TRAY+TRAY+dz+250))] if bottle else [])
def halfcut(ms): b = box(-200, 200, -200, 0, -200, 700); return [(k, cut(m, b)) for k, m in ms]
def parts_():
    P = printed(); P.pop('screw_long_point'); f = plt.figure(figsize=(15, 8)); names = dict(screw="screw, with its break-off stand", eye="eye for the line", handle="handle", coupler="coupler", rail="rail (2)", base="foot", carriage="carriage", motor_floor="floor of the motor box")
    for i, (k, m) in enumerate(P.items()):
        ax = f.add_subplot(2, 4, i+1, projection="3d"); e = m.extents.max()/2+2; c = m.bounds.mean(0); draw(ax, [(k, m)], [(q-e, q+e) for q in c], (28, -55), 1.35); ax.set_title(names[k], fontsize=13, y=.93)
    f.subplots_adjust(0, 0, 1, .97, 0, 0); f.savefig(HERE+"/img/parts.png", dpi=110); plt.close(f)
def together():
    f = plt.figure(figsize=(14, 10))
    for i, (dz, t, cutit) in enumerate(((WAY, "START: the point is just above the ground", 0), (0., "END: the rim lies on the ground", 0), (0., "END, cut through the middle", 1))):
        ax = f.add_axes([-.10+.33*i-(.03 if cutit else 0), -.02, .6, .96], projection="3d"); ms = kit(dz, bottle=not cutit); ms = halfcut(ms) if cutit else ms
        draw(ax, ms, [(-75, 75), (-75, 75), (-105, 480)] if not cutit else [(-65, 65), (-65, 65), (-105, 230)], (12, -62) if not cutit else (4, -90), 1.12 if not cutit else .98, dict(bottle=.25)); ax.patch.set_alpha(0); f.text(.19+.32*i, .955, t, ha="center", fontsize=13)
    f.legend(handles=[Patch(color=COL[k], label=n) for k, n in (("base", "foot"), ("rail", "rails"), ("carriage", "carriage"), ("motor_floor", "floor of the motor box"), ("motor", "drill motor"), ("coupler", "coupler"), ("screw", "screw"), ("bottle", "1.5 litre bottle"))], loc="lower center", ncol=8, frameon=False, fontsize=11); f.savefig(HERE+"/img/together.png", dpi=110); plt.close(f)
def points():
    f = plt.figure(figsize=(7, 7)); L = [(-20, 20), (-20, 20), (-104, 30)]
    for i, (k, t) in enumerate((("short", "SHORT point: print first"), ("long", "LONG point: the cure"))): ax = f.add_axes([-.05+.45*i, -.02, .65, .95], projection="3d"); draw(ax, [("screw", screw(k))], L, (10, -60), 1.15); ax.patch.set_alpha(0); f.text(.27+.45*i, .94, t, ha="center", fontsize=13)
    f.savefig(HERE+"/img/points.png", dpi=110); plt.close(f)
def pull():
    f = plt.figure(figsize=(13, 5)); ax = f.add_subplot(121, projection="3d"); draw(ax, [("screw", screw()), ("eye", eye())], [(-35, 45), (-40, 40), (-105, 32)], (14, -60), 1.4); ax.set_title("For the pull: slide away, eye over the head", fontsize=12)
    ax = f.add_subplot(122, projection="3d"); draw(ax, [("screw", screw()), ("handle", handle()), ("eye", eye())], [(-60, 60), (-40, 40), (-105, 32)], (24, -60), 1.4); ax.set_title("By hand: in to the right, out to the left", fontsize=12); f.subplots_adjust(0, 0, 1, .93, 0, 0); f.savefig(HERE+"/img/pull.png", dpi=110); plt.close(f)
if __name__ == "__main__": [dict(points=points, parts=parts_, together=together, pull=pull)[k]() for k in (sys.argv[1:] or ("parts", "together", "pull", "points"))]
