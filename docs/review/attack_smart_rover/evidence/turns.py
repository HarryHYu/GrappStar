"""How much does "about one turn" hang on three guesses of the paper? Uses the paper's own sum 2 and sum 1.   python turns.py"""
import sys, os, math
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../next_version/who_gets_stuck/point_of_no_return/src"); sys.path.insert(0, P)
import dig as D
print("turns until backing out needs more than LIMIT x weight. Sum 2, best guess (stiff sand / soft sand); 99 = never within 30 turns")
for surf in ("smooth", "ribbed"):
    D.surf(surf)
    for name in D.WHEELS:
        for lim in (.2, .3, .4, .5): r = D.no_return(*D.WHEELS[name], 5., limit=lim); print(f"  {surf:7s}{name:14s} motor pushes {lim}: sum 2 {r[2][1]:.2f} ({r[2][2]:.2f} to {r[2][0]:.2f}); sum 1 {r[1][1]:.2f}")
print("how much of the 0.3 is used up before the first turn: rolling guess 0.05 / 0.1 / 0.2; best guess of turns with each, smooth cart wheel")
D.surf("smooth"); R, b = D.WHEELS["cart 95 x 14"]; z0 = D.dig1(5., R, b, 0, D.STIFF[1])
for roll in (.05, .1, .15, .2): print("  rolling", roll, "->", round(D.bis(lambda N: D.resist2(5., R, D.dig2(5., R, b, N, D.LAYER['smooth'][1], z0)-z0, roll)/5.-.3, 1e-4, 30.), 2), "turns")
print("the thrown layer, smooth 0.3 / 0.8 / 2 mm:", [round(D.bis(lambda N: D.resist2(5., R, D.dig2(5., R, b, N, d, z0)-z0, .1)/5.-.3, 1e-4, 30.), 2) for d in D.LAYER["smooth"]], "turns")
