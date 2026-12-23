import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
C = json.load(open('docs/next_version/system_sum/compare.json')); f, (a, b) = plt.subplots(2, 1, figsize=(11, 8.6), gridspec_kw=dict(height_ratios=[1, 1.15]))
a.axhspan(-14, 0, color='#ead9b5'); a.add_patch(Rectangle((0, 3), 40, 9, color='#2a6fbb'))
for x in (5, 35): a.add_patch(Circle((x, 0), 6, color='#444')); a.plot([x], [0], 'wo', ms=4)
a.add_patch(FancyBboxPatch((14, 12), 14, 5, boxstyle='round,pad=.3', color='#d9822b')); a.text(21, 21.5, 'everything on top:\n0.8 kg at most', ha='center', va='bottom', fontsize=11)
a.plot([40, 250], [7, -5], color='k', lw=1.4); a.fill([250, 263, 258, 246], [-4, -8, -12, -8], color='#d9822b'); a.annotate('', (43, 6.7), (43, 0), arrowprops=dict(arrowstyle='<->')); a.text(46, 10.5, 'line at most 12 cm\nabove the sand', fontsize=11, va='bottom')
a.annotate('', (-14, 7), (-1, 7), arrowprops=dict(arrowstyle='<|-', lw=1.5)) if False else None
for x0, x1, t in ((40, 230, 'way left for the rover: about 2 m'), (230, 280, 'rest\n0.5 m'), (280, 400, 'anchor drags 1.2 m\nbefore it holds')): a.annotate('', (x1, -20), (x0, -20), arrowprops=dict(arrowstyle='<->')); a.text((x0+x1)/2, -23, t, ha='center', va='top', fontsize=11)
a.plot([250, 400], [-5, 2], color='#999', ls=':'); a.plot([395], [3], marker='v', color='#d9822b', ms=11); a.text(395, 9, 'anchor lands here,\nat least 3.7 m out', ha='center', fontsize=11); a.text(165, 12, 'winch 30 N, stops before the rover tips', ha='center', fontsize=11); a.text(24, -11.5, 'wheels turn slowly with it', ha='center', fontsize=10)
a.set_xlim(-12, 430); a.set_ylim(-40, 38); a.axis('off'); a.set_title('Stuck rover of up to 5 kg in dry sand: what the machine must do (not to scale)', loc='left', fontsize=13)
names = ["today: launcher 6.0 + battery, scoop", "half way B 3.2 + battery, scoop", "light launcher 0.51 + battery 0.08, scoop", "light launcher, plough 250 g"]; lab = ['today, 6.5 kg', 'half way, 3.4 kg', 'light, 0.7 kg, scoop', 'light, 0.85 kg, plough']
col = dict(green='#4c9f70', open='#e8c45a', NO='#c8594f'); cols = [(sl, st) for st in ('turning', 'dead') for sl in (0, 15)]
for i, n in enumerate(names):
    b.text(-.75, -i, lab[i], ha='right', va='center', fontsize=11)
    for j, (sl, st) in enumerate(cols):
        for k, m in enumerate((2, 3, 5, 10)):
            r = [q for q in C if q[0] == n and q[1] == sl and q[2] == st and q[3] == m][0]; x = j*4.5+k; b.add_patch(Rectangle((x-.46, -i-.42), .92, .84, color=col[r[4]])); b.text(x, -i, {'green': 'yes', 'open': 'open', 'NO': 'no'}[r[4]], ha='center', va='center', fontsize=9.5, color='k' if r[4] == 'open' else 'w')
            if i == 0: b.text(x, .55, f'{m} kg', ha='center', va='bottom', fontsize=9.5)
    if i == 0:
        for j, (sl, st) in enumerate(cols): b.text(j*4.5+1.5, 1.0, f"wheels {st},\n{'level' if sl == 0 else '15 degrees uphill'}", ha='center', va='bottom', fontsize=11)
b.set_xlim(-5.4, 17.2); b.set_ylim(-3.7, 2.1); b.axis('off'); b.set_title('Which rover (weight without the launcher) can it free? Calculated, nothing tested', loc='left', fontsize=13)
f.tight_layout(); f.savefig('docs/next_version/system_sum/system.png', dpi=130)
