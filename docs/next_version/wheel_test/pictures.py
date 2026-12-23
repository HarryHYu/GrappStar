"""img/cart.png, img/setup.png   python pictures.py"""
import os, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patches as mp
from mpl_toolkits.mplot3d.art3d import Poly3DCollection; from shapely.geometry import Polygon; from shapely.ops import unary_union; from shapely import affinity as af
from cart import *; plt.rcParams['font.family'] = ['Liberation Sans', 'DejaVu Sans']; COL = dict(frame='#2a6fbb', wheel='#555555', screw='#c9c9c9', pin='#d9822b')
def shot(parts, el, az, px=1100, n=5000000):
    """picture with a depth buffer: many points on all surfaces, the nearest one wins"""
    e, z = np.radians(el), np.radians(az); d = np.array([np.cos(e)*np.cos(z), np.cos(e)*np.sin(z), np.sin(e)]); r = np.array([-np.sin(z), np.cos(z), 0]); u = np.cross(d, r); li = np.array([.25, -.55, .8]); li /= np.linalg.norm(li); P = []; C = []; tot = sum(m.area for _, m in parts); rng = np.random.default_rng(1)
    for k, m in parts:
        q, i = trimesh.sample.sample_surface(m, int(n*m.area/tot)+1, seed=1); N = m.face_normals[i]; v = N@d > 0; c = np.array(matplotlib.colors.to_rgb(next(x for w, x in COL.items() if k.startswith(w)))); P.append(q[v]); C.append(np.clip(c*(.5+.6*np.clip(N[v]@li, 0, 1))[:, None], 0, 1))
    P, C = np.vstack(P), np.vstack(C); X, Y, D = P@r, P@u, P@d; s = (px-20)/np.ptp(X); ix = ((X-X.min())*s+10).astype(int); iy = ((Y.max()-Y)*s+10).astype(int); o = np.argsort(D); im = np.ones((iy.max()+11, px, 3)); im[iy[o], ix[o]] = C[o]; from PIL import Image, ImageFilter; return Image.fromarray((im*255).astype('uint8')).filter(ImageFilter.MedianFilter(5))
if __name__ == '__main__':
    os.chdir(H); f = plt.figure(figsize=(12, 3.9)); a = f.add_axes([0, 0, .5, 1]); a.imshow(shot(assembled(), 24, -58)); a.set_axis_off()
    for t, y, c in (('blue: the frame. Coins are taped on top', .82, COL['frame']), ('grey: four wheels, 4 cm, each turns on one screw M3 x 8', .62, '#333'), ('orange: paperclip wire through wheel and frame.\nIn = wheel blocked. Out = wheel turns', .37, '#b5651d'), ('small hole at the front: the thread', .2, '#333')): f.text(.52, y, t, fontsize=14, color=c)
    f.savefig('img/cart.png', dpi=110); plt.close(f)
    f, ax = plt.subplots(figsize=(12, 4.6)); ax.set_aspect('equal'); ax.set_axis_off(); ax.add_patch(mp.Rectangle((0, 0), 320, 45, color='#efe4cf', lw=0)); ax.plot([-2, -2, 322, 322], [52, -2, -2, 52], color='#555', lw=4); ax.add_patch(mp.Rectangle((-60, -22), 386, 18, color='#d9c3a0', lw=0)); ax.text(-55, -16.5, 'table', fontsize=11)
    sil = {n: unary_union([Polygon(t).buffer(.01) for t in m.triangles[:, :, [0, 2]] if Polygon(t).area > 1e-6]) for n, m in assembled() if n in ('frame', 'wheel-1-1', 'wheel1-1')}
    X0 = 92
    for n, g in sil.items():
        q = af.translate(g, X0, 45); [ax.fill(*p.exterior.xy, color=COL[n[:5]], lw=0) for p in (q.geoms if hasattr(q, 'geoms') else [q])]
    ax.add_patch(mp.Rectangle((X0-30, 62), 60, 9, color='#e0b030', lw=0)); ax.text(X0, 76, 'coins, taped on: 185 g together', ha='center', fontsize=12)
    [ax.plot([X0+s*50], [45], 'o', color='w', ms=4) for s in (-1, 1)]
    ax.plot([X0+61.5, 318], [50, 61], color='#222', lw=1.2); g = [Polygon([(-9, 0), (9, 0), (9, -16), (5.5, -16), (5.5, -4), (-4.5, -4), (-4.5, -16), (-9, -16)]), Point(0, 0).buffer(9).intersection(box(-9, 0, 9, 9))]; g = af.translate(unary_union(g), 322, 52); ax.fill(*g.exterior.xy, color='#444', lw=0)
    ax.plot([322, 328, 331, 331], [61, 59, 52, -75], color='#222', lw=1.2); ax.add_patch(mp.Polygon([(314, -75), (348, -75), (343, -118), (319, -118)], color='#f47230', lw=0)); ax.add_patch(mp.Rectangle((300, -150), 66, 10, color='#bbb', lw=0))
    for t, x, y in (('guide on the rim', 338, 66), ('cup. Pour salt in slowly', 355, -100), ('towel on a stool, 25 cm below', 372, -149), ('salt 45 mm deep', 215, 8)): ax.text(x, y, t, fontsize=12)
    ax.text(-62, 98, 'wheels sunk until the salt reaches the middle of the screw holes', fontsize=12); ax.annotate('', (X0+110, -9), (X0+70, -9), arrowprops=dict(arrowstyle='<->', color='#555')); ax.text(X0+90, -19.5, '4 cm of way', ha='center', fontsize=11)
    ax.set_xlim(-62, 560); ax.set_ylim(-155, 105); f.savefig('img/setup.png', dpi=120, bbox_inches='tight')
