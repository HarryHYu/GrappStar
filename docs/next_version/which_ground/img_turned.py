"""img/turned.png: how to turn the wheels with sticks.  python img_turned.py   Sizes from ../test_cart (wheel 95 mm, axles 196 mm apart)"""
import os, math, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Circle, Rectangle
H = os.path.dirname(os.path.abspath(__file__)); plt.rcParams['font.family'] = ['Liberation Sans', 'DejaVu Sans']; R, B, L = 47.5, 196, 280
f, ax = plt.subplots(1, 3, figsize=(13, 3.75)); f.subplots_adjust(0, 0, 1, 1, .02)
for a, deg, x0, t in zip(ax, (60, 0, -60), (0, 20, 40), ('Start: sticks at 10 o\'clock', '2 seconds: upright', '4 seconds: 2 o\'clock, stop')):
    a.set_aspect('equal'); a.axis('off'); a.set_xlim(-290, 540); a.set_ylim(-75, 375); a.add_patch(Rectangle((-290, -75), 830, 75, color='#ead9b5', lw=0)); T = []
    a.add_patch(Rectangle((x0-22, 2.5), B+44, 10, color='#5b8db8', lw=0)); a.add_patch(Rectangle((x0-5, 13), B+10, 62, color='#cfe3f2', ec='#5b8db8')); a.text(x0+B/2, 44, 'bottles', ha='center', va='center', fontsize=13)
    for x in (x0, x0+B):
        a.add_patch(Circle((x, 0), R, fill=False, ec='#333', lw=4)); s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg)); [a.plot([x, x+R*math.sin(math.radians(q+deg))], [0, R*math.cos(math.radians(q+deg))], color='#777', lw=1.6) for q in range(0, 360, 60)]
        T.append((x-L*s, L*c)); a.plot([x+38*s, x-L*s], [-38*c, L*c], color='#d9822b', lw=5, solid_capstyle='round'); a.plot([x-R*.8*s], [R*.8*c], 's', color='k', ms=6); a.plot([x+R*.7*s], [-R*.7*c], 's', color='k', ms=6)
    a.plot([T[0][0]-15, T[1][0]+15], [T[0][1]]*2, color='#8a4f12', lw=5, solid_capstyle='round'); m = (T[0][0]+T[1][0])/2; a.annotate('', (m+75, T[0][1]+26), (m-35, T[0][1]+26), arrowprops=dict(arrowstyle='-|>', lw=2.4, color='#0e3d7e')) if deg >= 0 else None
    a.annotate('', (x0+B+175, 2), (x0+B+R+4, 2), arrowprops=dict(arrowstyle='-|>', lw=2, color='k')); a.text(x0+B+112, 12, 'pull', ha='center', fontsize=13); a.set_title(t, fontsize=16, y=.93)
ax[0].text(-285, 243, 'cross stick, tied loosely:\none hand here, on each side', fontsize=13, color='#8a4f12', va='center'); ax[0].text(-285, -55, 'sand up to the axles', fontsize=12); ax[1].text(268, 170, '28 cm', fontsize=14, color='#d9822b', va='center'); ax[2].text(-285, 150, 'cart has moved\n4 cm', fontsize=13); ax[1].text(-285, 150, 'black: tied to\nthe wheel twice', fontsize=13)
f.savefig(H+'/img/turned.png', dpi=110)
