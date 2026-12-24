"""Pictures: where to look on the black body after a landing.  python pic.py -> look.png"""
import os, sys, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../../../docs/build/dart_one_evening", H+"/../leg_long"]; from pictures import *; import fold, manifold3d as m3, trimesh
T = lambda M: (lambda m: trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)))(M.to_mesh()); G, R = "#b9bdc4", "#d62728"
fr = fold.load("frame"); red = lambda M, bs: m3.Manifold.batch_boolean([M ^ m3.Manifold.cube((b[1]-b[0], b[3]-b[2], b[5]-b[4])).translate((b[0], b[2], b[4])) for b in bs], m3.OpType.Add)
def two(M, bs): r = red(M, bs); return [(T(M-r), G), (T(r), R)]
def crop(C): a = np.asarray(C)[..., :3]; b = (a < (250 if a.max() > 1 else .98)).any(2); i, j = np.flatnonzero(b.any(1)), np.flatnonzero(b.any(0)); return a[i[0]:i[-1]+1, j[0]:j[-1]+1]
f, ax = plt.subplots(1, 2, figsize=(11, 3.5), dpi=130)
C, _ = view(two(fr, [(54, 57.5, s*6 if s > 0 else -9.5, 9.5 if s > 0 else -6, 1.5, 9) for s in (1, -1)]+[(57, 68, 10.8 if s > 0 else -13.4, 13.4 if s > 0 else -10.8, -3, 5) for s in (1, -1)]), -50, 48, w=950, h=640); ax[0].imshow(crop(C)); ax[0].axis("off"); ax[0].set_title("Black body, covers off, nose end on the left", fontsize=15)
leg, dl, ag = fold.load("righting_leg"), fold.load("drill_leg_L"), fold.load("drill_leg_L_auger")
sh = lambda M: M.translate((0, 14, 0)); sc = two(leg, [(27, 39, -12, 12, 8, 21)])+[(T(sh(dl)), G)]+two(sh(ag), [(73, 96, 20, 60, 0, 25)])
C, _ = view(sc, 55, 32, w=950, h=640); ax[1].imshow(crop(C)); ax[1].axis("off"); ax[1].set_title("The leg's two rings, and the drill where it gets thin", fontsize=15)
f.tight_layout(); f.savefig(H+"/look.png")
