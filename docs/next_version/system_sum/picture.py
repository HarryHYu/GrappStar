"""system.png from limits.json.  python limits.py; python picture.py"""
import os, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); L = {(n, s, m): x for n, s, m, x, _, _ in json.load(open(H+'/limits.json'))['limits']}
f, (a, b) = plt.subplots(2, 1, figsize=(11, 8.8), gridspec_kw=dict(height_ratios=[1, 1.15]))
a.axhspan(-14, 0, color='#ead9b5'); a.add_patch(Rectangle((0, 3), 40, 9, color='#2a6fbb'))
for x in (5, 35): a.add_patch(Circle((x, 0), 6, color='#444')); a.plot([x], [0], 'wo', ms=4)
a.add_patch(FancyBboxPatch((14, 12), 14, 5, boxstyle='round,pad=.3', color='#d9822b')); a.text(21, 21.5, 'everything on top:\n0.84 kg as drawn', ha='center', va='bottom', fontsize=11)
S = 340/2.0; x0 = 47; y = lambda m: x0+m*S                          # metres in front of the winch to picture units
a.plot([40, y(1.56)], [7, -5], color='k', lw=1.4); e = y(1.56); a.fill([e, e+13, e+8, e-4], [-4, -8, -12, -8], color='#d9822b'); a.annotate('', (43, 6.7), (43, 0), arrowprops=dict(arrowstyle='<->')); a.text(48, 10.5, 'line at most 12 cm\nabove the sand', fontsize=11, va='bottom')
for p, q, t in ((0, .76, 'way left for the rover: 0.76 m\n(0.32 m after a short throw)'), (.76, 1.56, 'must stay free: 0.8 m\nnearer, the line lifts the scoop'), (1.56, 1.96, 'digs in\n0.4 m')): a.annotate('', (y(q), -19), (y(p), -19), arrowprops=dict(arrowstyle='<->')); a.text((y(p)+y(q))/2, -22, t, ha='center', va='top', fontsize=11)
a.plot([y(1.56), y(1.96)], [-5, 2], color='#999', ls=':'); a.plot([y(1.96)], [3], marker='v', color='#d9822b', ms=11); a.text(y(1.9), 9, 'scoop lands about\n2.1 m out (1.7 to 2.5)', ha='center', fontsize=11); a.text(205, 12, 'scoop holds about 30 N\n(19 to 50)', ha='center', fontsize=11); a.text(20, -11.8, 'wheels turn slowly', ha='center', fontsize=10)
a.set_xlim(-12, 425); a.set_ylim(-40, 38); a.axis('off'); a.set_title('The light launcher as it is drawn now, in dry sand (not to scale)', loc='left', fontsize=13)
names = ['today, 6.5 kg', 'half way, 3.4 kg', 'light, short throw 2.1 m', 'light, long throw 3.6 m']
for i, n in enumerate(names):
    b.text(-.75, -i, n, ha='right', va='center', fontsize=11)
    for j, sl in enumerate((0, 15)):
        for k, m in enumerate((2, 3, 5, 10)):
            v = L[n, sl, m]; x = j*4.6+k; c = '#c8594f' if v <= 0 else '#f3d3a0' if v < .3 else '#bcd6ec' if v < .8 else '#4c9f70'; b.add_patch(Rectangle((x-.46, -i-.42), .92, .84, color=c)); b.text(x, -i, 'no' if v <= 0 else f'{v:.2f}', ha='center', va='center', fontsize=11.5, color='w' if v <= 0 else 'k')
            if i == 0: b.text(x, .55, f'{m} kg', ha='center', va='bottom', fontsize=10)
    if i == 0: [b.text(j*4.6+1.5, 1.0, t, ha='center', va='bottom', fontsize=11) for j, t in enumerate(('level', '15 degrees uphill'))]
for i, (c, t) in enumerate((('#bcd6ec', 'works only if the wheels\nneed less than this number'), ('#f3d3a0', 'needs wheels better than\nmy best guess, 0.3'), ('#c8594f', 'no, even with wheels\nthat cost nothing'))): b.add_patch(Rectangle((9.1, -.35-i*1.2), .5, .7, color=c)); b.text(9.8, -i*1.2, t, va='center', fontsize=10.5)
b.set_xlim(-3.6, 13.4); b.set_ylim(-3.7, 2.1); b.axis('off'); b.set_title('How large may the wheel share be? (pull to move the stuck rover / its weight). Calculated, nothing tested', loc='left', fontsize=13)
f.tight_layout(); f.savefig(H+'/system.png', dpi=130)
