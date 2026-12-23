import json, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False}); D = 'docs/review/attack_dart/'; B, O_, G = '#2a6fbb', '#d9822b', '#555555'
R = json.load(open(D+'evidence/landing_real.json')); names = {.15: 'dug bed', .5: 'lawn', 1.5: 'firm lawn'}
f, a = plt.subplots(figsize=(8, 4.4))
for i, q in enumerate(names): y = [r['g_cells'] for r in R if r['q'] == q]; a.scatter(np.full(len(y), i)+np.linspace(-.15, .15, len(y)), y, color=B, s=45)
a.axhspan(13, 43, color=O_, alpha=.35); a.text(2.45, 50, 'the rear contact opens\nabove this band (13 to 43 g)', ha='right', va='bottom', color='#9a5510')
a.set_xticks(range(3), names.values()); a.set_ylabel('braking at the battery cells, g'); a.set_ylim(0, 400); a.set_xlim(-.5, 2.5); a.set_title('Every simulated landing pulls the cells off the rear contact', loc='left'); f.tight_layout(); f.savefig(D+'fig1_cells.png', dpi=150)
P = json.load(open(D+'evidence/pull_angle.json')); f, a = plt.subplots(figsize=(8, 4.4)); s = [0, 15, 30, 45, 60, 90]
for (k, c, l) in (('loam', B, 'loam'), ('dug_bed', O_, 'dug bed'), ('dry_sand', G, 'dry sand')): v = np.array(P[k][1]); a.plot(s, 100*v/v[0], '-o', color=c, label=l)
a.set_xlabel('rope to the side of straight back, degrees'); a.set_ylabel('hold, % of straight back'); a.set_ylim(0, 105); a.set_xticks(s); a.legend(frameon=False); a.set_title('Hold falls to about 60 % at 30 degrees to the side', loc='left'); f.tight_layout(); f.savefig(D+'fig2_side_pull.png', dpi=150)
H = json.load(open(D+'evidence/hub_ring.json')); f, a = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw=dict(width_ratios=[1.25, 1])); x = a[0]
for n, c, l in (('drill_leg_L_auger', B, 'drill (PLA)'), ('drill_leg_L', G, "arm's tube"), ('drill_leg_L_wire', O_, 'paperclip')):
    m = trimesh.load('kedge/out38/'+n+'.stl'); sec = m.section(plane_origin=(0, .01, 0), plane_normal=(0, 1, 0))
    for j, d in enumerate(sec.discrete): x.plot(d[:, 0], d[:, 2], color=c, lw=1.8, label=l if j == 0 else None)
x.set_xlim(6, 40); x.set_ylim(4, 12.5); x.set_aspect('equal'); x.legend(frameon=False, loc='upper center', bbox_to_anchor=(.5, -.42), ncol=3); x.set_xlabel('mm from the hinge'); x.set_title('Upper wall, cut open (round 10)', loc='left')
x.annotate('0.6 left', (10.6, 9.1), (13, 11.3), arrowprops=dict(arrowstyle='-', color=G)); x.annotate('1.2 wall', (18, 8.75), (22, 11.3), arrowprops=dict(arrowstyle='-', color=G))
q = [20, 40, 50, 75]; y = a[1]; y.plot(q, [H[str(k)]['hoop998'] for k in q], '-o', color=B, label='round the ring (PLA about 40)'); y.plot(q, [H[str(k)]['across'] for k in q], '-o', color=O_, label='across the layers (about 15)'); y.axhline(40, color=B, ls=':'); y.axhline(15, color=O_, ls=':')
y.set_xlabel('pull on the rope, N'); y.set_ylabel('stress, MPa'); y.set_ylim(0, 50); y.legend(frameon=False, loc='upper left', bbox_to_anchor=(0, -.18)); y.set_title('Stress, without the help of the steel shaft', loc='left'); f.tight_layout(); f.savefig(D+'fig3_drill_ring.png', dpi=150, bbox_inches='tight')
f, x = plt.subplots(figsize=(7, 5))
for n, c, l in (('nose', G, 'soft nose'), ('camera', O_, 'camera'), ('frame', B, 'body')):
    sec = trimesh.load('kedge/out38/'+n+'.stl').section(plane_origin=(0, .01, 0), plane_normal=(0, 1, 0))
    for j, d in enumerate(sec.discrete): x.plot(d[:, 0], d[:, 2], color=c, lw=1.8, label=l if j == 0 else None)
x.set_xlim(-14, 26); x.set_ylim(-22, 12); x.set_aspect('equal'); x.annotate('open hole:\nlens 1.2 mm\nbehind the front', (0.6, -2.4), (-13.5, 1), arrowprops=dict(arrowstyle='->')); x.legend(frameon=False, loc='upper left', bbox_to_anchor=(1, 1)); x.set_xlabel('mm from the nose tip'); x.set_title('Nose, cut open', loc='left'); f.tight_layout(); f.savefig(D+'fig4_lens.png', dpi=150)
