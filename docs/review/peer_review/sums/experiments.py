"""Smallest numbers for the three experiments of REVIEW.md: 80 % chance, two sided 5 %, pairs on the same ground. python experiments.py"""
import sys, math; sys.dont_write_bytecode = True; sys.path.insert(0, 'docs/review/peer_review/sums'); from power import nct, need
for nm, r in (('screw against outside peg, true 0.81', 1/.81), ('screw against outside peg, true 0.70', 1/.7), ('dart against plough, true x2', 2.), ('blocked against turning wheels, true x2', 2.), ('blocked against turning wheels, true x4', 4.)):
    print(f'{nm:42s}', {f'{int(s*100)} %': need(lambda n: nct(n, s*2**.5, math.log(r))) for s in (.2, .3, .4)}, 'rounds')
