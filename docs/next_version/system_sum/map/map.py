"""map.png and map.pdf (A4, landscape) from fields.json.  python fields.py; python map.py"""
import os, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
H = os.path.dirname(os.path.abspath(__file__)); plt.rcParams['font.family'] = ['Liberation Sans', 'DejaVu Sans']; plt.rcParams['pdf.fonttype'] = 42; INK, SOFT = '#191919', '#555555'
Q = json.load(open(H+'/fields.json')); M = sorted({q['m'] for q in Q}); G = {(q['sit'], q['slope'], q['m']): q for q in Q}
SURE = {'measured': ('#0e3d7e', 'w', 'measured by others'), 'twice': ('#2370cd', 'w', 'calculated twice, same answer'), 'once': ('#84b9f3', INK, 'calculated once'), 'guess': ('#ffffff', INK, 'rests on a guess')}
SIT = ['not yet stuck', 'wheels begin to slip', 'dug in, wheels turn', 'dug in, wheels dead']; NAME = ['Not yet stuck', 'Wheels begin\nto slip', 'Dug in,\nwheels turn', 'Dug in,\nwheels dead']
HOW = {(0, 0): 'measured', (0, 15): 'once', (1, 0): 'once', (1, 15): 'guess', (2, 0): 'guess', (2, 15): 'guess', (3, 0): 'twice', (3, 15): 'twice'}
BIG = {(0, 0): 'Drive back now', (0, 15): 'Drive back now', (1, 0): 'Stop, and drive back at once'}; SMALL = {(0, 0): '', (0, 15): 'only just enough grip', (1, 0): ''}
HELP = {(1, 15): ('Helper rover', 'half as heavy'), (2, 0): ('Helper rover', 'as heavy as the stuck one'), (2, 15): ('Helper rover', 'twice as heavy as the stuck one'), (3, 0): ('Nothing of ours', 'only a helper rover 3 to 5 times as heavy'), (3, 15): ('Nothing of ours', 'only a helper rover 4 to 6 times as heavy')}
def draw(REPORT):
    fs = (lambda x: max(7, round(x * .62, 1))) if REPORT else (lambda x: x)      # REPORT: for a text column of 170 mm, nothing under 7 pt
    f = plt.figure(figsize=(6.7, 5.0) if REPORT else (11.69, 8.27))
    if not REPORT: f.text(.035, .945, 'A small rover in dry, loose sand, and nobody near. What gets it out?', fontsize=fs(21), weight='bold', color=INK)
    if not REPORT: f.text(.035, .905, 'The simplest thing that works by our sums. Nothing of ours has been tested in sand yet.', fontsize=fs(13), color=SOFT)
    a = f.add_axes([.035, .235, .93, .655]); a.set_xlim(-2.05, 8.02); a.set_ylim(-.75, 9.2); a.axis('off')
    a.add_patch(Rectangle((0, 8.24), 8, .9, fc='#efefef', ec='none')); a.text(.12, 8.87, 'A person can walk there? Lift it out by hand. You need nothing on this map.', va='center', fontsize=fs(13), weight='bold', color=INK); a.text(.12, 8.48, 'Or a rope tied on before: a person at the edge pulls out up to about 5 kg, even with dead wheels (calculated once).', va='center', fontsize=fs(10.8), color=INK)
    for i, s in enumerate(SIT):
        a.text(-2.0, 2*i+1+.04*i, NAME[i], va='center', fontsize=fs(14), weight='bold', color=INK)
        for j, sl in enumerate((0, 15)):
            y = 2*i+j+.04*i; a.text(-.08, y+.5, 'level' if not sl else '15° uphill', ha='right', va='center', fontsize=fs(11), color=SOFT); fc, ink, _ = SURE[HOW[i, sl]]; k = 0
            while k < len(M):
                w = G[s, sl, M[k]]['way']; e = k
                while e+1 < len(M) and G[s, sl, M[e+1]]['way'] == w: e += 1
                a.add_patch(Rectangle((k+.02, y+.03), e-k+1-.04, .94, fc=fc, ec='#2370cd', lw=1.1, ls=(0, (4, 3)) if HOW[i, sl] == 'guess' else '-')); n = e-k+1; c = (k+e+1)/2
                if w == 'back': b, t = BIG[i, sl], SMALL[i, sl]
                elif w == 'scoop': b, t = 'Throw a scoop', 'but only 1 throw in 7 holds'
                else: b, t = HELP[i, sl]
                if n == 1: a.text(c, y+.5, 'Helper\nrover', ha='center', va='center', fontsize=fs(11), color=ink, weight='bold')
                else: a.text(c, y+(.64 if t else .5), b, ha='center', va='center', fontsize=fs(14), color=ink, weight='bold'); a.text(c, y+.27, t, ha='center', va='center', fontsize=fs(10.5), color=ink)
                k = e+1
    for k, m in enumerate(M): a.text(k+.5, -.12, f'{m} kg', ha='center', va='top', fontsize=fs(12.5), color=INK)
    a.text(4, -.48, 'mass of the rover', ha='center', va='top', fontsize=fs(11), color=SOFT)
    f.text(.035, .197, 'How sure?', fontsize=fs(12), weight='bold', color=INK); l = f.add_axes([.125, .185, .84, .036]); l.set_xlim(0, 100); l.set_ylim(0, 1); l.axis('off')
    for x, k in zip((0, 24, 54, 77), SURE): l.add_patch(Rectangle((x, .1), 3.4, .8, fc=SURE[k][0], ec='#2370cd', lw=1.1, ls=(0, (4, 3)) if k == 'guess' else '-')); l.text(x+4.2, .5, SURE[k][2], va='center', fontsize=fs(12), color=INK)
    if not REPORT:
        for y, h, t in ((.137, 'What we can do:', 'hardly anything alone. A thrown scoop is strong enough for 2 to 5 kg, but by our newest sum it holds after 1 throw in 7.'),
                        (.100, 'What we cannot:', 'free any rover with dead wheels, or one dug in on a slope. Today\'s dart (about 6 N) and a small screw (4 N) hold too little in dry sand.'),
                        (.063, 'The one test:', 'pull a stuck cart with blocked and with turning wheels. It would replace the guess in both rows "dug in, wheels turn".')): f.text(.035, y, h, fontsize=fs(12), weight='bold', color=INK); f.text(.168, y, t, fontsize=fs(11.6), color=INK)
        f.text(.035, .022, '"15° uphill": the way out leads up. Downhill is easier than level. Helper: another rover on firm ground, with a rope. Half as much again in reserve. The scoop\'s launcher is drawn, not built.', fontsize=fs(9), color=SOFT)
    f.savefig(H+('/map_report.png' if REPORT else '/map.png'), dpi=220 if REPORT else 200, **(dict(bbox_inches='tight', pad_inches=.02) if REPORT else {}))
    if not REPORT: f.savefig(H+'/map.pdf')
    plt.close(f)


draw(False); draw(True)
