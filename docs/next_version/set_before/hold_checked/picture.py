"""measured.png: measured force against both formulas.  python picture.py"""
import os; from cases import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.rcParams.update({'font.family': ['Liberation Sans', 'DejaVu Sans'], 'font.size': 12})
G = [('soil that sticks and rubs (12)', ('sticky and rubbing',), 'o'), ('dry sand (29)', ('dry sand', 'dry sand, pipe'), '^'), ('soaked clay (3)', ('soaked clay, pulled fast',), 's')]
f, ax = plt.subplots(1, 2, figsize=(11.5, 5), sharey=True)
for a, j, t in ((ax[0], 0, 'High formula: fits'), (ax[1], 1, 'Low formula: too low, by 4 in soil like a garden')):
    a.plot([4, 4e4], [4, 4e4], color='#191919', lw=1.2); a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(4, 4e4); a.set_ylim(4, 4e4); a.set_title(t, loc='left', fontsize=14); a.set_xlabel('calculated, N')
    for (n, g, m), c in zip(G, ('#0e3d7e', '#d9822b', '#777777')): k = [q for q in C if q[0] in g]; a.plot([both(q)[j] for q in k], [q[2] for q in k], m, color=c, ms=7.5, mec='white', mew=.8, label=n)
    a.text(5500, 4300, 'calculated =\nmeasured', fontsize=10.5, ha='left', va='top'); a.spines[['top', 'right']].set_visible(False)
ax[0].set_ylabel('measured by others, N'); ax[0].legend(frameon=False, loc='upper left', fontsize=11); f.tight_layout(); f.savefig(H+'/measured.png', dpi=130)
