"""AFTER reading HARDNESS.md: my model once more, but with THEIR hardness (half of the book value in the top 2 cm, as they take it) and stickiness that
goes with it (c = q / 50 to q / 25). Then: which of the two doubts moves the answer more. Shares in % for the worst point between 1.5 and 20 mm."""
import sys, io, contextlib, json, numpy as np
sys.path.insert(0, 'docs/review/attack_dart/evidence')
with contextlib.redirect_stdout(io.StringIO()): import bite_own as B
n = B.n; U, LU = B.U, B.LU; print('their hardness, half at the surface'); H = {'dug bed': (.1, .5), 'settled loam': (.3, 1.1), 'lawn': (.45, 1.5)}
def share(q, c, R):
    w = (q[:, None]*B.area*R[:, None]-(U(.15, .6)*.8*c)[:, None]*B.cyl).max(1); return np.percentile(w, (10, 50, 90)).round(1), {k: int(round((U(*v) >= w).mean()*100)) for k, v in B.AV.items()}
for s, (a, b) in H.items():
    q = LU(a, b); c = q/U(25, 50); print(' ', s, 'q', np.percentile(q, (10, 50, 90)).round(2))
    for nm, R in (('my turning help, R 0.1 to 0.5', LU(.1, .5)), ('their turning help, R 0.4 to 0.8', LU(.4, .8)), ('as in sand, R 0.06 to 0.10', LU(.06, .1))): w, sh = share(q, c, R); print('    ', nm, ': push needed', w, 'N; gets in', sh)
A = B.area.max(); print('core area at 20 mm %.0f mm2. Push at 20 mm for q x R = 0.05 / 0.1 / 0.2 MPa: %s N' % (A, (A*np.array([.05, .1, .2])).round(1)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, tip_push as T
f, ax = plt.subplots(2, 1, figsize=(8, 7.4)); 
for x, th, out, t in ((ax[0], 17.5, False, 'Points just touch: 0.56 N straight down on each'), (ax[1], 40, False, 'Arms push on, points do not bite: the tail goes up, still 0.54 N each')):
    ang, xs, xt, xg, rp, pv = T.stand(th, out); c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang)); h = T.hull(T.body); h = np.vstack([h, h[:1]]); g = np.c_[h[:, 0]*c-h[:, 1]*s, h[:, 0]*s+h[:, 1]*c]; z0 = g[:, 1].min()
    x.fill(g[:, 0], g[:, 1]-z0, color='#dfe7f0', ec='#2a6fbb'); x.plot([pv[0], xt], [pv[1], 0], color='#d9822b', lw=5, solid_capstyle='butt'); x.axhline(0, color='#7a5c3a', lw=2); zg = 22+(xg-xs)*s*.9
    ar = lambda X, Y, dx, dy, txt, tx, ty, ha='center': (x.annotate('', (X+dx, Y+dy), (X, Y), arrowprops=dict(arrowstyle='-|>', color='k', lw=1.6)), x.text(tx, ty, txt, ha=ha, va='center'))
    ar(xg, zg, 0, -20, 'weight 2.5 N', xg-4, zg-12, 'right'); N = T.push(th, out, 0, 8, .6)['down']*2; ar(xt, -34, 0, 32, f'{N:.1f} N on both points', xt+5, -24, 'left'); ar(xs, -34, 0, 32, f'{T.W-N:.1f} N on the nose', xs-5, -24, 'right'); ar(rp[0], rp[1], 32, 4, 'rope: 0, 1 or 3 N', rp[0]+36, rp[1]+6, 'left')
    x.set_xlim(-60, 290); x.set_ylim(-42, 118 if ang else 62); x.set_aspect('equal'); x.axis('off'); x.set_title(t, loc='left', fontsize=12)
f.tight_layout(); f.savefig('docs/review/attack_dart/fig5_push.png', dpi=140)
