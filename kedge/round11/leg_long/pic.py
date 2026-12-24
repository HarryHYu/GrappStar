"""Sketch for LEG_LONG_FOOT.md.  python pic.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../../../docs/build/dart_one_evening", H]; from pictures import *; import fold, manifold3d as m3, trimesh, math
T = lambda M: (lambda m: trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)))(M.to_mesh())
leg = fold.load("righting_leg"); lng = fold.longer(leg); ext = lng-leg; names = [n for n in ("frame", "cover_top", "cover_belly", "tail_plate", "nose", "cap_L", "cap_R", "drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger")]
body = [(n, fold.load(n)) for n in names]; G, B, N = "#c9ccd1", "#9c5a1c", "#2f8f4e"
grey = lambda n: "#e3e5e8" if n.startswith("cover") or n in ("nose", "tail_plate") else G
f, ax = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=80)
back = [(T(M.trim_by_plane((1, 0, 0), 95.)), grey(n)) for n, M in body if M.bounding_box()[3] > 95]+[(T(leg.trim_by_plane((1, 0, 0), 95.)), B), (T(ext), N)]
C, _ = view(back, -40, 38, w=900, h=620); ax[0].imshow(C); ax[0].axis("off"); ax[0].set_title("Leg folded on the back of the dart.\nGreen: the new half of the foot, 4.35 mm towards the nose", fontsize=13)
def swing(M): return M.translate((-33, 0, -14.5)).rotate((0, 178, 0)).translate((33, 0, 14.5))
def swing2(M): return M.translate((-33, 0, -14.5)).rotate((0, -178, 0)).translate((33, 0, 14.5))
allp = [(T(M), grey(n)) for n, M in body if not n.startswith("drill")]+[(T(swing2(leg)), B), (T(swing2(ext)), N)]
C, _ = view(allp, -40, 30, w=1000, h=620); ax[1].imshow(C); ax[1].axis("off"); ax[1].set_title("Leg out in front (drills not drawn).\nThe foot reaches just as far as before", fontsize=13)
f.tight_layout(); f.savefig(H+"/long_foot.png"); print(ext.volume())
