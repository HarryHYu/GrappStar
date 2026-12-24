"""Picture for LEG_ROUND_12.md: how the layers lie in the leg today, and lying on its side.  python leg_layers_pic.py"""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../../docs/build/dart_one_evening"); from pictures import *
z = np.load(H+"/../out39/righting_leg.npz"); leg = trimesh.Trimesh(z["v"], z["f"])
def slices(axis, step, x0, x1):
    o = []; lo, hi = leg.bounds[:, axis]; n = np.eye(3)[axis]; e = np.arange(lo, hi, step)
    b = trimesh.intersections.slice_mesh_plane(leg, [1, 0, 0], [x0, 0, 0], cap=True); b = trimesh.intersections.slice_mesh_plane(b, [-1, 0, 0], [x1, 0, 0], cap=True)
    for i, a in enumerate(e):
        q = trimesh.intersections.slice_mesh_plane(b, n, n*a, cap=False); q = trimesh.intersections.slice_mesh_plane(q, -n, n*(a+step), cap=False)
        if len(q.faces): o.append((q, "#e8a45c" if i % 2 else "#9c5a1c"))
    return o
f, ax = plt.subplots(2, 2, figsize=(12.5, 7.6), dpi=80)
for r, (axis, t1, t2) in enumerate(((2, "TODAY, lying on its back: the pull opens the ring\nbetween the layers (17 MPa, bad layers hold 12)", "the foot: the bend runs along the layers, strong"), (1, "ON ITS SIDE: the pull runs along the layers,\nonly 7 to 8 MPa between them", "the foot gets weak: 21 to 23 MPa if one end carries all.\nIt must become twice as long for this"))):
    for c, (x0, x1, cam, t) in enumerate(((-6, 24, (-60, 18), t1), (100, 126, (35, 25), t2))):
        C, to = view(slices(axis, .8, x0, x1), *cam, w=900, h=480); a = ax[r][c]; a.imshow(C); a.axis("off"); a.set_title(t, fontsize=13)
f.tight_layout(); f.savefig(H+"/pics/leg_layers.png"); print("ok")
