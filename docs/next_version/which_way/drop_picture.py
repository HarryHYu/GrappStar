"""ten_drops.png: the scoop of the ten drops, coins only for rows C and E: flat on top of the blade, half on each side of the arm.  python drop_picture.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../one_scoop', H + '/../anchor_c']
from scoop_cad import *; import importlib.util
s = importlib.util.spec_from_file_location('pc', H + '/../anchor_c/pictures.py'); pc = importlib.util.module_from_spec(s); s.loader.exec_module(pc); plt = pc.plt; plt.rcParams['font.family'] = ['Liberation Sans']
p = par(); m = solid(p); q, _ = piece(p); e = eye(p); BL, OR = '#257de0', '#f47230'
def top(x, y): return m.ray.intersects_location([[x, y, 12.]], [[0, 0, -1.]])[0][:, 2].max()      # the blade's upper face there
def coin(x, y): k = trimesh.creation.cylinder(11, 3, sections=32); k.apply_translation((x, y, top(x, y) + 1.5)); return k
C = [coin(p['L'] * .40, k * p['L'] * .17) for k in (-1, 1)]
f = plt.figure(figsize=(13, 5.2)); tip = np.array([p['L'], 0, 0]); R = trimesh.transformations.rotation_matrix(math.atan2(e[2], e[0] - tip[0]), [0, 1, 0])
for i, (x, v, t, z) in enumerate((([(m, BL)] + [(c, OR) for c in C], (38, -50), 'On nose and line end', 1.45), ([(q, BL)], (12, -40), 'How it prints: on its rear edge', 1.35))):
    ax = f.add_axes([.0 + .56 * i, .0, .56 - .12 * i, .92], projection='3d'); pc.draw(ax, x, R if i == 0 else None, view=v, z=z); f.text(.03 + .58 * i, .93, t, fontsize=22, weight='bold')
for t, (x, y) in {'hoop': (.325, .62), 'cord here': (.42, .11), 'coins: rows C and E only,\n4 g on each side of the arm': (.01, .13), 'front edge: thin, no filing': (.01, .03)}.items(): f.text(x, y, t, fontsize=24)
f.savefig(H + '/ten_drops.png', dpi=110)
