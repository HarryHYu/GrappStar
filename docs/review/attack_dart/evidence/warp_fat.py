"""warp.py again with parts 0.1 mm too fat all round (print error), and a control: 2 and 4 mm of bend MUST fail. python warp_fat.py"""
import sys, json, numpy as np, manifold3d as m3
from multiprocessing import Pool
sys.path.insert(0, 'docs/review/attack_dart/evidence'); import warp as W
G = float(sys.argv[1]) if len(sys.argv) > 1 else .1
M0 = W.M
def fat(n):
    m = M0(n)
    if n == 'frame': return m
    return m3.Manifold.batch_boolean([m.translate([0, a, b]) for a in (-G, G) for b in (-G, G)]+[m.translate([a, 0, 0]) for a in (-G, G)], m3.OpType.Add)
W.M = fat; W.CASES = [('straight', 'z', 0.), ('ends up 0.3', 'z', .3), ('ends up 0.5', 'z', .5), ('ends up 0.8', 'z', .8), ('sideways 0.5', 'y', .5), ('twist 1 deg', 't', 1.)]
P1 = ['deck', 'deck2', 'cover_belly', 'cover_top', 'leg_carrier', 'n20_deploy', 'cell_1', 'camera', 'righting_leg', 'cap_L', 'drill_leg_L']
def ctl(a): W.M = M0; W.CASES = [('straight', 'z', 0.), ('ends up 2', 'z', 2.), ('ends up 4', 'z', 4.), ('sideways 2', 'y', 2.)]; return W.job(a)
def go(a): return ctl(a[1]) if a[0] else W.job(a[1])
if __name__ == '__main__':
    J = [(0, n) for n in P1]+[(1, n) for n in ('deck', 'deck2', 'cover_belly', 'cover_top')]
    with Pool(4) as po: R = po.map(go, J, chunksize=1)
    print('overlap mm3; parts %.2f mm fatter on every side:' % G); [print('  %-13s' % n, r) for (c, n), (_, r) in zip(J, R) if not c]
    print('control, drawn sizes, big bends:'); [print('  %-13s' % n, r) for (c, n), (_, r) in zip(J, R) if c]
